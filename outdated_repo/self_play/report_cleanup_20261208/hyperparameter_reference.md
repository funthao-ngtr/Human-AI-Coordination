# PPO Self-play — current hyperparameter reference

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

Paper uses larger batches (12000/2000), approximately 30 parallel environments, five seeds and longer layout-specific budgets. The resource-adjusted profile preserves the shaping horizon rather than rescaling it. Shaping remains active at the 2M training endpoint. Observation masks and framework differ; KL 0 is a port choice rather than a published paper value. The original code passes a constant LR to Baselines.
