# Final RLlib Reference checkpoints

16 independently trained PPO Self-play models: 15 primary (all five layouts, seeds 0–2) and one supplementary (Counter Circuit seed 3). All final checkpoints are at iteration 417 / 5,004,000 environment steps. Counter Circuit seed 2 is retained. No intermediate checkpoints are included.

`checkpoint_manifest.csv` identifies each checkpoint path from the repository root and its source archive SHA-256. `checkpoint_sha256.csv` records SHA-256 and size of all 160 exported files. Each exported checkpoint file matches the corresponding committed checkpoint file in its source ZIP; manifest and session state agree. All six source ZIP CRC checks passed. No pickle was executed or deserialized; GPU restore still needs testing. Only use trusted original checkpoints. Full logs and intermediate checkpoints remain in original ZIPs.
