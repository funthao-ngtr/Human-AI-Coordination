# PPO Self-play implementation lock — integration (17/12/2026)

**Decision: LOCKED FOR INTEGRATION.** At user direction, use the completed native H1N final pilot, representative seed replication and successful integration smoke as available evidence and freeze the self-play implementation for the remainder of method transfer. Do not repeat reward exploration or require a duplicate standalone pilot merely to lock the implementation design. This is not formal training approval.

## Locked source and configuration

- Source snapshot: [dc5139c](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/dc5139c08a63a6c933017e45503ba5f71ce28492/fireboy_watergirl).
- [Shared H1N configuration](../../configs/method_transfer/h1n_locked.json) and [common PPO configuration](../../configs/formal_training/common.json); no change to either configuration.
- [Self-play entry point](../../training/self_play/train_selfplay.py), [shared runner](../../training/common/runner.py), [rollout](../../training/common/rollout.py), [GAE](../../training/common/gae.py), [PPO update](../../training/common/ppo.py), [checkpoint](../../training/common/checkpoint.py), [native evaluation](../../evaluation/native_eval.py).

Each L1–L8 gets one independent shared actor-critic policy with a role identity in the 664-dimensional observation (Fireboy 0, Watergirl 1), six categorical actions per role, joint action order Fireboy then Watergirl, independent action sampling from the same weights. Both roles contribute PPO samples; no BC partner in self-play. Same native physics, repeat 2, 3600-tick horizon, shared H1N reward and duration-aware discount/GAE. Actor-critic 64×64 tanh, Adam 3e-4, clip .2, entropy .01, value coefficient .5, grad clip .5; 64 native environments ×64 decisions, 4 epochs, minibatch 512. Training/evaluation use the common native wrapper, logs and checkpoints by method/layout/seed; raw team reward logged once, checkpoint resume validates source/config identity, evaluation uses stochastic action sampling and final-budget checkpoints for formal evaluation. Formal budget is proposed, not executed.

## Evidence used for lock

| Evidence | Recorded outcome |
|---|---|
| [Final pilot](../../experiments/method_transfer/04_integrated_final_pilot/README.md) | Native H1N, all 8 layouts run, seed0; 16M target ticks |
| [Native verification and replication](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/README.md) | Native wrapper parity 8/8, representative H1N replication seeds1/2 on L1/L3/L5/L8, eight runs complete |
| [Integration smoke](../../results/formal_training/integration_smoke/README.md) | Historical integrated PPO-SP/L1 rollout, updates, exact resume, checkpoint reload PASS (512 ticks); fixture PPO-BC also tested |
| [Method source comparison](../../docs/method_transfer/training_pipeline_integration.md) | Shared role-conditioned PPO, mask and duration handling, framework and hyperparameter adaptations documented |

The historical experimental runner and integrated runner are not identical: minibatch batching and other integration details differ; subsequent per-layout Human Model routing changed the source fingerprint. The 2M-tick H1N replications cannot be represented as new integrated-runner training runs, and the old smoke cannot be represented as a rerun on the revised source. Known failures (L4/L6/L7 seed0; L5 low, L8 variable) remain in evidence. The design is frozen on available evidence; the outstanding revised-source runtime and matched-method integrated checks are recorded for the later common implementation/release verification (5.7). If they expose a defect, revise explicitly and document the new commit. No additional training is claimed or triggered by this document.

## Disposition

Policy organization and roles: locked. Training/logging/checkpointing/evaluation contract: locked. Task 5.4 implementation work is accepted at integration-design scope; empirical verification gaps are retained rather than marked as new PASS results. The formal release gate stays closed until final common validation; Human Model training and real BC integration may proceed.
