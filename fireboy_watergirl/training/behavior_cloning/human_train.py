"""BC and HProxy training; purpose-specific validation; no PPO updates."""
import argparse,json,time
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

def validate(model,data,device,batch_size):
    x,y,role,level=data;model.eval();nll=0.;pred=[]
    with torch.no_grad():
        for i in range(0,len(y),batch_size):
            xx=torch.from_numpy(x[i:i+batch_size]).to(device);yy=torch.from_numpy(y[i:i+batch_size]).to(device)
            logits=model(xx);nll+=float(nn.functional.cross_entropy(logits,yy,reduction='sum'))
            pred.append(logits.argmax(-1).cpu().numpy())
    return metrics_from_predictions(y,np.concatenate(pred),nll/len(y),role,level)

def train_candidate(purpose,seed,train,val,settings,dataset,folder,device,smoke=False):
    folder.mkdir(parents=True,exist_ok=False);torch.manual_seed(seed)
    if device.type=='cuda':torch.cuda.manual_seed_all(seed)
    rng=np.random.default_rng(seed);model=HumanPolicy().to(device)
    opt=torch.optim.Adam(model.parameters(),lr=settings['learning_rate'])
    batch_size=settings['batch_size'];best=None;best_epoch=0;wait=0;start=time.monotonic()
    if smoke:
        train=tuple(a[:min(2048,len(train[1]))] for a in train);val=tuple(a[:min(1024,len(val[1]))] for a in val)
    for epoch in range(1,(1 if smoke else settings['max_epochs'])+1):
        model.train();loss_sum=0.;count=0
        perm=rng.permutation(len(train[1]))
        for i in range(0,len(perm),batch_size):
            ids=perm[i:i+batch_size];xx=torch.from_numpy(train[0][ids]).to(device);yy=torch.from_numpy(train[1][ids]).to(device)
            loss=nn.functional.cross_entropy(model(xx),yy)
            if not torch.isfinite(loss):raise FloatingPointError('Nonfinite human-model loss')
            opt.zero_grad(set_to_none=True);loss.backward()
            if any(p.grad is None or not torch.isfinite(p.grad).all() for p in model.parameters()):raise FloatingPointError('Nonfinite gradient')
            opt.step();loss_sum+=float(loss)*len(ids);count+=len(ids)
        v=validate(model,val,device,batch_size)
        row=dict(epoch=epoch,train_nll=loss_sum/count,val=v,gap=v['nll']-loss_sum/count,seconds=time.monotonic()-start)
        append(folder/'learning_curve.jsonl',[row]);print(purpose,seed,epoch,row['train_nll'],v['nll'],v['macro_f1'],flush=True)
        rank=(v['nll'],-v['macro_f1'],epoch)
        if best is None or rank<best:
            best=rank;best_epoch=epoch;wait=0
            # Move tensors to CPU without changing optimizer/model training device.
            payload=human_payload(model,purpose,seed=seed,epoch=epoch,dataset_sha256=dataset['dataset_sha256'],
                    validation=v,validated_checkpoint=not smoke,fixture=smoke,settings=settings)
            payload['model']={k:t.detach().cpu() for k,t in payload['model'].items()}
            save(folder/'best.pt',payload);write_json(folder/'best_metrics.json',dict(epoch=epoch,train_nll=row['train_nll'],validation=v,gap=row['gap']))
        else:wait+=1
        if wait>=settings['patience']:break
    return dict(seed=seed,epoch=best_epoch,rank=list(best),checkpoint=str(folder/'best.pt'),checkpoint_sha256=sha_file(folder/'best.pt'))

def main(purpose):
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--out',type=Path);p.add_argument('--device',choices=['cpu','cuda'],default='cpu')
    p.add_argument('--seeds',type=int,nargs='+');p.add_argument('--smoke',action='store_true');p.add_argument('--threads',type=int,default=2)
    a=p.parse_args();torch.set_num_threads(a.threads)
    if a.device=='cuda' and not torch.cuda.is_available():raise RuntimeError('CUDA unavailable')
    device=torch.device(a.device);settings=read_json(ROOT/'configs/formal_training/human.json')
    if settings['interface']!=INTERFACE:raise ValueError('Wrong config')
    seeds=a.seeds or ([0] if a.smoke else settings['seeds'])
    if not seeds or len(set(seeds))!=len(seeds):raise ValueError('Unique seeds required')
    report,groups,dataset=audit(a.data)
    train=materialize(a.data,purpose,'train',report,groups);val=materialize(a.data,purpose,'val',report,groups)
    folder=a.out or ROOT/'runs'/('human_smoke' if a.smoke else 'human')/purpose
    folder.mkdir(parents=True,exist_ok=False)
    write_json(folder/'config.json',dict(settings=settings,purpose=purpose,seeds=seeds,dataset=dataset,
        train_samples=len(train[1]),val_samples=len(val[1]),smoke=a.smoke))
    results=[]
    for seed in seeds:
        results.append(train_candidate(purpose,seed,train,val,settings,dataset,folder/f'seed_{seed}',device,a.smoke))
        write_json(folder/'candidates.json',results)
    selected=min(results,key=lambda r:(r['rank'][0],r['rank'][1],r['seed'],r['epoch']))
    payload=load(selected['checkpoint']);payload['selected_checkpoint']=not a.smoke;save(folder/'selected.pt',payload)
    write_json(folder/'selection.json',dict(status='SMOKE_ONLY' if a.smoke else 'SELECTED_VALIDATION_ONLY',
        purpose=purpose,chosen=selected,selected_sha256=sha_file(folder/'selected.pt'),dataset=dataset,
        note='Independent native human-model rollout evaluation required; no PPO training with HProxy.'))
    print('SELECTED',purpose,selected,flush=True)
