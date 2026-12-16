"""NumPy-only parity against archived pilot functions. Not a native engine test."""
import ast,copy,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from environment.transfer_features import History,encode,GAMMA,AGENTS,GENERAL_SIZE,rect
from environment.transfer_reward import H1NHistory,hybrid_potential,navigation_distance
from training.behavior_cloning.convert_h1n_dataset import cadence
P=ROOT/'experiments/method_transfer/04_integrated_final_pilot/source'

def definitions(fname, names, namespace):
    tree=ast.parse((P/fname).read_text())
    tree.body=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    exec(compile(tree,str(P/fname),'exec'),namespace)
    return namespace

def test_pilot_parity():
    import environment.transfer_features as f
    ns=dict(vars(f));ns=definitions('native_v2.py',{'deadly','rect','overlap','side','at_goal','History','encode'},ns)
    cns=dict(AGENTS=AGENTS,np=np,rect=rect,PROFILES={'H1N':(True,True)},CONTROL_WEIGHT=.5,H1_WEIGHTS={'goal':6.,'setup':4.,'mechanism':5.})
    definitions('cooperation.py',{'clamp','center','proximity','hybrid_potential','navigation_distance','CooperationHistory'},cns)
    fix=definitions('test_cooperation.py',{'fixture'}, {})['fixture']
    rng=np.random.default_rng(8)
    for level in (5,7):
        old=fix(level);a=History(old);b=ns['History'](old);h=H1NHistory(old);p=cns['CooperationHistory'](old,'H1N')
        for i in range(200):
            new=copy.deepcopy(old)
            new['players']['fire']['rect'][0]+=int(rng.integers(-5,6))
            new['players']['water']['rect'][0]+=int(rng.integers(-5,6))
            new['buttons'][0]['active']=bool(i%2)
            new['death']=int(i==199)
            act=[2,1]
            aa=a.update(old,new,act,profile='general');bb=b.update(old,new,act,profile='general')
            assert aa[0]==bb[0] and aa[3]==bb[3]
            assert np.array_equal(aa[1],bb[1]) and np.array_equal(aa[2],bb[2])
            assert np.array_equal(encode(new,a,'general'),ns['encode'](new,b,'general'))
            assert h.update(old,new)==p.update(old,new)
            assert hybrid_potential(new)==cns['hybrid_potential'](new)
            assert navigation_distance(new)==cns['navigation_distance'](new)
            old=new
        assert len(h.claimed)==1
        assert encode(old,a,'general').shape==(2,GENERAL_SIZE)

def test_cadence():
    labels,mask=cadence(np.array([[1,0],[1,2],[3,4],[3,4],[0,5]],dtype=np.uint8))
    np.testing.assert_array_equal(labels,[[1,0],[3,4],[0,5]])
    np.testing.assert_array_equal(mask,[[1,0],[1,1],[1,1]])

if __name__=='__main__':
    test_pilot_parity();test_cadence()
    print('PASS: 400 synthetic snapshot transitions against original H1N; cadence mask (NOT native parity)')
