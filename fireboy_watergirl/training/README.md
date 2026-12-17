# FWG training package — Task 5.4–5.7 preparation

- common/: shared PPO model, SMDP GAE, rollout, partner schedule, checkpoint/resume, logger.
- self_play/: PPO-SP entry point.
- ppo_bc/: PPO-BC entry point, strictly requires selected frozen BC of the matching layout for non-fixture runs.
- behavior_cloning/: H1N conversion/loader from Task 5.2 plus per-layout BC seed 0 and five HProxy candidate training/selection (seeds 0–4). No HProxy in PPO training.
- training/train_*.py: convenience module entry points; implementation stays in subfolders.
- ../evaluation/: native full-spawn task evaluation with either self partner or fixed HProxy, both roles reported.
- ../configs/formal_training/: common/human config and closed official release gate.
- ../tests/formal_training/: offline math, Torch mask/update check.
- ../scripts/formal_training/: native smoke and matrix runner.
- ../notebooks/formal_training/: Kaggle launchers organized by dependency.

Run commands from fireboy_watergirl/ with native dependencies plus PyTorch. Design preparation only; see [integration report](../docs/method_transfer/training_pipeline_integration.md). Do not substitute fixture BC for a trained BC.

Use the [event-aware Human Model notebook](../notebooks/formal_training/human_models_event_aware.ipynb) or `python -m training.behavior_cloning.train_event_aware` for the active candidate. Full outputs are written to `human_models_event_aware/L01/{bc,hproxy}/selected.pt` (and L02–L08). HProxy selection uses native stochastic success, raw return, death rate, ordinary validation NLL and seed. The 30-epoch baseline was trained previously; `training.train_bc` and `training.train_hproxy` with `human_baseline.json` reproduce its objective. The active event-aware candidate still requires Kaggle verification and review.

[PPO Self-play implementation lock](../docs/method_transfer/self_play_implementation.md): role organization and shared training/logging/checkpoint/evaluation contract frozen for integration; no duplicate preliminary experiment required. Formal release is separate.

- [Final implementation consistency](../docs/method_transfer/implementation_consistency.md): 48 matched common configurations offline PASS. [Consistency verification notebook](../notebooks/formal_training/consistency_verification.ipynb) audits existing results and exercises short smoke; no formal training.
