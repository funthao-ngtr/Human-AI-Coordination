"""Reselect existing baseline HProxy checkpoints; no optimizer, training, or PPO."""
import argparse, json, hashlib, math, shutil, sys
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
POLICY='success_reward_death_nll_seed'
DATASET='daad3152f75b0860ec9332b295b7a6978264e078439998401014414b260d02ab'
REPORT_BASE=820000

def read(p):return json.loads(p.read_text())
def write(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(d,indent=2,allow_nan=False));tmp.replace(p)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def close(a,b):return math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9)
def require(ok,msg):
    if not ok:raise ValueError(msg)

def rank(row):
    m=row['screen'];values=(m['success_rate'],m['mean_raw_return'],m['death_rate'],row['rank'][0])
    require(all(math.isfinite(x) for x in values),'Nonfinite rank metrics')
    return (-values[0],-values[1],values[2],values[3],row['seed'])

def verify_rollouts(m,episodes,level,base,n=50):
    require(m['episodes']==len(episodes)==n and m['level']==level and m['seed_base']==base and m['mode']=='stochastic' and m['ppo_role'] is None,'Wrong rollout protocol')
    require([r['seed'] for r in episodes]==list(range(base,base+n)),'Wrong rollout seeds')
    counts=Counter(x['outcome'] for x in episodes)
    require(set(counts)<=set(('success','death','timeout')),'Unknown outcome')
    for name in ('success','death','timeout'):
        require(m[name]==counts[name] and close(m[name+'_rate'],counts[name]/n),'Outcome mismatch')
    returns=[x['raw_return'] for x in episodes]
    require(all(math.isfinite(x) for x in returns) and close(m['mean_raw_return'],math.fsum(returns)/n),'Raw return mismatch')

def inspect_candidate(folder,row,level,settings):
    cp=folder/f"seed_{row['seed']}"/'best.pt';base=cp.parent
    require(sha(cp)==row['checkpoint_sha256'],f'Checkpoint hash mismatch: {cp}')
    hist=[json.loads(x) for x in (base/'learning_curve.jsonl').read_text().splitlines() if x.strip()]
    epochs=[e['epoch'] for e in hist]
    require(epochs==list(range(1,len(hist)+1)) and 0<len(hist)<=settings['max_epochs'] and row['epoch'] in epochs,'Invalid epoch history')
    if len(hist)<settings['max_epochs']:
        require(len(hist)-row['epoch']>=settings['patience'],'Incomplete baseline epochs')
    best=read(base/'best_metrics.json')
    require(best['epoch']==row['epoch'] and close(best['validation']['nll'],row['rank'][0]),'Validation mismatch')
    r=read(base/'selection_rollouts.json')
    require(r['metrics']==row['screen'],'Screening summary mismatch')
    verify_rollouts(r['metrics'],r['episodes'],level,700000+level*1000,settings['selection_episodes'])
    return dict(seed=row['seed'],trained_epochs=len(hist),best_epoch=row['epoch'],checkpoint_sha256=row['checkpoint_sha256'],
                success_rate=row['screen']['success_rate'],mean_raw_return=row['screen']['mean_raw_return'],death_rate=row['screen']['death_rate'],
                validation_nll=row['rank'][0])

def prepare(source):
    settings=read(ROOT/'configs/formal_training/human_baseline.json')
    plan=[]
    for level in range(1,9):
        entry={'level':level}
        for purpose in ('bc','hproxy'):
            folder=source/f'L{level:02}'/purpose
            meta=read(folder/'config.json');rows=read(folder/'candidates.json');sel=read(folder/'selection.json')
            require(meta['settings']==settings and not meta['smoke'] and meta['level']==level and meta['purpose']==purpose and meta['dataset']['dataset_sha256']==DATASET and not meta['dataset']['leakage'],'Incompatible baseline training')
            require(sorted(r['seed'] for r in rows)==settings['seeds_by_purpose'][purpose],'Missing or duplicate candidates')
            audits=[inspect_candidate(folder,r,level,settings) for r in rows]
            require(sel['status']=='SELECTED' and sel['selected_sha256']==sha(folder/'selected.pt'),'Invalid baseline selection')
            old=next(r for r in rows if r['seed']==sel['chosen']['seed'])
            require(old['checkpoint_sha256']==sel['chosen']['checkpoint_sha256'],'Old selection mismatch')
            if purpose=='hproxy':
                old_rank=lambda r:(-r['screen']['success_rate'],r['screen']['death_rate'],r['rank'][0],r['seed'])
                require(old['seed']==min(rows,key=old_rank)['seed'],'Original historical ranking mismatch')
            new=rows[0] if purpose=='bc' else min(rows,key=rank)
            entry[purpose]=dict(old_seed=old['seed'],new_seed=new['seed'],
                    old_screen=old['screen'],new_screen=new['screen'],old_selected_sha256=sel['selected_sha256'],
                    new_candidate_sha256=new['checkpoint_sha256'],candidates=audits)
        plan.append(entry)
    return dict(selection_policy=POLICY,dataset_sha256=DATASET,training_configuration=settings,
        screen_seed_base=700000,report_seed_base=REPORT_BASE,levels=plan,
        note='Post-hoc change to ranking; uses archived screening episodes only, independent report outcomes never choose candidates. Original training settings unchanged.')

def check_report(folder,level,purpose,sha_expected):
    dst=folder/'evaluation'/purpose
    if not (dst/'summary.json').is_file() or not (dst/f'L{level:02}_episodes.json').is_file():return None
    r=read(dst/'summary.json')
    if r['identity']['file_sha256']!=sha_expected:return None
    require(r['purpose']==purpose and r['identity']['selected_seed']==read(folder/purpose/'selection.json')['chosen']['seed'],'Evaluation identity mismatch')
    require(len(r['results'])==1,'Invalid report length')
    verify_rollouts(r['results'][0],read(dst/f'L{level:02}_episodes.json'),level,REPORT_BASE+level*1000)
    return r['results'][0]

def run(source,out,plan):
    import torch
    from training.common.checkpoint import load,save,load_human
    from evaluation.native_eval import evaluate
    torch.set_num_threads(1)
    marker=out/'reselection_report.json'
    if not out.exists():
        shutil.copytree(source,out)
        write(marker,dict(status='IN_PROGRESS',plan=plan,completed=[]))
    require(marker.is_file(),'Output exists without reselection marker; use clean output')
    state=read(marker);require(state['plan']==plan,'Resume does not match original baseline')
    state['status']='IN_PROGRESS';write(marker,state)
    summary=[]
    for row in plan['levels']:
        level=row['level'];folder=out/f'L{level:02}'
        for purpose in ('bc','hproxy'):
            q=row[purpose];base=folder/purpose;cp=base/'selected.pt'
            candidates=read(base/'candidates.json')
            chosen=next(x for x in candidates if x['seed']==q['new_seed'])
            best=base/f"seed_{q['new_seed']}"/'best.pt'
            require(sha(best)==q['new_candidate_sha256'],'Output candidate hash mismatch')
            if purpose=='hproxy':
                sel=read(base/'selection.json')
                current_sha=sha(cp)
                if q['old_seed']!=q['new_seed'] and not (sel.get('selection_policy')==POLICY and sel['chosen']['seed']==q['new_seed'] and sel['selected_sha256']==current_sha):
                    # A candidate is not accepted merely because it has the right path.
                    payload=load(best)
                    require(payload['purpose']==purpose and payload['seed']==q['new_seed'] and payload['level']==level and payload['epoch']==chosen['epoch'] and payload['dataset_sha256']==DATASET and payload['settings']==plan['training_configuration'] and payload['validated_checkpoint'] and not payload['fixture'],'Wrong candidate checkpoint metadata')
                    payload['selected_checkpoint']=True
                    save(cp,payload)
                elif q['old_seed']==q['new_seed']:
                    require(current_sha==q['old_selected_sha256'],'Unchanged checkpoint modified')
                chosen=dict(chosen,checkpoint=str(best))
                write(base/'selection.json',dict(status='SELECTED',purpose=purpose,level=level,chosen=chosen,
                      selected_sha256=sha(cp),dataset=read(base/'config.json')['dataset'],selection_policy=POLICY,
                      note='Reselected using archived 50 stochastic screening episodes; no training changes.'))
            else:
                require(sha(cp)==q['old_selected_sha256'],'BC checkpoint must remain byte-identical')
            model,identity=load_human(cp,purpose,expected_level=level)
            payload=load(best)
            require(identity['selected_seed']==q['new_seed'] and identity['dataset_sha256']==DATASET and identity['weight_sha256']==payload['weight_sha256'],'Selected model differs from candidate weights')
            metrics=check_report(folder,level,purpose,identity['file_sha256'])
            if metrics is None:
                # Only changed HProxy checkpoints need a new independent native report.
                require(purpose=='hproxy','BC report missing or stale in source archive')
                metrics,episodes=evaluate(model,level,50,REPORT_BASE+level*1000,'stochastic',human_only=True)
                verify_rollouts(metrics,episodes,level,REPORT_BASE+level*1000)
                dest=folder/'evaluation'/purpose
                write(dest/f'L{level:02}_episodes.json',episodes)
                write(dest/'summary.json',dict(purpose=purpose,identity=identity,
                      heldout_validation=payload['validation'],results=[metrics],
                      note='Native self-pair report; original held-out validation metrics from unchanged candidate weights. Never used for selection.'))
            summary.append(dict(level=level,purpose=purpose,old_seed=q['old_seed'],selected_seed=q['new_seed'],
                   screen=q['new_screen'],report=metrics,selected_sha256=identity['file_sha256']))
            print('READY',level,purpose,q['new_seed'],'screen',q['new_screen']['success_rate'],'report',metrics['success_rate'],flush=True)
            state['completed']=summary;write(marker,state)
    # Preserve original summary schema for downstream tools; add changed metrics.
    items=[]
    for level in range(1,9):
        b,h=[next(x for x in summary if x['level']==level and x['purpose']==p) for p in ('bc','hproxy')]
        items.append(dict(level=level,bc_seed=b['selected_seed'],hproxy_seed=h['selected_seed'],
            old_hproxy_seed=h['old_seed'],bc_screen_success=b['screen']['success_rate'],hproxy_screen_success=h['screen']['success_rate'],
            hproxy_screen_return=h['screen']['mean_raw_return'],hproxy_screen_death=h['screen']['death_rate'],
            bc_report_success=b['report']['success_rate'],hproxy_report_success=h['report']['success_rate'],
            hproxy_exceeds_bc=h['screen']['success_rate']>b['screen']['success_rate']))
    write(out/'selection_summary.json',items)
    state['status']='COMPLETE_REVIEW_REQUIRED';write(marker,state)
    print(json.dumps(items,indent=2),flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--out',type=Path)
    p.add_argument('--plan-only',action='store_true')
    a=p.parse_args()
    plan=prepare(a.source)
    for x in plan['levels']:
        print('L%02d'%x['level'],x['hproxy']['old_seed'],'->',x['hproxy']['new_seed'],flush=True)
    if a.plan_only:
        if a.out:write(a.out,plan)
    else:
        if a.out is None:p.error('--out required')
        if a.source.resolve()==a.out.resolve():raise ValueError('Do not overwrite original baseline')
        run(a.source,a.out,plan)

if __name__=='__main__':main()
