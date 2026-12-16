# FWG training package — Task 5.4–5.7 preparation

- common/: shared PPO model, SMDP GAE, rollout, partner schedule, checkpoint/resume, logger.
- self_play/: PPO-SP entry point.
- ppo_bc/: PPO-BC entry point, strictly requires selected frozen BC for non-smoke.
- behavior_cloning/: H1N conversion/loader from Task 5.2 plus separate BC/HProxy training and validation. No HProxy in PPO training.
- training/train_*.py: convenience module entry points; implementation stays in subfolders.
- ../evaluation/: native full-spawn task evaluation with either self partner or fixed HProxy, both roles reported.
- ../configs/formal_training/: common/human config and closed official release gate.
- ../tests/formal_training/: offline math, Torch mask/update check.
- ../scripts/formal_training/: native smoke and matrix runner.
- ../notebooks/formal_training/: Kaggle launchers organized by dependency.

Run commands from fireboy_watergirl/ with native dependencies plus PyTorch. Design preparation only; see [integration report](../docs/method_transfer/tasks_5_4_to_5_7_integration.md). Do not substitute fixture BC for a trained BC.
