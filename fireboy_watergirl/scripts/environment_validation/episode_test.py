"""Replay Task 2 trajectories, then death/timeout and reset smoke cases."""
import json, argparse, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from environment.env import FireWaterEnv
from environment.levels import LEVEL_DIR

def run(output):
    records=json.loads((LEVEL_DIR/'validation_runs.json').read_text())
    rows=[]
    for row in records['levels']:
        e=FireWaterEnv(row['level'],records['max_steps']);obs,info=e.reset(seed=42)
        total=0.;components={};assert e.observation_space.contains(obs)
        for a in row['actions']:
            obs,r,t,u,info=e.step(a);assert e.observation_space.contains(obs)
            total+=r
            for k,v in info['reward_breakdown'].items():components[k]=components.get(k,0)+v
            if t or u:break
        rows.append(dict(level=row['level'],steps=e.steps,expected_steps=row['steps'],success=e.success,terminated=t,truncated=u,deaths=e.deaths,grade=info['grade'],return_=total,components=components,reward_mode=info['reward_mode']))
        assert e.success and t and not u and e.steps==row['steps'] and e.deaths==0,rows[-1]
        for _ in range(2):
            e.reset(seed=42);assert e.steps==0 and not e.done
        print(rows[-1],flush=True)
    e=FireWaterEnv(1,max_steps=1);e.reset();_,r,t,u,info=e.step([0,0]);assert not t and u and r==0
    e=FireWaterEnv(1);e.reset()
    for _ in range(100):
        _,r,t,u,info=e.step([2,0])
        if t or u:break
    assert t and not u and r==-30 and info['termination_reason']=='death'
    smoke=[]
    for level in range(1,11):
        e=FireWaterEnv(level,max_steps=40)
        for seed in (0,1,2):
            obs,info=e.reset(seed=seed)
            import numpy as np
            rng=np.random.default_rng(seed)
            total=0.0
            for _ in range(e.max_steps):
                action=rng.integers(0,6,size=2)
                obs,r,t,u,info=e.step(action)
                assert e.observation_space.contains(obs) and not (t and u)
                assert info['agent_rewards']['fire']==info['agent_rewards']['water']==r
                total+=r
                if t or u:break
            assert t or u
            smoke.append(dict(level=level,seed=seed,steps=e.steps,reason=info['termination_reason'],return_=total))
    result={'levels':rows,'timeout':'pass','death':'pass','repeated_reset':'pass','random_smoke':smoke}
    Path(output).write_text(json.dumps(result,indent=2));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default=str(ROOT/'results'/'environment_validation'/'episode_results.json'));run(p.parse_args().output)
