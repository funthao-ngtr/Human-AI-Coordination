"""V2.5 targeted pilot only. Reuse V2.3 PPO, no official training."""
import argparse,csv,hashlib,json,shutil,sys,time,traceback
from pathlib import Path
from collections import Counter
import numpy as np
import torch
from torch import nn
from native_v2 import GENERAL_SIZE,GAMMA,LAMBDA,COMMIT,setup_repo,AGENTS
from cooperation import CooperationHistory,CooperationBatch,PROFILES,PROGRESS_CAP,CONTROL_WEIGHT
from v2_reference import Policy
from run_v2_3 import AuditEpisode, dump, archive, horizon, check_level, replay_gate
from run_v2_2 import parity,general_gate
HERE=Path(__file__).resolve().parent

class CoopAudit(AuditEpisode):
    def __init__(self,level,horizon,profile,variant):
        super().__init__(level,horizon,profile);self.variant=variant
    def reset(self,seed=None):
        x=super().reset(seed);self.coop=CooperationHistory(self.s,self.variant);self.stage_events=set();return x
    def tick(self,action):
        old=self.s;r,t,q,s,d,c,j,parts,legacy=super().tick(action)
        extra=self.coop.update(old,self.s);parts.update(extra);self.parts.update(extra);self.raw_return+=sum(extra.values())
        # Independently measured in all variants, regardless of shaping profile.
        if self.level==7 and not d:
            for a in AGENTS:
                p=self.s['players'][a];foot=p['rect'][1]+p['rect'][3]
                if p['on_ground'] and foot<=879:self.stage_events.add('upper:'+a)
                if p['on_ground'] and foot<=669:self.stage_events.add('top:'+a)
        return r+sum(extra.values()),t,q,s,d,c,j,parts,legacy

def evaluate(model,level,seed,n,folder,variant,repeat,modes=('greedy','stochastic'),record_traces=True):
    folder.mkdir(parents=True,exist_ok=True);res={};model.eval()
    # Preserve training RNG: checkpoint evaluations must not change rollout samples.
    with torch.random.fork_rng(devices=[]):
        for mode in modes:
            torch.manual_seed(seed);episodes=[];traces={};event_counts=Counter();control_counts=Counter();hazard_counts=Counter();part_sums=Counter();extra_events=Counter();stage_counts=Counter()
            for i in range(n):
                ep=CoopAudit(level,horizon(level),'general',variant);x=ep.reset(seed+i);ticks=0;take=cross=0;traj=[];disc_return=0.
                while not ep.done:
                    with torch.no_grad():d,_=model(torch.from_numpy(x));a=(d.probs.argmax(-1) if mode=='greedy' else d.sample()).numpy()
                    x,r,t,q,s,dead,dur,c,j,parts,legacy=ep.step(a,repeat,GAMMA);disc_return+=GAMMA**ticks*r;ticks+=dur;take+=int(j.sum());cross+=int(c.sum())
                    # Retain decisions for one trace per outcome, not all repeated trajectories.
                    if record_traces:traj.append(dict(t=ticks,action=a.tolist(),players=ep.s['players'],controls={g:[{'id':o['id'],'active':o['active']} for o in ep.s[g]] for g in ('buttons','levers')},doors=[{'id':o['id'],'open_fraction':o['open_fraction']} for o in ep.s['doors']],elevators=[{'id':o['id'],'rect':o['rect']} for o in ep.s['elevators']],reward_components=parts))
                outcome='success' if s else 'death' if dead else 'timeout';event_counts.update(ep.h.interactions);extra_events.update(ep.coop.events);stage_counts.update(ep.stage_events);control_counts.update(ep.ever_controls);hazard_counts.update(ep.death_hazards);part_sums.update(ep.parts)
                episodes.append(dict(episode=i,outcome=outcome,ticks=ticks,takeoff=take,cross=cross,goals_ever=sorted(ep.ever_goals),controls=sorted(ep.ever_controls),milestones=sorted(ep.h.interactions),death_hazards=sorted(ep.death_hazards),min_goal_distance=ep.min_dist,raw_return=ep.raw_return,discounted_return=disc_return,legacy_return=ep.legacy_sum,reward_components=dict(ep.parts),shaping_events=sorted(ep.coop.events),stage_events=sorted(ep.stage_events)))
                if record_traces and outcome not in traces:traces[outcome]=traj
            counts=Counter(e['outcome'] for e in episodes)
            res[mode]=dict(episodes=n,success=counts['success'],death=counts['death'],timeout=counts['timeout'],success_rate=counts['success']/n,death_rate=counts['death']/n,timeout_rate=counts['timeout']/n,mean_ticks=float(np.mean([e['ticks'] for e in episodes])),cross=sum(e['cross'] for e in episodes),takeoff=sum(e['takeoff'] for e in episodes),both_goals_ever=sum(len(e['goals_ever'])==2 for e in episodes),mean_raw_return=float(np.mean([e['raw_return'] for e in episodes])),mean_legacy_return=float(np.mean([e['legacy_return'] for e in episodes])),milestone_episode_counts=dict(event_counts),control_episode_counts=dict(control_counts),death_hazard_episode_counts=dict(hazard_counts),reward_component_sums=dict(part_sums),shaping_event_episode_counts=dict(extra_events),stage_episode_counts=dict(stage_counts))
            dump(folder/f'episodes_{mode}.json',episodes)
            for outcome,traj in traces.items():dump(folder/f'trajectory_{mode}_{outcome}.json',traj)
    model.train();dump(folder/'evaluation.json',res);return res

def train(out,level,seed,budget,eval_n,variant,repeat=4,smoke=False,curriculum=None,screen_n=10,checkpoint_interval=500000):
    check_level(level);out.mkdir(parents=True,exist_ok=False);torch.manual_seed(seed);rng=np.random.default_rng(seed);n=8 if smoke else 64;rollout=64
    e=CooperationBatch(n,level,horizon(level),'general',seed,variant);model=Policy(GENERAL_SIZE);opt=torch.optim.Adam(model.parameters(),lr=3e-4,eps=1e-5)
    cfg=dict(level=level,profile='general',seed=seed,budget=budget,n=n,rollout=rollout,repeat=repeat,variant=variant,horizon=horizon(level),gamma_tick=GAMMA,lambda_tick=LAMBDA,learning_rate=.0003,entropy=.01,epochs=4,minibatch=512,death=0.,timeout=0.,obs_dim=GENERAL_SIZE,curriculum=bool(curriculum),initialization='random',engine='native',reward=('H1N: base + first linked activation + state potential + signed navigation' if variant=='H1N' else 'H1: base + first linked activation + state potential' if variant=='H1' else 'legacy profile'),control_bonus=PROFILES[variant][0],subgoal_progress=PROFILES[variant][1],progress_cap=None if variant in ('P1','H1','H1N') else PROGRESS_CAP,control_weight=CONTROL_WEIGHT);dump(out/'config.json',cfg)
    ticks=decisions=updates=0;totals=dict(success=0,death=0,timeout=0,cross=0,takeoff=0);start=time.monotonic();milestones=list(range(checkpoint_interval,budget,checkpoint_interval))+[budget];evals=[]
    if curriculum:
        e.prefixes=curriculum
        e.curriculum_fraction=1.
    while ticks<budget:
        buf=[]
        for _ in range(rollout):
            x=torch.from_numpy(e.obs())
            with torch.no_grad():d,v=model(x);a=d.sample();lp=d.log_prob(a)
            ob,r,t,q,s,death,dur,c,j=e.step(a.numpy(),repeat,GAMMA)
            with torch.no_grad():_,nv=model(torch.from_numpy(ob))
            buf.append((x,a,lp,v,torch.tensor(r,dtype=torch.float32)[:,None],nv,torch.tensor(t)[:,None],torch.tensor(t|q)[:,None],torch.tensor(dur,dtype=torch.float32)[:,None]));ticks+=int(dur.sum());decisions+=n
            for key,val in [('success',s),('death',death),('timeout',q),('cross',c),('takeoff',j)]:totals[key]+=int(val.sum())
            e.curriculum_fraction=max(0.,1.-ticks/(budget*.6)) if curriculum else 0.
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
            row=dict(prefix_ticks=getattr(e,"prefix_ticks",0),ticks=ticks,decisions=decisions,updates=updates,wall_seconds=time.monotonic()-start,mean_loss=float(np.mean(losses)),mean_entropy=float(np.mean(ent)),approx_kl=float(np.mean(kls)),reward_component_sums=dict(e.reward_totals),shaping_event_episode_counts=dict(e.event_totals),outcome_returns=dict(e.outcome_reward),**totals);print(out.name,row,flush=True)
            with (out/'training.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
            torch.save(model.state_dict(),out/'latest_policy.pt');dump(out/'progress.json',row)
        while milestones and ticks>=milestones[0]:
            target=milestones.pop(0);folder=out/f'eval_{target}';folder.mkdir();torch.save(model.state_dict(),folder/'policy.pt')
            if variant in ('H1','H1N'):
                metrics=evaluate(model,level,20_000+1000*level+seed*100_000,screen_n,folder,variant,repeat,modes=('stochastic',),record_traces=False)
            else:
                metrics=evaluate(model,level,20_000+1000*level+seed*100_000,eval_n if target==budget else min(10,eval_n),folder,variant,repeat)
            evals.append(dict(target=target,ticks=ticks,evaluation=metrics));dump(out/'checkpoint_evaluations.json',evals);print('EVAL',out.name,target,{m:v['success_rate'] for m,v in metrics.items()},flush=True)
            if variant not in ('H1','H1N'):archive(out.parent)
    torch.save(model.state_dict(),out/'last_policy.pt')
    if variant in ('H1','H1N'):
        def screen_rank(item):
            s=item['evaluation']['stochastic'];n=s['episodes']
            return (s['success_rate'],sum(v for k,v in s['milestone_episode_counts'].items() if k.startswith(('door:','lift:')))/n,s['both_goals_ever']/n,-s['death_rate'],item['target'])
        best=max(evals,key=screen_rank);model.load_state_dict(torch.load(out/f"eval_{best['target']}"/'policy.pt',map_location='cpu',weights_only=True))
        metrics=evaluate(model,level,900_000+1000*level+seed*100_000,eval_n,out/'selected_evaluation',variant,repeat)
        selection=dict(selected_target=best['target'],selected_ticks=best['ticks'],screen_rank=list(screen_rank(best)),screen_n=screen_n,checkpoint_interval=checkpoint_interval,screen_seed=20_000+1000*level+seed*100_000,report_seed=900_000+1000*level+seed*100_000)
        dump(out/'checkpoint_selection.json',selection)
    else:
        metrics=evals[-1]['evaluation'];selection={}
    torch.save(model.state_dict(),out/'policy.pt');result=dict(**cfg,prefix_ticks=getattr(e,"prefix_ticks",0),ticks=ticks,decisions=decisions,updates=updates,training=totals,reward_component_sums=dict(e.reward_totals),shaping_event_episode_counts=dict(e.event_totals),outcome_returns=dict(e.outcome_reward),evaluation=metrics,**selection);dump(out/'result.json',result);return result


def passes(r):
    g,s=(r['evaluation'][x] for x in ('greedy','stochastic'))
    return g['success_rate']>=.9 and s['success_rate']>=.8 and s['timeout_rate']<=.05

def rank(r):
    # Prespecified diagnostic ranking only. No cross-variant raw reward comparison.
    s=r['evaluation']['stochastic'];ev=s.get('stage_episode_counts',{});n=s['episodes']
    return (s['success_rate'],s['both_goals_ever']/n,sum(v for k,v in s['milestone_episode_counts'].items() if k.startswith(('door:','lift:')))/n, sum(v for k,v in ev.items() if k.startswith(('top:','upper:')))/n, sum(s['control_episode_counts'].values())/n,-s['death_rate'])

def summarize(out,results,smoke):
    base=json.loads((HERE/'baseline_v2_3.json').read_text())
    rows=[]
    for r in base:
        for mode,v in r['evaluation'].items():rows.append(dict(run='C0',level=r['level'],seed=0,repeat=4,ticks=r['ticks'],mode=mode,success_rate=v['success_rate'],death_rate=v['death_rate'],timeout_rate=v['timeout_rate'],episodes=v['episodes'],source='V2.3 reused',screen_pass=False))
    for r in results:
        for mode,v in r['evaluation'].items():rows.append(dict(run=r['run'],level=r['level'],seed=r['seed'],repeat=r['repeat'],ticks=r['ticks'],mode=mode,success_rate=v['success_rate'],death_rate=v['death_rate'],timeout_rate=v['timeout_rate'],episodes=v['episodes'],source='V2.5 pilot',screen_pass=bool(not smoke and r['budget']>=5_000_000 and v['episodes']>=100 and passes(r))))
    with (out/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    dump(out/'screening_summary.json',dict(version='V2.5',scope='cooperation refinement pilot, not configuration freeze',runs=[dict(run=r['run'],variant=r['variant'],level=r['level'],repeat=r['repeat'],greedy=r['evaluation']['greedy']['success_rate'],stochastic=r['evaluation']['stochastic']['success_rate'],rank=list(rank(r)),pass_screen=bool(not smoke and r['budget']>=5_000_000 and r['evaluation']['stochastic']['episodes']>=100 and passes(r))) for r in results],final_configuration_frozen=False))

def reward_gate(repo,out):
    records=json.loads((Path(repo)/'fireboy_watergirl/game/levels/validation_runs.json').read_text());report=[]
    for row in records['levels']:
        level=row['level']
        if level not in (5,7):continue
        for variant in PROFILES:
            ep=CoopAudit(level,horizon(level),'general',variant);ep.reset(0)
            for a in row['actions']:
                ep.tick(a)
                if ep.done:break
            assert ep.s['success'],f'Native replay mismatch level {level}'
            assert ep.parts['control_activation']<=CONTROL_WEIGHT*sum(len(ep.s[g]) for g in ('buttons','levers'))+1e-9
            if variant!='P1':assert ep.parts['subgoal_progress']<=PROGRESS_CAP+1e-9
            if PROFILES[variant][0]:assert ep.parts['control_activation']>0
            if PROFILES[variant][1] and variant!='P1':assert ep.parts['subgoal_progress']>0
            report.append(dict(level=level,variant=variant,success=True,parts=dict(ep.parts),events=sorted(ep.coop.events)))
    assert len(report)==2*len(PROFILES);dump(out/'cooperation_reward_gate.json',report)

def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--out',required=True);p.add_argument('--budget',type=int,default=5_000_000);p.add_argument('--eval-n',type=int,default=100);p.add_argument('--levels',type=int,nargs='+',default=[5,7]);p.add_argument('--variants',nargs='+',choices=list(PROFILES),default=list(PROFILES));p.add_argument('--repeat2',action='store_true');p.add_argument('--repeat2-variant',choices=list(PROFILES));p.add_argument('--seed',type=int,default=0);p.add_argument('--repeat',type=int,choices=[2,4],default=4);p.add_argument('--smoke',action='store_true');p.add_argument('--gate-only',action='store_true');a=p.parse_args();torch.set_num_threads(1)
    if not set(a.levels)<={5,7} or len(set(a.levels))!=len(a.levels) or len(set(a.variants))!=len(a.variants) or a.budget<=0 or a.eval_n<=0:p.error('Unique levels 5/7, variants, positive budget and evaluation count required')
    out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=False);results=[]
    for name in ('README.md','SOURCES.md','UPSTREAM_COMPARISON.md','baseline_v2_3.json'):shutil.copy2(HERE/name,out/name)
    src=out/'source';src.mkdir()
    for f in HERE.glob('*.py'):shutil.copy2(f,src/f.name)
    dump(out/'pilot_config.json',dict(version='V2.5',repo_commit=COMMIT,levels=a.levels,variants=a.variants,seed=a.seed,budget=a.budget,eval_n=a.eval_n,repeat=a.repeat,repeat2=a.repeat2,repeat2_variant=a.repeat2_variant,smoke=a.smoke,heldout=[9,10],source_sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in HERE.glob('*.py')},torch=str(torch.__version__),numpy=np.__version__,python=sys.version))
    try:
        setup_repo(a.repo);parity(out);gates=general_gate(out)
        if any(r['status']=='FAIL' for r in gates):raise RuntimeError('General smoke gate failed')
        replay=replay_gate(a.repo,out)
        if any(replay[l]!='PASS' for l in a.levels):raise RuntimeError('Native repeat-1 replay gate failed')
        reward_gate(a.repo,out);summarize(out,results,a.smoke);archive(out)
        if not a.gate_only:
            jobs=[(v,l) for l in a.levels for v in a.variants]
            for v,l in jobs:
                r=train(out/f'{v}_level{l:02}_seed{a.seed}_r{a.repeat}',l,a.seed,8192 if a.smoke else a.budget,5 if a.smoke else a.eval_n,v,a.repeat,a.smoke);r['run']=v;results.append(r);dump(out/f'{v}_level{l:02}_seed{a.seed}_r{a.repeat}'/'result.json',r);summarize(out,results,a.smoke);archive(out)
            if False: # legacy automatic selection disabled
                candidates=[r for r in results if r['level']==7 and r['repeat']==4]
                if a.repeat2_variant:v=a.repeat2_variant;reason='explicit user variant'
                elif len(candidates)==3:v=max(candidates,key=rank)['variant'];reason='rank by success, goals, verified milestones, ascent events, controls, deaths'
                else:v=None;reason='C4 skipped: all three L7 variants required for automatic selection'
                dump(out/'repeat2_selection.json',dict(variant=v,reason=reason,rankings=[dict(variant=r['variant'],rank=list(rank(r))) for r in candidates]))
                if v:
                    r=train(out/f'C4_{v}_level07_seed0',7,0,a.budget,a.eval_n,v,2);r['run']='C4';results.append(r);dump(out/f'C4_{v}_level07_seed0'/'result.json',r);summarize(out,results,a.smoke);archive(out)
        dump(out/'status.json',dict(status='GATE_ONLY' if a.gate_only else 'SMOKE_ONLY' if a.smoke else 'COMPLETE',runs_completed=len(results),final_configuration_frozen=False))
    except Exception:
        dump(out/'status.json',dict(status='FAILED',traceback=traceback.format_exc(),runs_completed=len(results)));raise
    finally:archive(out)
if __name__=='__main__':main()
