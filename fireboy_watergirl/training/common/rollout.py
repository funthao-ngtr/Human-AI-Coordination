"""Two-role rollout with per-episode partner assignment and replayable resume."""
from collections import Counter
import numpy as np
import torch
from .contract import ROLES,DIM
from .partners import probability,assignment
from .models import sample

def stack(obs):
    x=np.stack([obs[a] for a in ROLES]).astype(np.float32,copy=False)
    if x.shape!=(2,DIM) or not np.isfinite(x).all() or not np.all(x[:,0]==[0,1]):raise ValueError('Invalid role observations')
    return x

class Collector:
    def __init__(self,cfg,rng,partner=None,restore=None,env_factory=None):
        self.cfg=cfg;self.rng=rng;self.partner=partner
        if env_factory is None:
            from environment.transfer_env import TransferEnv
            env_factory=TransferEnv
        self.envs=[env_factory(cfg['level']) for _ in range(cfg['n'])]
        self.obs=[None]*cfg['n'];self.live=[None]*cfg['n']
        self.ticks=0;self.decisions=0;self.ppo_samples=0;self.bc_samples=0;self.completed=0
        if restore is None:
            for i in range(cfg['n']):self.reset(i)
        else:self.restore(restore)

    def reset(self,i):
        s=int(self.rng.integers(0,2**31-1))
        x,_=self.envs[i].reset(seed=s)
        p=probability(self.cfg['schedule'],self.ticks,self.cfg['budget'])
        mask=assignment(self.rng,p)
        if not mask.all() and self.partner is None:raise RuntimeError('BC partner unavailable')
        self.obs[i]=stack(x);self.live[i]=dict(seed=s,mask=mask.tolist(),history=[],ticks=0,decisions=0,
              raw_return=0.,discounted_return=0.,cross=0,takeoff=0,components={},controls=[],p_bc=p)

    def collect(self,model):
        rows=[];ended=[]
        while len(rows)<self.cfg['rollout'] and self.ticks<self.cfg['budget']:
            x=np.stack(self.obs);m=np.asarray([s['mask'] for s in self.live],dtype=bool)
            with torch.no_grad():
                logits,values=model(torch.from_numpy(x));a=sample(logits)
                if not m.all():
                    mask=torch.from_numpy(~m)
                    a[mask]=sample(self.partner(torch.from_numpy(x)[mask]))
                logp=logits.log_softmax(-1).gather(-1,a.unsqueeze(-1)).squeeze(-1)
            acts=a.numpy();next_obs=[];r=[];t=[];q=[];dur=[]
            # Reset only after every environment has advanced. This avoids an
            # order-dependent partner schedule within one vector decision.
            pending=[]
            for i,env in enumerate(self.envs):
                ob,re,terminated,truncated,info=env.step(acts[i])
                next_obs.append(stack(ob));r.append(re);t.append(terminated);q.append(truncated)
                d=int(info['duration']);dur.append(d)
                s=self.live[i];s['history'].append(acts[i].tolist())
                s['discounted_return']+=self.cfg['gamma_tick']**s['ticks']*float(re)
                s['ticks']+=d;s['decisions']+=1;s['raw_return']+=float(info['raw_reward'])
                s['cross']+=int(info['cross']);s['takeoff']+=int(info['takeoff'])
                for k,v in info['reward_components'].items():s['components'][k]=s['components'].get(k,0.)+float(v)
                ctrl=set(s['controls'])
                for group in ('buttons','levers'):
                    ctrl.update(group+':'+o['id'] for o in info['true_state'][group] if o['active'])
                s['controls']=sorted(ctrl)
                if terminated or truncated:
                    self.completed+=1;pending.append(i)
                    row={k:v for k,v in s.items() if k!='history'}
                    row.update(outcome=info['termination_reason'],episode=self.completed,env_index=i)
                    ended.append(row)
            # Bootstrap from the *final* observation, never a reset observation.
            with torch.no_grad():
                _,nv=model(torch.from_numpy(np.stack(next_obs)))
            rows.append(dict(obs=x,actions=acts,old_logp=logp.numpy(),value=values.numpy(),
                next_value=nv.numpy(),reward=np.asarray(r,dtype=np.float32),terminated=np.asarray(t,dtype=bool),
                truncated=np.asarray(q,dtype=bool),duration=np.asarray(dur,dtype=np.int64),trainable=m))
            self.ticks+=sum(dur);self.decisions+=len(dur);self.ppo_samples+=int(m.sum());self.bc_samples+=int((~m).sum())
            self.obs=next_obs
            for i in pending:self.reset(i)
        if not rows:raise RuntimeError('No rollout collected')
        return {k:np.stack([r[k] for r in rows]) for k in rows[0]},ended

    def snapshot(self):
        return dict(ticks=self.ticks,decisions=self.decisions,ppo_samples=self.ppo_samples,
            bc_samples=self.bc_samples,completed=self.completed,live=self.live,
            obs=torch.from_numpy(np.stack(self.obs)),states=[e.state for e in self.envs])

    def restore(self,state):
        for k in ('ticks','decisions','ppo_samples','bc_samples','completed'):setattr(self,k,state[k])
        if len(state['live'])!=len(self.envs):raise ValueError('Checkpoint vector size mismatch')
        self.live=state['live']
        for i,env in enumerate(self.envs):
            s=self.live[i];o,_=env.reset(seed=s['seed']);elapsed=0
            for a in s['history']:
                o,_,t,q,info=env.step(a);elapsed+=int(info['duration'])
                if t or q:raise RuntimeError('Replay ended an in-flight episode')
            x=stack(o)
            if elapsed!=s['ticks'] or not np.array_equal(x,state['obs'][i].numpy()) or env.state!=state['states'][i]:
                raise RuntimeError('In-flight checkpoint replay divergence')
            self.obs[i]=x

    def close(self):
        for e in self.envs:e.close()
