"""Native imitation diagnostics plus independent held-out human data summaries."""
import argparse,csv
from pathlib import Path
import numpy as np
from training.common.checkpoint import load_human
from training.common.contract import write_json
from .native_eval import evaluate

def human_baseline(source,purpose):
    from training.behavior_cloning.convert_h1n_dataset import cadence
    with (source/purpose/'val_manifest.csv').open(newline='') as f:rows=list(csv.DictReader(f))
    result={}
    for l in range(1,9):
        group=[r for r in rows if int(r['level_id'])==l]
        if not group:continue
        counts=np.zeros((2,6),int);ticks=[];win=death=0
        for r in group:
            actions=np.load(source/'data/episodes'/(r['episode_id']+'.act.npy'),allow_pickle=False)
            labels,mask=cadence(actions);ticks.append(int(r['T']))
            win+=r['end_reason']=='success';death+=r['end_reason']=='death'
            for i in range(2):counts[i]+=np.bincount(labels[mask[:,i],i],minlength=6)
        result[str(l)]=dict(episodes=len(group),success_rate=win/len(group),death_rate=death/len(group),
            timeout_rate=(len(group)-win-death)/len(group),mean_ticks=float(np.mean(ticks)),stable_anchor_action_counts=counts.tolist())
    return result

def main():
    import torch
    torch.set_num_threads(1)
    p=argparse.ArgumentParser();p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--purpose',choices=['bc','hproxy'],required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--levels',type=int,nargs='+',default=None)
    p.add_argument('--episodes',type=int,default=50);p.add_argument('--seed',type=int,default=820000)
    p.add_argument('--mode',choices=['stochastic','greedy'],default='stochastic')
    p.add_argument('--converted-data',type=Path);p.add_argument('--source-data',type=Path)
    a=p.parse_args();model,identity=load_human(a.checkpoint,a.purpose)
    if a.levels is None:a.levels=[identity['level']]
    if a.levels!=[identity['level']]:p.error('Evaluation must match the selected checkpoint layout')
    a.out.mkdir(parents=True,exist_ok=False);results=[];heldout=None
    if a.converted_data:
        from training.behavior_cloning.data import audit,materialize
        from training.behavior_cloning.human_train import validate,subset_level
        rep,groups,provenance=audit(a.converted_data)
        if provenance['dataset_sha256']!=identity['dataset_sha256']:raise ValueError('Validation dataset hash mismatch')
        val=materialize(a.converted_data,a.purpose,'val',rep,groups)
        heldout=validate(model,subset_level(val,identity['level']),torch.device('cpu'),512)
    base=human_baseline(a.source_data,a.purpose) if a.source_data else None
    for l in a.levels:
        m,rows=evaluate(model,l,a.episodes,a.seed+l*1000,a.mode,human_only=True)
        if base and str(l) in base:
            b=base[str(l)];m['human_validation_baseline']=b
            x=np.array(m['action_counts'],float);y=np.array(b['stable_anchor_action_counts'],float)
            m['action_distribution_l1_by_role']=[float(np.abs(xx/xx.sum()-yy/yy.sum()).sum()) if xx.sum() and yy.sum() else None for xx,yy in zip(x,y)]
        results.append(m);write_json(a.out/f'L{l:02}_episodes.json',rows)
    write_json(a.out/'summary.json',dict(purpose=a.purpose,identity=identity,heldout_validation=heldout,results=results,
        note='Same human model controlling both roles; not real-human interaction. Human comparison uses stable decision anchors; rollout action counts use actual decisions, with sampling-distribution differences. Not a checkpoint selection criterion.'))
if __name__=='__main__':main()
