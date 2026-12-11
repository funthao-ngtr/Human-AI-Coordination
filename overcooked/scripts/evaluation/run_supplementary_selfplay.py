"""Supplementary Counter Circuit seed 3; identical evaluator, separate cohort."""
import argparse, json, math, statistics, subprocess, sys, time, traceback
from pathlib import Path
import yaml
from evaluation_inventory import validate_export
from run_formal_selfplay import read, rows, save, verify_models
from evaluate_batch import write_csv

LAYOUT="counter_circuit_o_1order"
SEED=3
COHORT="supplementary_counter_circuit_seed_3"
PRIMARY_CODE="f407761a2471c1ad78f85f34a30e3374266e90fd"
PRIMARY_HPROXY="7f5e2659bc9feea063b5fc9f6609f715e4e36fdcaca666a0ac357d76ba0b2e54"

def main():
    p=argparse.ArgumentParser()
    for n in ("project","upstream","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args()
    project=a.project.resolve();upstream=a.upstream.resolve();root=a.output.resolve()
    root.mkdir(parents=True,exist_ok=False)
    cfg=yaml.safe_load((project/"overcooked/configs/evaluation/evaluation_config.yaml").read_text())
    assert cfg["evaluation"]["training_seeds"]==[0,1,2] and cfg["evaluation"]["rollouts_per_checkpoint"]==100 and cfg["environment"]["horizon"]==400
    assert cfg["evaluation"]["evaluation_seed_base"]==20261202
    assert subprocess.check_output(["git","rev-parse","HEAD"],cwd=upstream,text=True).strip()==cfg["environment"]["upstream_commit"]
    # Reuse the established primary model verification with the original config.
    # All five are checked, but only Counter Circuit's selected proxy is used below.
    verification=root/"selected_hproxy_verification.json"
    verify_models(project,upstream,cfg,verification)
    h=read(verification)
    hp=h["models"][LAYOUT];proxy=h["paths"][LAYOUT]
    assert h["status"]=="PASS" and hp["seed"]==5 and hp["model_sha256"]==PRIMARY_HPROXY
    # Keep the project-wide config unchanged; approve only this supplementary run.
    cfg["evaluation"].update(training_seeds=[3],cohort=COHORT)
    cfg["environment"]["layouts"]=[x for x in cfg["environment"]["layouts"] if x["id"]==LAYOUT]
    cfg["methods"]={"ppo_self_play":cfg["methods"]["ppo_self_play"]}
    cfg["partner_matrix"]=[x for x in cfg["partner_matrix"] if x["method"]=="ppo_self_play"]
    assert len(cfg["partner_matrix"])==3
    cp,evidence,_=validate_export(project,cfg,LAYOUT,SEED)
    save(root/"checkpoint_inventory.json",{"cohort":COHORT,"layout":LAYOUT,"seed":SEED,"status":"PASS","checkpoint":str(cp),**evidence})
    cfg["checkpoint_inventory"]["hproxy_models"]={LAYOUT:proxy}
    cfg["resource_policy"].update(formal_batch_approved=True,approval_scope=COHORT)
    config=root/"supplementary_config.yaml";config.write_text(yaml.safe_dump(cfg,sort_keys=False))
    save(root/"scope.json",{"cohort":COHORT,"primary_evaluation_commit":PRIMARY_CODE,"primary_hproxy_sha256":PRIMARY_HPROXY,"primary_seeds":[0,1,2],"supplementary_seed":3,"include_in_primary":False,"evaluation_seeds":list(range(20261202,20261302))})
    status=[];summaries=[]
    for i,pair in enumerate(cfg["partner_matrix"],1):
        partner=pair["partner"];order=pair["player_order"]
        d=root/"cells"/partner/order;d.mkdir(parents=True,exist_ok=False)
        ep,err,summ=[d/n for n in ("episodes.csv","errors.csv","summary.csv")]
        cmd=[sys.executable,str(Path(__file__).with_name("evaluate.py")),"--config",str(config),"--repo-root",str(upstream),"--method","ppo_self_play","--layout",LAYOUT,"--training-seed","3","--checkpoint",str(cp),"--partner",partner,"--player-order","ppo_first" if order=="symmetric" else order,"--mode","formal","--episodes","100","--output",str(ep),"--error-output",str(err),"--summary-output",str(summ)]
        if partner=="hproxy":cmd+=["--hproxy-model",proxy]
        save(d/"command.json",cmd);start=time.monotonic()
        rec=dict(cohort=COHORT,layout=LAYOUT,seed=SEED,partner=partner,order=order,status="RUNNING")
        print(f"[{i}/3] {rec}",flush=True)
        try:
            with (d/"evaluation.log").open("w") as f:rc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT).returncode
            e=rows(ep);er=rows(err);su=rows(summ)
            assert rc==0 and len(e)==100 and not er and len(su)==1 and int(su[0]["n_valid"])==100 and int(su[0]["n_failed"])==0
            assert {int(x["evaluation_seed"]) for x in e}==set(range(20261202,20261302))
            assert {int(x["episode"]) for x in e}==set(range(1,101))
            for x in e:
                assert x["method"]=="PPO Self-play" and x["mode"]=="formal" and x["layout"]==LAYOUT and x["training_seed"]=="3" and x["partner"]==partner and x["player_order"]==order
                assert x["checkpoint"]==str(cp) and int(x["episode_length"])==400 and int(x["horizon"])==400
                assert math.isfinite(float(x["sparse_reward"])) and float(x["episode_return"])==float(x["sparse_reward"])==20*int(x["soups_delivered"])
                assert x["partner_sha256"]==(PRIMARY_HPROXY if partner=="hproxy" else "")
            reward=[float(x["sparse_reward"]) for x in e]
            mean=statistics.mean(reward);sd=statistics.stdev(reward)
            summaries.append(dict(cohort=COHORT,layout=LAYOUT,training_seed=SEED,partner=partner,player_order=order,n_episodes=100,mean_sparse_reward=mean,sd_across_episodes=sd,se_across_episodes=sd/10,mean_soups=mean/20,n_training_seeds=1,sd_across_training_seeds="",se_across_training_seeds=""))
            rec.update(status="PASS",episodes=100,mean_reward=mean)
        except Exception as ex:
            rec.update(status="FAIL",reason=repr(ex));(d/"exception.txt").write_text(traceback.format_exc())
        rec["wall_seconds"]=time.monotonic()-start;status.append(rec);save(root/"batch_status.json",status);print(rec,flush=True)
    if summaries:write_csv(root/"supplementary_summary.csv",summaries)
    passed=sum(x["status"]=="PASS" for x in status)
    save(root/"supplementary_status.json",{"status":"PASS" if passed==3 else "INCOMPLETE","cohort":COHORT,"cells_passed":passed,"cells_expected":3,"episodes":passed*100,"include_in_primary":False})
    return 0 if passed==3 else 2

if __name__=="__main__":raise SystemExit(main())
