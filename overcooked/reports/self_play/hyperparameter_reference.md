# PPO Self-play — hyperparameter reference (earlier paper_faithful profile and current RLlib Reference)

Sources: [Carroll et al. (2019), Appendix B, Table 2 and Figure 8](https://arxiv.org/abs/1910.05789); [original neurips2019 reference](https://github.com/HumanCompatibleAI/human_aware_rl/tree/2507b93885ceba21475f157fc1824bd3945e6a8e); [pinned RLlib port](https://github.com/HumanCompatibleAI/overcooked_ai/tree/739950a079cdaed5a44fcc662efc40244c205d06). The original repository is a reference; executable stack remains the verified RLlib port. This is resource-adjusted reproduction, not exact reproduction.

| Parameter | Historical paper_faithful |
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

## Current RLlib Reference (2026-12-10)

The paper_faithful configuration above is retained for historical comparison only. For Task 6 use the [three-way hyperparameter CSV](hyperparameter_comparison.csv) and [implementation comparison](paper_implementation_comparison.md). The current experiment adopts the authors' layout-specific RLlib reproduction settings, native per-agent shaping, width 64, batch 12000, minibatch 2000, 2 workers, 8 SGD epochs, fixed layout LR, entropy 0.2 to 0.1 over 300000 schedule units, and target 417 iterations (5,004,000 environment steps). All five layouts completed for seeds 0, 1, 2; the recorded actual runtime configs are in the RLlib Reference directory. See [configuration handoff and PPO-BC notes](../../configs/self_play/rllib_reference/README.md).

| Layout | LR | Gamma | GAE lambda | PPO clip | Grad clip | Initial KL | VF coefficient | Shaping horizon |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| coordination_ring | 0.00016 | 0.975 | 0.5 | 0.069 | 0.359 | 0.156 | 0.00933 | 5000000 |
| cramped_room | 0.000163 | 0.964 | 0.6 | 0.132 | 0.247 | 0.197 | 0.00995 | 4500000 |
| asymmetric_advantages | 0.00021 | 0.964 | 0.5 | 0.229 | 0.256 | 0.185 | 0.022 | 5000000 |
| forced_coordination | 0.000277 | 0.972 | 0.6 | 0.258 | 0.295 | 0.31 | 0.016 | 4000000 |
| counter_circuit_o_1order | 0.000229 | 0.978 | 0.6 | 0.146 | 0.229 | 0.299 | 0.00992 | 5000000 |

Update 2026-12-10: all five layouts completed 5.004M steps for seeds 0, 1, 2. Counter Circuit seed 2 learning failure retained; formal evaluation pending. See [final report](reproduction_report.md).
