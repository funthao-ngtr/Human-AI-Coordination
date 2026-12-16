"""Synthetic snapshot checks; no claim of native-engine testing."""
import copy, math
from cooperation import CooperationHistory, PROFILES, PROGRESS_CAP, scores
from native_v2 import encode,History,GENERAL_SIZE

def fixture(level=5):
    ground=620 if level==5 else 1085
    def player(x):return dict(rect=[x,ground-42,30,42],vx=0,vy=0,on_ground=True,jump_held=False,at_goal=False)
    def control(id,r,target):return dict(id=id,rect=r,owner='any',required_players=1,active=False,targets=[target],on_direction=1)
    s=dict(level_id=level,world=dict(width=1200 if level==5 else 1700,height=700 if level==5 else 1150,ground_y=ground),players={'fire':player(80 if level==5 else 260),'water':player(140 if level==5 else 330)},death=0,success=False,step=0)
    for k in ('hazards','platforms','buttons','levers','doors','elevators','crates','flowers','goals'):s[k]=[]
    if level==5:
        s['buttons']=[control('REF1_FRONT_PLATE',[420,612,58,8],'REF1_GATE'),control('REF1_BACK_PLATE',[745,612,58,8],'REF1_GATE')];dr=[600,460,30,160];s['doors']=[dict(id='REF1_GATE',rect=dr,closed_rect=dr,open_fraction=0)];s['goals']=[dict(owner='fire',rect=[1000,542,62,78]),dict(owner='water',rect=[1090,542,62,78])]
    else:
        s['buttons']=[control('L11_PRE',[820,657,58,8],'L11_TOP_GATE'),control('L11_POST',[1180,657,58,8],'L11_TOP_GATE')];s['levers']=[control('L11_LIFT_LOW',[720,1075,30,10],'L11_ELEVATOR'),control('L11_LIFT_HIGH',[990,865,30,10],'L11_ELEVATOR')];dr=[1000,520,30,145];s['doors']=[dict(id='L11_TOP_GATE',rect=dr,closed_rect=dr,open_fraction=0)];s['elevators']=[dict(id='L11_ELEVATOR',rect=[805,1073,90,12],start_y=1073,end_y=863)];s['goals']=[dict(owner='fire',rect=[1260,587,62,78]),dict(owner='water',rect=[1360,587,62,78])]
    return s

def run():
    for l in (5,7):
        s=fixture(l);assert encode(s,History(s),'general').shape==(2,GENERAL_SIZE)
        for v in ('C1','C2','C3'):
            h=CooperationHistory(s,v);assert sum(h.update(s,s).values())==0
            a=copy.deepcopy(s);a['players']['fire']['rect'][0]+=100;a['players']['water']['rect'][0]+=100
            r=h.update(s,a);assert r['subgoal_progress']>0 if PROFILES[v][1] else r['subgoal_progress']==0
            assert sum(h.update(a,s).values())==0;assert sum(h.update(s,a).values())==0
            b=copy.deepcopy(a);g='buttons' if l==5 else 'levers';b[g][0]['active']=True
            r=h.update(a,b);assert r['control_activation']==(.5 if PROFILES[v][0] else 0.)
            for _ in range(100):
                assert sum(h.update(b,a).values())==0;assert sum(h.update(a,b).values())==0
            d=copy.deepcopy(b);d['death']=1;d[g][1]['active']=True;assert sum(h.update(b,d).values())==0
            assert h.paid<=PROGRESS_CAP
    for level in (5,7):
        a=fixture(level); b=copy.deepcopy(a); b['players']['fire']['rect'][0]+=100
        h=CooperationHistory(a,'P1'); f=lambda x,y:h.update(x,y)['subgoal_progress']
        assert math.isclose(f(a,b)+.995*f(b,a),(1+.995)*f(a,a),abs_tol=1e-9)
        assert f(a,a)<=0
    s=fixture(7);h=CooperationHistory(s,'C3');a=copy.deepcopy(s);a['players']['fire']['rect']=[820,1031,30,42];assert h.update(s,a)['subgoal_progress']>0
    b=copy.deepcopy(a);b['elevators'][0]['rect'][1]=863;b['players']['fire']['rect'][1]=821;assert h.update(a,b)['subgoal_progress']>0
    # ascent rewards never repeat after revisiting same state
    h.update(b,a);assert sum(h.update(a,b).values())==0
    print('PASS: 6 profile/layout fixtures, no idle credit, no loop farming, death suppression, lift ascent, finite 664-d observation (synthetic only)')
if __name__=='__main__':run()
