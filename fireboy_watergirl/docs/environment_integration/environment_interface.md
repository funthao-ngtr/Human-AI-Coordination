# Original 1952-dimensional collector environment — historical integration evidence

For current PPO training, see [H1N interface (664 dimensions, repeat 2)](../method_transfer/environment_interface.md). This historical document describes the collector/native interface before method-transfer adaptation and is retained to explain data conversion.

Cập nhật 12/12/2026. **Native environment và collector–BC contract tests PASS; formal training/evaluation integration partial.**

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


## Cross-pipeline source audit

Nguồn snapshot 270c258d04cd2351729b9b049b30863b345856ac. Collector chính là [collect_human_data.py](../../collect_human_data.py), không phải legacy sparse logger. Collector import FireWaterEnv, reset với MAX_STEPS=3600, tạo joint action fire/water bằng key_action, gọi env.step rồi EpisodeRecorder.record. Render đọc state từ chính env. Do đó shared physics giữa collector hiện tại và native environment được xác nhận ở source; chưa chứng minh deployed build và dataset thực tế cùng revision, cũng không khẳng định legacy GUI parity.

| Check | Evidence | Status |
|---|---|---|
| Observation | observations.py: Dict fire/water float32 (1952,), role index 0/1; collection.py OBS_SIZE=1952, checks finite and role | source match |
| Action | actions.py MultiDiscrete([6,6]); collector key_action + tests/test_human_data_collection.py six IDs and cancellation | source match |
| Timing | collector one env.step then record each tick; recorder checks state.step=count+1 | source match |
| BC alignment | header initial observation, transition t contains action and next_observation | PASS in recorder-to-BC integration test |
| Reward | env returns shared float; recorder accumulates once; info contains component breakdown | source match |
| Termination | mechanics: success both correct exits/no death; any death terminal; horizon truncated only if not terminal | source match; existing native tests |
| Reset | env rebuilds level, players, reward and tracker | existing native tests |
| Simultaneous action | two actions collected before movement, fire/water processed in fixed order then controls/lifts/doors/hazards | joint tick, not mathematical simultaneous integration |
| Native tests | native_summary.json checker 10/10, replay 10/10, smoke 30/30; historical report 67 tests | historical native evidence; separate current 69-test run below |
| Human data | per-tick firewater-hh-v2, validator checks schema and transition sequence | source match; cleaned real data not audited here |
| SP / PPO-BC trainer | training folders only .gitkeep in snapshot | runtime not verified |
| Evaluation | evaluation folder only .gitkeep | runtime not verified |
| Reward freeze | base v3 zero route progress, hard maps no gray gems | unresolved protocol decision |

## BC dataset contract
Use exported gzip JSONL, not legacy sparse event snapshots. For each valid episode, read initial observation from header; for each transition use preceding obs for each role and corresponding joint action index, then replace obs with next_observation. No off-by-one. Convert float32, validate length/role/finite, label int64 0–5. Split by pair before flattening, not random ticks; levels 9–10 held out for evaluation, no fit/tuning; separate BC and HProxy training groups, no episode overlap. Exclude invalid/practice; timeout inclusion is explicit dataset policy, do not silently delete. The supplied reference loader is a contract utility, not a trained BC model.

## PPO and evaluation contract
Use canonical FireWaterEnv for both methods and evaluator, same level/reward/horizon/version; preserve role index, action order and stochastic mode documentation. One joint tick one environment step. SP shared policy samples both; PPO-BC routes frozen BC partner at reset and excludes BC from PPO update. Timeout bootstrap from final observation but no GAE across reset; success/death bootstrap zero. Reward summed once, no duplicated team return. Save per-role results and partner assignment. No test traces or held-out levels in tuning.

## Verification and acceptance
Run the existing native verification plus new interface tests from fireboy_watergirl (dependencies required):
```bash
python -m pip install -r configs/gymnasium_environment/requirements-environment.txt
python -m pytest -q tests/test_environment.py tests/test_human_data_collection.py tests/test_policy_interface.py
python scripts/environment_validation/native_verify.py
```
Windows PowerShell run reported by project owner after the interface update: `python -m pytest -q tests/test_environment.py tests/test_human_data_collection.py tests/test_policy_interface.py` — **69 passed, 2 warnings in 18.99s**. Both warnings concern infinite Box bounds in the Gymnasium checker; no failed tests. This covers the new 10-level joint-policy contract and synthetic recorder-to-BC pre-action alignment test. It is a user-reported local run, not an independent rerun or a cleaned human dataset audit. Need actual cleaned dataset build/replay checks and SP/PPO-BC rollout/update/restore and evaluator smoke with same config before full 5.2 acceptance. The existing environment contract is ready for integration; training and evaluation readiness are not synonymous with executed pipeline parity.
