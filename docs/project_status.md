# Project status — 17/12/2026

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

## Fireboy & Watergirl

[Four transfer phases](../fireboy_watergirl/experiments/method_transfer/README.md) · [Training](../fireboy_watergirl/training/README.md) · [Integration evidence and limits](../fireboy_watergirl/docs/method_transfer/implementation_transfer_report.md)

The H1N pilot covers eight layouts and representative seed replication. The recorded integration results include 16 selected human models and an L1 PPO-BC pilot with a trained BC. Formal training results are separate.

## Repository cleanup

[Report index](../overcooked/reports/README.md) is canonical entry point. 311 legacy files removed from main checkout only; [archive snapshot](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/564c9e59b0f2c7973462f22f9550010a1154630e/outdated_repo) and archive branch preserve all files. FWG pilot paths are consolidated under the four-phase index; old files remain accessible in the pre-cleanup commit.
