# Project status — 13/12/2026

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

## Fireboy & Watergirl (updated 13/12/2026)

- 5.1 method transfer design audit complete for SP/BC/PPO-BC: [reuse matrix](../fireboy_watergirl/docs/method_transfer/overcooked_to_fwg_comparison.md); runtime parity not claimed.
- 5.2 integration partial: [interface](../fireboy_watergirl/docs/environment_integration/environment_interface.md); Windows environment, collector and BC adapter tests PASS (69 passed, 2 Box-bound warnings, 18.99s; user-reported). Actual cleaned data and trainer/evaluator smoke remain pending.
- 5.3 preliminary V1 archived: 59 completed runs, 11,547,632 training environment steps (23,095,264 agent steps), excluding evaluations and G1 technical verification. [Corrected experiment log](../fireboy_watergirl/results/preliminary_v1/EXPERIMENT_LOG.md). Stable Level 1 success not established; reward not frozen.
- Research-based V2 diagnosis in progress: [diagnostic plan and supplied preliminary evidence](../fireboy_watergirl/docs/method_transfer/research_diagnosis_v2.md). Simplified single-agent relative-observation result is promising, native parity and multi-seed validation pending. G5/G6 completed outputs not supplied. Formal FWG SP/PPO-BC training pending.
- No change to game code, human dataset or Overcooked results in this update. Original experiment ZIPs/checkpoints remain external.

## Repository cleanup

[Report index](../overcooked/reports/README.md) is canonical entry point. 311 legacy files removed from main checkout only; [archive snapshot](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/564c9e59b0f2c7973462f22f9550010a1154630e/outdated_repo) and archive branch preserve all files. Current evidence paths unchanged.
