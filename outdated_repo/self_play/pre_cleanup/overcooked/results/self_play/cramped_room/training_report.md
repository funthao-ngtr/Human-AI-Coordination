# PPO Self-play training report — Cramped Room

Generated UTC: 2026-12-05T11:01:59.814565+00:00
Status: COMPLETE
Project: fa535c1eea1df7299c7390e6d8681047c96f7f42
Upstream: 739950a079cdaed5a44fcc662efc40244c205d06
Target: 2001600 environment timesteps per seed; seeds [0, 1, 2].

## Per-seed results

| Seed | Status | Steps | Sparse reward (last logged) | Total reward (last logged) | Recorded wall seconds |
|---|---|---:|---:|---:|---:|
| 0 | completed | 2001600 | 7.0000 | 14.0000 | 3266.19 |
| 1 | completed | 2001600 | 5.4000 | 10.8000 | 3240.36 |
| 2 | completed | 2001600 | 5.4000 | 10.8000 | 3226.99 |

## Across-seed summary
See training_summary.csv and learning_curves/. Mean and sample SD are calculated at matched timesteps; n_seeds and finite reward counts are reported. Training reward is not held-out evaluation.

## Issues and limitations
No additional metric/checkpoint issues detected by export checks.

Scope: PPO Self-play only. Human Model and PPO-BC results are not produced by this notebook. Resource-adjusted reproduction; not exact original-paper training budget. Archive must be retained externally for cross-session resume.
