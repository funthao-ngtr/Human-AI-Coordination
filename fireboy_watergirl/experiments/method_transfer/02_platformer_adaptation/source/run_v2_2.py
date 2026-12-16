"""Native training, exact Level-1 parity gate, general observation smoke and BC audit."""
import argparse, csv, json, os, shutil, sys, time, traceback, hashlib, gzip
from pathlib import Path
import numpy as np
import torch
from torch import nn
import v2_reference as ref
from native_v2 import *
HERE=Path(__file__).resolve().parent

def dump(p,x): p.write_text(json.dumps(x,indent=2),encoding='utf-8')
def archive(out): shutil.make_archive(str(out),'zip',out)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def parity(out):
    rng=np.random.default_rng(42);ticks=0;successes=0;reward_error=0.;obs_error=0.;counts={'success':0,'death':0,'timeout':0}
    # Compare native state-only adapter, unmodified environment, and old vectorized L1 proxy.
    for trial in range(16):
        ep=NativeEpisode(1,1800,'l1');full=NativeEpisode(1,1800,'l1',fast=False);p=ref.Flat(1,'level1',True,1800)
        # Proxy dense reward must be enabled for this parity check.
        p.dense=True
        x=ep.reset(trial);full.reset(trial);np.testing.assert_allclose(x,p.obs()[0],atol=1e-7,rtol=0)
        for k in range(1800):
            if trial<3:
                a=np.array([0 if p.x[0,i]>=p.go[i] else 5 if (p.h[i]-70<=p.x[0,i]+30<=p.h[i]-10 and p.g[0,i]) else 2 for i in range(2)])
            elif trial==3:a=np.array([2,0]) # intentional death
            elif trial==4:a=np.array([0,0]) # intentional timeout
            else:a=rng.integers(0,6,2)
            r,t,q,s,d,c,j,parts,legacy=ep.tick(a);f=full.tick(a)
            assert ep.s==full.s and f[0]==r and f[1:5]==(t,q,s,d) and f[-1]==legacy
            pr,pt,pq,ps,pd,pc,pj=p.tick(a[None,:],np.ones(1,bool));ticks+=1
            assert (t,q,s,d)==tuple(bool(z[0]) for z in (pt,pq,ps,pd)),(trial,k)
            for i,key in enumerate(AGENTS):
                z=ep.s['players'][key];assert z['rect'][:2]==[int(p.x[0,i]),int(p.y[0,i])] and abs(z['vy']-p.v[0,i])<1e-6 and z['on_ground']==p.g[0,i] and z['jump_held']==p.held[0,i]
            np.testing.assert_array_equal(c,pc[0]);np.testing.assert_array_equal(j,pj[0]);reward_error=max(reward_error,abs(r-pr[0]));assert abs(r-pr[0])<1e-7
            error=float(np.max(np.abs(ep.obs()-p.obs()[0])));obs_error=max(obs_error,error);assert error<1e-6,(trial,k,error,ep.obs(),p.obs()[0])
            if t or q:
                counts['success' if s else 'death' if d else 'timeout']+=1;successes+=int(s);break
    assert successes>=3 and counts['death']>=1 and counts['timeout']>=1
    # Decision-level reward aggregation, terminal/truncation stop and no cross-reset.
    for action,horizon in [([0,0],3),([2,0],1800)]:
        a=NativeEpisode(1,horizon,'l1');b=NativeEpisode(1,horizon,'l1');a.reset();b.reset()
        while not a.done:
            row=a.step(action,4,GAMMA);rr=0.
            for k in range(4):
                v=b.tick(action);rr+=GAMMA**k*v[0]
                if v[1] or v[2]:break
            assert abs(row[1]-rr)<1e-8 and row[6]==k+1 and a.s==b.s and a.done==b.done
    result=dict(status='PASS',ticks_compared=ticks,episode_outcomes=counts,max_reward_error=reward_error,max_observation_error=obs_error,scope='Level 1 only: physics, termination, 18-d observation, V2 reward, event counts, repeat aggregation; original legacy reward separately preserved')
    dump(out/'parity.json',result);print('PARITY',result,flush=True)

def general_gate(out):
    from environment.levels import read_level
    rows=[];rng=np.random.default_rng(11)
    for level in range(1,11):
        data=read_level(level);row=dict(level=level,split=data['split'],name=data.get('name'),objects={g:len(data[g]) for g in GROUPS},truncated_slots={g:max(0,len(data[g])-CAPS[g]) for g in GROUPS})
        # No rollout or reward selection on held-out layouts; metadata only.
        if data['split']!='train':row.update(status='METADATA_ONLY_HELD_OUT');rows.append(row);continue
        try:
            ep=NativeEpisode(level,240,'general');x=ep.reset(11);assert x.shape==(2,GENERAL_SIZE);count=0
            while count<240 and not ep.done:
                r=ep.step(rng.integers(0,6,2),4,GAMMA);assert np.isfinite(r[1]);count+=r[6]
            row.update(status='PASS_SMOKE',ticks=count,observation_dim=GENERAL_SIZE,done=ep.done)
        except Exception:
            row.update(status='FAIL',traceback=traceback.format_exc())
        rows.append(row)
    dump(out/'general_gate.json',rows);print('GENERAL GATE',[(r['level'],r['status']) for r in rows],flush=True)
    return rows

def evaluate(model,profile,seed,n=100,level=1,horizon=1800,folder=None):
    results={}
    for mode in ('greedy','stochastic'):
        torch.manual_seed(seed);count=dict(success=0,death=0,timeout=0,cross=0,takeoff=0);lengths=[];returns=[];episodes=[];traj=[]
        for i in range(n):
            ep=NativeEpisode(level,horizon,profile);x=ep.reset(seed+i);steps=0;ret=0.;cross=take=0
            while not ep.done:
                with torch.no_grad():d,_=model(torch.from_numpy(x));a=(d.probs.argmax(-1) if mode=='greedy' else d.sample()).numpy()
                x,r,t,q,s,dead,dur,c,j,parts,legacy=ep.step(a,4,GAMMA);steps+=dur;ret+=r;cross+=int(c.sum());take+=int(j.sum())
                if i==0:traj.append(dict(t=steps,action=a.tolist(),players=ep.s['players'],reward_components=parts,terminated=t,truncated=q))
            reason='success' if s else 'death' if dead else 'timeout';count[reason]+=1;count['cross']+=cross;count['takeoff']+=take;lengths.append(steps);returns.append(ret);episodes.append(dict(episode=i,outcome=reason,ticks=steps,cross=cross,takeoff=take,block_discounted_reward_sum=ret))
        results[mode]=dict(**count,episodes=n,success_rate=count['success']/n,mean_ticks=float(np.mean(lengths)),mean_block_discounted_reward_sum=float(np.mean(returns)))
        if folder:dump(folder/f'trajectory_{mode}.json',traj);dump(folder/f'episodes_{mode}.json',episodes)
    return results

def train(out,profile,seed,budget,n=64,rollout=64,eval_n=100):
    out.mkdir(parents=True,exist_ok=False);torch.manual_seed(seed);rng=np.random.default_rng(seed);e=NativeBatch(n,1,1800,profile,seed);model=ref.Policy(e.obs().shape[-1]);opt=torch.optim.Adam(model.parameters(),lr=3e-4,eps=1e-5)
    cfg=dict(profile=profile,level=1,seed=seed,budget=budget,n=n,rollout=rollout,repeat=4,horizon=1800,gamma_tick=GAMMA,lambda_tick=LAMBDA,learning_rate=.0003,entropy=.01,epochs=4,minibatch=512,death=0.,obs_dim=e.obs().shape[-1],initialization='random',engine='native');dump(out/'config.json',cfg)
    ticks=decisions=updates=0;totals=dict(success=0,death=0,timeout=0,cross=0,takeoff=0);start=time.monotonic()
    while ticks<budget:
        buf=[]
        for _ in range(rollout):
            x=torch.from_numpy(e.obs())
            with torch.no_grad():d,v=model(x);a=d.sample();lp=d.log_prob(a)
            ob,r,t,q,s,death,dur,c,j=e.step(a.numpy(),4,GAMMA)
            with torch.no_grad():_,nv=model(torch.from_numpy(ob))
            buf.append((x,a,lp,v,torch.tensor(r,dtype=torch.float32)[:,None],nv,torch.tensor(t)[:,None],torch.tensor(t|q)[:,None],torch.tensor(dur,dtype=torch.float32)[:,None]));ticks+=int(dur.sum());decisions+=n
            for key,val in [('success',s),('death',death),('timeout',q),('cross',c),('takeoff',j)]:totals[key]+=int(val.sum())
            e.reset(t|q)
            if ticks>=budget:break
        x,a,lp,v,r,nv,t,done,dur=map(torch.stack,zip(*buf));adv=torch.zeros_like(v);g=torch.zeros_like(v[0])
        for i in reversed(range(len(buf))):
            delta=r[i]+GAMMA**dur[i]*(~t[i])*nv[i]-v[i];g=delta+(GAMMA*LAMBDA)**dur[i]*(~done[i])*g;adv[i]=g
        ret=adv+v;x=x.reshape(-1,x.shape[-1]);a=a.flatten();lp=lp.flatten();ret=ret.flatten();adv=adv.flatten();adv=(adv-adv.mean())/(adv.std(unbiased=False)+1e-8)
        for _ in range(4):
            for ids in np.array_split(rng.permutation(len(a)),max(1,len(a)//512)):
                d,val=model(x[ids]);ratio=(d.log_prob(a[ids])-lp[ids]).exp();loss=-torch.minimum(ratio*adv[ids],ratio.clamp(.8,1.2)*adv[ids]).mean()+.5*(val-ret[ids]).square().mean()-.01*d.entropy().mean();opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(model.parameters(),.5);opt.step()
        updates+=1
        if updates%10==0 or ticks>=budget or updates==1:
            row=dict(ticks=ticks,decisions=decisions,updates=updates,wall_seconds=time.monotonic()-start,**totals);print(out.name,row,flush=True)
            with (out/'training.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
            torch.save(model.state_dict(),out/'latest_policy.pt');dump(out/'progress.json',row)
    torch.save(model.state_dict(),out/'policy.pt');results=evaluate(model,profile,seed+20000,eval_n,folder=out);result=dict(**cfg,ticks=ticks,decisions=decisions,training=totals,evaluation=results);dump(out/'result.json',result);return result

def bc_audit(path,out):
    # Optional audit only, no BC training or splitting. HH-v2 contains pre-action state and next_state.
    rows=[]
    for f in sorted(Path(path).rglob('*.gz')):
        try:
            with gzip.open(f,'rt',encoding='utf-8') as stream:
                header=json.loads(next(stream));state=header['state'];h=History(state);prev=state;acts=[];blocks=constant=0;steps=0;footer=None;example=encode(state,h,'general')
                for line in stream:
                    row=json.loads(line)
                    if row['type']=='footer':footer=row;break
                    a=row['action'];nxt=row['next_state'];h.update(prev,nxt,a,profile='general');encode(nxt,h,'general');prev=nxt;acts.append(tuple(a));steps+=1
                    if len(acts)==4:blocks+=1;constant+=int(len(set(acts))==1);acts=[]
            rows.append(dict(file=str(f),level=state['level_id'],steps=steps,full_blocks=blocks,constant_joint_action_blocks=constant,partial_tail=len(acts),status='SHAPE_PASS' if footer and footer.get('valid') else 'INVALID_OR_INCOMPLETE'))
        except Exception:rows.append(dict(file=str(f),status='ERROR',error=traceback.format_exc()))
    dump(out/'bc_audit.json',rows)

def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--out',required=True);p.add_argument('--seeds',nargs='+',type=int,default=[0]);p.add_argument('--budget',type=int,default=2_000_000);p.add_argument('--eval-n',type=int,default=100);p.add_argument('--general-train',action='store_true');p.add_argument('--bc-dir');p.add_argument('--gate-only',action='store_true');p.add_argument('--smoke',action='store_true');a=p.parse_args();torch.set_num_threads(1)
    out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=False)
    dump(out/'protocol.json',dict(version='V2.2',repo_commit=COMMIT,profile_l1='exact native state derived 18-d features and V2 rewards',general='candidate general observation; same L1 rewards for Level 1, no horizontal progress on other levels, verified interaction milestones; not frozen',seeds=a.seeds,budget=a.budget,eval_n=a.eval_n,smoke=a.smoke,source_sha256={f.name:sha(f) for f in HERE.glob('*.py')},proxy_checkpoint_sha256=sha(HERE/'proxy_seed0.pt'),torch=str(torch.__version__),numpy=np.__version__,python=sys.version))
    for name in ('README.md','SOURCES.md','UPSTREAM_COMPARISON.md'):shutil.copy2(HERE/name,out/name)
    try:
        setup_repo(a.repo)
        parity(out);gates=general_gate(out)
        if a.general_train and any(row['status']=='FAIL' for row in gates):raise RuntimeError('General gate failed; inspect general_gate.json before training general profile')
        # Independent evaluation of existing proxy checkpoint using only native-derived obs.
        folder=out/'proxy_checkpoint_native';folder.mkdir();model=ref.Policy(18);model.load_state_dict(torch.load(HERE/'proxy_seed0.pt',map_location='cpu',weights_only=True));dump(folder/'evaluation.json',evaluate(model,'l1',20000,5 if a.smoke else a.eval_n,folder=folder));archive(out)
        if not a.gate_only:
            for profile in ['l1']+(['general'] if a.general_train else []):
                for seed in a.seeds:
                    result=train(out/f'{profile}_seed{seed}',profile,seed,8192 if a.smoke else a.budget,n=8 if a.smoke else 64,eval_n=5 if a.smoke else a.eval_n);print('RESULT',result,flush=True);archive(out)
        if a.bc_dir:bc_audit(a.bc_dir,out)
        else:dump(out/'bc_audit.json',{'status':'NOT_RUN','reason':'No cleaned HH-v2 export supplied; state-based encoder available, no BC compatibility claim.'})
        rows=[]
        for f in sorted(out.glob('*_seed*/result.json')):
            r=json.loads(f.read_text());rows.extend(dict(profile=r['profile'],seed=r['seed'],ticks=r['ticks'],mode=m,**v) for m,v in r['evaluation'].items())
        if rows:
            with (out/'summary.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        dump(out/'status.json',dict(status='SMOKE_ONLY' if a.smoke else 'GATE_ONLY' if a.gate_only else 'COMPLETE',general_profile_trained=a.general_train and not a.gate_only))
    except Exception:
        dump(out/'status.json',dict(status='FAILED',traceback=traceback.format_exc()));raise
    finally:archive(out)
if __name__=='__main__':main()
