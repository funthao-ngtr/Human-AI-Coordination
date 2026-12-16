"""Common native full-spawn evaluation. No training or optimizer in this module."""
from collections import Counter
import numpy as np
import torch
from training.common.models import sample
from training.common.rollout import stack
from training.common.contract import ROLES,GAMMA

def evaluate(model,level,episodes,seed,mode='stochastic',partner=None,ppo_role=None,human_only=False):
    from environment.transfer_env import TransferEnv
    if episodes<=0 or ppo_role not in (None,'fire','water') or (partner is not None)!=(ppo_role is not None):
        raise ValueError('Invalid evaluation pairing')
    env=TransferEnv(level);rng=torch.Generator(device='cpu').manual_seed(seed);rows=[]
    try:
        model.eval()
        for i in range(episodes):
            obs,_=env.reset(seed=seed+i);ticks=0;raw=disc=0.;cross=takeoff=0;controls=set();parts=Counter();counts=np.zeros((2,6),int)
            while not env.done:
                x=torch.from_numpy(stack(obs))
                with torch.no_grad():
                    logits=model(x) if human_only else model(x)[0]
                    if partner is not None:
                        j=1-ROLES.index(ppo_role);logits[j]=partner(x[j:j+1])[0]
                    a=sample(logits,mode,rng).numpy()
                counts[0,a[0]]+=1;counts[1,a[1]]+=1
                obs,r,t,q,info=env.step(a);disc+=GAMMA**ticks*r
                ticks+=int(info['duration']);raw+=float(info['raw_reward']);cross+=info['cross'];takeoff+=info['takeoff']
                parts.update(info['reward_components'])
                for g in ('buttons','levers'):controls.update(g+':'+o['id'] for o in info['true_state'][g] if o['active'])
            rows.append(dict(episode=i,seed=seed+i,outcome=info['termination_reason'],ticks=ticks,raw_return=raw,discounted_return=disc,
                cross=cross,takeoff=takeoff,controls=sorted(controls),reward_components=dict(parts),action_counts=counts.tolist()))
    finally:env.close()
    c=Counter(r['outcome'] for r in rows);assert sum(c.values())==episodes
    metrics=dict(episodes=episodes,seed_base=seed,mode=mode,level=level,ppo_role=ppo_role,
        **{k:c[k] for k in ('success','death','timeout')},**{k+'_rate':c[k]/episodes for k in ('success','death','timeout')},
        mean_ticks=float(np.mean([r['ticks'] for r in rows])),mean_raw_return=float(np.mean([r['raw_return'] for r in rows])),
        mean_discounted_return=float(np.mean([r['discounted_return'] for r in rows])),
        crossings=sum(r['cross'] for r in rows),takeoffs=sum(r['takeoff'] for r in rows),
        controls=dict(Counter(k for r in rows for k in r['controls'])),action_counts=np.sum([r['action_counts'] for r in rows],axis=0).tolist())
    return metrics,rows
