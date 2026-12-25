# Human-AI Coordination

Đồ án tái hiện PPO Self-play và PPO-BC trên Overcooked theo Carroll et al. (2019), sau đó chuyển giao sang Fireboy & Watergirl. BC là human-model / imitation baseline; HProxy là đối tác đánh giá độc lập theo thiết kế.

## Bắt đầu tại đây

| Nội dung | Vị trí chính |
|---|---|
| **Overcooked — báo cáo và kết luận** | [Reports index](overcooked/reports/README.md) |
| Training/evaluation metrics và biểu đồ | [Task 3: SP / PPO-BC / BC / comparison](overcooked/results/performance_analysis/) |
| Paper comparison | [Task 4](overcooked/reports/paper_comparison/) |
| Stability và kết luận tái hiện | [Task 5](overcooked/reports/stability_and_reproduction/overcooked_replication_conclusion.md) |
| **Chuyển giao PPO từ Overcooked sang FWG** | [Báo cáo so sánh](docs/method_transfer/method_transfer_evaluation_report.md) · [Notebook](docs/method_transfer/cross_environment_analysis.ipynb) · [Thí nghiệm đối chứng](docs/method_transfer/ablation_results/) · [Dữ liệu và hướng dẫn](docs/method_transfer/) |
| **FWG · Hiệu quả và phối hợp** | [Báo cáo hiệu quả và phối hợp](fireboy_watergirl/results/performance_analysis/performance_evaluation_report.md) · [Notebook, bảng và biểu đồ](fireboy_watergirl/results/performance_analysis/) |
| **FWG và Overcooked · Từng màn và mô hình** | [Tình huống ở 8 màn FWG và 5 layout Overcooked](docs/layout_analysis/layout_model_analysis.md) · [Bảng theo vai, seed và mã tái lập](docs/layout_analysis/) |
| **FWG · Phân tích thất bại** | [Báo cáo](fireboy_watergirl/results/failure_analysis/failure_case_analysis_report.md) · [Notebook](fireboy_watergirl/results/failure_analysis/failure_analysis.ipynb) · [39 trajectory](fireboy_watergirl/results/failure_analysis/failure_case_replays/) · [Dữ liệu và hướng dẫn](fireboy_watergirl/results/failure_analysis/) |
| **FWG · Lỗi theo level và vai** | [Self-play từ L1 đến L8](fireboy_watergirl/results/failure_analysis/self_play_by_level.md) · [Role asymmetry và kiểm định](fireboy_watergirl/results/role_asymmetry/) · [Kết quả theo checkpoint](fireboy_watergirl/results/role_asymmetry/by_checkpoint.csv) |
| FWG · Đánh giá phối hợp | [Notebook Kaggle](fireboy_watergirl/coordination_evaluation/FWG_Evaluation_Kaggle.ipynb) · [40 checkpoint và hướng dẫn](fireboy_watergirl/coordination_evaluation/) |
| Fireboy & Watergirl | [Project README](fireboy_watergirl/README.md) · [4-phase pilot experiments](fireboy_watergirl/experiments/method_transfer/README.md) |
| Roadmap, status, evaluation protocol | [Roadmap](docs/project_roadmap.md) · [Status](docs/project_status.md) · [Protocol](docs/evaluation_protocol.md) |

**Overcooked status (12/12/2026):** SP và PPO-BC đã hoàn thành 15 primary runs mỗi phương pháp (5 layouts × 3 seeds, 5.004M steps/seed). BC 5 models. Formal evaluation SP 4500, PPO-BC 3000, BC 1000 episodes theo artifact. Task 3–5 và implementation comparison đã lập báo cáo; còn giới hạn audit raw SP training logs, raw BC evaluation, exact parity và HProxy selection. Tái hiện một phần có điều chỉnh, không phải exact replication.

## Cấu trúc repo

- `overcooked/`: code, configs, data, notebooks, results, reports.
- `fireboy_watergirl/`: game, environment, data collection, training và kết quả chuyển giao.
- `docs/`: roadmap, protocol và tiến độ.
- `shared/`: chỉ thành phần dùng chung.

Checkpoint, dữ liệu và notebook hiện hành giữ nguyên đường dẫn. Chỉ giữ launcher đang sử dụng và bằng chứng thực nghiệm cần tái lập; bản nháp không chạy hoặc đã thay thế lưu qua Git history, không nhân bản vào thư mục archive mới. Đặt tên tệp theo nội dung, không theo số task. Raw run ZIPs và dữ liệu chuyển đổi riêng tư giữ ngoài Git. Không trộn profile 2M/paper_faithful với RLlib Reference 5M; CC seed 2 vẫn là primary, seed 3 supplementary. Không load pickle không tin cậy. Không commit dữ liệu người chơi thô mặc định.

## Lịch sử

311 file trong `outdated_repo/` đã được đưa ra khỏi working tree main để tránh clutter và lỗi long path Windows. Toàn bộ được giữ nguyên tại [archive branch](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/archive/overcooked-pre-cleanup-2026-12-12/outdated_repo) và [snapshot cố định](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/564c9e59b0f2c7973462f22f9550010a1154630e/outdated_repo); không rewrite Git history. Các báo cáo theo layout, provenance và checkpoint hiện hành vẫn là bằng chứng, không xóa. Năm launcher Paper-faithful 2M được thay bằng workflow RLlib Reference 5M; [snapshot trước khi bỏ launcher cũ](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/3760c67ab98c422e5064a41d63f9484b4145833b/overcooked/notebooks/self_play) giữ nguyên mã nguồn lịch sử. [Chi tiết lịch sử tiến độ](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/564c9e59b0f2c7973462f22f9550010a1154630e/docs/project_status.md).
