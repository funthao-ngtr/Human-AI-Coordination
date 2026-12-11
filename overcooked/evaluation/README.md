# Overcooked evaluation (single source of truth)

All evaluation-only material lives here. Training configs, notebooks, reports and results remain in their original training locations.

- [protocol.md](protocol.md): seven conditions, 85 cells / 8,500 formal episodes.
- [configs/evaluation_config.yaml](configs/evaluation_config.yaml): formal gate is deliberately false.
- [scripts/](scripts/): common evaluator, batch planner, model loaders, inventory, PPO-BC adapter and split audit.
- [notebooks/](notebooks/): Kaggle entry points (CPU, Internet On).
- [results/evaluation_smoke_20261211/](results/evaluation_smoke_20261211/): 7/7 smoke evidence, 21/21 episodes.
- [results/legacy/](results/legacy/): old two-iteration smoke, not research evidence.

Run scripts from repository root. No need to retrain SP or Ring seed-0 PPO-BC. Timing pilot and data audit must be run on Kaggle; selected human models and full PPO-BC provenance remain mandatory. Do not compare performance across layouts or treat pilot as formal data. Older notebooks pin older commits and may retain historical paths; use the current notebook for new runs.
