"""NumPy-only GAE, schedule, role masking, config and formal profile checks."""
import sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from training.common.gae import compute_gae
from training.common.partners import probability,assignment
from training.common.contract import load_config

def test_gae():
    # T=3, N=1, two roles. First timeout gets its own final value, not next episode's GAE.
    v=np.ones((3,1,2),np.float32);nv=np.full_like(v,2);r=np.array([[3],[4],[5]],np.float32)
    term=np.array([[False],[False],[True]]);trunc=np.array([[True],[False],[False]])
    d=np.array([[1],[2],[1]]);mask=np.array([[[True,False]],[[False,True]],[[False,True]]])
    a,ret=compute_gae(r,v,nv,term,trunc,d,mask,gamma=.9,lam=.8)
    assert np.isclose(a[0,0,0],3+.9*2-1)
    assert a[0,0,1]==0 and a[1,0,0]==0 and a[2,0,0]==0
    assert np.isclose(a[2,0,1],5-1)
    assert np.isclose(a[1,0,1],4+.9**2*2-1+(.9*.8)**2*4)
    assert np.allclose(ret,a+v)

def test_partner():
    rng=np.random.default_rng(7);points=[[0,0],[.15,0],[.75,1],[1,1]]
    assert probability(points,0,100)==0 and probability(points,75,100)==1
    assert np.isclose(probability(points,45,100),.5)
    assert all(assignment(rng,0).all() for _ in range(50))
    masks=np.stack([assignment(rng,1) for _ in range(500)])
    assert np.all(masks.sum(1)==1) and .4<masks[:,0].mean()<.6
    sp=load_config('pilot','self_play',1,0);bc=load_config('pilot','ppo_bc',1,0)
    assert {k:v for k,v in sp.items() if k not in ('method','schedule')}=={k:v for k,v in bc.items() if k not in ('method','schedule')}
    assert load_config('smoke','ppo_bc',8,0)['schedule']==[[0,1],[1,1]]
    formal_sp=load_config('formal','self_play',1,0)
    formal_bc=load_config('formal','ppo_bc',1,0)
    assert formal_sp['budget']==formal_bc['budget']==5_000_000
    assert formal_sp['schedule']==[[0,0],[1,0]]
    assert formal_bc['schedule']==[[0,0],[.15,0],[.75,1],[1,1]]

if __name__=='__main__':
    test_gae();test_partner();print('PASS: NumPy GAE/terminal/timeout/duration/role masks, schedule, common config, formal profiles.')
