"""Native integration verification using Task 2 scripted traces, NOT human data.
Run only in the actual project root after installing Task 3/4 requirements.
All generated episodes live in a temporary directory; no network upload.
"""
import gzip
import json
import os
import sys
import tempfile
import uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT))
os.environ.setdefault('SDL_VIDEODRIVER','dummy'); os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from src.firewater.collection import EpisodeRecorder, validate_episode, obs_json, MAX_STEPS
from collect_human_data import draw_world_surface


def verify():
    import pygame
    from environment import FireWaterEnv
    from environment.levels import LEVEL_DIR
    pygame.init(); pygame.display.set_mode((1,1))
    try:
        records=json.loads((LEVEL_DIR/'validation_runs.json').read_text())
        assert records['max_steps']==MAX_STEPS
        with tempfile.TemporaryDirectory(prefix='firewater-task4-native-') as d:
            for trace in records['levels']:
                level=trace['level']; env=FireWaterEnv(level_id=level,max_steps=MAX_STEPS)
                obs,info=env.reset(seed=42); before=env.get_true_state()
                draw_world_surface(pygame,env,0)
                assert before==env.get_true_state(),'Renderer must not mutate state'
                rec=EpisodeRecorder(d,level_id=level,fire_id='SCRIPT_A',water_id='SCRIPT_B',session_id=uuid.uuid4().hex,
                    attempt=1,initial_obs=obs,initial_info=info,build_id='native-scripted-test',verification_only=True)
                for action in trace['actions']:
                    action=list(map(int,action)); obs,r,t,u,info=env.step(action)
                    rec.record(action,obs,r,t,u,info)
                    if t or u: break
                path=rec.finish(); assert env.success and t and not u and env.steps==trace['steps']
                with path.open('rb') as f: meta=validate_episode(f)
                assert meta['valid'] and meta['success'] and meta['steps']==trace['steps']
                # Replay the recorded action/state/observation boundaries against the same engine.
                other=FireWaterEnv(level_id=level,max_steps=MAX_STEPS); o,i=other.reset(seed=42)
                with gzip.open(path,'rt',encoding='utf-8') as f:
                    h=json.loads(next(f)); assert h['state']==i['true_state'] and h['observation']==obs_json(o)
                    for line in f:
                        row=json.loads(line)
                        if row['type']=='footer': break
                        o,r,t,u,i=other.step(row['action'])
                        assert row['next_state']==i['true_state'] and row['next_observation']==obs_json(o)
                        assert (row['reward'],row['terminated'],row['truncated'])==(r,t,u)
                print(f"Level {level:02}: PASS ({meta['steps']} steps, {meta['split']})",flush=True)
            print('PASS: native render smoke + complete recorder/replay on all 10 scripted levels. NOT human data.')
    finally: pygame.quit()

if __name__=='__main__': verify()
