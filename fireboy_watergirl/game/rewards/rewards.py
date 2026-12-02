"""Independent shared reward engine; game adapter supplies verified snapshots."""
from dataclasses import dataclass, field
from pathlib import Path
from math import isfinite
from typing import Mapping

@dataclass(frozen=True)
class Milestone:
    kind: str  # subgoal, interaction, cooperation
    id: str    # canonical level objective ID, never a timestamp
    actors: tuple[str, ...]

@dataclass(frozen=True)
class Snapshot:
    tick: int
    alive: Mapping[str, bool]
    exits: Mapping[str, bool]  # currently at own correct exit, not sticky
    progress: Mapping[str, float]  # route progress [0,1], not Euclidean distance
    collected: frozenset[str] = frozenset()  # cumulative gem IDs
    events: tuple[Milestone, ...] = ()  # verified outcomes in this transition
    retry: bool = False  # explicit Retry or engine-confirmed failure

@dataclass(frozen=True)
class LevelSpec:
    hard: bool
    gems: Mapping[str, str]  # id -> red/blue/gray
    milestones: Mapping[str, str] = field(default_factory=dict)  # id -> kind

@dataclass(frozen=True)
class RewardResult:
    total: float
    rewards: dict[str, float]
    components: dict[str, float]
    done: bool
    grade: str | None


def load_config(path=None):
    import yaml
    with open(path or Path(__file__).with_name('reward_config.yaml'), encoding='utf-8') as f:
        return yaml.safe_load(f)

class RewardEngine:
    agents = ('fire', 'water')
    positive = ('progress','subgoal','interaction','cooperation','exit','gem_budget','gray_first','success','perfect')
    negative = ('death','retry')

    def __init__(self, config=None):
        self.w = dict(load_config() if config is None else config)
        if set(self.w) != set(self.positive + self.negative):
            raise ValueError('Invalid config keys')
        if any(not isfinite(v) for v in self.w.values()) or any(self.w[k]<0 for k in self.positive) or any(self.w[k]>=0 for k in self.negative):
            raise ValueError('Invalid reward weights')
        self.spec = None
        self.done = True

    def _validate(self, s):
        for m in (s.alive,s.exits,s.progress):
            if set(m) != set(self.agents): raise ValueError('Expected fire and water')
        if any(not isfinite(p) or not 0<=p<=1 for p in s.progress.values()): raise ValueError('Progress out of range')
        if not s.collected <= self.spec.gems.keys(): raise ValueError('Unknown gem')
        for e in s.events:
            if self.spec.milestones.get(e.id) != e.kind or not e.actors or not set(e.actors)<=set(self.agents): raise ValueError('Invalid milestone')
            if e.kind=='cooperation' and set(e.actors)!=set(self.agents): raise ValueError('Cooperation requires both agents')

    def reset(self, spec, initial):
        if any(t not in ('red','blue','gray') for t in spec.gems.values()): raise ValueError('Invalid gem type')
        if spec.hard and 'gray' not in spec.gems.values(): raise ValueError('Hard level needs gray gem')
        if any(k not in ('subgoal','interaction','cooperation') for k in spec.milestones.values()): raise ValueError('Invalid milestone type')
        self.spec = LevelSpec(spec.hard, dict(spec.gems), dict(spec.milestones))
        self._validate(initial)
        if not all(initial.alive.values()) or initial.retry or all(initial.exits.values()): raise ValueError('Initial state must be nonterminal')
        self.tick = initial.tick
        self.best = dict(initial.progress)
        self.gems = set(initial.collected)
        self.exits = {a for a in self.agents if initial.exits[a]}
        self.claimed = {e.id for e in initial.events}
        self.done = False

    def step(self, s):
        if self.done: raise RuntimeError('Reset before step or after termination')
        self._validate(s)
        if s.tick != self.tick+1: raise ValueError('Expected consecutive ticks')
        if not self.gems <= s.collected: raise ValueError('Collected gems must be cumulative')
        c = {k:0.0 for k in self.positive+self.negative}
        grade = None
        gray = any(self.spec.gems[g]=='gray' for g in s.collected)
        both = all(s.exits.values())
        # Death and failure dominate; no positive credit on failed transitions.
        if not all(s.alive.values()):
            c['death'] = self.w['death']; grade = 'Retry'
        elif s.retry or (both and self.spec.hard and not gray):
            c['retry'] = self.w['retry']; grade = 'Retry'
        else:
            for a in self.agents:
                c['progress'] += self.w['progress'] * max(0,s.progress[a]-self.best[a])/2
                self.best[a] = max(self.best[a],s.progress[a])
                if s.exits[a] and a not in self.exits:
                    c['exit'] += self.w['exit']; self.exits.add(a)
            new = s.collected-self.gems
            if self.spec.gems:
                c['gem_budget'] = self.w['gem_budget']*len(new)/len(self.spec.gems)
            if gray and not any(self.spec.gems[g]=='gray' for g in self.gems): c['gray_first']=self.w['gray_first']
            for e in s.events:
                if e.id not in self.claimed:
                    c[e.kind] += self.w[e.kind]; self.claimed.add(e.id)
            if both:
                c['success']=self.w['success']
                perfect = gray if self.spec.hard else s.collected==self.spec.gems.keys()
                if perfect: c['perfect']=self.w['perfect']
                grade='Perfect' if perfect else 'Good'
        self.tick=s.tick; self.gems=set(s.collected); self.done=grade is not None
        total=sum(c.values())
        return RewardResult(total, {a:total for a in self.agents}, c, self.done, grade)
