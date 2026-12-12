# Primary formal PPO-BC evaluation — 2026-12-12

PASS: 30/30 cells, 3000/3000 valid episodes, 15 final 5.004M checkpoints, 30 PPO and frozen BC restore verification records. Same five selected HProxy identities, evaluation seeds 20261202–20261301 and 400-step horizon as formal Self-play. Episode return = sparse reward = 20 × soups delivered. BC baseline is separate.

## Results (mean ± SE across three training seeds)

| Layout | PPO-BC + HProxy | HProxy + PPO-BC | Combined |
|---|---:|---:|---:|
| cramped_room | 120.87 ± 11.38 | 122.67 ± 10.37 | 121.77 ± 10.79 |
| asymmetric_advantages | 93.27 ± 7.10 | 118.87 ± 6.58 | 106.07 ± 5.04 |
| coordination_ring | 100.33 ± 3.18 | 99.80 ± 1.40 | 100.07 ± 1.77 |
| forced_coordination | 46.80 ± 4.04 | 2.80 ± 1.40 | 24.80 ± 1.33 |
| counter_circuit_o_1order | 51.07 ± 3.70 | 50.40 ± 1.63 | 50.73 ± 2.42 |

PPO-BC exceeds Self-play in four of five layouts on the combined player-order mean. Asymmetric Advantages is an exception. Forced Coordination exhibits strong player-order dependence. These results support the qualitative trend in Carroll et al. (2019), Figure 4(a), but do not establish numerical equivalence or statistical significance. The modern RLlib port, three rather than five training seeds, and fallback HProxy selection are limitations. Counter Circuit Self-play seed 2 remains in the primary cohort; supplementary seed 3 is separate.

## Evidence and scope

The episode projection uses exactly the same nine columns as formal_selfplay/episode_rewards.csv. Its Git blob SHA-1 matches the independently generated projection from the original ZIP. Per-seed and layout tables are recomputed from that projection; combined player orders are averaged within each training seed before across-seed uncertainty. Wall-clock cell time is not recorded in the supplied PPO-BC batch status, so wall_seconds is blank; episode_runtime_seconds_sum is the sum of measured rollout times, not cell wall time. The complete source ZIP (342 files), full runtime logs, checkpoint paths, shaped rewards and executed notebook should be preserved externally. The verification file identifies the original archive and commits.
