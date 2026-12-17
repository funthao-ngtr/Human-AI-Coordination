# Implementation consistency and final transfer verification (17/12/2026)

**Status: offline common contract PASS; actual trained BC pilot completed and independently audited; final short functional verification pending.** Integration scope only. No formal training has been launched. Existing preliminary and final H1N pilots, representative replication and historical native smoke remain the evidence for reward/observation design and self-play implementation lock. No repeated reward experiments required.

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
| Actual integrated pilot evidence | [Trained BC pilot and smoke](../../results/formal_training/ppo_bc_pilot/L01/seed_0/README.md) | L1 seed0 2M, technical PASS; current HProxy compatibility pending |
| Reproducible source snapshot, configuration lock | [Source candidate 6edd36b](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/6edd36bbf27aa1436074189d8a93e4ded6394219/fireboy_watergirl) | Actual trained BC pilot source 2d9ca671 fingerprint recorded; formal approval withheld |

## Final Task 5 scope

The [implementation transfer report](implementation_transfer_report.md) maps the original task bullets to existing evidence. Historical H1N SP pilots and representative replications meet the research pilot scope; they are not identical to the integrated runner. A new matched integrated SP pilot is optional supplemental evidence, not required simply to repeat historical learning tests. Actual integrated trained-BC pilot is complete at L1 seed0.

Use [verify_task5_scope.py](../../scripts/formal_training/verify_task5_scope.py) with the already reviewed `pilot.zip` and `human_models_reselected.zip` extracted privately. It checks the historical parity/replication records, all 16 selected checkpoints and training split counts against native conversion, actual PPO-BC pilot checkpoint/config/source, 48 common configurations, offline/Torch tests, short exact-resume fixture smoke, and selected HProxy functionality for both roles on current-source SP smoke and actual trained PPO-BC. Optional private shard re-audit is explicitly labeled if not executed. This is functional verification; it never launches a learning pilot or formal training.

The previous [stricter matched-pilot verifier](../../notebooks/formal_training/consistency_verification.ipynb) remains available for supplemental current-source paired-pilot evidence or direct private-shard verification. It is not a requirement beyond the submitted Task 5 scope. Final gate requires explicit group review; no performance threshold or source approval is inferred from short diagnostic rollouts.

## Products

See [method-transfer product index](method_transfer_analysis.md) and [pilot result index](../../results/pilot_results/README.md); no duplicate ZIP, private data or binaries in Git.
