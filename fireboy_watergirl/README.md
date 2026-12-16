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
- [Locked common H1N design](configs/method_transfer/h1n_locked.json)
- [Task 5.2 environment interface](docs/method_transfer/task_5_2_environment_interface.md)
- [Task 5.3 reward design and results](docs/method_transfer/task_5_3_reward_design.md)
- [Kaggle verification and seed replication](experiments/method_transfer/04_integrated_final_pilot/verify_and_replicate.ipynb)

The Final Pilot completed 8/8 layouts. H1N repeat 2 achieved stochastic success 100/96/100/0/14/0/0/100% (seed 0). New common TransferEnv and human data replay converter implemented. New runtime verification, multi-seed H1N replication and official SP/PPO-BC training remain pending. Legacy Task 3 environment remains intact.

