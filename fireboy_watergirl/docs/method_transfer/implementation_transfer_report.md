# Kết quả chuyển giao và tích hợp FWG

## Phiên bản cố định ngày 17/12/2026

Mã huấn luyện [f49d816](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/f49d8165b5a573ac2238a05c74a251b62abaa8f2/fireboy_watergirl) dùng chung cho PPO-SP và PPO-BC. SHA-256 của tập file theo runner là `64caf0240737318bd2a6d616859d1695eb7193d583589b0d77f24877f8284d30`. [Notebook SP](../../notebooks/formal_training/self_play_5m.ipynb) ghim commit này. Các tệp tài liệu, script chuẩn bị dữ liệu và notebook bàn giao nằm ngoài tập file tính fingerprint. Nguồn dữ liệu và phân chia theo [Task 4](../human_data_collection/human_data_collection.md).

Ngân sách formal là 5.000.000 physics tick cho từng phương pháp, từng level L1–L8 và từng seed 0, 1, 2. H1N, repeat 2, horizon 3.600 và trọng số BC/HProxy đã chọn được giữ cố định. Dùng checkpoint cuối ngân sách. Lưu log và fingerprint theo từng run. Không trộn checkpoint pilot hoặc checkpoint của phiên bản khác khi resume.

Nguồn [pilot PPO-BC 2d9ca67](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/2d9ca671fbec195f27752b3b975dc31f64dcf906/fireboy_watergirl) và [bản tổng hợp trước dọn dẹp c8ba434](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/c8ba434d9b7bcc743717267ec7470577212d5cd5/fireboy_watergirl). Các số đo dưới đây đến từ lần chạy ghi trong từng báo cáo. Chưa có kết quả formal trong phần này.

| Mục | Bằng chứng và phạm vi |
|---|---|
| 5.1. Đối chiếu | [Ma trận chuyển giao và mã RLlib tham chiếu](method_transfer_analysis.md). Dùng lại nguyên lý PPO, điều chỉnh framework, feature, reward và cách tính thời gian. |
| 5.2. Môi trường | [Native parity 8/8](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/native_parity.json), [replay 372 episode](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/conversion_report.json). Cùng H1N, observation 664, 6 action, repeat 2. |
| 5.3. Reward | [Bốn phase](../../experiments/method_transfer/README.md). H1N seed 0 chạy L1–L8. Thêm seed 1 và 2 trên L1, L3, L5, L8. L4/L6/L7 thất bại ở seed 0, L5 yếu, L8 biến động. |
| 5.4. Self-play | [Smoke tích hợp](../../results/formal_training/integration_smoke/README.md) có cả resume và nạp checkpoint. [Pilot nhiều seed](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/three_seed_summary.csv) dùng runner lịch sử. Runner chung hiện tại thay đổi cách chia minibatch và định tuyến model theo level. |
| 5.5. Human Model | [48 ứng viên, 16 model được chọn, 800 episode báo cáo](human_model_validation_report.md). BC giữ seed 0. Tiêu chí xếp lại HProxy thay đổi sau screening, tách riêng seed báo cáo. Trọng số nằm trong archive riêng. |
| 5.6. PPO-BC | [BC thật, L1 seed 0](../../results/formal_training/ppo_bc_pilot/L01/seed_0/README.md). Smoke 512 tick, pilot 2.000.106 tick, 245 lần cập nhật, 10.202 episode, BC đóng băng. Các lượt kiểm tra PPO/PPO đạt 40%, 20%, 70%, 30% trên 10 episode mỗi mốc. |
| 5.7. Nhất quán | [48 cặp cấu hình](../../results/formal_training/consistency/offline_contract.json) của 8 level × 3 seed × 2 profile smoke/pilot. Hai phương pháp dùng chung runner, H1N, ngân sách, checkpoint, logging và evaluation. |

## Giới hạn

[Evaluation](../../evaluation/evaluate_ppo.py) có đường nạp HProxy theo level và đảo hai vai. Chưa có báo cáo chạy cặp PPO–HProxy đã chọn trên bản tích hợp này. Chưa chạy lại smoke SP sau khi thay đổi source. Kết quả rollout Human Model và screening PPO/PPO chưa đủ để kết luận lợi ích phối hợp. Tính ổn định trên toàn bộ level vẫn là câu hỏi thực nghiệm.

## Sản phẩm Task 5

1. [method_transfer_analysis.md](method_transfer_analysis.md)
2. [environment_interface.md](environment_interface.md)
3. [reward_design.md](reward_design.md)
4. [pilot_results](../../results/pilot_results/README.md)
5. [train_selfplay.py](../../training/train_selfplay.py)
6. [train_bc.py](../../training/train_bc.py)
7. [train_hproxy.py](../../training/train_hproxy.py)
8. [train_ppo_bc.py](../../training/train_ppo_bc.py)
9. [Human Model manifest, curves and checkpoint fingerprints](../../results/human_models/candidate_screening.csv), private archived weights retained outside Git.
10. [human_model_validation_report.md](human_model_validation_report.md)
11. [Locked environment/reward configuration](../../configs/method_transfer/h1n_locked.json) and [training configurations](../../configs/formal_training/).
12. This implementation_transfer_report.md.
