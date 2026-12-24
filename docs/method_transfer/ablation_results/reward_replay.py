"""Re-score fixed action sequences with individual terms suppressed. No policy update."""
import sys, json, gzip, hashlib, csv, os
from pathlib import Path
os.environ['PYGAME_HIDE_SUPPORT_PROMPT']='1'
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
from environment.transfer_env import TransferEnv
import numpy as np
out=Path(__file__).resolve().parent
reference=Path(sys.argv[2])
records=[]
checks={}
for name in ['self_play','ppo_bc']:
    for r in map(json.loads,gzip.open(reference/'data'/(name+'.jsonl.gz'))):
        checks[r['trace_sha256']]=r
for f in sorted((reference/'trajectories').glob('*.jsonl.gz')):
    rec=checks[hashlib.sha256(f.read_bytes()).hexdigest()]
    ticks=list(map(json.loads,gzip.open(f)))
    env=TransferEnv(rec['level'])
    env.reset(seed=rec['eval_seed'])
    parts={}
    for i,u in enumerate(ticks):
        v,done,trunc,info=env._tick(np.array(u['a'],dtype=np.int64))
        assert abs(v-u['r'])<1e-7 and info['termination_reason']==u['reason']
        assert [env.state['players'][a]['rect'][:2] for a in ('fire','water')]==u['xy']
        for k,y in info['reward_components'].items():parts[k]=parts.get(k,0.)+y
    assert env.done and abs(sum(parts.values())-rec['raw_return'])<1e-6
    env.close()
    row=dict(file=f.name,level=rec['level'],pair=rec['pair'],outcome=rec['outcome'],ticks=len(ticks),raw=sum(parts.values()))
    for k in ('navigation_progress','subgoal_progress','control_activation','cooperation','exit'):
        row['without_'+k]=row['raw']-parts[k]
    row['terminal_only']=parts['success']+parts['death']
    records.append(row)
assert len(records)==6
with (out/'reward_replay.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records)
