# PPO Self-play pilot results

This directory archives **Task 5 pilot evidence only**. It is not the official evaluation dataset and does not define the final evaluation protocol.

## Index

- [pilot_history.md](pilot_history.md): interpretation, scope and limitations of V2 through V2.4.
- [pilot_summary.csv](pilot_summary.csv): per-run evaluation counts and success/death/timeout rates for V2, V2.1, V2.2 and V2.3.
- [archive_manifest.md](archive_manifest.md): SHA-256 provenance for the original result ZIPs and V2.4 working attachments.
- [v2_4_cooperation/local_validation/](v2_4_cooperation/local_validation/): local synthetic reward tests and mocked PPO smoke logs for the V2.4 cooperation-refinement implementation.

## Artifact policy

The committed CSV/Markdown/logs are the compact evidence record. Original Kaggle ZIPs, raw per-episode trajectories and .pt checkpoints are retained outside Git; model binaries remain excluded by the repository .gitignore. Do not infer that an omitted checkpoint or raw trajectory was committed.

COMPLETE in a run archive means the process completed, not that a learnability criterion passed. V2.4 currently has **no native-engine training result**.
