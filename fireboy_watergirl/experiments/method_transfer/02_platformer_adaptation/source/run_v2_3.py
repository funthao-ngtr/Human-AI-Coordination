"""V2.3 representative-layout learnability screen: native, random initialization, train layouts only."""
import argparse,csv,hashlib,json,shutil,sys,time,traceback
from pathlib import Path
from collections import Counter
import numpy as np
import torch
from torch import nn
from native_v2 import NativeEpisode,NativeBatch,GENERAL_SIZE,GAMMA,LAMBDA,COMMIT,setup_repo,AGENTS
from v2_reference import Policy
from run_v2_2 import parity,general_gate
HERE=Path(__file__).resolve().parent
REP=[1,2,3,5,7]; TRAIN=set(range(1,9))

def dump(p,x):
    p=Path(p); temp=p.with_suffix(p.suffix+'.tmp');temp.write_text(json.dumps(x,indent=2,allow_nan=False),encoding='utf-8');temp.replace(p)
def archive(out):
    tmp=shutil.make_archive(str(out)+'_partial','zip',out);Path(tmp).replace(str(out)+'.zip')
def horizon(level):return 1800 if level==1 else 3600

def check_level(level):
    from environment.levels import read_level
    if level not in TRAIN or read_level(level)['split']!='train':raise ValueError('Held-out layout forbidden')

class AuditEpisode(NativeEpisode):
    def reset(self,seed=None):
        x=super().reset(seed);self.ever_controls=set();self.ever_goals=set();self.death_hazards=set();self.min_dist={a:float('inf') for a in AGENTS};self.parts=Counter();self.legacy_sum=0.;self.raw_return=0.;self._audit();return x
    def _audit(self):
        s=self.s
        for group in ('buttons','levers'):
            for o in s[group]:
                if o['active']:self.ever_controls.add(f'{group}:{o["id"]}')
        for a in AGENTS:
            p=s['players'][a];r=p['rect']
            if p['at_goal']:self.ever_goals.add(a)
            for o in s['goals']:
                if o['owner']==a:
                    g=o['rect'];self.min_dist[a]=min(self.min_dist[a],float(np.hypot(r[0]+r[2]/2-g[0]-g[2]/2,r[1]+r[3]/2-g[1]-g[3]/2)))
        if s['death']:
            from native_v2 import deadly,overlap
            for a in s['dead_agents']:
                for j,h in enumerate(s['hazards']):
                    if deadly(a,h) and overlap(s['players'][a]['rect'],h['rect']):self.death_hazards.add(f'{a}:{j}:{h["type"]}')
    def tick(self,action):
        result=super().tick(action);self.parts.update(result[7]);self.legacy_sum+=result[8];self.raw_return+=result[0];self._audit();return result

def replay_gate(repo,out):
    """Replay training-layout validation traces at repeat=1 only, never use in PPO."""
    records=json.loads((Path(repo)/'fireboy_watergirl/game/levels/validation_runs.json').read_text());rows=[]
    for row in records['levels']:
        level=row['level']
        if level not in TRAIN:continue
        check_level(level);ep=AuditEpisode(level,horizon(level),'general');ep.reset(0);ticks=0
        for a in row['actions']:
            ep.tick(a);ticks+=1
            if ep.done:break
        rows.append(dict(level=level,scripted_ticks=row['steps'],native_ticks=ticks,success=bool(ep.s['success']),death=bool(ep.s['death']),repeat=1,controls=sorted(ep.ever_controls),milestones=sorted(ep.h.interactions),crossings=[list(x) for x in sorted(ep.h.crossed)],reward_components=dict(ep.parts),status='PASS' if ep.s['success'] else 'REPLAY_MISMATCH'))
    dump(out/'train_replay_gate.json',rows)
    projections=[]
    for row in records['levels']:
        level=row['level']
        if level not in REP:continue
        for method in ('first','majority'):
            ep=AuditEpisode(level,horizon(level),'general');ep.reset(0);ticks=0
            for offset in range(0,len(row['actions']),4):
                block=row['actions'][offset:offset+4]
                a=block[0] if method=='first' else [Counter(x[i] for x in block).most_common(1)[0][0] for i in range(2)]
                result=ep.step(a,4,GAMMA);ticks+=result[6]
                if ep.done:break
            projections.append(dict(level=level,method=method,repeat=4,ticks=ticks,success=bool(ep.s['success']),death=bool(ep.s['death']),done=bool(ep.done),controls=sorted(ep.ever_controls),milestones=sorted(ep.h.interactions),note='Nonblocking projected repeat-1 solution; failure does not establish repeat-4 infeasibility. Never used for PPO.'))
    dump(out/'repeat4_projection.json',projections)
    if {r['level'] for r in rows}!=TRAIN:raise RuntimeError('Missing train replay')
    return {r['level']:r['status'] for r in rows}

def evaluate(model,level,seed,n,folder):
    folder.mkdir(parents=True,exist_ok=True);res={};model.eval()
    # Preserve training RNG: checkpoint evaluations must not change rollout samples.
    with torch.random.fork_rng(devices=[]):
        for mode in ('greedy','stochastic'):
            torch.manual_seed(seed);episodes=[];traces={};event_counts=Counter();control_counts=Counter();hazard_counts=Counter();part_sums=Counter()
            for i in range(n):
                ep=AuditEpisode(level,horizon(level),'general');x=ep.reset(seed+i);ticks=0;take=cross=0;traj=[];disc_return=0.
                while not ep.done:
                    with torch.no_grad():d,_=model(torch.from_numpy(x));a=(d.probs.argmax(-1) if mode=='greedy' else d.sample()).numpy()
                    x,r,t,q,s,dead,dur,c,j,parts,legacy=ep.step(a,4,GAMMA);disc_return+=GAMMA**ticks*r;ticks+=dur;take+=int(j.sum());cross+=int(c.sum())
                    # Retain decisions for one trace per outcome, not all repeated trajectories.
                    traj.append(dict(t=ticks,action=a.tolist(),players=ep.s['players'],controls={g:[{'id':o['id'],'active':o['active']} for o in ep.s[g]] for g in ('buttons','levers')},doors=[{'id':o['id'],'open_fraction':o['open_fraction']} for o in ep.s['doors']],elevators=[{'id':o['id'],'rect':o['rect']} for o in ep.s['elevators']],reward_components=parts))
                outcome='success' if s else 'death' if dead else 'timeout';event_counts.update(ep.h.interactions);control_counts.update(ep.ever_controls);hazard_counts.update(ep.death_hazards);part_sums.update(ep.parts)
                episodes.append(dict(episode=i,outcome=outcome,ticks=ticks,takeoff=take,cross=cross,goals_ever=sorted(ep.ever_goals),controls=sorted(ep.ever_controls),milestones=sorted(ep.h.interactions),death_hazards=sorted(ep.death_hazards),min_goal_distance=ep.min_dist,raw_return=ep.raw_return,discounted_return=disc_return,legacy_return=ep.legacy_sum,reward_components=dict(ep.parts)))
                if outcome not in traces:traces[outcome]=traj
            counts=Counter(e['outcome'] for e in episodes)
            res[mode]=dict(episodes=n,success=counts['success'],death=counts['death'],timeout=counts['timeout'],success_rate=counts['success']/n,death_rate=counts['death']/n,timeout_rate=counts['timeout']/n,mean_ticks=float(np.mean([e['ticks'] for e in episodes])),cross=sum(e['cross'] for e in episodes),takeoff=sum(e['takeoff'] for e in episodes),both_goals_ever=sum(len(e['goals_ever'])==2 for e in episodes),mean_raw_return=float(np.mean([e['raw_return'] for e in episodes])),mean_legacy_return=float(np.mean([e['legacy_return'] for e in episodes])),milestone_episode_counts=dict(event_counts),control_episode_counts=dict(control_counts),death_hazard_episode_counts=dict(hazard_counts),reward_component_sums=dict(part_sums))
            dump(folder/f'episodes_{mode}.json',episodes)
            for outcome,traj in traces.items():dump(folder/f'trajectory_{mode}_{outcome}.json',traj)
    model.train();dump(folder/'evaluation.json',res);return res

def train(out,level,seed,budget,eval_n,smoke=False):
    check_level(level);out.mkdir(parents=True,exist_ok=False);torch.manual_seed(seed);rng=np.random.default_rng(seed);n=8 if smoke else 64;rollout=64
    e=NativeBatch(n,level,horizon(level),'general',seed);model=Policy(GENERAL_SIZE);opt=torch.optim.Adam(model.parameters(),lr=3e-4,eps=1e-5)
    cfg=dict(level=level,profile='general',seed=seed,budget=budget,n=n,rollout=rollout,repeat=4,horizon=horizon(level),gamma_tick=GAMMA,lambda_tick=LAMBDA,learning_rate=.0003,entropy=.01,epochs=4,minibatch=512,death=0.,timeout=0.,obs_dim=GENERAL_SIZE,initialization='random',engine='native',reward='V2.2 unchanged (signed horizontal progress only L1; verified interaction/cooperation otherwise)');dump(out/'config.json',cfg)
    ticks=decisions=updates=0;totals=dict(success=0,death=0,timeout=0,cross=0,takeoff=0);start=time.monotonic();milestones=([2_000_000] if budget>2_000_000 and not smoke else [])+[budget];evals=[]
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
        losses=[];ent=[];kls=[]
        for _ in range(4):
            for ids in np.array_split(rng.permutation(len(a)),max(1,len(a)//512)):
                d,val=model(x[ids]);logratio=d.log_prob(a[ids])-lp[ids];ratio=logratio.exp();loss=-torch.minimum(ratio*adv[ids],ratio.clamp(.8,1.2)*adv[ids]).mean()+.5*(val-ret[ids]).square().mean()-.01*d.entropy().mean()
                if not torch.isfinite(loss):raise RuntimeError('Nonfinite PPO loss')
                opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(model.parameters(),.5);opt.step();losses.append(float(loss.detach()));ent.append(float(d.entropy().mean().detach()));kls.append(float(((ratio-1)-logratio).mean().detach()))
        updates+=1
        if updates%10==0 or ticks>=budget or updates==1:
            row=dict(ticks=ticks,decisions=decisions,updates=updates,wall_seconds=time.monotonic()-start,mean_loss=float(np.mean(losses)),mean_entropy=float(np.mean(ent)),approx_kl=float(np.mean(kls)),**totals);print(out.name,row,flush=True)
            with (out/'training.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
            torch.save(model.state_dict(),out/'latest_policy.pt');dump(out/'progress.json',row)
        while milestones and ticks>=milestones[0]:
            target=milestones.pop(0);folder=out/f'eval_{target}';folder.mkdir();torch.save(model.state_dict(),folder/'policy.pt')
            metrics=evaluate(model,level,20_000+1000*level+seed*100_000,eval_n if target==budget else min(30,eval_n),folder);evals.append(dict(target=target,ticks=ticks,evaluation=metrics));dump(out/'checkpoint_evaluations.json',evals);print('EVAL',out.name,target,{m:v['success_rate'] for m,v in metrics.items()},flush=True);archive(out.parent)
    torch.save(model.state_dict(),out/'policy.pt');result=dict(**cfg,ticks=ticks,decisions=decisions,updates=updates,training=totals,evaluation=evals[-1]['evaluation']);dump(out/'result.json',result);return result

def qualifies(r):
    g=r['evaluation']['greedy'];s=r['evaluation']['stochastic'];return g['success_rate']>=.9 and s['success_rate']>=.8 and s['timeout_rate']<=.05

def summarize(out,results,smoke=False,requested=REP):
    rows=[];screen=[]
    for r in results:
        g=r['evaluation']['greedy'];st=r['evaluation']['stochastic']
        screen.append(dict(level=r['level'],seed=r['seed'],ticks=r['ticks'],greedy=g['success_rate'],stochastic=st['success_rate'],death=st['death_rate'],timeout=st['timeout_rate'],screen_pass=bool(not smoke and r['budget']>=5_000_000 and st['episodes']>=100 and qualifies(r))))
        for mode,v in r['evaluation'].items():
            rows.append(dict(level=r['level'],seed=r['seed'],ticks=r['ticks'],mode=mode,screen_pass=screen[-1]['screen_pass'],**{k:z for k,z in v.items() if not isinstance(z,dict)}))
    if rows:
        with (out/'summary.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    completed={r['level'] for r in screen}
    passed=not smoke and completed==set(REP) and all(r['screen_pass'] for r in screen)
    dump(out/'screening_summary.json',dict(version='V2.3',status='SMOKE_ONLY' if smoke else 'REPRESENTATIVE_SCREEN_PASS' if passed else 'SCREEN_INCOMPLETE' if completed!=set(requested) or completed!=set(REP) else 'NEEDS_DIAGNOSIS',levels=screen,requested_levels=requested,missing_representative_levels=sorted(set(REP)-completed),final_configuration_frozen=False,reason='Single seed screening only. No automatic extension or seed confirmation. Inspect failed layouts before V2.4.'))
    return passed

def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--out',required=True);p.add_argument('--budget',type=int,default=5_000_000);p.add_argument('--eval-n',type=int,default=100);p.add_argument('--levels',nargs='+',type=int,default=REP);p.add_argument('--smoke',action='store_true');p.add_argument('--gate-only',action='store_true');a=p.parse_args();torch.set_num_threads(1)
    if not set(a.levels)<=set(REP) or len(set(a.levels))!=len(a.levels) or a.budget<=0 or a.eval_n<=0:p.error('Select unique representative levels 1,2,3,5,7 and positive budget/eval count')
    out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=False);results=[];skipped=[]
    for name in ('README.md','SOURCES.md','UPSTREAM_COMPARISON.md'):shutil.copy2(HERE/name,out/name)
    src=out/'source';src.mkdir()
    for f in HERE.glob('*.py'):shutil.copy2(f,src/f.name)
    dump(out/'protocol.json',dict(version='V2.3',repo_commit=COMMIT,phase='representative_screen_only',budget=a.budget,eval_n=a.eval_n,levels=a.levels,seed=0,heldout=[9,10],deferred_training=[4,6,8],smoke=a.smoke,horizons={str(l):horizon(l) for l in TRAIN},thresholds=dict(screen_greedy=.9,screen_stochastic=.8,max_timeout=.05),source_sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in HERE.glob('*.py')},torch=str(torch.__version__),numpy=np.__version__,python=sys.version))
    try:
        setup_repo(a.repo);parity(out);gates=general_gate(out)
        if any(r['status']=='FAIL' for r in gates):raise RuntimeError('General smoke gate failed')
        replay=replay_gate(a.repo,out)
        archive(out)
        if not a.gate_only:
            for level in (a.levels[:1] if a.smoke else a.levels):
                if replay[level]!='PASS':
                    skipped.append(dict(level=level,seed=0,reason='Repeat-1 native replay mismatch; investigate before training'));continue
                r=train(out/f'level{level:02}_seed0',level,0,8192 if a.smoke else a.budget,5 if a.smoke else a.eval_n,a.smoke);results.append(r);summarize(out,results,a.smoke,a.levels);archive(out)
        passed=summarize(out,results,a.smoke,a.levels);dump(out/'status.json',dict(status='GATE_ONLY' if a.gate_only else 'SMOKE_ONLY' if a.smoke else 'COMPLETE',representative_screen_pass=passed,skipped=skipped,runs_completed=len(results),final_configuration_frozen=False))
    except Exception:
        dump(out/'status.json',dict(status='FAILED',traceback=traceback.format_exc(),skipped=skipped,runs_completed=len(results)));raise
    finally:archive(out)
if __name__=='__main__':main()
