# Task 6 — Báo cáo mức độ tái hiện implementation

Chốt ngày 12/12/2026. Phạm vi: PPO Self-play, BC Human Model, HProxy (cấu trúc và training provenance), PPO-BC trên Overcooked. Formal evaluation, so sánh phối hợp với HProxy, kiểm định giả thuyết và human study thuộc task khác.

## 1. Bằng chứng và mức độ hoàn thành

| Thành phần | Bằng chứng hiện có | Mức độ tái hiện |
|---|---|---|
| PPO Self-play | 5 layout × 3 seed, config actual, checkpoint manifest | Tái hiện nguyên lý và training pipeline theo RLlib port, có điều chỉnh |
| BC | 5 layout, seed 0, metadata, training history, frozen weights | Tái hiện imitation MLP, thay đổi feature dimension và lựa chọn seed |
| HProxy | TEST metadata, frozen weights, candidate manifest | Tái hiện vai trò model độc lập ở cấp nguồn dữ liệu; không chứng nhận trajectory independence |
| PPO-BC | 5 layout × 3 seed, expected configs/templates, provenance, final checkpoints | Tái hiện thiết kế PPO + BC curriculum ở cấp cấu hình/artifact; runtime freeze/mapping chưa kiểm chứng đầy đủ |

Nguồn: [SP checkpoints](../../results/self_play/rllib_reference/CHECKPOINTS.md), [PPO-BC checkpoints](../../results/ppo_bc/rllib_reference/CHECKPOINTS.md), [BC artifacts](../../data/ppo_bc/human_models/), [HProxy artifacts](../../data/human_models/), [PPO-BC source metadata](../../results/ppo_bc/rllib_reference/summary/source_metadata/). Snapshot audit b8b0db6de6f4c27c143c029c0ce934156e07efb1. Upstream 739950a079cdaed5a44fcc662efc40244c205d06.

## 2. Training completion (không phải formal evaluation)

| Layout | SP primary runs | PPO-BC primary runs | SP final training sparse mean ± sample SD | PPO-BC final training sparse mean ± sample SD |
|---|---:|---:|---:|---:|
| cramped_room | 3 | 3 | 230.07 ± 6.92 | 160.07 ± 5.08 |
| asymmetric_advantages | 3 | 3 | 428.60 ± 6.13 | 176.07 ± 3.49 |
| coordination_ring | 3 | 3 | 184.53 ± 11.69 | 120.13 ± 3.86 |
| forced_coordination | 3 | 3 | 177.87 ± 0.99 | 50.07 ± 8.14 |
| counter_circuit_o_1order | 3 | 3 | 105.47 ± 91.34 | 93.93 ± 2.84 |

Nguồn: [SP training summary](../../results/self_play/rllib_reference/summary/layout_summary.csv), [PPO-BC training summary](../../results/ppo_bc/rllib_reference/summary/layout_summary.csv). Mỗi run 417 iterations/5,004,000 environment steps; 75,060,000 steps/phương pháp, tổng 150,120,000 steps chính. 100% số run dự kiến hoàn thành không phải 100% paper được tái hiện. Seed 3 SP Counter Circuit bổ sung 5,004,000 steps, không thay thế seed 2 và không đưa vào bảng chính.

Các reward trên mô tả trạng thái training cuối, điều kiện partner khác nhau nên không dùng để xếp hạng khả năng phối hợp hoặc kiểm định kết luận paper. SP Counter Circuit seed 2 hoàn thành budget nhưng reward cuối bằng 0; giữ nguyên seed. PPO-BC AA giảm reward khi curriculum thay đổi; không suy diễn nguyên nhân nhân quả. Không tuyên bố hội tụ toán học hoặc tương đương Figure 8/9.

## 3. Thành phần giữ nguyên, điều chỉnh, chưa xác minh

| Nhóm | Nội dung |
|---|---|
| Giữ nguyên | 5 layout, horizon 400, nguyên lý PPO, MLP hai lớp 64, PPO 3 conv × 25 và 3 dense, batch 12000, 8 SGD epochs, nguyên lý chuyển dần sang BC và FC không warm-up SP |
| Theo port tác giả | RLlib TensorFlow thay Baselines, encoder mới, BC 96 features, PPO dense width 64, entropy schedule, layout-specific PPO coefficients và shaping |
| Điều chỉnh nhóm | 2 workers, 3 PPO seeds 0–2, 5.004M budget; PPO-BC dùng coefficient SP recipe và minibatch 2000, constant LR, curriculum điều chỉnh; BC seed 0 và HProxy candidates 0–7 |
| Không tái hiện nguyên trạng | Baselines 2019 runtime, đầy đủ ngân sách/seed gốc, original PPO-BC LR annealing và minibatch recipe |
| Chưa xác minh | PPO-BC train-time mapping/freeze và patch đầy đủ; BC exact optimizer/validation split/stuck logic; độc lập trajectory-level |

Các điều chỉnh quy mô giảm nhu cầu compute, không chứng minh không ảnh hưởng kết quả. Khác biệt về framework và hyperparameter không nên quy hết cho giới hạn tài nguyên. Checkpoint manifest chứng minh artifact presence/provenance, không tự chứng minh runtime correctness. Forced Coordination SP notebook tái dựng từ lab artifacts; launcher riêng không có trong bằng chứng đã đọc.

## 4. Chốt Task 6

6.1 kiến trúc: đã tổng hợp từng phương pháp, nêu khoảng trống. 6.2 training: đã đối chiếu thông số thực tế ở mức recorded config và metadata. 6.3 tổng hợp: hoàn thành báo cáo có giới hạn. Kết luận **methodological reproduction with documented adaptations**, không phải exact replication. Không yêu cầu retrain chỉ để đóng tài liệu Task 6; nếu cần chứng nhận runtime đầy đủ, bổ sung launcher/patch và freeze/mapping audit trong hồ sơ implementation. Không sử dụng bất kỳ bảng formal evaluation nào để chốt Task 6.

Sản phẩm: [paper_implementation_comparison.md](paper_implementation_comparison.md), [hyperparameter_comparison.csv](hyperparameter_comparison.csv), báo cáo này. Các báo cáo SP cũ được giữ làm nguồn lịch sử.
