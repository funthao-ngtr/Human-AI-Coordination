# PPO Self-play — training and Kaggle continuity plan

Scope: 5 layouts x seeds 0,1,2 = 15 independent formal runs. No PPO-BC changes.

## Go/no-go
1. Verify clean pinned upstream and dependencies; run relocated Task 3 tests and smoke.
2. Test segmented runner using resume_smoke: first invocation --segment-iterations 1, export entire run directory, restore it in a fresh session and invoke --resume. Confirm iteration 2 and 1600 timesteps, correct shared policy, restored weights/optimizer where inspectable, config equality and annealing continuity. This code is not yet end-to-end tested.
3. Run pilots A-D on cramped_room, seed 0 (96k nominal environment steps each). A/B use 2/4 workers with 4800 batch; C/D use 2/3 workers with 12000 batch. Three workers for D avoids rounding a 12000-step batch up to a multiple of 4 x 400; actual sampled steps still must be checked. Record wall time, actual timesteps, RAM/GPU observations, finite metrics and checkpoint integrity. Repeat selected recipe on harder layouts before formal launch. Estimate total quota using measured throughput and add buffer for saves/startup/evaluation.
4. Select one common batch/worker/step budget before experiments, coordinate with PPO-BC owner. Validate old dynamics and event shaping; choose upstream or paper-adapted recipe explicitly. Change formal_approved to true only after recorded validation. Candidate 1M steps/run, 15.048M total; 2M option only if feasible. Do not treat pilots as final results.
5. Run one layout/seed at a time. Do not start all 15 in one session.

## Session continuity
Seven-hour cap with 30-minute reserve by default, measured from runner start, not Kaggle session creation. If session is already old, pass a smaller --max-hours. Deadline checked between PPO iterations; hard shutdown can still occur during training/save. Save every five iterations (every iteration for resume smoke). State pointer is updated only after a checkpoint exists. Abrupt termination can lose work after last checkpoint. Raw RLlib logs and per-segment metrics may contain uncommitted/duplicate iterations after interruption; reconcile against committed checkpoint steps before learning curves.
Before ending session, copy the entire run directory to durable storage (download ZIP or publish a private Kaggle Dataset manually). /kaggle/working is not guaranteed durable. In a fresh session copy the archived folder into writable storage, use identical source/config/environment and --resume. Do not load untrusted pickle files. No automated cloud upload; verify backup can actually be opened. Keep latest two durable versions, do not delete previous backups until verified.
RLlib restore is intended to retain training state; exact rollout/RNG reproducibility across restarts is not guaranteed. The runner reapplies shaping using saved cumulative timesteps. Formal remains locked until actual cross-session tests pass.

## Example (from repository root, verified Python)
```bash
python overcooked/scripts/self_play/train_selfplay_session.py --repo-root /kaggle/working/overcooked_ai --output-root /kaggle/working/selfplay_session_results --profile resume_smoke --layout cramped_room --seed 0 --segment-iterations 1
# After durable backup and restore of the output tree:
python overcooked/scripts/self_play/train_selfplay_session.py --repo-root /kaggle/working/overcooked_ai --output-root /kaggle/working/selfplay_session_results --profile resume_smoke --layout cramped_room --seed 0 --resume
```
Existing Task 3 launcher is unchanged. New runner uses a separate Sacred orchestration path. No production execution or notebook update in this commit.
