"""Run seven pilot cells with current provisional models; formal evaluation stays locked."""
import argparse,csv,hashlib,json,math,os,shutil,statistics,subprocess,sys,time,traceback,zipfile
from pathlib import Path
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
def rows(p):
    with p.open(newline="") as f: return list(csv.DictReader(f))
def main():
    p=argparse.ArgumentParser()
    for name in ("project","upstream","sp-checkpoint","ppo-bc-run","human-root","output"): p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    root=a.output.resolve(); root.mkdir()
    scripts=Path(__file__).resolve().parent
    env=dict(os.environ,CUDA_VISIBLE_DEVICES="",WANDB_MODE="disabled",PYTHONUNBUFFERED="1",PYTHONPATH=os.pathsep.join([str(a.upstream/"src"),str(scripts)]))
    audit=root/"human_data_audit"; audit.mkdir()
    def call(cmd,cwd,env,log):
        with log.open("w") as f:
            return subprocess.run([str(x) for x in cmd],cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT).returncode
    rc=call([sys.executable,scripts/"audit_human_split.py","--upstream",a.upstream,"--human-root",a.human_root,"--output",audit/"human_data_audit.json"],a.project,env,audit/"audit.log")
    if not (audit/"human_data_audit.json").exists(): (audit/"human_data_audit.json").write_text(json.dumps({"status":"BLOCKED","exit_code":rc}))
    print("Human audit exit:",rc,flush=True)
    prep=root/"ppo_bc_adapter"; prep.mkdir()
    ring=a.ppo_bc_run.resolve(); state=read(ring/"session_state.json"); resolved=read(ring/"resolved_config.json")
    original=(ring/state["checkpoint"]).resolve(); staged=prep/"staged"/original.name
    patched=root.parent/(root.name+"_patched")
    bc=a.human_root/"coordination_ring/bc_train"; hp=a.human_root/"coordination_ring/human_proxy"
    renv=dict(env,PYTHONPATH=os.pathsep.join([str(patched/"src"),str(scripts)]),PPO_BC_RESUME_TIMESTEP="5004000",PPO_BC_ORIGINAL_CHECKPOINT=str(original),PPO_BC_STAGED_CHECKPOINT=str(staged),PPO_BC_ADAPTER_DIR=str(prep),PPO_BC_EVAL_SCRIPT=str(scripts/"evaluate.py"),PPO_BC_WORKTREE=str(patched),PPO_BC_RING_BC=str(bc),PPO_BC_RING_HPROXY=str(hp))
    prep_error=""
    try:
        assert original.is_relative_to(ring) and (state["status"],state["iteration"],state["timesteps"])==("completed",417,5004000)
        assert (resolved["method"],resolved["layout"],resolved["seed"],resolved["target_steps"])==("ppo_bc","coordination_ring",0,5004000)
        assert resolved["old_dynamics"] is True and resolved["use_phi"] is False
        fingerprint=hashlib.sha256(json.dumps({k:v for k,v in resolved.items() if k not in ("bc_dir","proxy_dir","group_reference")},sort_keys=True).encode()).hexdigest()
        assert state["fingerprint"]==fingerprint
        actual=read(ring/"actual_rllib_config.json")
        assert actual["train_batch_size"]==12000 and actual["model_params"]["SIZE_HIDDEN_LAYERS"]==64 and actual["team_shaping"] is False and actual["bc_schedule"]==resolved["bc_schedule"]
        provenance=read(ring.parents[3]/"provenance.json"); patch=ring.parents[3]/"compatibility.patch"
        upstream="739950a079cdaed5a44fcc662efc40244c205d06"
        assert provenance["upstream_commit"]==resolved["source_commit"]==upstream and provenance["target_steps"]==5004000
        assert sha(patch)==provenance["patch_sha256"]=="d460157189ba9eff69619b4080a7b5292e256f8d2ca50d8dc77dcefc2875ec77"
        assert sha(bc/"frozen_mlp.npz")==resolved["bc_weights_sha256"] and sha(hp/"frozen_mlp.npz")==resolved["proxy_weights_sha256"]
        (prep/"provenance.json").write_text(json.dumps({"state":state,"config_fingerprint":fingerprint,"patch_sha256":sha(patch),"checkpoint_sha256":sha(original/"algorithm_state.pkl"),"bc_weights_sha256":resolved["bc_weights_sha256"],"proxy_weights_sha256":resolved["proxy_weights_sha256"]},indent=2))
        with (prep/"prepare.log").open("w") as f:
            for cmd,cwd in [(["git","worktree","add","--detach",patched,upstream],a.upstream),(["git","apply","--check",patch],patched),(["git","apply",patch],patched)]:
                subprocess.run([str(x) for x in cmd],cwd=cwd,env=renv,stdout=f,stderr=subprocess.STDOUT,check=True)
            shutil.copytree(original,staged)
            subprocess.run([sys.executable,str(scripts/"ppo_bc_eval_prepare_config.py")],cwd=a.project,env=renv,stdout=f,stderr=subprocess.STDOUT,check=True)
    except Exception as e:
        prep_error=repr(e);(prep/"prepare_error.txt").write_text(traceback.format_exc())
    jobs=[("sp_sp","ppo_self_play","ppo","ppo_first","asymmetric_advantages"),("sp_hproxy","ppo_self_play","hproxy","ppo_first","asymmetric_advantages"),("hproxy_sp","ppo_self_play","hproxy","partner_first","asymmetric_advantages"),("bc_hproxy","bc_baseline","hproxy","bc_first","asymmetric_advantages"),("hproxy_bc","bc_baseline","hproxy","partner_first","asymmetric_advantages"),("ppo_bc_hproxy","ppo_bc","hproxy","ppo_first","coordination_ring"),("hproxy_ppo_bc","ppo_bc","hproxy","partner_first","coordination_ring")]
    records=[]; projections=[]
    for name,method,partner,order,layout in jobs:
        rec={"pair":name,"layout":layout,"status":"FAIL"}
        ringjob=method=="ppo_bc"
        if ringjob and prep_error:
            rec.update(status="BLOCKED",reason=prep_error);records.append(rec);continue
        out=root/name;out.mkdir()
        ep,err,summ=[out/f for f in ("episodes.csv","errors.csv","summary.csv")]
        script=scripts/("ppo_bc_eval_restore.py" if ringjob else "evaluate.py")
        cfg=scripts.parents[1]/"configs/evaluation/evaluation_config.yaml"
        cmd=[sys.executable,script,"--config",cfg,"--repo-root",patched if ringjob else a.upstream,"--method",method,"--partner",partner,"--player-order",order,"--layout",layout,"--mode","pilot","--episodes","10","--output",ep,"--error-output",err,"--summary-output",summ]
        if partner=="hproxy":cmd+=["--hproxy-model",a.human_root/layout/"human_proxy"]
        if method=="bc_baseline":cmd+=["--bc-model",a.human_root/layout/"bc_train"]
        else:cmd+=["--training-seed","0","--checkpoint",staged if ringjob else a.sp_checkpoint]
        (out/"command.json").write_text(json.dumps(list(map(str,cmd))))
        start=time.monotonic()
        try:
            rc=call(cmd,a.project,renv if ringjob else env,out/"evaluation.log")
            data=rows(ep); errors=rows(err); summary=rows(summ)
            reward=[float(r["sparse_reward"]) for r in data]; durations=[float(r["runtime_seconds"]) for r in data]
            assert rc==0 and len(data)==10 and not errors and len(summary)==1 and int(summary[0]["n_valid"])==10
            assert all(int(r["episode_length"])==400 and float(r["episode_return"])==float(r["sparse_reward"])==20*int(r["soups_delivered"]) and math.isfinite(float(r["sparse_reward"])) and r["layout"]==layout for r in data)
            if ringjob:assert "PASS: PPO-BC restore verified exact PPO and frozen BC weights" in (out/"evaluation.log").read_text()
            wall=time.monotonic()-start;mean=statistics.mean(durations);overhead=max(0,wall-sum(durations));cells=5 if method=="bc_baseline" else 15
            rec.update(status="PASS",valid_episodes=10,mean_sparse_reward=statistics.mean(reward),sd_sparse_reward=statistics.stdev(reward),mean_episode_seconds=mean,wall_seconds=wall)
            projections.append({"pair":name,"formal_cells":cells,"formal_episodes":100*cells,"estimated_serial_hours":cells*(100*mean+overhead)/3600})
        except Exception as e:
            rec["reason"]=repr(e);(out/"exception.txt").write_text(traceback.format_exc())
        records.append(rec);print(rec,flush=True)
    (root/"batch_summary.json").write_text(json.dumps(records,indent=2))
    (root/"timing_projection.json").write_text(json.dumps({"rows":projections,"estimated_total_serial_hours":sum(r["estimated_serial_hours"] for r in projections) if len(projections)==7 else None,"limitations":"Single layout/seed per condition; excludes setup installation and retries; not formal evidence."},indent=2))
    with zipfile.ZipFile(str(root)+".zip","w",compression=zipfile.ZIP_DEFLATED) as z:
        for f in root.rglob("*"):
            if f.is_file() and not any(x in ("staged","ray_logs") for x in f.relative_to(root).parts):z.write(f,f.relative_to(root))
    print("Evidence:",str(root)+".zip",flush=True)
if __name__=="__main__":main()
