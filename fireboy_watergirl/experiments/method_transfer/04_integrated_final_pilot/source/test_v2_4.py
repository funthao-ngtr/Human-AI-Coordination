"""End-to-end runner smoke with a synthetic deterministic fixture, NOT game physics."""
import tempfile,copy,json
from pathlib import Path
from collections import Counter
import numpy as np
import torch
import cooperation as c
import run_v2_4 as m
from native_v2 import NativeEpisode,History,encode
from test_cooperation import fixture

class FakeNative(NativeEpisode):
    def __init__(self,level,horizon,profile,variant):self.level=level;self.profile=profile;self.variant=variant;self.horizon=16
    def reset(self,seed=None):
        self.s=fixture(self.level);self.h=History(self.s);self.coop=c.CooperationHistory(self.s,self.variant);self.done=False;return self.obs()
    def tick(self,a):
        old=self.s;new=copy.deepcopy(old);new['step']+=1
        for i,k in enumerate(c.AGENTS):new['players'][k]['rect'][0]+=5*int(int(a[i]) in (2,5))
        self.done=new['step']>=16;self.s=new;r,cc,j,parts=self.h.update(old,new,a,profile='general');extra=self.coop.update(old,new);parts.update(extra)
        return r+sum(extra.values()),False,self.done,False,False,cc,j,parts,0.
class FakeAudit(FakeNative):
    def reset(self,seed=None):
        x=super().reset(seed);self.ever_controls=set();self.ever_goals=set();self.death_hazards=set();self.stage_events=set();self.min_dist={a:1. for a in c.AGENTS};self.parts=Counter();self.legacy_sum=0.;self.raw_return=0.;return x
    def tick(self,a):
        r=super().tick(a);self.parts.update(r[7]);self.raw_return+=r[0];return r

def run():
    torch.set_num_threads(1);c.CooperationEpisode=FakeNative;m.CoopAudit=FakeAudit;m.check_level=lambda l:None
    with tempfile.TemporaryDirectory() as td:
        out=Path(td)/'out';out.mkdir();results=[]
        for v,repeat in [('C1',4),('C2',4),('C3',2)]:
            r=m.train(out/v,5,0,256,2,v,repeat,True);r['run']=v;results.append(r)
            assert r['ticks']>=256 and r['evaluation']['stochastic']['episodes']==2
            assert r['training']['timeout']>0 and 'subgoal_progress' in r['reward_component_sums']
            assert 'stage_episode_counts' in r['evaluation']['stochastic'];assert len(m.rank(r))==6
        m.summarize(out,results,True);assert (out/'summary.csv').exists();assert not json.loads((out/'screening_summary.json').read_text())['final_configuration_frozen']
        assert Path(str(out)+'.zip').exists()
    print('PASS: synthetic PPO update, repeat 2/4, reward component logs, evaluation, ranking, CSV, ZIP. Native not tested.')
if __name__=='__main__':run()
