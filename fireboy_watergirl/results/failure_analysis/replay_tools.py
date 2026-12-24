"""Check selected raw traces and export a readable joint-action run list."""
from patterns import *
from data.metrics_calculator import episode
from select_examples import select

def ticks(case):
    return list(map(json.loads,gzip.open(T/(case+'.jsonl.gz'))))
def check(d,x):
    roster=pd.read_csv('representatives.csv')
    assert roster.case_id.tolist()==select(d,x).case_id.tolist()
    src=d.set_index('case_id')
    native=pd.read_csv('native_verification.csv').set_index('case_id')
    cfg=json.loads((D/'self_play.json').read_text())['levels']['levels']
    segments=[];summary=[]
    for r in roster.itertuples():
        row=src.loc[r.case_id]
        assert row.trace_sha256==r.trace_sha256==hashlib.sha256((T/(r.case_id+'.jsonl.gz')).read_bytes()).hexdigest()
        ts=ticks(r.case_id)
        for k,v in episode(ts,cfg[str(r.level)]['targets']).items():
            assert row[k]==v or (isinstance(v,float) and np.isclose(row[k],v)) or (v is None and pd.isna(row[k])),(k,v)
        meta=native.loc[r.case_id]
        assert meta.native_match and meta.ticks==len(ts)
        assert abs(meta.loc['success':].astype(float).sum()-row.raw_return)<1e-5
        start=ts[0]
        for i,t in enumerate(ts):
            if i+1==len(ts) or ts[i+1]['a']!=t['a']:
                segments.append(dict(case_id=r.case_id,start=start['tick'],end=t['tick'],fire=start['a'][0],water=start['a'][1],
                    fire_x=t['xy'][0][0],fire_y=t['xy'][0][1],water_x=t['xy'][1][0],water_y=t['xy'][1][1]))
                if i+1<len(ts):start=ts[i+1]
        out={'case_id':r.case_id,'tag':r.tag,'end_tick':r.ticks,'dead':'|'.join(row.dead),'last_progress':row.last_progress}
        for j,role in enumerate(['fire','water']):
            at=[t['tick'] for t in ts if t['goals'][j]]
            out[role+'_first']=min(at,default=None);out[role+'_last']=max(at,default=None)
            out[role+'_goal_ticks']=len(at)
            out[role+'_x_end'],out[role+'_y_end']=ts[-1]['xy'][j]
            out[role+'_last_commands']=' '.join(str(t['a'][j]) for t in ts[::2][-10:])
        out['activations']=' | '.join(f"{k}@{next(t['tick'] for t in ts if k in t['active'])}" for k in row.activated)
        out['first_events']=' | '.join(f"{k}@{next(t['tick'] for t in ts if any(e[1]==k for e in t['events']))}" for k in row.verified)
        summary.append(out)
    units=pd.DataFrame(segments)
    assert (units.end-units.start+1).sum()==roster.ticks.sum()
    save(units,R/'joint_actions.csv')
    save(pd.DataFrame(summary),R/'case_evidence.csv')
    return roster

def stages(d,x):
    a=[]
    for p,g in d[d.level.eq(8)].groupby('pair'):
        a.append(dict(level=8,pair=p,n=len(g),and_open=g.and_open.sum(),both_visited=g.both_visit.sum(),
            jointly_present=g.joint.sum(),team_on=g.team_on.sum(),wins=g.success.sum()))
    for p,g in d[d.level.eq(7)].groupby('pair'):
        a.append(dict(level=7,pair=p,n=len(g),lift_top=g.lift_top_ticks.gt(0).sum(),contact_top=g.lift_rider_top.sum(),
                       both_contact_top=g.lift_both_top.sum(),support=g.support.sum(),wins=g.success.sum()))
    out=pd.DataFrame(a)
    save(out,'mechanism_stages.csv')
    steps=x[x.level.eq(8)].groupby(['pair','train_seed','role']).agg(n=('trace','size'),and_open=('and_open','sum'),
             ppo_past_gate=('ppo_max_x',lambda s:s.ge(700).sum()),max_ppo_x=('ppo_max_x','max'),
             ppo_visit=('ppo_zone',lambda s:s.gt(0).sum()),partner_visit=('hp_zone',lambda s:s.gt(0).sum()),
             both_visited=('both_visit','sum'),jointly_present=('joint','sum'),team_on=('team_on','sum'),wins=('success','sum')).reset_index()
    save(steps,'team_lever_by_role.csv')
    return out,steps
