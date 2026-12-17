# Human–Human dataset validation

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

## From collection to training

The [dataset archive](FireWater_Human_Model_Data.zip) uses 1,952 features per role. [Native replay conversion](../training/behavior_cloning/convert_h1n_dataset.py) reconstructs 664 features and aligns repeat-2 actions. The [conversion report](../experiments/method_transfer/04_integrated_final_pilot/results/verification/conversion_report.json) records retained sample counts per split. See the [model report](../docs/method_transfer/human_model_validation_report.md) for training and rollout findings.
