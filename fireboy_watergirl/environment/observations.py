"""Shared world observation with agent identity; fixed float32 vector.

No claim of Markov sufficiency: detector history is available in info.true_state.
"""
import numpy as np
from gymnasium import spaces
from .actions import AGENTS

GROUPS=('platforms','hazards','buttons','levers','doors','elevators','crates','flowers','goals')
OWNERS={None:0,'any':0,'fire':1,'water':2,'lava':3,'acid':4}
MAX_OBJECTS=128
OBJECT_FEATURES=15
PLAYER_FEATURES=12
SIZE=8+2*PLAYER_FEATURES+MAX_OBJECTS*OBJECT_FEATURES


def observation_space():
    return spaces.Dict({a:spaces.Box(-np.inf,np.inf,shape=(SIZE,),dtype=np.float32) for a in AGENTS})


def encode(s,max_steps):
    world=s['world']; w=world['width'];h=world['height']
    def geom(r):return [r[0]/w,r[1]/h,r[2]/w,r[3]/h]
    objects=[(kind,k,i,{'rect':o} if isinstance(o,list) else o)
             for kind,k in enumerate(GROUPS,1) for i,o in enumerate(s[k])]
    if len(objects)>MAX_OBJECTS:raise ValueError('Too many objects')
    target_slots={o['id']:(i+1)/MAX_OBJECTS for i,(_,k,_,o) in enumerate(objects) if k in ('doors','elevators')}
    claimed=set(s['reward_history']['claimed']); rows=[]
    for kind,k,i,o in objects:
        targets=o.get('targets',[])
        if len(targets)>1:raise ValueError('V3 observation supports one target per control')
        target=targets[0] if targets else None
        mode=s['target_modes'].get(target or o.get('id'))
        milestone_id={'hazards':f'hazard:{i}','doors':f"door:{o.get('id')}",'elevators':f"lift:{o.get('id')}"}.get(k)
        rows.append(geom(o['rect'])+[kind/9,OWNERS.get(o.get('owner',o.get('type')),0)/4,
            float(o.get('active',o.get('collected',False))),float(o.get('open_fraction',0)),
            float(o.get('start_y',0))/h,float(o.get('end_y',0))/h,
            o.get('required_players',0)/2,float(o.get('on_direction',0)),target_slots.get(target,0),
            float(mode=='all'),float(milestone_id in claimed)])
    rows += [[0.]*OBJECT_FEATURES for _ in range(MAX_OBJECTS-len(rows))]
    players=[]
    for a in AGENTS:
        p=s['players'][a]
        players += geom(p['rect'])+[p['vx']/5,p['vy']/12.5,float(p['on_ground']),float(p['jump_held']),
            float(p['at_goal']),float(s['reward_history']['exit_claimed'][a]),float(a not in s['dead_agents']),float(p['input_locked'])]
    return {a:np.asarray([i,s['level_id']/10,s['step']/max_steps,w/2000,h/2000,world['ground_y']/h,max_steps/3600,float(s['done'])]+players+[v for row in rows for v in row],dtype=np.float32) for i,a in enumerate(AGENTS)}
