# PPO-BC · Fireboy & Watergirl

**24/24 run BC100 đạt ngân sách 5 triệu tick vật lý.** Khi ghép checkpoint cuối với BC đã dùng trong huấn luyện, hai nhân vật hoàn thành 855/4.800 lượt (17,81%). Có 1.718 lượt chết và 2.227 lượt hết giờ. Giữ cả các seed đạt 0%.

| Level | Seed 0 | Seed 1 | Seed 2 | Trung bình | SD (điểm %) |
|---|---:|---:|---:|---:|---:|
| L01 | 3,5% | 11,5% | 7% | 7,33% | 4,01 |
| L02 | 3% | 2,5% | 6% | 3,83% | 1,89 |
| L03 | 100% | 94% | 95% | 96,33% | 3,21 |
| L04 | 0% | 13% | 0% | 4,33% | 7,51 |
| L05 | 0% | 92% | 0% | 30,67% | 53,12 |
| L06 | 0% | 0% | 0% | 0,00% | 0,00 |
| L07 | 0% | 0% | 0% | 0,00% | 0,00 |
| L08 | 0% | 0% | 0% | 0,00% | 0,00 |

Mỗi seed có 200 lượt stochastic, 100 lượt cho mỗi vai của PPO. Hai vai dùng cùng dãy 100 seed môi trường bắt đầu tại `700000 + 1000 × level`. SD mẫu tính trên ba seed huấn luyện. L03 đạt ít nhất 94% ở cả ba seed. Ở L04, cả 26 lượt thắng đều thuộc seed 1, gồm 8 lượt khi PPO điều khiển Fireboy và 18 lượt khi điều khiển Watergirl. L05 cũng chỉ có seed 1 thắng ở mốc cuối.

## Đường học

![Tỷ lệ hoàn thành khi PPO chơi với BC theo từng seed và level](learning_curves.png)

Mỗi mốc giữa có 20 lượt cho mỗi vai. L01 seed 0 chỉ có phép đo với BC ở mốc cuối. L08 seed 0 đạt 65% ở 1,5 triệu tick và về 0% khi kết thúc. Tất cả các run dùng `final.pt` ở update đầu tiên đạt ngân sách, kể cả khi mốc trước có điểm cao hơn.

BC được đóng băng. Xác suất dùng BC khi bắt đầu episode bằng 0 trong 15% ngân sách đầu, tăng tuyến tính tới 100% ở mốc 75% ngân sách và giữ nguyên tới cuối. Bộ kết quả này chỉ gồm lịch BC100.

## Dữ liệu và nguồn gốc

| Tệp | Nội dung |
|---|---|
| [by_level.csv](by_level.csv) · [final_bc.csv](final_bc.csv) | Kết quả theo level và từng seed. Cột `_pct` dùng %, `success_rate` nằm trong [0, 1]. |
| [final_bc_episodes.csv](final_bc_episodes.csv) | 4.800 lượt cuối với BC, gồm vai PPO, seed môi trường, kết cục, số tick, return và tương tác. |
| [bc_by_role.csv](bc_by_role.csv) | Dữ liệu biểu đồ, tách theo vai ở 231 mốc có phép đo với BC. |
| [training_summary.csv](training_summary.csv) · [learning_curves.csv](learning_curves.csv) | Số mẫu, thời gian tính bằng giây, kết cục train và thống kê theo khoảng 100.000 tick của update ghi nhận episode. Khoảng cuối có thể vượt 5 triệu tick. |
| [screens.csv](screens.csv) | 240 mốc kiểm tra phụ, 10 lượt mỗi mốc. Cả hai nhân vật dùng cùng policy PPO-BC. |
| [evaluation_inputs.csv](evaluation_inputs.csv) | Đường dẫn 24 checkpoint cuối tính từ `runs/`, SHA-256 file, digest trọng số, run ID và số tick. |
| [checkpoint_manifest.csv](checkpoint_manifest.csv) · [source_archives.csv](source_archives.csv) | SHA-256 của 288 checkpoint và 12 ZIP nguồn. L01 seed 0 lấy từ ZIP formal gốc. |
| [run_provenance.json](run_provenance.json) | Cấu hình chung, commit và SHA-256 từng tệp nguồn. |

Cả hai phương pháp dùng [f49d816](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/f49d8165b5a573ac2238a05c74a251b62abaa8f2/fireboy_watergirl). Trong 68 tệp, chỉ `configs/method_transfer/h1n_locked.json` khác cách ghi ba hệ số goal, setup và mechanism. PPO-BC dùng 6.0, 4.0, 5.0 như BC gốc. [PPO Self-play](../self_play/) dùng 6, 4, 5. Giá trị giữ nguyên, SHA-256 khác nhau. Các checkpoint giữ nguyên trọng số, metadata và trạng thái `COMPLETE_REVIEW_REQUIRED`.

## Đánh giá phối hợp

[Gói đầu vào PPO-BC](../../../coordination_evaluation/inputs/ppo_bc/) chứa checkpoint cuối, cấu hình, trạng thái và log cập nhật. ZIP huấn luyện đầy đủ lưu ngoài Git. [Notebook Kaggle](../../../coordination_evaluation/FWG_Evaluation_Kaggle.ipynb) tự tải cả hai phương pháp. Dùng [protocol chung](../../../coordination_evaluation/) để so sánh với cùng HProxy. Bảng trên chỉ đo PPO-BC ghép với BC cuối train.
