# Counter Circuit — supplementary seed 3

Completed on 2026-12-10. Independent fresh training; same 417 iterations and 5.004M environment steps as primary seeds 0–2. Final sparse training reward 161.6, five-game diagnostic 156; peak 175; last 50 mean 163.788 (sample SD 4.00559). This is **supplementary**, not a replacement for seed 2. The main three-seed result remains unchanged pending advisor guidance and formal evaluation.

| Scope | Training mean ± sample SD | Training SE | Diagnostic mean ± sample SD |
|---|---:|---:|---:|
| Primary seeds 0–2 | 105.47 ± 91.34 | 52.74 | 104.00 ± 90.16 |
| Exploratory seeds 0–3 | 119.50 ± 79.69 | 39.84 | 117.00 ± 78.07 |

A third seed with high task reward confirms that this configuration can learn the task; one failed seed remains, and four observations are not enough to establish failure probability or equivalence to the authors. Diagnostic scores are not formal evaluation. The paper does not establish the individual original seeds' failure outcomes.

[Executed notebook](../../../../../notebooks/self_play/rllib_reference/counter_circuit_o_1order/counter_circuit_seed_3_5m.ipynb) retains submitted outputs. Source ZIP SHA-256: `adc4c4f40ae2cf45ea76ddbbfd52edef5a7436b1ca07fccff08d0af1188854f0`. CRC, sequential finite metrics, fingerprint, runtime config and final checkpoint file presence checked against the actual ZIP. Resolved config differs from primary seed 0 only by seed and local patch hash; actual RLlib config identical. No new GPU checkpoint load test. Full raw CSV, logs and checkpoint binaries remain in the external ZIP. This folder contains selected milestone extracts, summary, diagnostic, config and provenance. One-seed across-seed SD/SE is undefined; within-trajectory last-50 SD is descriptive only.
