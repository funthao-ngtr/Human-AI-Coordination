# Fireboy & Watergirl — Method-transfer pilot experiments

Phần nghiên cứu thích nghi PPO trước formal training, tổ chức theo **bốn câu hỏi nghiên cứu**, không chia theo các phiên bản V1/V2. Giữ các nguyên lý self-play và PPO, thay observation, reward, temporal interface và cấu hình cần thiết cho game platformer; không tuyên bố exact numerical parity với RLlib.

![Transfer flow](transfer_flow.png)

| Phase | Câu hỏi nghiên cứu | Bằng chứng chính |
|---|---|---|
| [01 Initial transfer](01_initial_transfer/) | Chuyển giao ban đầu có học được kỹ năng không? | 59 runs; L1 không thành công ổn định |
| [02 Platformer adaptation](02_platformer_adaptation/) | Relative observation/action repeat và native integration | Diagnostic 0→93%; native eval qua 3 seed 98.33%; native L1–L3 học được |
| [03 Cooperation shaping](03_cooperation_shaping/) | Làm sao thúc đẩy phối hợp button/lever/door/lift? | L7 lift milestone 95%; H1 L5 stochastic 98% nhưng L1 0% |
| [04 Integrated final pilot](04_integrated_final_pilot/) | Một reward thống nhất kết hợp navigation và cooperation? | H1N final pilot 8/8 completed; L1/L2/L3/L8 ≥96% stochastic; L5 14%; L4/L6/L7 0% |

- [Literature and method-transfer provenance](references.md).
- [Archive manifest](artifact_manifest.csv): SHA-256 và file gốc, lưu ngoài Git; không ghi nhận các archive/checkpoint là đã upload.
- [Method transfer reuse matrix](../../docs/method_transfer/overcooked_to_fwg_comparison.md).
- [Previous repository snapshot ](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/ca83d99728ed858bb57b45d25044384ac5aaa057/fireboy_watergirl): log chi tiết và các thư mục cũ được giữ trong lịch sử Git; không rewrite history. ID thực nghiệm/filename cũ có thể xuất hiện trong dữ liệu nguồn và embedded code để không phá khả năng tái lập.
- Không chứa human demonstration data, model binaries, full ZIP, trùng raw trajectories hoặc optional smoke logs. Formal SP/PPO-BC training/results tách biệt tại training/ và results/.

**H1N design retained; native parity and conversion reports PASS, representative replication 8/8 completed** ([evidence](04_integrated_final_pilot/results/verification/README.md)); không đồng nhất pilot với official training hoặc human-AI evaluation. Level 9–10 được loại khỏi pilot training.

- [Task 5.2 environment interface](../../docs/method_transfer/task_5_2_environment_interface.md)
- [Task 5.3 reward design and evidence](../../docs/method_transfer/task_5_3_reward_design.md)
- [Locked common H1N config](../../configs/method_transfer/h1n_locked.json)

