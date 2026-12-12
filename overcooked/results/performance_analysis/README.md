# Task 3 — Training metrics and evaluation performance

- [Self-play](self_play/): training metrics (milestones), seed audit, learning curves, evaluation summary.
- [PPO-BC](ppo_bc/): complete 417-iteration training metrics, seed audit, learning curves, evaluation summary.
- [BC](bc/): supervised training history, epoch audit, loss curves, evaluation summary.
- [Comparison](comparison/): matched HProxy summary, reward/soups charts and descriptive analysis.

All five actual layouts, primary seeds only. Existing source files remain unchanged. PPO evaluation rechecked from 7,500 raw episodes; BC summary rechecked from position aggregates. SP full log and BC raw episodes unavailable because Library ZIP raw-byte materialization was denied. No missing values fabricated. See [performance analysis](comparison/performance_analysis.md) for details and limitations.

The existing full-resolution Self-play sparse reward figures have also been extracted unchanged from the notebooks into [original_layout_curves](self_play/original_layout_curves/), so they are accessible as PNG files without rerunning or replotting. The consolidated Self-play chart remains milestone-only.

[Next: Task 4 paper comparison](../../reports/paper_comparison/) · [Task 5 stability and conclusion](../../reports/stability_and_reproduction/overcooked_replication_conclusion.md). Historical 2M logs referenced in analysis are preserved at [archive](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/564c9e59b0f2c7973462f22f9550010a1154630e/outdated_repo).
