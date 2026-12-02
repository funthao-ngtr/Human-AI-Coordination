# Fireboy & Watergirl — Task 3

Start here: `environment_design.md` and `environment_test_report.md`.

New API: `from environment.env import FireWaterEnv`. Legacy `environment/firewater_env.py` is not the Task 3 Gymnasium class.

Install and run native verification from the project root (`fireboy_watergirl`):

```bash
python -m pip install -r configs/gymnasium_environment/requirements-environment.txt
python scripts/environment_validation/native_verify.py
```

Offline logs (66 tests + 10 scripted replay + 30 smoke) are already included, but native checker remains unverified. `game/levels/` is the unchanged Task 2 level folder; `game/rewards/` contains the unchanged Task 1 engine/weights. See report for compatibility choices and limitations. Do not use test trajectories for training/tuning.
