# Overcooked tests

Method-specific tests live in `self_play/` and `ppo_bc/`. For Self-play unit tests run `python -m unittest discover -s overcooked/tests/self_play -p test_pipeline_selfplay.py -v` from the project root. Root-level Self-play tests are compatibility entry points.
