"""Read an archived formal run without writing to its directory."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import zipfile

from training.common.checkpoint import load_ppo
from training.common.contract import ROOT, load_config, read_json, sha_file

EVAL = 'evaluation/final_self/'
REQUIRED = ('status.json', 'checkpoints/final.pt', EVAL+'summary.json', EVAL+'episodes_both.json')


@contextmanager
def inputs(source):
    source = Path(source)
    if source.is_dir():
        yield source
        return
    with TemporaryDirectory() as temp, zipfile.ZipFile(source) as z:
        roots = [s[:-len(EVAL+'summary.json')] for s in z.namelist()
                 if s.endswith(EVAL+'summary.json')]
        if len(roots) != 1:
            raise ValueError('Supply a ZIP containing one formal L05 seed or a single seed directory')
        for name in REQUIRED:
            dest = Path(temp) / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            with z.open(roots[0]+name) as src, dest.open('wb') as dst:
                shutil.copyfileobj(src, dst)
        yield Path(temp)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_formal(source):
    with inputs(source) as folder:
        status = read_json(folder/'status.json')
        summary = read_json(folder/EVAL/'summary.json')
        rows = read_json(folder/EVAL/'episodes_both.json')
        path = folder/'checkpoints/final.pt'
        require(sha_file(path) == summary['checkpoint_sha256'], 'Evaluation checkpoint mismatch')
        model, data = load_ppo(path)
    cfg = data['config']
    seed = cfg['seed']
    require(cfg == load_config('formal', 'self_play', 5, seed),
            'Expected matching Level 5 formal PPO-SP configuration and source version')
    require(status['status'] in ('COMPLETE_REVIEW_REQUIRED', 'COMPLETE')
            and data['run_id'] == status['run_id'] == summary['run_id']
            and status['model_sha256'] == data['model_sha256']
            and status['ticks'] == summary['training_ticks'] == data['collector']['ticks']
            and status['ticks'] >= cfg['budget'], 'Formal training incomplete or inconsistent')
    require(summary['pairing'] == 'self' and summary['train_seed'] == seed
            and summary['level'] == 5 and summary['profile'] == 'formal'
            and summary['method'] == 'self_play', 'Wrong evaluation')
    ev = summary['results']['both']
    require(ev['mode'] == 'stochastic' and ev['episodes'] == len(rows) == 100
            and all(r['seed'] == ev['seed_base'] + i and r['episode'] == i
                    and r['outcome'] in ('success', 'timeout', 'death') for i, r in enumerate(rows))
            and all(ev[k] == sum(r['outcome'] == k for r in rows)
                    for k in ('success','timeout','death')), 'Missing or inconsistent final evaluation')
    files = data['provenance']['files']
    runtime = ['game/levels/level_05.json', 'game/rewards/rewards.py', 'game/rewards/reward_config.yaml']
    for folder, modules in [
        ('training/common', 'checkpoint contract models rollout partners gae ppo'),
        ('game_engine', 'level player objects'),
        ('environment', 'actions env levels mechanics milestones observations rewards state transfer_env transfer_features transfer_reward'),
    ]:
        runtime.extend(f'{folder}/{m}.py' for m in modules.split())
    for name in runtime:
        require((ROOT/name).is_file() and sha_file(ROOT/name) == files.get(name),
                f'Source differs from baseline: {name}')
    return cfg, summary, rows, model
