# Task 4.2 — Paper vs experimental setup

Nguồn: [Carroll et al. 2019, arXiv v2](https://arxiv.org/pdf/1910.05789), Section 5 pp5–6, Appendix A–C pp13–15. Kế thừa [Task 6 implementation audit](../reproduction/paper_implementation_comparison.md) và [hyperparameters](../reproduction/hyperparameter_comparison.csv), không sao chép toàn bộ bảng chi tiết.

| Điều kiện | Paper | Actual | Phân loại |
|---|---|---|---|
| Layout | 5 classic | cùng 5 tên layout; Counter Circuit variant o_1order | retained scope; exact dynamics not certified |
| Runtime | Baselines | RLlib TF2, upstream 739950a | author port |
| PPO architecture | 3 conv 25 filters + 3 dense width 32 | width 64, same layer counts | adapted |
| BC | 64 features, 2×64 | 96 features, 2×64 | adapted |
| PPO batch/epochs | 12000/8 | same | retained |
| SP minibatch | 2000 | 2000 | retained |
| PPO-BC minibatch | 800–1200 | 2000 | adapted |
| PPO LR/GAE/clip/VF | Tables2–3 | upstream SP recipe, constant LR; layout-specific | adapted |
| Parallel | 30 environments | 2 workers, not identical unit | resource reduction |
| Training seeds | 5 | 3 (0–2) | resource reduction |
| Training budget | Figure8 ~6–10M; Figure9 ~8–16M (FC ~9M) | 5.004M each | reduced |
| Horizon | 400 | 400 | retained |
| Rollouts | 100 per DRL condition | 100 per seed/order; 200 combined HProxy | retained per cell |
| Player order | solid and switched shown separately | both separately and equally averaged | retained |
| Human data | 16/17/16/12/15 joint trajectories after filtering; two sets | upstream TRAIN/TEST files; prior audit 63/23 trials, zero shared trial IDs, global participants overlap | split evidence, different preprocessing/feature scope not fully certified |
| Human model selection | 5 BC + 5 HProxy; proxy slightly better self-play | BC seed0; HProxy candidates 0–7; fallback all 5 | not reproduced |
| Stuck handling | random action when stuck ≥3 timesteps | port behavior; exact parity unverified | unverified |
| Reward | team cumulative sparse for evaluation | counted once; 20/soup, horizon400 | retained definition; exact environment parity unverified |
| Gold standard/PBT/human study | included | out of scope | not reproduced |

Paper Figure 4(a) is the matched proxy evaluation reference; Fig4(b) PBT, Fig5 planning, Fig6 real humans and Fig10 gold-standard training are not substitutes. Fig8/9 are training only. Figure 4 solid/hatched indices are interpreted as ordinary/switched, mapping to project first/partner-first is an assumption; combined average is order-invariant. No exact replication claim.
