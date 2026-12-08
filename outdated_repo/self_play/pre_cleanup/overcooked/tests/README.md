# Overcooked tests

Method-specific tests live in `self_play/` and `ppo_bc/`. From the project root run:

```bash
python -m unittest discover -s overcooked/tests/self_play -p test_pipeline_selfplay.py -v
```

Update former root-level test paths in existing notebooks.
