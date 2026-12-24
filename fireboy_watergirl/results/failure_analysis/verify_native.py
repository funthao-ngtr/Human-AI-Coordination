"""Optional second check using the pinned FWG runtime. Run from this folder."""
import sys,json,gzip,hashlib,csv,os
from pathlib import Path
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
import numpy as np
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
from environment.transfer_env import TransferEnv
hashes=json.loads(Path('data/native_sources.json').read_text())
assert hashlib.sha256(json.dumps(hashes,sort_keys=True,separators=(',',':')).encode()).hexdigest()==json.loads(Path('data/self_play_validation.json').read_text())['source_sha256']
for name,h in hashes.items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
ROLES=('fire','water')
# Keep the same per-tick recording as coordination_evaluation/evaluate.py.
class Recorder(TransferEnv):
    """Tap the native transition before repeat can hide a first-tick event."""
    def reset(self, **kw):
        self.records = []
        return super().reset(**kw)

    def _tick(self, action):
        r, t, q, info = super()._tick(action)
        s = info['true_state']
        players = [s['players'][k] for k in ROLES]
        self.records.append(dict(
            tick=s['step'], decision=(s['step']+1)//2, a=[int(x) for x in action],
            xy=[p['rect'][:2] for p in players], goals=[bool(p['at_goal']) for p in players],
            active=[o['id'] for o in s['buttons']+s['levers'] if o['active']],
            doors={o['id']:o['open_fraction'] for o in s['doors']},
            lifts={o['id']:o['rect'][1] for o in s['elevators']},
            events=[[v.kind, v.id, list(v.actors)] for v in self.native.tracker.events],
            dead=s['dead_agents'], r=r, reason=info['termination_reason'], terminated=t, truncated=q))
        return r, t, q, info


out=[]
for case in csv.DictReader(open('representatives.csv',encoding='utf-8-sig')):
    f=Path('failure_case_trajectories')/(case['case_id']+'.jsonl.gz')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==case['trace_sha256']
    ts=list(map(json.loads,gzip.open(f)))
    env=Recorder(int(case['level']))
    parts={};jump=[0,0]
    try:
        env.reset(seed=int(case['eval_seed']))
        for t in ts:
            before=env.state['players']
            v,done,trunc,info=env._tick(np.asarray(t['a'],dtype=np.int64))
            assert env.records[-1]==t,(f,t['tick'])
            for k,z in info['reward_components'].items():parts[k]=parts.get(k,0.)+z
            for j,agent in enumerate(('fire','water')):
                p=before[agent]
                jump[j]+=int(p['on_ground'] and not p['jump_held'] and t['a'][j]>=3 and not env.state['players'][agent]['on_ground'])
        assert env.done and len(ts)==int(case['ticks']) and abs(sum(parts.values())-float(case['raw_return']))<1e-5
    finally:env.close()
    out.append(dict(case_id=case['case_id'],ticks=len(ts),native_match=True,fire_takeoffs=jump[0],water_takeoffs=jump[1],**parts))
    print(len(out),f.name,flush=True)
with open('native_verification.csv','w',newline='') as f:
    w=csv.DictWriter(f,list(out[0]),lineterminator='\n');w.writeheader();w.writerows(out)
