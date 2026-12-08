# PPO Self-play Training Pipeline — Smoke Test Report

## Scope
Task 3, Overcooked PPO Self-play only. The existing upstream PPO/RLlib launcher and model are unchanged. PPO-BC is outside scope.

## Kaggle verification (04/12/2026)
Based on the executed notebook outputs supplied by the project member, before moving modules into training/self_play/.

Python 3.10.22; Ray 2.2.0 environment. Single-run saved configuration: 2 workers, 1 configured GPU, batch/minibatch size 800, learning rate 5e-5, gamma 0.99, GAE lambda 0.98, clip 0.05, value loss coefficient 0.0001, 8 SGD iterations. Checkpoint frequency: one iteration. Framework and entropy coefficient were not verified from training_params.

| Check | Result |
|---|---|
| Syntax and unit tests | PASS, 2/2 |
| CLI | PASS |
| Single run | PASS, 2 iterations, 1600 timesteps, 2 checkpoints |
| Single-run wall time | 29.87 s |
| Shared policy | PASS, both agents map to ppo |
| Checkpoint restore and additional PPO update | PASS, 16/16 tensors changed, absolute delta 13.722702 |
| Restored iteration and timesteps | 3, 2400 |
| Newly saved checkpoint weights after restore | Exact match |
| Restore verification wall time | 22.53 s |
| Multi-configuration | PASS, 4/4 experiments |
| Status management regression | PASS, 2/2 unit tests |
| Final one-iteration smoke test | PASS, completed, 1 row, 1 checkpoint |

### Single-run learning metrics

| Iteration | Timesteps | Episode reward mean | Policy loss | Value loss | Entropy |
|---:|---:|---:|---:|---:|---:|
| 1 | 800 | 26.231667 | -0.000842 | 4.456107 | 1.791214 |
| 2 | 1600 | 27.438344 | -0.000887 | 5.814080 | 1.791151 |

### Multi-configuration execution

| Layout | Seed | Iterations | Timesteps | Checkpoints | Final logged reward |
|---|---:|---:|---:|---:|---:|
| cramped_room | 0 | 2 | 1600 | 2 | 27.438344 |
| cramped_room | 1 | 2 | 1600 | 2 | 7.946385 |
| coordination_ring | 0 | 2 | 1600 | 2 | 34.695621 |
| coordination_ring | 1 | 2 | 1600 | 2 | 24.952669 |

Total 8 checkpoints, 8 logged iterations, 6400 timesteps, 121.54 s wall time. All four completed. Sparse reward was zero in these short runs. The final regression smoke run had average total reward 26.231667 and sparse reward zero.

## Outputs
Each run stores run_config.json, status.json, training.log, learning_curves.csv, checkpoint_manifest.json and original RLlib artifacts. Final status is maintained separately from configuration. BC loss is not applicable.

## Repository reorganization
Modules moved into training/self_play/; entry point imports updated, and tests/report renamed to identify Self-play. Local unit tests (2/2) and CLI check passed on the reorganized source. A new end-to-end Kaggle run after relocation has not yet been performed.

From project root in the verified environment:

```bash
python -m unittest discover -s overcooked/tests/self_play -p test_pipeline_selfplay.py -v
python overcooked/scripts/self_play/train_selfplay.py --repo-root /kaggle/working/overcooked_ai --mode smoke --layout cramped_room --seed 0 --iterations 1 --workers 2 --gpus 1 --batch-size 800 --minibatch-size 800 --save-freq 1
```

## Limitations
Smoke testing does not establish policy quality or paper reproduction. Only two layouts tested end-to-end. Direct CLI resume is not implemented; use the existing trusted-checkpoint verification script to test one additional update. The saved single-run configuration confirms 2 workers despite nw=30 in the trial name. GPU utilization was not measured. Dependency warnings did not interrupt execution. The notebook and binary checkpoints are not included in this source-only update.

## Conclusion
Original Task 3 pipeline: OVERALL PASS for technical smoke testing on Kaggle. Relocated source: unit tests and CLI PASS, end-to-end recheck pending.

Current layout: method-specific scripts and tests are under self_play/. Legacy entry points have been removed; update notebook paths before rerunning. End-to-end recheck of this layout remains pending.
