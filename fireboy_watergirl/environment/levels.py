"""Load the Task 2 JSON snapshots directly, without regenerating map geometry."""
import json
from pathlib import Path
from types import SimpleNamespace
from game_engine.objects import Platform,Hazard,PressureButton,Lever,Door,Elevator,StoneCrate,Flower,ExitDoor

LEVEL_DIR=Path(__file__).resolve().parents[1]/'game'/'levels'

def read_level(level_id):
    if type(level_id) is not int or not 1<=level_id<=10:
        raise ValueError('level_id must be an integer in 1..10')
    return json.loads((LEVEL_DIR/f'level_{level_id:02}.json').read_text(encoding='utf-8'))

def load_level(level_id):
    d=read_level(level_id)
    l=SimpleNamespace(number=level_id, **d['world'], fire_spawn=d['spawns']['fire'], water_spawn=d['spawns']['water'], difficulty=d['difficulty'], split=d['split'], target_modes=d['target_modes_resolved'])
    l.platforms=[Platform(*x) for x in d['platforms']]
    l.hazards=[Hazard(*x['rect'][:3],x['type'],x['rect'][3]) for x in d['hazards']]
    l.buttons=[PressureButton(x['id'],*x['rect'][:2],x['color'],x['targets'],*x['rect'][2:],owner=x['owner'],required_players=x['required_players'],allow_crate=x['allow_crate']) for x in d['buttons']]
    l.levers=[Lever(x['id'],*x['rect'][:2],x['color'],x['targets'],owner=x['owner'],required_players=x['required_players'],on_direction=x['on_direction']) for x in d['levers']]
    l.doors=[Door(x['id'],*x['rect'],x['color'],speed=x['speed']) for x in d['doors']]
    l.elevators=[Elevator(x['id'],x['rect'][0],x['start_y'],x['end_y'],*x['rect'][2:],color_name=x['color'],speed=x['speed']) for x in d['elevators']]
    l.crates=[StoneCrate(*x['rect'][:3]) for x in d['crates']]
    l.flowers=[Flower(*x['rect'][:2],x['owner']) for x in d['flowers']]
    l.exits=[ExitDoor(*x['rect'][:2],x['owner'],*x['rect'][2:]) for x in d['goals']]
    if l.crates: raise ValueError('V3 dynamics do not support moving crates')
    return l
