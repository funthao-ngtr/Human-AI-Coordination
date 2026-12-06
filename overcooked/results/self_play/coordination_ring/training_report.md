# PPO Self-play training report — Coordination Ring

Generated UTC: 2026-12-06T11:46:28.977240+00:00
Status: COMPLETE
Project: fa535c1eea1df7299c7390e6d8681047c96f7f42
Upstream: 739950a079cdaed5a44fcc662efc40244c205d06
Target: 2001600 environment timesteps per seed; seeds [0, 1, 2].

## Per-seed results

| Seed | Status | Steps | Sparse reward (last logged) | Total reward (last logged) | Recorded wall seconds |
|---|---|---:|---:|---:|---:|
| 0 | completed | 2001600 | 0.0000 | 0.0000 | 3449.89 |
| 1 | completed | 2001600 | 0.0000 | 0.0000 | 3368.62 |
| 2 | completed | 2001600 | 0.0000 | 0.0000 | 3440.62 |

## Across-seed summary
See training_summary.csv and learning_curves/. Mean and sample SD are calculated at matched timesteps; n_seeds and finite reward counts are reported. Training reward is not held-out evaluation.

## Issues and limitations
No additional metric/checkpoint issues detected by export checks.

Scope: PPO Self-play only. Human Model and PPO-BC results are not produced by this notebook. Resource-adjusted reproduction; not exact original-paper training budget. Archive must be retained externally for cross-session resume.
