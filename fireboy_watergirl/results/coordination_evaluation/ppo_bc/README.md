# Đánh giá phối hợp của PPO-BC

PPO-BC hoàn thành **851/4.800 lượt (17,73%)** khi ghép với HProxy và **836/4.800 lượt (17,42%)** khi ghép với BC đã dùng trong huấn luyện. Chênh lệch trung bình là +0,31 điểm phần trăm.

[So sánh với Self-play](../comparison/) · [Kết cục từng level](outcomes.csv) · [Notebook Kaggle](../../../coordination_evaluation/FWG_PPOBC_Evaluation_Kaggle.ipynb) · [Protocol](../../../coordination_evaluation/evaluation_protocol.md)

## Tỷ lệ hoàn thành

Hai cột đầu so sánh đối tác. Năm cột cuối phân tích riêng cặp PPO-BC + HProxy, theo vai của PPO và theo seed huấn luyện. Mỗi level có 600 lượt cho từng đối tác, gồm 3 seed × 2 vai × 100 lượt.

| Level | Với BC | Với HProxy | PPO là Fireboy | PPO là Watergirl | Seed 0 | Seed 1 | Seed 2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| L01 | 6,17% | 3,50% | 6,33% | 0,67% | 1,00% | 4,50% | 5,00% |
| L02 | 3,17% | 6,67% | 4,00% | 9,33% | 6,00% | 5,50% | 8,50% |
| L03 | 96,00% | 97,50% | 99,00% | 96,00% | 98,00% | 98,00% | 96,50% |
| L04 | 3,83% | 1,67% | 1,00% | 2,33% | 0,00% | 5,00% | 0,00% |
| L05 | 30,17% | 32,50% | 33,00% | 32,00% | 0,00% | 97,50% | 0,00% |
| L06 | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% |
| L07 | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% |
| L08 | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% | 0,00% |

- L03 đạt từ 96,5% đến 98% với HProxy ở cả ba seed. L05 đạt 32,5% trung bình nhưng cả 195 lượt thắng đều thuộc seed 1.
- L04 có 10 lượt thắng với HProxy và 23 lượt thắng với BC. Tất cả đều thuộc seed 1.
- Với HProxy, L06, L07 và L08 lần lượt hết giờ 518, 598 và 600 lần trên 600 lượt. Không có lượt thắng ở ba level này.

| Đối tác | Lượt | Thành công | Chết | Hết giờ |
|---|---:|---:|---:|---:|
| BC | 4.800 | 836 | 1.736 | 2.228 |
| HProxy | 4.800 | 851 | 1.791 | 2.158 |

## Dữ liệu và tái lập

Notebook dùng [24 checkpoint cuối BC100](../../formal_training/ppo_bc/evaluation_inputs.csv), 8 BC và 8 HProxy tại [97fea54](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/97fea543ca88db4fe8b75eb1a3718ac4b423622c/fireboy_watergirl). Mỗi lượt đặt lại bộ sinh số theo seed 810000–810099, lấy mẫu stochastic, lặp hành động 2 tick và giới hạn 3.600 tick. [Phép đo với BC cuối train](../../formal_training/ppo_bc/) dùng dãy seed khác nên tỷ lệ hoàn thành là 17,81%.

| Tệp | Nội dung |
|---|---|
| [cells.csv](cells.csv) · [by_seed.csv](by_seed.csv) · [by_role.csv](by_role.csv) | 96 tổ hợp và các bảng theo seed, vai |
| [by_level.csv](by_level.csv) · [macro.csv](macro.csv) | Kết quả theo level và trung bình đều 8 level |
| [episodes.jsonl.gz](episodes.jsonl.gz) | 9.600 bản ghi, gồm seed, vai, kết cục, thời gian, phần thưởng, tương tác và SHA-256 trajectory |
| [manifest.json](manifest.json) · [validation.json](validation.json) · [source_complete.json](source_complete.json) | Cấu hình, định danh checkpoint, kiểm tra dữ liệu và bản sao COMPLETE.json của ZIP gốc |

Giá trị `_rate` nằm trong [0, 1]. Chỉ số `success_ticks` chỉ tính trên lượt thắng. Ô trống biểu thị thiếu quan sát hợp lệ. Tệp log sau khi giải nén khớp SHA-256 của `episodes.jsonl`. Các đường dẫn `trace` nằm trong `FWG_PPOBC_9600_full.zip` lưu ngoài Git. Bảng CSV trên Git dùng xuống dòng LF.
