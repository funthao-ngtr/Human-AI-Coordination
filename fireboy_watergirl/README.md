# Fireboy & Watergirl

Reusable game and environment code lives in game/, game_engine/, and environment/. Tests live in tests/. Task-specific documentation, configuration, scripts and outputs live in docs/taskN/, configs/taskN/, scripts/taskN/, and results/taskN/.

## Task 3

See [Task 3 guide](docs/gymnasium_environment/README_ENVIRONMENT.md) and [test report](docs/gymnasium_environment/environment_test_report.md). Run from the project root:

    python -m pip install -r configs/gymnasium_environment/requirements-environment.txt
    python scripts/environment_validation/native_verify.py

Offline verification is not native Gymnasium certification. Existing Task 1 and Task 2 paths are preserved.

## Task 5 — PPO Self-play pilot development

- [V2–V2.4 pilot history and limitations](results/self_play/pilot_history.md)
- [Consolidated pilot metrics](results/self_play/pilot_summary.csv)
- [Original archive checksums](results/self_play/archive_manifest.md)
- [V2.4 cooperation reward design and verification status](docs/method_transfer/v2_4_cooperation_reward_pilot.md)
- [V2.4 pilot configuration](configs/self_play/v2_4_cooperation/pilot_config.json)
- [V2.4 local synthetic validation logs](results/self_play/v2_4_cooperation/local_validation/README.md)

The V2.x runs are pilot diagnostics only. V2.4 source code and Kaggle notebook were prepared as working attachments, but are not included in this results-only commit. Native reward replay and full PPO training remain pending. No official Fireboy & Watergirl evaluation protocol, official training, official evaluation, BC/HProxy or PPO-BC result is claimed.
