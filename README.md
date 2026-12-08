# Human-AI Coordination

Đồ án tái hiện Self-play (PPO SP) và PPO-BC trên Overcooked, sau đó chuyển giao và đánh giá trên Fireboy & Watergirl. BC là thành phần phục vụ Human Model/PPO-BC; không mặc định là phương pháp đánh giá thứ ba. Mục tiêu là tái hiện phương pháp, không phát triển thuật toán mới.

## Lộ trình

- [Giai đoạn 2–6 và sản phẩm từng task](docs/project_roadmap.md)
- [Tiến độ, giới hạn và bước tiếp theo](docs/project_status.md)
- [Evaluation protocol](docs/evaluation_protocol.md)

Hiện tại: **Giai đoạn 3 — Self-play Paper-faithful: smoke test PASS, pilot training đang thực hiện**. Một số công việc xây dựng Fireboy & Watergirl thuộc Giai đoạn 5 đã được thực hiện trước. Không coi smoke test là kết quả tái hiện chính thức.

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

Giữ nguyên smoke-test run Overcooked hiện có, gồm checkpoint nhỏ và metrics. File `.gitignore` có ngoại lệ cho run này. Không tải pickle từ nguồn không tin cậy. Các checkpoint huấn luyện lớn về sau lưu riêng (Kaggle/Git LFS hoặc kho phù hợp), kèm đường dẫn, phiên bản, cấu hình và checksum trong báo cáo. Không commit demonstration người chơi thô mặc định. CSV metrics, báo cáo và cấu hình vẫn được Git theo dõi.

Khi kết thúc mỗi task, cập nhật `docs/project_status.md` và lưu log thực tế; phân biệt rõ đã chạy, chưa chạy và hạn chế. Không thay đổi gameplay, reward hay phương pháp chỉ để đạt test.

## Self-play hiện hành

Dùng [Paper-faithful](overcooked/reports/self_play/paper_faithful_report.md) và [training plan](overcooked/reports/self_play/training_plan.md). Kết quả cấu hình cũ được lưu tại [outdated_repo](outdated_repo/self_play/README.md); không dùng để đánh giá cấu hình mới. Repository tác giả năm 2019 dùng để đối chiếu, runtime vẫn là RLlib port đã pin. PPO-BC và Fireboy & Watergirl không thay đổi.
