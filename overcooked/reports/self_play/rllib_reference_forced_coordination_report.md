# PPO Self-play — Forced Coordination — RLlib Reference

**Training COMPLETE: 3/3 seeds at 5,004,000 environment steps each.** Formal evaluation pending. Reviewed 2026-12-10.

## Execution and provenance

[forced_coordination_seeds_0_1_2_5m_lab.ipynb](../../notebooks/self_play/rllib_reference/forced_coordination/forced_coordination_seeds_0_1_2_5m_lab.ipynb) records one fresh 5M workflow across seeds 0, 1, 2. It is the original 24-cell lab-result notebook as supplied, with explicit note that the notebook was run as an extracted script with path adjustments on ACLAB and results reconstructed from the actual artifacts. Not a direct Kaggle kernel output; separate launcher unavailable. Archive evidence supports the recorded training settings, not an independent execution audit of the launcher.

Project `fa535c1eea1df7299c7390e6d8681047c96f7f42`; upstream `739950a079cdaed5a44fcc662efc40244c205d06`. Local patch SHA-256 `89afcfa78d31a4ee27ad4928d66e598e5de44b3e7d9feb9d5b311c7c40a3fa02`; upstream diff empty. Source archive `selfplay_rllib_reference_5m_forced_coordination.zip`, SHA-256 `b6bc97d2942e284784c6e5b1df4c98117b286bbe9837387b69da4b49a6c5864e`. CRC passed, all 1,251 sequential metrics rows finite, 417 iterations per seed, 12,000 environment steps per iteration; all final checkpoints present and state fingerprints match stored resolved configs. Actual runtime config identical across seeds.

## Configuration

[Actual recorded RLlib config](../../configs/self_play/rllib_reference/actual_rllib_config_forced_coordination_5m.json): shared PPO, native per-agent dense shaping, shared sparse reward counted once; old dynamics, no phi, LR .000277, gamma .972, GAE lambda .6, clip .258, grad clip .295, initial KL .31, VF .016, 2 workers, batch 12000, minibatch 2000, 8 SGD epochs, width 64, entropy coefficient .2 to .1, 4M shaping horizon. Resource-adjusted reproduction using the authors' later RLlib settings, not exact 2019 reproduction.

## Results

| Seed | Sparse at 2.004M | Sparse at 5.004M | Peak | Last 50 mean | Last 50 sample SD | Final entropy | Diagnostic 5 games |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 86.2 | 177.2 | 180.2 | 178.66 | 0.91 | 1.013383 | 180 |
| 1 | 68.4 | 179.0 | 180.4 | 178.60 | 0.94 | 0.985824 | 180 |
| 2 | 0.0 | 177.4 | 182.2 | 171.91 | 8.17 | 0.986610 | 180 |

Final training sparse mean ± sample SD: **177.87 ± 0.99**; five-game diagnostic mean ± sample SD: **180.00 ± 0.00**. Diagnostic results are not formal evaluation. Final RLlib total returns: 354.4, 358.0, 354.8. Seed 2 has sparse reward zero at iteration 167 but later improves substantially. Seed 0 and 1 are stable over the last 50 logged iterations; seed 2 is more variable (SD 8.17). For iterations 335–417, after the configured 4M shaping horizon, the logged sparse mean ± sample SD is 177.82 ± 3.90, 178.74 ± 0.97, 173.87 ± 7.07, respectively. These are logged rolling training statistics, not independent episodes. The high final performance supports completing the planned budget; not proof of mathematical convergence or identical performance to the paper.

[Result extracts](../../results/self_play/rllib_reference/forced_coordination/README.md). Original full metrics, logs, plots and checkpoints remain external. No new restore or 100-episode evaluation was executed during this update.
