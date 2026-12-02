"""Gymnasium environment: centralized joint action and shared scalar reward."""
import gymnasium as gym
from game_engine.player import Player
from .actions import action_space,decode
from .observations import observation_space,encode
from .mechanics import Mechanics
from .levels import load_level
from .state import true_state
from .rewards import BaselineReward
from .milestones import MilestoneTracker

class FireWaterEnv(gym.Env,Mechanics):
    metadata={'render_modes':[],'render_fps':60}
    def __init__(self,level_id=1,max_steps=3600,strict_reward=False,reward_config=None):
        if type(max_steps) is not int or max_steps<=0:raise ValueError('max_steps must be positive integer')
        self.level_id=level_id;self.max_steps=max_steps;self.strict_reward=strict_reward;self.reward_config=reward_config
        self.action_space=action_space();self.observation_space=observation_space();self.render_mode=None
        self.done=True
    def reset(self,*,seed=None,options=None):
        super().reset(seed=seed)
        level_id=(options or {}).get('level_id',self.level_id)
        level=load_level(level_id)
        tracker=MilestoneTracker(level)
        baseline=BaselineReward(level,self.strict_reward,self.reward_config,tracker.spec)
        self.level_id=level_id;self.level=level;self.baseline=baseline;self.tracker=tracker
        self.players={'fire':Player(*level.fire_spawn,(247,126,108),'Fireboy','fire'),'water':Player(*level.water_spawn,(116,180,242),'Watergirl','water')}
        self.steps=0;self.deaths=0;self.dead_agents=set();self.done=False;self.success=False
        self._safe={a:(p.rect.x,p.rect.y) for a,p in self.players.items()}
        self.baseline.reset(self)
        return self._output()
    def get_true_state(self):
        s=true_state(self.level,self.players,self.steps,self.done,self.success,self.deaths)
        s['dead_agents']=sorted(self.dead_agents);s['reward_history']=self.baseline.history();s['milestone_history']=self.tracker.history()
        return s
    def _output(self):
        s=self.get_true_state()
        return encode(s,self.max_steps),{'true_state':s,'reward_mode':self.baseline.compatibility,'reward_shaping':'v3_verified_milestones_zero_route_progress'}
    def step(self,action):
        if self.done:raise RuntimeError('Call reset before step or after episode end')
        actions=decode(action,self.action_space)
        self.steps+=1
        terminated,truncated=self.advance(actions)
        result=self.baseline.step(self)
        assert result.done==terminated
        obs,info=self._output()
        info.update(reward_breakdown=result.components,agent_rewards=result.rewards,grade=result.grade,termination_reason='success' if self.success else 'death' if terminated else 'timeout' if truncated else None)
        return obs,float(result.total),bool(terminated),bool(truncated),info
