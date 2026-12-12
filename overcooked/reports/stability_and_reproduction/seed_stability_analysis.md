# Task 5.1–5.3 — Độ ổn định

Primary seeds 0–2; no supplementary replacement. [Seed table](seed_statistics.csv), [episode table](episode_statistics.csv), [seed plot](seed_stability.png), [episode boxplot](episode_distribution.png). Sources: Task 3 verified summaries and original formal PPO episode CSVs.

| Layout | SP training mean ± SD | PPO-BC training mean ± SD | SP eval seeds 0/1/2 | PPO-BC eval seeds 0/1/2 |
|---|---:|---:|---|---|
| cramped_room | 230.07 ± 6.92 | 160.07 ± 5.08 | 79.10 / 23.20 / 93.50 | 100.20 / 132.00 / 133.10 |
| asymmetric_advantages | 428.60 ± 6.13 | 176.07 ± 3.49 | 111.70 / 123.70 / 112.40 | 96.20 / 112.80 / 109.20 |
| coordination_ring | 184.53 ± 11.69 | 120.13 ± 3.86 | 74.20 / 85.20 / 89.90 | 100.80 / 96.70 / 102.70 |
| forced_coordination | 177.87 ± 0.99 | 50.07 ± 8.14 | 15.90 / 11.10 / 14.90 | 25.60 / 22.20 / 26.60 |
| counter_circuit_o_1order | 105.47 ± 91.34 | 93.93 ± 2.84 | 19.80 / 12.00 / 2.60 | 55.40 / 47.30 / 49.50 |


SP Cramped Room/AA/FC final training spread relatively small; Ring early learning differs by seed; CC seed2 fails (zero symmetric reward), retained. PPO-BC training final spread is smaller in CC than SP; this does not imply better self-play competence because partners differ. SP HProxy Cramped Room has substantial seed spread (mean SE 21.44); PPO-BC SE 10.79. FC PPO-BC position gap 46.8 vs 2.8 dominates order-averaged interpretation. Three seeds are too few to claim population stability. BC has only one training seed per layout; between-seed dispersion undefined. See Task 3 curves; SP numeric training history only milestones.

## Episode distribution (both orders pooled, three seeds)

| Layout | Method | min–max | median | mean ± SD | zero % | top 10% share | Tukey flags |
|---|---|---|---:|---:|---:|---:|---:|
| cramped_room | self_play | 0–160 | 60.00 | 65.27 ± 45.18 | 17.67 | 20.89% | 0 |
| asymmetric_advantages | self_play | 0–300 | 120.00 | 115.93 ± 73.55 | 7.83 | 20.53% | 0 |
| coordination_ring | self_play | 0–140 | 80.00 | 83.10 ± 34.07 | 3.17 | 15.88% | 0 |
| forced_coordination | self_play | 0–80 | 0.00 | 13.97 ± 16.91 | 51.50 | 33.65% | 19 |
| counter_circuit_o_1order | self_play | 0–80 | 0.00 | 11.47 ± 15.35 | 57.50 | 38.66% | 12 |
| cramped_room | ppo_bc | 0–180 | 120.00 | 121.77 ± 35.55 | 0.83 | 13.66% | 15 |
| asymmetric_advantages | ppo_bc | 0–260 | 100.00 | 106.07 ± 62.62 | 2.67 | 20.65% | 0 |
| coordination_ring | ppo_bc | 0–160 | 100.00 | 100.07 ± 33.31 | 0.67 | 14.06% | 4 |
| forced_coordination | ppo_bc | 0–100 | 20.00 | 24.80 ± 28.21 | 46.50 | 31.85% | 0 |
| counter_circuit_o_1order | ppo_bc | 0–120 | 60.00 | 50.73 ± 33.51 | 20.17 | 19.84% | 0 |


SD is sample SD; quantiles linear interpolation; Tukey flags outside Q1−1.5IQR/Q3+1.5IQR are descriptive, not errors and never removed. Top 10% share = sum of highest ceil(0.1N) returns / total; undefined if total zero. Zero fraction and top-tail share quantify dependence on successful episodes. Soup distribution is reward divided by 20, not independent outcome. Pooled episodes combine seed and order effects; per-seed/order rows retained for diagnosis, not treated as independent training replicates. BC raw episodes unavailable; no fabricated boxplot or min/max. Fixed horizon 400. No new evaluation.
