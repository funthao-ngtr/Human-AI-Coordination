# Overcooked — report index

Đọc theo thứ tự này; không cần mở từng report lịch sử để hiểu kết luận.

| Giai đoạn / task | Tài liệu chính | Dữ liệu và hình |
|---|---|---|
| Environment | [Verification](Overcooked_Environment_Verification_Report.md) | [Tests](../tests/) |
| Implementation (training Task 6 / roadmap 3.6) | [Comparison](reproduction/paper_implementation_comparison.md) · [Reproduction report](reproduction/reproduction_report.md) | [Hyperparameters](reproduction/hyperparameter_comparison.csv) |
| Evaluation Task 3 / roadmap 4.3 | [Performance analysis](../results/performance_analysis/comparison/performance_analysis.md) | [SP](../results/performance_analysis/self_play/) · [PPO-BC](../results/performance_analysis/ppo_bc/) · [BC](../results/performance_analysis/bc/) · [Comparison](../results/performance_analysis/comparison/) |
| Evaluation Task 4 / roadmap 4.4 | [Difference analysis](paper_comparison/replication_difference_analysis.md) · [Setup](paper_comparison/paper_vs_implementation.md) | [Paper reference](paper_comparison/paper_reference_results.csv) · [Paper vs replication](paper_comparison/paper_vs_replication.csv) |
| Evaluation Task 5 / roadmap 4.5 | **[Final conclusion](stability_and_reproduction/overcooked_replication_conclusion.md)** · [Stability analysis](stability_and_reproduction/seed_stability_analysis.md) | [Assessment](stability_and_reproduction/reproduction_assessment.csv) · [Seed stats](stability_and_reproduction/seed_statistics.csv) · [Episode stats](stability_and_reproduction/episode_statistics.csv) · [Seed figure](stability_and_reproduction/seed_stability.png) · [Distribution](stability_and_reproduction/episode_distribution.png) |

## Source evidence (not duplicate final reports)

- [SP training artifacts](../results/self_play/rllib_reference/) and [PPO-BC training artifacts](../results/ppo_bc/rllib_reference/).
- [BC training models](../data/ppo_bc/human_models/) and [selected HProxy](../data/human_models/).
- [Original formal evaluation](../results/evaluation/).
- [Earlier SP reports](self_play/): layout-specific training provenance, smoke and historical SP-only Task 6; retained as supporting evidence, superseded by joint reports.
- [Historical archive](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/564c9e59b0f2c7973462f22f9550010a1154630e/outdated_repo) is not part of main working tree.

Status: methodological reproduction with documented adaptations; outstanding raw-data checks and exact parity limitations are in final conclusion. Do not count repeated tables as independent experiments.
