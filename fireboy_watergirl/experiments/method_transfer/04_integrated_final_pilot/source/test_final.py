"""Fast reward/runner/resume checks with synthetic fixtures (not native training)."""
import copy, math, json, tempfile
from pathlib import Path
import torch
from native_v2 import GAMMA, History, encode, GENERAL_SIZE
from test_cooperation import fixture
import cooperation as c
import final_pilot as f
import run_v2_4 as m
from test_v2_4 import FakeNative, FakeAudit

def reward_checks():
    for level in f.LEVELS:
        a=fixture(5 if level%2 else 7);a['level_id']=level
        b=copy.deepcopy(a);b['players']['fire']['rect'][0]+=5
        assert encode(a,History(a),'general').shape==(2,GENERAL_SIZE)
        base,_,_,parts=History(a).update(a,b,[2,0],profile='general')
        assert base==0 and parts['progress']==0
        pa,pb=c.hybrid_potential(a),c.hybrid_potential(b)
        assert 0<=pa<=15 and 0<=pb<=15
        z=copy.deepcopy(a);z['level_id']=99
        assert c.hybrid_potential(z)==pa and c.navigation_distance(z)==c.navigation_distance(a)
        h=c.CooperationHistory(a,'H1N');x=h.update(a,b);y=h.update(b,a)
        assert math.isclose(x['navigation_progress'],.002*(c.navigation_distance(a)-c.navigation_distance(b)),abs_tol=1e-10)
        assert math.isclose(x['navigation_progress']+y['navigation_progress'],0,abs_tol=1e-10)
        assert math.isclose(x['subgoal_progress']+GAMMA*y['subgoal_progress'],(GAMMA**2-1)*pa,abs_tol=1e-9)
        idle=h.update(a,a);assert idle['navigation_progress']==0 and idle['subgoal_progress']<=0
        switched=copy.deepcopy(a);switched['buttons'][0]['active']=True
        assert h.update(a,switched)['control_activation']==.5
        for _ in range(10):
            assert h.update(switched,a)['control_activation']==0
            assert h.update(a,switched)['control_activation']==0
        dead=copy.deepcopy(switched);dead['death']=True
        d=h.update(switched,dead)
        assert d['navigation_progress']==0 and d['control_activation']==0
        assert math.isclose(d['subgoal_progress'],-c.hybrid_potential(switched),abs_tol=1e-9)
    print('PASS H1N reward: signed navigation, cycle, idle, death, uniform formula, one-time activation',flush=True)

def tests():
    reward_checks()
    torch.set_num_threads(1);c.CooperationEpisode=FakeNative;m.CoopAudit=FakeAudit;m.check_level=lambda l:None
    with tempfile.TemporaryDirectory() as td:
        root=Path(td);out=root/'out';out.mkdir()
        p=f.make_protocol(256,2,True,2,128);identity=f.pid(p)
        f.dump(out/'protocol.json',p)
        folder=out/f.run_name(5)
        r=m.train(folder,5,0,256,2,'H1N',2,True,None,2,128)
        r.update(protocol_id=identity,wall_seconds_total=1.0)
        cfg=json.loads((folder/'config.json').read_text());cfg['protocol_id']=identity
        f.dump(folder/'config.json',cfg);f.dump(folder/'result.json',r)
        assert f.validate(folder,p,identity,5)
        assert f.validate(folder,p,'wrong',5) is None
        assert len(json.loads((folder/'checkpoint_evaluations.json').read_text()))==2
        assert r['screen_seed']!=r['report_seed'] and r['selected_target'] in (128,256)
        results,missing=f.summarize(out,p,identity)
        assert len(results)==1 and missing==[1,2,3,4,6,7,8]
        for name in ('summary.csv','learning_curve.csv','outcome_audit.csv','status.json'):
            assert (out/name).is_file()
        prior=root/'input';prior.mkdir()
        restored=root/'restore'/'out';restored.mkdir(parents=True)
        import shutil
        shutil.copy2(Path(str(out)+'.zip'),prior/'out.zip')
        f.import_prior(prior,restored,p,identity)
        assert f.validate(restored/f.run_name(5),p,identity,5)
        # A different budget is never a resume candidate.
        q=f.make_protocol(512,2,True,2,128);other=root/'other'/'out';other.mkdir(parents=True)
        f.import_prior(prior,other,q,f.pid(q))
        assert not (other/f.run_name(5)).exists()
    print('PASS synthetic PPO H1N repeat 2, result validation, independent report, curves, ZIP resume, incompatible-run rejection',flush=True)
if __name__=='__main__':tests()
