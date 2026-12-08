# Cramped Room — PPO Self-play formal training

Training complete: seeds 0, 1, 2; 417 iterations and 2,001,600 environment timesteps per seed. Project commit `fa535c1eea1df7299c7390e6d8681047c96f7f42`; upstream `739950a079cdaed5a44fcc662efc40244c205d06`.

This directory preserves the original final checkpoint copies and companion configs, logs, CSVs and plots. The full per-seed run trees (252 checkpoint directories, including the three finals) are not duplicated here. Keep the original full archive separately for resumability and intermediate checkpoint evaluation.

- Original archive: `selfplay_cramped_room.zip`
- SHA-256: `63b7c19b7ff690154207e4d5eeac6c12609d312d10724f38480be9c38bd2570f`
- ZIP CRC check: passed
- Final checkpoint files were inspected for presence and distinct policy-state hashes; inference was not run.
- Training reward is not held-out evaluation. No Human Model or PPO-BC results are included.

See `training_report.md` for the original report. `artifact_sha256.json` records SHA-256 checksums for the original result files. Treat pickled model files as trusted inputs only.
