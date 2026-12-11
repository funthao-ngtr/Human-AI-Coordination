"""Self-play-only formal evaluation; no training and no changes to the global gate."""
import argparse, csv, hashlib, json, math, os, shutil, stat, subprocess, sys, time, traceback, zipfile
from pathlib import Path, PurePosixPath
import yaml
from evaluation_inventory import validate_run, validate_export, sha256_file
from evaluation_human_models import load_frozen, model_hash, FROZEN_FILES
from evaluate_batch import aggregate, cell_dir, write_csv

def read(p): return json.loads(p.read_text())
def rows(p):
    with p.open(newline="",encoding="utf-8") as f: return list(csv.DictReader(f))
def save(p,obj): p.write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n")
def layout_seeds(cfg):
    return [(x["id"],s) for x in cfg["environment"]["layouts"] for s in cfg["evaluation"]["training_seeds"]]
def signature(cp,run):
    files=[run/"session_state.json",run/"resolved_config.json",run/"actual_rllib_config.json",cp.parent/"config.pkl"]
    files+=sorted(p for p in cp.rglob("*") if p.is_file())
    return hashlib.sha256(json.dumps([(str(p.relative_to(run)),sha256_file(p)) for p in files]).encode()).hexdigest()

def collect(cfg,input_root,stage,project):
    expected=set(layout_seeds(cfg)); candidates={k:[] for k in expected}; issues=[]
    def add(run,source):
        try:
            c=read(run/"resolved_config.json")
            k=(c.get("layout"),c.get("seed"))
            if k not in expected or c.get("profile")!="rllib_reference" or c.get("method")!="self_play": return
            cp,s,c=validate_run(run,cfg,*k)
            candidates[k].append((cp,run,source,signature(cp,run)))
        except (ValueError,KeyError,OSError,TypeError) as e: issues.append({"source":source,"error":str(e)})
    for f in sorted(input_root.rglob("session_state.json")):
        if (f.parent/"resolved_config.json").is_file(): add(f.parent,str(f.parent))
    # Extract only the original final run metadata and checkpoint, not all intermediate checkpoints.
    archives=rows(project/"overcooked/results/self_play/rllib_reference/summary/source_archives.csv")
    known={x["source_archive"]:x["sha256"] for x in archives}
    for zpath in sorted(input_root.rglob("*.zip")):
        try:
            with zipfile.ZipFile(zpath) as z:
                names=z.namelist(); members=set(names)
                if len(names)!=len(members): raise ValueError("duplicate archive entries")
                for n in names:
                    if not n.endswith("/session_state.json"): continue
                    prefix=n.rsplit("/",1)[0]
                    cfg_name=prefix+"/resolved_config.json"
                    if cfg_name not in members: continue
                    c=json.loads(z.read(cfg_name)); s=json.loads(z.read(n)); k=(c.get("layout"),c.get("seed"))
                    if k not in expected or c.get("profile")!="rllib_reference" or c.get("method")!="self_play": continue
                    if zpath.name in known and sha256_file(zpath)!=known[zpath.name]: raise ValueError("original ZIP checksum mismatch")
                    rel=PurePosixPath(s["checkpoint"])
                    if rel.is_absolute() or ".." in rel.parts: raise ValueError("unsafe checkpoint path")
                    cp_prefix=prefix+"/"+str(rel)
                    selected=[n,cfg_name,prefix+"/actual_rllib_config.json",str(PurePosixPath(cp_prefix).parent)+"/config.pkl"]
                    selected += [m for m in names if m.startswith(cp_prefix+"/") and not m.endswith("/")]
                    target=stage/(hashlib.sha256(str(zpath).encode()).hexdigest()[:16])/k[0]/str(k[1])
                    if target.exists(): raise ValueError("duplicate run in archive")
                    for m in selected:
                        info=z.getinfo(m); local=PurePosixPath(m).relative_to(PurePosixPath(prefix))
                        if local.is_absolute() or ".." in local.parts or stat.S_ISLNK(info.external_attr>>16): raise ValueError("unsafe archive member")
                        dest=target/str(local); dest.parent.mkdir(parents=True,exist_ok=True)
                        with z.open(info) as src,dest.open("xb") as dst: shutil.copyfileobj(src,dst)
                    add(target,str(zpath)+"::"+prefix)
        except (zipfile.BadZipFile,ValueError,KeyError,OSError,TypeError) as e: issues.append({"source":str(zpath),"error":str(e)})
    result={}; inventory=[]
    for k in sorted(expected):
        cs=candidates[k]; signatures={x[3] for x in cs}
        status="PASS" if len(signatures)==1 else "MISSING" if not cs else "AMBIGUOUS"
        rec={"layout":k[0],"seed":k[1],"status":status,"sources":[x[2] for x in cs]}
        if status=="PASS":
            cp,run,source,h=cs[0];result[k]=str(cp)
            rec.update(checkpoint=str(cp),source=source,run_sha256=h)
        inventory.append(rec); print(k,status,flush=True)
    return result,inventory,issues

def verify_models(project,upstream,cfg,out):
    selection=read(project/"overcooked/results/evaluation/hproxy_selection/selection_manifest.json")
    manifest=read(project/"overcooked/data/human_models/sha256_manifest.json")
    audit=rows(project/"overcooked/results/evaluation/timing_pilot_20261211/human_data_audit.csv")
    assert selection["upstream_commit"]==cfg["environment"]["upstream_commit"]
    assert selection["episodes_per_candidate"]==100 and selection["horizon"]==400
    layouts={l for l,s in layout_seeds(cfg)}
    assert set(selection["models"])==layouts
    expected_hashes={"train":"5c9e67f62284b233dde900ca54f34e97e09925c1d5f5066bf8633cee6e7cd97d","test":"4ec605a7560bfeb7f59be2d9e34fbd6b4ecb1419a22de1971082018c1239d42b"}
    for split,h in expected_hashes.items():
        p=upstream/"src/human_aware_rl/static/human_data/cleaned"/f"2019_hh_trials_{split}.pickle"
        assert sha256_file(p)==h, str(p)
    audit_by={r["layout"]:r for r in audit}
    from human_aware_rl.imitation.behavior_cloning_tf2 import _get_base_ae
    from human_aware_rl.rllib.rllib import RlLibAgent, AgentPair
    from overcooked_ai_py.agents.benchmarking import AgentEvaluator
    from evaluation_human_models import verify_featurizer
    from evaluate import seed_everything,first_episode_info,count_soup_deliveries
    records={}; paths={}
    for l in sorted(layouts):
        m=selection["models"][l]; folder=(project/m["path"]).resolve()
        assert folder.is_relative_to(project)
        for n in FROZEN_FILES:
            p=folder/n
            assert sha256_file(p)==manifest[str(p.relative_to(project))],str(p)
        info=read(folder/"data_info.json")
        assert info["seed"]==m["seed"] and info["weights_sha256"]==m["weights_sha256"]==sha256_file(folder/"frozen_mlp.npz")
        assert info["dataset_sha256"]==expected_hashes["test"] and info["samples"]==int(audit_by[l]["test_human_samples"])
        assert all(int(audit_by[l][k])==0 for k in ("shared_trial_ids","shared_trajectory_digests","shared_human_players"))
        policy,params=load_frozen(folder,l,"TEST")
        base=_get_base_ae(params).env;verify_featurizer(base,params)
        ae=AgentEvaluator.from_layout_name(mdp_params={"layout_name":l,"old_dynamics":True},env_params={"horizon":400})
        pair=AgentPair(RlLibAgent(policy,0,base.featurize_state_mdp),RlLibAgent(policy,1,base.featurize_state_mdp))
        diagnostics=[]
        # Separate diagnostic seeds, no reward-based rejection or reselection.
        for i in range(3):
            seed=20270000+i;seed_everything(seed)
            result=ae.evaluate_agent_pair(pair,1,400,info=False);r=float(result["ep_returns"][0]);length=int(result["ep_lengths"][0])
            inf=first_episode_info(result);soups=count_soup_deliveries(inf,"soup_delivery")
            assert length==400 and math.isfinite(r) and soups is not None and r==float(inf["ep_sparse_r"])==20*soups
            diagnostics.append({"seed":seed,"reward":r,"length":length,"soups":soups})
        paths[l]=str(folder);records[l]={"seed":m["seed"],"weights_sha256":m["weights_sha256"],"model_sha256":model_hash(folder),"data_sha256":info["dataset_sha256"],"samples":info["samples"],"selection":m["selection"],"diagnostic_rollouts":diagnostics}
        print("Selected HProxy verified:",l,m["seed"],flush=True)
    save(out,{"status":"PASS","models":records,"paths":paths,"limitations":"All selections used fallback; diagnostic rollouts verify execution, not human likeness or original paper criterion."})

def main():
    p=argparse.ArgumentParser()
    for n in ("project","upstream","input-root","output"):p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--models-only",action="store_true");a=p.parse_args()
    project=a.project.resolve();upstream=a.upstream.resolve();root=a.output.resolve()
    cfg=yaml.safe_load((project/"overcooked/configs/evaluation/evaluation_config.yaml").read_text())
    assert cfg["evaluation"]["rollouts_per_checkpoint"]==100 and cfg["evaluation"]["training_seeds"]==[0,1,2] and cfg["environment"]["horizon"]==400
    assert subprocess.check_output(["git","rev-parse","HEAD"],cwd=upstream,text=True).strip()==cfg["environment"]["upstream_commit"]
    if a.models_only:
        verify_models(project,upstream,cfg,root/"selected_hproxy_verification.json");return
    root.mkdir(parents=True,exist_ok=False)
    stage=root.parent/(root.name+"_stage");stage.mkdir()
    if (project/"overcooked/results/self_play/rllib_reference/checkpoint_manifest.csv").is_file():
        checkpoints={};inventory=[];issues=[]
        for l,s in layout_seeds(cfg):
            try:
                cp,evidence,_=validate_export(project,cfg,l,s)
                checkpoints[l,s]=str(cp)
                inventory.append(dict(layout=l,seed=s,status="PASS",checkpoint=str(cp),**evidence))
                print(l,s,"PASS: GitHub export",flush=True)
            except (ValueError,OSError,KeyError,TypeError) as e:
                inventory.append(dict(layout=l,seed=s,status="FAIL",reason=str(e)))
                print(l,s,"FAIL:",e,flush=True)
        if len({x["policy_sha256"] for x in inventory if x["status"]=="PASS"}) != len(checkpoints):
            raise ValueError("Duplicate policy files in primary checkpoint cohort")
    else:
        checkpoints,inventory,issues=collect(cfg,a.input_root,stage,project)
    save(root/"checkpoint_inventory.json",{"runs":inventory,"issues":issues})
    if len(checkpoints)!=15: raise RuntimeError("Incomplete checkpoint inventory. Inspect checkpoint_inventory.json; never use legacy checkpoints.")
    subprocess.run([sys.executable,__file__,"--models-only","--project",str(project),"--upstream",str(upstream),"--input-root",str(a.input_root),"--output",str(root)],check=True)
    h=read(root/"selected_hproxy_verification.json")
    assert h["status"]=="PASS"
    # Scoped approval in an output-local config only, never alter main's global config.
    cfg["resource_policy"]["formal_batch_approved"]=True
    cfg["resource_policy"]["approval_scope"]="ppo_self_play only; 15 validated checkpoints and 5 verified frozen selected HProxy; user requested formal SP"
    cfg["methods"]={"ppo_self_play":cfg["methods"]["ppo_self_play"]}
    cfg["partner_matrix"]=[r for r in cfg["partner_matrix"] if r["method"]=="ppo_self_play"]
    cfg["checkpoint_inventory"]["hproxy_models"]=h["paths"]
    cfg["checkpoint_inventory"]["bc_models"]={};cfg["checkpoint_inventory"]["ppo_bc_checkpoints"]={}
    config=root/"selfplay_only_config.yaml";config.write_text(yaml.safe_dump(cfg,sort_keys=False))
    jobs=[]
    for l,s in layout_seeds(cfg):
        for pair in cfg["partner_matrix"]:
            jobs.append(dict(**pair,layout=l,training_seed=s,checkpoint=checkpoints[l,s],hproxy_model=h["paths"][l] if pair["partner"]=="hproxy" else "",bc_model="",status="candidate"))
    assert len(jobs)==45
    write_csv(root/"checkpoint_manifest.csv",jobs)
    status=[]
    for i,r in enumerate(jobs,1):
        d=cell_dir(root,r);d.mkdir(parents=True,exist_ok=False)
        ep,err,summ=[d/n for n in ("episodes.csv","errors.csv","summary.csv")]
        cmd=[sys.executable,str(Path(__file__).with_name("evaluate.py")),"--config",str(config),"--repo-root",str(upstream),"--method","ppo_self_play","--layout",r["layout"],"--training-seed",str(r["training_seed"]),"--checkpoint",r["checkpoint"],"--partner",r["partner"],"--player-order","ppo_first" if r["player_order"]=="symmetric" else r["player_order"],"--mode","formal","--episodes","100","--output",str(ep),"--error-output",str(err),"--summary-output",str(summ)]
        if r["hproxy_model"]:cmd+=["--hproxy-model",r["hproxy_model"]]
        save(d/"command.json",cmd);t=time.monotonic()
        rec=dict(layout=r["layout"],seed=r["training_seed"],partner=r["partner"],order=r["player_order"],status="FAIL")
        print(f"[{i}/45] {rec}",flush=True)
        try:
            with (d/"evaluation.log").open("w") as f: rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT).returncode
            e=rows(ep);er=rows(err);su=rows(summ)
            assert rc==0 and len(e)==100 and not er and len(su)==1 and int(su[0]["n_valid"])==100 and int(su[0]["n_failed"])==0
            assert {int(x["evaluation_seed"]) for x in e}==set(range(cfg["evaluation"]["evaluation_seed_base"],cfg["evaluation"]["evaluation_seed_base"]+100))
            assert all(int(x["episode_length"])==400 and math.isfinite(float(x["sparse_reward"])) and float(x["episode_return"])==float(x["sparse_reward"])==20*int(x["soups_delivered"]) and x["partner_sha256"]==(h["models"][r["layout"]]["model_sha256"] if r["hproxy_model"] else "") for x in e)
            rec.update(status="PASS",episodes=100,mean_reward=sum(float(x["sparse_reward"]) for x in e)/100)
        except Exception as ex:
            rec["reason"]=repr(ex);(d/"exception.txt").write_text(traceback.format_exc())
        rec["wall_seconds"]=time.monotonic()-t;status.append(rec);save(root/"batch_status.json",status)
        print(rec,flush=True)
    if all(r["status"]=="PASS" for r in status):
        write_csv(root/"layout_summary.csv",aggregate(cfg,jobs,root))
        save(root/"formal_status.json",{"status":"PASS","cells":45,"episodes":4500})
    else: save(root/"formal_status.json",{"status":"INCOMPLETE","cells_passed":sum(r["status"]=="PASS" for r in status),"cells_expected":45})

if __name__=="__main__":main()
