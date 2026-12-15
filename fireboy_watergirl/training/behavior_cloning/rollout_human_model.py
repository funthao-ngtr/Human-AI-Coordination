"""Pilot self-pair rollout on the original native interface, not PPO evaluation."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import torch
from human_model import ACTIONS, ROOT, NATIVE_BLOBS, digest, git_text_blob, load_policy


def rollout(checkpoint, levels, episodes, seed, mode, out):
    model, meta = load_policy(checkpoint)
    if meta['smoke']:
        raise ValueError('Smoke checkpoints are not rollout candidates')
    if meta['native_target_blobs'] != NATIVE_BLOBS:
        raise ValueError('Unexpected pilot target')
    for file, blob in NATIVE_BLOBS.items():
        if blob != git_text_blob(ROOT/'environment'/file):
            raise ValueError('Encoder/action code changed; revalidate and retrain before rollout')
    sys.path.insert(0, str(ROOT))
    from environment import FireWaterEnv
    rng = torch.Generator().manual_seed(seed)
    results = []
    for level in levels:
        env = FireWaterEnv(level_id=level)
        try:
            for i in range(episodes):
                obs, info = env.reset(seed=seed+i)
                counts = np.zeros((2,6), dtype=int); steps=0; total=0.
                while True:
                    x = np.stack([obs['fire'], obs['water']])
                    if x.shape != (2,meta['spec']['obs_dim']) or not np.array_equal(x[:,0], [0,1]) or not np.isfinite(x).all():
                        raise ValueError('Native observation incompatible')
                    with torch.inference_mode():
                        logits = model(torch.from_numpy(x).float())
                        a = logits.argmax(1) if mode=='greedy' else torch.multinomial(logits.softmax(1),1,generator=rng).squeeze(1)
                    a = a.numpy(); counts[np.arange(2),a] += 1
                    obs, reward, term, trunc, info = env.step(a)
                    steps += 1; total += reward
                    if term or trunc:
                        break
                results.append(dict(level=level,episode=i,seed=seed+i,steps=steps,team_return=total,
                                    outcome=info['termination_reason'],actions=counts.tolist()))
        finally:
            env.close()
    summary = {}
    for level in levels:
        rows = [r for r in results if r['level']==level]
        summary[level] = dict(episodes=len(rows), success_rate=sum(r['outcome']=='success' for r in rows)/len(rows),
                              death_rate=sum(r['outcome']=='death' for r in rows)/len(rows), timeout_rate=sum(r['outcome']=='timeout' for r in rows)/len(rows),
                              mean_steps=float(np.mean([r['steps'] for r in rows])), mean_return=float(np.mean([r['team_return'] for r in rows])),
                              action_counts_by_role=np.sum([r['actions'] for r in rows],axis=0).tolist())
    with Path(out).open('x') as f:
        json.dump(dict(pilot_only=True, mode=mode, checkpoint_sha256=digest(checkpoint), action_names=list(ACTIONS), per_level=summary, episodes=results),f,indent=2)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--checkpoint', required=True); p.add_argument('--out', required=True)
    p.add_argument('--levels', type=int,nargs='+',default=list(range(1,9)))
    p.add_argument('--episodes',type=int,default=10); p.add_argument('--seed',type=int,default=2026)
    p.add_argument('--mode',choices=['greedy','stochastic'],default='stochastic')
    a=p.parse_args()
    if a.episodes<=0 or any(l not in range(1,9) for l in a.levels) or len(set(a.levels)) != len(a.levels):
        p.error('Pilot only: distinct training levels 1-8, positive episodes')
    rollout(a.checkpoint,a.levels,a.episodes,a.seed,a.mode,a.out)
