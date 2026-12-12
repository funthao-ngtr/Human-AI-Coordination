# Task 4 — Đối chiếu kết quả và nguyên nhân

## Reference extraction
[Paper](https://arxiv.org/pdf/1910.05789#page=6) Figure 4(a), p6: visually read bar tops against y-axis 0–250 (baseline 359 px; 50 points ≈42 px in inspected rendering). Round to whole reward units; approximate reading tolerance ±5 points is a heuristic, not statistical error. Counter Circuit white SP+SP bar is obscured by legend and left blank; no invented number. Equal-weight average of solid and hatched bars is derived, not directly printed. Figure 8 p14 and Figure 9 p15 endpoint rewards/budgets are rough visual estimates, ±15 reward and ±0.5M steps; not exact raw observations. Direct text/table protocol rows separately marked. Paper error bars are seed SE; not digitized here. No formal hypothesis test against digitized values. See [reference CSV](paper_reference_results.csv), [setup](paper_vs_implementation.md), [comparison CSV](paper_vs_replication.csv).

| Layout | Paper SP+H approx | Actual SP+H | Paper PPO-BC+H approx | Actual PPO-BC+H | Paper advantage | Actual advantage |
|---|---:|---:|---:|---:|---:|---:|
| cramped_room | 103 | 65.27 | 160 | 121.77 | 57.0 | 56.50 |
| asymmetric_advantages | 70 | 115.93 | 125 | 106.07 | 55.0 | -9.87 |
| coordination_ring | 70 | 83.10 | 128 | 100.07 | 58.0 | 16.97 |
| forced_coordination | 30.5 | 13.97 | 67 | 24.80 | 36.5 | 10.83 |
| counter_circuit_o_1order | 30.5 | 11.47 | 62.5 | 50.73 | 32.0 | 39.27 |


## Findings
- SP+SP actual means 230.20/436.60/184.60/178.60/104.53; SP+HProxy 65.27/115.93/83.10/13.97/11.47. Every layout drops, supporting the descriptive direction of the paper. The proxy is suboptimal so this alone cannot isolate coordination failure from partner capability; gold-standard control not available.
- PPO-BC exceeds SP+HProxy in 4/5 layouts; Asymmetric Advantages reverses the paper's order-averaged direction. On the ordinary order the paper SP~37 vs PPO-BC~72; actual 132.73 vs 93.27. On switched order paper ~103 vs ~178; actual 99.13 vs 118.87. Thus actual advantage is order dependent. PPO-BC exceeds BC mean in all five actual layouts, but paper's Asymmetric Advantages BC exceeds PPO-BC on ordinary order. Do not claim identical ranking everywhere.
- Actual Cramped Room/Ring/FC/CC PPO-BC means below approximate paper; AA also below order-averaged paper. SP AA self-play 436.6 vs paper ~167 is a large discrepancy, not explained by plotting error. Do not equate higher score to better replication.

## Causes and certainty
| Factor | Evidence | Status / interpretation |
|---|---|---|
| Training budget | 5.004M vs longer Fig8/9 curves | confirmed difference; causal contribution untested |
| Seeds | 3 vs 5; CC SP seed2 zero in symmetric evaluation | confirmed difference and observed seed dependence; general effect uncertain |
| Rollouts | 100 per seed/order matches paper | not a demonstrated reduction; different RNG/aggregation and finite sampling possible |
| Model/optimizer | width 64 vs32; BC96 vs64; SP recipe for PPO-BC instead Table3 | confirmed differences; no ablation isolates effect |
| Curriculum | shorter transition, constant LR | confirmed config difference; AA training late drop observed but causation untested |
| HProxy | fallback all five; selection reward below BC | confirmed deviation; changed partner capability plausible explanation for low FC/CC, not quantified |
| Position | FC PPO-BC 46.8 vs2.8; AA order reversal | confirmed asymmetry; specific mechanism not inspected |
| Environment | RLlib port old_dynamics=True; AA reward unusually high | plausible dynamics/encoder/order/reward semantics mismatch; no exact parity test, not claim bug |
| Data | distinct source files and trial split evidence; final trajectory audit incomplete | partial evidence; no claim of leakage or full independence |
| Sampling | stochastic port and original unstuck parity not verified | plausible behavioral difference, not confirmed effect |

No causal effect established by controlled ablation. Exact numeric replication not demonstrated. All comparisons use primary seeds including CC seed2; no selective replacement. Task 5 addresses stability; Fireboy & Watergirl transfer should preserve methods and document changed environment separately.
