# PPO Self-play — Asymmetric Advantages — RLlib Reference

Training complete for seeds 0, 1, 2 at 417 iterations / 5.004M environment steps each. Formal evaluation pending. Project `fa535c1eea1df7299c7390e6d8681047c96f7f42`; upstream `739950a079cdaed5a44fcc662efc40244c205d06`; patch SHA-256 `544f7715e9392aa8fa6f0c502a962b8faaf4adc5131411a577aa4e2cd4f3ccca`. Source archive and provenance in [result extracts](../../results/self_play/rllib_reference/asymmetric_advantages/README.md). [Executed notebook](../../notebooks/self_play/rllib_reference/asymmetric_advantages/asymmetric_advantages_seeds_0_1_2_resume_5m.ipynb) and [recorded trainer config](../../configs/self_play/rllib_reference/actual_rllib_config_asymmetric_advantages_5m.json).

| Seed | Sparse 2M | Sparse 5M | Peak | Last 50 mean | Last 50 SD | Final entropy | 5-game diagnostic |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 458.4 | 426 | 461.6 | 435.78 | 7.08 | 0.966298 | 436 |
| 1 | 442.8 | 424.2 | 454.2 | 437.75 | 5.52 | 0.985760 | 432 |
| 2 | 452.6 | 435.6 | 464 | 438.35 | 4.88 | 0.956573 | 444 |

Training sparse mean ± sample SD: **428.60 ± 6.13**; diagnostic: **437.33 ± 6.11**. All three seeds learn high task reward; the final mean declines from 451.27 to 428.60. This is an observed late decline, not proof of a causal shaping effect.

Native per-agent shaping and shared sparse task reward counted once; RLlib total is a different metric. Next shaping factor is zero at endpoint but there is no extended post-shaping phase. Diagnostic is not formal 100-episode evaluation. Resource-adjusted RLlib reproduction, not exact 2019 reproduction or proof of convergence.
