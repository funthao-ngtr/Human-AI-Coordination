# Task 3 — Training metrics and evaluation performance

- [Self-play](self_play/): training metrics (milestones), seed audit, learning curves, evaluation summary.
- [PPO-BC](ppo_bc/): complete 417-iteration training metrics, seed audit, learning curves, evaluation summary.
- [BC](bc/): supervised training history, epoch audit, loss curves, evaluation summary.
- [Comparison](comparison/): matched HProxy summary, reward/soups charts and descriptive analysis.

All five actual layouts, primary seeds only. Existing source files remain unchanged. PPO evaluation rechecked from 7,500 raw episodes; BC summary rechecked from position aggregates. SP full log and BC raw episodes unavailable because Library ZIP raw-byte materialization was denied. No missing values fabricated. See [performance analysis](comparison/performance_analysis.md) for details and limitations.
