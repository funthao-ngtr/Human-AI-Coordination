"""Torch-only numerical test; no native engine and no actual human checkpoint."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import torch
from training.common.models import ActorCritic
from training.common.ppo import update
from training.common.contract import load_config
from training.common.checkpoint import state_digest

def test_update():
    torch.manual_seed(9);model=ActorCritic()
    cfg=load_config('smoke','ppo_bc',1,0)
    opt=torch.optim.Adam(model.parameters(),lr=cfg['learning_rate'],eps=cfg['adam_eps'])
    x=np.zeros((3,2,2,664),np.float32);x[:,:,1,0]=1
    mask=np.zeros((3,2,2),bool);mask[:,0,0]=True;mask[:,1,1]=True
    with torch.no_grad():
        logits,v=model(torch.from_numpy(x));a=logits.argmax(-1);lp=logits.log_softmax(-1).gather(-1,a.unsqueeze(-1)).squeeze(-1)
    r=np.ones((3,2),np.float32);d=np.full((3,2),2)
    b=dict(obs=x,actions=a.numpy(),old_logp=lp.numpy(),value=v.numpy(),next_value=v.numpy(),
        reward=r,terminated=np.zeros((3,2),bool),truncated=np.zeros((3,2),bool),duration=d,trainable=mask)
    b['actions'][~mask]=99;b['old_logp'][~mask]=np.nan
    before=state_digest(model);m=update(model,opt,b,cfg,np.random.default_rng(9))
    assert state_digest(model)!=before and m['trainable_samples']==int(mask.sum())
    assert np.isfinite(m['loss'])
if __name__=='__main__':test_update();print('PASS: PPO update ignores excluded BC action/log-prob samples.')
