"""One native interface for PPO-SP, PPO-BC and policy evaluation.
Legacy FireWaterEnv remains available for original human-data parity.
"""
import numpy as np
import gymnasium as gym
from gymnasium import spaces
from .env import FireWaterEnv
from .actions import decode
from .observations import encode as legacy_encode
from .transfer_features import AGENTS, GAMMA, LAMBDA, REPEAT, HORIZON, GENERAL_SIZE, History, encode
from .transfer_reward import H1NHistory

LEVELS=tuple(range(1,9))

class _StateOnly(FireWaterEnv):
    # Identical to the pilot fast native path: do not change physics/legacy reward.
    def _output(self):
        return None, {'true_state':self.get_true_state(), 'reward_mode':self.baseline.compatibility}

class TransferEnv(gym.Env):
    """Dict{fire,water}: float32[664]; MultiDiscrete([6,6]); shared H1N reward.
    Each decision holds both actions for up to 2 ticks. Return is discounted within
    the decision. The info field supplies raw components, duration and gamma**duration.
    """
    metadata={'render_modes':[], 'render_fps':60}

    def __init__(self, level_id=1):
        if type(level_id) is not int or level_id not in LEVELS:
            raise ValueError("H1N scope: integer levels 1–8")
        self.level_id=level_id
        self.max_steps=HORIZON
        self.action_space=spaces.MultiDiscrete([6,6])
        self.observation_space=spaces.Dict({a:spaces.Box(-np.inf,np.inf,(GENERAL_SIZE,),np.float32) for a in AGENTS})
        self.native=_StateOnly(level_id=level_id,max_steps=HORIZON)
        self.render_mode=None
        self.done=True

    def reset(self, *, seed=None, options=None):
        if options and options.get('level_id',self.level_id)!=self.level_id:
            raise ValueError("A transfer environment has one fixed layout")
        super().reset(seed=seed)
        _, info=self.native.reset(seed=seed)
        self.state=info['true_state']
        self.history=History(self.state)
        self.shaping=H1NHistory(self.state)
        self.done=False
        return self.observe(), {'true_state':self.state,'duration':0,'physics_ticks':0}

    def observe(self):
        data=encode(self.state,self.history,'general')
        return dict(zip(AGENTS,data))

    def legacy_observe(self):
        """For dataset parity checks only, not input to a 664-dimensional model."""
        return legacy_encode(self.state,HORIZON)

    def _tick(self, action):
        """Exact single-tick H1N transition, used for human replay verification."""
        if self.done: raise RuntimeError("Reset required")
        decode(action,self.action_space)
        old=self.state
        _, legacy, terminated, truncated, info=self.native.step(np.asarray(action,dtype=np.int64))
        new=info['true_state']
        _, cross, take, parts=self.history.update(old,new,action,self.native.tracker.events,'general')
        parts.update(self.shaping.update(old,new))
        self.state=new
        self.done=bool(terminated or truncated)
        return float(sum(parts.values())), bool(terminated), bool(truncated), dict(
            true_state=new, reward_components=parts, legacy_reward=float(legacy),
            cross=int(cross.sum()), takeoff=int(take.sum()),
            termination_reason=info['termination_reason'])

    def step(self, action):
        decode(action,self.action_space)
        if self.done: raise RuntimeError("Reset required")
        reward=0.; original=0.; components={}; legacy=0.; cross=take=0
        for i in range(REPEAT):
            r,t,q,info=self._tick(action)
            reward+=GAMMA**i*r;original+=r;legacy+=info['legacy_reward']
            for k,v in info['reward_components'].items():components[k]=components.get(k,0.)+v
            cross+=info['cross'];take+=info['takeoff']
            if t or q: break
        duration=i+1
        info.update(duration=duration, physics_ticks=self.state['step'],
            discount=GAMMA**duration, trace_discount=(GAMMA*LAMBDA)**duration,
            raw_reward=original, reward_components=components,
            cross=cross,takeoff=take,legacy_reward=legacy)
        return self.observe(),float(reward),t,q,info

    def close(self):
        self.native.close()
