"""Replay successful V3 joint action traces without modifying the game state."""
import argparse, json, sys, types
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('game_root',type=Path)
p.add_argument('--rect-shim',action='store_true')
a=p.parse_args()
root=a.game_root.resolve();sys.path.insert(0,str(root))
if a.rect_shim:
    sys.path.insert(0,str(root/'playtest'))
    from rect_test_shim import Rect
    m=types.ModuleType('pygame');m.Rect=Rect;sys.modules['pygame']=m
from environment.legacy.firewater_env import FireWaterEnv
records=json.loads(Path(__file__).with_name('validation_runs.json').read_text())
failures=[]
for row in records['levels']:
    e=FireWaterEnv(row['level'],max_steps=records['max_steps'])
    terminated=truncated=False
    for fire,water in row['actions']:
        _,_,terminated,truncated,_=e.step({'fire':fire,'water':water})
        if terminated or truncated:break
    ok=e.success and terminated and not truncated and e.deaths==0 and e.steps==row['steps']
    print(f"Level {row['level']:02}: {'PASS' if ok else 'FAIL'}; steps={e.steps}; deaths={e.deaths}")
    if not ok:failures.append(row['level'])
if failures:raise SystemExit(f'Failed levels: {failures}')
