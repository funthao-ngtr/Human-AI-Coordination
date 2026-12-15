"""CPU synthetic tests, no participant data or native environment required."""
import numpy as np
import torch
from human_model import HumanPolicy, Metrics, epoch, load_policy, ACTIONS, INTERFACE


class FakeData:
    def __init__(self):
        self.y=np.tile(np.arange(6),10); self.role=np.arange(60)%2; self.level=np.arange(60)%3+1
        self.x=np.zeros((60,1952),dtype=np.float32)
        self.x[:,0]=self.role
        self.x[:,1:7]=np.eye(6,dtype=np.float32)[self.y]
    def epoch_indices(self,seed,number,strategy,shuffle=True):
        return np.random.default_rng([seed,number]).permutation(60) if shuffle else np.arange(60)
    def get_batch(self,i):
        return self.x[i],self.y[i]


def test_metrics():
    m=Metrics(); m.add(np.arange(6),np.arange(6),np.ones(6)); r=m.result()
    assert r['accuracy']==1 and r['macro_f1']==1 and r['loss']==1
    assert r['samples']==6 and r['idle_baseline']==1/6


def test_train_eval_and_checkpoint(tmp_path):
    torch.manual_seed(2026)
    ds=FakeData(); model=HumanPolicy(1952,hidden=(16,),dropout=0.)
    opt=torch.optim.Adam(model.parameters(),lr=.03)
    before=epoch(model,ds,'cpu',12,2026,0)
    for n in range(8):
        epoch(model,ds,'cpu',12,2026,n,optimizer=opt)
    after=epoch(model,ds,'cpu',12,2026,8)
    assert after['loss'] < before['loss'] and after['accuracy']>.9
    assert sum(after['groups'][f'role_{i}']['samples'] for i in range(2))==60
    assert sum(after['groups'][f'level_{i}']['samples'] for i in range(1,4))==60
    path=tmp_path/'model.pt'
    meta=dict(spec=model.spec,interface=INTERFACE,action_names=list(ACTIONS),action_repeat=1,normalize=False)
    torch.save(dict(meta=meta,state_dict=model.state_dict()),path)
    loaded,_=load_policy(path)
    torch.testing.assert_close(loaded(torch.from_numpy(ds.x)),model(torch.from_numpy(ds.x)))
