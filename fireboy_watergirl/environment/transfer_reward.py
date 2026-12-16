"""H1N reward: an exact port of the final pilot's selected variant."""
from .transfer_features import AGENTS, GAMMA
H1_WEIGHTS = {'goal':6., 'setup':4., 'mechanism':5.}
CONTROL_WEIGHT=.5

def clamp(x):return max(0.,min(1.,float(x)))

def center(r):return r[0]+r[2]/2

def proximity(p,r,span,vertical=True):
    """Foot-to-control top; smooth bounded geometric closeness, not path distance."""
    x=center(p); y=p[1]+p[3]
    dx=max(0.,r[0]-x,x-r[0]-r[2]);dy=abs(y-(r[1]+r[3])) if vertical else 0.
    return clamp(1-(dx+dy)/span)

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

class H1NHistory:
    def __init__(self, state):
        self.phi=hybrid_potential(state)
        self.claimed=set()
        self.events=set()

    def update(self, old, new):
        terminal=bool(new['death'] or new['success'])
        next_phi=0. if terminal else hybrid_potential(new)
        parts={'control_activation':0., 'subgoal_progress':GAMMA*next_phi-self.phi,
               'navigation_progress':0. if new['death'] else .002*(navigation_distance(old)-navigation_distance(new))}
        self.phi=next_phi
        if new['death']:
            return parts
        for group in ('buttons','levers'):
            before={o['id']:o['active'] for o in old[group]}
            for o in new[group]:
                key=group+':'+o['id']
                if o.get('targets') and o['active'] and not before[o['id']] and key not in self.claimed:
                    self.claimed.add(key)
                    self.events.add(key)
                    parts['control_activation']+=CONTROL_WEIGHT
        return parts
