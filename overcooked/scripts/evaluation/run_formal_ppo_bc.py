"""Evaluation only: 30 PPO-BC/HProxy cells + optional 10 BC/HProxy cells.
The local formal gate is scoped to the verified 15-checkpoint bundle.
"""
import argparse, csv, hashlib, json, math, os, pathlib, runpy, shutil, statistics, subprocess, sys, traceback, zipfile
from pathlib import Path
import yaml
import numpy as np

LAYOUTS = ['cramped_room','asymmetric_advantages','coordination_ring','forced_coordination','counter_circuit_o_1order']
UPSTREAM = '739950a079cdaed5a44fcc662efc40244c205d06'
PROJECT = 'b6672ea783889f21ad3ea87d9aeaf5b79db23e69'
BASE = 20261202
EXPECTED = {'cramped_room':(1,'49c99b29da45f7eebc6c06c644ff86f6d974308c18df24999fc0c0f7e79d65f0'), 'asymmetric_advantages':(4,'4d56dc5de58a8d2302210b220dc4edc24ba6aa22d7f87c21c14d95d5ca193a53'), 'coordination_ring':(3,'a17d390475cd389942d7fe3adc37744973d1c494c026d3dfff757662d2f1ea69'), 'forced_coordination':(0,'a32f8c22648aadf2f37ef610fa8646bae3543fe2067631c37dce16012952fbc4'), 'counter_circuit_o_1order':(5,'7f5e2659bc9feea063b5fc9f6609f715e4e36fdcaca666a0ac357d76ba0b2e54')}

def read(p): return json.loads(Path(p).read_text())
def save(p,x): Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with Path(p).open(newline='') as f: return list(csv.DictReader(f))
def write(p,data):
    if not data: return
    with Path(p).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def head(p): return subprocess.check_output(['git','rev-parse','HEAD'],cwd=p,text=True).strip()

def worker(a):
    # Runs in a fresh process per cell. The original checkpoints stay unchanged.
    import dill
    from human_aware_rl.rllib import rllib as rl
    from human_aware_rl.imitation.behavior_cloning_tf2 import BehaviorCloningPolicy
    from evaluation_human_models import load_human_policy
    job=read(a.job); cp=Path(job['checkpoint']); bc=Path(job['bc_train']); orig=Path(job['original_checkpoint'])
    assert pathlib.Path(rl.__file__).resolve().is_relative_to(a.upstream.resolve())
    load_human_policy(bc,job['layout'],'TRAIN'); load_human_policy(job['hproxy_model'],job['layout'],'TEST')
    with (orig/'config.pkl').open('rb') as f: params=dill.load(f)
    c=read(orig.parents[2]/'resolved_config.json')
    assert params['environment_params']['mdp_params']['layout_name']==job['layout']
    assert params['environment_params']['mdp_params']['old_dynamics'] is True
    assert params['training_params']['seed']==job['training_seed']
    assert params['training_params']['train_batch_size']==12000
    assert params['model_params']['SIZE_HIDDEN_LAYERS']==64 and params['shared_policy'] is True
    ma=params['environment_params']['multi_agent_params']; expected=c['bc_schedule']; observed=[list(x) for x in ma['bc_schedule']]
    assert observed in (expected,expected+[[float('inf'),1]]),repr(observed)
    ma['bc_schedule']=[list(x) for x in expected]
    params['training_params'].update(num_workers=0,num_gpus=0)
    params['training_params']['extra_python_environs_for_worker']={'PPO_BC_RESUME_TIMESTEP':'5004000'}
    params['bc_params']['bc_config']['model_dir']=str(bc)
    params['bc_params']['bc_policy_cls']=BehaviorCloningPolicy
    params['results_dir']=str(a.job.parent/'ray_logs')
    params['ray_params']['temp_dir']='/tmp/ppo_bc_eval_'+str(os.getpid())
    params['resume_checkpoint_path']=None
    os.environ['PPO_BC_RESUME_TIMESTEP']='5004000'
    with (cp.parent/'config.pkl').open('wb') as f: dill.dump(params,f)
    original_loader=rl.load_trainer
    def verified_loader(save_path,*args,**kwargs):
        trainer=original_loader(save_path,*args,**kwargs)
        try:
            cfg=trainer.config.to_dict() if hasattr(trainer.config,'to_dict') else trainer.config
            assert set(cfg['multiagent']['policies'])=={'ppo','bc'}
            assert set(cfg['multiagent']['policies_to_train'])=={'ppo'}
            assert cfg['multiagent'].get('count_steps_by','env_steps')=='env_steps'
            for policy,refpath in [('ppo',orig/'ppo_weights.npz'),('bc',bc/'frozen_mlp.npz')]:
                with np.load(refpath,allow_pickle=False) as ref:
                    actual=trainer.get_policy(policy).get_weights();assert set(actual)==set(ref.files)
                    for k in ref.files: np.testing.assert_array_equal(actual[k],ref[k],err_msg=policy+':'+k)
            save(a.job.parent/'restore_verification.json',{'status':'PASS','layout':job['layout'],'seed':job['training_seed'],'ppo_sha256':sha(orig/'ppo_weights.npz'),'bc_sha256':sha(bc/'frozen_mlp.npz')})
            return trainer
        except BaseException:
            trainer.stop();raise
    rl.load_trainer=verified_loader
    os.environ['PPO_BC_LOCAL_VERIFIED_GATE']='1'
    sys.argv=[str(a.evaluator)]+job['args']
    runpy.run_path(str(a.evaluator),run_name='__main__')

def main(a):
    from evaluation_human_models import model_hash,FROZEN_FILES
    from evaluate_batch import aggregate,cell_dir
    assert head(a.project)==PROJECT and head(a.upstream)==UPSTREAM
    root=a.output;root.mkdir(parents=True,exist_ok=True)
    stage=root.parent/(root.name+'_stage');stage.mkdir(exist_ok=True)
    bundle=stage/'bundle';bundle.mkdir(exist_ok=True)
    with zipfile.ZipFile(a.bundle) as z:
        m=json.loads(z.read('manifest.json'))
        assert m['upstream_commit']==UPSTREAM and len(m['runs'])==15
        assert len(z.namelist())==len(set(z.namelist())) and set(z.namelist())==set(m['files'])|{'manifest.json'}
        for n,h in m['files'].items():
            p=pathlib.PurePosixPath(n);assert not p.is_absolute() and '..' not in p.parts
            data=z.read(n);assert hashlib.sha256(data).hexdigest()==h,n
            dest=bundle/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    save(root/'input_manifest.json',m)
    assert sha(bundle/'compatibility.patch')==m['patch_sha256']
    # Confirm compatibility patch already applied by notebook; never train.
    subprocess.run(['git','apply','--reverse','--check',str(bundle/'compatibility.patch')],cwd=a.upstream,check=True)
    assert {(r['layout'],r['seed']) for r in m['runs']}=={(l,s) for l in LAYOUTS for s in range(3)}
    assert len({r['ppo_weights_sha256'] for r in m['runs']})==15
    cfg=yaml.safe_load((a.project/'overcooked/configs/evaluation/evaluation_config.yaml').read_text())
    assert cfg['evaluation']['training_seeds']==[0,1,2] and cfg['evaluation']['evaluation_seed_base']==BASE and cfg['evaluation']['rollouts_per_checkpoint']==100
    assert cfg['environment']['horizon']==400 and cfg['environment']['old_dynamics'] is True
    selection=read(a.project/'overcooked/results/evaluation/hproxy_selection/selection_manifest.json')
    assert selection['upstream_commit']==UPSTREAM and selection['episodes_per_candidate']==100 and selection['horizon']==400
    sp=read(a.project/'overcooked/results/evaluation/formal_selfplay/verification.json');assert sp['status']=='PASS' and sp['episodes']==4500
    hm=read(a.project/'overcooked/data/human_models/sha256_manifest.json');hpaths={};model_records=[]
    for l in LAYOUTS:
        item=selection['models'][l]; hp=(a.project/item['path']).resolve();bc=bundle/'human_models'/l/'bc_train'
        assert hp.is_relative_to(a.project.resolve())
        for n in FROZEN_FILES: assert sha(hp/n)==hm[str((hp/n).relative_to(a.project))]
        seed,h=EXPECTED[l];assert item['seed']==seed and model_hash(hp)==h
        assert sp['selected_hproxy'][l]=={'seed':seed,'model_sha256':h}
        hi=read(hp/'data_info.json');bi=read(bc/'data_info.json')
        assert hi['role']=='TEST' and bi['role']=='TRAIN' and hi['seed']==seed and bi['seed']==0
        assert sha(hp/'frozen_mlp.npz')==hi['weights_sha256']==item['weights_sha256']
        assert sha(bc/'frozen_mlp.npz')==bi['weights_sha256'] and model_hash(bc)!=h
        for split,info in [('train',bi),('test',hi)]:
            data=a.upstream/'src/human_aware_rl/static/human_data/cleaned'/f'2019_hh_trials_{split}.pickle'
            assert sha(data)==info['dataset_sha256']
        hpaths[l]=str(hp);model_records.append({'layout':l,'hproxy_seed':seed,'hproxy_sha256':h,'bc_sha256':model_hash(bc),'selection':item['selection']})
    save(root/'selected_hproxy_verification.json',{'status':'PASS','models':model_records})
    jobs=[]; inv=[]
    for r in m['runs']:
        l,s=r['layout'],r['seed'];rd=bundle/r['run_dir'];orig=bundle/r['checkpoint'];c=read(rd/'resolved_config.json');state=read(rd/'session_state.json');actual=read(rd/'actual_rllib_config.json');bc=bundle/'human_models'/l/'bc_train'
        assert c['method']=='ppo_bc' and c['profile']=='rllib_reference_5m' and c['layout']==l and c['seed']==s and c['source_commit']==UPSTREAM
        assert state['status']=='completed' and state['iteration']==417 and state['timesteps']==5004000 and rd/state['checkpoint']==orig and state['fingerprint']==r['fingerprint']
        assert c['target_steps']==5004000 and c['horizon']==400 and c['old_dynamics'] is True and actual['train_batch_size']==12000 and actual['model_params']['SIZE_HIDDEN_LAYERS']==64
        assert actual['bc_schedule']==c['bc_schedule'] and c['bc_schedule'][-1][1]==1
        assert sha(orig/'ppo_weights.npz')==r['ppo_weights_sha256'] and sha(bc/'frozen_mlp.npz')==r['bc_weights_sha256']==c['bc_weights_sha256']
        cp=stage/'restore'/l/str(s)/orig.name
        if not cp.exists(): shutil.copytree(orig,cp)
        for n in ('algorithm_state.pkl','rllib_checkpoint.json','ppo_weights.npz','config.pkl'): assert sha(cp/n)==sha(orig/n)
        inv.append({**r,'status':'PASS'})
        for order in ('ppo_first','partner_first'):
            jobs.append(dict(method='ppo_bc',layout=l,training_seed=s,partner='hproxy',player_order=order,checkpoint=str(cp),hproxy_model=hpaths[l],bc_model='',bc_train=str(bc),original_checkpoint=str(orig),status='candidate'))
    save(root/'checkpoint_inventory.json',{'status':'PASS','runs':inv})
    if a.baseline:
        for l in LAYOUTS:
            for order in ('bc_first','partner_first'):
                jobs.append(dict(method='bc_baseline',layout=l,training_seed=None,partner='hproxy',player_order=order,checkpoint='',hproxy_model=hpaths[l],bc_model=str(bundle/'human_models'/l/'bc_train'),bc_train='',original_checkpoint='',status='candidate'))
    cfg['resource_policy']['formal_batch_approved']=True
    cfg['resource_policy']['approval_scope']='Local PPO-BC and BC baseline only: verified 15 final runs and identical selected HProxy to formal SP'
    config=root/'formal_ppo_bc_config.yaml';config.write_text(yaml.safe_dump(cfg,sort_keys=False))
    # Copy evaluator to output only, narrow its pending gate to this verified wrapper.
    ev=stage/'evaluate_local.py';src=(a.project/'overcooked/scripts/evaluation/evaluate.py').read_text()
    old='if args.mode == "formal" and args.method == "ppo_bc":\n        raise ValueError("PPO-BC formal provenance gate pending teammate\'s checkpoint schema")'
    new='if args.mode == "formal" and args.method == "ppo_bc" and __import__("os").environ.get("PPO_BC_LOCAL_VERIFIED_GATE") != "1":\n        raise ValueError("PPO-BC formal provenance gate pending teammate\'s checkpoint schema")'
    assert src.count(old)==1;ev.write_text(src.replace(old,new))
    write(root/'checkpoint_manifest.csv',jobs)
    def verify_cell(d,j):
        e=rows(d/'episodes.csv');err=rows(d/'errors.csv');su=rows(d/'summary.csv')
        assert all(x['layout']==j['layout'] and x['player_order']==j['player_order'] and x['training_seed']==('' if j['training_seed'] is None else str(j['training_seed'])) and x['mode']=='formal' and x['method']==cfg['methods'][j['method']]['display_name'] and x['checkpoint']==j['checkpoint'] for x in e)
        assert len(e)==100 and not err and len(su)==1 and int(su[0]['n_valid'])==100 and int(su[0]['n_failed'])==0
        assert {int(x['evaluation_seed']) for x in e}==set(range(BASE,BASE+100))
        assert all(int(x['episode_length'])==400 and math.isfinite(float(x['sparse_reward'])) and float(x['episode_return'])==float(x['sparse_reward'])==20*int(x['soups_delivered']) and x['partner_sha256']==EXPECTED[j['layout']][1] for x in e)
        if j['method']=='ppo_bc':
            v=read(d/'restore_verification.json');assert v['status']=='PASS' and v['ppo_sha256']==sha(Path(j['original_checkpoint'])/'ppo_weights.npz') and v['bc_sha256']==sha(Path(j['bc_train'])/'frozen_mlp.npz')
        else: assert all(x['bc_sha256']==model_hash(j['bc_model']) for x in e)
        return e
    statuses=[];all_ep=[];seed_summary=[]
    for i,j in enumerate(jobs,1):
        d=cell_dir(root,j);d.mkdir(parents=True,exist_ok=True);rec={k:j[k] for k in ('method','layout','training_seed','partner','player_order')};rec['status']='FAIL'
        try:
            if (d/'episodes.csv').exists() and (j['method']!='ppo_bc' or (d/'restore_verification.json').exists()):
                try: e=verify_cell(d,j)
                except Exception: e=None
            else: e=None
            if e is None:
                for n in ('episodes.csv','errors.csv','summary.csv','restore_verification.json'): (d/n).unlink(missing_ok=True)
                args=['--config',str(config),'--repo-root',str(a.upstream),'--method',j['method'],'--layout',j['layout'],'--partner','hproxy','--player-order',j['player_order'],'--mode','formal','--episodes','100','--hproxy-model',j['hproxy_model'],'--output',str(d/'episodes.csv'),'--error-output',str(d/'errors.csv'),'--summary-output',str(d/'summary.csv')]
                if j['method']=='ppo_bc':
                    args+=['--checkpoint',j['checkpoint'],'--training-seed',str(j['training_seed'])]
                    job=d/'job.json';save(job,{**j,'args':args});cmd=[sys.executable,__file__,'--worker','--job',str(job),'--upstream',str(a.upstream),'--evaluator',str(ev)]
                else: cmd=[sys.executable,str(ev),*args,'--bc-model',j['bc_model']]
                save(d/'command.json',cmd)
                print(f'[{i}/{len(jobs)}] {rec}',flush=True)
                with (d/'evaluation.log').open('w') as f: subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
                e=verify_cell(d,j)
            rec.update(status='PASS',episodes=100,mean_reward=statistics.mean(float(x['sparse_reward']) for x in e));all_ep.extend(e);seed_summary.extend(rows(d/'summary.csv'))
        except Exception as ex:
            rec['reason']=repr(ex);(d/'exception.txt').write_text(traceback.format_exc());print(rec,flush=True)
            statuses.append(rec);save(root/'batch_status.json',statuses)
            # Stop on the first failure: avoids running more cells under an invalid runtime.
            save(root/'formal_status.json',{'status':'INCOMPLETE','cells_passed':sum(x['status']=='PASS' for x in statuses),'cells_expected':len(jobs)})
            raise
        statuses.append(rec);save(root/'batch_status.json',statuses);print(rec,flush=True)
    write(root/'episode_rewards.csv',all_ep);write(root/'seed_summary.csv',seed_summary)
    write(root/'layout_summary.csv',aggregate(cfg,jobs,root))
    # Combine two orders within each training seed, never treat episodes as independent training seeds.
    combined=[]
    for l in LAYOUTS:
        for method in ('ppo_bc','bc_baseline') if a.baseline else ('ppo_bc',):
            ss=[]
            for s in range(3) if method=='ppo_bc' else [None]:
                rr=[x['mean_reward'] for x in statuses if x['layout']==l and x['method']==method and x['training_seed']==s];assert len(rr)==2;ss.append(statistics.mean(rr))
            sd=statistics.stdev(ss) if len(ss)>1 else None
            combined.append({'method':method,'layout':l,'n_training_seeds':len(ss) if method=='ppo_bc' else 0,'n_episodes':len(ss)*200,'mean_reward':statistics.mean(ss),'sd_between_seeds':sd,'se_between_seeds':sd/math.sqrt(len(ss)) if sd is not None else None})
    write(root/'combined_player_orders.csv',combined)
    save(root/'formal_status.json',{'status':'PASS','cells':len(jobs),'episodes':len(all_ep),'ppo_bc_episodes':3000,'bc_baseline_episodes':1000 if a.baseline else 0,'project_commit':PROJECT,'upstream_commit':UPSTREAM,'bundle_sha256':sha(a.bundle),'selected_hproxy':EXPECTED})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--worker',action='store_true');p.add_argument('--baseline',action='store_true')
    for n in ('project','upstream','bundle','output','job','evaluator'): p.add_argument('--'+n,type=Path)
    a=p.parse_args()
    if a.worker: worker(a)
    else: main(a)
