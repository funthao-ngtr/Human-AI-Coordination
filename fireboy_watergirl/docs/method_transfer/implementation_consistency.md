# Implementation consistency and final transfer verification (17/12/2026)

**Status: offline common contract PASS; final runtime/artifact verification pending.** Integration scope only. No formal training has been launched. Existing preliminary and final H1N pilots, representative replication and historical native smoke remain the evidence for reward/observation design and self-play implementation lock. No repeated reward experiments required.

## Common method contract

Both PPO-SP and PPO-BC use [TransferEnv](../../environment/transfer_env.py), [locked H1N](../../configs/method_transfer/h1n_locked.json), [shared configuration](../../configs/formal_training/common.json), [runner](../../training/common/runner.py), [collector](../../training/common/rollout.py), [GAE](../../training/common/gae.py), [PPO update](../../training/common/ppo.py), [checkpoint IO](../../training/common/checkpoint.py), and [native evaluation](../../evaluation/native_eval.py). Shared role-conditioned 664-float observation, six categorical actions per character, ordered joint action, fixed 2-tick repeat, 3600-physics-tick horizon, shared reward and termination/truncation semantics. Same PPO architecture, optimizer, experience budget and logging format on matched profiles. The only intended method/config difference is partner assignment schedule: SP both roles trainable; PPO-BC frozen selected BC of matching layout, independent random role assignment per episode, only PPO samples enter policy update. Independent selected HProxy of matching layout used for evaluation of both methods, not training.

Local NumPy [offline contract audit](../../results/formal_training/consistency/offline_contract.json) passed all 48 paired configurations (8 levels × 3 seeds × pilot/smoke), excluding only method and partner schedule. GAE masks, discount, termination/truncation, role assignment, closed gate tested. Config and contract source Git blob identities checked against main. The audit establishes config equality, not policy performance. No change to training source, interface, reward or hyperparameters was made during this audit.

## Evidence checklist

| Requirement | Evidence | Current status |
|---|---|---|
| Same native environment, task objective, observation/action/cadence, reward, horizon and end flags | [Interface](environment_interface.md), [reward](reward_design.md), [48-pair checks](../../results/formal_training/consistency/offline_contract.json) | Design/contract PASS |
| Dataset alignment | [Native replay conversion](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/conversion_report.json), 372 episodes, 336,306 stable role labels | PASS report; actual shard audit and model identity check final |
| Proxy-native compatibility L1 | [Platformer adaptation](../../experiments/method_transfer/02_platformer_adaptation/README.md) | Recorded PASS, scope L1 |
| Native wrapper parity and seed replication | [Verification evidence](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/README.md) | Native parity 8/8; 8 representative replication runs complete |
| Preliminary/final pilot and cooperation behavior | [Four experiment phases](../../experiments/method_transfer/README.md), [final pilot](../../experiments/method_transfer/04_integrated_final_pilot/README.md) | Recorded; retain L4/L6/L7 fail, weak L5, variable L8 |
| Logging/config/checkpoint/evaluation | [Integration smoke](../../results/formal_training/integration_smoke/README.md), [self-play lock](self_play_implementation.md) | Historical smoke PASS, design locked; current-source fixture and actual BC/HProxy runtime audit pending |
| Source comparison to Carroll/RLlib | [Reuse audit](overcooked_to_fwg_comparison.md), [integration analysis](training_pipeline_integration.md) | Recorded differences, no claim of exact numerical replication |
| Selected BC+HProxy | [Reselection and native reports](human_event_aware_pilot.md) | 16/16 selected-model reports; 48 candidate hashes and BC identity verified; final common loader/runtime review pending |
| Actual integrated pilot evidence | [Final verification notebook](../../notebooks/formal_training/consistency_verification.ipynb) | Await trained-BC pilot and common runtime evidence |
| Reproducible source snapshot, configuration lock | [Source candidate 6edd36b](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/6edd36bbf27aa1436074189d8a93e4ded6394219/fireboy_watergirl) | Candidate pinned; source-hash approval withheld |

## Single final verification run

Run [consistency_verification.ipynb](../../notebooks/formal_training/consistency_verification.ipynb) after attaching private converted dataset, completed per-layout Human Models and existing SP/PPO-BC integrated pilot outputs. Directories and ZIP outputs supported. It:
1. Rechecks all method configuration pairs and offline/Torch tests; reruns short 512-tick fixture smoke (continuous/resume).
2. Checks converted shards, disjoint split identity, selected checkpoint scope, one BC/five candidates, screen ranking, independent report episodes, matching dataset identity.
3. Validates existing completed pilot logs, counters, checkpoint hashes, source fingerprint, BC frozen flags, matched pair config/partner identity; does not launch pilot or formal training.
4. On smoke layout L1 (configurable) if selected BC/HProxy exist, runs both methods with 512-tick profile and loads their final checkpoints for two stochastic evaluation episodes per role with the same HProxy. No formal training. If files missing, reports partial evidence rather than a fake PASS.

Return `implementation_consistency.zip`; individual reports can be reviewed without raw private data. The notebook never changes the release gate. Group review must consider coverage, actual learning outcomes and historical-vs-integrated runner distinction. The source commit and source hash from completed verification are needed for final approval; no automatic approval based on passing smoke alone. Final release review can consolidate the existing H1N representative seed evidence with integrated pilot evidence, but must not relabel historical experiments as integrated-runner results. HProxy/BC training is per layout; incomplete model coverage cannot certify all eight layouts.

## Products

See [method-transfer product index](method_transfer_analysis.md) and [pilot result index](../../results/pilot_results/README.md); no duplicate ZIP, private data or binaries in Git.
