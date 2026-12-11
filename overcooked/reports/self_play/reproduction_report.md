# PPO Self-play — final reproduction training report

Updated 2026-12-10. **Task 6 Self-play complete; training complete; formal evaluation pending. BC/HProxy and PPO-BC actual implementation audit remains pending.**

## Scope and completion

All five classic Overcooked layouts and all 15 planned training runs complete: 417 iterations / 5,004,000 environment steps per seed, totaling 75,060,000 environment steps. Fourteen runs show high task reward; Counter Circuit seed 2 completes training but fails to learn sustained task reward. These are descriptive outcomes, not a preregistered success threshold. The training plan is 100% complete; neither that figure nor 14/15 is a percentage of the paper reproduced.

We implement the PPO Self-play baseline of [Carroll et al. (2019)](https://arxiv.org/abs/1910.05789) using the authors' later RLlib implementation. The five layouts and Self-play training curves corresponding to Figure 8 have been produced. Exact numerical equivalence and the paper's central human-coordination conclusion have not been established. BC/HProxy and PPO-BC are teammate work, not audited here. Formal HProxy comparison, human user study, and other paper baselines are not established by this experiment.

## Task 6 deliverables

[Implementation comparison](paper_implementation_comparison.md) and [hyperparameter comparison](hyperparameter_comparison.csv) now use actual 5M RLlib Reference settings, separate from original paper and historical local profile. BC/HProxy and PPO-BC paper reference rows do not establish actual group matches. Supplementary seed 3 is optional, not a condition for closing Self-play Task 6.

## Method and differences

Project `fa535c1eea1df7299c7390e6d8681047c96f7f42`; upstream `739950a079cdaed5a44fcc662efc40244c205d06`. Use author [RLlib experiment script](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/run_experiments.sh) and [client](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/ppo_rllib_client.py), not original 2019 Baselines hyperparameters.

| Setting | Author later RLlib | Our runs |
|---|---|---|
| Seeds | 0,10,20,30,40 | 0,1,2 |
| Workers | 30 | 2 |
| Iterations | 550 CR, 650 others | 417 all |
| Environment steps | 6.6M CR, 7.8M others | 5.004M |
| Batch/minibatch/epochs | 12000/2000/8 | same |
| Shaping horizons | 4.5M CR, 4M FC, 5M others | same |
| Layout-specific PPO settings | author RLlib | corresponding values |

Native per-agent dense shaping; count team sparse reward once, not RLlib total reward. Width 64, old dynamics, shared PPO. Notebook-local patches handle runner, resource configuration, resume, reporting. [Recorded configs](../../configs/self_play/rllib_reference/README.md). Resource-adjusted methodological reproduction rather than exact 2019 replication.

## Results

| Layout | Seed 0 | Seed 1 | Seed 2 | Sparse 2M mean | Sparse 5M mean ± SD | Diagnostic mean ± SD |
|---|---:|---:|---:|---:|---:|---:|
| Cramped Room | 222.2 | 235.2 | 232.8 | 228.60 | 230.07 ± 6.92 | 233.33 ± 8.33 |
| Asymmetric Advantages | 426 | 424.2 | 435.6 | 451.27 | 428.60 ± 6.13 | 437.33 ± 6.11 |
| Coordination Ring | 171.2 | 189.4 | 193 | 130.47 | 184.53 ± 11.69 | 186.67 ± 12.86 |
| Forced Coordination | 177.2 | 179 | 177.4 | 51.53 | 177.87 ± 0.99 | 180.00 ± 0.00 |
| Counter Circuit | 157 | 159.4 | 0 | 86.87 | 105.47 ± 91.34 | 104.00 ± 90.16 |

Mean ± sample SD across all three seeds; [summary CSVs](../../results/self_play/rllib_reference/summary/README.md) include SE = SD/sqrt(3), per-seed values and source hashes. The paper uses standard errors; these must not be confused with SD. Diagnostic is five games per seed, not formal evaluation. 2M and 5M are milestones of the same trajectories.

Cramped Room is stable. Asymmetric Advantages remains high-scoring with a late decline; investigate metric and dynamics comparability before claiming numerical agreement with the original figure. Coordination Ring seed 1 improves from 54.2 to 189.4. Forced Coordination seed 2 recovers from zero at 2M to 177.4; all three diagnostics are 180. Counter Circuit seed 2 remains at zero at 5M (peak 3.2). No causal claim about shaping or mathematical convergence.

## Evidence and limitations

Prior artifact audits recorded that five final archives were checked for CRC, finite sequential metrics (6,255 rows), checkpoint file presence (15 final checkpoints), stored fingerprint and config consistency. This is structural verification, not a fresh GPU checkpoint load. Original full metrics, logs, intermediate checkpoints and final binaries remain in the external source ZIPs; Git stores selected milestones, derived CSVs, config extracts, manifests, reports and submitted notebooks. Forced Coordination notebook output was reconstructed from lab artifacts rather than captured natively by its kernel; separate launcher unavailable.

## Locked primary evaluation and optional supplement

Use every original seed (0,1,2) at 5.004M, including Counter Circuit seed 2. No selective replacement, budget extension or tuning. Evaluate using the same partner conditions, episode protocol and player orders as PPO-BC, with the planned 100-episode evaluation and independent HProxy. Report each seed and mean/SE; compare self-play competence and cross-partner coordination separately. An exploratory sensitivity analysis on competent Counter Circuit seeds may be presented separately, with explicit selection rule and limitations, not replacing the primary result.

Supplementary experiment (completed; see results below): Counter Circuit seed 3, fresh training, unchanged 417 iterations, same settings and evaluation protocol. Keep every result regardless of outcome; report seed 3 separately and the all-four-seed summary as exploratory. Main comparison remains the original three seeds. A single extra seed cannot establish failure frequency. No change to PPO-BC or Fireboy & Watergirl.

## Layout reports

- [Cramped Room](rllib_reference_cramped_room_report.md)
- [Asymmetric Advantages](rllib_reference_asymmetric_advantages_report.md)
- [Coordination Ring](rllib_reference_coordination_ring_report.md)
- [Forced Coordination](rllib_reference_forced_coordination_report.md)
- [Counter Circuit](rllib_reference_counter_circuit_o_1order_report.md)

Earlier experimental profiles and reports are historical evidence, not interchangeable checkpoints.

## Historical evidence and supplementary notebook

Earlier reports are retained in [the previous report revision](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/793b9903020a812db640d9ef36af40002b2702b2/overcooked/reports/self_play/reproduction_report.md) and [historical profile report](paper_faithful_report.md); do not interpret their pending statuses as current. [Counter Circuit seed 3 notebook](../../notebooks/self_play/rllib_reference/counter_circuit_o_1order/counter_circuit_seed_3_5m.ipynb) executed to completion; see supplementary results below. Main results remain seeds 0–2.

## Supplementary experiment completed — 2026-12-10

Counter Circuit seed 3 completed an additional 5,004,000 environment steps using identical actual trainer settings. Final sparse reward 161.6; five-game diagnostic 156; exploratory all-four training mean 119.50 ± 79.69 sample SD (SE 39.84). Primary experiment remains 15 runs and 75.06M steps; including the separate supplement, 16 runs and 80.064M steps. Earlier 'not yet run' status is superseded by this result. Seed 2 retained; no claim of formal evaluation or replacement. [Supplementary evidence](../../results/self_play/rllib_reference/supplementary/counter_circuit_seed_3/README.md). Final evaluation treatment can be confirmed with the advisor; until then preserve the locked primary dataset.
