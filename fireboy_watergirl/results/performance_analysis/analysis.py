"""Recompute performance and coordination metrics from episode records and audited features, without model inference."""
from pathlib import Path
import gzip,json,hashlib
import numpy as np
import pandas as pd
from scipy.stats import t
D=Path('data')
pairs=['sp_hp','pbc_hp','sp_sp','pbc_bc','hp_hp']
names=['SP + HProxy','PPO-BC + HProxy','SP + SP','PPO-BC + BC','HProxy + HProxy']
labels=dict(zip(pairs,names))
main=pairs[:2]
def save(df,name):
    df.to_csv(name+'.csv',index=False,encoding='utf-8-sig',float_format='%.10g')
def read():
    src=[];proxy={}
    for k,n in [('self_play',8000),('ppo_bc',9600)]:
        manifest=json.loads((D/(k+'.json')).read_text())
        assert manifest['eval_seeds']==list(range(810000,810100))
        assert manifest['levels']['physics_hz']==60 and manifest['levels']['horizon_ticks']==3600
        for a in pd.read_csv(D/(k+'_training.csv')).itertuples():
            m=manifest['models'][f'L{a.level:02}/{k}/s{a.seed}']
            assert a.ticks>=5000000 and (a.sha256,a.model_sha256)==(m['file_sha256'],m['weight_sha256'])
        for i in range(1,9):
            h=manifest['models'][f'L{i:02}/hproxy']['weight_sha256']
            assert proxy.setdefault(i,h)==h
        rows=list(map(json.loads,gzip.open(D/(k+'.jsonl.gz'))))
        assert len(rows)==n
        keys=[tuple(c.items()) for c in manifest['cells']]
        from collections import Counter
        assert Counter(tuple((a,r[a]) for a in manifest['cells'][0]) for r in rows)==Counter({c:100 for c in keys})
        src+=rows
    d=pd.DataFrame(src)
    assert d.trace.is_unique and len(d)==17600
    assert d.groupby(['level','pair','train_seed','role'],dropna=False).eval_seed.apply(lambda x:sorted(x)==list(range(810000,810100))).all()
    assert d[d.pair.isin(main)].groupby(['level','train_seed','role','eval_seed']).pair.nunique().eq(2).all()
    features=pd.read_csv(D/'tick_features.csv.gz')
    d=d.merge(features,on='trace',validate='1:1')
    assert len(d)==17600 and d.ticks.sum()==32963834
    for s in ('success','timeout','death'):d[s]=d.outcome.eq(s).astype(int)
    assert (d.success+d.timeout+d.death).eq(1).all()
    assert d.ticks.between(1,3600).all() and d.loc[d.timeout.eq(1),'ticks'].eq(3600).all()
    assert d.decisions.eq((d.ticks+1)//2).all()
    assert d.final_goals.map(all).mul(1-d.death).eq(d.success).all()
    for role in ['fire','water']:
        d[role+'_death']=d.dead.map(lambda x:int(role in x))
        assert d[role+'_death'].eq(d[role+'_hazard'].notna()).all()
    d['both_death']=d.fire_death*d.water_death
    assert (d.fire_death+d.water_death-d.both_death).eq(d.death).all()
    d['ppo_death']=np.where(d.role=='both',np.nan,np.where(d.role=='fire',d.fire_death,d.water_death))
    d['partner_death']=np.where(d.role=='both',np.nan,np.where(d.role=='fire',d.water_death,d.fire_death))
    for h in ('acid','water','lava'):
        d[h+'_hit']=((d.fire_hazard==h)|(d.water_hazard==h)).astype(int)
    d['completion_s']=d.ticks.where(d.success.eq(1))/60
    d['gap_s']=d.exit_gap/60
    assert d.completion_s.notna().eq(d.gap_s.notna()).all()
    for c in ('support','flagged','one_exit_timeout'):d[c]=d[c].astype(float)
    for flag in ['one_exit','mechanism_stall','missed_overlap']:
        d[flag]=d['flags'].map(lambda x:float(flag in x)).where(d.level>=3)
    assert d.flagged.equals(d[['one_exit','mechanism_stall','missed_overlap']].max(axis=1))
    assert d.loc[d.flagged.eq(1),'timeout'].eq(1).all()
    assert d.support.notna().eq(d.level.between(5,7)).all()
    d['long_solo']=d.longest_solo.ge(300).astype(int)
    d['active']=d.first_active.notna().astype(float).where(d.level>=3)
    d['verified_any']=d.first_verified.notna().astype(float).where(d.level>=3)
    d['activation_to_event_s']=(d.first_verified-d.first_active)/60
    d['relay_order']=((d.front<d.back)&d.back.notna()).astype(float).where(d.level==5)
    d['team_on']=d.team.notna().astype(float).where(d.level==8)
    d['solo_s']=d.solo_ticks/60
    d['seed']=d.train_seed.fillna(-1).astype(int)
    return d

F=['death','timeout','fire_death','water_death','both_death','ppo_death','partner_death','water_hit','lava_hit','acid_hit']
C=['flagged','one_exit','missed_overlap','mechanism_stall','one_exit_timeout','support','active','verified_any','long_solo','relay_order','team_on']
rates=['success']+F+C
rename={c:c+'_rate' for c in rates}
rename['flagged']='coordination_failure_proxy_rate'
metrics=rates+['mechanism_coverage','raw_return','discounted_return','solo_s','completion_s','gap_s','activation_to_event_s']
def aggregate(d):
    # Means of defined cells only. Equal roles -> seeds -> levels.
    key=['pair','level','seed','role']
    cell=d.groupby(key)[metrics].mean()
    seed=cell.groupby(level=[0,1,2]).mean()
    level=seed.groupby(level=[0,1]).mean()
    frames=[];summaries=[]
    for scope,x in [('cell',cell),('seed',seed),('role',cell.groupby(level=[0,1,3]).mean()),('level',level),('macro',level.groupby(level=0).mean())]:
        g=d.groupby(x.index.names)
        basics=g.agg(n=('success','size'),wins=('success','sum'),deaths=('death','sum'),timeouts=('timeout','sum'),
                     flags_n=('flagged',lambda s:s.sum(min_count=1)),verified_n=('first_verified','count'),
                     pooled_mean_s=('completion_s','mean'),pooled_sd_s=('completion_s','std'),median_s=('completion_s','median'),
                     min_s=('completion_s','min'),max_s=('completion_s','max'),pooled_gap_s=('gap_s','mean'))
        basics['q25_s']=g.completion_s.quantile(.25)
        basics['q75_s']=g.completion_s.quantile(.75)
        basics['flag_given_timeout']=basics.flags_n/g.flagged.apply(lambda v:d.loc[v.dropna().index,'timeout'].sum()).replace(0,np.nan)
        z=basics.join(x.rename(columns=rename)).reset_index()
        z.insert(0,'scope',scope);z.insert(2,'combination',z.pair.map(labels))
        frames.append(z)
    out=pd.concat(frames,ignore_index=True)
    out['train_seed']=out.pop('seed').replace(-1,np.nan).astype('Int64')
    out['level']=out.level.astype('Int64')
    keys=['scope','pair','combination','level','train_seed','role','n','wins','success_rate']
    sr=out[keys+['raw_return','discounted_return']]
    ct=out[keys+['completion_s','pooled_mean_s','pooled_sd_s','median_s','q25_s','q75_s','min_s','max_s']]
    fr=out[keys+['deaths','timeouts']+[rename[c] for c in F]]
    co=out[keys+['timeouts','flags_n','flag_given_timeout','verified_n']+[rename[c] for c in C]+['mechanism_coverage','gap_s','pooled_gap_s','solo_s','activation_to_event_s']]
    for f,n in zip([sr,ct,fr,co],['success_rate_results','completion_time_results','failure_rate_results','coordination_metrics']):save(f,n)
    test=out.query("scope=='level'").set_index(['level','pair']).sort_index()
    ref=pd.read_csv(D/'reference.csv').set_index(['level','pair']).sort_index()
    assert len(test)==len(ref)==40
    for c in ['success_rate','death_rate','timeout_rate','fire_death_rate','water_death_rate','mechanism_coverage','support_rate','one_exit_timeout_rate','raw_return','discounted_return','flag_rate','success_ticks','exit_gap']:
        col={'flag_rate':rename['flagged'],'success_ticks':'completion_s','exit_gap':'gap_s'}.get(c,c)
        np.testing.assert_allclose(test[col],ref[c]/(60 if c in ['success_ticks','exit_gap'] else 1),atol=1e-9,equal_nan=True)
    for pair in pairs[:-1]:
        u=seed.loc[pair].rename(columns=rename)
        for lvl in [*range(1,9),'macro_seed']:
            part=u.groupby(level='seed').mean() if isinstance(lvl,str) else u.loc[lvl]
            for c,v in part.items():
                summaries.append(stat(pair,lvl,c,v))
    wide=seed.success.unstack('pair').dropna(subset=main)
    assert len(wide)==24
    delta=100*(wide.pbc_hp-wide.sp_hp)
    for lvl in [*range(1,9),'macro_seed']:
        v=delta.groupby(level='seed').mean() if isinstance(lvl,str) else delta.loc[lvl]
        summaries.append(stat('pbc_hp-sp_hp',lvl,'delta_pp',v))
    summary=pd.DataFrame(summaries)
    save(summary,'statistical_summary')
    effects=pd.DataFrame({'delta_pp':delta,'sp_transfer_pp':100*(wide.sp_hp-wide.sp_sp),
                          'pbc_transfer_pp':100*(wide.pbc_hp-wide.pbc_bc)}).reset_index()
    save(effects,'paired_effects')
    return out,summary,effects

def stat(p,l,c,v):
    n=v.count();mu=v.mean();sd=v.std(ddof=1)
    # Exploratory t interval on three paired training-seed contrasts only.
    width=t.ppf(.975,n-1)*sd/np.sqrt(n) if c=='delta_pp' and n==3 and sd>1e-10 else np.nan
    fmt=lambda x:f'{x*100:.2f}%' if c.endswith('_rate') or c=='mechanism_coverage' else f'{x:.2f}'
    return dict(pair=p,level=l,metric=c,**{f'seed_{i}':v.get(i,np.nan) for i in range(3)},valid_seeds=n,
                mean=mu,sd=sd,mean_sd=fmt(mu)+' ± '+fmt(sd) if n>1 else fmt(mu) if n else '',
                ci95_low=mu-width,ci95_high=mu+width)

def references():
    h=pd.read_csv(D/'human_pair_counts.csv')
    assert h.n.sum()==372 and len(h)==120
    hh=h.assign(pair_sr=h.wins/h.n).groupby('level_id').agg(pairs=('n','size'),attempts=('n','sum'),wins=('wins','sum'),equal_pair_sr=('pair_sr','mean'),win_ticks=('win_ticks','sum'))
    hh['attempt_sr']=hh.wins/hh.attempts
    hh['mean_success_ticks']=hh.win_ticks/hh.wins
    save(hh.reset_index(),'human_reference')
    oc=pd.read_csv(D/'overcooked.csv').query("scope=='all_seeds' and partner=='hproxy' and player_order=='combined'").pivot(index='layout',columns='method',values='mean_cumulative_reward')
    oc['delta_reward']=oc.ppo_bc-oc.self_play
    orders=pd.concat([pd.read_csv(D/f'oc_{k}.csv') for k in ['self_play','ppo_bc']])
    by_order=orders.query("scope=='all_seeds' and partner=='hproxy'").pivot(index=['layout','player_order'],columns='method',values='mean_cumulative_reward')
    oc=oc.join((by_order.ppo_bc-by_order.self_play).unstack()[['ppo_first','partner_first']].add_prefix('delta_'))
    return hh,oc

def diagnostics(d):
    m=d[d.pair.isin(main)].copy()
    # Same rollout seed / role / level / training seed on both sides.
    p=m.pivot(index=['level','seed','role','eval_seed'],columns='pair',values=['success','completion_s'])
    assert len(p)==4800
    w=p.success
    same=p.completion_s.dropna()
    joint=pd.DataFrame(dict(both=w.sp_hp*w.pbc_hp,sp_only=w.sp_hp*(1-w.pbc_hp),pbc_only=w.pbc_hp*(1-w.sp_hp),neither=(1-w.sp_hp)*(1-w.pbc_hp))).groupby(level='level').sum()
    joint['mean_paired_delta_s']=(same.pbc_hp-same.sp_hp).groupby(level='level').mean()
    save(joint.reset_index(),'joint_outcomes')
    for s in [5,10,20,60]:m[f'win_by_{s}s']=m.completion_s.le(s)
    deadline=m.groupby(['level','pair'])[[f'win_by_{s}s' for s in (5,10,20,60)]].mean()
    save(deadline.reset_index(),'deadlines')
    deaths=[]
    for role in ['fire','water']:
        a=d.loc[d[role+'_death'].eq(1)].copy()
        a['victim']=role;a['hazard']=a[role+'_hazard'];a['controller']=a[role]
        a['last_action']=a[role+'_last_action']
        a['jump_30t']=a[role+'_jump_last30']
        deaths.append(a)
    victims=pd.concat(deaths)
    hazard=victims.groupby(['pair','level','role','victim','controller','hazard']).agg(victims=('trace','size'),jump_in_last_30_ticks=('jump_30t','sum'),median_tick=('ticks','median')).reset_index()
    save(hazard,'hazard_details')
    sens=[]
    for key,omit in [('level',[i]) for i in range(1,9)]+[('level',[3,5])]+[('seed',[i]) for i in range(3)]:
        y=m[~m[key].isin(omit)].groupby('pair').success.mean()
        sens.append(dict(exclude=key,ids='+'.join(map(str,omit)),sp_hp=y.sp_hp,pbc_hp=y.pbc_hp,delta_pp=100*(y.pbc_hp-y.sp_hp)))
    sens=pd.DataFrame(sens);save(sens,'sensitivity')
    return joint,deadline,hazard,sens

def cases(d):
    logs={};rows=[]
    for file in sorted(Path('trajectories').glob('*.jsonl.gz')):
        digest=hashlib.sha256(file.read_bytes()).hexdigest()
        rec=d[d.trace_sha256==digest].iloc[0]
        ts=list(map(json.loads,gzip.open(file)))
        assert len(ts)==rec.ticks and ts[-1]['reason']==rec.outcome
        logs[file.name]=ts
        prev=[False,False];active=set()
        for u in ts:
            changes=[a+(' ON' if a in u['active'] else ' OFF') for a in sorted(set(u['active'])^active)]
            changes += [f'{kind} {obj}' for kind,obj,_ in u['events'] if kind in ('cooperation','interaction')]
            changes += [name+(' enter' if now else ' leave') for name,old,now in zip(['fire','water'],prev,u['goals']) if old!=now]
            if u['reason']:changes.append(u['reason'])
            if changes:rows.append(dict(file=file.name,tick=u['tick'],seconds=u['tick']/60,events=' | '.join(changes),
                           fire_x=u['xy'][0][0],fire_y=u['xy'][0][1],water_x=u['xy'][1][0],water_y=u['xy'][1][1],
                           fire_action=u['a'][0],water_action=u['a'][1]))
            prev=u['goals'];active=set(u['active'])
    events=pd.DataFrame(rows)
    save(events,'trajectory_events')
    return logs,events
