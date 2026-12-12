# Final PPO-BC RLlib Reference checkpoints

15 primary models, five layouts and seeds 0–2. All final checkpoints are iteration 417 / 5,004,000 environment steps. No intermediate checkpoints. Source checkpoint files are byte-identical to the original training ZIPs. The exported `config.pkl` is also copied next to each checkpoint for parity with Self-play. Original session state retains the training-time checkpoint path; `checkpoint_manifest.csv` provides repository paths. The evaluation bundle is reconstructed using `evaluation_bundle_paths.json` and `evaluation_bundle_manifest.json`, with every original member hash checked. Runtime restore/rollout not yet tested.

BC training weights are preserved in `overcooked/data/ppo_bc/human_models`, separately from the selected HProxy in `overcooked/data/human_models`. No model selection or training occurs here.
