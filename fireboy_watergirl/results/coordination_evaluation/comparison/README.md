# PPO-BC và PPO Self-play khi phối hợp với HProxy

Khi ghép với cùng HProxy theo level, **PPO-BC thắng 851/4.800 lượt (17,73%) và Self-play thắng 450/4.800 lượt (9,38%)**. PPO-BC cao hơn 8,35 điểm phần trăm trên trung bình tám level, cao hơn ở bốn level, thấp hơn ở hai level và hòa ở hai level.

[Bảng so sánh](comparison.csv) · [Chênh lệch theo seed](paired.csv) · [Kết quả PPO-BC](../ppo_bc/) · [Kết quả Self-play](../self_play/) · [Notebook Kaggle](../../../coordination_evaluation/FWG_PPOBC_Evaluation_Kaggle.ipynb)

![Tỷ lệ hoàn thành của PPO Self-play và PPO-BC với cùng HProxy](success_by_partner.png)

## Tỷ lệ hoàn thành theo level

Δ là PPO-BC trừ SP khi cùng chơi với HProxy, tính bằng điểm phần trăm trước khi làm tròn. Ba cột cuối cho biết kết quả với các cặp đối tác tham chiếu.

| Level | SP + HProxy | PPO-BC + HProxy | Δ | SP + SP | PPO-BC + BC | HProxy + HProxy |
|---|---:|---:|---:|---:|---:|---:|
| L01 | 3,17% | 3,50% | +0,33 | 100,00% | 6,17% | 1,00% |
| L02 | 5,17% | 6,67% | +1,50 | 100,00% | 3,17% | 1,00% |
| L03 | 50,50% | 97,50% | +47,00 | 66,67% | 96,00% | 97,00% |
| L04 | 3,33% | 1,67% | -1,67 | 33,33% | 3,83% | 1,00% |
| L05 | 11,83% | 32,50% | +20,67 | 26,67% | 30,17% | 92,00% |
| L06 | 0,00% | 0,00% | 0,00 | 0,00% | 0,00% | 0,00% |
| L07 | 0,00% | 0,00% | 0,00 | 0,00% | 0,00% | 0,00% |
| L08 | 1,00% | 0,00% | -1,00 | 100,00% | 0,00% | 34,00% |
| **Trung bình** | 9,38% | 17,73% | +8,35 | 53,33% | 17,42% | 28,25% |

L03 và L05 đóng góp lần lượt 282 và 124 lượt thắng tăng thêm với HProxy. Trên sáu level còn lại, PPO-BC thắng ít hơn SP tổng cộng 5 lượt. Ở L05, lợi thế tập trung ở seed 1. Trên L06 và L07, cả năm cặp đều đạt 0%. Với ba seed huấn luyện mỗi level, các số liệu mô tả kết quả trên bộ level và mô hình đối tác đã chọn. Chưa có phép đo với người chơi thật trong bộ này.

## Cách tổng hợp

[Protocol chung](../../../coordination_evaluation/evaluation_protocol.md) ghép cùng level, seed huấn luyện, vai PPO và seed đánh giá. Mỗi cặp có PPO và một mô hình người chơi dùng cả hai vai (4.800 lượt mỗi cặp). SP + SP dùng cùng checkpoint cho hai nhân vật (2.400 lượt). HProxy + HProxy chỉ chạy một lần cho mỗi level và seed đánh giá (800 lượt).

Bảng gộp dùng 9.600 lượt từ [log PPO-BC](../ppo_bc/episodes.jsonl.gz) và 8.000 lượt từ [log Self-play và HProxy](../self_play/episodes.jsonl.gz). Hai đợt dùng chung HProxy, seed 810000–810099 và cách tính chỉ số. Mỗi phương pháp lấy trung bình đều hai vai khi có đổi vai, sau đó ba seed huấn luyện và cuối cùng tám level. Mỗi lượt chỉ được tính một lần.

| Tệp | Nội dung |
|---|---|
| [cells.csv](cells.csv) · [by_seed.csv](by_seed.csv) · [by_role.csv](by_role.csv) | 176 tổ hợp, mỗi tổ hợp 100 lượt, và các bảng chi tiết theo seed, vai |
| [by_level.csv](by_level.csv) · [macro.csv](macro.csv) | Tỷ lệ, thời gian và chỉ số phối hợp của năm cặp |
| [paired.csv](paired.csv) · [contrast.csv](contrast.csv) | 24 chênh lệch ghép cặp, trung bình và độ lệch chuẩn mẫu giữa ba seed theo level |
| [role_gap.csv](role_gap.csv) | Chênh lệch tỷ lệ thắng khi PPO điều khiển Fireboy trừ Watergirl |
| [comparison_sources.json](comparison_sources.json) | SHA-256 các tệp trong ZIP gốc. Các tệp `sp_*` lấy từ thư mục [self_play](../self_play/) và CSV trên Git dùng xuống dòng LF. |

Các cột `_pct` dùng phần trăm, `_pp` dùng điểm phần trăm và `_rate` là tỷ lệ từ 0 đến 1.
