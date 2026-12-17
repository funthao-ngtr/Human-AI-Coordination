# Task 5 — Implementation lock decision

Date: 17 December 2026
Status: **LOCKED / FORMAL TRAINING AUTHORIZED WITH DOCUMENTED WAIVERS**.

At the user's direction, stop additional pilot and smoke runs and freeze implementation on the reviewed evidence. No additional experiment is requested for this freeze.

## Frozen baseline
- Training source commit: `2d9ca671fbec195f27752b3b975dc31f64dcf906`
- Training source SHA-256: `c58be86a75ba421eb6a4df29d7ce3b18da76e01a009e35356b9d538975adf5a2`
- H1N common reward and native interface; role-conditioned 664-dimensional observation, six actions per role, action repeat 2, horizon 3600 physics ticks.
- Shared PPO implementation and configuration, architecture 64x64 tanh; PPO-SP uses both trainable roles; PPO-BC uses the frozen selected BC and PPO-only trainable samples. Selected HProxy is independent and evaluation-only.
- Preserve selected Human Models, reward configuration and common protocol. No training implementation or parameter changes in this decision.

## Evidence and disposition
| Task | Evidence |
|---|---|
| 5.1 | [Method transfer](method_transfer_analysis.md), original-source audit. |
| 5.2 | [Interface](environment_interface.md), native parity 8/8 and conversion 372 episodes. |
| 5.3 | [H1N reward](reward_design.md), 8 seed-0 pilots and 8 representative replications. |
| 5.4 | [SP lock](self_play_implementation.md), historical integrated smoke and native historical H1N pilot/replication. |
| 5.5 | [Human model validation](human_model_validation_report.md), 48 trained candidates, 16 selections, 800 independent rollout records. |
| 5.6 | [Real trained-BC smoke and integrated pilot](../../results/formal_training/ppo_bc_pilot/L01/seed_0/README.md), 2,000,106 ticks, 245 updates, recorded checkpoint reload. |
| 5.7 | [Common consistency](implementation_consistency.md), 48 matched config pairs and existing evidence; design freeze accepted with limits. |

## Limits retained
- Historical SP pilot runner is not the current integrated runner. Fresh current-source SP smoke is NOT EXECUTED.
- Actual selected HProxy pairing with PPO in both roles is NOT EXECUTED; PPO/PPO screening does not demonstrate human coordination performance.
- Direct private shard re-audit is NOT EXECUTED. Existing conversion and training split evidence retained.
- Learning failures and limited success on several layouts remain recorded, not hidden by freeze.
- No unexecuted runtime check is marked PASS. Formal training launch is authorized at the user's request with Task 5.4 and 5.7 checks explicitly waived; no advisor/group approval is asserted. The gate is APPROVED_WITH_WAIVERS, official_launch_allowed = true. Formal training itself has not yet been launched.
- Release authorization source: `7d60b3679c4308be6aab6f806a9fccf8eefb799a`; source fingerprint `fc0dce5f79a3f007cf229042c25c6f9ab88fbe7838ed9b5bbba1410ec4ea4982`. Only the release gate validation in training/common/contract.py changed from the audited training source. The shared experimental algorithm and configuration are unchanged.

See [transfer report](implementation_transfer_report.md) for deliverables.
