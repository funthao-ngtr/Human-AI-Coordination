"""Run explicitly after formal training and final self-play evaluation."""
import argparse
from pathlib import Path
import torch

from training.common.contract import ROOT, hash_obj, read_json, sha_file, write_json
from .evaluate import evaluate, save_csv
from .formal import read_formal, require
from .relay import HOLD_TICKS, WEIGHTS
from .train import train


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['check', 'run'])
    p.add_argument('--formal', type=Path, required=True, help='One L05 PPO-SP seed folder or ZIP')
    p.add_argument('--out', type=Path, default=ROOT/'runs'/'supplementary_experiment')
    p.add_argument('--variant', choices=['rear','full','both'], default='both')
    p.add_argument('--resume', action='store_true')
    args = p.parse_args()
    torch.set_num_threads(1)
    cfg, summary, ref, baseline = read_formal(args.formal)
    seed = cfg['seed']
    ev = summary['results']['both']
    print('Verified formal self-play L05', seed, 'ticks', summary['training_ticks'],
          'evaluation', ev['episodes'], 'successes', ev['success'], flush=True)
    if args.command == 'check':
        return
    folder = (args.out/'L05'/f'seed_{seed}').resolve()
    require(args.formal.resolve() not in (folder, *folder.parents),
            'Use an output folder outside the formal input directory')
    source = {f.name: sha_file(f) for f in Path(__file__).parent.glob('*.py')}
    spec = dict(config=cfg, source=source, torch=str(torch.__version__),
                baseline=summary['checkpoint_sha256'], evaluation=ev, rows_sha256=hash_obj(ref),
                hold_ticks=HOLD_TICKS, weights=WEIGHTS)
    identity = hash_obj(spec)
    if folder.exists():
        require(args.resume and read_json(folder/'spec.json') == spec,
                'Existing output. Use --resume with identical inputs or a new --out.')
    else:
        folder.mkdir(parents=True)
        write_json(folder/'spec.json', spec)
    for name in ['baseline'] + (['rear','full'] if args.variant == 'both' else [args.variant]):
        dest = folder/name
        if not (dest/'metrics.json').exists():
            model = baseline if name == 'baseline' else train(cfg, name, dest, identity)
            evaluate(model, ev['seed_base'], ev['episodes'], dest, ref if name == 'baseline' else None)
        rows = []
        for variant in ('baseline', 'rear', 'full'):
            path = folder/variant/'metrics.json'
            if path.exists():
                rows.append(dict(seed=seed, variant=variant, **read_json(path)))
        save_csv(folder/'comparison.csv', rows)
        print(name, read_json(dest/'metrics.json'), flush=True)
    print(folder/'comparison.csv')


if __name__ == '__main__':
    main()
