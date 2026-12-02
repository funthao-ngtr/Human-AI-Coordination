"""Explicit offline verification harness. NOT an implementation of Gymnasium."""
import sys,types, pathlib
import numpy as np
root=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(root))
from playtest.rect_test_shim import Rect
print('Verification backend: offline harness; Gymnasium checker excluded')
try:import pygame
except ImportError:
    m=types.ModuleType('pygame');m.Rect=Rect;sys.modules['pygame']=m
try:import gymnasium
except ImportError:
    m=types.ModuleType('gymnasium')
    class Env:
        def reset(self,*,seed=None,options=None):self.np_random=np.random.default_rng(seed)
    class MultiDiscrete:
        def __init__(self,nvec):self.nvec=np.array(nvec)
        def contains(self,x):return x.shape==self.nvec.shape and np.issubdtype(x.dtype,np.integer) and bool(np.all((x>=0)&(x<self.nvec)))
    class Box:
        def __init__(self,low,high,shape,dtype):self.shape=shape;self.dtype=np.dtype(dtype)
        def contains(self,x):return x.shape==self.shape and x.dtype==self.dtype and bool(np.isfinite(x).all())
    class Dict:
        def __init__(self,spaces):self.spaces=spaces
        def contains(self,x):return set(x)==set(self.spaces) and all(s.contains(x[k]) for k,s in self.spaces.items())
    m.Env=Env;m.spaces=types.SimpleNamespace(MultiDiscrete=MultiDiscrete,Box=Box,Dict=Dict);sys.modules['gymnasium']=m
if __name__=='__main__':
    import pytest
    code=pytest.main(['-q',str(root/'tests/test_environment.py'),str(root/'game/rewards/test_reward.py'),str(root/'tests/test_rl_env.py'),str(root/'tests/test_sparse_logger.py'),'-k','not gymnasium_checker'])
    if code:raise SystemExit(code)
    from episode_test import run
    run(root/'results'/'environment_validation'/'episode_results.json')
