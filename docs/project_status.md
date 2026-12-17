# Project status — 16/12/2026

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

## Fireboy & Watergirl (updated 16/12/2026)

- Transfer design and reuse audit: [matrix](../fireboy_watergirl/docs/method_transfer/overcooked_to_fwg_comparison.md), runtime numerical equivalence not claimed.
- Exploratory PPO pilots consolidated into [four method-transfer phases](../fireboy_watergirl/experiments/method_transfer/README.md), separate from formal training. Initial L1 learnability problems motivated relative observations and action repeat; native evaluation of three proxy-training seeds averaged 98.33% stochastic success. Direct native training and representative-layout screening verified learning on L1–L3, while L5/L7 remained difficult.
- Cooperation shaping produced verified lift milestones on L7 (95% stochastic episodes for C3 repeat 2) and H1 repeat 2 reached 98% stochastic success on L5 but 0% on L1.
- H1N repeat 2 final pilot completed L1–L8: stochastic 100/96/100/0/14/0/0/100%, 16M ticks, seed 0. [Compact evidence](../fireboy_watergirl/experiments/method_transfer/04_integrated_final_pilot/results/summary.csv). Shared H1N design locked for integration; replication verifies learning on selected layouts but not stable all-layout performance.
- [Task 5.2](../fireboy_watergirl/docs/method_transfer/task_5_2_environment_interface.md): 664-d/repeat-2 shared wrapper and converter implemented; native pilot evidence, source parity and offline synthetic tests PASS; 372 human episodes action/split audited. Native parity report PASS (8/8), conversion report PASS (372 episodes, 336,306 role labels); actual trained BC integration and independent shard audit pending. [Verification](../fireboy_watergirl/experiments/method_transfer/04_integrated_final_pilot/results/verification/README.md).
- [Task 5.3](../fireboy_watergirl/docs/method_transfer/task_5_3_reward_design.md): pilot evidence and common config locked; independent seeds 1/2 replication completed 8/8 on L1/L3/L5/L8; three-seed stochastic mean 87.33/100/14/81.33%, variable stability. No claim of official FWG training/evaluation in this commit. Original ZIP archives and model weights remain external, with provenance in the [manifest](../fireboy_watergirl/experiments/method_transfer/artifact_manifest.csv).


### Task 5.4–5.7 preparation — 17/12/2026

- [Training package](../fireboy_watergirl/training/README.md) and [integration analysis](../fireboy_watergirl/docs/method_transfer/tasks_5_4_to_5_7_integration.md): shared PPO runner, duration-aware GAE, per-episode role-aware BC partner, masked PPO updates, checkpoint/resume, independent BC/HProxy training and evaluation; organized output directories. NumPy offline tests and syntax PASS.
- [Four Kaggle launchers](../fireboy_watergirl/notebooks/formal_training/) for native smoke, human training, actual PPO pilot and evaluation. [Native PyTorch integration smoke](../fireboy_watergirl/results/formal_training/integration_smoke/README.md) PASS_SMOKE_ONLY (17/12/2026): both methods on L1, 512 ticks/run, exact resume, frozen random BC fixture, checkpoint reload. No actual human-model training; real BC integration, representative pilots, multi-seed verification and approval remain pending. Formal profile blocked by release gate.

## Repository cleanup

[Report index](../overcooked/reports/README.md) is canonical entry point. 311 legacy files removed from main checkout only; [archive snapshot](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/564c9e59b0f2c7973462f22f9550010a1154630e/outdated_repo) and archive branch preserve all files. FWG pilot paths are consolidated under the four-phase index; old files remain accessible in the pre-cleanup commit.



- Human Model plan updated (17/12/2026): one BC and five HProxy candidates per L1–L8, select by native task success (not shaped reward), evaluate selected models on separate seeds; enforce matching layout in PPO-BC and HProxy evaluation. Source syntax and offline filtering/ranking checked; new Torch/native execution and training pending. Prior smoke applies to historical source.

- Self-play integration design locked at dc5139c per user direction: [implementation lock](../fireboy_watergirl/docs/method_transfer/self_play_implementation.md). Existing H1N pilot/replication and historical smoke reused as evidence. No new integrated learning experiment claimed; remaining runtime validation deferred to common 5.7 gate, formal approval closed.

- Final Task 5 consistency: 48 matched method configuration pairs across L1–L8/seeds0–2/smoke and pilot profiles plus NumPy contract tests PASS. [Final verification](../fireboy_watergirl/docs/method_transfer/implementation_consistency.md) consolidates existing evidence; actual selected Human Models, revised-source real BC/HProxy smoke and integrated pilot artifact review pending. No official release or training.
