# Đánh giá phối hợp của PPO Self-play

Trên 8 level, tỷ lệ hoàn thành trung bình của PPO Self-play (SP) giảm từ **53,33%** khi tự chơi xuống **9,38%** khi ghép với HProxy, chênh lệch **−43,96 điểm phần trăm**. HProxy là mô hình học từ dữ liệu người chơi. Kết quả này chưa bao gồm PPO-BC hay thử nghiệm với người thật.

[So sánh theo level](sp_comparison.csv) · [Số lượt thành công, chết và hết giờ](outcomes.csv) · [Notebook Kaggle](../../../coordination_evaluation/FWG_SelfPlay_Evaluation_Kaggle.ipynb) · [Quy trình đánh giá](../../../coordination_evaluation/evaluation_protocol.md)

![Tỷ lệ hoàn thành theo từng cặp đối tác ở tám level](success_by_partner.png)

## So sánh theo đối tác

| Level | SP + SP | SP + HProxy | SP là Fireboy | SP là Watergirl | HProxy + HProxy |
|---|---:|---:|---:|---:|---:|
| L01 | 100% | 3,17% | 5,33% | 1,00% | 1% |
| L02 | 100% | 5,17% | 2,00% | 8,33% | 1% |
| L03 | 66,67% | 50,50% | 66,67% | 34,33% | 97% |
| L04 | 33,33% | 3,33% | 1,67% | 5,00% | 1% |
| L05 | 26,67% | 11,83% | 4,33% | 19,33% | 92% |
| L06 | 0% | 0% | 0% | 0% | 0% |
| L07 | 0% | 0% | 0% | 0% | 0% |
| L08 | 100% | 1,00% | 0% | 2,00% | 34% |
| **Trung bình** | **53,33%** | **9,38%** | **10,00%** | **8,75%** | **28,25%** |

Hai cột theo vai là hai thành phần của SP + HProxy. Với mỗi seed huấn luyện, lấy trung bình đều hai vai của SP, sau đó lấy trung bình ba seed và cuối cùng lấy trung bình tám level. Chênh lệch tính trước khi làm tròn. SD trong bảng so sánh là độ lệch chuẩn mẫu giữa ba seed.

| Cặp | Số lượt | Thành công | Chết | Hết giờ |
|---|---:|---:|---:|---:|
| SP + SP | 2.400 | 1.280 | 202 | 918 |
| SP + HProxy, cả hai vai | 4.800 | 450 | 1.808 | 2.542 |
| HProxy + HProxy | 800 | 226 | 320 | 254 |

## Kết quả cần lưu ý

- **L08** có mức giảm lớn nhất. Khi ghép SP với HProxy, hai nhân vật đã kích hoạt cả hai cần riêng trong 588/600 lượt. Chỉ 10 lượt kích hoạt được cần chung và 6 lượt hoàn thành.
- **L05** có 288/600 lượt ghép chỉ kích hoạt nút trước cửa. Trong 153 lượt khác, cả hai nhân vật từng đến đích nhưng không có mặt ở đích cùng lúc.
- **L01, L02 và L04** có tỷ lệ HProxy tự chơi chỉ 1%. **L06 và L07** không ghi nhận lượt thành công nào với cả ba cặp. Các mức thấp này hạn chế khả năng tách ảnh hưởng của năng lực từng đối tác khỏi khả năng phối hợp.

## Phạm vi và cách tái lập

Đợt chạy `sp_only` dùng 24 checkpoint SP cuối sau 5 triệu tick và 8 HProxy cố định theo level. Mỗi tổ hợp có 100 lượt stochastic với seed 810000–810099. Cặp đồng nhất dùng cùng checkpoint cho cả hai vai. Không ghép chéo các seed SP. HProxy tự chơi một lần cho mỗi level, không nhân ba theo seed SP.

[Notebook](../../../coordination_evaluation/FWG_SelfPlay_Evaluation_Kaggle.ipynb) ghim [phiên bản đánh giá](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/cfc5b691af0fd35fd2941eeab6ab7816f35731eb/fireboy_watergirl/coordination_evaluation) và dựng lại mã nguồn huấn luyện theo SHA-256. Bật Internet trên Kaggle rồi chạy toàn bộ notebook. Mỗi lượt khởi tạo lại bộ sinh số ngẫu nhiên. [Phép đo cuối train](../../formal_training/self_play/) dùng chung một luồng ngẫu nhiên trong cả lô nên cho kết quả SP + SP hơi khác, 53,00%.

## Dữ liệu kiểm chứng

| Tệp | Nội dung |
|---|---|
| [cells.csv](cells.csv) · [by_seed.csv](by_seed.csv) · [by_role.csv](by_role.csv) | 80 tổ hợp đánh giá và thống kê theo seed, vai trò |
| [by_level.csv](by_level.csv) · [macro.csv](macro.csv) | Tỷ lệ thành công, nguyên nhân kết thúc, thời gian và các chỉ số phối hợp |
| [episodes.jsonl.gz](episodes.jsonl.gz) | 8.000 bản ghi nén nguyên vẹn, mỗi dòng ứng với một lượt |
| [manifest.json](manifest.json) | Phiên bản môi trường, cấu hình, seed, vai trò và định danh model |
| [validation.json](validation.json) · [source_complete.json](source_complete.json) | Kết quả đối chiếu khi nhập dữ liệu và bản sao COMPLETE.json từ ZIP gốc |

Các cột kết thúc bằng `_pct` dùng phần trăm, `_pp` dùng điểm phần trăm, `_rate` dùng tỷ lệ từ 0 đến 1. File nén giải nén thành `episodes.jsonl` để kiểm tra theo SHA-256 gốc. Đường dẫn `trace` trong từng bản ghi trỏ vào ZIP đầy đủ lưu ngoài Git. Cần ZIP đó để phát lại diễn biến theo từng tick.
