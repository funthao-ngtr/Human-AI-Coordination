# Fireboy & Watergirl

**Implementation đã chốt ngày 17/12/2026** · [Source f49d816](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/f49d8165b5a573ac2238a05c74a251b62abaa8f2/fireboy_watergirl) · [Notebook Kaggle Self-play 5M](notebooks/formal_training/self_play_5m.ipynb)

[Thu thập và tiền xử lý Human–Human](docs/human_data_collection/human_data_collection.md) · [Phạm vi xác minh](docs/method_transfer/implementation_transfer_report.md)

## Bốn phase chuyển giao

| Phase | Nội dung |
|---|---|
| [01 · Chuyển giao ban đầu](experiments/method_transfer/01_initial_transfer/) | Baseline, lỗi di chuyển và học nhảy |
| [02 · Thích nghi với platformer](experiments/method_transfer/02_platformer_adaptation/) | Observation, action repeat, đối chiếu proxy và native |
| [03 · Phối hợp](experiments/method_transfer/03_cooperation_shaping/) | Công tắc, cửa, thang nâng và reward trung gian |
| [04 · Pilot H1N](experiments/method_transfer/04_integrated_final_pilot/) | Ablation, L1–L8 và tái lập trên bốn level đại diện |

[Luồng thí nghiệm và nguồn dữ liệu](experiments/method_transfer/README.md) · [Đối chiếu Overcooked](docs/method_transfer/method_transfer_analysis.md)

## Tích hợp và kết quả

- [Quy trình đánh giá phối hợp](coordination_evaluation/evaluation_protocol.md) · [Chỉ số](coordination_evaluation/evaluation_metrics.md) · [Kiểm tra pipeline](coordination_evaluation/evaluation_validation_report.md)
- [Huấn luyện Self-play, PPO-BC và Human Model](training/README.md) · [Cấu hình PPO](configs/formal_training/common.json) · [H1N](configs/method_transfer/h1n_locked.json)
- [Kết quả pilot và đường học](results/pilot_results/README.md) · [Báo cáo tổng hợp](docs/method_transfer/implementation_transfer_report.md) · [Cấu trúc lưu kết quả formal](results/formal_training/README.md)
- [Reward baseline](game/rewards/reward_design.md) · [Level](game/levels/level_design.md) · [Gymnasium](docs/gymnasium_environment/environment_test_report.md) · [Human data](human-data/README.md)
