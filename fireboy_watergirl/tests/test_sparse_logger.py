import json
from types import SimpleNamespace
from src.firewater.human_logger import HumanSessionLogger, action


def rect(x=0,y=0,w=30,h=42):
    return SimpleNamespace(x=x,y=y,width=w,height=h)


def test_event_only(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME',str(tmp_path))
    p=SimpleNamespace(rect=rect(),vy=0.0,on_ground=True)
    q=SimpleNamespace(rect=rect(40),vy=0.0,on_ground=True)
    level=SimpleNamespace(number=1,crates=[],hazards=[],exits=[])
    logger=HumanSessionLogger(tmp_path,'A','B')
    args=[level,p,q,[],[],[],[],[],(0,0),(40,0),action(0,0,0),action(0,0,0),0,0]
    logger.record(*args,1000,3,0,None,None,False)
    for t in [1016,1032,1048,1064]:
        p.rect.x += 3
        logger.record(*args,t,3,0,None,None,False)
    assert logger.count == 1, 'unchanged action should not log every simulated frame'
    args[10]=action(0,1,0)
    logger.record(*args,1080,3,0,None,None,False)
    assert logger.count == 2
    p.on_ground=False
    logger.record(*args,1096,3,0,None,None,False)
    assert logger.count == 3
    logger.close()
    rows=[json.loads(x) for x in (logger.dir/'trajectory.jsonl').read_text().splitlines()]
    assert len(rows)==3
    assert rows[-1]['events'][0]['type']=='movement'
