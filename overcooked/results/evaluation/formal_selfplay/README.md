# Primary formal Self-play evaluation — 2026-12-11

PASS: 45/45 cells, 4500/4500 valid episodes, zero evaluation errors. 15 completed 5.004M checkpoints (150 verified files), five selected HProxy models, 400-step horizon and evaluation seeds 20261202–20261301 per cell. All episode return = sparse reward = 20 × soups. Source archive SHA-256 and pinned commits in verification.json. Cell wall time 5185.06 seconds (86.42 minutes; excludes setup).

## Results (mean ± SE across three training seeds)

| Layout | SP + SP | SP + HProxy | HProxy + SP | Mean HProxy drop |
|---|---:|---:|---:|---:|
| cramped_room | 230.20 ± 4.39 | 62.13 ± 23.39 | 68.40 ± 19.57 | 71.65% |
| asymmetric_advantages | 436.60 ± 3.26 | 132.73 ± 7.03 | 99.13 ± 3.50 | 73.45% |
| coordination_ring | 184.60 ± 7.32 | 81.67 ± 5.21 | 84.53 ± 4.11 | 54.98% |
| forced_coordination | 178.60 ± 0.46 | 15.53 ± 2.34 | 12.40 ± 3.31 | 92.18% |
| counter_circuit_o_1order | 104.53 ± 52.28 | 12.53 ± 5.37 | 10.40 ± 4.59 | 89.03% |

The primary finding is a decrease in SP performance with the selected HProxy in all five layouts, consistent qualitatively with Carroll et al. (2019), Figure 4(a). Quantitative equivalence is not established: three rather than five training seeds, modern RLlib port, and fallback HProxy selection. Counter Circuit seed 2 (SP+SP return zero in all 100 episodes) is retained. Seed 3 is supplementary and is excluded from these tables. PPO-BC and BC baseline comparisons are pending.

## Evidence and scope

`episode_rewards.csv` is a lossless projection of the source episode CSVs for layout, seed, pairing, episode index, RNG seed, sparse reward, soups and episode length. Its Git blob SHA-1 was independently checked against the projection computed from the original ZIP. `seed_summary.csv` and `layout_summary.csv` are recomputed from that projection (minor floating-point formatting differences from the original aggregate are possible); within-episode uncertainty and across-training-seed uncertainty are distinct. The original archive contains additional shaped reward, runtime per episode, checkpoint paths, exact output summaries and logs; those full files and the executed notebook are NOT copied into this commit. Preserve the original archive and notebook externally. `verification.json` records independently checked counts and provenance from the submitted evidence.
