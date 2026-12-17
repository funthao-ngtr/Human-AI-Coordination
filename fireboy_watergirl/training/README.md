# Training và evaluation

Từ thư mục `fireboy_watergirl/`, dùng Python với PyTorch, NumPy, Gymnasium, Pygame và PyYAML. [Cấu hình chung](../configs/formal_training/common.json) dùng 5 triệu physics tick cho mỗi lần train formal. Mỗi level có policy riêng.

### Self-play, level 1, seed 0

```bash
python -m training.train_selfplay --profile formal --level 1 --seed 0
```

Self-play chỉ dùng PPO. Output mặc định ở `runs/formal/self_play/L01/seed_0/`. Thêm `--resume` khi tiếp tục cùng source, cấu hình, đối tác và phiên bản thư viện từ checkpoint mới nhất. Mỗi lần chạy mới cần đường dẫn output riêng.

### Các pipeline còn lại

- [BC](train_bc.py) và [HProxy](train_hproxy.py) dùng dữ liệu [đã chuyển sang H1N](behavior_cloning/convert_h1n_dataset.py). Giữ cấu hình baseline gốc để đọc metadata cũ. [Tiêu chí chọn lại HProxy](../docs/method_transfer/human_event_aware_pilot.md) được áp dụng riêng bằng [script selection](../scripts/formal_training/reselect_hproxy.py).
- [PPO-BC](train_ppo_bc.py) nhận thêm `--bc-checkpoint /path/L01/bc/selected.pt` tương ứng level. [Chạy theo nhóm](../scripts/formal_training/run_matrix.py) hỗ trợ cả hai phương pháp.
- [Đánh giá](../evaluation/evaluate_ppo.py) dùng final checkpoint, HProxy đúng level và cả hai thứ tự vai. [Quy cách lưu kết quả](../results/formal_training/README.md).

[Thiết kế thuật toán](../docs/method_transfer/method_transfer_analysis.md) · [Phạm vi kết quả hiện có](../docs/method_transfer/implementation_transfer_report.md)
