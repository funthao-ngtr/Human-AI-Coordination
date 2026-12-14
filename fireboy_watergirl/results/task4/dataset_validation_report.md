# Task 4.4–4.5 — Human–Human dataset validation

Source: FireWater_Human_Model_Data v1 handoff, reports/dataset_statistics.csv, verify_summary.json, leakage_report.json and replay_parity.json. Results below are reported by the supplied preprocessing pipeline, not a new execution.

| Split | Participants | Episodes | Samples |
|---|---:|---:|---:|
| BC train | 14 | 161 | 296950 |
| BC val | 2 | 28 | 55362 |
| HProxy train | 12 | 156 | 279028 |
| HProxy val | 2 | 27 | 60510 |
| Total | 30 | 372 | 691850 |

Pair-level split keeps both agents of each episode together. Samples pair pre-action observation with action at the same timestep; terminal observation is excluded. Verification summary: PASS. Replay report: 372/372 identical observation, reward and outcome within tolerance 1e-5. PyTorch smoke tests report finite gradients for BC (loss 1.7722567) and HProxy (1.7796099). These are not trained-model results.

## Limitations
Levels 6–7 account for approximately 71% of timesteps. The team explains this by their greater gameplay difficulty and longer completion attempts; this explanation has not been independently tested. Preserve natural frequencies in the canonical dataset. IDLE accounts for approximately 56% of actions; report per-action metrics and per-level results. Each validation split contains only one pair, limiting generalization claims. Levels 3/5/8 have only successful demonstrations.

## Observation integration
The official main-branch environment/observations.py defines SIZE = 8 + 2*12 + 128*15 = 1952, matching the offline dataset dimension. Role is encoded in column zero (fire=0, water=1). Do not truncate or pad a 664-feature PPO observation to fit this model. Use the exact native encoder for the human policy and verify feature ordering, action mapping, step cadence and normalization against the training environment. The PPO training implementation and end-to-end integration remain to be verified. No trained Human Model rollout is claimed.

## Handoff status
Dataset archive, preprocessing scripts and full reports must still be uploaded; this report is a summary, not a replacement for those artifacts. Confirm participant sharing permission before publishing the dataset.
