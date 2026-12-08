# Paper vs current implementation

Sources: [Carroll et al. (2019), Appendix B, Table 2 and Figure 8](https://arxiv.org/abs/1910.05789); [original neurips2019 reference](https://github.com/HumanCompatibleAI/human_aware_rl/tree/2507b93885ceba21475f157fc1824bd3945e6a8e); [pinned RLlib port](https://github.com/HumanCompatibleAI/overcooked_ai/tree/739950a079cdaed5a44fcc662efc40244c205d06). The original repository is a reference; executable stack remains the verified RLlib port. This is resource-adjusted reproduction, not exact reproduction.

| Parameter | Current paper_faithful |
|---|---|
| Architecture | 3 CNN layers, 25 filters each; kernels 5x5/3x3/3x3; 3 dense layers, width 32; modern upstream observation encoder |
| PPO | shared policy, gamma .99, lambda .98, clip .05, grad clip .1, 8 SGD epochs, VF .5, entropy .1, KL 0 (port choice) |
| LR | constant, layout-specific |
| Reward | team sparse + alpha times team dense, per agent; no phi; old dynamics |
| Resources | 2 workers; batch 4800; minibatch 800; 417 iterations; 2001600 environment steps |
| Evaluation | horizon 400; periodic evaluation every 50 iterations, 5 games; independent final evaluation pending |
| Seeds | 0 pilot; 0,1,2 planned formal |

| Layout | LR | Shaping horizon |
|---|---:|---:|
| cramped_room | .001 | 2500000 |
| asymmetric_advantages | .001 | 2500000 |
| coordination_ring | .0006 | 3500000 |
| forced_coordination | .0008 | 2500000 |
| counter_circuit_o_1order | .0008 | 2500000 |

## Reward conventions
At each step each agent receives the same team reward: r_i = r_sparse + alpha * (dense_0 + dense_1). RLlib episode_reward_mean sums both agents' returns, so it is twice the per-agent shaped return (over the same episodes). sparse_reward_mean is the team task score counted once; shaped_reward_mean is raw team shaping, without alpha. Moving averages and varying alpha prevent reconstructing total reward from the separately averaged fields using one fixed alpha. Use sparse_reward_mean for training curves comparable in meaning to Figure 8, not RLlib episode_reward_mean. Independent evaluation uses team sparse return; do not mix training and evaluation.

## Runtime evidence (2026-12-08)
User-supplied Kaggle artifacts: selfplay_paper_faithful_smoke_test.zip and executed runtime smoke notebook. Project commit 8963b021b028bb3c035dcab89a30b296a98489be; upstream 739950a079cdaed5a44fcc662efc40244c205d06. Asymmetric Advantages seed 0. Fresh 2 iterations (9600 steps), resumed to 10 (48000). All seven checks in smoke_summary.json PASS; 16 PPO tensors changed, max absolute delta 0.2699370384. Actual config confirmed width 32, constant LR .001, KL 0, horizon 2.5M, single PPO policy and no BC partner. Environment test: 1200 steps each at alpha 1, .5, 0; two asymmetric dense events per setting; max error 0. Sparse sum in these reward-test rollouts was 0, so nonzero sparse reward handling was not directly tested by that probe. CPU compileall exit 0 and 8/8 config/synthetic unit tests PASS (reported console excerpt). Smoke run is intentionally paused at iteration 10. No final held-out evaluation, no convergence claim, and no formal three-seed result. See [evidence](../../results/self_play/paper_faithful/smoke_test/README.md).
