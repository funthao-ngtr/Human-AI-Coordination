# Native training integration — smoke verification (17/12/2026)

**PASS_SMOKE_ONLY**, not a learning experiment or formal release. Kaggle ran the PyTorch/native pipeline at source commit [58de20f](https://github.com/funthao-ngtr/Human-AI-Coordination/commit/58de20fdf1e5cca32f8961a54467d99bc8233580). Reported source fingerprint `481af878fc969a41d675e473984e3c1815c66f7dc7c36762ac64bc20043e49a9`. PyTorch 2.11.0+cu130, NumPy 2.1.3. Original notebook and ZIP SHA-256 are in [verification summary](verification_summary.json).

## Configuration and observed results

L1, seed 0, 4 native environments × 8 joint decisions per rollout, repeat 2, 512 aggregate physics ticks per run, same 664-dimensional interface, horizon 3600, H1N and PPO settings. Each method has a continuous run and a stop/resume run. PPO-BC uses a random frozen fixture, p(BC)=1 specifically for smoke, not the proposed formal schedule.

| Check per run | PPO Self-play | PPO-BC |
|---|---:|---:|
| Physics ticks / joint decisions | 512 / 256 | 512 / 256 |
| Policy updates | 8 | 8 |
| Trainable PPO agent samples | 512 | 256 |
| BC agent samples | 0 | 256 |
| Completed training episodes | 0 | 0 |
| Finite losses and gradients | PASS | PASS |
| Exact resume (model hash and logged metrics) | PASS | PASS |
| Frozen fixture throughout updates | N/A | PASS |
| Checkpoint-loaded PPO/PPO eval | PASS (2 episodes) | PASS (2 episodes) |

Kaggle console reports PASS for NumPy GAE/termination/truncation/duration/role masks and schedule, the shared config and closed release gate; Torch PPO exclusion of BC action/log-probability samples; both native methods, exact resume, frozen BC, and evaluation reload. Archive audit independently compared configs and all eight update records per method, identical except elapsed time; matched final model hashes, and all 34 serialized tensor payloads per final checkpoint between uninterrupted and resumed runs (without deserializing pickle). All logged losses and gradient norms are finite. BC fixture file checksum and update-wise frozen checks match. Checkpoint file hashes are retained; binary files remain external.

## Interpretation and boundaries

Checkpoint evaluation is diagnostic: two stochastic PPO/PPO episodes per method (seeds 90900–90901). Self-play: two deaths; PPO-BC-trained PPO paired with itself: two timeouts. Neither completed a level. This is expected for such a tiny smoke budget and is **not** evidence about learning quality, comparative performance, or real-human coordination. No completed training episodes means episode-level training success cannot be estimated. The fixture interacted during rollout (256 BC samples per run), even though no BC episode completed.

This supplies the native runtime and checkpoint portion of the integration gates only. New native-wrapper parity and human conversion, H1N replication, trained BC/HProxy, real-BC pilot, representative layouts, independent seeds, and formal approval remain pending. The official release stays closed.

## Evidence index

- [Original smoke report](smoke_report.json)
- [Independent archive verification](verification_summary.json)
- [Self-play](self_play/): common run metadata, continuous and resumed update logs/status, evaluation.
- [PPO-BC](ppo_bc/): same evidence with fixture identity and frozen-partner metrics.

The raw checkpoint files and source upload ZIP are intentionally not committed. The executed notebook is represented by its source and uploaded-file checksum; no model weights or participant data are stored here.

**Subsequent verification:** native wrapper parity and human conversion reports have passed, and the representative H1N replication is complete. See [H1N verification](../../../experiments/method_transfer/04_integrated_final_pilot/results/verification/README.md). This does not change the original smoke-only scope.
