# Task 5.4–5.5 — Kết luận tái hiện Overcooked

## Phạm vi và tiêu chí
Đối chiếu [roadmap](../../../docs/project_roadmap.md) và [Task 1 evaluation acceptance §5](../../../docs/evaluation_protocol.md): matrix, pilot, metric definitions, smoke. Matrix 85 cells planned; SP 45 + PPO-BC 30 + BC 10 reported complete. 7500 PPO raw episodes audited, BC 1000 published summaries checked internally. Timing pilot 70/70, smoke 21/21; 100 rollouts/cell retained. HProxy identity matched across PPO manifests. Separate Task 1 user rubric beyond this protocol not supplied; no invented acceptance threshold. [Implementation Task 6](../reproduction/paper_implementation_comparison.md), [Task 3](../../results/performance_analysis/), [Task 4](../paper_comparison/), [assessment CSV](reproduction_assessment.csv).

| Method | Strength | Limitation | Overall |
|---|---|---|---|
| SP | 15/15 training runs; same-partner competence; proxy drop on 5/5 layouts | CC seed2 fails; CR proxy seed spread; AA numeric discrepancy | Tái hiện một phần (trend tốt) |
| PPO-BC | 15/15 runs; proxy advantage 4/5; exceeds BC mean 5/5 | AA reversal; FC order dependence; proxy fallback; modified curriculum | Tái hiện một phần |
| BC | 5 trained models and separated source roles | one fixed training seed; raw evaluation not audited | Tái hiện một phần |

Both PPO methods complete 75.06M env steps each, same 5.004M budget/seed. SP extra CC seed3 separate. Observed SP+HProxy lower than SP+SP in all layouts; this is consistent with partner-shift hypothesis but does not isolate proxy suboptimality. PPO-BC advantage is descriptive, not statistical proof. No exact replication or full paper claim. Five seed target, original framework/hyperparameters, HProxy selection criterion and gold-standard/human study not reproduced. Exact environment parity and independent full training BC freeze verification remain open. Full SP raw 6255 rows and BC raw 1000 episodes unavailable; existing figures and summaries retained. No rerun required solely for documentation; missing artifacts can be imported when accessible.

## Transfer to Fireboy & Watergirl
The method-level evidence supports proceeding with transfer, not claiming the new environment will reproduce Overcooked rankings. Preserve PPO objective, fixed BC partner and independent HProxy data roles, seed-level uncertainty and matched evaluation. Adapt observation/action/reward/termination explicitly; report asymmetric roles separately and retain failures. Use controlled smoke tests and predeclared evaluation gates before interpreting results. This closes the available-evidence Overcooked analysis, with audit gaps documented rather than hidden.
