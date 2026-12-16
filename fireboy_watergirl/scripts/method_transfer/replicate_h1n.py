"""Independent native H1N pilot replication on representative layouts.
Seed 0 is the archived final pilot; this runner executes seeds 1 and 2.
"""
import argparse,json,sys,os,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PILOT=ROOT/'experiments/method_transfer/04_integrated_final_pilot/source'
sys.path[:0]=[str(PILOT),str(ROOT)]
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
import torch
from run_v2_4 import train

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    p.add_argument('--levels',type=int,nargs='+',default=[1,3,5,8]);p.add_argument('--seeds',type=int,nargs='+',default=[1,2])
    p.add_argument('--max-new-runs',type=int,default=8);a=p.parse_args()
    if not set(a.levels)<=set(range(1,9)) or len(set(a.levels))!=len(a.levels) or not set(a.seeds)<={1,2} or len(set(a.seeds))!=len(a.seeds):raise ValueError('Unique train layouts and independent seeds 1/2 only')
    torch.set_num_threads(1);a.out.mkdir(parents=True,exist_ok=True);runs=[]
    new=0
    for level in a.levels:
        for seed in a.seeds:
            folder=a.out/f'L{level}_H1N_r2_s{seed}'
            result=folder/'result.json'
            if result.exists():
                r=json.loads(result.read_text())
                if any(r.get(k)!=v for k,v in dict(level=level,seed=seed,repeat=2,budget=2000000,variant='H1N',horizon=3600,obs_dim=664).items()) or any(r.get('evaluation',{}).get(mode,{}).get('episodes')!=50 for mode in ('greedy','stochastic')):
                    raise ValueError(f'Incompatible result {result}')
                runs.append(r);continue
            if new>=a.max_new_runs:continue
            if folder.exists():raise RuntimeError(f'Incomplete run: move {folder} aside before retrying')
            r=train(folder,level,seed,2000000,50,'H1N',2,False,None,10,500000)
            result.write_text(json.dumps(r,indent=2));runs.append(r);new+=1
            (a.out/'results.json').write_text(json.dumps(runs,indent=2))
            shutil.make_archive(str(a.out),'zip',a.out)
    (a.out/'results.json').write_text(json.dumps(runs,indent=2))
    (a.out/'status.json').write_text(json.dumps(dict(completed=len(runs),requested=len(a.levels)*len(a.seeds)),indent=2))
    shutil.make_archive(str(a.out),'zip',a.out)

if __name__=='__main__':main()
