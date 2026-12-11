# PPO Self-play — Counter Circuit — RLlib Reference

Training complete for seeds 0, 1, 2 at 417 iterations / 5.004M environment steps each. Formal evaluation pending. Project `fa535c1eea1df7299c7390e6d8681047c96f7f42`; upstream `739950a079cdaed5a44fcc662efc40244c205d06`; patch SHA-256 `9c1ea4998a1286b94e27cc8c69cf371df9269836f7b850d48874fed324d8c43c`. Source archive and provenance in [result extracts](../../results/self_play/rllib_reference/counter_circuit_o_1order/README.md). [Executed notebook](../../notebooks/self_play/rllib_reference/counter_circuit_o_1order/counter_circuit_seeds_0_1_2_resume_5m.ipynb) and [recorded trainer config](../../configs/self_play/rllib_reference/actual_rllib_config_counter_circuit_o_1order_5m.json).

| Seed | Sparse 2M | Sparse 5M | Peak | Last 50 mean | Last 50 SD | Final entropy | 5-game diagnostic |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 122 | 157 | 170.2 | 158.73 | 1.64 | 1.137354 | 152 |
| 1 | 138.6 | 159.4 | 166 | 158.41 | 1.21 | 1.052678 | 160 |
| 2 | 0 | 0 | 3.2 | 0.59 | 0.56 | 1.420202 | 0 |

Training sparse mean ± sample SD: **105.47 ± 91.34**; diagnostic: **104.00 ± 90.16**. Seed 2 completed its budget but failed to learn sustained task reward: peak 3.2, final 0, last-50 mean 0.588, diagnostic 0. Retain it in all primary results. No proven implementation or resume cause; additional seed 3 is an optional supplementary experiment, not a replacement.

Native per-agent shaping and shared sparse task reward counted once; RLlib total is a different metric. Next shaping factor is zero at endpoint but there is no extended post-shaping phase. Diagnostic is not formal 100-episode evaluation. Resource-adjusted RLlib reproduction, not exact 2019 reproduction or proof of convergence.

## Supplementary seed 3 — completed

Seed 3: 5.004M steps, final sparse 161.6, peak 175, final diagnostic 156, last 50 sparse mean 163.788 ± 4.00559 (within-run SD). Exploratory all-four mean 119.50 ± 79.69 sample SD (SE 39.84); primary mean 105.47 ± 91.34 unchanged. No replacement of failed seed 2. [Supplementary evidence](../../results/self_play/rllib_reference/supplementary/counter_circuit_seed_3/README.md). Formal evaluation pending.
