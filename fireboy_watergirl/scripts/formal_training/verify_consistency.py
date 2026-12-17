"""Final integration evidence audit. Never launches formal training or approves release.
Consumes existing trusted model/pilot artifacts; default real-BC check is a 512-tick smoke.
"""
import argparse,json,math,sys,os,subprocess
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from training.common.contract import load_config,read_json,write_json,sha_file,interface_recipe_sha

def common_contract():
    rows=[]
    for profile in ('smoke','pilot'):
        for level in range(1,9):
            for seed in (0,1,2):
                a,b=[load_config(profile,m,level,seed) for m in ('self_play','ppo_bc')]
                assert {k:v for k,v in a.items() if k not in ('method','schedule')}=={k:v for k,v in b.items() if k not in ('method','schedule')}
                assert a['policy']['obs_dim']==664 and a['policy']['actions']==6 and a['repeat']==2 and a['horizon']==3600
                assert a['interface_sha256']==interface_recipe_sha()
                assert a['schedule']==[[0,0],[1,0]]
                rows.append(dict(profile=profile,level=level,seed=seed,interface_sha256=a['interface_sha256'],common_sha256=a['common_sha256']))
    return rows

def unique_files(roots,name,predicate):
    files={}
    for root in roots:
        for p in Path(root).rglob(name):
            if predicate(p):files.setdefault(sha_file(p),p)
    return list(files.values())

def audit_human(roots):
    from training.common.checkpoint import load_human
    from training.behavior_cloning.human_train import rank_proxy,verify_candidate
    settings=read_json(ROOT/'configs/formal_training/human_baseline.json')
    table={};paths={}
    for p in unique_files(roots,'selected.pt',lambda p:p.parent.name in ('bc','hproxy') and p.parent.parent.name in [f'L{i:02}' for i in range(1,9)] and (p.parent.parent.parent/'reselection_report.json').is_file()):
        purpose=p.parent.name;l=int(p.parent.parent.name[1:]);key=(l,purpose)
        reselection=read_json(p.parent.parent.parent/'reselection_report.json')
        assert reselection['status']=='COMPLETE_REVIEW_REQUIRED'
        assert reselection['plan']['selection_policy']=='success_reward_death_nll_seed' and reselection['plan']['training_configuration']==settings
        plan_row=next(x[purpose] for x in reselection['plan']['levels'] if x['level']==l)
        if key in table:raise ValueError(f'Multiple different selected checkpoints for {key}')
        _,identity=load_human(p,purpose,expected_level=l)
        sel=read_json(p.parent/'selection.json');c=read_json(p.parent/'candidates.json');meta=read_json(p.parent/'config.json')
        assert meta['level']==l and meta['purpose']==purpose and meta['settings']==settings and not meta['smoke']
        assert sel['status']=='SELECTED' and sel['selected_sha256']==identity['file_sha256']
        assert meta['dataset']['dataset_sha256']==identity['dataset_sha256'] and not meta['dataset']['leakage']
        assert sorted(x['seed'] for x in c)==settings['seeds_by_purpose'][purpose]
        assert all(x['screen']['episodes']==settings['selection_episodes'] and x['screen']['level']==l and x['screen']['mode']=='stochastic' and x['screen']['seed_base']==700000+l*1000 for x in c)
        for row in c:
            verify_candidate(row,p.parent/f"seed_{row['seed']}",settings,False)
            if settings['patience'] is None:assert row.get('trained_epochs')==settings['max_epochs']
        chosen=c[0] if purpose=='bc' else min(c,key=rank_proxy)
        if purpose=='hproxy':assert sel['selection_policy']=='success_reward_death_nll_seed'
        assert plan_row['new_seed']==chosen['seed'] and plan_row['new_candidate_sha256']==chosen['checkpoint_sha256']
        if purpose=='bc':assert plan_row['old_selected_sha256']==identity['file_sha256']
        assert chosen['seed']==identity['selected_seed']==sel['chosen']['seed']
        assert chosen['rank']==sel['chosen']['rank']
        ev=p.parent.parent/'evaluation'/purpose/'summary.json'
        ev_status='MISSING'
        if ev.is_file():
            e=read_json(ev);assert e['identity']==identity
            assert len(e['results'])==1 and e['results'][0]['level']==l
            assert e['results'][0]['seed_base']==820000+l*1000
            assert e['results'][0]['mode']=='stochastic' and e['results'][0]['episodes']==settings['report_episodes']
            ev_status='PASS'
        table[key]=dict(level=l,purpose=purpose,identity=identity,candidate_count=len(c),screen_success_rate=chosen['screen']['success_rate'],screen_mean_raw_return=chosen['screen']['mean_raw_return'],trained_epochs=next(x['trained_epochs'] for x in plan_row['candidates'] if x['seed']==chosen['seed']),independent_rollout=ev_status)
        paths[key]=p
    for l in range(1,9):
        if (l,'bc') in table and (l,'hproxy') in table:
            a,b=[table[(l,m)]['identity'] for m in ('bc','hproxy')]
            assert a['dataset_sha256']==b['dataset_sha256'] and a['file_sha256']!=b['file_sha256']
    return table,paths

def audit_dataset(roots):
    from training.behavior_cloning.data import audit,materialize
    import numpy as np
    # Ignore stand-alone reports; actual converted manifests required.
    found=unique_files(roots,'conversion_report.json',lambda p:(p.parent/'bc/train/manifest.csv').is_file())
    if not found:return dict(status='MISSING')
    if len(found)!=1:raise ValueError('Attach one converted dataset')
    root=found[0].parent;report,groups,identity=audit(root);counts={}
    for purpose in ('bc','hproxy'):
        for subset in ('train','val'):
            x,y,role,level=materialize(root,purpose,subset,report,groups)
            counts[purpose+'_'+subset]={str(l):int((level==l).sum()) for l in range(1,9)}
            assert all(counts[purpose+'_'+subset].values())
            del x,y,role,level
    return dict(status='PASS',identity=identity,samples_by_layout=counts)

def audit_pilots(roots,source,humans):
    from training.common.checkpoint import load_ppo
    found={};rows=[]
    for p in unique_files(roots,'final.pt',lambda p:p.parent.name=='checkpoints'):
        folder=p.parent.parent;meta=read_json(folder/'config.json');cfg=meta['config']
        if cfg['profile']!='pilot':continue
        status=read_json(folder/'status.json');_,d=load_ppo(p)
        m,l,s=cfg['method'],cfg['level'],cfg['seed'];key=(m,l,s)
        if key in found:raise ValueError(f'Duplicate pilot {key}')
        assert cfg==d['config']==load_config('pilot',m,l,s)
        assert meta['run_id']==d['run_id']==status['run_id'] and meta['provenance']==d['provenance']
        assert status['status']=='COMPLETE_REVIEW_REQUIRED' and d['model_sha256']==status['model_sha256']
        assert status['ticks']==d['collector']['ticks'] and cfg['budget']<=status['ticks']<cfg['budget']+2*cfg['n']
        assert status['ppo_samples']+status['bc_samples']==2*status['decisions']
        updates=[json.loads(x) for x in (folder/'logs/updates.jsonl').read_text().splitlines() if x]
        assert len(updates)==status['updates'] and updates[-1]['ticks']==status['ticks']
        assert all(math.isfinite(x['loss']) and math.isfinite(x['grad_norm']) for x in updates)
        assert all(b['ticks']>a['ticks'] for a,b in zip(updates,updates[1:]))
        assert d['partner']==meta['partner']==status['partner']
        matched_bc=None
        if m=='ppo_bc':
            assert d['partner'] and not d['partner']['fixture'] and d['partner']['level']==l and status['bc_samples']>0
            assert all(x['bc_frozen'] is True for x in updates)
            matched_bc=(l,'bc') in humans and d['partner']==humans[(l,'bc')]['identity']
        else:assert d['partner'] is None and status['bc_samples']==0
        source_matches=d['provenance']['source_sha256']==source['source_sha256']
        row=dict(method=m,level=l,seed=s,source_matches=source_matches,source_commit=d['provenance']['commit'],checkpoint_sha256=sha_file(p),ticks=status['ticks'],outcomes=status['outcomes'],bc_samples=status['bc_samples'],matching_selected_bc=matched_bc)
        rows.append(row);found[key]=(cfg,row)
    pairs=[]
    for m,l,s in found:
        if m!='self_play' or ('ppo_bc',l,s) not in found:continue
        a,x=found[(m,l,s)];b,y=found[('ppo_bc',l,s)]
        assert {k:v for k,v in a.items() if k not in ('method','schedule')}=={k:v for k,v in b.items() if k not in ('method','schedule')}
        pairs.append(dict(level=l,seed=s,matched_config=True,current_source=x['source_matches'] and y['source_matches'],matched_bc=y['matching_selected_bc']))
    return rows,pairs

def real_smoke(out,l,paths):
    from training.common.runner import train
    from training.common.checkpoint import load_ppo,load_human
    from evaluation.native_eval import evaluate
    bc=paths[(l,'bc')];hp=paths[(l,'hproxy')]
    partner,hid=load_human(hp,'hproxy',expected_level=l)
    _,bid=load_human(bc,'bc',expected_level=l);assert hid['dataset_sha256']==bid['dataset_sha256']
    rows=[]
    for m in ('self_play','ppo_bc'):
        folder=out/m;train(m,l,0,'smoke',folder,bc if m=='ppo_bc' else None)
        model,d=load_ppo(folder/'checkpoints/final.pt');s=read_json(folder/'status.json')
        assert s['status']=='SMOKE_ONLY' and s['ppo_samples']>0
        if m=='ppo_bc':
            assert s['bc_samples']>0 and d['partner']==bid
            assert all(json.loads(x)['bc_frozen'] is True for x in (folder/'logs/updates.jsonl').read_text().splitlines())
        else:assert s['bc_samples']==0
        evals={}
        for role in ('fire','water'):
            metrics,episodes=evaluate(model,l,2,940000+l*1000,'stochastic',partner,role)
            evals[role]=metrics
            write_json(folder/f'evaluation/hproxy_{role}.json',dict(metrics=metrics,episodes=episodes))
        rows.append(dict(method=m,status=s,hproxy=hid,evaluation=evals))
    return dict(status='PASS_SMOKE_ONLY',level=l,methods=rows)

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--inputs',type=Path,nargs='*',default=[]);p.add_argument('--smoke-level',type=int,default=1);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    result=dict(status='IN_PROGRESS',scope='Integration evidence audit; no formal training',checks={})
    def save():write_json(a.out/'consistency_report.json',result)
    save()
    try:
        result['checks']['common_config']=dict(status='PASS',pairs=common_contract());save()
        for script in ('tests/formal_training/test_offline_contract.py','tests/formal_training/test_torch_update.py'):
            proc=subprocess.run([sys.executable,str(ROOT/script)],cwd=ROOT,check=True,text=True,capture_output=True)
            print(proc.stdout,flush=True);result['checks'][Path(script).stem]=dict(status='PASS',output=proc.stdout.strip());save()
        from training.common.runner import provenance
        source=provenance();result['source']={k:v for k,v in source.items() if k!='files'};save()
        subprocess.run([sys.executable,str(ROOT/'scripts/formal_training/smoke_native.py'),'--out',str(a.out/'fixture_smoke')],cwd=ROOT,check=True)
        result['checks']['fixture_smoke']=read_json(a.out/'fixture_smoke/smoke_report.json');save()
        humans,paths=audit_human(a.inputs);result['checks']['human_models']=list(humans.values());save()
        dataset=audit_dataset(a.inputs);result['checks']['dataset']=dataset
        if dataset['status']=='PASS':
            assert all(x['identity']['dataset_sha256']==dataset['identity']['dataset_sha256'] for x in humans.values())
        save()
        pilots,pairs=audit_pilots(a.inputs,source,humans);result['checks']['pilot_runs']=pilots;result['checks']['matched_pairs']=pairs;save()
        l=a.smoke_level
        result['checks']['real_partner_smoke']=real_smoke(a.out/'real_partner_smoke',l,paths) if all((l,m) in paths for m in ('bc','hproxy')) else dict(status='MISSING',level=l,reason='Selected BC and HProxy not both attached')
        missing=[]
        if len(humans)!=16 or any(x['independent_rollout']!='PASS' for x in humans.values()):missing.append('complete selected human models and independent rollout reports L1-L8')
        if dataset['status']!='PASS':missing.append('private converted dataset audit')
        if result['checks']['real_partner_smoke']['status']!='PASS_SMOKE_ONLY':missing.append('real BC/HProxy smoke')
        if not any(x['current_source'] and x['matched_bc'] for x in pairs):missing.append('matched actual integrated pilot pair on current source')
        result['missing']=missing
        result['status']='PARTIAL_EVIDENCE' if missing else 'READY_FOR_GROUP_REVIEW'
        result['note']='Never automatically approves formal release. Historical H1N multi-layout/seed evidence remains separate; matched pilot coverage and learning outcomes need human review.'
        save()
    except Exception as e:
        result['status']='CHECK_FAILED';result['error']=str(e);save();raise
    print(result['status'],result['missing'],flush=True)
if __name__=='__main__':main()
