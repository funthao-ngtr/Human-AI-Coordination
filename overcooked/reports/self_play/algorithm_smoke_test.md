# PPO Self-play — Algorithm Smoke Test and Implementation Verification

## 1. Tổng quan

**Ngày kiểm thử:** 03/12/2026 (theo thời điểm được ghi trong đường dẫn kết quả).

**Mục tiêu:** xác minh implementation PPO Self-play trên Overcooked có thể khởi chạy, thu thập trajectory, cập nhật policy, lưu và khôi phục checkpoint trước khi huấn luyện chính thức.

**Phạm vi:** Task 1.1, 1.2 và phần PPO Self-play của Task 1.5. PPO-BC, BC Human Model và xử lý dữ liệu Human-Human không thuộc phạm vi báo cáo này.

## 2. Implementation

Repository: [Human-AI-Coordination](https://github.com/funthao-ngtr/Human-AI-Coordination), thư mục `overcooked/`.

| Thành phần | Vai trò |
|---|---|
| `scripts/ppo_selfplay.py` | Launcher gọi implementation PPO gốc, hỗ trợ chế độ smoke/train. |
| `scripts/run_ppo_smoke.py` | Script smoke test ở phase trước. |
| `scripts/verify_ppo_selfplay_update.py` | Kiểm tra shared policy, PPO update, checkpoint save/restore. |
| `src/human_aware_rl/ppo/ppo_rllib_client.py` (upstream) | Entry point của implementation PPO gốc. |
| `src/human_aware_rl/rllib/rllib.py` (upstream) | Các thành phần RLlib, trainer và callback được launcher sử dụng. |

Launcher tái sử dụng implementation gốc thay vì viết lại PPO. Compatibility patch cho Ray RLlib 2.2.0 chấp nhận tham số callback `trainer` hoặc `algorithm`, đồng thời duy trì lời gọi annealing reward shaping và BC factor như trong callback được tái sử dụng. Không có bằng chứng từ lần kiểm thử này cho thấy PPO loss được thay thế bằng một thuật toán khác. Việc đối chiếu toàn bộ hyperparameters, reward, kiến trúc policy và phiên bản upstream với paper vẫn cần hoàn thiện trước khi tuyên bố reproduction đầy đủ.

## 3. Thiết lập kiểm thử

- Nền tảng: Kaggle; virtual environment Python 3.10 tại `overcooked_ai/.venv_overcooked_ppo`.
- Layout: `cramped_room`; seed: 0.
- Launcher smoke mode: 2 iterations, 2 workers, 1 GPU được cấu hình, train batch size 800, minibatch size 800, save frequency 1.
- Verification: khôi phục checkpoint `checkpoint_000002`, cấu hình 0 remote workers và 0 GPU trong script để kiểm tra bằng local worker/CPU, chạy thêm một iteration, lưu checkpoint mới và khôi phục lại.
- Phiên bản dependencies và commit thực tế của lần chạy cần được lưu bằng `requirements_freeze.txt` và `source_info.json`. Không suy diễn các phiên bản hiện tại từ môi trường phase trước.

## 4. Kết quả launcher smoke test

| Chỉ số | Kết quả |
|---|---:|
| Iterations | 2 |
| Timesteps sau smoke test | 1.600 (suy ra từ cấu hình và lần verification tiếp theo) |
| Average sparse reward | 0.0 |
| Average total reward | 27.4383 (xấp xỉ) |
| Exit code | 0 |
| Trạng thái | PASS |

Kết quả reward của smoke test được ghi nhận trong notebook đã kiểm tra và phù hợp với báo cáo phase trước `SelfPlay_Smoke_Test_Report.md`. Việc sparse reward bằng 0 trong lần chạy ngắn không đủ để kết luận thuật toán hoặc reward bị lỗi.

## 5. Kết quả implementation verification

### 5.1. Shared policy

```text
Policy IDs: ['ppo']
Agent-to-policy mapping: {'ppo_0': 'ppo', 'ppo_1': 'ppo'}
```

Hai agent được ánh xạ vào cùng policy `ppo` theo cấu hình trainer đã khôi phục. Kiểm tra shared policy: **PASS**.

### 5.2. PPO policy update

| Chỉ số | Kết quả |
|---|---:|
| Changed tensors | 16/16 |
| Total absolute weight delta | 13.722092 |
| Training iteration | 3 |
| Timesteps total | 2.400 |
| Episode reward mean | 17.543420979515737 |

Script so sánh toàn bộ tensors trả về bởi `get_weights()` trước và sau một lần `trainer.train()`. Cả 16 tensors đều thay đổi. Kết quả xác nhận trainer có thực hiện cập nhật weights; không phải kiểm chứng độc lập tính đúng đắn toán học của PPO loss hoặc chất lượng policy.

### 5.3. Checkpoint save và restore

```text
Saved verification checkpoint: /kaggle/working/ppo_selfplay_verification/checkpoint_000003
RESTORE PASS: restored PPO weights exactly match saved weights
OVERALL PASS: shared policy, PPO update, checkpoint save and restore
```

Checkpoint mới được lưu và khôi phục bằng trainer được xây dựng lại. Các policy tensors sau restore khớp chính xác với tensors trước restore theo phép so sánh của script. Tiến trình kết thúc với `returncode=0`.

### 5.4. Tổng hợp

| Hạng mục | Trạng thái |
|---|---|
| Khởi tạo trainer và launcher | PASS |
| Tương tác môi trường và rollout | PASS |
| Shared policy | PASS |
| Cập nhật weights | PASS |
| Lưu checkpoint | PASS |
| Khôi phục checkpoint | PASS |
| Ghi nhận training metrics | PASS |
| Đánh giá hiệu năng sau full training | Chưa thực hiện |
| Đối chiếu đầy đủ với paper | Chưa hoàn tất |

## 6. Warnings và giới hạn

Log ghi nhận các cảnh báo Gym unmaintained, `jax.xla_computation`, `pkg_resources`, `declare_namespace` và `np.bool` deprecated. Các cảnh báo này không làm gián đoạn lần kiểm thử; không tự ý nâng cấp dependencies trong môi trường đã kiểm tra. Cần cố định phiên bản để bảo đảm khả năng tái lập.

Tên thư mục thí nghiệm có chuỗi `nw=30` dù cấu hình smoke của launcher đặt 2 workers. Tên thư mục không đủ để xác nhận số workers thực tế; cần đối chiếu cấu hình đã lưu trước khi báo cáo cấu hình runtime như một kết quả đã xác minh độc lập.

Smoke test chỉ thực hiện trên một layout, một seed, với số iteration nhỏ. Reward của lần verification không nên so sánh trực tiếp với average sparse reward hoặc average total reward của smoke test vì tên và cách tổng hợp metrics có thể khác nhau. Chưa đánh giá learning curve, nhiều seeds, khả năng phối hợp với người chơi hoặc hiệu năng so với paper. Không kiểm thử PPO-BC trong báo cáo này.

## 7. Artifacts cần lưu

```text
overcooked/
├── scripts/
│   ├── ppo_selfplay.py
│   └── verify_ppo_selfplay_update.py
├── notebooks/
│   └── ppo-selfplay-training.ipynb
├── reports/
│   └── algorithm_smoke_test.md
└── results/
    └── PPO_SelfPlay_Implementation_Results/
        ├── launcher_smoke_test/
        ├── implementation_verification/
        ├── scripts/
        ├── verification_summary.json
        ├── requirements_freeze.txt
        └── source_info.json
```

Đây là cấu trúc lưu trữ đề xuất sau khi export; không khẳng định các artifact mới đã được push. Notebook có outputs là nguồn log trực tiếp của verification. Checkpoint dung lượng lớn nên lưu riêng hoặc bằng Git LFS nếu cần, không bắt buộc đưa toàn bộ binary lên GitHub.

## 8. Kết luận

**PPO Self-play: OVERALL PASS (technical implementation verification).**

Phần kiểm thử kỹ thuật xác nhận launcher, shared policy, rollout, cập nhật weights, checkpoint save/restore và logging hoạt động trong cấu hình thử nghiệm. Sau khi lưu artifact, báo cáo và hoàn thiện phần đối chiếu source với paper, có thể đóng Task 1 trong phạm vi PPO Self-play và chuyển sang phase huấn luyện chính thức. Kết quả này không phải bằng chứng đã tái hiện hiệu năng định lượng của paper.

**Repository layout update:** Current executable scripts are in `scripts/self_play/`. The paths above describe the original verification; compatibility entry points remain at the old locations.
