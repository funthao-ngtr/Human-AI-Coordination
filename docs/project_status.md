# Project status — 14/12/2026

Current summary replaces dated working notes. [Full previous status and timeline](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/564c9e59b0f2c7973462f22f9550010a1154630e/docs/project_status.md) preserved in Git.

## Overcooked

| Roadmap | Status | Evidence |
|---|---|---|
| 2 — Environment and pipeline | Implemented; exact 2019 parity unverified | [Environment](../overcooked/reports/Overcooked_Environment_Verification_Report.md) |
| 3 — Training | SP 15/15 and PPO-BC 15/15 primary runs, BC 5 layouts; 5.004M steps/seed | [Implementation Task 6](../overcooked/reports/reproduction/) |
| 4.1–4.2 — Protocol and evaluation | SP 45/45 cells (4500), PPO-BC 30/30 (3000), BC reported 10/10 (1000) | [Protocol](evaluation_protocol.md), [source evaluation](../overcooked/results/evaluation/) |
| 4.3 — Task 3 metrics | Outputs complete from available evidence; SP full logs and BC raw independent audit partial | [Task 3](../overcooked/results/performance_analysis/) |
| 4.4 — Task 4 paper comparison | Complete with visual estimates and documented limits | [Task 4](../overcooked/reports/paper_comparison/) |
| 4.5 — Task 5 stability and assessment | Complete for accessible PPO data; BC raw distribution unavailable | [Final conclusion](../overcooked/reports/stability_and_reproduction/overcooked_replication_conclusion.md) |

Overall: **partial methodological reproduction**, sufficient basis to proceed with transfer, not exact replication. SP+HProxy lower than SP+SP in 5/5 layouts; PPO-BC+HProxy exceeds SP+HProxy in 4/5 descriptive means, not AA. No statistical significance claim. HProxy fallback in all layouts; CC seed2 retained, seed3 supplementary. No new training/evaluation during report audit.

Open evidence gaps: raw SP 5M logs; raw BC episodes; original 2019 exact environment/optimizer/unstuck parity; final trajectory-level audit; all-run independent BC freeze verification. Paper reference values approximate. No gold-standard PPO-HProxy or real-human study in scope.

## Fireboy & Watergirl (updated 14/12/2026)

- 5.1 method transfer design audit remains complete for SP/BC/PPO-BC: [reuse matrix](../fireboy_watergirl/docs/method_transfer/overcooked_to_fwg_comparison.md); runtime parity is not claimed.
- 5.2 environment interface/integration remains partial: [interface](../fireboy_watergirl/docs/environment_integration/environment_interface.md). The previously recorded Windows environment, collector and BC adapter tests passed (69 passed, 2 Box-bound warnings, 18.99s; user-reported). Actual cleaned data and complete trainer/evaluator integration remain pending.
- 5.3/5.4 PPO Self-play pilots V2–V2.3 are summarized in [pilot history](../fireboy_watergirl/results/self_play/pilot_history.md) and [per-run metrics](../fireboy_watergirl/results/self_play/pilot_summary.csv). V2.1 native Level-1 stochastic success averaged 98.33% across three seeds. V2.2 native parity passed over 22,208 compared ticks. V2.3 completed five seed-0, 5M-tick runs: Levels 1–3 passed the pilot screen; Levels 5 and 7 had 0% success and 100% timeout in both modes. V2.3 process completion is not equivalent to all-layout screening success.
- V2.4 cooperation reward refinement has a prepared design, configuration and local synthetic validation record: [design/status](../fireboy_watergirl/docs/method_transfer/v2_4_cooperation_reward_pilot.md), [configuration](../fireboy_watergirl/configs/self_play/v2_4_cooperation/pilot_config.json), [local logs](../fireboy_watergirl/results/self_play/v2_4_cooperation/local_validation/README.md). The source code bundle and Kaggle notebook were delivered as working attachments but are not included in this results-only commit. Native reward replay, native physics regression and full V2.4 PPO training have **not** been run. No V2.4 learnability result is claimed.
- No official Fireboy & Watergirl evaluation protocol, official training/evaluation, BC/HProxy training or PPO-BC training is claimed. No reward configuration has been frozen. Levels 9–10 remain held out.
- V2–V2.3 compact result summaries and V2.4 local validation logs are committed. Full raw run archives and .pt checkpoints remain external; checksums are listed in the Fireboy & Watergirl archive manifest.

## Repository cleanup

[Report index](../overcooked/reports/README.md) is canonical entry point. 311 legacy files removed from main checkout only; [archive snapshot](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/564c9e59b0f2c7973462f22f9550010a1154630e/outdated_repo) and archive branch preserve all files. Current evidence paths unchanged.
