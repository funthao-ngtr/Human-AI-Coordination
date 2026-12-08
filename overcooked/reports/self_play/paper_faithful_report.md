# PPO Self-play — paper-faithful reproduction

**Status (08/12/2026):** training smoke PASS; pilot training in progress (user-reported); formal training and independent evaluation pending. This is a resource-adjusted reproduction, not exact replication.

## 1. Method and configuration (Tasks 3.1–3.4, 3.6)

Reference: [Carroll et al. (2019), Appendix B, Table 2, Figure 8](https://arxiv.org/abs/1910.05789); [2019 implementation](https://github.com/HumanCompatibleAI/human_aware_rl/tree/2507b93885ceba21475f157fc1824bd3945e6a8e); [pinned RLlib port](https://github.com/HumanCompatibleAI/overcooked_ai/tree/739950a079cdaed5a44fcc662efc40244c205d06). The original code is a reference, not the executable runtime.

| Component | Active profile | Difference / rationale |
|---|---|---|
| Method | Shared PPO policy; no BC partner or BC loss | Upstream PPO optimizer retained |
| Model | CNN 25 filters × 3 (5×5, 3×3, 3×3); 3 dense layers, width 32 | Modern observation encoder, not original 20 masks |
| PPO | Gamma .99, lambda .98, clip .05, grad clip .1, VF .5, entropy .1, 8 SGD epochs | KL 0 is a port choice |
| Reward | Old dynamics; team sparse + annealed team dense per agent; no phi | Isolated patch matches original scalar team shaping |
| Resources | 2 workers, batch 4800, minibatch 800 | Paper: ~30 parallel environments, batch 12000/2000 |
| Training | 417 iterations, 2,001,600 environment steps per seed | Reduced from paper's larger layout-dependent budget |
| Seeds | 0 pilot; formal 0, 1, 2 | Paper: 5 |
| Internal evaluation | Horizon 400, every 50 iterations, 5 games | Not final independent evaluation |

| Layout | Constant LR | Shaping horizon (steps) |
|---|---:|---:|
| cramped_room | .001 | 2500000 |
| asymmetric_advantages | .001 | 2500000 |
| coordination_ring | .0006 | 3500000 |
| forced_coordination | .0008 | 2500000 |
| counter_circuit_o_1order | .0008 | 2500000 |

Detailed comparison: [CSV](hyperparameter_comparison.csv). Executable configuration: [configs](../../configs/self_play/). Shaping remains active at the 2M endpoint; post-shaping performance is unverified.

**Reward interpretation:** each agent receives r_sparse + alpha × (dense_0 + dense_1). RLlib episode_reward_mean sums both agent returns; use sparse_reward_mean (team reward counted once) for training comparisons. Raw shaped_reward_mean excludes alpha. Do not reconstruct total reward from moving averages with varying alpha. Independent evaluation uses sparse return.

## 2. Technical verification (Tasks 3.1–3.3)

| Check | Result |
|---|---|
| CPU compileall | PASS |
| Config / team shaping unit tests | 6/6 + 2/2 PASS |
| GPU training smoke, AA seed 0 | 2 iterations / 9600 steps, resumed to 10 / 48000 |
| Runtime checks | 7/7 PASS |
| PPO weight update | 16 tensors changed; max absolute delta .2699370384 |
| Team shaping probe | 1200 steps each at alpha 1, .5, 0; two asymmetric dense events per setting; max error 0 |

Evidence: [smoke artifacts](../../results/self_play/paper_faithful/smoke_test/). Runtime project commit 8963b021b028bb3c035dcab89a30b296a98489be, upstream 739950a079cdaed5a44fcc662efc40244c205d06. CPU results are from a pasted Kaggle excerpt without checkout SHA or original log. The GPU smoke ZIP contains metrics and checks, not checkpoint binaries. Resume was tested in two processes within one Kaggle session, not across a full reset. Sparse reward was zero in the team-shaping probe, so nonzero sparse handling was not directly verified. No formal performance or convergence claim.

## 3. Training and evaluation plan (Task 3.5 / Stage 4)

Use the [five training notebooks](../../notebooks/self_play/) and the verified Python 3.10 / TF 2.12 / Ray 2.2 stack. They pin the training revision: never change the project or upstream fingerprint while resuming. Use a dedicated upstream clone and preserve the entire run directory. Start seed 0 per layout, then expand to seeds 1 and 2 after pilot review. Formal plan: 15 runs, 30,024,000 environment steps. Cramped Room, Asymmetric Advantages and Coordination Ring pilots were reported in progress on 08/12; other layouts pending verification.

Use the [evaluation protocol](../../../docs/evaluation_protocol.md) and [evaluation smoke notebook](../../notebooks/evaluation/evaluation_smoke_test.ipynb) separately from training. Evaluation smoke, timing pilot, HProxy verification and formal results remain pending. No PPO-BC training changes.

For fresh CLI runs use the dedicated upstream clone, set PYTHONPATH to project root and upstream/src, and invoke:
```sh
python overcooked/scripts/self_play/train_selfplay_session.py --repo-root /path/to/upstream --output-root /path/to/results --profile paper_faithful --layout asymmetric_advantages --seed 0 --isolated-team-shaping
```
For a short training smoke, use a different output root and add --segment-iterations 2; for resume use the original fingerprints and --resume.

## 4. History and limitations

Legacy training results are in [outdated_repo](../../../outdated_repo/self_play/README.md); never use them as current-profile evidence. [Original separate reports](../../../outdated_repo/self_play/report_cleanup_20261208/README.md) are archived unchanged. Configuration, evidence and results are kept separately; update this report only when new verified findings arrive.
