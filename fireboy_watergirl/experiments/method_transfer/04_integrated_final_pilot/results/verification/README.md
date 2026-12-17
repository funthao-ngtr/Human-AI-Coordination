# H1N native verification and representative seed replication — 17/12/2026

**Observed:** native wrapper parity PASS, human replay conversion PASS, representative H1N replication 8/8 complete. Retain the common 664-d, repeat-2, H1N design for Human Model training and integrated PPO pilots. This is not formal training approval and not evidence that all layouts are solved.

## Environment and human-data compatibility

- [Native parity](native_parity.json): 8/8 layouts, Gymnasium environment checks and exact observation/state agreement with archived pilot, reward/termination/duration agreement under tested actions; 6,162 scripted repeat-1 ticks (all eight successes), 39,661 repeat-2 decisions and 24 completed parity-test episodes. Tested repeat-2 trajectories include random and idle policies, so this does not establish scripted repeat-2 solvability.
- [Conversion report](conversion_report.json): all 372 reported source episodes / 345,925 native ticks replayed; zero maximum legacy observation error in each split, maximum legacy reward error 9.537e-8 (tolerance 1e-5), source split checks and outcome/termination checks in converter. 336,306 of 346,104 candidate role labels (97.17%) retained from stable repeat-2 blocks; 163,404/173,052 joint anchors are compatible for both roles. Per-role data do not imply simultaneous action equivalence at every anchor.
- BC train/val 144,630/26,705 role samples; HProxy train/val 135,656/29,315. Converted private shards and manifests were not submitted for this review; the training loader must audit them before use.

## Representative replication

Native experimental runner, L1/L3/L5/L8, independent seeds 1 and 2, 2M target physics ticks per run (16,000,552 actual total), H1N, repeat 2, 664-d, horizon 3600, random initialization/no curriculum. All eight runs completed; fixed 50 stochastic and 50 greedy independent report episodes per selected checkpoint for each seed. Four independent screening checkpoints (10 stochastic episodes each); do not confuse screening with report. Historical seed 0 from [original results](../summary.csv), same nominal configuration and protocol. Means/sample SD over three training seeds, not over individual episodes.

| Level | Seed 0 stoch | Seed 1 stoch | Seed 2 stoch | Mean ± sample SD (pp) | Greedy (seeds 0/1/2) |
|---|---:|---:|---:|---:|---:|
| L1 | 100% | 66% | 96% | 87.33 ± 18.58 | 100/0/100% |
| L3 | 100% | 100% | 100% | 100 ± 0 | 100/100/100% |
| L5 | 14% | 8% | 20% | 14 ± 6 | 0/0/0% |
| L8 | 100% | 98% | 46% | 81.33 ± 30.62 | 100/100/100% |

L1 recurrent hazard crossing/success; seed 1 greedy failure (water enters lava) and 34% stochastic death. L3 both levers and gates in all report episodes. L5 front plate 50/50 for both new seeds, back plate only 6/50 and 13/50, full success 4/50 and 10/50; stochastic timeout 92%/80%. L8 both new greedy policies succeed; stochastic seed 2 two-gate progression / final team lever is fragile (23/50 success, 27 timeouts). L4/L6/L7 original seed0 failures retained, not replicated here; L2 only historical seed0. No claim of all-layout or full-seed stability.

Outcome audit: L1 death episodes can have positive raw and discounted return; L5 and L8 have some timeout episodes with positive discounted return despite negative raw return. L8 seed2 has 27/27 stochastic timeouts with positive discounted return. This is an incentive-risk signal, not proof the agent intentionally exploits reward. Report success/death/timeout and inspect failures in integrated pilots; do not use shaped return alone. H1N kept unchanged to avoid tuning on held-out replication seeds and maintain matched methods. No proven absence of reward hacking.

## Evidence and limits

- [Per-run metrics](replication_summary.csv), [three-seed aggregate](three_seed_summary.csv)
- [Learning curve](learning_curve.csv), [checkpoint screening](checkpoint_screening.csv), [outcome audit](outcome_audit.csv)
- [Checkpoint hashes](checkpoint_hashes.csv), [upload provenance](artifact_manifest.json)

The provided JSON reports/ZIP were reviewed offline: all expected runs, configurations, report counts/outcomes, independent screening records and finite logged training metrics checked. Original binary weights, trajectories and human shards remain outside Git. Uploaded reports do not embed the Kaggle source commit; no independent native rerun or runtime hash certification is claimed. Native parity and conversion are recorded as report PASS, replication as completed evidence (not all-level learning PASS). Actual trained BC/HProxy, integrated PPO learning pilots, cross-method reproducibility and group source approval still gate formal training.
