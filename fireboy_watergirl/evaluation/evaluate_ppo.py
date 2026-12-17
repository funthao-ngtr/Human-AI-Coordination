"""Explicit fixed final checkpoint evaluation: both roles with independent HProxy."""
import argparse
from pathlib import Path
from training.common.checkpoint import load_ppo,load_human
from training.common.contract import write_json,sha_file
from .native_eval import evaluate

def main():
    p=argparse.ArgumentParser();p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--partner',choices=['self','hproxy','bc'],default='hproxy');p.add_argument('--human-checkpoint',type=Path)
    p.add_argument('--episodes',type=int,default=100);p.add_argument('--seed',type=int,default=810000);p.add_argument('--mode',choices=['stochastic','greedy'],default='stochastic')
    a=p.parse_args();model,d=load_ppo(a.checkpoint);cfg=d['config'];human=hid=None
    if (a.partner=='self')!=(a.human_checkpoint is None):p.error('human checkpoint required exactly for bc/hproxy')
    if a.human_checkpoint:human,hid=load_human(a.human_checkpoint,a.partner,expected_level=cfg['level'])
    if a.partner=='hproxy' and d.get('partner') and d['partner']['dataset_sha256']!=hid['dataset_sha256']:raise ValueError('HProxy/BC dataset provenance differs')
    if cfg['profile']=='formal' and d['collector']['ticks']<cfg['budget']:raise ValueError('Formal evaluation requires final-budget checkpoint')
    a.out.mkdir(parents=True,exist_ok=False);results={}
    for role in ([None] if human is None else ['fire','water']):
        key=role or 'both';m,rows=evaluate(model,cfg['level'],a.episodes,a.seed,a.mode,human,role)
        results[key]=m;write_json(a.out/f'episodes_{key}.json',rows)
    write_json(a.out/'summary.json',dict(method=cfg['method'],level=cfg['level'],train_seed=cfg['seed'],profile=cfg['profile'],
        checkpoint_sha256=sha_file(a.checkpoint),training_ticks=d['collector']['ticks'],run_id=d['run_id'],
        pairing=a.partner,partner=hid,results=results))
if __name__=='__main__':main()
