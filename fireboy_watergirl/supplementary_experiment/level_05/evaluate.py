"""Stochastic self-play with unmodified H1N rewards and tick-level diagnostics."""
import csv
from pathlib import Path

import torch

from training.common.models import sample
from training.common.rollout import stack
from training.common.contract import write_json
from .relay import RelayEnv, ROLES
from .formal import require


def save_csv(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def metrics(rows):
    n = len(rows)
    count = lambda k: sum(r[k] is not None for r in rows)
    first, both = count('first'), count('both')
    success = sum(r['outcome'] == 'success' for r in rows)
    return dict(episodes=n, first=first, takeover=count('takeover'), both=both,
                return_supported=count('return_pass'), success=success,
                first_passage_rate=first/n, both_passage_rate=both/n,
                second_given_first=both/first if first else None,
                success_rate=success/n, mean_h1n_return=sum(r['raw_return'] for r in rows)/n)


@torch.inference_mode()
def evaluate(model, seed, n, folder, reference=None):
    model.eval()
    env = RelayEnv(variant='baseline')
    rng = torch.Generator().manual_seed(seed)
    rows = []
    try:
        for i in range(n):
            obs, _ = env.reset(seed=seed+i)
            total = 0.
            while not env.done:
                logits, _ = model(torch.from_numpy(stack(obs)))
                a = sample(logits, 'stochastic', rng).numpy()
                obs, _, _, _, info = env.step(a)
                total += info['raw_reward']
            relay = env.relay
            row = dict(episode=i, seed=seed+i, outcome=info['termination_reason'],
                       ticks=info['physics_ticks'], raw_return=total,
                       first_role=ROLES[relay.first] if relay.first is not None else None)
            for key in ('front','first','first_pass','rear','takeover','both','return_pass'):
                row[key] = relay.events.get(key)
            if reference is not None:
                ref = reference[i]
                require(all(ref[k] == row[k] for k in ('episode','seed','outcome','ticks'))
                        and abs(total - ref['raw_return']) < 1e-6,
                        f'Baseline replay differs at episode {i}. Check source and Torch version.')
            rows.append(row)
    finally:
        env.close()
    save_csv(folder/'episodes.csv', rows)
    result = metrics(rows)
    write_json(folder/'metrics.json', result)
    return result
