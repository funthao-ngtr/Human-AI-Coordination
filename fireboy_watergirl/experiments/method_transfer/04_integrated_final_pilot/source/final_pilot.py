import argparse, csv, hashlib, json, os, shutil, sys, time, traceback, zipfile, tempfile
from pathlib import Path
from collections import Counter
import numpy as np
import torch
from native_v2 import NativeEpisode, History, GENERAL_SIZE, GAMMA, LAMBDA, COMMIT, setup_repo
from run_v2_3 import AuditEpisode, check_level, dump, archive
from run_v2_4 import train, CoopAudit
from cooperation import hybrid_potential, H1_WEIGHTS, CONTROL_WEIGHT, navigation_distance

LEVELS=tuple(range(1,9))
REWARD=dict(success=30,death=0,timeout=0,exit=3,cross=3,interaction=1,cooperation=2,progress=0,control_activation=0.5,subgoal_progress="gamma*Phi(next)-Phi(current)",potential_weights=H1_WEIGHTS,navigation_progress="0.002 * (D(current) - D(next)); zero on death",navigation_weight=0.002,navigation_distance="sum of minimum Manhattan distance from player foot-center to own exit foot-center")
HERE=Path(__file__).resolve().parent

def source_hash():
    h=hashlib.sha256()
    for p in sorted(HERE.glob('*.py')):
        h.update(p.name.encode());h.update(p.read_bytes())
    return h.hexdigest()

def make_protocol(budget,eval_n,smoke,screen_n=10,checkpoint_interval=500000):
    return dict(version='FINAL_PILOT_H1N_1_8',levels=list(LEVELS),excluded_levels=[9,10],engine='native',environment_commit=COMMIT,source_sha256=source_hash(),budget=budget,eval_n=eval_n,smoke=smoke,seed=0,repeat=2,horizon=3600,gamma_tick=GAMMA,lambda_tick=LAMBDA,obs_dim=GENERAL_SIZE,profile='general',variant='H1N',reward=REWARD,curriculum=False,initialization='random',n=8 if smoke else 64,rollout=64,epochs=4,minibatch=512,learning_rate=.0003,entropy=.01,policy='shared actor-critic, 64x64 tanh, six actions per role',ppo_clip=.2,value_loss_coef=.5,gradient_clip=.5,torch=str(torch.__version__),numpy=np.__version__,python=sys.version.split()[0],screen_n=screen_n,checkpoint_interval=checkpoint_interval,evaluation='full spawn; stochastic checkpoint screen; independent greedy/stochastic selected checkpoint report')

def pid(protocol):
    return hashlib.sha256(json.dumps(protocol,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def run_name(level):return f'L{level}_H1N_r2_s0'

def validate(folder,protocol,identity,level):
    try:
        r=json.loads((folder/'result.json').read_text());cfg=json.loads((folder/'config.json').read_text());assert r['protocol_id']==identity and cfg['protocol_id']==identity
        for k in ('seed','budget','repeat','horizon','gamma_tick','lambda_tick','obs_dim','profile','variant','curriculum','initialization','n','rollout','epochs','minibatch','learning_rate','entropy'):
            assert r[k]==protocol[k] and cfg[k]==protocol[k],k
        assert r['level']==cfg['level']==level and r['ticks']>=protocol['budget'] and r['ticks']<protocol['budget']+2*protocol['n']
        assert r['decisions']<=r['ticks']<=2*r['decisions'] and r['prefix_ticks']==0
        assert r['screen_n']==protocol['screen_n'] and r['checkpoint_interval']==protocol['checkpoint_interval'] and r['selected_target']<=protocol['budget']
        for mode in ('greedy','stochastic'):
            m=r['evaluation'][mode];assert m['episodes']==protocol['eval_n'] and sum(m[k] for k in ('success','death','timeout'))==m['episodes']
        for filename in ('policy.pt','last_policy.pt','training.jsonl','checkpoint_evaluations.json','checkpoint_selection.json','selected_evaluation/episodes_greedy.json','selected_evaluation/episodes_stochastic.json'):
            assert (folder/filename).stat().st_size>0
        assert r['reward_component_sums'].get('progress',0)==0
        assert 'navigation_progress' in r['reward_component_sums']
        assert r['screen_seed']!=r['report_seed']
        assert cfg['reward'].startswith('H1N:') and r['reward']==cfg['reward']
        return r
    except (OSError,ValueError,KeyError,TypeError,AssertionError):return None

def import_prior(root,out,protocol,identity):
    if not root.exists():return
    # Only outputs with an identical experiment fingerprint, never V2.5/V2.6.
    candidates=[]
    for p in root.rglob('protocol.json'):
        if p.parent.name==out.name:candidates.append(p.parent)
    for p in root.rglob(out.name+'.zip'):
        candidates.append(p)
    for p in candidates:
        if p.is_dir():
            copy_valid(p,out,protocol,identity)
        else:
            with tempfile.TemporaryDirectory() as td:
                tmp=Path(td)
                try:
                    with zipfile.ZipFile(p) as z:
                        meta=json.loads(z.read('protocol.json'))
                        if pid(meta)!=identity:
                            print('SKIP incompatible prior archive:',p.name,flush=True);continue
                        for info in z.infolist():
                            f=Path(info.filename)
                            if f.is_absolute() or '..' in f.parts:raise ValueError('Unsafe archive entry')
                            if (f.parts and f.parts[0] in {run_name(l) for l in LEVELS}) or info.filename=='protocol.json':z.extract(info,tmp)
                    copy_valid(tmp,out,protocol,identity)
                except (ValueError,KeyError,zipfile.BadZipFile,OSError) as exc:print('Ignoring input archive',p,exc,flush=True)

def copy_valid(source,out,protocol,identity):
    try:
        if pid(json.loads((source/'protocol.json').read_text()))!=identity:
            print('SKIP incompatible prior directory:',source.name,flush=True);return
    except (OSError,ValueError):return
    for l in LEVELS:
        name=run_name(l);src=source/name;dst=out/name
        if validate(dst,protocol,identity,l) or not validate(src,protocol,identity,l):continue
        if dst.exists():shutil.rmtree(dst)
        shutil.copytree(src,dst);print('REUSED',name,flush=True)

def gate(repo,out):
    from environment.levels import read_level
    from native_v2 import GROUPS,CAPS
    records=json.loads((Path(repo)/'fireboy_watergirl/game/levels/validation_runs.json').read_text())['levels'];rows=[]
    for record in records:
        l=record['level']
        if l not in LEVELS:continue
        check_level(l);data=read_level(l)
        assert all(len(data[g])<=CAPS[g] for g in GROUPS)
        ep=CoopAudit(l,3600,'general','H1N');x=ep.reset(0);phi0=hybrid_potential(ep.s);nav0=navigation_distance(ep.s);discounted_shape=0.;assert x.shape==(2,GENERAL_SIZE) and np.isfinite(x).all()
        event_kinds={};ticks=0
        for a in record['actions']:
            r,t,q,s,d,c,j,parts,legacy=ep.tick(a);ticks+=1
            assert np.isfinite(r) and abs(r-sum(parts.values()))<1e-8 and parts['progress']==0 and 'navigation_progress' in parts
            discounted_shape+=GAMMA**(ticks-1)*parts['subgoal_progress']
            for ev in ep.env.tracker.events:
                if ev.kind in ('interaction','cooperation'):event_kinds.setdefault(ev.id,ev.kind)
            if ep.done:break
        assert ep.s['success'] and not ep.s['death'],f'Replay failed L{l}'
        paid={i:event_kinds[i] for i in ep.h.interactions}
        assert ep.parts['interaction']==sum(k=='interaction' for k in paid.values())
        assert ep.parts['cooperation']==2*sum(k=='cooperation' for k in paid.values())
        assert ep.parts['success']==30 and ep.parts['exit']==6
        assert abs(ep.parts['navigation_progress']-.002*(nav0-navigation_distance(ep.s)))<1e-7
        assert abs(discounted_shape+phi0)<1e-7, (l,discounted_shape,phi0)
        assert ep.parts['control_activation']<=CONTROL_WEIGHT*sum(len(ep.s[g]) for g in ('buttons','levers'))+1e-9
        idle=CoopAudit(l,3600,'general','H1N');idle.reset(0);idle_total=0;idle_discounted=0.;idle_phi=hybrid_potential(idle.s);idle_nav0=navigation_distance(idle.s);idle_d_before=idle_nav0
        for i in range(100):
            r,*rest=idle.tick([0,0]);idle_total+=r;idle_discounted+=GAMMA**i*rest[6]['subgoal_progress']
            assert abs(rest[6]['navigation_progress']-(0. if idle.s['death'] else .002*(idle_d_before-navigation_distance(idle.s))))<1e-8
            idle_d_before=navigation_distance(idle.s)
            if idle.done:break
        # Idle may move via native physics; audit the potential identity, not a zero raw reward.
        assert abs(idle_discounted-(GAMMA**(i+1)*(0. if idle.s['death'] or idle.s['success'] else hybrid_potential(idle.s))-idle_phi))<1e-7
        rows.append(dict(level=l,status='PASS',ticks=ticks,reward_components=dict(ep.parts),paid_milestones=paid,idle_100_ticks_reward=idle_total,discounted_shaping=discounted_shape,initial_potential=phi0,initial_navigation_distance=nav0,idle_reward_components=dict(idle.parts),repeat1_replay_only=True))
    assert sorted(r['level'] for r in rows)==list(LEVELS)
    dump(out/'native_reward_gate.json',rows)
    print('NATIVE GATE PASS',[(r['level'],r['ticks']) for r in rows],flush=True)

def summarize(out,protocol,identity):
    results=[r for l in LEVELS if (r:=validate(out/run_name(l),protocol,identity,l))]
    dump(out/'all_results.json',results)
    rows=[]
    for r in results:
        for mode,m in r['evaluation'].items():
            rows.append(dict(level=r['level'],selected_target=r['selected_target'],seed=r['seed'],repeat=r['repeat'],horizon=r['horizon'],ticks=r['ticks'],decisions=r['decisions'],mode=mode,episodes=m['episodes'],success=m['success_rate'],death=m['death_rate'],timeout=m['timeout_rate'],mean_raw_return=m['mean_raw_return'],mean_ticks=m['mean_ticks'],hazard_crossings=m['cross'],takeoffs=m['takeoff'],both_goals_ever=m['both_goals_ever'],wall_seconds_total=r.get('wall_seconds_total'),milestones=json.dumps(m['milestone_episode_counts'],sort_keys=True),controls=json.dumps(m['control_episode_counts'],sort_keys=True)))
    if rows:
        with (out/'summary.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    missing=[l for l in LEVELS if not any(r['level']==l for r in results)]
    dump(out/'status.json',dict(status=('SMOKE_ONLY' if protocol['smoke'] else 'COMPLETE_REVIEW_REQUIRED') if not missing else 'PARTIAL_RESUME_AVAILABLE',completed=len(results),requested=len(LEVELS),missing=missing,protocol_id=identity,reward_frozen=False))
    write_diagnostics(out,results)
    archive(out);return results,missing

def write_diagnostics(out,results):
    curve=[];audit=[]
    for r in results:
        path=out/run_name(r['level'])
        for x in json.loads((path/'checkpoint_evaluations.json').read_text()):
            m=x['evaluation']['stochastic']
            curve.append(dict(level=r['level'],seed=r['seed'],target=x['target'],ticks=x['ticks'],episodes=m['episodes'],success_rate=m['success_rate'],death_rate=m['death_rate'],timeout_rate=m['timeout_rate'],mean_raw_return=m['mean_raw_return'],mean_ticks=m['mean_ticks'],hazard_crossings=m['cross'],both_goals_ever=m['both_goals_ever'],milestones=json.dumps(m['milestone_episode_counts'],sort_keys=True),controls=json.dumps(m['control_episode_counts'],sort_keys=True)))
        for mode in ('greedy','stochastic'):
            episodes=json.loads((path/'selected_evaluation'/f'episodes_{mode}.json').read_text())
            for outcome in ('success','death','timeout'):
                group=[e for e in episodes if e['outcome']==outcome]
                if group:
                    n=len(group)
                    audit.append(dict(level=r['level'],mode=mode,outcome=outcome,episodes=n,positive_raw_return=sum(e['raw_return']>0 for e in group),mean_raw_return=sum(e['raw_return'] for e in group)/n,mean_discounted_return=sum(e['discounted_return'] for e in group)/n,mean_ticks=sum(e['ticks'] for e in group)/n,mean_navigation_reward=sum(e['reward_components'].get('navigation_progress',0) for e in group)/n))
    for name,rows in [('learning_curve.csv',curve),('outcome_audit.csv',audit)]:
        if rows:
            with (out/name).open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    # Failure with positive return is a diagnostic flag, not proof of reward hacking.
    if curve:
        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            fig,axes=plt.subplots(2,4,figsize=(14,6),sharex=True,sharey=True)
            for l,ax in zip(LEVELS,axes.flat):
                rr=[x for x in curve if x['level']==l]
                ax.set_title(f'Level {l}');ax.set_ylim(-.03,1.03);ax.grid(alpha=.2)
                if rr:
                    for name,color in [('success_rate','#16803d'),('death_rate','#be123c'),('timeout_rate','#64748b')]:
                        ax.plot([x['target']/1e6 for x in rr],[x[name] for x in rr],marker='o',label=name.replace('_rate',''),color=color)
                    ax.legend(fontsize=8)
                else:ax.text(.5,.5,'Pending',ha='center',transform=ax.transAxes)
            fig.supxlabel('Training target (million native physics ticks)');fig.supylabel('Stochastic screening rate');fig.tight_layout();fig.savefig(out/'learning_curves.png',dpi=140);plt.close(fig)
        except ImportError:
            print('Matplotlib unavailable; CSV curves are still saved.',flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--out',required=True);p.add_argument('--input',default='/kaggle/input');p.add_argument('--budget',type=int,default=2000000);p.add_argument('--eval-n',type=int,default=50);p.add_argument('--screen-n',type=int,default=10);p.add_argument('--checkpoint-interval',type=int,default=500000);p.add_argument('--smoke',action='store_true');p.add_argument('--max-new-runs',type=int,default=8);p.add_argument('--session-hours',type=float,default=8.5);a=p.parse_args()
    assert a.budget>0 and a.eval_n>0 and a.max_new_runs>0 and a.session_hours>0 and a.screen_n>0 and a.checkpoint_interval>0
    torch.set_num_threads(1);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    protocol=make_protocol(8192 if a.smoke else a.budget,3 if a.smoke else a.eval_n,a.smoke,2 if a.smoke else a.screen_n,4096 if a.smoke else a.checkpoint_interval);identity=pid(protocol)
    if (out/'protocol.json').exists() and pid(json.loads((out/'protocol.json').read_text()))!=identity:raise RuntimeError('Existing output has a different protocol; use a fresh output directory.')
    dump(out/'protocol.json',protocol);dump(out/'reward_candidate.json',dict(reward=REWARD,scope=list(LEVELS),frozen=False,protocol_id=identity))
    src=out/'source';src.mkdir(exist_ok=True)
    for pth in HERE.glob('*.py'):shutil.copy2(pth,src/pth.name)
    start=time.monotonic();durations=[];new=0
    try:
        import_prior(Path(a.input),out,protocol,identity);results,missing=summarize(out,protocol,identity)
        setup_repo(a.repo);gate(a.repo,out);archive(out)
        for l in missing:
            elapsed=time.monotonic()-start;estimate=max(durations) if durations else 0
            if new>=a.max_new_runs or elapsed>=a.session_hours*3600 or (new and elapsed+1.25*estimate>a.session_hours*3600):
                print('SESSION GUARD: attach this output in a new session to continue',flush=True);break
            folder=out/run_name(l)
            if folder.exists():shutil.rmtree(folder) # only incomplete local run, input remains read-only
            print(f'RUN LEVEL {l}/8 | variant H1N | repeat 2 | budget {protocol["budget"]:,} native ticks',flush=True)
            run_start=time.monotonic();r=train(folder,l,0,protocol['budget'],protocol['eval_n'],'H1N',2,a.smoke,None,protocol['screen_n'],protocol['checkpoint_interval'])
            r.update(protocol_id=identity,wall_seconds_total=time.monotonic()-run_start);cfg=json.loads((folder/'config.json').read_text());cfg['protocol_id']=identity;dump(folder/'config.json',cfg);dump(folder/'result.json',r)
            assert validate(folder,protocol,identity,l),f'Invalid run {l}'
            durations.append(r['wall_seconds_total']);new+=1;summarize(out,protocol,identity)
        results,missing=summarize(out,protocol,identity);print('FINISHED',len(results),'/',len(LEVELS),'remaining',missing,flush=True)
    except Exception:
        dump(out/'status.json',dict(status='FAILED',traceback=traceback.format_exc(),protocol_id=identity,reward_frozen=False));archive(out);raise
if __name__=='__main__':main()
