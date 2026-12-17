# Human Model validation report — selected baseline

**Selection complete; active models are the baseline/reselected models, not the event-aware pilot.** The reviewed archive SHA-256 is `02dcba0ef88bfe54418b601592b4f509597f33e58418edcbb78605fc8bfbd425`. Eight BC seed-0 models and eight selected HProxy models from 40 independently trained candidates. All 48 candidates and 16 selected reports are retained; weights and human trajectories remain private.

## Dataset and leakage

Native conversion PASS for 372 episodes (15 pairs, 30 participants), 664-d/6 actions and repeat-2 stable labels. All 16 per-layout/purpose training metadata records report one identity `daad3152f75b0860ec9332b295b7a6978264e078439998401014414b260d02ab`, leakage false. Summing the actual archived per-layout sample counts reproduces the conversion report exactly: BC train 144630, val 26705; HProxy train 135656, val 29315. Training-time loader checked four disjoint person/pair/episode groups and data alignment. This is recorded training evidence and conversion audit, not a fresh direct private-shard read.

## Validation, gap and independent stochastic rollout

Selected checkpoint metrics at best validation epoch; gap = validation NLL minus training NLL. Rollout is selected model controlling both roles, 50 episodes per model on independent report seeds. Not real-human evaluation.

| Layout | Purpose | Seed | Train NLL | Val NLL | Gap | Val acc | Macro-F1 | Report success |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| L1 | BC | 0 | 0.1162 | 0.1244 | +0.0082 | 97.60% | 0.772 | 4% |
| L1 | HPROXY | 0 | 0.0927 | 0.1845 | +0.0918 | 96.53% | 0.777 | 2% |
| L2 | BC | 0 | 0.1562 | 0.3170 | +0.1608 | 92.66% | 0.890 | 0% |
| L2 | HPROXY | 2 | 0.1773 | 0.2216 | +0.0443 | 95.22% | 0.920 | 0% |
| L3 | BC | 0 | 0.1271 | 0.3007 | +0.1737 | 94.81% | 0.475 | 88% |
| L3 | HPROXY | 3 | 0.1460 | 0.1267 | -0.0194 | 97.44% | 0.481 | 90% |
| L4 | BC | 0 | 0.1218 | 0.1667 | +0.0449 | 95.69% | 0.606 | 4% |
| L4 | HPROXY | 0 | 0.1373 | 0.1474 | +0.0101 | 97.06% | 0.640 | 0% |
| L5 | BC | 0 | 0.1049 | 0.2213 | +0.1164 | 92.44% | 0.489 | 48% |
| L5 | HPROXY | 3 | 0.1070 | 0.2681 | +0.1611 | 93.13% | 0.593 | 90% |
| L6 | BC | 0 | 0.1251 | 0.1832 | +0.0581 | 96.36% | 0.944 | 0% |
| L6 | HPROXY | 4 | 0.1340 | 0.1596 | +0.0255 | 96.65% | 0.945 | 0% |
| L7 | BC | 0 | 0.1440 | 0.1826 | +0.0386 | 96.22% | 0.929 | 0% |
| L7 | HPROXY | 3 | 0.1349 | 0.1720 | +0.0371 | 96.42% | 0.918 | 0% |
| L8 | BC | 0 | 0.1132 | 0.1264 | +0.0132 | 97.13% | 0.481 | 40% |
| L8 | HPROXY | 4 | 0.1266 | 0.1368 | +0.0103 | 97.05% | 0.633 | 32% |

Positive generalization gaps, notably BC L2/L3 and HProxy L5, warrant caution; they do not justify declaring all models overfit or training more epochs. High validation accuracy does not imply reliable closed-loop behavior: see [diagnostics](../../results/human_models/diagnostics/README.md), rare jump onset failure and 160/160 greedy timeouts. The historical event-aware pilot was not adopted. The [learning curves](../../results/human_models/learning_curves.csv) and [candidate metrics/checkpoint fingerprints](../../results/human_models/candidate_screening.csv) preserve all candidates. 

BC seed 0 fixed; HProxy ranks success, raw undiscounted return, lower death, ordinary validation NLL, seed. Reselection was a documented post-hoc methodological choice based on screening, not independent report evaluation. [Detailed reselection criteria, independent results and limitations](human_event_aware_pilot.md). Fixed selected checkpoints are inputs to the shared comparison, HProxy only for evaluation. Do not retrain or reselect based on formal PPO outcomes.
