"""Run native parity for the locked interface on every selected level.
Compares archived pilot code to production wrapper under identical actions.
Run from fireboy_watergirl: python scripts/method_transfer/verify_h1n.py --output ...
"""
import argparse
import json
import os
import sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
PILOT=ROOT/'experiments/method_transfer/04_integrated_final_pilot/source'
sys.path.insert(0,str(PILOT))
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
from environment.transfer_env import TransferEnv, AGENTS, GAMMA
from run_v2_4 import CoopAudit
from gymnasium.utils.env_checker import check_env

def equivalent(wrapper,pilot,action,repeat=2):
    if repeat==1:
        r,t,q,info=wrapper._tick(action);x=wrapper.observe()
        p=pilot.tick(action)
        assert (t,q)==tuple(p[1:3])
        assert np.isclose(r,p[0],atol=1e-8)
        assert np.isclose(info['legacy_reward'],p[8],atol=1e-8)
        assert info['reward_components'].keys()==p[7].keys()
        for k,v in p[7].items():assert np.isclose(info['reward_components'][k],v,atol=1e-8),k
    else:
        x,r,t,q,info=wrapper.step(action)
        p=pilot.step(action,2,GAMMA)
        assert (t,q,info['duration'])==(p[2],p[3],p[6])
        assert np.isclose(r,p[1],atol=1e-8)
        assert np.isclose(info['legacy_reward'],p[10],atol=1e-8)
        for k,v in p[9].items():assert np.isclose(info['reward_components'][k],v,atol=1e-8),k
    assert np.array_equal(np.stack([x[a] for a in AGENTS]),pilot.obs())
    assert wrapper.state==pilot.s
    return t or q

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    records=json.loads((ROOT/'game/levels/validation_runs.json').read_text())['levels']
    rng=np.random.default_rng(2026);rows=[]
    for row in records:
        level=row['level']
        if level not in range(1,9):continue
        e=TransferEnv(level);check_env(e,skip_render_check=True)
        legacy=CoopAudit(level,3600,'general','H1N')
        x,_=e.reset(seed=0);old=legacy.reset(0)
        assert np.array_equal(np.stack([x[a] for a in AGENTS]),old)
        for action in row['actions']:
            if equivalent(e,legacy,action,repeat=1):break
        assert e.state['success'] and not e.state['death']
        scripted_ticks=e.state['step']
        transitions=0;ends=0
        # Exercise repeat=2, episode boundaries, terminal-short decision and timeout.
        for episode in range(3):
            e.reset(seed=episode);legacy.reset(episode)
            for i in range(1800):
                action=rng.integers(0,6,2) if episode<2 else np.zeros(2,dtype=int)
                transitions+=1
                if equivalent(e,legacy,action):
                    ends+=1;break
            assert e.done
            try:e.step([0,0])
            except RuntimeError:pass
            else:raise AssertionError('Accepted action after episode end')
        e.close()
        rows.append(dict(level=level,status='PASS',repeat1_scripted_ticks=scripted_ticks,repeat2_decisions=transitions,episodes_ended=ends))
        print(rows[-1],flush=True)
    assert len(rows)==8
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(dict(status='PASS',levels=rows),indent=2))

if __name__=='__main__':main()
