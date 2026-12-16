"""Offline orchestration smoke: use old Flat proxy, not native engine."""
import tempfile,json
from pathlib import Path
import numpy as np, torch
import run_v2_3 as m
from v2_reference import Flat
from native_v2 import GENERAL_SIZE,History,encode
from test_adapter import state

def pad(x):return np.pad(x,[(0,0)]*(x.ndim-1)+[(0,GENERAL_SIZE-x.shape[-1])])
class MockBatch:
    def __init__(self,n,level,horizon,profile,seed):self.e=Flat(n,'level1',True,horizon,seed,dense=True)
    def obs(self):return pad(self.e.obs())
    def step(self,a,repeat,gamma):
        x,*rest=self.e.step(a,repeat,gamma);return (pad(x),*rest)
    def reset(self,mask):self.e.reset(mask)
class MockAudit(m.AuditEpisode):
    def __init__(self,level,horizon,profile):self.e=Flat(1,'level1',True,16,dense=True);self.profile=profile
    def obs(self):return pad(self.e.obs()[0])
    def reset(self,seed=None):
        from collections import Counter
        self.e.reset(np.ones(1,bool));self.s=state(self.e);self.s['dead_agents']=[];self.h=History(self.s);self.done=False;self.ever_controls=set();self.ever_goals=set();self.death_hazards=set();self.min_dist={a:float('inf') for a in m.AGENTS};self.parts=Counter();self.legacy_sum=0.;self.raw_return=0.;self._audit();return self.obs()
    def tick(self,a):
        r,t,q,s,d,c,j=self.e.tick(np.asarray(a)[None,:],np.ones(1,bool));new=state(self.e,d[0],s[0]);new['dead_agents']=[];_,_,_,parts=self.h.update(self.s,new,a);self.s=new;self.done=bool(t[0] or q[0]);self.parts.update(parts);self.raw_return+=float(r[0]);self._audit();return float(r[0]),bool(t[0]),bool(q[0]),bool(s[0]),bool(d[0]),c[0],j[0],parts,0.

def run():
    torch.set_num_threads(1);m.NativeBatch=MockBatch;m.AuditEpisode=MockAudit;m.check_level=lambda l:None
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)/'results';out.mkdir();r=m.train(out/'level01_seed0',1,0,256,2,True);assert r['ticks']>=256;assert r['evaluation']['stochastic']['episodes']==2;assert not m.summarize(out,[r],True);assert json.loads((out/'screening_summary.json').read_text())['status']=='SMOKE_ONLY';assert Path(str(out)+'.zip').exists();print('PASS: PPO update, checkpoint eval, diagnostic JSON, summary, archive (proxy-backed smoke only)')
if __name__=='__main__':run()
