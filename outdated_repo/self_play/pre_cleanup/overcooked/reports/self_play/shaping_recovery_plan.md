# Supplementary PPO Self-play: shaping horizon recovery

Preserve all original formal runs (417 × 4800 = 2,001,600 steps per seed). New profile shaping_recovery starts from random initialization, uses the same PPO settings and restores only the paper's layout-specific shaping horizon. Total budget 834 × 4800 = 4,003,200 steps/seed. At the matched iteration 417, the only intended training hyperparameter difference is shaping horizon; beyond it the training budget also differs. No claim of exact paper reproduction.

| Layout | Shaping horizon | LR | Budget |
|---|---:|---:|---:|
| coordination_ring | 3500000 | 0.0006 | 4003200 |
| forced_coordination | 2500000 | 0.0008 | 4003200 |
| counter_circuit_o_1order | 2500000 | 0.0008 | 4003200 |

Default notebook SEEDS=[0] for resource-conscious pilot. Change to [0,1,2] only when intentionally expanding; keep full archive and restore with same code revision and profile. Run Ring first if possible. Each notebook has separate output root and ZIP. A 4M run has about 503k post-shaping steps for Ring and 1.503M for the other two; this is not evidence of convergence. Evaluation on separate episodes with sparse rewards remains necessary. Do not select checkpoint using final test data. A single seed is exploratory, not a statistically reliable effect estimate. If all seeds are requested, session may pause; retain ZIP and attach it as input, set RESTORE_ZIP, rerun. No automatic upload.

Tests: config unit tests cover recovery and original formal invariants. GPU runtime and checkpoint inference remain to be verified on Kaggle. Compare learning curves at 2,001,600 steps before comparing the longer horizon.
