"""Audit exact 2019 TRAIN/TEST files against frozen model metadata.
Only load trusted, pinned upstream pickles. Report counts, never participant IDs.
A trial-level split does not imply a participant-level split.
"""
import argparse, ast, hashlib, json
from pathlib import Path
import pandas as pd

LAYOUTS = ("asymmetric_advantages","coordination_ring","counter_circuit_o_1order","cramped_room","forced_coordination")
ALIASES = {"random0":"forced_coordination","random3":"counter_circuit_o_1order","counter_circuit":"counter_circuit_o_1order"}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def canon(x): return ALIASES.get(str(x),str(x))
def parse(x):
    if isinstance(x,str):
        try: return json.loads(x)
        except json.JSONDecodeError: return ast.literal_eval(x)
    return x
def inventory(df):
    cols=["trial_id","layout_name","cur_gameloop","state","joint_action","reward","player_0_id","player_1_id","player_0_is_human","player_1_is_human"]
    if not set(cols)<=set(df.columns): raise ValueError("Missing trajectory columns: "+str(set(cols)-set(df.columns)))
    if df[cols].isna().any().any(): raise ValueError("Missing trajectory values")
    out={}
    for trial,g in df.groupby("trial_id",sort=False):
        layouts={canon(x) for x in g.layout_name}
        if len(layouts)!=1 or g.cur_gameloop.duplicated().any(): raise ValueError("Ambiguous trial layout/timesteps")
        layout=next(iter(layouts))
        g=g.sort_values("cur_gameloop")
        ids=[]
        samples=0
        for i in (0,1):
            human=g[f"player_{i}_is_human"]
            player=g[f"player_{i}_id"]
            if human.nunique()!=1 or player.nunique()!=1: raise ValueError("Inconsistent player fields")
            if human.iloc[0] not in (True,False): raise ValueError("Invalid human flag")
            if bool(human.iloc[0]):
                ids.append(str(player.iloc[0]))
                samples+=len(g)
        h=hashlib.sha256()
        h.update(layout.encode())
        for row in g[["state","joint_action","reward"]].itertuples(index=False,name=None):
            payload=json.dumps([parse(row[0]),parse(row[1]),float(row[2])],sort_keys=True,separators=(",",":"),allow_nan=False)
            h.update(payload.encode()+b"\n")
        out[str(trial)]={"layout":layout,"digest":h.hexdigest(),"players":set(ids),"samples":samples,"rows":len(g)}
    return out
def subset(d,layout): return {k:v for k,v in d.items() if v["layout"]==layout}
def overlap(a,b):
    aa={v["digest"] for v in a.values()}; bb={v["digest"] for v in b.values()}
    ap=set().union(*(v["players"] for v in a.values())); bp=set().union(*(v["players"] for v in b.values()))
    return {"train_trials":len(a),"test_trials":len(b),"shared_trial_ids":len(set(a)&set(b)),"shared_trajectory_digests":len(aa&bb),"shared_human_players":len(ap&bp),"train_human_samples":sum(v["samples"] for v in a.values()),"test_human_samples":sum(v["samples"] for v in b.values())}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--upstream",type=Path,required=True);p.add_argument("--human-root",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    base=a.upstream/"src/human_aware_rl/static/human_data/cleaned"
    paths={r:base/f"2019_hh_trials_{r.lower()}.pickle" for r in ("TRAIN","TEST")}
    hashes={r:sha(path) for r,path in paths.items()}
    if hashes["TRAIN"]==hashes["TEST"]: raise ValueError("Identical dataset files")
    models=[]
    for l in LAYOUTS:
        for role,name in (("TRAIN","bc_train"),("TEST","human_proxy")):
            folder=a.human_root/l/name
            d=json.loads((folder/"data_info.json").read_text())
            checks={"role_layout":d["role"]==role and canon(d["layout"])==l,"dataset_hash":d["dataset_sha256"]==hashes[role],"weights_hash":d["weights_sha256"]==sha(folder/"frozen_mlp.npz"),"old_dynamics":d["old_dynamics"] is True}
            models.append({"layout":l,"role":role,"seed":d["seed"],"declared_samples":d["samples"],"checks":checks})
    if not all(all(m["checks"].values()) for m in models): raise ValueError("Model metadata/hash mismatch")
    data={r:inventory(pd.read_pickle(path)) for r,path in paths.items()}
    overall=overlap(data["TRAIN"],data["TEST"])
    per={l:overlap(subset(data["TRAIN"],l),subset(data["TEST"],l)) for l in LAYOUTS}
    for m in models:
        key=m["role"].lower()+"_human_samples"
        m["computed_human_samples"]=per[m["layout"]][key]
        m["checks"]["sample_count"]=m["declared_samples"]==m["computed_human_samples"]
    trial_ok=overall["shared_trial_ids"]==overall["shared_trajectory_digests"]==0
    pass_all=trial_ok and all(all(m["checks"].values()) for m in models) and all(v["train_trials"]>0 and v["test_trials"]>0 for v in per.values())
    result={"status":"PASS_TRIAL_SPLIT" if pass_all else "REVIEW_REQUIRED","dataset_sha256":hashes,"overall":overall,"layouts":per,"models":models,"participant_disjoint":overall["shared_human_players"]==0,"limitations":"Exact whole-trajectory comparison, not near-duplicate or participant-level guarantee. A shared participant is reported separately because upstream splits by trial. Final selected models must be rechecked."}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
    return 0 if pass_all else 2
if __name__=="__main__": raise SystemExit(main())
