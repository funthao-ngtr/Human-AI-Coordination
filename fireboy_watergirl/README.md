# Fireboy & Watergirl

[Thực nghiệm bổ sung](supplementary_experiment/) · [Phân tích lỗi L3–L7](supplementary_experiment/failure_analysis/) · [Thử nghiệm HProxy chưa chốt](supplementary_experiment/retrain_hproxy/)

[**Hiệu quả và khả năng phối hợp**](results/performance_analysis/performance_evaluation_report.md) · [Hai notebook và kết quả phân tích](results/performance_analysis/) · [Thời điểm hai nhân vật tới đích theo seed](results/performance_analysis/exit_diagnostics.csv)

[**So sánh PPO-BC và PPO Self-play**](results/coordination_evaluation/comparison/) · Trên 8 level với cùng HProxy, PPO-BC hoàn thành **17,73%** và Self-play hoàn thành **9,38%** số lượt. [Kết quả PPO-BC](results/coordination_evaluation/ppo_bc/) · [Notebook Kaggle](coordination_evaluation/FWG_PPOBC_Evaluation_Kaggle.ipynb).

[**Kết quả đánh giá PPO Self-play**](results/coordination_evaluation/self_play/) · 8.000 lượt trên 8 level. Tỷ lệ hoàn thành trung bình đạt 53,33% khi tự chơi và 9,38% khi ghép HProxy.

**Đánh giá phối hợp** · [Notebook Kaggle](coordination_evaluation/FWG_Evaluation_Kaggle.ipynb) · [Cách chạy từ main](coordination_evaluation/) · [24 SP, 8 BC, 8 HProxy](coordination_evaluation/inputs/) và [24 PPO-BC](coordination_evaluation/inputs/ppo_bc/). Chế độ mặc định kiểm tra đầu vào, không chạy rollout.

**PPO-BC · 22/12/2026** — [24 run BC100 và đường học](results/formal_training/ppo_bc/) · [Danh sách checkpoint cuối](results/formal_training/ppo_bc/evaluation_inputs.csv). Khi chơi với BC cuối train, PPO-BC hoàn thành 855/4.800 lượt (17,81%).

**PPO Self-play · 19/12/2026** — [24 formal training runs and learning curves](results/formal_training/self_play/) · [Evaluation input manifest](results/formal_training/self_play/evaluation_inputs.csv). All eight levels and all three seeds are included. The runs used [f49d816](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/f49d8165b5a573ac2238a05c74a251b62abaa8f2/fireboy_watergirl). The preparation and release notes below describe the earlier integration stage on this branch.

Reusable game and environment code lives in game/, game_engine/, and environment/. Tests live in tests/. Method-transfer pilot experiments are organized in experiments/method_transfer/; official training and evaluation remain separate.

## Task 3

See [Task 3 guide](docs/gymnasium_environment/README_ENVIRONMENT.md) and [test report](docs/gymnasium_environment/environment_test_report.md). Run from the project root:

    python -m pip install -r configs/gymnasium_environment/requirements-environment.txt
    python scripts/environment_validation/native_verify.py

Offline verification is not native Gymnasium certification. Existing Task 1 and Task 2 paths are preserved.

## Method transfer — exploratory PPO pilots

- [Four-phase experiment index and flowchart](experiments/method_transfer/README.md)
- [Transfer/reuse matrix](docs/method_transfer/overcooked_to_fwg_comparison.md)
- [Final Pilot notebook](experiments/method_transfer/04_integrated_final_pilot/final_pilot.ipynb)
- [Locked common H1N design](configs/method_transfer/h1n_locked.json)
- [Task 5.2 environment interface](docs/method_transfer/environment_interface.md)
- [Task 5.3 reward design and results](docs/method_transfer/reward_design.md)
- [Kaggle verification and seed replication](experiments/method_transfer/04_integrated_final_pilot/verify_and_replicate.ipynb)

The Final Pilot completed 8/8 layouts. H1N repeat 2 achieved stochastic success 100/96/100/0/14/0/0/100% (seed 0). New common TransferEnv and human data replay converter implemented. [Native parity and conversion PASS; H1N representative replication complete](experiments/method_transfer/04_integrated_final_pilot/results/verification/README.md). H1N stability varies by layout; formal training results are linked above. Legacy Task 3 environment remains intact.


## Task 5.4–5.7 — Integrated training preparation (17/12/2026)

- [Task 5 canonical method-transfer index](docs/method_transfer/method_transfer_analysis.md)
- [SP, Human Model, PPO-BC and validation report](docs/method_transfer/training_pipeline_integration.md)
- [Training package](training/README.md), [common configuration](configs/formal_training/common.json), [Human Model training baseline](configs/formal_training/human_baseline.json)
- [Organized output schema](results/formal_training/README.md)
- Kaggle: [Native integration smoke](notebooks/formal_training/integration_smoke.ipynb), [Human Model selection](notebooks/formal_training/human_model_selection.ipynb), [PPO pilots](notebooks/formal_training/ppo_pilot.ipynb), [Evaluation](notebooks/formal_training/evaluation.ipynb), [Final implementation consistency](notebooks/formal_training/consistency_verification.ipynb).

Source prepared; offline NumPy checks, compilation, and [native PyTorch integration smoke](results/formal_training/integration_smoke/README.md) PASS for both PPO methods with a random frozen BC fixture. Trained BC/HProxy outputs are available; integrated representative PPO pilots and common verification remain pending. Common H1N uses the same native interface and recipe in both methods; PPO-BC schedule is proposed; formal launch remains blocked by the review gate. Raw runs and converted human data are not committed.


Human Model design revised per user instruction: one BC (seed 0) and five HProxy candidates (seeds 0–4) per layout, selected by native task success with report seeds kept separate. All 48 candidate runs completed; 16 checkpoints selected. Offline artifact audit and native behavior diagnostics completed; common consistency verification remains pending. Updated routing requires matching human checkpoint layout. Repeat integration smoke for changed source before final approval.

[PPO Self-play implementation locked for integration](docs/method_transfer/self_play_implementation.md) using completed H1N pilot/replication and historical native smoke; revised-source final common verification remains pending. See the separate training snapshot above for the completed SP runs.

[Human Model behavior diagnostics](results/human_models/diagnostics/README.md) compare recorded human success, jump-command predictions and repeat-2 action alignment. [Kaggle diagnostic notebook](notebooks/formal_training/human_model_diagnostics.ipynb) runs native replay and matched greedy/stochastic evaluation without retraining or changing selected checkpoints.

The [event-aware Human Model pilot](docs/method_transfer/human_event_aware_pilot.md) completed six 100-epoch runs but did not resolve greedy timeout and stochastic task-success failures. Do not expand it. The active integration candidate uses existing 30-epoch/early-stopping baseline BC/HProxy models with [reselection by success, raw return, death, NLL and seed](notebooks/formal_training/human_model_selection.ipynb); no retraining. The reselection and all 16 native reports completed; the submitted archive passed checkpoint, tensor-storage and rollout audits. Human Model selection is ready for integration review; common verification and formal approval remain pending. Official release remains closed.
