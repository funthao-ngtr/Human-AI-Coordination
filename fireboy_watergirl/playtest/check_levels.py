"""Smoke checks and scripted completion of compact levels (not GUI validation)."""
import argparse, sys, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
a=argparse.ArgumentParser();a.add_argument('--rect-shim',action='store_true');args=a.parse_args()
if args.rect_shim:
    import types
    from rect_test_shim import Rect
    m=types.ModuleType('pygame');m.Rect=Rect;sys.modules['pygame']=m
from game_engine.level import Level, TOTAL_LEVELS
from environment.legacy.firewater_env import FireWaterEnv
results=[]
for i in range(1,TOTAL_LEVELS+1):
    e=FireWaterEnv(i,max_steps=3600);d=e.level
    assert not d.crates and len(d.exits)==2
    targets={o.target_id for o in d.doors+d.elevators}
    assert all(t in targets for o in d.buttons+d.levers for t in o.target_ids)
    def tick(f=0,w=0):
        if not e.done:e.step({'fire':f,'water':w})
    def act(who,a):tick(a if who=='fire' else 0,a if who=='water' else 0)
    def walk(who,x):
        for _ in range(500):
            if e.done or abs(e.players[who].rect.x-x)<5:return
            act(who,2 if e.players[who].rect.x<x else 1)
        raise RuntimeError(f'{who} blocked at {e.players[who].rect.x}, target {x}')
    def jump(who,direction=1,n=42):
        for k in range(n):act(who,(5 if direction==1 else 4) if k==0 else (2 if direction==1 else 1))
    def wait(n=35):
        for _ in range(n):tick()
    def goals():
        for who,ex in zip(('fire','water'),d.exits):walk(who,ex.rect.x+5)
    tick(); outcome='smoke only';error=None
    try:
        if i in (1,4):
            for who in ('fire','water'):
                for h in d.hazards:
                    if (h.type=='water' and who=='fire') or (h.type=='lava' and who=='water'):
                        walk(who,h.rect.x-40);jump(who)
                if i==4:walk(who,750 if who=='fire' else 735)
            wait();goals();outcome='completed' if e.success else 'not completed'
        elif i==2:
            for who,approach,ledge,goal,direction in [('water',395,495,550,1),('fire',790,685,605,-1)]:
                walk(who,approach)
                act(who,3)
                for _ in range(12):act(who,0)
                for _ in range(14):act(who,2 if direction==1 else 1)
                wait(35)
                walk(who,ledge)
                act(who,3)
                for _ in range(12):act(who,0)
                for _ in range(13):act(who,2 if direction==1 else 1)
                wait(30)
                walk(who,goal)
            outcome='completed' if e.success else 'not completed'
        elif i==3:
            walk('fire',320);walk('water',850);wait();goals();outcome='completed' if e.success else 'not completed'
        elif i==5:
            walk('fire',430);wait();walk('water',755);wait();walk('fire',1005);walk('water',1095);outcome='completed' if e.success else 'not completed'
        elif i==8:
            walk('fire',600);walk('water',600);wait();walk('fire',875);walk('water',875)
            for _ in range(30):tick(2,2)
            wait();goals();outcome='completed' if e.success else 'not completed'
    except RuntimeError as exc:outcome='script failed';error=str(exc)
    results.append(dict(level=i,original=d.original_map_id,split=d.split,name=d.name,smoke='pass',completion=outcome,steps=e.steps,deaths=e.deaths,error=error))
print(json.dumps({'backend':'Rect shim' if args.rect_shim else 'pygame','levels':results},indent=2))
