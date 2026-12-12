# Overcooked — report index

Đọc theo thứ tự này; không cần mở từng report lịch sử để hiểu kết luận.

| Giai đoạn / task | Tài liệu chính | Dữ liệu và hình |
|---|---|---|
| Environment | [Verification](Overcooked_Environment_Verification_Report.md) | [Tests](../tests/) |
| Implementation (training Task 6 / roadmap 3.6) | [Comparison](reproduction/paper_implementation_comparison.md) · [Reproduction report](reproduction/reproduction_report.md) | [Hyperparameters](reproduction/hyperparameter_comparison.csv) |
| Evaluation Task 3 / roadmap 4.3 | [Performance analysis](../results/task3/comparison/performance_analysis.md) | [SP](../results/task3/self_play/) · [PPO-BC](../results/task3/ppo_bc/) · [BC](../results/task3/bc/) · [Comparison](../results/task3/comparison/) |
| Evaluation Task 4 / roadmap 4.4 | [Difference analysis](task4/replication_difference_analysis.md) · [Setup](task4/paper_vs_implementation.md) | [Paper reference](task4/paper_reference_results.csv) · [Paper vs replication](task4/paper_vs_replication.csv) |
| Evaluation Task 5 / roadmap 4.5 | **[Final conclusion](task5/overcooked_replication_conclusion.md)** · [Stability analysis](task5/seed_stability_analysis.md) | [Assessment](task5/reproduction_assessment.csv) · [Seed stats](task5/seed_statistics.csv) · [Episode stats](task5/episode_statistics.csv) · [Seed figure](task5/seed_stability.png) · [Distribution](task5/episode_distribution.png) |

## Source evidence (not duplicate final reports)

- [SP training artifacts](../results/self_play/rllib_reference/) and [PPO-BC training artifacts](../results/ppo_bc/rllib_reference/).
- [BC training models](../data/ppo_bc/human_models/) and [selected HProxy](../data/human_models/).
- [Original formal evaluation](../results/evaluation/).
- [Earlier SP reports](self_play/): layout-specific training provenance, smoke and historical SP-only Task 6; retained as supporting evidence, superseded by joint reports.
- [Historical archive](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/564c9e59b0f2c7973462f22f9550010a1154630e/outdated_repo) is not part of main working tree.

Status: methodological reproduction with documented adaptations; outstanding raw-data checks and exact parity limitations are in final conclusion. Do not count repeated tables as independent experiments.
