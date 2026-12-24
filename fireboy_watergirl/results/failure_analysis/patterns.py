"""Describe logged outcomes without assigning blame to either policy."""
import gzip,hashlib,json
import numpy as np
import pandas as pd
from pathlib import Path
D=Path('data')
T=Path('failure_case_trajectories')
R=Path('failure_case_replays')
pairs=['sp_hp','pbc_hp']
names={'sp_hp':'SP','pbc_hp':'PPO-BC','sp_sp':'SP + SP','pbc_bc':'PPO-BC + BC','hp_hp':'HProxy × 2'}
labels={'hazard':'Chạm hồ nguy hiểm','exit_timing':'Lệch thời điểm ở đích','team_separate':'Đến cần chung khác lúc','team_direction':'Cùng vùng, thiếu hướng chung','team_access':'Chưa đủ hai vai tới cần','relay_gap':'Thiếu nút sau','solo_exit':'Chỉ một vai từng tới đích','no_activation':'Chưa bật cơ chế','mechanism_stall':'Chững sau kích hoạt','other_timeout':'Hết giờ khác'}
key=['level','train_seed','role','eval_seed']
def save(df,file):
    df.to_csv(file,index=False,encoding='utf-8-sig',lineterminator='\n',float_format='%.10g')

def load():
    rows=[];proxy={}
    for m,n in [('self_play',8000),('ppo_bc',9600)]:
        meta=json.loads((D/(m+'.json')).read_text())
        for i in range(1,9):
            digest=meta['models'][f'L{i:02}/hproxy']['weight_sha256']
            assert proxy.setdefault(i,digest)==digest
        a=list(map(json.loads,gzip.open(D/(m+'.jsonl.gz'))))
        assert len(a)==n
        rows+=a
    d=pd.DataFrame(rows)
    for f in ['tick_features','tick_evidence']:
        d=d.merge(pd.read_csv(D/(f+'.csv.gz')),on='trace',validate='1:1',suffixes=('','_check'))
    assert len(d)==17600 and d.ticks.sum()==32963834
    assert d.groupby(['level','pair','train_seed','role'],dropna=False).eval_seed.apply(lambda a: sorted(a)==list(range(810000,810100))).all()
    assert d.trace.is_unique and d.trace_sha256.str.len().eq(64).all()
    for k in ['success','death','timeout']:d[k]=d.outcome.eq(k)
    assert (d[['success','death','timeout']].sum(axis=1)==1).all()
    assert d.loc[d.timeout,'ticks'].eq(3600).all()
    extra=pd.read_csv(D/'mechanism_evidence.csv')
    assert len(extra)==4400
    d=d.merge(extra,on='trace',validate='1:1',how='left')
    assert d.level.isin([7,8]).eq(d.fire_max_x.notna()).all()
    d['exits']=d.first_exit.map(len)
    d['activation']=d.activated.map(bool)
    d['verified_count']=d.verified.map(len)
    d['mechanism_stall']=d['flags'].map(lambda a:'mechanism_stall' in a)
    d['missed']=d.timeout & d.exits.eq(2)
    assert (d.loc[d.level>=3,'missed']==d.loc[d.level>=3,'flags'].map(lambda a:'missed_overlap' in a)).all()
    d['near_miss']=d.missed & d.min_exit_separation.le(30)
    d['last_gap']=d.ticks-d.last_progress
    d['lone_wait']=d.timeout & d.longest_solo.ge(300)
    d['relay_gap']=d.timeout & d.level.eq(5) & d.front_ticks.gt(0) & d.back_ticks.eq(0)
    d['both_visit']=d.team_fire.gt(0)&d.team_water.gt(0)
    d['joint']=d.joint_zone.gt(0)
    d['team_on']=d.joint_right.gt(0)
    assert d.team_on.eq(d.team.notna()).all()
    for w in (150,300,600):
        d[f'static{w}']=d.timeout&d.last_gap.ge(w)&d[f'fire_span{w}'].eq(0)&d[f'water_span{w}'].eq(0)
    for r in ['fire','water']:
        assert d[r+'_hit'].fillna('').eq(d[r+'_hazard'].fillna('')).all()
        assert d[r+'_jump30'].eq(d[r+'_jump_last30']).all()
        assert d[r+'_last_action'].eq(d[r+'_last_action_check']).all()
        d[r+'_loop']=(d.timeout&d.last_gap.ge(300)&d[r+'_path300'].ge(300)&d[r+'_net300'].le(30))
        d[r+'_first']=d.first_exit.map(lambda a:a.get(r))
        d[r+'_dead']=d[r+'_hit'].notna()
        d[r+'_no_jump']=d[r+'_dead']&d[r+'_jump30'].eq(0)
    d['loop']=d.fire_loop|d.water_loop
    d['no_jump']=d.fire_no_jump|d.water_no_jump
    d['completion_s']=d.ticks.where(d.success)/60
    d['tag']=np.select([d.success,d.death,d.missed,d.timeout&d.both_visit&~d.joint,
                d.timeout&d.joint&~d.team_on,d.timeout&d.level.eq(8)&~d.both_visit,d.relay_gap,d.exits.eq(1),d.level.ge(3)&~d.activation,d.mechanism_stall],
            ['success',*list(labels)[:-1]],default='other_timeout')
    assert d.tag.eq('hazard').eq(d.death).all()
    d['case_id']=[f"L{r.level:02}_{r.pair}_s{int(r.train_seed) if pd.notna(r.train_seed) else 'NA'}_{r.role}_{r.eval_seed}" for r in d.itertuples()]
    assert d.case_id.is_unique
    x=d[d.pair.isin(pairs)].copy()
    assert len(x)==9600 and x.groupby(key).size().eq(2).all()
    x.train_seed=x.train_seed.astype(int)
    x['method']=x.pair.map({'sp_hp':'self_play','pbc_hp':'ppo_bc'})
    for agent in ['ppo','hp']:
        sel=x.role.eq('fire') if agent=='ppo' else x.role.eq('water')
        for f in ['dead','no_jump','first','loop','hit']:
            x[agent+'_'+f]=x['fire_'+f].where(sel,x['water_'+f])
    assert (x.ppo_dead|x.hp_dead).eq(x.death).all()
    for actor in ['ppo','hp']:
        sel=x.role.eq('fire') if actor=='ppo' else x.role.eq('water')
        x[actor+'_zone']=x.team_fire.where(sel,x.team_water)
        x[actor+'_max_x']=x.fire_max_x.where(sel,x.water_max_x)
    x['victim']=np.select([x.ppo_dead&x.hp_dead,x.ppo_dead,x.hp_dead],['both','PPO','HProxy'],default='')
    alt=x[key+['pair','case_id','outcome','tag']].copy()
    alt['pair']=alt.pair.map(dict(zip(pairs,pairs[::-1])))
    x=x.merge(alt,on=key+['pair'],validate='1:1',suffixes=('','_other'))
    assert x.outcome_other.notna().all()
    ref=pd.read_csv(D/'failure_rate_results.csv').query("scope=='cell' and pair in @pairs")
    check=x.groupby(['pair']+key[:3])[['success','death','timeout']].sum().reset_index()
    c=check.merge(ref,on=['pair']+key[:3],validate='1:1')
    assert len(c)==96 and (c[['success','death','timeout']].values==c[['wins','deaths','timeouts']].values).all()
    return d,x

secondary=['no_jump','near_miss','lone_wait','relay_gap','mechanism_stall','static150','static300','static600','loop']
def tables(d,x):
    failures=x[~x.success].copy()
    assert len(failures)==8299
    sel=pd.read_csv('representatives.csv') if Path('representatives.csv').exists() else None
    if sel is not None:
        failures['included']=failures.case_id.isin(sel.case_id)
    cols=['case_id','method','pair']+key+['outcome','tag','victim','ppo_hit','hp_hit','fire_hit','water_hit',
        'ticks','decisions','raw_return','discounted_return','fire_first','water_first','exits','min_exit_separation',
        'longest_solo','last_progress','activated','verified','support','one_exit_timeout','flags','mechanism_coverage',
        'front_ticks','back_ticks','lift_top_ticks','team_fire','team_water','ppo_zone','hp_zone','ppo_max_x','hp_max_x','and_open','lift_rider_top','lift_both_top','joint_zone','joint_right',
        'fire_last_action','water_last_action','fire_jump30','water_jump30','ppo_no_jump','hp_no_jump',
        'fire_loop','water_loop']+secondary+['case_id_other','outcome_other','tag_other','trace','trace_sha256']
    for k in ['activated','verified','flags']:failures[k]=failures[k].map(lambda a:'|'.join(a))
    save(failures[cols+(['included'] if sel is not None else [])],'failure_cases.csv')
    diagnostics=[];patterns=[]
    for fields in [['pair'],['pair','level'],['pair','train_seed'],['pair','role'],['pair','level','role'],['pair','level','train_seed'],['pair','level','train_seed','role']]:
        for val,a in x.groupby(fields):
            info={'scope':'+'.join(fields),**dict(zip(fields,val))}
            n=len(a);fail=n-a.success.sum()
            desc=dict(**info,n=n,wins=a.success.sum(),failures=fail,success_pct=100*a.success.mean(),
                        mean_win_s=a.completion_s.mean(),deaths=a.death.sum(),timeouts=a.timeout.sum())
            diagnostics.append(dict(**desc,**{k:int(a[k].sum()) for k in secondary+['ppo_dead','hp_dead','ppo_no_jump','hp_no_jump','fire_dead','water_dead']},
                **{'primary_'+k:int(a.tag.eq(k).sum()) for k in list(labels)[1:]}))
            for k,num in a.tag.value_counts().reindex(labels,fill_value=0).items():
                patterns.append(dict(**info,tag=k,n=n,failures=fail,count=num,pct_all=100*num/n,pct_failed=100*num/fail if fail else np.nan))
    save(pd.DataFrame(diagnostics),'performance_links.csv')
    freq=pd.DataFrame(patterns)
    save(freq,'failure_patterns.csv')
    joint=x.query("pair=='sp_hp'").groupby(['level','tag','tag_other']).size().rename('paired_n').reset_index().rename(columns={'tag':'SP','tag_other':'PPO_BC'})
    assert joint.paired_n.sum()==4800
    save(joint,'paired_outcomes.csv')
    alt=d.groupby(['level','pair']).agg(n=('trace','size'),wins=('success','sum'),deaths=('death','sum'),timeouts=('timeout','sum'),
             success_pct=('success','mean'),both_visit=('both_visit','sum'),joint=('joint','sum'),team_on=('team_on','sum')).reset_index()
    alt.success_pct*=100
    alt.loc[alt.level!=8,['both_visit','joint','team_on']]=np.nan
    save(alt,'partner_comparison.csv')
    return freq,joint,alt
