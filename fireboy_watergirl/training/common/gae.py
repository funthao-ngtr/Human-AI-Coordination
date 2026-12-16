"""Duration-aware masked GAE, independent of torch (unit-testable offline)."""
import numpy as np

def compute_gae(reward,value,next_value,terminated,truncated,duration,trainable,gamma=.995,lam=.95):
    # Shape of value, next_value and trainable: T x N x 2.
    # reward, termination and duration: T x N (team reward counted once).
    reward,value,next_value,terminated,truncated,duration,trainable=map(np.asarray,(reward,value,next_value,terminated,truncated,duration,trainable))
    if value.shape!=next_value.shape or value.shape!=trainable.shape or value.ndim!=3 or value.shape[-1]!=2:
        raise ValueError('Invalid role array shape')
    if any(x.shape!=value.shape[:2] for x in (reward,terminated,truncated,duration)):
        raise ValueError('Mismatched transition shapes')
    if np.any(duration<1) or np.any(duration>2) or np.any(terminated&truncated):
        raise ValueError('Invalid duration or termination')
    out=np.zeros_like(value,dtype=np.float32);carry=np.zeros(value.shape[1:],np.float32)
    for i in reversed(range(len(value))):
        terminal=terminated[i,:,None];done=(terminated[i]|truncated[i])[:,None];d=duration[i,:,None]
        delta=reward[i,:,None]+gamma**d*(~terminal)*next_value[i]-value[i]
        carry=(delta+(gamma*lam)**d*(~done)*carry)*trainable[i]
        out[i]=carry
    return out,out+value
