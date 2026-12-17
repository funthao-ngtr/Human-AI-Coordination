# Human Model behavior diagnostics

**Offline evidence, 17 Dec 2026. Native replay and greedy evaluation pending.** Existing trained checkpoints and original source demonstrations were inspected; no training, reward, observation, checkpoint selection or release-gate changes.

## Recorded human behavior vs existing stochastic policies

All human episodes: 232/372 success (62.37%), 140/372 death. Four original splits are disjoint (15 pairs, 30 participants). Per-model held-out human recordings are small; human-all rates describe the collected dataset, not a held-out score. Model evaluation is 50 stochastic episodes per model per layout, same policy in both roles (not a real-human experiment).

| Layout | All source human success | Human BC validation | Human HProxy validation | BC stochastic success | HProxy stochastic success |
|---|---:|---:|---:|---:|---:|
| L1 | 30/58 | 2/4 | 2/3 | 4% | 2% |
| L2 | 29/35 | 2/3 | 2/2 | 0% | 0% |
| L3 | 29/29 | 2/2 | 2/2 | 88% | 90% |
| L4 | 29/48 | 2/4 | 2/2 | 4% | 0% |
| L5 | 30/30 | 2/2 | 2/2 | 48% | 90% |
| L6 | 29/72 | 2/3 | 2/5 | 0% | 0% |
| L7 | 28/72 | 2/8 | 2/9 | 0% | 0% |
| L8 | 28/28 | 2/2 | 2/2 | 40% | 32% |

Some human trajectories end in death; including failures in an imitation dataset can reproduce unsuccessful behaviors, but this does not establish causality. Large imitation-to-rollout gaps also occur in levels where humans succeed frequently.

## Jump commands and cadence

Pooled held-out stable-anchor confusion matrices: BC binary jump recall 94.67%, exact jump-action recall 92.04% (2,551 jump labels), HProxy binary jump recall 94.73%, exact jump-action recall 93.05% (3,036). Per-action recall, precision and support are in [offline_report.json](offline_report.json); zero support is reported as null. These are command predictions at demonstration states, not physical takeoff or success. L3 BC has 0/11 jump commands detected and L3 HProxy/L8 BC have no validation jump labels; do not interpret absent support as learning failure.

Of 346,104 role decision-anchor labels, 336,306 (97.17%) are stable; among 41,626 jump anchor labels, 39,372 (94.58%) are retained. Of 3,145 binary jump-command onsets, 1,592 start at odd ticks (50.62%); only 6 are observed single-tick odd onsets followed by a non-jump tick. Holding the first action of every block changes 9,798/691,850 recorded role-tick actions (1.42%), including 3,156 binary jump flags. These are action-level effects, not a measured loss of task success. Neither removing invalid repeat-2 labels nor the odd-onset statistic proves repeat 2 caused rollout failure.

The audit verified selected checkpoint file hashes, exact per-layout train/validation sample counts and the six validation class supports against the source action arrays. Converted shard byte identity still requires the original converted dataset for the optional full audit.

## Native checks still required

Run [human_model_diagnostics.ipynb](../../../notebooks/formal_training/human_model_diagnostics.ipynb) with the two private input ZIPs. The script compares recorded native outcome to forced repeat-2 open-loop actions over the original recording length. It also measures stable/unstable anchor and even-tick jump-onset predictions from exact native replay, reports agreement with archived confusion matrices, and evaluates greedy vs matched independent stochastic seeds (10 per model by default, configurable to 50). A recording that finishes before the alternative trajectory does is counted as recording_exhausted, not timeout. The replay intervention isolates action-hold mismatch; it does not measure a retrained repeat-1 policy. No raw demonstration, personal identifiers, checkpoint tensors or individual source trajectory outputs committed.

The offline audit passed on the uploaded source archive and Human Model output. Runtime dependencies (PyTorch, Gymnasium, Pygame) were not installed in the local audit environment; native results are not yet available. Code and notebook syntax were checked. No official training approval.
