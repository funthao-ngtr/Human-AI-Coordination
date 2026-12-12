# Task 3 — Tổng hợp performance Overcooked

Nguồn audit: snapshot c84f805e16589db2f29b790e0e0b4d863421915e. Phạm vi cả 5 layout thực tế (đề Task 3 ghi ba layout); primary seeds 0–2, không trộn seed bổ sung. Không chạy evaluation mới. Các artifact gốc giữ nguyên.

## 1. Evaluation với HProxy cố định

| Layout | SP reward ± seed SE | PPO-BC reward ± seed SE | BC reward (episode SE) | SP soups | PPO-BC soups | BC soups |
|---|---:|---:|---:|---:|---:|---:|
| cramped_room | 65.27 ± 21.44 | 121.77 ± 10.79 | 77.70 (1.99) | 3.26 | 6.09 | 3.89 |
| asymmetric_advantages | 115.93 ± 3.89 | 106.07 ± 5.04 | 77.60 (3.64) | 5.80 | 5.30 | 3.88 |
| coordination_ring | 83.10 ± 4.65 | 100.07 ± 1.77 | 45.50 (1.67) | 4.16 | 5.00 | 2.27 |
| forced_coordination | 13.97 ± 1.46 | 24.80 ± 1.33 | 12.20 (1.07) | 0.70 | 1.24 | 0.61 |
| counter_circuit_o_1order | 11.47 ± 4.97 | 50.73 ± 2.42 | 24.70 (1.28) | 0.57 | 2.54 | 1.23 |


SP và PPO-BC dùng cùng HProxy theo verification manifests, 600 episode/layout (3 training seeds × 2 vị trí × 100). BC có 200 episode/layout từ một model (seed 0). Tính mean mỗi seed sau khi gộp hai vị trí; SD mẫu giữa seed dùng n−1 và SE = SD/√3. SD/SE pooled episode là thống kê mô tả riêng, không dùng thay cho bất định giữa training seeds. BC không có SD/SE giữa các training seed; SE trong cột BC là episode-level, không so sánh trực tiếp với seed SE của PPO. Trong hình BC không có seed error bar; không ngụ ý độ bất định bằng 0.

Tất cả 7.500 episode PPO gốc đã kiểm tra unique keys, số lượng, horizon 400 và sparse reward = 20 × soups. Mean và SD theo layout/vị trí đã công bố khớp khi tính lại; PPO-BC combined summary cũng khớp. BC chỉ có summary trong repo: pooled mean/SD/SEM từ hai vị trí khớp; mean soups suy ra reward/20 và length từ protocol, chưa xác minh raw records. Không trộn symmetric SP/PPO với HProxy. [Reward chart](evaluation_reward_comparison.png) · [Soups chart](delivered_soups_comparison.png).

## 2. Xu hướng quan sát

- PPO-BC có mean reward cao hơn SP ở Cramped Room, Coordination Ring, Forced Coordination và Counter Circuit; SP cao hơn ở Asymmetric Advantages. PPO-BC cao hơn BC ở cả 5 layout theo mean mô tả.
- SP cao nhất ở Asymmetric Advantages (115.93), thấp nhất ở Counter Circuit (11.47). PPO-BC cao nhất ở Cramped Room (121.77), thấp nhất ở Forced Coordination (24.80). BC cao nhất ở Cramped Room (77.70), thấp nhất ở Forced Coordination (12.20).
- Forced Coordination PPO-BC có chênh lệch lớn theo vị trí (46.8 và 2.8). Counter Circuit SP giữ seed 2 trong kết quả chính, kể cả learning failure. Seed 3 bổ sung không thay seed chính.
- Soups và reward cho cùng thứ tự do reward là 20 × soups. Không diễn giải thành hai bằng chứng độc lập. Không kết luận statistical significance hoặc nguyên nhân (Task 4). HProxy selection fallback ở cả 5 layout; kết quả mô tả cohort hiện tại, không đại diện trực tiếp người thật.

## 3. Training metrics và learning curves

- [Self-play](../self_play/): 264 milestone rows, 15 seeds/layout runs, 88 aggregate x-points có đủ 3 seeds; 417 iterations cuối mỗi run. Các notebook gốc đã chứa curve full-resolution theo layout. CSV đầy đủ 6255 dòng không có trong current repo; ZIP gốc trong Library không được cấp quyền đọc bytes. Log trong outdated_repo thuộc profile 2M khác, không dùng. Các ô shaped reward thiếu được để trống, không nội suy. Hình mới là milestone-only, đường nối chỉ để dễ đọc.
- [PPO-BC](../ppo_bc/): 6255 training rows, 2085 aggregate x-points. Đủ 417 iterations mỗi seed, timestep 12000 × iteration; không mất dòng. Tất cả logged ppo_updated và bc_frozen = True (chỉ là logged flags). Curves sparse team reward raw, không smoothing, mean ± sample SD trên 3 seeds. Shaped total reward lưu riêng, không đánh đồng với sparse reward.
- [BC](../bc/): 540 epochs (100/120/120/90/110), loss, validation loss, accuracy, validation accuracy và LR. BC là supervised model nên không có RL training timesteps/reward; curve dùng epoch/loss, không ghép vào PPO reward curve.

Hai biểu đồ PPO dùng cùng y-axis range cho mỗi layout, nhưng training partner/curriculum khác nhau nên không dùng training reward để kết luận coordination performance. X-axis 5.004M steps. No new training or evaluation.

## 4. Trạng thái

Task 3.2–3.4 đã tổng hợp/biểu diễn từ nguồn hiện có; Task 3.1 còn thiếu raw SP full-iteration CSV, và Task 3.3 BC chưa audit raw episode-level độc lập. Cần archive được cấp quyền hoặc commit log đầy đủ để chốt các mục đó. Các kết quả đã đúng được giữ nguyên, chỉ thêm derived unified summaries và hình tổng hợp.
