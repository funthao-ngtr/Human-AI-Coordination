"""Shared native training implementation for PPO-SP and PPO-BC."""
import argparse
import json
import os
import random
import subprocess
import time
from collections import Counter
from pathlib import Path
import numpy as np
import torch
from .contract import ROOT,load_config,hash_obj,write_json,sha_file
from .models import ActorCritic
from .checkpoint import save,load,load_human,state_digest
from .rollout import Collector
from .ppo import update
from .logging import append,trim
from .partners import probability

def provenance():
    files={}
    for name in ('environment','training','evaluation','configs/formal_training','configs/method_transfer','game_engine','game/levels','game/rewards'):
        for p in sorted((ROOT/name).rglob('*')):
            if p.is_file() and p.name!='release_gate.json' and p.suffix in ('.py','.json','.yaml','.yml'):
                files[p.relative_to(ROOT).as_posix()]=sha_file(p)
    try:commit=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True,stderr=subprocess.DEVNULL).strip()
    except (OSError,subprocess.CalledProcessError):commit=None
    return dict(commit=commit,source_sha256=hash_obj(files),files=files,torch=str(torch.__version__),numpy=np.__version__)

def train(method,level,seed,profile,out,bc_path=None,resume=False,pause_after_updates=None,allow_fixture=False):
    torch.set_num_threads(1);torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
    rng=np.random.default_rng(seed)
    cfg=load_config(profile,method,level,seed);prov=provenance()
    if profile=='formal':
        from .contract import read_json
        approved=read_json(ROOT/'configs/formal_training/release_gate.json')
        if approved.get('approved_source_sha256')!=prov['source_sha256']:raise RuntimeError('Verified source hash required before formal training')
    if allow_fixture and profile!='smoke':raise ValueError('A fixture is smoke-only')
    if (method=='ppo_bc')!=(bc_path is not None):raise ValueError('PPO-BC requires BC checkpoint; SP must not receive one')
    partner=partner_id=None
    if bc_path is not None:partner,partner_id=load_human(bc_path,'bc',allow_fixture=allow_fixture,expected_level=level)
    cid=hash_obj(dict(config=cfg,partner=partner_id,source_sha=prov['source_sha256'],torch=prov['torch'],numpy=prov['numpy']))
    out=Path(out)
    model=ActorCritic();opt=torch.optim.Adam(model.parameters(),lr=cfg['learning_rate'],eps=cfg['adam_eps'])
    totals=Counter();updates=0;elapsed_previous=0.;next_ckpt=cfg['checkpoint_interval']
    old=None
    if resume:
        old=load(out/'checkpoints/latest.pt')
        if old.get('kind')!='ppo' or old.get('run_id')!=cid:raise ValueError('Resume config, code or BC checkpoint mismatch')
        model.load_state_dict(old['model']);opt.load_state_dict(old['optimizer'])
        if state_digest(model)!=old['model_sha256']:raise ValueError('Model hash mismatch')
        rng.bit_generator.state=old['rng_numpy'];torch.set_rng_state(old['rng_torch'])
        nr=old['rng_numpy_global'];np.random.set_state((nr[0],np.asarray(nr[1],dtype=np.uint32),nr[2],nr[3],nr[4]));random.setstate(old['rng_python'])
        totals.update(old['outcomes']);updates=old['updates'];next_ckpt=old['next_ckpt'];elapsed_previous=old['elapsed_seconds']
        trim(out/'logs/updates.jsonl',updates);trim(out/'logs/episodes.jsonl',updates);trim(out/'evaluation/screens.jsonl',updates)
    else:
        out.mkdir(parents=True,exist_ok=False)
        write_json(out/'config.json',dict(run_id=cid,config=cfg,partner=partner_id,provenance=prov))
    col=Collector(cfg,rng,partner,old['collector'] if old else None)
    if old:
        # Native replay may initialize its own RNGs; restore trainer RNGs after replay.
        rng.bit_generator.state=old['rng_numpy'];torch.set_rng_state(old['rng_torch'])
        nr=old['rng_numpy_global'];np.random.set_state((nr[0],np.asarray(nr[1],dtype=np.uint32),nr[2],nr[3],nr[4]));random.setstate(old['rng_python'])
    start=time.monotonic();write_json(out/'status.json',dict(status='RUNNING',run_id=cid,updates=updates,ticks=col.ticks))
    def checkpoint(numbered=False):
        if partner is not None and state_digest(partner)!=partner_id['weight_sha256']:raise RuntimeError('Frozen BC weights changed')
        nr=np.random.get_state()
        d=dict(kind='ppo',run_id=cid,config=cfg,provenance=prov,partner=partner_id,model=model.state_dict(),
            model_sha256=state_digest(model),optimizer=opt.state_dict(),rng_numpy=rng.bit_generator.state,
            rng_torch=torch.get_rng_state(),rng_python=random.getstate(),rng_numpy_global=(nr[0],nr[1].tolist(),nr[2],nr[3],nr[4]),collector=col.snapshot(),outcomes=dict(totals),updates=updates,
            next_ckpt=next_ckpt,elapsed_seconds=elapsed_previous+time.monotonic()-start)
        save(out/'checkpoints/latest.pt',d)
        if numbered:save(out/f'checkpoints/ticks_{col.ticks:09d}.pt',d)
    try:
        while col.ticks<cfg['budget']:
            model.train();batch,episodes=col.collect(model);m=update(model,opt,batch,cfg,rng);updates+=1
            for e in episodes:
                totals[e['outcome']]+=1;e['update']=updates
            append(out/'logs/episodes.jsonl',episodes)
            log=dict(update=updates,ticks=col.ticks,decisions=col.decisions,ppo_samples=col.ppo_samples,bc_samples=col.bc_samples,
                bc_probability=probability(cfg['schedule'],col.ticks,cfg['budget']),episodes=col.completed,
                actual_bc_episode_count=sum(1 for e in episodes if not all(e['mask'])),
                successes=totals['success'],deaths=totals['death'],timeouts=totals['timeout'],
                bc_frozen=(state_digest(partner)==partner_id['weight_sha256']) if partner else None,
                elapsed_seconds=elapsed_previous+time.monotonic()-start,**m)
            if log['bc_frozen'] is False:raise RuntimeError('Frozen BC weights changed')
            append(out/'logs/updates.jsonl',[log])
            if updates==1 or updates%10==0 or col.ticks>=cfg['budget']:print(json.dumps(log),flush=True)
            if col.ticks>=next_ckpt or col.ticks>=cfg['budget']:
                while next_ckpt<=col.ticks:next_ckpt+=cfg['checkpoint_interval']
                if cfg['screen_n']:
                    from evaluation.native_eval import evaluate
                    # Identical diagnostic pairing (PPO/PPO) for both methods.
                    metrics,rows=evaluate(model,level,cfg['screen_n'],500000+level*1000+seed*100,'stochastic')
                    append(out/'evaluation/screens.jsonl',[dict(update=updates,ticks=col.ticks,pairing='ppo_ppo',**metrics)])
                    write_json(out/f'evaluation/screen_{col.ticks:09d}.json',rows)
                checkpoint(numbered=True)
            if pause_after_updates is not None and updates>=pause_after_updates and col.ticks<cfg['budget']:
                checkpoint();write_json(out/'status.json',dict(status='PAUSED',run_id=cid,updates=updates,ticks=col.ticks));return
        checkpoint()
        # Explicit final fixed-budget checkpoint, no HProxy-based selection.
        save(out/'checkpoints/final.pt',load(out/'checkpoints/latest.pt'))
        status=dict(status='SMOKE_ONLY' if profile=='smoke' else 'COMPLETE_REVIEW_REQUIRED',run_id=cid,updates=updates,
            ticks=col.ticks,target_ticks=cfg['budget'],overshoot_ticks=col.ticks-cfg['budget'],decisions=col.decisions,
            ppo_samples=col.ppo_samples,bc_samples=col.bc_samples,outcomes=dict(totals),method=method,
            partner=partner_id,elapsed_seconds=elapsed_previous+time.monotonic()-start,model_sha256=state_digest(model))
        if method=='ppo_bc' and profile=='smoke' and not col.bc_samples:raise RuntimeError('Smoke never exercised BC')
        write_json(out/'status.json',status);print(json.dumps(status),flush=True)
    except Exception as exc:
        write_json(out/'status.json',dict(status='FAILED',run_id=cid,updates=updates,ticks=col.ticks,error=str(exc)));raise
    finally:col.close()

def main(method):
    p=argparse.ArgumentParser();p.add_argument('--level',type=int,required=True);p.add_argument('--seed',type=int,default=0)
    p.add_argument('--profile',choices=['smoke','pilot','formal'],default='smoke')
    p.add_argument('--out',type=Path);p.add_argument('--bc-checkpoint',type=Path);p.add_argument('--resume',action='store_true')
    p.add_argument('--pause-after-updates',type=int);p.add_argument('--allow-fixture',action='store_true')
    a=p.parse_args();out=a.out or ROOT/'runs'/a.profile/method/f'L{a.level:02}'/f'seed_{a.seed}'
    if a.pause_after_updates is not None and a.pause_after_updates<1:p.error('pause must be positive')
    train(method,a.level,a.seed,a.profile,out,a.bc_checkpoint,a.resume,a.pause_after_updates,a.allow_fixture)
