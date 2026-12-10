# PPO Self-play — final reproduction training report

Updated 2026-12-10. **Training complete; formal evaluation pending.**

## Scope and completion

All five classic Overcooked layouts and all 15 planned training runs complete: 417 iterations / 5,004,000 environment steps per seed, totaling 75,060,000 environment steps. Fourteen runs show high task reward; Counter Circuit seed 2 completes training but fails to learn sustained task reward. These are descriptive outcomes, not a preregistered success threshold. The training plan is 100% complete; neither that figure nor 14/15 is a percentage of the paper reproduced.

We implement the PPO Self-play baseline of [Carroll et al. (2019)](https://arxiv.org/abs/1910.05789) using the authors' later RLlib implementation. The five layouts and Self-play training curves corresponding to Figure 8 have been produced. Exact numerical equivalence and the paper's central human-coordination conclusion have not been established. BC/HProxy and PPO-BC are teammate work, not audited here. Formal HProxy comparison, human user study, and other paper baselines are not established by this experiment.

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

Five final archives were audited for CRC, finite sequential metrics (6,255 rows), checkpoint file presence (15 final checkpoints), stored fingerprint and config consistency. This is structural verification, not a fresh GPU checkpoint load. Original full metrics, logs, intermediate checkpoints and final binaries remain in the external source ZIPs; Git stores selected milestones, derived CSVs, config extracts, manifests, reports and submitted notebooks. Forced Coordination notebook output was reconstructed from lab artifacts rather than captured natively by its kernel; separate launcher unavailable.

## Locked primary evaluation and optional supplement

Use every original seed (0,1,2) at 5.004M, including Counter Circuit seed 2. No selective replacement, budget extension or tuning. Evaluate using the same partner conditions, episode protocol and player orders as PPO-BC, with the planned 100-episode evaluation and independent HProxy. Report each seed and mean/SE; compare self-play competence and cross-partner coordination separately. An exploratory sensitivity analysis on competent Counter Circuit seeds may be presented separately, with explicit selection rule and limitations, not replacing the primary result.

Optional supplementary experiment (not yet run): Counter Circuit seed 3, fresh training, unchanged 417 iterations, same settings and evaluation protocol. Keep every result regardless of outcome; report seed 3 separately and the all-four-seed summary as exploratory. Main comparison remains the original three seeds. A single extra seed cannot establish failure frequency. No change to PPO-BC or Fireboy & Watergirl.

## Layout reports

- [Cramped Room](rllib_reference_cramped_room_report.md)
- [Asymmetric Advantages](rllib_reference_asymmetric_advantages_report.md)
- [Coordination Ring](rllib_reference_coordination_ring_report.md)
- [Forced Coordination](rllib_reference_forced_coordination_report.md)
- [Counter Circuit](rllib_reference_counter_circuit_o_1order_report.md)

Earlier experimental profiles and reports are historical evidence, not interchangeable checkpoints.

## Historical record

Earlier report retained below for provenance; its pending statuses are historical and superseded by the current report.

# PPO Self-play reproduction status

Sources: [Carroll et al. (2019), Appendix B, Table 2 and Figure 8](https://arxiv.org/abs/1910.05789); [original neurips2019 reference](https://github.com/HumanCompatibleAI/human_aware_rl/tree/2507b93885ceba21475f157fc1824bd3945e6a8e); [pinned RLlib port](https://github.com/HumanCompatibleAI/overcooked_ai/tree/739950a079cdaed5a44fcc662efc40244c205d06). The original repository is a reference; executable stack remains the verified RLlib port. This is resource-adjusted reproduction, not exact reproduction.

## Runtime evidence (2026-12-08)
User-supplied Kaggle artifacts: selfplay_paper_faithful_smoke_test.zip and executed runtime smoke notebook. Project commit 8963b021b028bb3c035dcab89a30b296a98489be; upstream 739950a079cdaed5a44fcc662efc40244c205d06. Asymmetric Advantages seed 0. Fresh 2 iterations (9600 steps), resumed to 10 (48000). All seven checks in smoke_summary.json PASS; 16 PPO tensors changed, max absolute delta 0.2699370384. Actual config confirmed width 32, constant LR .001, KL 0, horizon 2.5M, single PPO policy and no BC partner. Environment test: 1200 steps each at alpha 1, .5, 0; two asymmetric dense events per setting; max error 0. Sparse sum in these reward-test rollouts was 0, so nonzero sparse reward handling was not directly tested by that probe. CPU compileall exit 0 and 8/8 config/synthetic unit tests PASS (reported console excerpt). Smoke run is intentionally paused at iteration 10. No final held-out evaluation, no convergence claim, and no formal three-seed result. See [evidence](../../results/self_play/paper_faithful/smoke_test/README.md).

## Reward conventions
At each step each agent receives the same team reward: r_i = r_sparse + alpha * (dense_0 + dense_1). RLlib episode_reward_mean sums both agents' returns, so it is twice the per-agent shaped return (over the same episodes). sparse_reward_mean is the team task score counted once; shaped_reward_mean is raw team shaping, without alpha. Moving averages and varying alpha prevent reconstructing total reward from the separately averaged fields using one fixed alpha. Use sparse_reward_mean for training curves comparable in meaning to Figure 8, not RLlib episode_reward_mean. Independent evaluation uses team sparse return; do not mix training and evaluation.

Current result: technical functionality verified for one layout; paper-level performance and the full five-layout, three-seed experiment remain pending. Prior formal results are archived, not relabeled as paper_faithful. The project does not claim exact reproduction because observation encoding, framework, batch sizes, worker count, seed count and training budget differ.

## Update — RLlib Reference, 2026-12-09

The earlier paper-faithful reward conventions and smoke results above apply only to that historical profile. The current Coordination Ring experiment uses author RLlib reproduction hyperparameters and native per-agent dense shaping (team sparse reward counted once). All three seeds completed 2.004M steps; mean final training sparse reward 130.47 ± 66.32 sample SD, five-game diagnostic 125.33 ± 77.60. The layout is split across three notebooks: seed 0 at 2M, seeds 1–2 at 2M, and seeds 0–2 resumed to 5M (prepared, not yet verified). See [Coordination Ring report](rllib_reference_coordination_ring_report.md) for notebook links, evidence and limitations. The 5M target and formal evaluation are pending.

## Cramped Room — 5M training complete (2026-12-09)

All three seeds reached 417 iterations / 5,004,000 environment steps each through two notebooks and three execution sessions. Mean final sparse training reward 230.07 ± 6.92 sample SD, five-game diagnostic 233.33 ± 8.33, shaping factor zero. Training curves are stable in the final 42 logged iterations; no exact convergence or formal human-proxy evaluation claim. [Layout report](rllib_reference_cramped_room_report.md), [result extracts](../../results/self_play/rllib_reference/cramped_room/README.md). Overall 5M training progress: 1/5 layouts (3/15 seeds); Ring 2M verified, other 5M results pending.

## Current 5M status — 2026-12-10

| Layout | Completed seeds | Final training sparse mean ± sample SD | Five-game diagnostic mean ± sample SD |
|---|---:|---:|---:|
| Cramped Room | 3/3 | 230.07 ± 6.92 | 233.33 ± 8.33 |
| Coordination Ring | 3/3 | 184.53 ± 11.69 | 186.67 ± 12.86 |
| Forced Coordination | 3/3 | 177.87 ± 0.99 | 180.00 ± 0.00 |
| Asymmetric Advantages | 2/3 (reported partial) | Pending complete runs | Pending |
| Counter Circuit | 2/3 (reported partial) | Pending complete runs | Pending |

Three of five layouts complete; 13/15 seeds completed including the two reported partial-layout archives, whose full layout results are not yet committed. [Ring report](rllib_reference_coordination_ring_report.md), [Forced Coordination report](rllib_reference_forced_coordination_report.md). Forced Coordination uses a lab-executed script with reconstructed notebook outputs; launcher unavailable. All results are training/diagnostic, formal evaluation pending. No PPO-BC changes.

## Supplementary notebook prepared — 2026-12-10

[Counter Circuit seed 3](../../notebooks/self_play/rllib_reference/counter_circuit_o_1order/counter_circuit_seed_3_5m.ipynb) is ready for an independent 5.004M-step run. Static notebook validation passed; no GPU training or additional evaluation result yet. Primary results remain 15 runs (seeds 0–2), including Counter Circuit seed 2.
