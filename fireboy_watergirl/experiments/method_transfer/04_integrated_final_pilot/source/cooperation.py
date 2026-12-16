"""V2.4 experimental bounded subgoal shaping, no actions/physics modified.
Not PBRS: history-dependent high-water marks deliberately change training objective.
"""
from collections import Counter
import numpy as np
from native_v2 import NativeEpisode, AGENTS, rect

PROFILES={'C0':(False,False),'C1':(True,False),'C2':(False,True),'C3':(True,True),'P1':(False,True),'H1':(True,True),'H1N':(True,True)}
CONTROL_WEIGHT=.5
PROGRESS_CAP=15.

def clamp(x):return max(0.,min(1.,float(x)))
def center(r):return r[0]+r[2]/2

def proximity(p,r,span,vertical=True):
    """Foot-to-control top; smooth bounded geometric closeness, not path distance."""
    x=center(p); y=p[1]+p[3]
    dx=max(0.,r[0]-x,x-r[0]-r[2]);dy=abs(y-(r[1]+r[3])) if vertical else 0.
    return clamp(1-(dx+dy)/span)

def find(s,group,id):
    return next(o for o in s[group] if o['id']==id)

def relay_scores(s,front,back,door,eligible):
    f=find(s,'buttons',front); b=find(s,'buttons',back); d=find(s,'doors',door)
    dr=d.get('closed_rect',d['rect']); left,right=dr[0],dr[0]+dr[2]
    p={a:s['players'][a]['rect'] for a in AGENTS}
    # Full hitbox beyond gate; eligibility on target floor avoids rewards through other floors.
    passed={a:eligible[a] and p[a][0]>=right for a in AGENTS}
    pre={a:eligible[a] and p[a][0]+p[a][2]<=left for a in AGENTS}
    scores={}
    # Symmetric assignments: either player can hold the front plate.
    for a,o in [('fire','water'),('water','fire')]:
        if pre[a] and not passed[o] and eligible[o]:
            approach=proximity(p[a],f['rect'],500)
            wait=proximity(p[o],[left-25,dr[1],25,dr[3]],500)
            scores['relay.front']=max(scores.get('relay.front',0),.75*approach+.25*wait)
    if any(passed.values()):scores['relay.front']=1.
    if f['active']:
        scores['relay.first_cross']=max((clamp((p[a][0]-left+140)/(140+right-left)) if eligible[a] else 0.) for a in AGENTS)
    if any(passed.values()):scores['relay.first_cross']=1.
    if sum(passed.values())==1:
        a=next(a for a in AGENTS if passed[a]);o=next(a for a in AGENTS if not passed[a]);scores['relay.back']=proximity(p[a],b['rect'],350)
        if b['active'] and eligible[o]:scores['relay.second_cross']=clamp((p[o][0]-left+140)/(140+right-left))
    if all(passed.values()):
        scores['relay.back']=scores['relay.second_cross']=1.
        for a in AGENTS:
            goal=next(o['rect'] for o in s['goals'] if o['owner']==a)
            scores['relay.goal.'+a]=1. if s['players'][a]['at_goal'] else proximity(p[a],goal,550)
    return scores

WEIGHTS={'relay.front':1.5,'relay.first_cross':1.,'relay.back':1.,'relay.second_cross':1.5,'relay.goal.fire':.5,'relay.goal.water':.5,
         'lift.setup':1.5,'lift.high_control':.5,**{k+'.'+a:w for a in AGENTS for k,w in [('lift.board',.5),('lift.upper',1.),('lift.stair',.75),('lift.top',1.)]}}

def scores(s):
    level=s['level_id'];p={a:s['players'][a]['rect'] for a in AGENTS};feet={a:p[a][1]+p[a][3] for a in AGENTS}
    if level==5:
        floor=s['world']['ground_y'];eligible={a:abs(feet[a]-floor)<=12 for a in AGENTS}
        return relay_scores(s,'REF1_FRONT_PLATE','REF1_BACK_PLATE','REF1_GATE',eligible)
    if level!=7:return {}
    lift=find(s,'elevators','L11_ELEVATOR');low=find(s,'levers','L11_LIFT_LOW');high=find(s,'levers','L11_LIFT_HIGH');lr=lift['rect'];ground=s['world']['ground_y'];upper=875;top=665
    sc={};bottom=[lr[0],lift['start_y'],lr[2],lr[3]]
    # Either player can operate the lever, other moves toward lift; no prescribed role.
    if all(feet[a]>upper+40 for a in AGENTS):
        sc['lift.setup']=max(.5*proximity(p[a],low['rect'],750)+.5*proximity(p[b],bottom,750) for a,b in [('fire','water'),('water','fire')])
    for a in AGENTS:
        player=s['players'][a];f=feet[a];r=p[a];on=player['on_ground'];on_lift=abs(f-lr[1])<=4 and r[0]+r[2]>lr[0] and r[0]<lr[0]+lr[2]
        if on_lift:sc['lift.board.'+a]=1.;sc['lift.upper.'+a]=clamp((lift['start_y']-lr[1])/max(1,lift['start_y']-lift['end_y']))
        if on and f<=upper+4:sc['lift.board.'+a]=sc['lift.upper.'+a]=1.
        # Intermediate stair and upper floor are real supporting surfaces, not apex of a jump.
        if f<=upper+12:
            stair=[180,770,100,14];sc['lift.stair.'+a]=proximity(r,stair,1250)
            if on and f<=774:sc['lift.stair.'+a]=1.
        if on and f<=top+4:sc['lift.stair.'+a]=sc['lift.top.'+a]=1.
        elif f<=782:sc['lift.top.'+a]=.5*proximity(r,[300,665,1100,0],400)
    upper_agents=[a for a in AGENTS if abs(feet[a]-upper)<=12]
    if upper_agents:sc['lift.high_control']=max(proximity(p[a],high['rect'],650) for a in upper_agents)
    sc.update(relay_scores(s,'L11_PRE','L11_POST','L11_TOP_GATE',{a:abs(feet[a]-top)<=12 for a in AGENTS}))
    return sc

# H1: same state-only potential and weights on every layout, no level IDs.
# Geometry is a heuristic, not a path planner or a proof of reachability.
H1_WEIGHTS = {'goal':6., 'setup':4., 'mechanism':5.}

def hybrid_potential(s):
    players={a:s['players'][a]['rect'] for a in AGENTS}
    goals={a:next((o['rect'] for o in s['goals'] if o['owner']==a),players[a]) for a in AGENTS}
    scale=max(1.,.45*(s['world']['width']+s['world']['height']))
    def near(a,r):return proximity(players[a],r,scale)
    goal=sum(1. if s['players'][a]['at_goal'] else near(a,goals[a]) for a in AGENTS)/2
    targets={o['id']:(g,o) for g in ('doors','elevators') for o in s[g]}
    setups={k:[] for k in targets};mechanisms=[]
    for group in ('buttons','levers'):
        for c in s[group]:
            allowed=[a for a in AGENTS if c.get('owner') not in AGENTS or c['owner']==a]
            for k in c.get('targets',[]):
                if k not in targets:continue
                g,t=targets[k];r=t.get('closed_rect',t['rect'])
                if c.get('required_players',1)>=2:
                    score=sum(near(a,c['rect']) for a in AGENTS)/2
                else:
                    score=max((.65*near(a,c['rect'])+.35*near(b,r) for a in allowed for b in AGENTS if a!=b),default=0.)
                setups[k].append(score)
    for k, (g,t) in targets.items():
        if not setups[k]:continue
        r=t.get('closed_rect',t['rect']);x=center(r)
        if g=='doors':
            # Goal-side passage with vertical alignment; not a verified milestone.
            scores=[]
            for a in AGENTS:
                pr=players[a];gx=center(goals[a]);direction=1 if gx>=x else -1
                across=clamp(.5+direction*(center(pr)-x)/max(100.,r[2]*4))
                foot=pr[1]+pr[3];align=clamp(1-abs(foot-(r[1]+r[3]))/180.)
                scores.append(across*align)
            mechanisms.append(sum(scores)/2)
        else:
            start=t['start_y'];end=t['end_y'];span=end-start
            if abs(span)<1e-9:mechanisms.append(0.);continue
            scores=[]
            for a in AGENTS:
                pr=players[a];foot=pr[1]+pr[3]
                # Only grounded avatars near lift/landing get ascent credit.
                align=clamp(1-abs(center(pr)-center(r))/max(120.,r[2]*3))
                travel=clamp((foot-start)/span)
                scores.append(align*travel if s['players'][a]['on_ground'] else 0.)
            mechanisms.append(sum(scores)/2)
    setup=[max(v) for v in setups.values() if v]
    return H1_WEIGHTS['goal']*goal + H1_WEIGHTS['setup']*(sum(setup)/len(setup) if setup else 0.) + H1_WEIGHTS['mechanism']*(sum(mechanisms)/len(mechanisms) if mechanisms else 0.)

def navigation_distance(s):
    # Signed progress toward each role's own exit; same formula for every map.
    total=0.
    for a in AGENTS:
        r=s['players'][a]['rect']
        goals=[g['rect'] for g in s['goals'] if g['owner']==a]
        if goals:
            total+=min(abs(center(r)-center(g))+abs(r[1]+r[3]-g[1]-g[3]) for g in goals)
    return total

class CooperationHistory:
    def __init__(self,s,variant):
        self.variant=variant;self.control,self.progress=PROFILES[variant];self.claimed=set();self.best=scores(s) if self.progress and variant not in ('P1','H1','H1N') else {};self.phi=hybrid_potential(s) if variant in ('H1','H1N') else 0.;self.paid=0.;self.events=set()
    def update(self,old,new):
        parts={'control_activation':0.,'subgoal_progress':0.}
        if self.variant in ('H1','H1N'):
            terminal=bool(new['death'] or new['success'])
            next_phi=0. if terminal else hybrid_potential(new)
            parts['subgoal_progress']=.995*next_phi-self.phi
            self.phi=next_phi
        if self.variant=='P1':
            phi=lambda state: sum(WEIGHTS[k]*v for k,v in scores(state).items())
            terminal=new['death'] or new['success']
            parts['subgoal_progress']=.995*(0. if terminal else phi(new))-phi(old)
            return parts
        if self.variant=='H1N':
            parts['navigation_progress']=0. if new['death'] else .002*(navigation_distance(old)-navigation_distance(new))
        if new['death']:return parts
        if self.control:
            for g in ('buttons','levers'):
                before={o['id']:o['active'] for o in old[g]}
                for o in new[g]:
                    key=g+':'+o['id']
                    if o.get('targets') and o['active'] and not before[o['id']] and key not in self.claimed:
                        self.claimed.add(key);parts['control_activation']+=CONTROL_WEIGHT;self.events.add(key)
        if self.progress and self.variant not in ('H1','H1N'):
            for k,v in scores(new).items():
                best=self.best.get(k,0.);delta=max(0.,v-best)
                if delta:
                    self.best[k]=v;pay=min(WEIGHTS[k]*delta,max(0.,PROGRESS_CAP-self.paid));self.paid+=pay;parts['subgoal_progress']+=pay
                    if v>=.999:self.events.add(k)
        return parts

class CooperationEpisode(NativeEpisode):
    def __init__(self,level,horizon,profile='general',variant='C3'):
        super().__init__(level,horizon,profile);self.variant=variant
    def reset(self,seed=None):
        x=super().reset(seed);self.coop=CooperationHistory(self.s,self.variant);return x
    def tick(self,action):
        old=self.s;result=super().tick(action);r,t,q,s,d,c,j,parts,legacy=result
        extra=self.coop.update(old,self.s);parts.update(extra)
        return r+sum(extra.values()),t,q,s,d,c,j,parts,legacy

class CooperationBatch:
    def __init__(self,n,level,horizon,profile,seed,variant):
        self.n=n;self.rng=np.random.default_rng(seed);self.envs=[CooperationEpisode(level,horizon,profile,variant) for _ in range(n)];self.reward_totals=Counter();self.event_totals=Counter();self.outcome_reward=Counter();self.episode_return=np.zeros(n);self.reset(np.ones(n,bool))
    def reset(self,mask):
        for i in np.flatnonzero(mask):
            ep=self.envs[i]; seed=int(self.rng.integers(2**31-1));ep.reset(seed);self.episode_return[i]=0.
            if getattr(self,'prefixes',None) and self.rng.random()<.8*getattr(self,'curriculum_fraction',0.):
                prefix=self.prefixes[int(self.rng.integers(len(self.prefixes)))]
                for action in prefix:
                    ep.tick(action)
                    if ep.done:break
                if ep.done:ep.reset(seed)
                self.prefix_ticks=getattr(self,'prefix_ticks',0)+len(prefix)
    def obs(self):return np.stack([e.obs() for e in self.envs])
    def step(self,actions,repeat,gamma):
        rows=[]
        for i,(e,a) in enumerate(zip(self.envs,actions)):
            row=e.step(a,repeat,gamma);rows.append(row);self.reward_totals.update(row[9]);self.episode_return[i]+=sum(row[9].values())
            if row[2] or row[3]:
                outcome='success' if row[4] else 'death' if row[5] else 'timeout'
                self.event_totals.update(e.coop.events);self.outcome_reward[outcome+'_return_sum']+=float(self.episode_return[i]);self.outcome_reward[outcome+'_episodes']+=1
        return tuple(np.asarray(v) for v in zip(*(r[:9] for r in rows)))
