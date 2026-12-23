# Đánh giá phối hợp Fireboy & Watergirl

**PPO-BC** · [Kết quả 9.600 lượt](../results/coordination_evaluation/ppo_bc/) · [So sánh hai phương pháp trên 17.600 lượt](../results/coordination_evaluation/comparison/) · [Notebook tái lập](FWG_PPOBC_Evaluation_Kaggle.ipynb). Bật Internet và chọn Run All để chạy 9.600 lượt PPO-BC. Notebook đọc lại 8.000 lượt đã lưu của Self-play và HProxy.

**Riêng PPO Self-play** · [Kết quả 8.000 lượt](../results/coordination_evaluation/self_play/) · [Notebook tái lập](FWG_SelfPlay_Evaluation_Kaggle.ipynb). Notebook riêng cho SP chạy cả ba cặp khi chọn Run All và không cần PPO-BC.

[Notebook Kaggle](FWG_Evaluation_Kaggle.ipynb) · [Protocol](evaluation_protocol.md) · [Chỉ số](evaluation_metrics.md) · [Dữ liệu đầu vào và kết quả](evaluation_schema.md)

## Kiểm tra đầu vào và chạy cả hai phương pháp trên Kaggle

Tải notebook, chọn **Import Notebook**, bật **Internet** rồi **Run All** với `MODE = "check"`. Không cần Add Input cho bước này. Notebook clone nhánh `main`, dựng bản chạy riêng, nạp model bằng PyTorch và xuất `FWG_coordination_check_*.zip` trong Kaggle Output. ZIP chứa biên bản kiểm tra và danh sách file. Bước này không train, không chạy episode và không tạo điểm đánh giá.

| Đầu vào | Số lượng | Vị trí |
|---|---:|---|
| PPO Self-play | 24 | [L01–L08](inputs/), mỗi level 3 seed, giữ cả các seed 0% |
| BC | 8 | Một model đã chọn cho mỗi level |
| HProxy | 8 | Một model đánh giá cố định cho mỗi level |
| PPO-BC | 24 | [L01–L08](inputs/ppo_bc/), 3 seed mỗi level theo [bảng checkpoint cuối](../results/formal_training/ppo_bc/evaluation_inputs.csv) |

Mỗi tệp `inputs/Lxx.tar.xz` chứa ba bộ SP gồm `final.pt`, `config.json`, `status.json`, `logs/updates.jsonl` và hai file `selected.pt` cho BC, HProxy. [SHA256SUMS](inputs/SHA256SUMS) liệt kê 112 file. Tám tệp `inputs/ppo_bc/Lxx.tar.xz` chứa cùng bốn tệp cho mỗi run PPO-BC. [SHA256SUMS của PPO-BC](inputs/ppo_bc/SHA256SUMS) liệt kê 96 file. Các ZIP train đầy đủ, checkpoint trung gian và dữ liệu người chơi thô không nằm trong gói.

## Chạy từ máy cá nhân

Dùng Python 3.12 có PyTorch CPU, Gymnasium, NumPy, pygame và PyYAML. Xem [các phiên bản đã dùng khi kiểm thử](evaluation_validation_report.md). Ví dụ từ thư mục gốc sau khi clone `main` trên Linux hoặc WSL, chọn thư mục đích mới.

```bash
python fireboy_watergirl/coordination_evaluation/prepare.py --dest ../fwg-eval
cd ../fwg-eval
python coordination_evaluation/evaluate.py --profile formal --root runs --check
python coordination_evaluation/evaluate.py --profile formal --plan
```

[prepare.py](prepare.py) chỉ dùng thư viện chuẩn và không tải thêm tệp. Chương trình đối chiếu [danh sách mã nguồn huấn luyện](../results/formal_training/self_play/run_provenance.json) với 68 tệp, gồm 63 tệp chung và [5 bản gốc khác main](source_delta/) tại [f49d816](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/f49d8165b5a573ac2238a05c74a251b62abaa8f2/fireboy_watergirl). Thư mục đích chỉ chứa các tệp nguồn trong danh sách, bộ đánh giá và đầu vào. Nếu hash sai hoặc thư mục đích đã tồn tại, chương trình dừng. Mã train trên main giữ nguyên.

## Chạy đánh giá phối hợp

Trên Kaggle, giữ `PPO_BC_DIR = None` để dùng đủ 64 model trong repo, đổi `MODE` sang `"formal"` rồi chạy lại từ đầu. Trên máy cá nhân, dùng bản chạy đã dựng ở trên. Để chỉ dựng bộ SP và model người như trước, thêm `--sp-only` vào lệnh chuẩn bị.

Bộ nạp xác minh riêng [nguồn PPO-BC](../results/formal_training/ppo_bc/run_provenance.json) vì cách biểu diễn số của ba hệ số H1N khác SP. Xem [đối chiếu hai cấu hình](../results/formal_training/ppo_bc/). Quá trình kiểm tra giữ nguyên checkpoint gốc.

```bash
python coordination_evaluation/evaluate.py --profile formal --root runs --out results/formal_01
python coordination_evaluation/metrics_calculator.py results/formal_01
```

Ma trận mặc định có 176 ô × 100 lượt. Chỉ dùng kết quả khi có `COMPLETE.json` và kiểm tra log thành công. Notebook nén báo cáo và trajectory sau kiểm tra. [Kết quả tự chơi cuối train](../results/formal_training/self_play/) dùng cách khởi tạo RNG khác, nên cần đo lại cặp SP + SP theo protocol chung.
