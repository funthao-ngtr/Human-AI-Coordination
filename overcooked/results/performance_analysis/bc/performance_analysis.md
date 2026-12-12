# BC — Task 3

Five supervised BC models (seed 0), 540 epoch records extracted from existing bc_training_history.json. All expected epoch counts and finite series pass. Loss and validation loss are supervised metrics, not PPO reward or environment timesteps. Accuracy and LR are retained in training_metrics.csv.

Formal evaluation reused the original BC summary: 1,000 episodes, 100 per layout/order, 200 per layout. Recalculated pooled means, pooled sample SD (including within-order and between-order contributions), and SEM from the position summaries; all match. Raw episode archive located in Library but raw-byte access denied. Mean soups are derived from sparse reward/20 and episode length 400 from the published protocol; these are not independently verified raw records. Only one trained BC model per layout, so between-training-seed SD/SE are not estimable (blank, not zero). See [comparison](../comparison/performance_analysis.md).
