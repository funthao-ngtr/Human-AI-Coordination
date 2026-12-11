# Task 5.2 — Environment interface and integration status

Cập nhật 11/12/2026. **Native environment PASS WITH LIMITATIONS; Self-play integration demonstrated in exploratory runs; BC/data parity pending.**

## API contract
Import from environment.env import FireWaterEnv (not legacy). reset(seed, options) returns observation dictionary and info. step([fire, water]) returns observation, shared scalar reward, terminated, truncated, info. One joint action is one physics tick; two agent transitions for shared-policy rollout. Team return counted once, not sum of duplicated agent rewards.

Observation: float32 vectors of length 1952 = 8 + 2*12 + 128*15. Header contains role identity (fire=0, water=1), level and time information. Player and object blocks encode positions, movement, geometry, ownership and mechanism state. Fixed group order and zero padding. Full details in [environment design](../gymnasium_environment/environment_design.md). Detector history is not fully observable; Markov sufficiency not established. Do not feed privileged info to policy unless protocol explicitly permits it.

| ID | Action |
|---|---|
| 0 | IDLE |
| 1 | LEFT |
| 2 | RIGHT |
| 3 | JUMP |
| 4 | LEFT_JUMP |
| 5 | RIGHT_JUMP |

Role-specific hazards and exits. Both actions processed in one environment tick, with documented internal update order. Success requires both at correct exits simultaneously and no death. Death of either agent terminates episode. Horizon defaults to 3600, timeout truncated if no terminal event. Reset clears reward/detector history. Training wrapper must explicitly document timeout bootstrap/terminal handling; reward pilot changes are experimental, not environment contract changes.

## Verified repository evidence
[Task 3 report](../gymnasium_environment/environment_test_report.md) records native Windows and Linux runs: 67/67 tests, checker 10/10 levels, scripted replay 10/10, random smoke 30/30. These are existing verified native artifacts, not new tests. Scripted replay is feasibility evidence, not learned policy performance. Earlier conversation reports newer Kaggle smoke results; archive exact notebook/logs before treating those as repository-backed evidence.

Reproduce from fireboy_watergirl:
```bash
python -m pip install -r configs/gymnasium_environment/requirements-environment.txt
python scripts/environment_validation/native_verify.py
```

## Cross-pipeline consistency gate (not yet certified)
| Check | Status | Acceptance |
|---|---|---|
| Native reset/step/termination | PASS WITH LIMITATIONS | Existing Task 3 report |
| Self-play joint rollout | Exploratory smoke reported PASS | Archive exact source, config, logs and checkpoint evidence |
| Human logger action IDs and timing | Pending | Compare logger schema and ticks with actions.py; verify paired action alignment |
| Human observation -> BC features | Pending | Compare encoder order, dtype, normalization and role IDs; verify offline vs online feature equality |
| GUI vs headless physics | Pending | Replay matched input sequences; compare positions, collisions, jump, controls, hazard and terminal outcomes |
| BC/HProxy checkpoint runtime | Pending | Load checkpoints and execute both roles; verify action mapping, finite outputs and frozen BC weights |
| Training vs evaluation | Partial | Match env version, max steps, task reward and action semantics; report deterministic/stochastic modes |
| Reward freeze | Task 5.3 pending | Keep original metric distinct from shaping, same reward for SP and PPO-BC |

Limits: progress fallback zero in base env; V3 hard maps lack gray gem; retry action absent; detector coverage conservative; GUI parity not proven. Keep train levels 1–8 and held-out test 9–10; no scripted test trace in training/tuning. PPO-BC audit deferred until teammate finishes. No claim Task 5.2 fully accepted.
