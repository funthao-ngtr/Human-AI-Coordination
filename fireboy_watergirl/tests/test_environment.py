import numpy as np
import pytest
from environment.env import FireWaterEnv
from environment.levels import read_level

@pytest.mark.parametrize('level',range(1,11))
def test_reset_and_step(level):
    e=FireWaterEnv(level,max_steps=2);o,i=e.reset(seed=3)
    assert e.observation_space.contains(o) and i['true_state']['level_id']==level
    assert i['true_state']['world']==read_level(level)['world']
    assert i['true_state']['step']==0
    o,r,t,u,i=e.step([0,0]);assert e.observation_space.contains(o) and not t and not u and r==0
    o,r,t,u,i=e.step([0,0]);assert not t and u and r==0
    with pytest.raises(RuntimeError):e.step([0,0])
    _,j=e.reset(seed=3);assert j['true_state']['step']==0 and not j['true_state']['done']

@pytest.mark.parametrize('action',[[6,0],[-1,0],[0.5,0],[0],{'fire':0,'water':0}])
def test_invalid_action(action):
    e=FireWaterEnv();e.reset()
    with pytest.raises(ValueError):e.step(action)
    assert e.steps==0

def test_movement_and_jump():
    e=FireWaterEnv();e.reset();e.step([0,0]);p=e.players['fire'];x,y=p.rect.x,p.rect.y
    e.step([5,0]);assert p.rect.x==x+5 and p.rect.y<y
    assert e.players['water'].rect.x==140

def test_death_priority():
    e=FireWaterEnv(max_steps=1);e.reset();h=e.level.hazards[0];e.players['fire'].teleport((h.rect.x+5,h.rect.y-5),False)
    _,r,t,u,i=e.step([0,0]);assert (r,t,u)==(-30.,True,False) and i['grade']=='Retry'

def test_collect_correct_color_once():
    e=FireWaterEnv();e.reset();f=e.level.flowers[0]
    e.players['water'].teleport((f.rect.x,f.rect.y),False);_,r,*_=e.step([0,0]);assert r==0 and not f.collected
    e.players['fire'].teleport((f.rect.x,f.rect.y),False);_,r,*_=e.step([0,0]);assert r==1 and f.collected
    _,r,*_=e.step([0,0]);assert r==0

def test_exit_and_win():
    e=FireWaterEnv();e.reset();f,w=e.level.exits
    e.players['fire'].teleport((f.rect.x,f.rect.y+20),False)
    _,r,t,u,_=e.step([0,0]);assert r==3 and not t
    e.players['water'].teleport((w.rect.x,w.rect.y+20),False)
    _,r,t,u,i=e.step([0,0]);assert r==33 and t and not u and i['grade']=='Good'

def test_strict_reward():
    with pytest.raises(ValueError,match='gray'):FireWaterEnv(5,strict_reward=True).reset()

def test_switch_level_and_seed():
    e=FireWaterEnv();o,_=e.reset(seed=8,options={'level_id':10});p,_=e.reset(seed=8);assert all(np.array_equal(o[a],p[a]) for a in o)

def test_gymnasium_checker():
    from gymnasium.utils.env_checker import check_env
    check_env(FireWaterEnv(),skip_render_check=True)

def test_button_door_cooperation():
    e=FireWaterEnv(5);e.reset();b=e.level.buttons[0];door=e.level.doors[0]
    e.players['fire'].teleport((b.rect.x,b.rect.bottom-42),False)
    for _ in range(20):e.step([0,0])
    assert b.active and door.rect.height==0
    e.players['fire'].teleport((80,e.level.ground_y-42),False)
    for _ in range(20):e.step([0,0])
    assert not b.active and door.rect.height==door.full_height

def test_lever_owner_and_gate():
    e=FireWaterEnv(3);e.reset();lever=e.level.levers[0]
    e.players['water'].teleport((lever.base_rect.x,lever.base_rect.bottom-42),False)
    e.step([0,2]);assert not lever.active
    e.players['fire'].teleport((lever.base_rect.x,lever.base_rect.bottom-42),False)
    e.step([2,0]);assert lever.active
    door=next(d for d in e.level.doors if d.target_id in lever.target_ids)
    for _ in range(20):e.step([0,0])
    assert door.rect.height==0

def test_elevator_carry():
    e=FireWaterEnv(7);e.reset();lift=e.level.elevators[0]
    lever=next(l for l in e.level.levers if lift.target_id in l.target_ids)
    actor=lever.owner if lever.owner in e.players else 'fire';other='water' if actor=='fire' else 'fire'
    e.players[actor].teleport((lever.base_rect.x,lever.base_rect.bottom-42),False)
    e.players[other].teleport((lift.rect.x,lift.rect.top-42),False)
    old=lift.rect.y
    e.step([2 if a==actor else 0 for a in ('fire','water')])
    assert lever.active and lift.rect.y!=old
    assert e.players[other].rect.bottom==lift.rect.top


def test_hazard_milestone_requires_crossing_and_is_once():
    e=FireWaterEnv(1);e.reset();hazard=e.level.hazards[1];p=e.players['fire']
    p.teleport((hazard.rect.left-p.rect.width-5,hazard.rect.bottom-p.rect.height),False)
    _,_,_,_,i=e.step([0,0]);assert i['reward_breakdown']['subgoal']==0
    total=0
    for _ in range(30):
        _,_,t,u,i=e.step([2,0]);assert not (t or u);total+=i['reward_breakdown']['subgoal']
    assert total==1
    for _ in range(30):
        _,_,_,_,i=e.step([1,0]);assert i['reward_breakdown']['subgoal']==0


def test_button_reward_only_after_supported_passage():
    e=FireWaterEnv(5);e.reset();b=e.level.buttons[0];door=e.level.doors[0]
    e.players['fire'].teleport((b.rect.x,b.rect.bottom-42),False)
    e.players['water'].teleport((door.rect.x-35,e.level.ground_y-42),False)
    for _ in range(20):
        _,_,_,_,i=e.step([0,0]);assert i['reward_breakdown']['cooperation']==0
    total=0
    for _ in range(16):
        _,_,_,_,i=e.step([0,2]);total+=i['reward_breakdown']['cooperation']
    assert total==2
    for _ in range(16):
        _,_,_,_,i=e.step([0,1]);assert i['reward_breakdown']['cooperation']==0


def test_lever_reward_only_after_gate_used():
    e=FireWaterEnv(3);e.reset();l=e.level.levers[0]
    e.players['fire'].teleport((l.base_rect.x,l.base_rect.bottom-42),False)
    _,_,_,_,i=e.step([2,0]);assert l.active and i['reward_breakdown']['interaction']==0
    d=next(d for d in e.level.doors if d.target_id in l.target_ids)
    e.players['water'].teleport((d.rect.x-35,e.level.ground_y-42),False)
    for _ in range(20):
        _,_,_,_,i=e.step([0,0]);assert i['reward_breakdown']['interaction']==0
    total=0
    for _ in range(16):
        _,_,_,_,i=e.step([0,2]);total+=i['reward_breakdown']['interaction']
    assert total==0.5


def test_lift_reward_only_at_destination():
    e=FireWaterEnv(7);e.reset();lift=e.level.elevators[0];l=e.level.levers[0]
    e.players['fire'].teleport((l.base_rect.x,l.base_rect.bottom-42),False)
    e.players['water'].teleport((lift.rect.x,lift.rect.top-42),False)
    _,_,_,_,i=e.step([2,0]);assert i['reward_breakdown']['cooperation']==0
    total=0
    for _ in range(30):
        _,_,_,_,i=e.step([0,0]);total+=i['reward_breakdown']['cooperation']
        if lift.rect.y!=lift.end_y:assert i['reward_breakdown']['cooperation']==0
    assert lift.rect.y==lift.end_y and total==2


def test_wrong_exit_and_reset_reward_history():
    e=FireWaterEnv(1);e.reset();f,w=e.level.exits
    e.players['fire'].teleport((w.rect.x,w.rect.y+20),False)
    _,r,t,u,i=e.step([0,0]);assert r==0 and not (t or u)
    e.players['fire'].teleport((f.rect.x,f.rect.y+20),False)
    _,r,t,u,i=e.step([0,0]);assert r==3
    e.players['fire'].teleport((80,e.level.ground_y-42),False);e.step([0,0])
    e.players['fire'].teleport((f.rect.x,f.rect.y+20),False)
    _,r,t,u,i=e.step([0,0]);assert r==0
    _,i=e.reset();assert not any(i['true_state']['reward_history']['exit_claimed'].values())
    assert not i['true_state']['reward_history']['claimed']


@pytest.mark.parametrize('level', [1,2,4,6,7,9,10])
def test_incompatible_hazards_on_each_applicable_level(level):
    e=FireWaterEnv(level);e.reset()
    for h in e.level.hazards:
        victims=('fire','water') if h.type=='acid' else ('fire',) if h.type=='water' else ('water',)
        for a in victims:
            e.reset();p=e.players[a];p.teleport((h.rect.x+5,h.rect.y-5),False)
            _,r,t,u,i=e.step([0,0]);assert r==-30 and t and not u
            assert a in i['true_state']['dead_agents']


def test_unattributed_open_door_does_not_pay():
    # A mechanically forced opening without observed partner support must not earn credit.
    e=FireWaterEnv(5);e.reset();d=e.level.doors[0]
    e.players['water'].teleport((d.rect.x-35,e.level.ground_y-42),False)
    total=0
    for _ in range(16):
        d.panel_y=d.open_y;d._sync_visible_rect()
        _,_,_,_,i=e.step([0,2]);total+=i['reward_breakdown']['cooperation']
    assert total==0
