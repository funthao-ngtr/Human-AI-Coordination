"""V2.2: native engine adapter, independent of the Level-1 proxy physics."""
from pathlib import Path
import os, sys, subprocess
import numpy as np
from v2_reference import COMMIT, REPO
AGENTS=('fire','water')
GAMMA=.995; LAMBDA=.95; REPEAT=4
GROUPS=('platforms','hazards','buttons','levers','doors','elevators','crates','flowers','goals')
CAPS=dict(zip(GROUPS,(8,4,4,4,4,4,2,8,2))); ROW=16
GENERAL_SIZE=18+6+sum(CAPS.values())*ROW

def setup_repo(repo):
    repo=Path(repo).resolve()
    if not repo.exists():
        subprocess.run(['git','clone','--no-checkout',REPO,str(repo)],check=True)
        subprocess.run(['git','-C',str(repo),'checkout','--detach',COMMIT],check=True)
    sha=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
    if sha!=COMMIT: raise RuntimeError(f'Wrong commit {sha}; expected {COMMIT}')
    os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy');os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
    sys.path.insert(0,str(repo/'fireboy_watergirl'))
    return repo

def deadly(role,h):return h['type']=='acid' or (role=='fire' and h['type']=='water') or (role=='water' and h['type']=='lava')
def rect(o):return o if isinstance(o,list) else o['rect']
def overlap(a,b):return a[0]<b[0]+b[2] and a[0]+a[2]>b[0] and a[1]<b[1]+b[3] and a[1]+a[3]>b[1]
def side(p,h):return -1 if p[0]+p[2]<=h[0] else 1 if p[0]>=h[0]+h[2] else 0

def at_goal(s,a):return any(o['owner']==a and overlap(s['players'][a]['rect'],o['rect']) for o in s['goals'])

class History:
    """Independent V2 reward history, derived only from consecutive native states."""
    def __init__(self,s):
        self.origin={a:None for a in AGENTS};self.crossed=set();self.exits=set();self.interactions=set()
    def update(self,old,new,action,events=(),profile='l1'):
        dead=bool(new['death']);success=bool(new['success']);take=np.zeros(2,int);cross=np.zeros(2,int);exit_new=0;interaction=0;cooperation=0
        for i,a in enumerate(AGENTS):
            p=old['players'][a];q=new['players'][a];pr=p['rect'];qr=q['rect']
            if p['on_ground'] and not p['jump_held'] and int(action[i]) in (3,4,5) and not q['on_ground']:
                self.origin[a]=list(pr);take[i]=1
            if q['on_ground'] and not p['on_ground']:
                start=self.origin[a]
                if start is not None and not dead:
                    for j,h in enumerate(new['hazards']):
                        hr=h['rect'];key=(a,j)
                        # Same-floor crossing only: no credit for flying over another floor.
                        if deadly(a,h) and key not in self.crossed and start[1]+start[3]==hr[1]+hr[3]==qr[1]+qr[3]:
                            ss,es=side(start,hr),side(qr,hr)
                            if ss and es==-ss and (profile!='l1' or ss==-1):
                                self.crossed.add(key);cross[i]+=1
                self.origin[a]=None
            if not dead and at_goal(new,a) and a not in self.exits:
                self.exits.add(a);exit_new+=1
        if profile=='general' and not dead:
            for e in events:
                if e.kind in ('interaction','cooperation') and e.id not in self.interactions:
                    self.interactions.add(e.id)
                    if e.kind=='interaction':interaction+=1
                    else:cooperation+=2
        progress=0. if dead or profile!='l1' else 2*sum(new['players'][a]['rect'][0]-old['players'][a]['rect'][0] for a in AGENTS)/1000
        parts=dict(success=30.*success,death=0.,progress=progress,cross=3.*int(cross.sum()),exit=3.*exit_new,interaction=float(interaction),cooperation=float(cooperation))
        return sum(parts.values()),cross,take,parts

def encode(s,h,profile='l1'):
    rows=[];w=s['world']['width'];height=s['world']['height'];ground=s['world']['ground_y'];players=s['players']
    if profile=='l1' and s['level_id']!=1:raise ValueError('L1 encoder is not valid on other layouts')
    for i,a in enumerate(AGENTS):
        p=players[a];other=players[AGENTS[1-i]];x,y,pw,ph=p['rect'];px,py=other['rect'][:2]
        choices=[(j,o) for j,o in enumerate(s['hazards']) if deadly(a,o)]
        choices.sort(key=lambda z: abs(z[1]['rect'][1]+z[1]['rect'][3]-y-ph)+abs(z[1]['rect'][0]+z[1]['rect'][2]/2-x-pw/2))
        j,haz=choices[0] if choices else (-1,{'rect':[x,ground,0,0]});hx,hy,hw,hh=haz['rect']
        goals=[o['rect'] for o in s['goals'] if o['owner']==a];gx,gy,gw,gh=goals[0] if goals else (x,y,0,0)
        f=[i,x/w,y/height,p['vy']/12.5,p['vx']/5,p['on_ground'],p['jump_held'],hx/w,gx/w,px/w,py/height,(a,j) in h.crossed,a in h.exits,
           np.clip((hx-x-pw)/200,-3,3),np.clip((hx+hw-x)/200,-3,3),np.clip((gx-x)/400,-3,3),(ground-ph-y)/150,(px-x)/w]
        if profile=='general':
            f += [float(bool(choices)),np.clip((gy-y)/400,-3,3),np.clip((py-y)/400,-3,3),other['on_ground'],other['at_goal'],s['level_id']/10]
            targets={o['id']:o for group in ('doors','elevators') for o in s[group]}
            for group in GROUPS:
                items=list(enumerate(s[group]));items.sort(key=lambda v:((rect(v[1])[0]+rect(v[1])[2]/2-x-pw/2)**2+(rect(v[1])[1]+rect(v[1])[3]/2-y-ph/2)**2,v[0]))
                slots=CAPS[group]
                if len(items)>slots:raise ValueError(f"{group}: {len(items)} objects exceeds cap {slots}")
                for idx,o in items[:slots]:
                    ox,oy,ow,oh=rect(o);d={} if isinstance(o,list) else o;owner=d.get('owner');typ=d.get('type');target=targets.get(next(iter(d.get('targets',[])),None));tx,ty=rect(target)[:2] if target else (x,y)
                    f += [1.,(ox-x)/w,(oy-y)/height,ow/w,oh/height,float(owner==a),float(owner is not None and owner!=a),float(group=='hazards' and deadly(a,d)),float(d.get('active',d.get('collected',False))),float(d.get('open_fraction',0)),float(d.get('required_players',0))/2,float(d.get('on_direction',0)),(tx-x)/w,(ty-y)/height,float(target is not None),float((a,idx) in h.crossed if group=='hazards' else False)]
                f += [0.]*(slots-len(items))*ROW
        rows.append(f)
    out=np.asarray(rows,dtype=np.float32);assert out.shape==(2,18 if profile=='l1' else GENERAL_SIZE) and np.isfinite(out).all();return out

class NativeEpisode:
    def __init__(self,level=1,horizon=1800,profile='l1',fast=True):
        from environment.env import FireWaterEnv
        # Only skip legacy 1952-d observation serialization on each physics tick.
        # FireWaterEnv.step, advance, original reward and true state remain unchanged.
        if fast:
            class StateOnly(FireWaterEnv):
                def _output(self):return None,{'true_state':self.get_true_state(),'reward_mode':self.baseline.compatibility}
            cls=StateOnly
        else: cls=FireWaterEnv
        self.env=cls(level_id=level,max_steps=horizon);self.profile=profile;self.level=level;self.horizon=horizon
    def reset(self,seed=None):
        _,info=self.env.reset(seed=seed);self.s=info['true_state'];self.h=History(self.s);self.done=False;return self.obs()
    def obs(self):return encode(self.s,self.h,self.profile)
    def tick(self,action):
        if self.done:raise RuntimeError('Reset required')
        _,legacy,t,q,info=self.env.step(np.asarray(action,dtype=np.int64));new=info['true_state']
        r,c,j,parts=self.h.update(self.s,new,action,self.env.tracker.events,'general');self.s=new;self.done=t or q
        return r,t,q,bool(new['success']),bool(new['death']),c,j,parts,float(legacy)
    def step(self,action,repeat=REPEAT,gamma=GAMMA):
        r=0.;c=np.zeros(2,int);j=c.copy();components={};legacy=0.
        for k in range(repeat):
            rr,t,q,s,d,cc,jj,parts,old=self.tick(action);r+=gamma**k*rr;c+=cc;j+=jj;legacy+=old
            for key,v in parts.items():components[key]=components.get(key,0.)+v
            if t or q:break
        return self.obs(),r,t,q,s,d,k+1,c,j,components,legacy

class NativeBatch:
    def __init__(self,n,level=1,horizon=1800,profile='l1',seed=0):
        self.n=n;self.a=2;self.rng=np.random.default_rng(seed);self.envs=[NativeEpisode(level,horizon,profile) for _ in range(n)];self.reset(np.ones(n,bool))
    def reset(self,mask):
        for i in np.flatnonzero(mask):self.envs[i].reset(int(self.rng.integers(2**31-1)))
    def obs(self):return np.stack([e.obs() for e in self.envs])
    def step(self,actions,repeat,gamma):
        rows=[e.step(a,repeat,gamma) for e,a in zip(self.envs,actions)];return tuple(np.asarray(v) for v in zip(*(r[:9] for r in rows)))
