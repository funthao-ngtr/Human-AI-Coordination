# RLlib Reference — configuration handoff for PPO Self-play / PPO-BC

## Status and how to use

This directory records the configuration of the **completed RLlib Reference Coordination Ring, Cramped Room and Forced Coordination 5M runs** and the layout-specific settings prepared for the 5M experiment. It is a reference snapshot, not a replacement for the notebook-local resolver and not a new executable profile in the historical training scripts. For exact execution/resume use the existing pinned notebooks; do not change their patch or fingerprint.

- [Training configuration](training_config.yaml): common settings, five layouts, 2M/5M budgets and validation status.
- [Actual trainer configuration (Ring seed 0)](actual_rllib_config_coordination_ring_seed_0_2m.json): JSON extracted directly from the executed notebook's `RLLIB REFERENCE PPO CONFIG` output (the recorded subset, not every RLlib default).
- [Dependency pins](requirements_reference.txt): actual notebook setup list.
- [Ring run report](../../../reports/self_play/rllib_reference_coordination_ring_report.md) and [seed-labelled notebooks](../../../notebooks/self_play/rllib_reference/coordination_ring/README.md).

Ring: three completed seeds, final training team sparse reward 130.47 ± 66.32 (sample SD); five-game diagnostic mean 125.33 ± 77.60. 5M continuation complete: training sparse 184.53 ± 11.69, diagnostic 186.67 ± 12.86; [actual 5M config](actual_rllib_config_coordination_ring_5m.json). Cramped Room completed all three seeds at 5.004M steps: training sparse 230.07 ± 6.92 and five-game diagnostic 233.33 ± 8.33; shaping factor zero. See [actual Cramped Room config](actual_rllib_config_cramped_room_5m.json) and [report](../../../reports/self_play/rllib_reference_cramped_room_report.md). Forced Coordination 5M complete: training sparse 177.87 ± 0.99, diagnostic 180.00 ± 0.00; [actual config](actual_rllib_config_forced_coordination_5m.json) and [report](../../../reports/self_play/rllib_reference_forced_coordination_report.md). Asymmetric Advantages and Counter Circuit also completed all three original 5M seeds; Counter Circuit seed 2 failed to learn sustained task reward and is retained. See [final report](../../../reports/self_play/reproduction_report.md).

## Why the configuration changed

The original 2019 Baselines implementation and the authors' later RLlib reproduction are distinct. We use the [pinned author RLlib experiment script](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/run_experiments.sh) and [client defaults](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/ppo_rllib_client.py), with reduced worker count and steps.

| Parameter | Earlier paper_faithful Ring | RLlib Reference Ring |
|---|---:|---:|
| LR | 0.0006 | 0.00016 |
| Gamma | 0.99 | 0.975 |
| GAE lambda | 0.98 | 0.5 |
| PPO clip | 0.05 | 0.069 |
| Gradient clip | 0.1 | 0.359 |
| Initial KL coefficient | 0 | 0.156 |
| Value loss coefficient | 0.5 | 0.00933 |
| Entropy coefficient | 0.1 constant | 0.2 → 0.1 (300000 schedule units) |
| Dense width | 32 | 64 |
| Train batch / minibatch | 4800 / 800 | 12000 / 2000 |
| Shaping horizon (environment steps) | 3500000 | 5000000 |
| Dense reward | team sum to each agent | native individual dense reward |
| Team sparse reward at 2M, seed 0 | 1.0 | 162.6 |

The last comparison is from prior experiment reports; multiple factors changed simultaneously, so it is not a controlled ablation. No individual hyperparameter is proven causal. The coefficient schedule and adaptive KL are the actual RLlib settings; do not assume the initial KL coefficient remains constant or reinterpret schedule units.

## PPO-BC handoff

Use this as a candidate reference, not a claim that the same numerical settings are optimal for PPO-BC. Inspect the author's PPO-BC implementation and the existing BC pipeline before changing anything. To compare methods fairly, align environment/layout, old dynamics, observation/action encoding, task reward definition, episode horizon, environment-step budget, seeds, and independent evaluation protocol. Report any different PPO hyperparameters and partner schedule explicitly. In PPO-BC, only PPO is trainable; the BC training partner must remain frozen, and the independent held-out human proxy is used for evaluation rather than training. Keep the BC mixing schedule separate from entropy and reward shaping. Do not set `bc_partner_enabled: false` or copy the self-play-only policy mapping into PPO-BC. A BC checkpoint is not a PPO checkpoint, and architecture changes require compatibility checks. Evaluate both methods with the same partner conditions and 100 episodes per checkpoint as planned; the current five-game diagnostic is not final evidence.

No PPO-BC configs, runtime scripts or checkpoints were changed by this handoff. No exact 2019 reproduction or 5M convergence claim.
