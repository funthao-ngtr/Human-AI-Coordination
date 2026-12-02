"""Adapter to the original Task 1 reward engine, not the old RL shaping."""
from game.rewards.rewards import RewardEngine,LevelSpec,Snapshot

class BaselineReward:
    def __init__(self, level, strict=False, config=None, milestones=None):
        hard=level.difficulty in ('HARD','SUPREME')
        if strict and hard:
            raise ValueError('Task 1 requires gray gems; V3 HARD/SUPREME maps have none')
        self.engine=RewardEngine(config)
        self.spec=LevelSpec(False,{f'flower_{i}':{'fire':'red','water':'blue'}[o.owner] for i,o in enumerate(level.flowers)},milestones or {})
        self.compatibility='v3_no_gray' if hard else 'normal'
    def snapshot(self, env):
        return Snapshot(env.steps,{a:a not in env.dead_agents for a in env.players},{a:bool(getattr(p,'at_goal',False)) for a,p in env.players.items()},{a:0.0 for a in env.players},frozenset(f'flower_{i}' for i,o in enumerate(env.level.flowers) if o.collected),tuple(env.tracker.events))
    def reset(self,env):
        self.engine.reset(self.spec,self.snapshot(env))
    def step(self,env):
        return self.engine.step(self.snapshot(env))
    def history(self):
        return {'exit_claimed':{a:a in self.engine.exits for a in ('fire','water')},'best_progress':dict(self.engine.best),'claimed':sorted(self.engine.claimed)}
