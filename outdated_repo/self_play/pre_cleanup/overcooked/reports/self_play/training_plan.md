# PPO Self-play — training and Kaggle continuity plan

Scope: 5 layouts x seeds 0,1,2 = 15 independent formal runs. No PPO-BC changes.

## Go/no-go and current status

1. PASS: pinned upstream, dependencies, GPU computations, six unit tests and relocated Task 3 regression.
2. PASS (within one Kaggle session): paused after iteration 1, archived the run, unpacked into a new writable directory and restored in a fresh process to iteration 2/1600 steps. True session reset, bitwise rollout equivalence and durable off-session backup have not been tested.
3. PASS: pilot A on cramped_room, seed 0, 96k steps in 192.95 s. See [resource_pilot_report.md](resource_pilot_report.md). Select A (2 workers, batch 4800, minibatch 800). B-D are alternatives only; no additional timing pilot is mandatory unless runtime/resource issues arise. Watch the first formal run of each remaining layout and stop on invalid metrics or incompatible dynamics.
4. Approved Self-play budget: 417 iterations x 4800 = 2,001,600 nominal steps/run, 30,024,000 across 15 runs. Estimated 16.76 hours sequential, 20.12 hours with 20% buffer; fallback 209 iterations x 4800 = 1,003,200 per run, 15,048,000 total, estimated 10.08 hours with buffer. Self-play owner approved this budget on 2026-12-05. Reported quota display 00:28 / 30 hrs was interpreted as usage; confirm actual remaining quota before launching. PPO-BC implementation has not started; use this configuration as its reference, without blocking Self-play. Align evaluation protocol before comparison. If budgets must differ, report them explicitly and compare at matched training steps. Retain the pilot A shaping horizon of 600k as a deliberate adaptation; no further hyperparameter tuning based solely on this pilot.
5. Formal is enabled for Self-play; no formal training has been launched. Run one layout/seed per invocation; use the same pinned source revision and resolved configuration across all formal runs. Back up the complete run tree after each completed or paused segment. Do not change the project commit, upstream commit, or config mid-run because the resume fingerprint includes them. Separate timing pilot from formal experiment outputs.

## Session continuity
Seven-hour cap with 30-minute reserve by default, measured from runner start, not Kaggle session creation. If session is already old, pass a smaller --max-hours. Deadline checked between PPO iterations; hard shutdown can still occur during training/save. Save every five iterations (every iteration for resume smoke). State pointer is updated only after a checkpoint exists. Abrupt termination can lose work after last checkpoint. Raw RLlib logs and per-segment metrics may contain uncommitted/duplicate iterations after interruption; reconcile against committed checkpoint steps before learning curves.
Before ending session, copy the entire run directory to durable storage (download ZIP or publish a private Kaggle Dataset manually). /kaggle/working is not guaranteed durable. In a fresh session copy the archived folder into writable storage, use identical source/config/environment and --resume. Do not load untrusted pickle files. No automated cloud upload; verify backup can actually be opened. Keep latest two durable versions, do not delete previous backups until verified.
RLlib restore is intended to retain training state; exact rollout/RNG reproducibility across restarts is not guaranteed. The runner reapplies shaping using saved cumulative timesteps. The local archive/restore test passed, but external backup durability has not been demonstrated. Verify the actual durable copy before ending the first session.

## Example (from repository root, verified Python)
```bash
python overcooked/scripts/self_play/train_selfplay_session.py --repo-root /kaggle/working/overcooked_ai --output-root /kaggle/working/selfplay_session_results --profile resume_smoke --layout cramped_room --seed 0 --segment-iterations 1
# After durable backup and restore of the output tree:
python overcooked/scripts/self_play/train_selfplay_session.py --repo-root /kaggle/working/overcooked_ai --output-root /kaggle/working/selfplay_session_results --profile resume_smoke --layout cramped_room --seed 0 --resume
```
Existing Task 3 launcher is unchanged. New runner uses a separate Sacred orchestration path. No production execution or notebook update in this commit. See the resource report for the observed checks.


## Paper-faithful resource-adjusted profile

See [paper_faithful_report.md](paper_faithful_report.md) for the new candidate profile, source references, deviations, commands and pending verification. The historical formal and recovery results are not relabeled or discarded. This profile is not yet validated by a GPU run.
