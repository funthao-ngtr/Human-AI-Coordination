"""Headless, simplified two-agent RL simulation.

Uses the original Level/Player/object definitions, but implements a separate
physics step. It is NOT verified frame-identical with game/main.py. Intended
for inspecting state, prototyping policies, and reward experiments.
"""
from game_engine.level import Level
from game_engine.player import Player
from ..state import true_state
from .observation import observation
from .reward import RewardConfig, compute_reward

class FireWaterEnv:
    ACTIONS = {0:"idle", 1:"left", 2:"right", 3:"jump", 4:"left_jump", 5:"right_jump"}

    def __init__(self, level_id=1, max_steps=3600, observation_mode="shared", reward_config=None):
        self.level_id=level_id
        self.max_steps=max_steps
        self.observation_mode=observation_mode
        self.reward_config=reward_config or RewardConfig()
        self.reset()

    def reset(self, *, level_id=None, seed=None):
        if level_id is not None: self.level_id=int(level_id)
        self.level=Level(self.level_id)
        self.players={
            "fire":Player(*self.level.fire_spawn,(247,126,108),"Fireboy","fire"),
            "water":Player(*self.level.water_spawn,(116,180,242),"Watergirl","water"),
        }
        self.steps=0;self.deaths=0;self.done=False;self.success=False
        self._safe={name:tuple((p.rect.x,p.rect.y)) for name,p in self.players.items()}
        state=self.get_true_state()
        return observation(state,self.observation_mode),{"true_state":state}

    def get_true_state(self):
        return true_state(self.level,self.players,self.steps,self.done,self.success,self.deaths)

    def get_observation(self):
        return observation(self.get_true_state(),self.observation_mode)

    def _active(self, target):
        states=[o.active for o in (self.level.buttons+self.level.levers) if target in o.target_ids]
        return (all(states) if self.level.target_modes.get(target)=="all" else any(states)) if states else False

    def _move(self,p,move,jump):
        dx=p.read_input(move<0,move>0,jump)
        p.current_dx=dx
        p.rect.x=max(0,min(self.level.width-p.rect.width,p.rect.x+dx))
        blockers=[x.rect for x in self.level.platforms+self.level.doors+self.level.elevators+self.level.crates]
        for r in blockers:
            if p.rect.colliderect(r):
                if dx>0:p.rect.right=r.left
                elif dx<0:p.rect.left=r.right
        p.pos_x=float(p.rect.x)
        old=p.rect.copy()
        p.apply_gravity();p.pos_y+=p.vy;p.rect.y=round(p.pos_y)
        p.on_ground=False
        if p.vy>=0:
            hits=[r for r in blockers if old.bottom<=r.top and p.rect.bottom>=r.top and p.rect.right>r.left and p.rect.left<r.right]
            if hits:
                p.rect.bottom=min(r.top for r in hits);p.vy=0;p.on_ground=True
        else:
            hits=[r for r in blockers if old.top>=r.bottom and p.rect.top<=r.bottom and p.rect.right>r.left and p.rect.left<r.right]
            if hits:p.rect.top=max(r.bottom for r in hits);p.vy=0
        if p.rect.bottom>=self.level.ground_y:p.rect.bottom=self.level.ground_y;p.vy=0;p.on_ground=True
        p.pos_y=float(p.rect.y)

    def step(self, actions):
        if self.done: raise RuntimeError("Episode ended; call reset()")
        if not isinstance(actions,dict):raise TypeError("actions must be {'fire': action, 'water': action}")
        for key in ('fire','water'):
            if actions.get(key,0) not in self.ACTIONS:raise ValueError(f"Invalid {key} action")
        before=self.get_true_state()
        self.steps+=1
        old_x={k:p.rect.x for k,p in self.players.items()}
        for name,p in self.players.items():
            a=actions.get(name,0)
            self._move(p, (-1 if a in (1,4) else 1 if a in (2,5) else 0), a in (3,4,5))
        movement={p:p.rect.x-old_x[name] for name,p in self.players.items()}
        for button in self.level.buttons:button.update(list(self.players.values()),self.level.crates)
        for lever in self.level.levers:lever.update(list(self.players.values()),movement)
        for elevator in self.level.elevators:
            prev=elevator.rect.copy();dy=elevator.update(self._active(elevator.target_id))
            for p in self.players.values():
                if abs(p.rect.bottom-prev.top)<=4 and p.rect.right>prev.left and p.rect.left<prev.right:
                    p.rect.y+=dy;p.pos_y=float(p.rect.y)
        for door in self.level.doors:door.update(self._active(door.target_id))
        for flower in self.level.flowers:
            if not flower.collected and any(p.element==flower.owner and p.rect.colliderect(flower.rect) for p in self.players.values()):flower.collected=True
        for name,p in self.players.items():
            hazard=any(p.rect.colliderect(h.rect) and (h.type=='acid' or (h.type=='water' and name=='fire') or (h.type=='lava' and name=='water')) for h in self.level.hazards)
            if hazard:
                self.deaths+=1
            elif p.on_ground:self._safe[name]=(p.rect.x,p.rect.y)
        at_goal={name:any(p.rect.colliderect(ex.rect) for ex in self.level.exits if ex.element==name) for name,p in self.players.items()}
        for name,p in self.players.items():p.at_goal=at_goal[name]
        self.success=all(at_goal.values()) and self.deaths == 0
        terminated=self.success or self.deaths > 0
        truncated=self.steps>=self.max_steps and not terminated
        self.done=terminated or truncated
        after=self.get_true_state()
        reward,details=compute_reward(before,after,self.reward_config)
        return observation(after,self.observation_mode),reward,terminated,truncated,{"true_state":after,"reward_breakdown":details}
