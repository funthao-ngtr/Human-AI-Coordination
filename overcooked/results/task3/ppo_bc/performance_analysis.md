# PPO-BC — Task 3

All 6,255 original training rows (5 layouts × 3 seeds × 417 iterations) validated, unique sequential iterations and environment timesteps. No changes to original source. Use sparse team reward for curves; shaped episode_reward_mean retained separately. Source files retain learner diagnostics, BC partner fraction and runtime flags (logged flags are not independent proof of frozen weights).

Recomputed 3,000 HProxy evaluation episodes. Existing per-position and combined means and between-seed sample SD match. Both positions combined within each seed; all episode lengths 400 and reward = 20 × soups. No missing primary cells or duplicate episode keys. See [comparison](../comparison/performance_analysis.md).
