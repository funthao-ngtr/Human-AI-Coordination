"""Native CPU smoke for both methods, frozen BC and in-flight checkpoint resume.
The BC fixture is random and explicitly NOT a trained Human Model.
"""
import argparse,sys,os,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import torch
from training.common.runner import train
from training.common.models import HumanPolicy
from training.common.checkpoint import save,human_payload,load,load_human,state_digest,load_ppo
from training.common.contract import read_json,write_json
from evaluation.native_eval import evaluate

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    torch.manual_seed(99);fixture=HumanPolicy();digest=state_digest(fixture)
    fp=a.out/'fixture_bc.pt';save(fp,human_payload(fixture,'bc',fixture=True,validated_checkpoint=False))
    try:load_human(fp,'bc')
    except ValueError:pass
    else:raise AssertionError('Fixture accepted outside smoke')
    rows=[]
    for method in ('self_play','ppo_bc'):
        kw=dict(bc_path=fp,allow_fixture=True) if method=='ppo_bc' else {}
        full=a.out/method/'continuous';res=a.out/method/'resume'
        train(method,1,0,'smoke',full,**kw)
        train(method,1,0,'smoke',res,pause_after_updates=2,**kw)
        assert read_json(res/'status.json')['status']=='PAUSED'
        train(method,1,0,'smoke',res,resume=True,**kw)
        f=load(full/'checkpoints/final.pt');r=load(res/'checkpoints/final.pt')
        assert f['model_sha256']==r['model_sha256']
        assert f['collector']['ticks']==r['collector']['ticks'] and f['outcomes']==r['outcomes']
        status=read_json(res/'status.json')
        assert status['status']=='SMOKE_ONLY' and status['ppo_samples']>0
        assert status['bc_samples']>0 if method=='ppo_bc' else status['bc_samples']==0
        assert status['target_ticks']<=status['ticks']<status['target_ticks']+2*r['config']['n']
        if method=='ppo_bc':
            assert r['partner']['weight_sha256']==digest
            for log in (res/'logs/updates.jsonl').read_text().splitlines():
                assert json.loads(log)['bc_frozen'] is True
        model,_=load_ppo(res/'checkpoints/final.pt')
        m,e=evaluate(model,1,2,90900,'stochastic')
        write_json(res/'evaluation/checkpoint_load_smoke.json',dict(metrics=m,episodes=e))
        rows.append(dict(method=method,exact_resume=True,bc_frozen=(method=='ppo_bc'),status=status))
    write_json(a.out/'smoke_report.json',dict(status='PASS_SMOKE_ONLY',fixture=True,methods=rows,
        note='Random BC fixture only; actual trained BC partner still needs end-to-end pilot.'))
    print('PASS: both native methods, exact resume, frozen BC, evaluation checkpoint load',flush=True)
if __name__=='__main__':main()
