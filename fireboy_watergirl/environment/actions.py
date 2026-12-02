"""Joint action order: fire, water. One action per physics tick."""
from enum import IntEnum
import numpy as np
from gymnasium import spaces

class Action(IntEnum):
    IDLE=0; LEFT=1; RIGHT=2; JUMP=3; LEFT_JUMP=4; RIGHT_JUMP=5

AGENTS=('fire','water')

def action_space():
    return spaces.MultiDiscrete([6,6])

def decode(action, space):
    a=np.asarray(action)
    if a.shape != (2,) or not np.issubdtype(a.dtype,np.integer) or not space.contains(a):
        raise ValueError('Expected two integer actions in [0,5], ordered fire, water')
    return dict(zip(AGENTS,map(int,a)))
