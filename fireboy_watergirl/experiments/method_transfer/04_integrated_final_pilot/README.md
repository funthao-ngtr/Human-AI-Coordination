# 04 — Integrated final pilot

**Câu hỏi:** cấu hình chung có đồng thời học navigation/vượt hazard và phối hợp không?

## Ablation ở Level 1 (2M native ticks, seed 0)
| Run | Reward | Repeat | Stochastic success | Greedy success |
|---|---|---:|---:|---:|
| A | H1 | 2 | 0/10 (screening từ run H1 trước đó) | — |
| B | H1 | 4 | 0/50 | 0/50 |
| C | H1N | 2 | 50/50 | 50/50 |
| D | H1N | 4 | 38/50 | 0/50 |

A không có independent 50-episode report cùng budget; runtime/library version của archive H1 trước cũng khác. Không coi đây là factorial ablation đồng nhất nhiều seed. H1N thêm signed navigation delta .002 vào H1; không khẳng định toàn bộ shaping policy-invariant. C là cấu hình triển vọng để kiểm tra multi-layout, không phải reward đã freeze.

[Metrics](ablation_metrics.csv) (tách screening, independent selected và independent last) · [Records](ablation_records.json) (reward breakdown, outcome returns và native gate) · [Ablation notebook](navigation_ablation.ipynb). Notebook lịch sử chỉ sửa hai biến tên output SCREEN_N/CHECKPOINT_INTERVAL bị thiếu; embedded source giữ nguyên.

## Final Pilot — hiện đang chạy
[**final_pilot.ipynb**](final_pilot.ipynb) là notebook duy nhất được gọi là Final Pilot. [Candidate config](reward_candidate.json) và [source](source/) cho review/reproducibility. Một cấu hình H1N repeat 2 cho 8 independent SP models (L1–L8), seed 0, 2M native ticks/layout, observation 664, horizon 3600, không curriculum/warm start; 10 screening episodes mỗi 500k ticks, independent report 50 greedy + 50 stochastic. Level 9/10 không huấn luyện.

**Kaggle:** CPU, Internet ON, Run All. Attach output của chính notebook để resume các layout đã hoàn thành; incomplete layout restart. ZIP sau mỗi layout. Chưa có kết quả Final Pilot tại thời điểm commit, không dùng các file H1 cũ làm kết quả H1N.

Trước khi cố định reward: xem success/death/timeout, learning curve, milestone, dạng hành vi từ trajectories, positive-return failures (không tự động coi là reward hacking), sau đó xác minh nhiều seed. Reward/observation/action compatibility phải được giữ tương đương giữa PPO Self-play và PPO-BC. Không tuyên bố official training completed.
