"""Train event-aware human models without changing interface or dataset splits."""
import argparse, shutil, time
from pathlib import Path
import numpy as np
import torch
from training.common.contract import ROOT,read_json,write_json,sha_file,INTERFACE
from training.common.checkpoint import load
from training.common.models import HumanPolicy
from .data import audit
from .convert_h1n_dataset import read_splits
from .event_data import attach_events
from .human_train import train_candidate,verify_candidate,train_layout,subset_level,rank_proxy
from evaluation.native_eval import evaluate

EXPECTED_DATASET='daad3152f75b0860ec9332b295b7a6978264e078439998401014414b260d02ab'

def ensure_json(path,obj):
    if path.exists():
        if read_json(path)!=obj:raise ValueError(f'Incompatible resume metadata: {path}')
    else:write_json(path,obj)

def pilot(folder,train,val,settings,dataset,device,level,purpose):
    meta=dict(settings=settings,purpose=purpose,level=level,seeds=settings['seeds_by_purpose'][purpose],
              dataset=dataset,train_samples=len(train[1]),val_samples=len(val[1]),smoke=False)
    folder.mkdir(parents=True,exist_ok=True)
    ensure_json(folder/'config.json',meta)
    candidate=folder/'seed_0'
    marker=candidate/'candidate_training.json'
    if marker.is_file():
        row=verify_candidate(read_json(marker),candidate,settings,False)
        if row['seed']!=0:raise ValueError('Unexpected seed')
    else:
        if candidate.exists():
            stash=folder.parents[2]/'human_models_event_aware_interrupted'/f'L{level:02}'/purpose/f'seed_0_{time.time_ns()}'
            stash.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(candidate),str(stash))
        row=train_candidate(purpose,0,train,val,settings,dataset,candidate,device,level)
    dest=candidate/'pilot_screen.json'
    if dest.is_file():
        existing=read_json(dest)
        if existing['checkpoint_sha256']!=row['checkpoint_sha256']:raise ValueError('Stale pilot')
        print('REUSE PILOT',purpose,level,flush=True);return
    model=HumanPolicy();model.load_state_dict(load(row['checkpoint'])['model'],strict=True)
    # Match existing 10-episode diagnostic; never use these rollouts to choose an epoch.
    result=dict(level=level,purpose=purpose,seed=0,status='PROVISIONAL_SCREEN_ONLY',checkpoint_sha256=row['checkpoint_sha256'],
                validation=read_json(candidate/'best_metrics.json')['validation'])
    original_threads=torch.get_num_threads()
    try:
        torch.set_num_threads(1)
        for mode in ('stochastic','greedy'):
            m,rows=evaluate(model,level,10,820000+level*1000,mode,human_only=True)
            result[mode]=dict(metrics=m,episodes=rows)
            print('PILOT',purpose,level,mode,m,flush=True)
    finally:torch.set_num_threads(original_threads)
    write_json(dest,result)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--data',required=True,type=Path)
    p.add_argument('--source',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--purpose',choices=['bc','hproxy'],required=True)
    p.add_argument('--levels',nargs='+',type=int,required=True)
    p.add_argument('--mode',choices=['pilot','full'],default='pilot')
    p.add_argument('--device',choices=['cpu','cuda'],default='cpu')
    p.add_argument('--threads',type=int,default=2)
    a=p.parse_args()
    if len(set(a.levels))!=len(a.levels) or not set(a.levels)<=set(range(1,9)):p.error('Unique levels 1–8 required')
    torch.set_num_threads(a.threads)
    if a.device=='cuda' and not torch.cuda.is_available():raise RuntimeError('CUDA unavailable')
    settings=read_json(ROOT/'configs/formal_training/human_event_aware.json')
    assert settings['interface']==INTERFACE and settings['max_epochs']==100 and settings['patience'] is None
    report,groups,dataset=audit(a.data)
    if dataset['dataset_sha256']!=EXPECTED_DATASET:raise ValueError('Not the original converted dataset')
    raw_groups=read_splits(a.source)
    train,train_hash=attach_events(a.data,a.source,a.purpose,'train',report,groups,raw_groups)
    val,val_hash=attach_events(a.data,a.source,a.purpose,'val',report,groups,raw_groups)
    a.out.mkdir(parents=True,exist_ok=True)
    ensure_json(a.out/'run_config.json',dict(settings=settings,dataset_sha256=EXPECTED_DATASET))
    ensure_json(a.out/f'event_provenance_{a.purpose}.json',dict(train_raw_action_sha256=train_hash,val_raw_action_sha256=val_hash))
    for level in a.levels:
        folder=a.out/f'L{level:02}'/a.purpose
        tr,va=subset_level(train,level),subset_level(val,level)
        if a.mode=='pilot':
            pilot(folder,tr,va,settings,dataset,torch.device(a.device),level,a.purpose)
        else:
            seeds=settings['seeds_by_purpose'][a.purpose]
            if (folder/'selection.json').is_file():
                meta=read_json(folder/'config.json')
                ensure_json(folder/'config.json',dict(settings=settings,purpose=a.purpose,level=level,seeds=seeds,
                    dataset=dataset,train_samples=len(tr[1]),val_samples=len(va[1]),smoke=False))
                rows=read_json(folder/'candidates.json')
                if [r['seed'] for r in rows]!=seeds:raise ValueError('Incomplete candidate list')
                for row in rows:
                    verify_candidate(row,folder/f"seed_{row['seed']}",settings,False)
                    m=row['screen']
                    if m['episodes']!=settings['selection_episodes'] or m['seed_base']!=700000+level*1000 or m['level']!=level or m['mode']!='stochastic':
                        raise ValueError('Invalid cached screening')
                chosen=rows[0] if a.purpose=='bc' else min(rows,key=lambda r:rank_proxy(r,settings))
                selected=read_json(folder/'selection.json')
                if selected['status']!='SELECTED' or selected['chosen']['checkpoint_sha256']!=chosen['checkpoint_sha256'] or selected['selected_sha256']!=sha_file(folder/'selected.pt'):
                    raise ValueError('Inconsistent selected checkpoint')
                print('REUSE SELECTED',folder,flush=True)
            else:
                train_layout(a.purpose,level,seeds,tr,va,settings,dataset,folder,torch.device(a.device))

if __name__=='__main__':main()
