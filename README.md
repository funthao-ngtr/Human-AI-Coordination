# Human-AI Coordination

Đồ án tái hiện Self-play (PPO SP) và PPO-BC trên Overcooked, sau đó chuyển giao và đánh giá trên Fireboy & Watergirl. BC là thành phần phục vụ Human Model/PPO-BC; không mặc định là phương pháp đánh giá thứ ba. Mục tiêu là tái hiện phương pháp, không phát triển thuật toán mới.

## Lộ trình

- [Giai đoạn 2–6 và sản phẩm từng task](docs/project_roadmap.md)
- [Tiến độ, giới hạn và bước tiếp theo](docs/project_status.md)
- [Overcooked evaluation — protocol, code, notebooks, results](overcooked/evaluation/README.md)

Hiện tại: **Giai đoạn 3 — PPO Self-play RLlib Reference hoàn thành training 5/5 layouts, 15/15 runs và phần Self-play Task 6.** Smoke evaluation đã PASS 7/7 điều kiện (21/21 episodes); timing pilot, final HProxy selection, Human Data Audit và toàn bộ PPO-BC checkpoints vẫn pending. Formal evaluation chưa thực hiện. Seed 3 Counter Circuit chỉ là bổ sung. Một số công việc Fireboy & Watergirl đã thực hiện trước.

## Cấu trúc

| Thư mục | Vai trò |
|---|---|
| `overcooked/` | Môi trường, tái hiện, training, evaluation và artifact Overcooked |
| `fireboy_watergirl/` | Game, Gymnasium, data, training và evaluation Fireboy & Watergirl |
| `shared/` | Chỉ dùng cho thành phần thực sự dùng chung |
| `docs/` | Lộ trình, tiến độ và protocol chung |

Trong mỗi môi trường, `configs/`, `training/`, `evaluation/`, `scripts/`, `tests/`, `results/` có vai trò riêng. Các đường dẫn Task 1–3 của Fireboy & Watergirl được giữ nguyên để bảo toàn khả năng tái lập. Các thư mục `.gitkeep` chỉ là chỗ chuẩn bị, không phải implementation đã hoàn thành.

## Kiểm thử và thực nghiệm

- [Overcooked: báo cáo môi trường](overcooked/reports/Overcooked_Environment_Verification_Report.md), [PPO smoke test](overcooked/reports/self_play/algorithm_smoke_test.md). Dùng môi trường dependencies riêng theo báo cáo/notebook, không ép dùng chung với Fireboy & Watergirl.
- [Fireboy & Watergirl: hướng dẫn](fireboy_watergirl/README.md), [báo cáo Task 3](fireboy_watergirl/docs/task3/environment_test_report.md). Từ thư mục `fireboy_watergirl/` chạy `python -m pip install -r configs/task3/requirements-task3.txt` rồi `python scripts/task3/native_verify.py`.
- Import environment chính thức của Fireboy & Watergirl: `from environment import FireWaterEnv` khi chạy từ thư mục game. `environment/legacy/` chỉ phục vụ kiểm thử và replay lịch sử.

## Quản lý artifact

Smoke-test và kết quả profile cũ được lưu trong `outdated_repo/self_play/`; không dùng làm checkpoint của RLlib Reference. Các kết quả 5M hiện hành được lưu ở `overcooked/results/self_play/rllib_reference/`, checkpoint đầy đủ nằm trong ZIP gốc. Không tải pickle từ nguồn không tin cậy. Các checkpoint huấn luyện lớn về sau lưu riêng (Kaggle/Git LFS hoặc kho phù hợp), kèm đường dẫn, phiên bản, cấu hình và checksum trong báo cáo. Không commit demonstration người chơi thô mặc định. CSV metrics, báo cáo và cấu hình vẫn được Git theo dõi.

Khi kết thúc mỗi task, cập nhật `docs/project_status.md` và lưu log thực tế; phân biệt rõ đã chạy, chưa chạy và hạn chế. Không thay đổi gameplay, reward hay phương pháp chỉ để đạt test.

## Self-play hiện hành

Dùng [notebooks RLlib Reference](overcooked/notebooks/self_play/README.md), [cấu hình 5M](overcooked/configs/self_play/rllib_reference/README.md), [đối chiếu implementation Task 6](overcooked/reports/self_play/paper_implementation_comparison.md), [bảng hyperparameter](overcooked/reports/self_play/hyperparameter_comparison.csv), [reproduction report](overcooked/reports/self_play/reproduction_report.md) và [kết quả 15 seed](overcooked/results/self_play/rllib_reference/summary/README.md). Profile `paper_faithful` và các checkpoint cũ là lịch sử, không trộn với `rllib_reference`. Seed 2 Counter Circuit vẫn thuộc kết quả chính; seed 3 đã hoàn thành, chỉ bổ sung (sparse reward 161.6; diagnostic 156). Không khẳng định tái lập toàn bộ paper trước formal evaluation.
