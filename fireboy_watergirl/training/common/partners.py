"""Native counterpart of RLlib's per-episode partner population/mapping."""
import numpy as np

def probability(points,ticks,budget):
    x=np.asarray(points,dtype=float)
    if x.ndim!=2 or x.shape[1]!=2 or len(x)<2 or x[0,0]!=0 or x[-1,0]!=1 or np.any(np.diff(x[:,0])<=0) or np.any((x[:,1]<0)|(x[:,1]>1)) or budget<=0:
        raise ValueError('Invalid BC schedule')
    return float(np.interp(np.clip(ticks/budget,0,1),x[:,0],x[:,1]))

def assignment(rng,p):
    """True = trainable PPO role, False = frozen BC role. Never BC/BC."""
    roles=np.ones(2,dtype=bool)
    if rng.random()<p:roles[int(rng.integers(2))]=False
    return roles
