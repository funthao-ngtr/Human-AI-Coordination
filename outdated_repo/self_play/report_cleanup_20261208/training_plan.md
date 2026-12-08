# Task 4 — current Self-play training plan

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

Run seed 0 first per layout. User reports Cramped Room, Asymmetric Advantages and Coordination Ring pilots in progress; Forced Coordination and Counter Circuit pending. Expand to three independent seeds only after reviewing pilots and available resources. Formal plan: 15 runs, 30024000 environment steps total. No formal result is inferred from a smoke test or pilot.

Use the notebooks in ../../notebooks/self_play/ or the command in [paper_faithful_report.md](paper_faithful_report.md). The notebooks pin the smoke-tested project revision; do not change it for resume. Existing independently supplied notebooks have different project fingerprints; finish their runs without switching revision. Export metrics, checkpoint, config and source provenance. Do not retrain PPO-BC or Human Model as part of this cleanup. Agree on method-specific settings and common independent sparse evaluation before comparing methods.
