"""Task 4 game client. All gameplay advances through FireWaterEnv.step()."""
from __future__ import annotations
import argparse
import os
import sys
import time
import uuid
from pathlib import Path
from src.firewater.collection import (EpisodeRecorder, UploadQueue, default_root,
    load_client_config, valid_codes, split_for, FPS, MAX_STEPS, TRAIN_LEVELS)

ROOT=Path(__file__).resolve().parent
WIDTH,HEIGHT,HUD=1200,700,90


def key_action(left,right,jump):
    # Opposite horizontal directions cancel rather than inventing an action.
    direction=int(bool(right))-int(bool(left))
    return (4 if direction<0 else 5 if direction>0 else 3) if jump else (1 if direction<0 else 2 if direction>0 else 0)


def draw_world_surface(pg, env, now):
    """Draw runtime objects without advancing or mutating the simulator."""
    level=env.level
    world=pg.Surface((level.width,level.height)); world.fill((250,246,236))
    for y in range(0,max(0,level.ground_y),44):
        for x in range(-(46 if y//44%2 else 0),level.width,92):
            r=pg.Rect(x,y,90,42); pg.draw.rect(world,(244,237,222),r); pg.draw.rect(world,(224,214,194),r,1)
    if level.ground_y<level.height:
        pg.draw.rect(world,(226,211,181),(0,level.ground_y,level.width,level.height-level.ground_y))
    for group in ('doors','platforms','hazards','elevators','buttons','levers','crates'):
        for obj in getattr(level,group): obj.draw(world)
    for flower in level.flowers: flower.draw(world,now)
    for goal in level.exits: goal.draw(world,active=bool(getattr(env.players[goal.element],'at_goal',False)))
    for player in env.players.values(): player.draw(world,now)
    return world


def default_config():
    external=Path(sys.executable).parent/'collector.json' if getattr(sys,'frozen',False) else ROOT/'collector.json'
    return external if external.exists() else ROOT/'configs'/'human_data_collection'/'collector.json'


def play(root, queue, build_id):
    import pygame as pg
    from environment import FireWaterEnv
    pg.init()
    screen=pg.display.set_mode((WIDTH,HEIGHT)); pg.display.set_caption('Fireboy & Watergirl | Human-Human Collection')
    clock=pg.time.Clock(); font=pg.font.SysFont('Arial',22); small=pg.font.SysFont('Arial',17); big=pg.font.SysFont('Arial',36,bold=True)
    fields=['','']; active=0; registration=True; session=uuid.uuid4().hex
    level_id=1; practice=False; env=None; recorder=None; result=None; paused=False; running=True; attempts={}; reward_sum=0.; error=''
    mode='menu'; queue.start(); pg.key.start_text_input()

    def label(s,x,y,*,color=(64,59,54),f=font,center=False):
        img=f.render(str(s),True,color)
        screen.blit(img,img.get_rect(center=(x,y)) if center else (x,y))

    def finish(reason='aborted'):
        nonlocal recorder,mode,result
        if recorder:
            recorder.finish(abort_reason=reason)
            result=(recorder.end_reason if recorder.finished_step else reason,recorder.count,recorder.total,recorder.last_grade)
            recorder=None; queue.notify()
        mode='result'

    def start():
        nonlocal env,recorder,mode,paused,reward_sum,error,result
        if level_id not in TRAIN_LEVELS: raise ValueError("Human collection is limited to levels 1–8")
        env=FireWaterEnv(level_id=level_id,max_steps=MAX_STEPS)
        obs,info=env.reset()
        k=(level_id,practice); attempts[k]=attempts.get(k,0)+1
        recorder=EpisodeRecorder(root,level_id=level_id,fire_id=fields[0],water_id=fields[1],session_id=session,
            attempt=attempts[k],initial_obs=obs,initial_info=info,practice=practice,build_id=build_id)
        paused=False; reward_sum=0.; result=None; error=''; mode='playing'

    def render_world():
        level=env.level; now=pg.time.get_ticks()
        world=draw_world_surface(pg,env,now)
        crop=level.height//4; vh=level.height-crop
        scale=min(WIDTH/level.width,(HEIGHT-HUD)/vh); w=max(1,int(level.width*scale)); h=max(1,int(vh*scale))
        screen.blit(pg.transform.smoothscale(world.subsurface((0,crop,level.width,vh)),(w,h)),((WIDTH-w)//2,HUD+(HEIGHT-HUD-h)//2))
        label(f'LEVEL {level_id:02} / 8 | {split_for(level_id).upper()}'+(' | PRACTICE' if practice else ''),18,8,f=big)
        label(f'Time {env.steps/FPS:.1f}s / {MAX_STEPS/FPS:.0f}s  |  Return {reward_sum:.2f}',18,52,f=small)
        label('Fireboy: arrows    Watergirl: A D W    ESC: end attempt',680,14,f=small)
        label(f'Pending {len(queue.pending())} | Sent {queue.sent_count()} | {queue.status}',680,50,f=small)
        if paused: label('PAUSED - focus game window to resume',WIDTH//2,HEIGHT//2,f=big,center=True)

    try:
        while running:
            skip_step=False
            for event in pg.event.get():
                if event.type==pg.QUIT: running=False; break
                if mode=='playing' and event.type==getattr(pg,'WINDOWFOCUSLOST',-1): paused=True
                if mode=='playing' and event.type==getattr(pg,'WINDOWFOCUSGAINED',-1): paused=False; skip_step=True
                if registration:
                    if event.type==pg.TEXTINPUT:
                        fields[active]=(fields[active]+''.join(c for c in event.text if c.isascii() and (c.isalnum() or c in '-_')))[:32]
                    elif event.type==pg.KEYDOWN:
                        if event.key==pg.K_ESCAPE: running=False; break
                        if event.key==pg.K_TAB: active=1-active
                        elif event.key==pg.K_BACKSPACE: fields[active]=fields[active][:-1]
                        elif event.key==pg.K_RETURN:
                            if valid_codes(*fields): registration=False; pg.key.stop_text_input()
                            else: error='Use two distinct anonymous codes (e.g. P001 and P002).'
                    continue
                if event.type!=pg.KEYDOWN: continue
                if mode=='playing':
                    if event.key==pg.K_ESCAPE: finish('aborted'); skip_step=True
                    elif event.key==pg.K_r: finish('restart'); skip_step=True
                elif mode=='result':
                    if event.key==pg.K_RETURN: mode='menu'
                    elif event.key==pg.K_r: start(); skip_step=True
                    elif event.key==pg.K_ESCAPE: running=False
                elif mode=='menu':
                    if event.key==pg.K_ESCAPE: running=False
                    elif event.key in (pg.K_LEFT,pg.K_DOWN): level_id=max(1,level_id-1)
                    elif event.key in (pg.K_RIGHT,pg.K_UP): level_id=min(8,level_id+1)
                    elif event.key==pg.K_F2: practice=not practice
                    elif event.key==pg.K_s: fields.reverse()
                    elif event.key==pg.K_RETURN: start(); skip_step=True
                    elif pg.K_1<=event.key<=pg.K_8: level_id=event.key-pg.K_0
            if not running: break
            if mode=='playing' and not paused and not skip_step and not registration:
                keys=pg.key.get_pressed()
                action=[key_action(keys[pg.K_LEFT],keys[pg.K_RIGHT],keys[pg.K_UP]),key_action(keys[pg.K_a],keys[pg.K_d],keys[pg.K_w])]
                obs,reward,term,trunc,info=env.step(action)
                recorder.record(action,obs,reward,term,trunc,info); reward_sum+=reward
                if term or trunc: finish()
            screen.fill((250,246,236))
            if registration:
                label('HUMAN-HUMAN DATA COLLECTION',WIDTH//2,115,f=big,center=True)
                label('Use assigned participant codes only. Do not enter real names.',WIDTH//2,170,center=True)
                label('Both players agree to recording gameplay and uploading it to the project server.',WIDTH//2,210,center=True)
                label('No photos, audio or other personal information are recorded.',WIDTH//2,245,center=True)
                for i,name in enumerate(('Fireboy (arrows)','Watergirl (A D W)')):
                    y=320+i*78; label(name,220,y); r=pg.Rect(500,y-8,460,46); pg.draw.rect(screen,(255,255,255),r); pg.draw.rect(screen,(75,150,220) if i==active else (185,175,160),r,2)
                    label(fields[i]+('|' if i==active else ''),515,y)
                label('TAB: switch field | ENTER: both agree and continue | ESC: decline',WIDTH//2,540,center=True)
                label(error,WIDTH//2,585,color=(180,45,40),center=True)
            elif mode=='menu':
                label('SELECT LEVEL',WIDTH//2,100,f=big,center=True)
                label(f'Fireboy: {fields[0]}   |   Watergirl: {fields[1]}   |   S: swap roles',WIDTH//2,160,center=True)
                for i in TRAIN_LEVELS:
                    x=100+((i-1)%5)*210; y=225+((i-1)//5)*105
                    r=pg.Rect(x,y,185,80); pg.draw.rect(screen,(172,219,180) if i<=8 else (178,208,243),r,border_radius=8)
                    if i==level_id: pg.draw.rect(screen,(55,68,80),r,4,border_radius=8)
                    label(f'{i:02} {split_for(i).upper()}',x+92,y+40,center=True)
                label('Arrows or 1–8: select | ENTER: play | F2: practice (train only)',WIDTH//2,475,center=True)
                label('PRACTICE: local only' if practice else 'OFFICIAL: automatic upload when configured',WIDTH//2,515,center=True)
                label(f'Pending {len(queue.pending())} | Sent {queue.sent_count()} | {queue.status}',WIDTH//2,575,center=True)
            elif mode=='playing': render_world()
            elif mode=='result':
                reason,steps,total,grade=result
                label(f'LEVEL {level_id:02} - {reason.upper()}',WIDTH//2,190,f=big,center=True)
                label(f'{steps} ticks | {steps/FPS:.1f} seconds of gameplay | Return {total:.2f}',WIDTH//2,265,center=True)
                label(f'Grade: {grade or "N/A"} | Saved locally',WIDTH//2,310,center=True)
                label(f'Pending {len(queue.pending())} | Sent {queue.sent_count()} | {queue.status}',WIDTH//2,370,center=True)
                label('ENTER: choose level | R: retry | ESC: exit',WIDTH//2,465,center=True)
            pg.display.flip(); clock.tick(FPS)
    finally:
        try:
            if recorder is not None:
                recorder.finish(abort_reason='quit'); queue.notify()
        finally:
            # Give worker an opportunity, but never block gameplay exit for an offline network.
            queue.stop(wait=1); pg.quit()


def main():
    p=argparse.ArgumentParser(); p.add_argument('--config',type=Path,default=default_config()); p.add_argument('--data-root',type=Path,default=default_root()); p.add_argument('--sync-only',action='store_true'); args=p.parse_args()
    cfg=load_client_config(args.config)
    q=UploadQueue(args.data_root,cfg['endpoint'],cfg['token'],allow_http_local=cfg['allow_http_local'])
    if args.sync_only:
        if not q.endpoint: p.error('No upload endpoint configured')
        n,f=q.sync_once(); print(f'Sent: {n}; remaining: {len(q.pending())}; {q.status}'); return int(bool(q.pending()))
    play(args.data_root,q,cfg['build_id']); return 0

if __name__=='__main__': raise SystemExit(main())
