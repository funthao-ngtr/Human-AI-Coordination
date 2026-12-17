# Task 5 — Implementation transfer report and acceptance scope (17/12/2026)

**Design lock: H1N + shared native PPO implementation.** All learning experiments required for the method-transfer scope are available. The only remaining activity is the short current-source functional acceptance test and group release review. No additional reward experiments, Human Model training, or 2M-tick SP pilot is required solely to repeat historical SP evidence. A matched integrated SP pilot, if already run, is additional evidence, never a substitute for a formal controlled experiment. Formal training remains blocked until review.

## Mapping to the seven task requirements

| Task | Evidence / disposition |
|---|---|
| 5.1 Reuse and original-source comparison | [Reuse matrix and upstream audit](overcooked_to_fwg_comparison.md): role assignment, PPO update, rollout, partner schedule, framework differences. Complete. |
| 5.2 Environment interface | [Interface and adaptation](environment_interface.md), [native parity](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/native_parity.json), [conversion](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/conversion_report.json): 8/8 native layouts, 372/372 human trajectories, 664-d, 6 actions/role, repeat 2, horizon 3600. Locked. |
| 5.3 Reward and representative experiments | [H1N reward design](reward_design.md), [final pilot](../../experiments/method_transfer/04_integrated_final_pilot/README.md), [representative replication](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/README.md): 8 layouts seed0, 8 additional runs on L1/L3/L5/L8 seeds1/2. Retain failures and reward-hacking limitations; no tuning. Locked. |
| 5.4 PPO Self-play | [Implementation lock](self_play_implementation.md), [historical integrated smoke](../../results/formal_training/integration_smoke/README.md). Historical native H1N learning/replication meets pilot scope, current common-source smoke confirms functional compatibility at final acceptance. No claim that the historical and current training runners are identical. |
| 5.5 Human Models | [Validation report](human_model_validation_report.md): 48 trained candidates, 16 selected models, 800 independent report episodes, 4 disjoint splits, preserved BC and HProxy selection. Model and data identity reviewed; final runtime loading as part of 5.7. |
| 5.6 PPO-BC | [Actual trained-BC smoke and pilot](../../results/formal_training/ppo_bc_pilot/L01/seed_0/README.md): L1 seed0, 2,000,106 ticks, 245 PPO updates, all BC frozen/mask checks pass, final checkpoint reload recorded. Pipeline evaluation with selected HProxy is the final short compatibility test. |
| 5.7 Common consistency | [48-pair offline test](../../results/formal_training/consistency/offline_contract.json); [final scoped runtime verifier](../../scripts/formal_training/verify_task5_scope.py) reruns current-source functional tests and the selected HProxy pairing, audits actual existing pilot and Human Models. No new learning runs. Await executed output and review. |

## Locked source and controlled comparison

Reviewed source commit `2d9ca671fbec195f27752b3b975dc31f64dcf906`, training source fingerprint `c58be86a75ba421eb6a4df29d7ce3b18da76e01a009e35356b9d538975adf5a2`. [H1N config](../../configs/method_transfer/h1n_locked.json), [common PPO config](../../configs/formal_training/common.json). PPO-SP and PPO-BC share native environment, team objective, observation, action cadence, reward, horizon, network/optimizer, rollout, GAE, logging, checkpoint and evaluation. Intended difference: partner schedule and PPO role mask. Selected BC is frozen; selected HProxy is evaluation-only. No code, reward or hyperparameter modification during acceptance.

## Deliverable index (12 requested products)

1. [method_transfer_analysis.md](method_transfer_analysis.md)
2. [environment_interface.md](environment_interface.md)
3. [reward_design.md](reward_design.md)
4. [pilot_results](../../results/pilot_results/README.md)
5. [train_selfplay.py](../../training/train_selfplay.py)
6. [train_bc.py](../../training/train_bc.py)
7. [train_hproxy.py](../../training/train_hproxy.py)
8. [train_ppo_bc.py](../../training/train_ppo_bc.py)
9. [Human Model manifest, curves and checkpoint fingerprints](../../results/human_models/candidate_screening.csv), private archived weights retained outside Git.
10. [human_model_validation_report.md](human_model_validation_report.md)
11. [Locked environment/reward configuration](../../configs/method_transfer/h1n_locked.json) and [training configurations](../../configs/formal_training/).
12. This implementation_transfer_report.md.

## Limits and final acceptance

H1N failures L4/L6/L7, weak L5 and variable L8 remain findings. PPO-BC pilot PPO/PPO screening varied (40/20/70/30% for 10 episodes per checkpoint); it does not establish coordination benefit with HProxy. A weak model or stochastic rollout failure does not itself indicate a functional integration defect. Prior conversion and model training already audited the dataset; fresh direct loading of the private shards is optional supplementary evidence and must be labeled NOT_REAUDITED if absent. Never claim exact numerical parity with RLlib.

Run the scoped verifier on the reviewed selected Human Models and the existing PPO-BC pilot. It runs current-source offline/Torch tests and the short fixture resume smoke, then checks the actual PPO-BC pilot checkpoint and the current SP smoke checkpoint against selected HProxy in both roles. It cannot automatically approve the formal release. Any genuinely failed functional assertion must be fixed; no requirement for another tuning or learning pilot if the existing documented scope passes.
