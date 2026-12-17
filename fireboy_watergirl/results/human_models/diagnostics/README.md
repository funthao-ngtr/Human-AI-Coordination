# Human Model behavior diagnostics

**Offline and native diagnostic evidence, 17 Dec 2026. Complete 16/16 replay and greedy jobs on the 30-epoch baseline.** Existing trained checkpoints and original source demonstrations were inspected; no training, reward, observation, checkpoint selection or release-gate changes.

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

## Native diagnostic protocol

Run [human_model_diagnostics.ipynb](../../../notebooks/formal_training/human_model_diagnostics.ipynb) with the two private input ZIPs. The script compares recorded native outcome to forced repeat-2 open-loop actions over the original recording length. It also measures stable/unstable anchor and even-tick jump-onset predictions from exact native replay, reports agreement with archived confusion matrices, and evaluates greedy vs matched independent stochastic seeds (10 per model by default, configurable to 50). A recording that finishes before the alternative trajectory does is counted as recording_exhausted, not timeout. The replay intervention isolates action-hold mismatch; it does not measure a retrained repeat-1 policy. No raw demonstration, personal identifiers, checkpoint tensors or individual source trajectory outputs committed.

The offline audit passed on the uploaded source archive and Human Model output. Kaggle runtime on commit 333033bfbae9d69f70b2380d3546ea119263cbfe subsequently completed all 16 replay and 16 greedy jobs; see below. The optional converted-shard byte audit was not run. No official training approval.

## Native results (30-epoch baseline)

[Runtime aggregate report](runtime_report.json), [offline persistence baseline](persistence_baseline.json). ZIP integrity and per-job cache/result consistency verified, selected checkpoint hashes match offline report, exact native replay outcomes and original stable confusion matrices match in all 16 jobs. The optional converted shard byte audit is not included.

| Level | Recorded success / episodes (both validation splits) | Forced repeat-2 success / recordings | Forced repeat-2 death | Recording exhausted | Greedy success (BC + HProxy, n=20) | Matched stochastic success (n=20) |
|---|---:|---:|---:|---:|---:|---:|
| L1 | 4/7 | 2/7 | 3 | 2 | 0/20 | 0/20 |
| L2 | 4/5 | 1/5 | 2 | 2 | 0/20 | 0/20 |
| L3 | 4/4 | 2/4 | 0 | 2 | 0/20 | 17/20 |
| L4 | 4/6 | 0/6 | 1 | 5 | 0/20 | 0/20 |
| L5 | 4/4 | 1/4 | 0 | 3 | 0/20 | 14/20 |
| L6 | 4/8 | 1/8 | 4 | 3 | 0/20 | 0/20 |
| L7 | 4/17 | 0/17 | 3 | 14 | 0/20 | 0/20 |
| L8 | 4/4 | 2/4 | 0 | 2 | 0/20 | 9/20 |
| Total | 32/55 | 9/55 | 13 | 33 | 0/160 | 40/160 |

Under greedy decoding all 160 episodes timeout, with zero takeoffs and zero hazard crossings. Matched stochastic decoding: 40 successes, 62 deaths, 58 timeouts. Full previous stochastic report: 199/800 successes. Replay intervention: 9/32 successful recordings retain success, 6/32 change to death, 17/32 finish recording without terminating; 16/23 original deaths exhaust the recording, 7 remain deaths. Recording exhaustion is a censored open-loop result, not a native timeout. Forced repeat-2 open-loop replay cannot establish that a closed-loop repeat-2 policy cannot solve the task; the existing PPO H1N pilots provide counterexamples. Use cadence findings to interpret imitation-data alignment rather than unilaterally alter the shared PPO interface.

| Held-out stable-anchor metric | BC | HProxy |
|---|---:|---:|
| Stable role labels | 26,705 | 29,315 |
| Model micro accuracy | 96.09% | 96.44% |
| Copy preceding recorded human action (oracle offline baseline) | 96.32% | 96.52% |
| Binary jump recall on stable labels | 94.67% | 94.73% |
| Binary jump recall at even-tick jump-command onsets | 0/124 | 0/164 |

All 288 even-tick recorded jump-command onsets are classified as non-jump. The H1N observation contains current velocity, grounded and jump-held information, which can support persistence prediction without learning transitions; this is a plausible explanation, not proof of feature causality. High aggregate accuracy is no evidence of correct onset timing. A copy-previous-action baseline uses the preceding *recorded* human action and is not an autonomous policy evaluation. Recommendation: train-only event-aware transition/onset balancing and report onset-specific metrics, keeping official H1N observation/reward/repeat unchanged unless separately justified. The [historical event-aware pilot](../../../docs/method_transfer/human_event_aware_pilot.md) trained 100 fixed epochs without early stopping but did not resolve autonomous success. Existing baseline candidates are now reselected by success → reward → death (without retraining); see the same report for the offline ranking and pending re-export. The unrun unweighted 100-epoch candidate is retired; lengthening alone may reinforce the persistence shortcut. Keep the 30-epoch baseline and event-aware results separate. No checkpoint reselection using independent results.
