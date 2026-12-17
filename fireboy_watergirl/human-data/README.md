# Fireboy & Watergirl — Human–Human Dataset

Bộ dữ liệu ghi nhận quá trình hai người chơi phối hợp trong Fireboy & Watergirl, phục vụ huấn luyện Behavioral Cloning (BC) và Human Proxy (HProxy) trong nghiên cứu Human–AI Coordination. Phiên bản tiền xử lý: `fw-hm-prep-v1`, được tái tạo từ `corrected_v2.sqlite3`.

## 1. Tổng quan

| Thông tin | Giá trị |
|---|---:|
| Người chơi | 30 |
| Cặp người chơi | 15 |
| Level | 8 |
| Episode | 372 |
| Episode thành công | 232 |
| Episode kết thúc do chết | 140 |
| Trajectory đơn tác tử | 744 |
| Joint timestep | 345,925 |
| Observation–action sample | 691,850 |
| Observation dimension | 1952 |
| Số action | 6 |

## 2. Phân chia dữ liệu

| Tập | Cặp | Người chơi | Episode | Sample | Success | Death |
|---|---:|---:|---:|---:|---:|---:|
| BC train | 7 | 14 | 161 | 296,950 | 105 | 56 |
| BC validation | 1 | 2 | 28 | 55,362 | 16 | 12 |
| HProxy train | 6 | 12 | 156 | 279,028 | 95 | 61 |
| HProxy validation | 1 | 2 | 27 | 60,510 | 16 | 11 |

BC dùng để học hành vi người chơi và làm đối tác cho PPO-BC. HProxy được huấn luyện từ nhóm người chơi độc lập để phục vụ đánh giá; không dùng HProxy để cập nhật PPO hoặc chọn checkpoint PPO nếu muốn duy trì tính độc lập của đánh giá. Tất cả bốn tập đều bao phủ 8 level. Dữ liệu chia theo cặp, không chia ngẫu nhiên theo timestep; không trùng người chơi giữa các tập. Validation chiếm 15,7% sample BC và 17,8% sample HProxy. Seed 2026 dùng để phá hòa khi lựa chọn split theo tiêu chí cân bằng dữ liệu.

## 3. Observation và action

Mỗi sample là `(o_t^role, a_t^role)`: observation trước hành động tại cùng timestep. Observation ban đầu lấy từ header; các bước sau lấy từ `next_observation` của bước trước. Observation sau hành động cuối không dùng làm input. Mỗi episode dài T bước tạo 2T sample.

| Chỉ số feature (0-based) | Nội dung |
|---|---|
| 0 | Role: Fireboy = 0, Watergirl = 1 |
| 1 | Level / 10 |
| 2 | Step / max_steps |
| 3–4 | Width, height / 2000 |
| 5 | Ground_y / height |
| 6 | Max_steps / 3600 |
| 7 | Done flag |
| 8–31 | Hai player block, mỗi block 12 feature |
| 32–1951 | 128 object × 15 feature, zero padding |

Observation: `float32[1952]`. Action: nhãn `int64` khi tải (lưu `uint8`). Mapping: `0=IDLE`, `1=LEFT`, `2=RIGHT`, `3=JUMP`, `4=LEFT_JUMP`, `5=RIGHT_JUMP`. Một policy chung nhận role qua feature 0. Mặc định không chuẩn hóa thêm vì encoder đã scale feature; nếu bật z-score, dùng thống kê train tương ứng cho cả validation và rollout, giữ nguyên role.

## 4. Cấu trúc và cách sử dụng

Tải [FireWater_Human_Model_Data.zip](./FireWater_Human_Model_Data.zip) và giải nén tại thư mục này. Archive chứa:

```text
FireWater_Human_Model_Data/
├── README.md
├── bc/                 # Manifest BC
├── hproxy/             # Manifest HProxy
├── configs/            # Split và preprocessing config
├── data/
│   ├── episodes/       # Observation, action, reward và metadata
│   └── samples/        # Chỉ mục sample NPZ và thống kê train
├── preprocessing/      # Extraction, EDA, split, Dataset/DataLoader, verification
└── reports/            # Thống kê, kiểm tra và hình minh họa
```

Các file sample NPZ lưu chỉ mục và nhãn, không phải toàn bộ observation; cần giữ cả `data/episodes/` khi huấn luyện. Dùng `preprocessing/dataset.py` để tải dữ liệu. Tham khảo `configs/preprocessing_config.json`, `configs/split_config.json` và README trong archive. Có thể chọn uniform, episode-balanced, participant-balanced hoặc pair-balanced sampling; class weights chỉ tính từ train. Không resample validation. Việc tái chạy extraction cần cơ sở dữ liệu nguồn, không chỉ archive đã xử lý.

## 5. Kiểm tra chất lượng và hạn chế

Báo cáo đi kèm ghi nhận verification PASS, replay parity 372/372 episode và smoke test PyTorch có loss/gradient hữu hạn. Đây là kiểm thử pipeline, không phải kết quả huấn luyện Human Model. Xem [dataset validation report](./dataset_validation_report.md) và báo cáo gốc trong archive. Observation dimension khớp encoder chính thức `environment/observations.py`; quá trình chuyển đổi sang H1N và đánh giá BC/HProxy được ghi trong [báo cáo Human Model](../docs/method_transfer/human_model_validation_report.md).

- Level 6–7 chiếm khoảng 71% timestep; theo giải thích của nhóm, đây là các level khó, cần nhiều thời gian phối hợp. Giữ phân bố tự nhiên của dữ liệu; giải thích độ khó chưa được kiểm chứng độc lập.
- IDLE chiếm khoảng 56% action. Nên báo cáo macro-F1, recall theo action và kết quả theo level bên cạnh accuracy.
- Level 3, 5, 8 chỉ có episode thành công. Mỗi validation set chỉ có một cặp người chơi nên khả năng đại diện còn hạn chế.
- Hai cặp chỉ có một cách gán vai; một cặp chiếm khoảng 17,5% timestep.

README này mô tả dữ liệu đã bàn giao; không thay thế các manifest, config và báo cáo kiểm thử gốc.
