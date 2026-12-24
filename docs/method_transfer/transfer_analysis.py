"""Rebuild tables from frozen, independently named input snapshots."""
from pathlib import Path
import hashlib, json, gzip
import numpy as np
import pandas as pd

D=Path('data')
A=Path('ablation_results')
layouts=['cramped_room','asymmetric_advantages','coordination_ring','forced_coordination','counter_circuit_o_1order']
titles=['Cramped Room','Asymmetric Advantages','Coordination Ring','Forced Coordination','Counter Circuit']
methods=['self_play','ppo_bc']

def save(frame,path):
    frame.to_csv(path,index=False,float_format='%.10g',encoding='utf-8-sig',lineterminator='\n')

def verify():
    src=pd.read_csv(D/'sources.csv')
    for r in src.itertuples():
        assert hashlib.sha256((D/r.local_name).read_bytes()).hexdigest()==r.sha256,r.local_name
    return len(src)

def overcooked():
    audit=[];inputs=[];proxies=[]
    for m in methods:
        df=pd.read_csv(D/f'oc_{m}_episodes.csv')
        meta=json.loads((D/f'oc_{m}_verification.json').read_text())
        assert meta['status']=='PASS' and meta['errors']==0 and meta['verified_checkpoints']==15
        assert len(df)==meta['episodes']==(4500 if m=='self_play' else 3000)
        proxies.append(meta['selected_hproxy'])
        train=pd.read_csv(D/f'oc_{m}_training_audit.csv')
        assert len(train)==15 and train.last_timesteps.eq(5004000).all() and train.last_iteration.eq(417).all()
        assert all(sorted(x.seed)==[0,1,2] for _,x in train.groupby('layout'))
        if m=='ppo_bc':assert train.logged_bc_frozen_true.sum()==train.logged_ppo_updated_true.sum()==6255
        audit.append(train.assign(method=m))
        inputs.append(df.assign(method=m))
    assert proxies[0]==proxies[1]
    df=pd.concat(inputs,ignore_index=True)
    key=['method','layout','training_seed','partner','player_order']
    assert df.episode_length.eq(400).all() and (df.sparse_reward==20*df.soups_delivered).all()
    assert df.groupby(key).ngroups==75 and df.groupby(key).evaluation_seed.apply(lambda x:sorted(x)==list(range(20261202,20261302))).all()
    hp=df.query("partner=='hproxy'")
    assert hp.groupby(['layout','training_seed','player_order','evaluation_seed']).method.nunique().eq(2).all()
    plus=hp.assign(player_order='combined')
    full=pd.concat([df,plus],ignore_index=True)
    raw=full.groupby(key).agg(n=('episode','size'),reward=('sparse_reward','mean'),sd_episode=('sparse_reward','std'),
        soups=('soups_delivered','mean'),steps=('episode_length','mean')).reset_index()
    raw=raw.merge(pd.concat(audit).rename(columns={'seed':'training_seed','status':'training_evidence'}),on=key[:3],validate='many_to_one')
    raw['hproxy_seed']=raw.layout.map({k:v['seed'] for k,v in proxies[0].items()}).where(raw.partner.eq('hproxy')).astype('Int64')
    assert len(raw)==105 and raw.query("player_order!='combined'").n.sum()==7500
    params=pd.read_csv(D/'overcooked_hyperparameters.csv')
    part=params[params.layout.isin(layouts)&params.method.isin(['PPO Self-play','PPO-BC'])].copy()
    part['method']=part.method.map({'PPO Self-play':'self_play','PPO-BC':'ppo_bc'})
    cfg=part.pivot(index=['method','layout'],columns='parameter',values='actual_group_5m').reset_index()
    cfg['kl_start']=cfg.initial_kl_coeff.fillna(cfg.kl_coeff)
    cfg['bc_transition']=cfg.self_play_annealing.fillna('p=0')
    cfg=cfg[['method','layout','lr','gamma','gae_lambda','ppo_clip','grad_clip','vf_loss_coeff','kl_start','shaping_horizon','bc_transition']]
    cfg=cfg.assign(train_batch=12000,minibatch=2000,epochs=8,rollout_workers=2,train_steps=5004000,eval_horizon=400)
    assert cfg.notna().all().all()
    save(cfg,'overcooked_configuration.csv')
    raw=raw.merge(cfg,on=['method','layout'],validate='many_to_one')
    save(raw,'overcooked_experiment_summary.csv')
    view=raw.groupby(['method','layout','partner','player_order']).agg(n=('n','sum'),reward=('reward','mean'),sd_seed=('reward','std'),soups=('soups','mean')).reset_index()
    ref=pd.concat([pd.read_csv(D/f'oc_{m}_evaluation_summary.csv') for m in methods]).query("scope=='all_seeds'")
    check=view.merge(ref,on=['method','layout','partner','player_order'],validate='1:1')
    assert len(check)==len(view)==35
    for a,b in [('reward','mean_cumulative_reward'),('sd_seed','sd_between_seeds'),('soups','mean_soups')]:
        np.testing.assert_allclose(check[a],check[b],atol=1e-8)
    save(view,'overcooked_by_order.csv')
    wide=raw.query("partner=='hproxy'").pivot(index=['layout','training_seed','player_order'],columns='method',values='reward')
    wide['delta']=wide.ppo_bc-wide.self_play
    save(wide.reset_index(),'overcooked_seed_effects.csv')
    primary=wide.xs('combined',level='player_order')
    res=primary.groupby(level=0).mean().loc[layouts]
    res['sd_delta']=primary.groupby(level=0).delta.std()
    res['sp_sp']=view.query("partner=='ppo'").set_index('layout').reward
    res['sp_drop_pct']=(1-res.self_play/res.sp_sp)*100
    res['bc_hp']=pd.read_csv(D/'bc_reference.csv').query("player_order=='combined'").set_index('layout').mean_cumulative_reward
    for order in ['ppo_first','partner_first']:
        res['delta_'+order]=wide.xs(order,level='player_order').groupby(level=0).delta.mean()
    paper=pd.read_csv(D/'paper_comparison.csv').query("order=='combined' and partner=='hproxy' and method!='bc'")
    assert paper.paper_extraction.eq('derived_visual_average').all()
    for m in methods:
        v=paper[paper.method==m].set_index('layout')
        np.testing.assert_allclose(res[m],v.loc[layouts,'replication_mean'])
        res['paper_approx_'+m]=v.paper_mean_approx
        res['gap_vs_paper_approx_'+m]=res[m]-res['paper_approx_'+m]
    save(res.reset_index(),'overcooked_paper_comparison.csv')
    return raw,view,primary,res,cfg

def fwg():
    sets=[];h={};training=[]
    for m in methods:
        meta=json.loads((D/f'fwg_{m}.json').read_text())
        a=pd.read_csv(D/f'fwg_{m}_training.csv')
        assert len(a)==24 and a.ticks.ge(5000000).all()
        assert (a.ppo_samples+a.bc_samples==2*a.decisions).all()
        training.append(a.assign(method=m))
        for i in range(1,9):
            digest=meta['models'][f'L{i:02}/hproxy']['weight_sha256']
            assert h.setdefault(i,digest)==digest
            for seed in range(3):
                c=meta['models'][f'L{i:02}/{m}/s{seed}']['config']
                assert (c['repeat'],c['policy']['obs_dim'],c['budget'],c['gamma_tick'],c['horizon'])==(2,664,5000000,.995,3600)
        sets.extend(map(json.loads,gzip.open(D/f'fwg_{m}.jsonl.gz')))
    z=pd.DataFrame(sets)
    assert len(z)==17600 and z.trace.is_unique
    g=z.groupby(['pair','level','train_seed','role'],dropna=False)
    assert g.ngroups==176 and g.eval_seed.apply(lambda x:sorted(x)==list(range(810000,810100))).all()
    for name in ['success','death','timeout']:z[name]=z.outcome.eq(name).astype(int)
    assert z[['success','death','timeout']].sum(axis=1).eq(1).all()
    z['missed']=z['flags'].map(lambda flags:'missed_overlap' in flags)
    z['both']=z.first_exit.map(len).eq(2)
    z['support']=z.support.astype(float)
    z['partner_dead']=[int(('water' if r.role=='fire' else 'fire') in r.dead) if r.role!='both' else np.nan for r in z.itertuples()]
    z['time_s']=z.ticks.where(z.success==1)/60
    refs=z.groupby(['level','pair']).success.mean().unstack()
    ref=pd.read_csv(D/'fwg_reference.csv').pivot(index='level',columns='pair',values='success_rate')
    np.testing.assert_allclose(refs,ref)
    x=z[z.pair.isin(['sp_hp','pbc_hp'])].copy()
    assert x.groupby(['level','train_seed','role','eval_seed']).pair.nunique().eq(2).all()
    stats=x.groupby(['level','pair','train_seed','role'])[['success','death','timeout','partner_dead','support','both','missed','time_s']].mean()
    save(stats.reset_index(),'fwg_role_metrics.csv')
    wide=stats.success.unstack('pair')*100
    wide['delta_pp']=wide.pbc_hp-wide.sp_hp
    primary=wide.groupby(level=[0,1]).mean()
    save(primary.reset_index(),'fwg_seed_effects.csv')
    result=refs*100
    result['delta_pp']=primary.groupby(level=0).delta_pp.mean()
    result['sd_delta_pp']=primary.groupby(level=0).delta_pp.std()
    for role in ['fire','water']:
        result['delta_'+role]=wide.xs(role,level='role').groupby(level=0).delta_pp.mean()
    result['sp_change_pp']=result.sp_hp-result.sp_sp
    result['ppo_bc_change_pp']=result.pbc_hp-result.pbc_bc
    save(result.reset_index(),'fwg_by_level_pct.csv')
    tr=pd.concat(training).groupby('method')[['ticks','decisions','ppo_samples','bc_samples']].sum()
    save(tr.reset_index(),'fwg_training_budget.csv')
    return x,primary,result,tr

def robustness(oc,fw):
    rows=[]
    for name,v,unit in [('Overcooked',oc.delta,'reward_400'),('FWG',fw.delta_pp,'percentage_points')]:
        by=v.groupby(level=0).mean()
        for k,drop in [('all',[])]+[('leave_one_out',[l]) for l in by.index]+([('exclude_two_largest',by.nlargest(2).index.tolist())]):
            u=by.drop(drop)
            rows.append([name,unit,k,'+'.join(map(str,drop)),len(u),u.mean(),(u>1e-9).sum(),(u< -1e-9).sum(),(u.abs()<=1e-9).sum()])
    out=pd.DataFrame(rows,columns='game unit analysis omitted n_units mean_delta positive negative tied'.split())
    save(out,'sensitivity_by_game.csv')
    return out

def controls():
    df=pd.read_csv(A/'partner_observation_episodes.csv')
    k=['method','train_seed','ppo_role','eval_seed']
    p=df.pivot(index=k,columns='condition',values='success')
    assert len(df)==240 and len(p)==120 and p.notna().all().all()
    assert set(df.eval_seed)==set(range(970000,970010))
    assert p.groupby(level=[0,1,2]).size().eq(10).all()
    p['loss']=(p.intact==1)&(p.masked==0)
    p['gain']=(p.intact==0)&(p.masked==1)
    p['delta_pp']=100*(p.masked-p.intact)
    parts=[]
    for group in [['method'],['method','train_seed'],['method','ppo_role'],k[:3]]:
        g=p.groupby(level=group).agg(pairs=('intact','size'),intact_wins=('intact','sum'),masked_wins=('masked','sum'),lost=('loss','sum'),gained=('gain','sum'),delta_pp=('delta_pp','mean')).reset_index()
        g['scope']='+'.join(group);parts.append(g)
    s=pd.concat(parts,ignore_index=True)
    save(s,A/'partner_observation_results.csv')
    return s

def diagnostics(x,op,fp):
    nav=pd.read_csv(D/'navigation_controls.csv')
    subset=nav.query('report=="independent_last" and mode=="stochastic"').copy()
    assert len(subset)==3 and subset.episodes.eq(50).all() and subset.seed.eq(0).all()
    subset['level']=1
    save(subset,A/'navigation_repeat_pilot.csv')
    ab=pd.read_csv(A/'partner_observation_episodes.csv')
    manifest=json.loads((A/'partner_observation_design.json').read_text())
    for key,digest in manifest['models'].items():
        method='ppo_bc' if 'ppo_bc' in key else 'self_play'
        assert json.loads((D/f'fwg_{method}.json').read_text())['models'][key]['weight_sha256']==digest
    assert (ab.both_reached==ab.success+ab.missed_overlap).all()
    stages=ab.groupby(['method','condition']).agg(n=('success','size'),coverage=('mechanism_coverage','mean'),
                both=('both_reached','sum'),missed=('missed_overlap','sum'),wins=('success','sum')).reset_index()
    save(stages,A/'partner_observation_stages.csv')
    wins=x.groupby(['level','pair']).success.sum().unstack()
    wins['extra_wins']=wins.pbc_hp-wins.sp_hp
    save(wins.reset_index(),'fwg_win_contributions.csv')
    per_seed=[]
    for name,d,metric,unit in [('Overcooked',op,'delta','reward_400'),('FWG',fp,'delta_pp','pp')]:
        for seed,v in d.groupby(level=1):
            a=v[metric]
            per_seed.append([name,unit,seed,a.mean(),(a>1e-9).sum(),(a< -1e-9).sum(),(abs(a)<=1e-9).sum()])
    summary=pd.DataFrame(per_seed,columns='game unit seed mean_delta positive negative tied'.split())
    save(summary,'seed_consistency.csv')
    return subset,stages,wins,summary
