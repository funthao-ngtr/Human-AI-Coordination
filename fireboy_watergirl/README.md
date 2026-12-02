# Fireboy & Watergirl

Reusable game and environment code lives in `game/`, `game_engine/`, and `environment/`. Tests live in `tests/`. Task-specific documentation, configuration, scripts and outputs live in `docs/taskN/`, `configs/taskN/`, `scripts/taskN/`, and `results/taskN/`.

## Task 3

See [Task 3 guide](docs/task3/README_TASK3.md) and [test report](docs/task3/environment_test_report.md). Run from the project root:

```bash
python -m pip install -r configs/task3/requirements-task3.txt
python scripts/task3/native_verify.py
```

Offline verification is not native Gymnasium certification. Existing Task 1 and Task 2 paths are preserved.
