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
