"""Run with python build_tables.py /path/to/Human-AI-Coordination. No training required."""
from pathlib import Path
import sys,json,os
import pandas as pd
import numpy as np
OUT=Path(__file__).resolve().parent
def save(z,name):
    z.to_csv(OUT/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.8g',lineterminator='\n')
def overcooked(repo):
    folder=repo/'overcooked/results/evaluation'
    d=pd.concat([pd.read_csv(folder/('formal_'+m)/'episode_rewards.csv').assign(method=label)
                 for m,label in [('selfplay','SP'),('ppo_bc','PPO-BC')]],ignore_index=True)
    d['model']=np.where(d.partner.eq('ppo'),'SP + SP',d.method+' + HProxy')
    assert len(d)==7500 and d.episode_length.eq(400).all() and d.sparse_reward.eq(d.soups_delivered*20).all()
    keys=['layout','model','training_seed','player_order']
    assert d.groupby(keys).evaluation_seed.apply(lambda a:sorted(a)==list(range(20261202,20261302))).all()
    pairs=d[d.partner!='ppo'].pivot(index=['layout','training_seed','player_order','evaluation_seed'],columns='method',values='soups_delivered').reset_index()
    assert len(pairs)==3000 and not pairs.isna().any().any()
    pairs['delta_soups']=pairs['PPO-BC']-pairs['SP']
    save(pairs,'overcooked_matched_soups')
    d['zero']=d.soups_delivered.eq(0)
    d['positive']=d.soups_delivered.where(~d.zero)
    pieces=[]
    for seed,order in [(True,True),(True,False),(False,True),(False,False)]:
        k=keys[:2]+(['training_seed'] if seed else [])+(['player_order'] if order else [])
        out=d.groupby(k).agg(n=('zero','size'),mean_reward=('sparse_reward','mean'),mean_soups=('soups_delivered','mean'),
            median_soups=('soups_delivered','median'),zero_n=('zero','sum'),zero_rate=('zero','mean'),
            soups_if_positive=('positive','mean'),p25=('soups_delivered',lambda s:s.quantile(.25)),p75=('soups_delivered',lambda s:s.quantile(.75))).reset_index()
        if not seed:out['training_seed']='all'
        if not order:out['player_order']='all'
        pieces.append(out)
    result=pd.concat(pieces,ignore_index=True)
    save(result,'overcooked_by_model')
    bc=pd.read_csv(folder/'formal_bc/summary_by_position.csv')
    assert bc.n.sum()==1000
    ref=bc.pivot(index='layout',columns='player_order',values='mean_reward')
    ref['mean']=ref.mean(axis=1)
    save(ref.reset_index(),'overcooked_bc_reference')
    zero=result.query("training_seed=='all' and player_order=='all'")
    print(zero.round(3).to_string(index=False))
    print(result.query("training_seed=='all' and player_order!='all' and model!='SP + SP'")[['layout','model','player_order','mean_reward','zero_n','soups_if_positive']].round(3).to_string(index=False))
    print(result.query("training_seed!='all' and player_order=='all'")[['layout','model','training_seed','mean_reward','zero_n']].round(2).to_string(index=False))
def fwg(repo):
    wd=Path.cwd()
    base=repo/'fireboy_watergirl/results/failure_analysis'
    sys.path.insert(0,str(base))
    os.chdir(base)
    import patterns as p
    d,x=p.load()
    os.chdir(wd)
    ev=pd.read_csv(OUT/'stage_evidence.csv.gz')
    assert len(ev)==17600 and ev.trace.is_unique
    d=d.merge(ev,on='trace',validate='1:1')
    assert len(d)==17600
    pairs=d[d.pair.isin(p.pairs)].pivot(index=p.key,columns='pair',values='outcome').reset_index()
    assert len(pairs)==4800 and not pairs.isna().any().any()
    times=d[d.pair.isin(p.pairs)].pivot(index=p.key,columns='pair',values='completion_s').add_suffix('_seconds')
    pairs=pairs.join(times,on=p.key,validate='1:1')
    pairs['train_seed']=pairs.train_seed.astype(int)
    save(pairs,'fwg_matched_outcomes')
    for who in ['fire','water']:
        d[who+'_at_exit']=d[who+'_first'].notna().astype(int)
        d[who+'_acid']=d[who+'_hit'].eq('acid').astype(int)
        d[who+'_no_command']=d[who+'_jump_commands'].eq(0).astype(int)
    d['both_at_exit']=d.exits.eq(2)
    d['both_on']=d.fire_own_lever_on.eq(1)&d.water_own_lever_on.eq(1)
    d['both_past']=d.fire_past_gate.eq(1)&d.water_past_gate.eq(1)
    d['both_center']=d.fire_center_platform.eq(1)&d.water_center_platform.eq(1)
    d['both_lower']=d.fire_lower_floor.eq(1)&d.water_lower_floor.eq(1)
    d['both_ascend']=d.fire_ascending_contact.eq(1)&d.water_ascending_contact.eq(1)
    d['either_ascend']=d.fire_ascending_contact.eq(1)|d.water_ascending_contact.eq(1)
    d['either_left']=d.fire_left_step.eq(1)|d.water_left_step.eq(1)
    d['ppo_team_visit']=d.team_fire.where(d.role.eq('fire'),d.team_water).gt(0)
    d['partner_team_visit']=d.team_water.where(d.role.eq('fire'),d.team_fire).gt(0)
    d['both_near']=d.closest_zone_ticks.between(1,30)
    d['front_on']=d.front.notna();d['back_on']=d.back.notna()
    d['lift_top']=d.lift_top_ticks.gt(0)
    d['hit_after']=d.fire_died_after_exit.eq(1)|d.water_died_after_exit.eq(1)
    d['other_exit_on_death']=d.death & d.exits.ge(1)
    by=['pair','level']
    parts=[]
    for keys in [by,by+['train_seed'],by+['role'],by+['train_seed','role']]:
        view=d[d.train_seed.notna()] if 'train_seed' in keys else d
        tab=view.groupby(keys).agg(n=('success','size'),wins=('success','sum'),success_rate=('success','mean'),
            deaths=('death','sum'),timeouts=('timeout','sum'),mean_win_s=('completion_s','mean'),
            ever_both=('both_at_exit','sum'),missed=('missed','sum'),at_least_one_before_death=('other_exit_on_death','sum'),
            personal_death_after_exit=('hit_after','sum')).reset_index()
        if 'role' not in keys:tab['role']='all'
        if 'train_seed' not in keys:tab['train_seed']='all'
        else:tab['train_seed']=tab.train_seed.astype(int)
        parts.append(tab)
    full=pd.concat(parts,ignore_index=True)
    save(full,'fwg_by_model')
    ref=pd.read_csv(base/'partner_comparison.csv')
    check=full.query("role=='all' and train_seed=='all'").merge(ref,on=by,validate='1:1')
    for k in ['n','wins','deaths','timeouts']:assert (check[k+'_x']==check[k+'_y']).all()
    assert len(check)==40
    common=['both_at_exit','missed','success']
    special={1:['other_exit_on_death','hit_after'],2:['both_center','other_exit_on_death','hit_after'],
        3:['both_on','both_past'],4:['both_on','both_past'],5:['front_on','back_on','support','both_past'],
        6:['both_lower','either_left','activation','loop'],7:['lift_top','either_ascend','both_ascend','lift_rider_top','support','both_lower'],
        8:['and_open','both_visit','both_near','joint','team_on']}
    metrics=['dead','no_jump','no_command','acid','at_exit','left_exit','died_after_exit']
    extra={1:['past_pool'],2:['side_platform','center_platform'],3:['own_lever_zone','own_lever_on','past_gate'],
        4:['own_lever_zone','own_lever_on','past_gate'],5:['past_gate','returned'],
        6:['right_step','lower_floor','left_step','middle_floor'],7:['lift_contact','ascending_contact','top_contact','lower_floor','upper_floor'],
        8:['past_gate','past_team','past_final']}
    team=[]; actors=[]
    for l,g in d.groupby('level'):
        g=g.copy()
        for col in metrics+extra[l]:
            for who in ['ppo','partner']:
                sel=g.role.eq('fire') if who=='ppo' else g.role.eq('water')
                g[who+'_'+col]=g['fire_'+col].where(sel,g['water_'+col]).where(~g.role.eq('both'))
        for mode in ['all','seed','role','cell']:
            group=['pair']+(['train_seed'] if mode in ['seed','cell'] else [])+(['role'] if mode in ['role','cell'] else [])
            for key,z in g.groupby(group):
                info=dict(level=l,scope=mode,n=len(z),role='all',train_seed='all')
                info.update(dict(zip(group,key)))
                if info['train_seed']!='all':info['train_seed']=int(info['train_seed'])
                record={**info,**{c:int(z[c].sum()) for c in special[l]+common}}
                if l==8:
                    gap=z.loc[z.both_visit & ~z.joint,'closest_zone_ticks']
                    record['disjoint_n']=len(gap)
                    record['disjoint_median_ticks']=gap.median() if len(gap) else None
                    if not z.role.eq('both').all():
                        record['ppo_max_x']=z.fire_max_x.where(z.role.eq('fire'),z.water_max_x).max()
                        for c in ['ppo_team_visit','partner_team_visit']:record[c]=z[c].sum()
                team.append(record)
                for who in ['fire','water']+([] if z.role.eq('both').all() else ['ppo','partner']):
                    actors.append({**info,'actor':who,**{c:int(z[who+'_'+c].sum()) for c in metrics+extra[l]}})
    a=pd.DataFrame(actors);t=pd.DataFrame(team)
    save(a,'fwg_actor_stages');save(t,'fwg_team_stages')
    print(full.query("role!='all' and train_seed=='all' and pair in ['sp_hp','pbc_hp']")[['level','pair','role','wins','deaths','timeouts','mean_win_s']].round(2).sort_values(['level','pair']).to_string(index=False))
    for l in special:
        print(l,t[(t.level==l)&(t.scope=='all')][['pair']+special[l]+common].to_string(index=False))
        print(a[(a.scope=='all')&(a.level==l)&a.actor.isin(['ppo','partner'])&a.pair.isin(['sp_hp','pbc_hp'])][['pair','actor']+metrics+extra[l]].to_string(index=False))
    print('L8',d[d.level.eq(8)&d.both_visit&~d.joint].groupby('pair').closest_zone_ticks.describe().to_string())
def diagnostics(repo):
    base=repo/'fireboy_watergirl/results'
    sel=pd.read_csv(base/'human_models/candidate_screening.csv').query("selected_after_reselection").filter(regex='^(level|purpose|seed|selected_report_(success_rate|death_rate|timeout_rate|episodes|takeoffs))$')
    assert len(sel)==16
    save(sel,'human_model_diagnostics')
    train=base/'formal_training'
    z=pd.read_csv(train/'ppo_bc/bc_by_role.csv')
    z['team_on']=z.controls.map(lambda a:json.loads(a).get('levers:L15_TEAM',0)).where(z.level.eq(8))
    bc=z.groupby(['level','seed','nominal_ticks','actual_ticks'])[['episodes','wins','team_on']].sum(min_count=1).reset_index().assign(pair='pbc_bc')
    sp=pd.read_csv(train/'self_play/screens.csv').rename(columns={'success':'wins','ticks':'actual_ticks'}).assign(pair='sp_sp')
    out=pd.concat([bc,sp[['level','seed','actual_ticks','episodes','wins','pair']]],ignore_index=True)
    out['success_rate']=out.wins/out.episodes
    save(out,'training_screens')
if __name__=='__main__':
    repo=Path(sys.argv[1]).resolve()
    diagnostics(repo)
    overcooked(repo)
    fwg(repo)
