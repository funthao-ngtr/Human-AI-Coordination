"""Normalize RLlib JSON lines without confusing sparse and shaped rewards."""
import csv
import json
from pathlib import Path

FIELDS = ('method','layout','seed','iteration','timesteps','elapsed_seconds','episode_reward_mean','policy_loss','value_loss','bc_loss','entropy','source')

def normalize(result, method, layout, seed, source=''):
    learner = result.get('info', {}).get('learner', {}).get('ppo', {})
    stats = learner.get('learner_stats', learner)
    return dict(zip(FIELDS, (method, layout, seed, result.get('training_iteration'), result.get('timesteps_total'), result.get('time_total_s'), result.get('episode_reward_mean'), stats.get('policy_loss'), stats.get('vf_loss'), stats.get('bc_loss'), stats.get('entropy'), source)))

def export(root, method, layout, seed):
    root = Path(root)
    rows = []
    for path in sorted(root.rglob('result.json')):
        for line in path.read_text().splitlines():
            if line.strip():
                rows.append(normalize(json.loads(line), method, layout, seed, str(path.relative_to(root))))
    if not rows:
        raise RuntimeError('No RLlib training results found')
    rows.sort(key=lambda r: (r['source'], r['iteration'] or 0))
    with (root/'learning_curves.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS); writer.writeheader(); writer.writerows(rows)
    return rows
