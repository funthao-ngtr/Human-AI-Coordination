# PPO Self-play — Coordination Ring — RLlib Reference

Updated 2026-12-09. This layout is deliberately split into **three notebooks**, not three independent configurations. Two notebooks completed the 2,004,000-step stage; the third is the continuation of all three original seeds to 5,004,000 environment steps per seed. Do not treat the continuation as additional independent seeds.

## Notebook organization and execution status

| Notebook | Seeds | Stage | Status |
|---|---|---|---|
| [coordination_ring_seed_0_2m.ipynb](../../notebooks/self_play/rllib_reference/coordination_ring/coordination_ring_seed_0_2m.ipynb) | 0 | Fresh, 167 iterations / 2,004,000 steps | Completed; executed notebook outputs retained |
| [coordination_ring_seeds_1_2_2m.ipynb](../../notebooks/self_play/rllib_reference/coordination_ring/coordination_ring_seeds_1_2_2m.ipynb) | 1, 2 | Fresh, 167 iterations / 2,004,000 steps each | Completed per exported ZIP; submitted notebook has no embedded outputs |
| [coordination_ring_seeds_0_1_2_resume_5m.ipynb](../../notebooks/self_play/rllib_reference/coordination_ring/coordination_ring_seeds_0_1_2_resume_5m.ipynb) | 0, 1, 2 | Resume to 417 iterations / 5,004,000 steps each | Prepared; GPU restore and 5M results not yet verified |

The continuation requires both trusted 2M result ZIPs, `selfplay_rllib_reference_coordination_ring.zip` and `selfplay_rllib_reference_coordination_ring_seeds_1_2.zip`, as Kaggle inputs. Preserve the existing checkpoints and metrics. Each seed resumes only its own checkpoint at iteration 167; the planned extension adds 250 iterations (3,000,000 steps) per seed. Do not rerun from scratch or mix with paper_faithful checkpoints.

## Verified 2M results

| Seed | Iterations | Environment steps | Last training team sparse reward | Last RLlib total reward | Final diagnostic sparse reward | Last entropy | Shaping factor (next) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 167 | 2004000 | 162.6 | 411.775816 | 164 | 0.945189 | 0.5992 |
| 1 | 167 | 2004000 | 54.2 | 139.794464 | 36 | 1.460547 | 0.5992 |
| 2 | 167 | 2004000 | 174.6 | 442.020248 | 176 | 0.988371 | 0.5992 |

Training sparse reward mean ± sample SD: **130.47 ± 66.32**. Final diagnostic mean ± sample SD: **125.33 ± 77.60** (five games per seed, not the formal 100-episode evaluation). Both source ZIPs passed CRC checks; each seed has 167 metric rows. Evidence: `training_results.csv`, `training_report.md`, and per-seed `final_sparse_evaluation.json` inside the two user-supplied ZIPs. The full ZIPs and large checkpoint files remain external to Git. No convergence or statistical equivalence claim.

## Configuration and provenance

Runtime project: `fa535c1eea1df7299c7390e6d8681047c96f7f42`; upstream: `739950a079cdaed5a44fcc662efc40244c205d06`. [Author RLlib reproduction script](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/run_experiments.sh). The notebooks pin these revisions and apply their local configuration patch. They use native per-agent dense shaping with shared team sparse score, old dynamics, no phi, shared PPO policy, width 64, 2 workers, batch 12000, minibatch 2000, 8 SGD epochs, constant LR 0.00016, gamma 0.975, GAE lambda 0.5, PPO clip 0.069, grad clip 0.359, initial KL coefficient 0.156, value loss coefficient 0.00933, entropy coefficient schedule 0.2 to 0.1, and 5M shaping horizon. The initial KL coefficient is not necessarily the final adaptive coefficient. The 5M extension retains the training hyperparameters and changes the target only.

Primary training metric is team sparse reward counted once. RLlib total reward sums the two agents' shaped returns; do not compare it directly with paper sparse reward. At 5.004M steps the configured shaping schedule reaches zero, which does not prove convergence. The author RLlib runs use a larger worker count and budget; this is a resource-adjusted reproduction, not exact reproduction of Carroll et al. (2019).

## Next steps

Complete all three 5M continuations, aggregate by seed at matched environment steps, then conduct the common formal evaluation (100 episodes/checkpoint, matched partners and conditions). Preserve all seeds, including the lower-performing seed 1. The other four layouts and PPO-BC results are outside this report.

## Configuration handoff

See [the RLlib Reference configuration folder](../../configs/self_play/rllib_reference/README.md) for the reference YAML, actual Ring seed 0 runtime configuration extracted from the executed notebook, dependency pins and PPO-BC comparison guidance. The original notebook-local patches and resume fingerprints are unchanged.
