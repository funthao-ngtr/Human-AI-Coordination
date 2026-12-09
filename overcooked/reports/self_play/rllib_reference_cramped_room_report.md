# PPO Self-play — Cramped Room — RLlib Reference

**Training COMPLETE — seeds 0, 1, 2 at 5,004,000 environment steps each.** Formal evaluation remains pending.

## Notebook organization and provenance

This layout uses **two notebooks over three Kaggle execution sessions**. The resumes continue the same three independent seeds, rather than introducing additional seeds.

| Notebook / session | Seeds | Committed progress | Status |
|---|---|---|---|
| [cramped_room_seeds_0_1_2_2m.ipynb](../../notebooks/self_play/rllib_reference/cramped_room/cramped_room_seeds_0_1_2_2m.ipynb) | 0, 1, 2 | 167 iterations each (2,004,000 steps) | Complete |
| [cramped_room_seeds_0_1_2_resume_5m.ipynb](../../notebooks/self_play/rllib_reference/cramped_room/cramped_room_seeds_0_1_2_resume_5m.ipynb), session 1 | 0, 1, 2 | 417, 417, 298 iterations | Planned time-budget pause |
| Same continuation notebook, session 2 | 2 continued; 0, 1 skipped | 417 iterations for every seed | Complete |

Both supplied notebooks retain their execution outputs. The continuation notebook records the final session; the earlier continuation session is evidenced by its partial output archive. The 2M notebook and 5M notebook use project revision `fa535c1eea1df7299c7390e6d8681047c96f7f42` and pinned upstream `739950a079cdaed5a44fcc662efc40244c205d06`. The upstream patch is empty; local project patch SHA-256 changed from `8604f5dd7dbcf4d5a9c82b36b95f44888df6fab4f8cb35e20cbe5113b6a86226` at 2M to `cea29aff1dc0a828d1cd65b281c74b6b0a229a88a72e9db29bd987c9c3bfc865` at 5M. The recorded extension changes the iteration target from 167 to 417.

| Source archive (retained externally) | Rows | SHA-256 |
|---|---:|---|
| selfplay_rllib_reference_cramped_room_seeds_0_1_2.zip | 501 | 5589e9ed7eeafe887ee41645a3689b9736f7f5f02a707c3f57fd67fca7bff1f4 |
| selfplay_rllib_reference_5m_cramped_room.zip | 1132 | 1ff92c0bfc7d82f00e572b6b668a30c43a209acb2fc890e052cfb4847ba819ad |
| selfplay_rllib_reference_5m_cramped_room (1).zip | 1251 | 8487daf67cee0e96f6ae516f531386879578c2d77324b9c7a1911b4f8b53efd1 |

## Actual configuration

See [verified trainer configuration](../../configs/self_play/rllib_reference/actual_rllib_config_cramped_room_5m.json) and [reference YAML](../../configs/self_play/rllib_reference/training_config.yaml). The recorded actual trainer configuration is identical across the three seeds. Native per-agent dense shaping, shared PPO policy, old dynamics, no phi, width 64, batch 12000, minibatch 2000, 2 workers, 8 SGD epochs, LR .000163, gamma .964, lambda .6, clip .132, grad clip .247, initial KL .197, VF .00995, entropy coefficient schedule .2 to .1, and shaping horizon 4.5M. No PPO-BC partner is used. The adaptive KL coefficient is not constant. This follows the authors' later RLlib reproduction hyperparameters with reduced resources; it is not exact 2019 reproduction.

## Results

| Seed | Training sparse at 2M | Training sparse at 5M | Total RLlib reward at 5M | Peak training sparse | Mean last 50 iterations | Diagnostic 2M | Diagnostic 5M | Final entropy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 235.6 | 222.2 | 444.4 | 236.8 | 221.152 | 240 | 224 | 1.200315 |
| 1 | 228.0 | 235.2 | 470.4 | 238.8 | 235.152 | 236 | 240 | 1.177171 |
| 2 | 222.2 | 232.8 | 465.6 | 239.4 | 234.760 | 208 | 236 | 1.158862 |

| Across-seed statistic (sample SD) | 2.004M | 5.004M |
|---|---:|---:|
| Last training sparse reward | 228.60 ± 6.72 | 230.07 ± 6.92 |
| Diagnostic evaluation, five games per seed | 228.00 ± 17.44 | 233.33 ± 8.33 |
| Configured next shaping factor | 0.554667 | 0 |

Team sparse reward is counted once. RLlib total is the sum of both agents' shaped returns. At the final logged point it equals twice the sparse score; do not compare total reward directly with paper sparse reward.

## Stability near the training endpoint

Shaping reaches zero at iteration 375 (4.5M). For logged iterations 376–417 (42 rows / 504,000 additional environment steps), the sparse reward statistics are:

| Seed | Mean | Sample SD | Min | Max |
|---|---:|---:|---:|---:|
| 0 | 221.13 | 1.14 | 218.8 | 223.2 |
| 1 | 235.29 | 1.10 | 233.0 | 237.2 |
| 2 | 234.36 | 1.79 | 231.0 | 237.8 |

These are statistics over logged, potentially rolling-average training metrics, not independent episodes; the window can contain earlier rollout history. The curves plateau at high sparse reward and remain stable after the configured shaping schedule ends. Entropy rises modestly from the 2M endpoint and remains around 1.16–1.20 at 5M; reward does not collapse. This is empirical evidence of stable learning, not proof of mathematical convergence or of equivalence to the paper. No further training is planned at this stage.

## Integrity and remaining work

Final archive CRC passed; 1,251 metric rows, exactly 417 sequential iterations per seed, steps equal iteration × 12,000; numeric metrics finite; all three final checkpoint paths present and configuration fingerprints match their stored states. The 501 original 2M rows and 1,132 partial-5M rows retain the same sparse and total reward values in the final archive. Both notebooks contain no error outputs. See [lightweight result extracts](../../results/self_play/rllib_reference/cramped_room/README.md). Full raw metrics and checkpoint binaries remain in the external ZIP. The five-game diagnostic is not a formal independent 100-episode evaluation. No new restore or evaluation was executed during this repository update.

Next: complete the remaining four layouts at matched budgets, then perform PPO-SP/PPO-SP and PPO-SP/Human Proxy evaluation with the common protocol alongside PPO-BC. Preserve all seeds; no cherry-picking.
