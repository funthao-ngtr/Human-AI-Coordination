# Smoke evidence, 2026-12-11

Summary transcribed from the user's Kaggle archives: evaluation_smoke_remaining_1796930068847731455.zip (five successful cells; two initially blocked by serialized BC schedule infinity sentinel) and ppo_bc_smoke_retry_1796969782750980151.zip (two successful retries). Original ZIPs retained separately. Evaluator 7458f4ab4bb8916795957d1b9940fdade1b71622; upstream 739950a079cdaed5a44fcc662efc40244c205d06. 7/7 conditions, 21/21 valid episodes, no rollout failures. Three 400-step rollouts per cell; provisional seed-0 human models. PPO-SP and PPO-BC final training iteration 417, 5,004,000 environment steps. PPO-BC restore exact PPO/BC arrays checked; patch SHA256 d460157189ba9eff69619b4080a7b5292e256f8d2ca50d8dc77dcefc2875ec77. Adapter is only verified on Ring seed 0, not yet generalized or approved for formal evaluation. No cross-layout performance comparison or scientific conclusions from smoke.

## Remaining gates
- Timing pilot with 10 episodes/cell; not formal data.
- Human dataset split audit: artifact metadata declares TRAIN hash 5c9e67f62284b233dde900ca54f34e97e09925c1d5f5066bf8633cee6e7cd97d and TEST hash 4ec605a7560bfeb7f59be2d9e34fbd6b4ecb1419a22de1971082018c1239d42b across all 5 layouts. Distinct hashes alone do not establish disjoint trials. Raw data audit remains pending.
- Human model selection and rollout verification. Use fixed selected HProxy per layout, independent of PPO evaluation scores.
- All PPO-BC training artifacts and general provenance validation. Formal approval stays false. Do not require selected evaluation HProxy weights to equal provisional training-time proxy weights (which must remain recorded separately); training BC must retain exact hash.
