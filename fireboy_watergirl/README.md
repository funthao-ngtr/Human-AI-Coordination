# Fireboy & Watergirl

Reusable game and environment code lives in game/, game_engine/, and environment/. Tests live in tests/. Method-transfer pilot experiments are organized in experiments/method_transfer/; official training and evaluation remain separate.

## Task 3

See [Task 3 guide](docs/gymnasium_environment/README_ENVIRONMENT.md) and [test report](docs/gymnasium_environment/environment_test_report.md). Run from the project root:

    python -m pip install -r configs/gymnasium_environment/requirements-environment.txt
    python scripts/environment_validation/native_verify.py

Offline verification is not native Gymnasium certification. Existing Task 1 and Task 2 paths are preserved.

## Method transfer — exploratory PPO pilots

- [Four-phase experiment index and flowchart](experiments/method_transfer/README.md)
- [Transfer/reuse matrix](docs/method_transfer/overcooked_to_fwg_comparison.md)
- [Final Pilot notebook](experiments/method_transfer/04_integrated_final_pilot/final_pilot.ipynb)
- [Current reward candidate — not frozen](experiments/method_transfer/04_integrated_final_pilot/reward_candidate.json)

The Final Pilot evaluates a common H1N repeat-2 configuration across Levels 1–8. The prior H1 experiment is historical; results pending for H1N all layouts. Seed-0 ablation on Level 1 achieved 100% success in each evaluation mode. No official FWG PPO-SP/PPO-BC training, multi-seed final replication or official evaluation is claimed by these pilot artifacts.
