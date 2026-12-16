# 01 — Initial transfer

**Câu hỏi:** PPO Self-play có học được nhiệm vụ FWG với observation, reward và cấu hình chuyển giao ban đầu không?

Khảo sát reward tiến độ, skill shaping, penalty/decay, exploration và PPO hyperparameters. Tổng đã ghi nhận **59 training runs, 11,547,632 environment steps** (23,095,264 agent steps); technical replay không tính vào training. Level 1 chưa đạt success ổn định: nhiều lần timeout hoặc chết, đôi lúc xuất hiện hazard crossing nhưng không tái lập ổn định. Không kết luận agent hoàn toàn không phát sinh hành động nhảy; Level 3 và smoke Level 8 có tín hiệu phối hợp hạn chế.

- [Run ledger](run_ledger.csv): toàn bộ số liệu đã tổng hợp, giữ ID lịch sử để truy xuất.
- [Source manifest](source_manifest.csv): nguồn artifact gốc.
- [Nhật ký chi tiết đã lưu trong Git](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/ca83d99728ed858bb57b45d25044384ac5aaa057/fireboy_watergirl/results/preliminary_v1).

**Kết luận:** chuyển sang diagnostic environment để tách riêng ảnh hưởng của observation và decision frequency; không tăng penalty hay chỉnh hyperparameter liên tục mà thiếu bằng chứng. Các thử nghiệm nhỏ không chia thành thư mục phiên bản nữa.
