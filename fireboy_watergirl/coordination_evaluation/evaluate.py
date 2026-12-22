"""Run from fireboy_watergirl with python coordination_evaluation/evaluate.py --help."""
import argparse
import gzip
import json
import os
import platform
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
import gymnasium, numpy as np, pygame, torch, yaml
from environment.transfer_env import TransferEnv
from training.common.checkpoint import load, state_digest, load_ppo
from training.common.contract import (ROOT, ROLES, INTERFACE, read_json, write_json, sha_file,
                                      hash_obj, interface_recipe_sha, load_config)
from training.common.models import ActorCritic, HumanPolicy, sample
from training.common.rollout import stack
from training.common.runner import provenance
from metrics_calculator import episode, export, audit, require


class Recorder(TransferEnv):
    """Tap the native transition before repeat can hide a first-tick event."""
    def reset(self, **kw):
        self.records = []
        return super().reset(**kw)

    def _tick(self, action):
        r, t, q, info = super()._tick(action)
        s = info['true_state']
        players = [s['players'][k] for k in ROLES]
        self.records.append(dict(
            tick=s['step'], decision=(s['step']+1)//2, a=[int(x) for x in action],
            xy=[p['rect'][:2] for p in players], goals=[bool(p['at_goal']) for p in players],
            active=[o['id'] for o in s['buttons']+s['levers'] if o['active']],
            doors={o['id']:o['open_fraction'] for o in s['doors']},
            lifts={o['id']:o['rect'][1] for o in s['elevators']},
            events=[[v.kind, v.id, list(v.actors)] for v in self.native.tracker.events],
            dead=s['dead_agents'], r=r, reason=info['termination_reason'], terminated=t, truncated=q))
        return r, t, q, info


def replay(row, expected):
    env = Recorder(row['level'])
    try:
        env.reset(seed=row['eval_seed'])
        for t in expected[::2]:
            env.step(np.asarray(t['a'], dtype=np.int64))
        require(env.done and env.records == expected, 'native replay mismatch '+row['trace'])
    finally:
        env.close()


def check_config(levels, pairs, seeds, profile):
    require(interface_recipe_sha() == pairs['interface_sha256'] ==
            'd25ff3a6617ba42e1c59adab3f09821c0a2478a9e1c5595c8e8547d4f91f51f8', 'wrong H1N recipe')
    recipe = read_json(ROOT/'configs/method_transfer/h1n_locked.json')
    fields = 'version engine engine_commit profile variant observation action horizon repeat gamma_tick lambda_tick reward'
    weights = recipe['reward']['potential_weights']
    require(weights == dict(goal=6, setup=4, mechanism=5), 'reward coefficients')
    weights.update({k:float(v) for k,v in weights.items()})
    require(hash_obj({k:recipe[k] for k in fields.split()}) == pairs['legacy_interface_sha256'],
            'historical recipe differs beyond numeric representation')
    require(levels['stall_ticks'] == 300 and levels['train']==list(range(1,9)) and levels['holdout']==[9,10],
            'level protocol')
    require((levels['interface'], levels['repeat'], levels['horizon_ticks'], levels['lives'],
             levels['start'], levels['physics_hz']) == (INTERFACE,2,3600,1,'full_spawn',60), 'environment')
    require(seeds['mode']=='stochastic' and seeds['rng']=='reset_per_episode', 'sampling')
    for k in ('levels','pairs','train_seeds'):
        v = seeds[profile][k]
        require(v and len(set(v))==len(v), 'empty or duplicate '+k)
    s = seeds[profile]
    require(set(s['train_seeds']) <= {0,1,2} and set(s['levels']) <= set(range(1,9)), 'scope')
    require(type(s['episodes']) is int and s['episodes']>0, 'episodes')
    if profile == 'formal':
        require((s['episodes'],s['eval_base'],s['budget_ticks'])==(100,810000,5000000), 'formal protocol')
        require(set(s['pairs']) >= {'sp_hp','pbc_hp'}, 'both primary pairings required')
    else:
        require(900000 <= s['eval_base'] and s['eval_base']+s['episodes'] <= 1000000, 'smoke seeds')
    for level in s['levels']:
        l = levels['levels'][level]
        path = ROOT/f'game/levels/level_{level:02}.json'
        data = read_json(path)
        targets = ['door:'+x['id'] for x in data['doors']]+['lift:'+x['id'] for x in data['elevators']]
        require(level in levels['train'] and level not in levels['holdout'] and
                sha_file(path)==l['sha256'] and data['spawns']==l['spawns'] and l['targets']==targets, 'level mismatch')
    allowed = dict(sp_hp=('self_play','hproxy'),pbc_hp=('ppo_bc','hproxy'),
                   sp_sp=('self_play','self_play'),pbc_bc=('ppo_bc','bc'),hp_hp=('hproxy','hproxy'))
    for name in s['pairs']:
        p = pairs['pairings'][name]
        require((p['first'],p['second'])==allowed[name], 'pair identity')
        roles = p['first_roles']
        legal = {'both'} if p['first']==p['second'] else {'fire','water'}
        require(roles and len(set(roles))==len(roles) and set(roles)<=legal, 'role list')
        if profile=='formal':
            require(set(roles)==legal, 'formal requires both roles')
    return s


def matrix(cfg, spec):
    for level in spec['levels']:
        for name in spec['pairs']:
            p = cfg['pairings'][name]
            for seed in ([None] if name=='hp_hp' else spec['train_seeds']):
                for role in p['first_roles']:
                    a,b = p['first'],p['second']
                    yield dict(level=level,pair=name,train_seed=seed,role=role,
                               fire=b if role=='water' else a,water=a if role=='water' else b)


def human_model(path, kind, level, cfg):
    ref = cfg['human'][level][kind]
    digest = sha_file(path)
    require(digest == ref['file_sha256'], f'wrong selected {kind} file {path}')
    d = load(path)
    require(d['kind']=='human_policy' and d['purpose']==kind and d['level']==level and
            d['seed']==ref['seed'] and d['dataset_sha256']==cfg['dataset_sha256'] and
            not d.get('fixture') and d['selected_checkpoint'] and d['validated_checkpoint'] and
            d['architecture']=='mlp_64_64_relu' and d['interface']==INTERFACE and
            d['obs_dim']==664 and d['actions']==6 and d['interface_sha256']==cfg['legacy_interface_sha256'],
            'human metadata')
    m = HumanPolicy()
    m.load_state_dict(d['model'],strict=True)
    require(state_digest(m)==ref['weight_sha256']==d['weight_sha256'], 'human weights')
    return m, dict(file_sha256=digest, weight_sha256=state_digest(m), selected_seed=d['seed'],
                   interface_sha256=d['interface_sha256'], dataset_sha256=d['dataset_sha256'])


# BC100 was trained with the float serialization of the three H1N potential
# weights verified in check_config. Pin the full source tree for this variant.
BC100_SOURCE = "eebdb0e362653a20cb06a9901406e17d4d5f511446ceaaa1f7dc35c0e4cf58f9"


def ppo_model(path, kind, level, seed, cfg, formal):
    digest = sha_file(path)
    if formal:
        expected = load_config('formal', kind, level, seed)
        source = cfg['formal_source_sha256']
        if kind == 'ppo_bc':
            d = load(path)
            require(d['kind'] == 'ppo', 'wrong checkpoint type')
            if d['provenance']['source_sha256'] == BC100_SOURCE:
                expected['interface_sha256'] = cfg['legacy_interface_sha256']
                source = BC100_SOURCE
            m = ActorCritic()
            m.load_state_dict(d['model'], strict=True)
            m.eval()
        else:
            m,d = load_ppo(path)
        require(path.name=='final.pt' and d['config']==expected, 'formal config')
        pv = d['provenance']
        require(pv['commit']==cfg['formal_commit'] and
                pv['source_sha256']==source==hash_obj(pv['files']), 'training source')
        require(d['run_id']==hash_obj(dict(config=d['config'],partner=d['partner'],
                source_sha=pv['source_sha256'],torch=pv['torch'],numpy=pv['numpy'])), 'run identity')
        folder = path.parent.parent
        status = read_json(folder/'status.json')
        require(status['status']=='COMPLETE_REVIEW_REQUIRED' and status['run_id']==d['run_id'] and
                status['ticks']==d['collector']['ticks'] and status['model_sha256']==d['model_sha256'] and
                status['partner']==d['partner'], 'incomplete run')
        logs = [json.loads(x) for x in (folder/'logs/updates.jsonl').read_text().splitlines()]
        require(len(logs)==status['updates']==d['updates'] and logs[-1]['ticks']==status['ticks']
                and logs[-2]['ticks']<5000000<=status['ticks'], 'not first complete budget')
        require(all(u['update']==j and u['ppo_samples']+u['bc_samples']==2*u['decisions']
                    and (u['bc_frozen'] is True if kind=='ppo_bc' else u['bc_samples']==0)
                    for j,u in enumerate(logs,1)), 'sample ledger / BC freeze')
    else:
        require(digest==cfg['smoke'][kind]['sha256'], 'unregistered historical checkpoint')
        d = load(path)
        c = d['config']
        require(d['kind']=='ppo' and c['interface']==INTERFACE and
                c['interface_sha256']==cfg['legacy_interface_sha256'] and
                c['profile']==('pilot' if kind=='ppo_bc' else 'smoke') and
                (c['method'],c['level'],c['seed'],c['repeat'],c['horizon'])==(kind,level,seed,2,3600),
                'historical scope')
        m = ActorCritic()
        m.load_state_dict(d['model'],strict=True)
    require(state_digest(m)==d['model_sha256'] and d['collector']['ticks']>=d['config']['budget'], 'PPO integrity')
    b = d['partner']
    if kind=='ppo_bc':
        bc = cfg['human'][level]['bc']
        require(b and b['purpose']=='bc' and not b['fixture'] and b['level']==level and
                b['weight_sha256']==bc['weight_sha256'] and b['file_sha256'] in
                (bc['file_sha256'],bc['compatible_file_sha256']) and b['selected_seed']==bc['seed']
                and b['dataset_sha256']==cfg['dataset_sha256'] and d['collector']['bc_samples']>0, 'BC mismatch')
    else:
        require(b is None and d['collector']['bc_samples']==0, 'SP partner')
    return m,dict(file_sha256=digest,weight_sha256=state_digest(m),config=d['config'],
                  ticks=d['collector']['ticks'],run_id=d['run_id'],partner=b,
                  commit=d['provenance']['commit'],source_sha256=d['provenance']['source_sha256'])


def load_all(cells, root, cfg, formal):
    models, ids = {}, {}
    for c in cells:
        for role in ROLES:
            kind, level, seed = c[role], c['level'], c['train_seed']
            human = kind in ('hproxy','bc')
            key = f'L{level:02}/{kind}' + ('' if human else f'/s{seed}')
            c[role+'_id'] = key
            if key in models:
                continue
            pat = cfg['paths']['human'] if human else (cfg['paths']['formal'] if formal else cfg['smoke'][kind]['path'])
            path = root/pat.format(method=kind,kind=kind,level=level,seed=seed)
            if formal and not human and not path.is_file():
                # Notebook ZIPs may each have their own enclosing folder.
                candidates = sorted(root.glob('*/'+path.relative_to(root).as_posix()))
                require(len(candidates)<=1, f'Ambiguous run for {key}')
                if candidates:
                    path = candidates[0]
            if not path.is_file():
                raise FileNotFoundError(f'Missing {key}: {path}')
            m, data = human_model(path,kind,level,cfg) if human else ppo_model(path,kind,level,seed,cfg,formal)
            models[key] = m.eval().requires_grad_(False)
            ids[key] = dict(path=str(path.relative_to(root)), **data)
    return models,ids


@torch.inference_mode()
def play(env, c, seed, models, lv):
    obs, info = env.reset(seed=seed)
    level = lv['levels'][c['level']]
    require(all(info['true_state']['players'][k]['rect'][:2]==level['spawns'][k] for k in ROLES), 'spawn')
    rng = torch.Generator(device='cpu').manual_seed(seed)
    raw = discounted = 0.
    n = 0
    while not env.done:
        x = torch.from_numpy(stack(obs))
        logits = []
        for j, role in enumerate(ROLES):
            net = models[c[role+'_id']]
            z = net(x[j:j+1])
            logits.append((z[0] if isinstance(net,ActorCritic) else z)[0])
        action = sample(torch.stack(logits),'stochastic',rng).numpy()
        obs,r,t,q,info = env.step(action)
        raw += info['raw_reward']
        discounted += .995**n*r
        n += info['duration']
        require(n==info['physics_ticks']==len(env.records), 'clock mismatch')
    row = episode(env.records,level['targets'],lv['stall_ticks'])
    require(row['outcome']==info['termination_reason'] and
            abs(row['raw_return']-raw)<1e-7 and abs(row['discounted_return']-discounted)<1e-7, 'return mismatch')
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile',choices=['smoke','human_smoke','formal'],default='smoke')
    parser.add_argument('--config',type=Path,default=HERE)
    parser.add_argument('--root',type=Path,default=ROOT/'runs')
    parser.add_argument('--out',type=Path)
    parser.add_argument('--plan',action='store_true',help='count jobs without checkpoints')
    parser.add_argument('--check',action='store_true',help='validate all inputs without rollouts')
    parser.add_argument('--replay',type=Path,help='replay an existing run without checkpoints')
    a = parser.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    if a.replay:
        require(provenance()['source_sha256']==read_json(a.replay/'manifest.json')['source']['source_sha256'],
                'source differs from recorded run')
        audit(a.replay,replay)
        return
    def config(key):
        return yaml.safe_load((a.config/f'evaluation_{key}.yaml').read_text(encoding='utf-8'))
    lv,cfg,ss = map(config,('levels','pairings','seeds'))
    spec = check_config(lv,cfg,ss,a.profile)
    formal = a.profile=='formal'
    cells = list(matrix(cfg,spec))
    seeds = list(range(spec['eval_base'],spec['eval_base']+spec['episodes']))
    print(a.profile,len(cells),'cells,',len(cells)*len(seeds),'episodes')
    if a.plan:
        return
    prov = provenance()
    require(prov['source_sha256']==cfg['formal_source_sha256'],
            'Use clean f49d816 with LF line endings; keep coordination_evaluation and output outside training, evaluation and configs')
    models,ids = load_all(cells,a.root,cfg,formal)
    print('Verified',len(ids),'models')
    if a.check:
        return
    if not a.out:
        parser.error('--out required for new evaluation')
    a.out.mkdir(parents=True,exist_ok=False)
    meta = dict(schema='fwg-eval-v1',profile=a.profile,levels=lv,pairings=cfg,seeds=ss,cells=cells,
                eval_seeds=seeds,models=ids,source=prov,python=platform.python_version(),
                gymnasium=gymnasium.__version__,pygame=pygame.version.ver,yaml=yaml.__version__,
                evaluator={f:sha_file(HERE/f) for f in ('evaluate.py','metrics_calculator.py')})
    write_json(a.out/'manifest.json',meta)
    rows = []
    with (a.out/'episodes.jsonl').open('x',encoding='utf-8') as log:
        for i,c in enumerate(cells):
            env = Recorder(c['level'])
            try:
                for seed in seeds:
                    trace = f"traces/L{c['level']:02}/{c['pair']}/s{c['train_seed']}_{c['role']}/{seed}.jsonl.gz"
                    row = dict(c,eval_seed=seed,trace=trace,**play(env,c,seed,models,lv))
                    path = a.out/trace
                    path.parent.mkdir(exist_ok=True,parents=True)
                    with gzip.open(path,'wt',compresslevel=3,encoding='utf-8') as f:
                        for tick in env.records:
                            f.write(json.dumps(tick,allow_nan=False,separators=(',',':'))+'\n')
                    log.write(json.dumps(row,allow_nan=False)+'\n')
                    rows.append(row)
                log.flush()
                print(i+1,c['pair'],c['role'],c['level'],c['train_seed'],flush=True)
            finally:
                env.close()
    require(all(state_digest(m)==ids[k]['weight_sha256'] for k,m in models.items()),'weights changed')
    require(len(rows)==len(cells)*len(seeds),'incomplete run')
    export(a.out,rows,formal)
    write_json(a.out/'COMPLETE.json',dict(episodes=len(rows),frozen=True,
               sha256={f.name:sha_file(f) for f in a.out.iterdir() if f.is_file()}))


if __name__=='__main__':
    main()
