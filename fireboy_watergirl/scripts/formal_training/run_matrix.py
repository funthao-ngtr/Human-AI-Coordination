"""Grouped run matrix for Kaggle. Resume valid partial runs; never overwrite."""
import argparse,sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from training.common.runner import train,provenance
from training.common.contract import read_json,write_json,load_config
from training.common.checkpoint import load,load_human

def main():
    p=argparse.ArgumentParser();p.add_argument('--profile',choices=['pilot','formal'],default='pilot')
    p.add_argument('--out',type=Path,required=True);p.add_argument('--levels',nargs='+',type=int,default=[1,3]);p.add_argument('--seeds',nargs='+',type=int,default=[0])
    p.add_argument('--methods',nargs='+',choices=['self_play','ppo_bc'],default=['self_play','ppo_bc'])
    p.add_argument('--bc-checkpoint',type=Path);p.add_argument('--bc-root',type=Path);p.add_argument('--max-new-runs',type=int,default=4)
    a=p.parse_args()
    if not set(a.levels)<=set(range(1,9)) or any(len(set(q))!=len(q) for q in (a.levels,a.seeds,a.methods)) or a.max_new_runs<1:p.error('Invalid matrix')
    if 'ppo_bc' in a.methods and bool(a.bc_checkpoint)==bool(a.bc_root):p.error('Provide one BC root or single-layout BC checkpoint')
    if 'ppo_bc' not in a.methods and (a.bc_checkpoint or a.bc_root):p.error('No BC needed for SP-only matrix')
    if a.bc_checkpoint and len(a.levels)!=1:p.error('A single checkpoint may only be used for one layout')
    partners={}
    if 'ppo_bc' in a.methods:
        for l in a.levels:
            path=a.bc_checkpoint or a.bc_root/f'L{l:02}'/'bc'/'selected.pt'
            _,identity=load_human(path,'bc',expected_level=l);partners[l]=(path,identity)
    for m in a.methods:load_config(a.profile,m,a.levels[0],a.seeds[0])
    a.out.mkdir(parents=True,exist_ok=True);rows=[];new=0;source=provenance()['source_sha256']
    for m in a.methods:
        for l in a.levels:
            for s in a.seeds:
                dest=a.out/m/f'L{l:02}'/f'seed_{s}'
                status=read_json(dest/'status.json') if (dest/'status.json').exists() else {}
                if status.get('status')=='COMPLETE_REVIEW_REQUIRED':
                    d=load(dest/'checkpoints/final.pt')
                    if d['config']!=load_config(a.profile,m,l,s) or d.get('partner')!=(partners[l][1] if m=='ppo_bc' else None) or d['collector']['ticks']<d['config']['budget'] or d['provenance']['source_sha256']!=source:
                        raise RuntimeError('Completed output incompatible')
                elif new<a.max_new_runs:
                    if dest.exists() and not (dest/'checkpoints/latest.pt').exists():raise RuntimeError(f'Incomplete run without checkpoint: move {dest} before retry')
                    train(m,l,s,a.profile,dest,partners[l][0] if m=='ppo_bc' else None,resume=dest.exists())
                    status=read_json(dest/'status.json');new+=1
                rows.append(dict(method=m,level=l,seed=s,path=str(dest.relative_to(a.out)),status=status.get('status','PENDING'),ticks=status.get('ticks')))
                write_json(a.out/'matrix_status.json',rows)
    print('MATRIX COMPLETE',sum(r['status']=='COMPLETE_REVIEW_REQUIRED' for r in rows),'/',len(rows),flush=True)
if __name__=='__main__':main()
