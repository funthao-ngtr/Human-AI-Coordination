"""BC and HProxy training; purpose-specific validation; no PPO updates."""
import argparse,json,time,math,shutil
from pathlib import Path
import numpy as np
import torch
from torch import nn
from training.common.contract import ROOT,read_json,write_json,sha_file,INTERFACE
from training.common.models import HumanPolicy
from training.common.checkpoint import save,load,human_payload,load_human
from training.common.logging import append
from .data import audit,materialize

def metrics_from_predictions(y,p,loss,role,level):
    cm=np.bincount(y*6+p,minlength=36).reshape(6,6);den=cm.sum(1);pred=cm.sum(0)
    recall=np.divide(cm.diagonal(),den,out=np.zeros(6,float),where=den>0)
    f1=np.divide(2*cm.diagonal(),den+pred,out=np.zeros(6,float),where=den+pred>0)
    return dict(n=int(len(y)),nll=float(loss),accuracy=float((y==p).mean()),
        macro_f1=float(f1.mean()),per_action_recall=recall.tolist(),per_action_f1=f1.tolist(),confusion=cm.tolist(),class_counts=den.tolist(),
        by_role={str(i):dict(n=int((role==i).sum()),accuracy=float((y[role==i]==p[role==i]).mean())) for i in (0,1) if np.any(role==i)},
        by_level={str(i):dict(n=int((level==i).sum()),accuracy=float((y[level==i]==p[level==i]).mean())) for i in range(1,9) if np.any(level==i)})

def validate(model,data,device,batch_size,weights=None):
    x,y,role,level=data[:4];model.eval();nll=0.;pred=[];weighted=0.;weight_sum=0.
    with torch.no_grad():
        for i in range(0,len(y),batch_size):
            xx=torch.from_numpy(x[i:i+batch_size]).to(device);yy=torch.from_numpy(y[i:i+batch_size]).to(device)
            logits=model(xx);losses=nn.functional.cross_entropy(logits,yy,reduction='none');nll+=float(losses.sum())
            if weights is not None:
                w=torch.from_numpy(weights[data[4][i:i+batch_size]]).to(device)
                weighted+=float((w*losses).sum());weight_sum+=float(w.sum())
            pred.append(logits.argmax(-1).cpu().numpy())
    p=np.concatenate(pred)
    m=metrics_from_predictions(y,p,nll/len(y),role,level)
    if weights is not None:
        from .event_data import EVENTS
        m['weighted_nll']=weighted/weight_sum
        m['event_groups']={}
        for i,name in enumerate(EVENTS):
            group=data[4]==i
            m['event_groups'][name]=dict(n=int(group.sum()),accuracy=float((p[group]==y[group]).mean()) if group.any() else None)
        onset=data[4]==2
        m['jump_onset_recall']=float((p[onset]>=3).mean()) if onset.any() else None
        m['nonjump_false_positive_rate']=float((p[y<3]>=3).mean()) if np.any(y<3) else None
    return m

def train_candidate(purpose,seed,train,val,settings,dataset,folder,device,level,smoke=False):
    folder.mkdir(parents=True,exist_ok=False);torch.manual_seed(seed)
    if device.type=='cuda':torch.cuda.manual_seed_all(seed)
    rng=np.random.default_rng(seed);model=HumanPolicy().to(device)
    opt=torch.optim.Adam(model.parameters(),lr=settings['learning_rate'])
    batch_size=settings['batch_size'];best=None;best_epoch=0;wait=0;start=time.monotonic()
    if smoke:
        train=tuple(a[:min(2048,len(train[1]))] for a in train);val=tuple(a[:min(1024,len(val[1]))] for a in val)
    weights=None
    if 'event_weighting' in settings:
        from .event_data import event_weights
        if len(train)!=5 or len(val)!=5:raise ValueError('Event groups are required')
        weights,counts=event_weights(train[4],settings['event_weighting'])
        write_json(folder/'event_weights.json',dict(groups=['hold','transition','jump_onset'],train_counts=counts.tolist(),weights=weights.tolist()))
    for epoch in range(1,(1 if smoke else settings['max_epochs'])+1):
        model.train();loss_sum=0.;objective_sum=0.;count=0
        perm=rng.permutation(len(train[1]))
        for i in range(0,len(perm),batch_size):
            ids=perm[i:i+batch_size];xx=torch.from_numpy(train[0][ids]).to(device);yy=torch.from_numpy(train[1][ids]).to(device)
            raw_loss=nn.functional.cross_entropy(model(xx),yy,reduction='none')
            loss=raw_loss.mean() if weights is None else (raw_loss*torch.from_numpy(weights[train[4][ids]]).to(device)).mean()
            if not torch.isfinite(loss):raise FloatingPointError('Nonfinite human-model loss')
            opt.zero_grad(set_to_none=True);loss.backward()
            if any(p.grad is None or not torch.isfinite(p.grad).all() for p in model.parameters()):raise FloatingPointError('Nonfinite gradient')
            opt.step();loss_sum+=float(raw_loss.detach().sum());objective_sum+=float(loss.detach())*len(ids);count+=len(ids)
        v=validate(model,val,device,batch_size,weights)
        row=dict(epoch=epoch,train_nll=loss_sum/count,train_objective=objective_sum/count,val=v,gap=v['nll']-loss_sum/count,seconds=time.monotonic()-start)
        append(folder/'learning_curve.jsonl',[row]);print(purpose,level,seed,epoch,row['train_nll'],v['nll'],v['macro_f1'],flush=True)
        rank=(v['nll'],-v['macro_f1'],epoch) if weights is None else (v['weighted_nll'],v['nll'],-v['macro_f1'],epoch)
        if best is None or rank<best:
            best=rank;best_epoch=epoch;wait=0
            # Move tensors to CPU without changing optimizer/model training device.
            payload=human_payload(model,purpose,seed=seed,epoch=epoch,dataset_sha256=dataset['dataset_sha256'],
                    validation=v,validated_checkpoint=not smoke,fixture=smoke,settings=settings,level=level)
            payload['model']={k:t.detach().cpu() for k,t in payload['model'].items()}
            save(folder/'best.pt',payload);write_json(folder/'best_metrics.json',dict(epoch=epoch,train_nll=row['train_nll'],validation=v,gap=row['gap']))
        else:wait+=1
        if settings['patience'] is not None and wait>=settings['patience']:break
    result=dict(seed=seed,validation_nll=best[0] if weights is None else best[1],epoch=best_epoch,trained_epochs=epoch,training_seconds=time.monotonic()-start,rank=list(best),checkpoint=str(folder/'best.pt'),checkpoint_sha256=sha_file(folder/'best.pt'))
    write_json(folder/'candidate_training.json',result)
    return result

def subset_level(data,level):
    mask=data[3]==level
    if not np.any(mask):raise ValueError(f'No samples for level {level}')
    return tuple(a[mask] for a in data)

def rank_proxy(row,settings=None):
    """Extended criterion by default; retain historical baseline if explicitly configured."""
    m=row['screen']
    if settings is not None and settings.get('selection_criterion') is None:
        return (-m['success_rate'],m['death_rate'],row['rank'][0],row['seed'])
    if settings is not None and settings.get('selection_criterion')!='success_reward_death_nll_seed':
        raise ValueError('Unknown HProxy selection criterion')
    values=(m['success_rate'],m['mean_raw_return'],m['death_rate'],row.get('validation_nll',row['rank'][0]))
    if not all(math.isfinite(x) for x in values):raise ValueError('Nonfinite HProxy selection metrics')
    return (-values[0],-values[1],values[2],values[3],row['seed'])

def verify_candidate(row,folder,settings,smoke):
    """Reject missing/tampered completed candidates and truncated fixed-budget runs."""
    cp=folder/'best.pt'
    if row['checkpoint_sha256']!=sha_file(cp):raise ValueError(f'Candidate checkpoint mismatch: {folder}')
    epochs=[json.loads(x)['epoch'] for x in (folder/'learning_curve.jsonl').read_text().splitlines() if x.strip()]
    if epochs!=list(range(1,len(epochs)+1)) or not epochs or row['epoch'] not in epochs:
        raise ValueError(f'Invalid epoch history: {folder}')
    expected=1 if smoke else settings['max_epochs']
    if (smoke or settings['patience'] is None) and len(epochs)!=expected:
        raise ValueError(f'Incomplete fixed-budget run: {folder}')
    if row.get('trained_epochs',len(epochs))!=len(epochs):raise ValueError('Trained epoch count mismatch')
    row=dict(row);row['checkpoint']=str(cp)
    return row

def screen_candidate(row,purpose,level,settings,folder,smoke):
    if smoke:return row
    from evaluation.native_eval import evaluate
    payload=load(row['checkpoint'])
    model=HumanPolicy();model.load_state_dict(payload['model'],strict=True)
    metrics,episodes=evaluate(model,level,settings['selection_episodes'],700000+level*1000,'stochastic',human_only=True)
    row=dict(row,screen=metrics)
    write_json(folder/'selection_rollouts.json',dict(metrics=metrics,episodes=episodes))
    return row

def train_layout(purpose,level,seeds,train,val,settings,dataset,folder,device,smoke=False):
    meta=dict(settings=settings,purpose=purpose,level=level,seeds=seeds,dataset=dataset,
        train_samples=len(train[1]),val_samples=len(val[1]),smoke=smoke)
    if folder.exists():
        if read_json(folder/'config.json')!=meta:raise RuntimeError(f'Incompatible partial output {folder}')
    else:
        folder.mkdir(parents=True)
        write_json(folder/'config.json',meta)
    saved=read_json(folder/'candidates.json') if (folder/'candidates.json').is_file() else []
    byseed={r['seed']:r for r in saved}
    if len(byseed)!=len(saved) or not set(byseed)<=set(seeds):raise ValueError('Invalid partial candidates')
    results=[]
    for seed in seeds:
        candidate=folder/f'seed_{seed}'
        if seed in byseed:
            row=verify_candidate(byseed[seed],candidate,settings,smoke)
            if not smoke:
                m=row['screen']
                if m['episodes']!=settings['selection_episodes'] or m['seed_base']!=700000+level*1000 or m['level']!=level or m['mode']!='stochastic':
                    raise ValueError('Invalid cached screening')
            print('REUSE SCREENED',purpose,level,seed,flush=True)
        else:
            if (candidate/'candidate_training.json').is_file():
                row=verify_candidate(read_json(candidate/'candidate_training.json'),candidate,settings,smoke)
                if row['seed']!=seed:raise ValueError('Candidate seed mismatch')
                print('REUSE TRAINED',purpose,level,seed,flush=True)
            else:
                if candidate.exists():
                    # An interrupted, not-yet-complete seed is retrained from its original
                    # seed. Preserve partial files outside the published output tree.
                    stash=folder.parents[2]/(folder.parents[1].name+'_interrupted')/f'L{level:02}'/purpose/f'seed_{seed}_{time.time_ns()}'
                    stash.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(candidate),str(stash))
                row=train_candidate(purpose,seed,train,val,settings,dataset,candidate,device,level,smoke)
            row=screen_candidate(row,purpose,level,settings,candidate,smoke)
        results.append(row);byseed[seed]=row
        write_json(folder/'candidates.json',[byseed[k] for k in seeds if k in byseed])
    selected=results[0] if purpose=='bc' or smoke else min(results,key=lambda row:rank_proxy(row,settings))
    payload=load(selected['checkpoint']);payload['selected_checkpoint']=not smoke
    save(folder/'selected.pt',payload)
    write_json(folder/'selection.json',dict(status='SMOKE_ONLY' if smoke else 'SELECTED',
        purpose=purpose,level=level,chosen=selected,selected_sha256=sha_file(folder/'selected.pt'),dataset=dataset,
        note=settings['selection']))
    print('SELECTED',purpose,level,selected,flush=True)

def main(purpose):
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--device',choices=['cpu','cuda'],default='cpu')
    p.add_argument('--levels',type=int,nargs='+',default=list(range(1,9)));p.add_argument('--smoke',action='store_true');p.add_argument('--threads',type=int,default=2)
    p.add_argument('--config',type=Path,default=ROOT/'configs/formal_training/human_baseline.json')
    a=p.parse_args();torch.set_num_threads(a.threads)
    if a.device=='cuda' and not torch.cuda.is_available():raise RuntimeError('CUDA unavailable')
    if not a.levels or len(set(a.levels))!=len(a.levels) or not set(a.levels)<=set(range(1,9)):p.error('Unique levels 1–8 required')
    device=torch.device(a.device);settings=read_json(a.config)
    if 'event_weighting' in settings:raise ValueError('Use training.behavior_cloning.train_event_aware with --source for this candidate')
    if type(settings['max_epochs']) is not int or settings['max_epochs']<=0 or (settings['patience'] is not None and (type(settings['patience']) is not int or settings['patience']<=0)):raise ValueError('Invalid epoch budget or patience')
    if settings['interface']!=INTERFACE:raise ValueError('Wrong config')
    seeds=[0] if a.smoke else settings['seeds_by_purpose'][purpose]
    report,groups,dataset=audit(a.data)
    train=materialize(a.data,purpose,'train',report,groups);val=materialize(a.data,purpose,'val',report,groups)
    # Preflight every requested split before any training.
    for level in a.levels:
        if not np.any(train[3]==level) or not np.any(val[3]==level):raise ValueError(f'Missing {purpose} train or validation data for L{level:02}')
    root=a.out or ROOT/'runs'/('human_smoke' if a.smoke else 'human_models')
    for level in a.levels:
        folder=root/f'L{level:02}'/purpose
        if (folder/'selection.json').is_file():
            meta=read_json(folder/'config.json');selected=read_json(folder/'selection.json')
            if meta['settings']!=settings or meta['dataset']!=dataset or meta['seeds']!=seeds or meta['level']!=level or meta['purpose']!=purpose or meta['smoke']!=a.smoke or selected['selected_sha256']!=sha_file(folder/'selected.pt') or selected['status']!=('SMOKE_ONLY' if a.smoke else 'SELECTED'):
                raise RuntimeError(f'Incompatible completed output {folder}')
            if settings['patience'] is None and not a.smoke:
                rows=read_json(folder/'candidates.json')
                if sorted(r['seed'] for r in rows)!=sorted(seeds):raise ValueError('Incomplete candidate list')
                for row in rows:verify_candidate(row,folder/f"seed_{row['seed']}",settings,a.smoke)
                chosen=rows[0] if purpose=='bc' else min(rows,key=lambda row:rank_proxy(row,settings))
                if chosen['seed']!=selected['chosen']['seed']:raise ValueError('Selected candidate rank mismatch')
            print('REUSE',folder,flush=True);continue
        train_layout(purpose,level,seeds,subset_level(train,level),subset_level(val,level),settings,dataset,folder,device,a.smoke)
