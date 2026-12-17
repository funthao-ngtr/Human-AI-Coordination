# Paper-faithful Self-play: resource-adjusted reproduction

## Scope
Retain the group's pinned modern Overcooked-AI/RLlib implementation, using the 2019 source only as a reference. No PPO-BC, Human Model, human data or Fireboy & Watergirl code is changed. Do not claim exact replication. Technical smoke verification passed; pilot and formal performance are pending.

References:
- Carroll et al. (2019), Appendix B, Table 2 and Figure 8: https://arxiv.org/abs/1910.05789
- Original reference: https://github.com/HumanCompatibleAI/human_aware_rl/tree/2507b93885ceba21475f157fc1824bd3945e6a8e
- Original reward aggregation: human_aware_rl/baselines_utils.py and Overcooked submodule 6eaceb0a9a2501f1b9fccbf4c7016d6662ed1108.
- Current upstream: HumanCompatibleAI/overcooked_ai @ 739950a079cdaed5a44fcc662efc40244c205d06.

## Configuration
All five layouts: shared PPO policy, dense width 32, 3 CNN layers (25 filters each), gamma .99, lambda .98, clip .05, grad clip .1, entropy .1, value coefficient .5 (paper-based), 8 SGD epochs. Constant LR, no explicit KL penalty (implementation choice). Team dense reward is the sum of the two individual dense rewards, added to each agent's common sparse reward with the original annealing horizon. No BC partners. Modern encoder and RLlib differ from the original Baselines stack.

| Layout | LR | Shaping horizon (environment steps) |
|---|---:|---:|
| cramped_room | .001 | 2500000 |
| asymmetric_advantages | .001 | 2500000 |
| coordination_ring | .0006 | 3500000 |
| forced_coordination | .0008 | 2500000 |
| counter_circuit_o_1order | .0008 | 2500000 |

Resource adaptations: 2 workers, batch 4800, minibatch 800, 417 iterations / 2001600 environment steps per seed, horizon 400. The shaping factor remains positive at this budget, so post-shaping learning and paper-level performance are not established. Seed 0 is a pilot; formal comparison requires seeds 0, 1, 2 and a common sparse-reward evaluation protocol. The original paper uses larger budgets and five seeds.

## Minimal verification and run
From the project root (PyYAML required):
```sh
python -m unittest discover -s overcooked/tests/self_play -p 'test_session_config_selfplay.py'
python -m unittest discover -s overcooked/tests/self_play -p 'test_team_shaping.py'
```
Use the existing validated Python 3.10 / TensorFlow 2.12 / Ray 2.2 environment. Clone the pinned upstream into a NEW dedicated directory, never a clone shared with PPO-BC. Set PYTHONPATH to project root and upstream/src. The runner explicitly patches only that clone, records the diff fingerprint, and checks the actual RLlib configuration.
```sh
python overcooked/scripts/self_play/train_selfplay_session.py --repo-root /path/to/dedicated/overcooked_ai --output-root /path/to/smoke_results --profile paper_faithful --layout asymmetric_advantages --seed 0 --isolated-team-shaping --segment-iterations 2
```
For a fresh pilot use a DIFFERENT output root and omit --segment-iterations. For a resume use the same project commit, upstream diff, output root and --resume. Old baseline checkpoints cannot be loaded as paper_faithful training resumes. The [retired paper-faithful notebook snapshot](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/3760c67ab98c422e5064a41d63f9484b4145833b/overcooked/notebooks/self_play) pins smoke-tested revision 8963b02; current main notebooks use RLlib Reference 5M. The independently supplied paper_faithful notebooks use the same intended recipe, but have their own project fingerprint.

## Task 1–4 disposition
1. Retain PPO, shared-policy rollout and algorithm implementation. Test team shaping and smoke run.
2. Retain observation encoder and model implementation; new profile overrides width. Check policy model at startup.
3. Retain checkpoint and pipeline machinery; add opt-in wrapper patch, actual config validation and diagnostics. Test a short run before committing GPU budget.
4. Retain old profiles and seeds; new candidate profile uses layout-specific references and records deviations.

Previous configurations, reports, notebooks and training artifacts are archived under outdated_repo/self_play/pre_cleanup. Legacy configuration profiles remain in the validated resolver for compatibility, not as active experiment choices. No prior training artifacts are discarded or treated as evidence for the new profile. PPO-BC owner should review equivalent shared assumptions before formal comparison, but BC checkpoints/data need not be regenerated solely for this change. PPO-BC means a PPO agent learning with a frozen BC partner, not an additive BC loss on PPO unless explicitly implemented and justified.

## CPU verification (2026-12-08)

Evidence: user-provided Kaggle console output from the repository-check notebook; the original log file was not downloaded. The pasted excerpt does not include a checkout SHA, so exact tested revision is not independently established.

| Check | Result |
|---|---|
| compileall (Self-play training, scripts, tests) | PASS (exit 0) |
| test_session_config_selfplay.py | 6/6 PASS (0.963 s) |
| test_team_shaping.py | 2/2 PASS (0.001 s) |
| Total unit tests | 8/8 PASS |

Covered tests: test_formal_budget, test_paper_faithful, test_pilot_budget, test_recovery, test_smoke, test_unknown_layout, test_invalid_anchor, test_team_reward.


## Reward conventions
At each step each agent receives the same team reward: r_i = r_sparse + alpha * (dense_0 + dense_1). RLlib episode_reward_mean sums both agents' returns, so it is twice the per-agent shaped return (over the same episodes). sparse_reward_mean is the team task score counted once; shaped_reward_mean is raw team shaping, without alpha. Moving averages and varying alpha prevent reconstructing total reward from the separately averaged fields using one fixed alpha. Use sparse_reward_mean for training curves comparable in meaning to Figure 8, not RLlib episode_reward_mean. Independent evaluation uses team sparse return; do not mix training and evaluation.

## Runtime evidence (2026-12-08)
User-supplied Kaggle artifacts: selfplay_paper_faithful_smoke_test.zip and executed runtime smoke notebook. Project commit 8963b021b028bb3c035dcab89a30b296a98489be; upstream 739950a079cdaed5a44fcc662efc40244c205d06. Asymmetric Advantages seed 0. Fresh 2 iterations (9600 steps), resumed to 10 (48000). All seven checks in smoke_summary.json PASS; 16 PPO tensors changed, max absolute delta 0.2699370384. Actual config confirmed width 32, constant LR .001, KL 0, horizon 2.5M, single PPO policy and no BC partner. Environment test: 1200 steps each at alpha 1, .5, 0; two asymmetric dense events per setting; max error 0. Sparse sum in these reward-test rollouts was 0, so nonzero sparse reward handling was not directly tested by that probe. CPU compileall exit 0 and 8/8 config/synthetic unit tests PASS (reported console excerpt). Smoke run is intentionally paused at iteration 10. No final held-out evaluation, no convergence claim, and no formal three-seed result. See [evidence](../../results/self_play/paper_faithful/smoke_test/README.md).
