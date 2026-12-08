# Đối chiếu paper và implementation thực tế — PPO Self-play

**Task 6.1–6.2 | Phiên bản preliminary cập nhật 06/12/2026 — 3/5 layouts**

Phạm vi: PPO Self-play của đồ án DS201 trên Overcooked. Không đánh giá BC Human Model/PPO-BC. Phân biệt paper 2019, source upstream được ghim và cấu hình nhóm; source upstream không mặc nhiên là bản code nguyên gốc năm 2019.

## 1. Nguồn đối chiếu

- [Carroll et al. (2019), Appendix B, Table 2 và Figure 8, trang in 13–14](https://arxiv.org/pdf/1910.05789).
- Upstream commit `739950a079cdaed5a44fcc662efc40244c205d06`: [model](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/ppo_rllib.py), [Sacred config và launcher](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/ppo_rllib_client.py), [multi-agent environment và RLlib trainer](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/rllib/rllib.py).
- Project commit huấn luyện `fa535c1eea1df7299c7390e6d8681047c96f7f42`: [model config](../../configs/self_play/model_config.yaml), [training config](../../configs/self_play/training_config.yaml), [session runner](../../scripts/self_play/train_selfplay_session.py).
- [Model verification](../../results/self_play/model_verification_summary.json), [Cramped Room manifest](../../results/self_play/cramped_room/experiment_manifest.csv), [resolved config seed 0](../../results/self_play/cramped_room/checkpoints/self_play/cramped_room/seed_0/resolved_config.json), [training report](../../results/self_play/cramped_room/training_report.md).

## 2. Kiến trúc và thuật toán

| Thành phần | Paper | Implementation thực tế | Nhận xét |
|---|---|---|---|
| PPO Self-play | PPO học thông qua phối hợp với chính policy | Upstream PPOTrainer; hai agent ánh xạ vào một policy ppo duy nhất; policies_to_train={ppo} | Giữ nguyên nguyên lý; không có Human Model trong training |
| State encoding | 20 spatial masks | Lossless state encoding upstream; 26 channels trong model verification | Khác encoding; giữ tương thích checkpoint |
| CNN | 3 convolution, 25 filters/layer, kernels 5×5, 3×3, 3×3 | Cùng số lớp, filters, kernel | Khớp mô tả |
| Fully connected | 3 lớp, width 32 | 3 lớp, width 64, LeakyReLU | Khác chiều rộng; activation/padding chính xác của paper chưa xác minh |
| Output | Policy CNN | 6 logits, một scalar value; shared trunk, hai linear heads | Output kiểm tra runtime; không suy diễn mọi chi tiết đều giống paper |
| Recurrence | CNN/FC | use_lstm=false, D2RL=false | Không thêm LSTM/D2RL |
| PPO update | PPO clipping, GAE, entropy và value loss | RLlib PPOTrainer.train(), clip 0.05, gamma 0.99, lambda 0.98, entropy 0.1, vf coeff 0.5 | Khớp các thông số công bố; KL initial 0.2 là upstream default, không chứng minh loss giống bitwise |
| Reward shaping | Event shaping giảm tuyến tính | use_phi=false, event dense reward, factor ban đầu 1; anneal theo cumulative steps | Khớp cơ chế; trọng số upstream pot/dish/soup=3/3/5, chưa chứng minh khớp từng trọng số paper |
| Gameplay | Overcooked 2019 | old_dynamics=true: tự nấu khi đủ 3 nguyên liệu, recipe 3 items | Tăng tương thích gameplay cũ; chưa chứng minh simulator tương đương tuyệt đối |

Luồng thực thi: lossless encoding → shared CNN/FC → action logits và value → hai hành động đồng thời → OvercookedMultiAgent → rollout → RLlib PPO update. Runner tự viết thay orchestration của Sacred và callback annealing, không tự viết lại PPO loss/optimizer. Không tuyên bố đây là implementation độc lập từ đầu.

## 3. Thiết lập huấn luyện

| Thông số | Paper | Upstream | Formal |
|---|---|---|---|
| LR theo CR/AA/Ring/FC/CC | .001/.001/.0006/.0008/.0008 | .00005 | Theo paper |
| VF coefficient | .5 | .0001 | .5 |
| Entropy | .1 | .2→.1 | .1 |
| Shaping horizon | 2.5M/2.5M/3.5M/2.5M/2.5M | infinity | 600k |
| Batch size | 12000 (6×2000, suy ra) | 12000 | 4800 |
| Minibatch size | 2000 | 2000 | 800 |
| SGD passes | 8 | 8 | 8 |
| Parallelism | 30 environments | 30 workers | 2 workers |
| Seeds | 5 | 1 mặc định | 3 (0,1,2) |
| Steps/run | Figure 8 khoảng 6–10M | 5.04M danh nghĩa | 2,001,600 |
| Horizon/fragment | Không ghi riêng trong Table 2 | 400/400 | 400/400 |
| Checkpoints | Không nêu chu kỳ | 25 iterations | 5 iterations + cuối run/pause |

Bảng chi tiết: [hyperparameter_comparison.csv](hyperparameter_comparison.csv). Paper dùng số environment song song, còn RLlib cấu hình số rollout workers; không đồng nhất hai đại lượng. Batch nhỏ, ít workers/seeds và budget ngắn là các điều chỉnh do tài nguyên Kaggle. Shaping horizon 600k được chọn trong pilot A, không phải thông số paper. Giữ nguyên tỷ lệ batch/minibatch=6 danh nghĩa, không khẳng định trajectory hoặc số gradient update thực tế giống paper.

## 4. Rollout, policy update, checkpoint

- Runner tạo trainer với cấu hình upstream đã override, kiểm tra tập policy đúng {ppo}, gọi train từng iteration. Batch danh nghĩa 4800 environment steps; mỗi run 417 iteration.
- Mỗi agent nhận sparse team reward cộng event shaping riêng. Callback cập nhật factor dựa trên timesteps_total; resume áp lại factor từ trạng thái đã commit.
- Lưu checkpoint mỗi 5 iterations và khi hoàn tất hoặc tạm dừng; kiểm tra algorithm_state.pkl trước khi cập nhật session_state.json. Ghi metrics theo segment, loại bản ghi chưa commit và trùng iteration khi xuất CSV.
- Resume đã được kiểm tra bằng archive/restore trong cùng session và process mới ở Task 4; chưa chứng minh RNG/rollout bitwise hoặc khôi phục qua reset Kaggle thật.
- Cramped Room, Asymmetric Advantages và Coordination Ring có 9 run hoàn tất; Forced Coordination và Counter Circuit còn chờ kết quả. Model verification cũ có 5 PASS nhưng mục Counter Circuit mang ID counter_circuit, không đủ chứng minh formal ID counter_circuit_o_1order đã chạy với recipe mới.

## 4.1. Xác minh cấu hình thực tế sau 9 runs

Đối chiếu toàn bộ 9 resolved_config.json tại commit kết quả `9dc32d2558188b3a4eae44ed12c57246c970aa1d`: mọi trường chung giống nhau khi loại layout, seed và LR; LR lần lượt 0.001, 0.001, 0.0006 đúng cấu hình từng layout. Hai commit nguồn và hash diff rỗng nhất quán; đây là bằng chứng về tracked source, không phải kiểm chứng mọi dependency hoặc trạng thái runtime.

| Layout | Seeds | LR | Shaping horizon | Workers | Batch/minibatch | Steps/seed | Bằng chứng |
|---|---|---:|---:|---:|---|---:|---|
| Cramped Room | 0,1,2 | 0.001 | 600000 | 2 | 4800/800 | 2001600 | [Kết quả](../../results/self_play/cramped_room/) |
| Asymmetric Advantages | 0,1,2 | 0.001 | 600000 | 2 | 4800/800 | 2001600 | [Kết quả](../../results/self_play/asymmetric_advantages/) |
| Coordination Ring | 0,1,2 | 0.0006 | 600000 | 2 | 4800/800 | 2001600 | [Kết quả](../../results/self_play/coordination_ring/) |
| Forced Coordination | Dự kiến 0,1,2 | 0.0008 | 600000 | 2 | 4800/800 | 2001600 | Chưa xác nhận |
| Counter Circuit | Dự kiến 0,1,2 | 0.0008 | 600000 | 2 | 4800/800 | 2001600 | Chưa xác nhận |

Ba layout đã hoàn thành có 417 iterations/seed, mỗi iteration tăng đúng 4800 environment steps. Không thay đổi recipe formal. Chênh lệch shaping horizon so với paper đặc biệt lớn ở Coordination Ring (600k/3.5M ≈ 17.1%; CR và AA 600k/2.5M = 24%). Đây là giới hạn và giả thuyết cần kiểm tra, không phải kết luận nhân quả.

## 5. Quy ước reward và so sánh paper

Trong rllib.py, reward agent i = sparse team reward + factor × dense reward của i. Vì cả hai agent cùng nhận sparse reward, tổng hai reward có thể gấp đôi team reward khi factor=0. CSV phân biệt episode_reward_mean và sparse_reward_mean; quan sát Cramped Room cho thấy tỷ lệ 2 ở các mốc cuối; không áp dụng đồng nhất ngay sau mốc 600k. Không so sánh trực tiếp total reward với paper nếu chưa xác minh định nghĩa, đơn vị, horizon, smoothing và chế độ evaluation tương ứng. Paper báo standard error, notebook hiện xuất sample SD; muốn báo SEM tính SD/sqrt(n) tại từng mốc đủ dữ liệu. Không thay SD bằng SEM một cách âm thầm.

## 6. Kết luận

Tái hiện nguyên lý PPO Self-play và nhiều thông số công bố, nhưng kiến trúc/encoder, quy mô huấn luyện, shaping horizon, runtime framework và thống kê có khác biệt. Đây là bản tái hiện điều chỉnh theo tài nguyên, không phải exact replication. Đã có bằng chứng thực thi 9/15 runs, nhưng chất lượng học khác nhau giữa layouts (xem reproduction_report.md). Chưa kết luận mức tương đồng performance trên 5 layouts hoặc với human partners. Phần BC/PPO-BC do người phụ trách tương ứng bổ sung.


## Paper-faithful resource-adjusted profile

See [paper_faithful_report.md](paper_faithful_report.md) for the new candidate profile, source references, deviations, commands and pending verification. The historical formal and recovery results are not relabeled or discarded. This profile is not yet validated by a GPU run.
