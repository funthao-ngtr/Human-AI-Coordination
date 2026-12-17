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

## Final Pilot — hoàn thành 8/8 (16/12/2026)

[Notebook pilot](final_pilot.ipynb) · [Protocol](results/protocol.json) · [Summary](results/summary.csv) · [Learning curves](results/learning_curve.csv) · [Outcome audit](results/outcome_audit.csv) · [Native reward gate](results/native_reward_gate.json) · [Archive provenance](results/archive_provenance.json).

H1N repeat 2, 664-d, 3600 ticks horizon, 2M native ticks/layout, seed 0, independent policy per L1–L8; 50 episodes/mode independent report. Stochastic success: L1 100%, L2 96%, L3 100%, L4 0%, L5 14%, L6 0%, L7 0%, L8 100%. Greedy: L1/L2/L3/L8 100%; others 0%. Selected checkpoints at 1.5M L4 and 1M L5, 2M others. No curriculum. 16M ticks total. 4/8 reached >=96%; not generalization of one policy.

**Design lock**: [H1N shared config](../../../configs/method_transfer/h1n_locked.json). The original reward_candidate.json remains historical. Common recipe chosen for integration/verification, not a claim of full validation. Source under source/ matches the completed archive. Original archive/model binaries remain external.

**Verification completed (17/12/2026):** [native parity + human conversion + representative H1N replication](results/verification/README.md). Keep common H1N; L5 weak and L8 variable. Next: train actual BC/HProxy and integrated PPO pilots. 

**Gate references:** [Task 5.2 interface](../../../docs/method_transfer/task_5_2_environment_interface.md), [Task 5.3 reward design](../../../docs/method_transfer/task_5_3_reward_design.md), [combined verification notebook](verify_and_replicate.ipynb) — native wrapper parity, Human Dataset conversion and independent H1N seeds 1/2. No official training claimed.

