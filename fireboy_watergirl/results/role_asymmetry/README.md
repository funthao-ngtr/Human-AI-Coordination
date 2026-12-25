# Role asymmetry · Đổi vai ảnh hưởng thế nào đến khả năng phối hợp?

**Hai checkpoint SP thay đổi mạnh theo cách phân vai.** Ở L3 seed 0, đội thắng 100% khi SP làm Fireboy và 3% khi SP làm Watergirl. Ở L5 seed 1, chiều chênh lệch đảo lại, từ 13% lên 55%. Hai kết quả này tập trung ở từng seed. Chưa đủ bằng chứng để kết luận một vai luôn dễ hơn hoặc PPO-BC ít nhạy với vai hơn một cách tổng quát.

[Phân tích từng level](../failure_analysis/self_play_by_level.md) · [48 checkpoint](by_checkpoint.csv) · [16 tổ hợp level và phương pháp](by_level.csv) · [96 nhóm hành vi](behavior_by_role.csv)

## Cách đọc

Ở cột F, PPO điều khiển Fireboy và HProxy điều khiển Watergirl. Ở cột W, hai policy đổi vai. Điểm đo là tỷ lệ thắng **của đội**. Khi đổi vai, cả nhân vật do PPO điều khiển lẫn nhiệm vụ của HProxy đều thay đổi. Vì vậy, chỉ dùng kết quả đội sẽ không xác định được ai gây ra lỗi.

Mỗi ô F/W gồm hai tỷ lệ phần trăm, mỗi tỷ lệ tính trên 300 lượt. Δ = F − W, đơn vị điểm phần trăm. Số dương ứng với đội thắng nhiều hơn khi PPO điều khiển Fireboy. Chênh lệch được tính trước khi làm tròn.

| Level | SP F / W (%) | Δ SP | Δ SP theo seed 0 / 1 / 2 | PPO-BC F / W (%) | Δ PPO-BC | Δ PPO-BC theo seed 0 / 1 / 2 |
|---|---:|---:|---:|---:|---:|---:|
| L1 | 5,33 / 1,00 | +4,33 | +9 / +4 / 0 | 6,33 / 0,67 | +5,67 | +2 / +5 / +10 |
| L2 | 2,00 / 8,33 | −6,33 | −2 / −10 / −7 | 4,00 / 9,33 | −5,33 | −10 / +1 / −7 |
| L3 | 66,67 / 34,33 | **+32,33** | **+97** / 0 / 0 | 99,00 / 96,00 | +3,00 | +2 / +2 / +5 |
| L4 | 1,67 / 5,00 | −3,33 | 0 / −10 / 0 | 1,00 / 2,33 | −1,33 | 0 / −4 / 0 |
| L5 | 4,33 / 19,33 | **−15,00** | 0 / **−42** / −3 | 33,00 / 32,00 | +1,00 | 0 / +3 / 0 |
| L6 | 0 / 0 | 0 | 0 / 0 / 0 | 0 / 0 | 0 | 0 / 0 / 0 |
| L7 | 0 / 0 | 0 | 0 / 0 / 0 | 0 / 0 | 0 | 0 / 0 / 0 |
| L8 | 0 / 2,00 | −2,00 | −2 / −2 / −2 | 0 / 0 | 0 | 0 / 0 / 0 |

## Hai cách phân vai khác nhau ở bước nào?

- **L1 · Vượt hồ.** HProxy làm Fireboy chỉ tới cửa 4/300 lượt khi ghép với mỗi phương pháp. Khi làm Watergirl, HProxy tới cửa 29/300 lượt với SP và 28/300 với PPO-BC.
- **L2 · Sống sót sau khi đến cửa.** SP chết 0/300 lượt ở vai Fireboy và 103/300 ở vai Watergirl. Trong 103 lần đó, 101 lần Watergirl đã chạm cửa trước khi chết. PPO-BC chết 16 và 17 lần theo cùng thứ tự. Dù SP gặp rủi ro khi làm Watergirl, đội này vẫn thắng nhiều hơn. Ở cách ghép đó HProxy tới đích 27 lần, so với 8 lần khi HProxy làm Watergirl. Đây là hai quan sát đồng thời, chưa tách được tác động riêng của từng policy.
- **L3 · Chờ tại cửa.** Cả 97 lượt thua của SP Watergirl seed 0 đều ghi nhận hai nhân vật từng tới cửa nhưng khác thời điểm. Cùng mức chênh lệch 0 ở hai seed còn lại che khuất hai tình huống trái ngược. Seed 1 thua hết, seed 2 thắng hết.
- **L4 · Kích hoạt cần riêng.** Watergirl phải qua dung nham trước cần xanh. Fireboy tới được cần đỏ trước hồ nước. Bảng dưới đếm lượt nhân vật thực sự bật cần của mình. Mỗi cột dùng 300 lượt theo vai của **model ghi trong hàng**.

| Model và đối tác ở L4 | Model làm Fireboy | Model làm Watergirl |
|---|---:|---:|
| SP ghép HProxy | 245/300 (81,67%) | 98/300 (32,67%) |
| PPO-BC ghép HProxy | 247/300 (82,33%) | 58/300 (19,33%) |
| HProxy ghép SP | 286/300 (95,33%) | 11/300 (3,67%) |
| HProxy ghép PPO-BC | 285/300 (95,00%) | 15/300 (5,00%) |

- **L5 · Bàn giao ở cổng.** Khi PPO làm Fireboy rồi Watergirl, số lượt hết giờ đã bật nút trước nhưng thiếu nút sau là 200 và 88 với SP, 37 và 137 với PPO-BC. PPO-BC chỉ lệch 1 điểm phần trăm về tỷ lệ thắng, nhưng hai cách phân vai thường mắc lỗi ở các bước khác nhau. Hai seed 0 và 2 của PPO-BC đều thua tất cả các lượt ở cả hai vai.
- **L6–L7 · Cả đội đều chưa về đích.** Δ bằng 0 vì không có lượt thắng. L7 vẫn có khác biệt về tiếp xúc với thang đang lên. PPO-BC chạm thang 52/300 lượt khi làm Fireboy và 15/300 khi làm Watergirl. SP tương ứng 5 và 6 lượt. Chạm thang chưa đảm bảo đi trọn chuyến.
- **L8 · Đồng bộ tại cần chung.** Cả 6 lượt SP thắng đều ở vai Watergirl, mỗi seed thắng 2 lượt. Trong 4 lượt SP làm Fireboy bật được cần chung, đội đều lỡ nhau tại đích. Số lần bật cần quá ít để xếp hạng năng lực hai vai.

## Kiểm định và giới hạn

### Với một checkpoint cố định, đổi vai có làm thay đổi xác suất thắng?

Phân tích thăm dò sau khi xem kết quả. Có 9.600 lượt, ghép thành 4.800 cặp theo phương pháp, level, training seed và evaluation seed 810000–810099. Mỗi checkpoint có 100 cặp, cùng HProxy theo level. Mỗi cặp gồm hai lượt chơi riêng. Dùng chung seed tạo điều kiện so sánh, không đảm bảo hai trajectory giống nhau.

Dùng [McNemar chính xác hai phía](https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html) cho kết quả thắng/thua. Giả thuyết gốc là hai cách phân vai có cùng xác suất thắng. Gọi b là số cặp chỉ F thắng, c là số cặp chỉ W thắng. Với các cặp độc lập giữa những seed đánh giá, dưới giả thuyết gốc, b có phân phối nhị thức với b+c phép thử và xác suất 0,5, có điều kiện trên b+c. Chỉ các cặp trái kết quả cung cấp thông tin về chiều chênh lệch.

Hiệu chỉnh [Holm](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html) cùng lúc cho 48 so sánh về tỷ lệ thắng (8 level × 2 phương pháp × 3 seed), ngưỡng 0,05. Có 25 checkpoint không có cặp trái kết quả. Quy ước p = 1 cho chúng để giữ đủ 48 phép so sánh. Hai checkpoint dưới đây vượt ngưỡng bằng chứng sau hiệu chỉnh.

| Checkpoint | Cả hai thắng | Chỉ F thắng | Chỉ W thắng | Cả hai thua | Δ | p sau Holm |
|---|---:|---:|---:|---:|---:|---:|
| SP L3 seed 0 | 3 | 97 | 0 | 0 | +97 | 6,06 × 10⁻²⁸ |
| SP L5 seed 1 | 10 | 3 | 45 | 42 | −42 | 6,17 × 10⁻⁹ |

Các chỉ số hành vi như chạm thang, bật cần và chết sau khi tới cửa dùng để mô tả. Hai p-value trên chỉ áp dụng cho tỷ lệ thắng. Chưa kiểm định trực tiếp tương tác giữa phương pháp và vai.

### Mức lệch có lặp lại khi huấn luyện lại?

Đơn vị ở đây là một seed huấn luyện. [Kiểm định dấu](https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/signtest.htm) hai phía đếm seed có Δ dương và âm, bỏ qua hòa. Chỉ có ba seed mỗi phương pháp và level. Ngay cả khi cả ba cùng chiều, p nhỏ nhất cũng là 2/2³ = 0,25. Nếu tất cả hòa, để trống p. Các p thô này chỉ minh họa giới hạn cỡ mẫu.

Vì vậy, có thể báo cáo PPO-BC có độ lệch quan sát được nhỏ hơn SP ở L3 và L5. Để kiểm tra kết luận này trên các lần train mới, cần thêm seed huấn luyện độc lập, định trước thước đo như trung bình |Δ| và kiểm tra với các HProxy khác. Tăng số lượt trên cùng checkpoint chỉ giúp ước lượng chính xác hơn cho checkpoint đó.

## Tái lập

Từ thư mục gốc repo, chạy bằng Python 3.10 trở lên với thư viện chuẩn.

```bash
python fireboy_watergirl/results/role_asymmetry/analyze.py
```

[Script](analyze.py) dùng [log đánh giá và dữ liệu thất bại](../failure_analysis/), [mốc hành vi](../../../docs/layout_analysis/) và đối chiếu [bảng Δ ban đầu](../coordination_evaluation/comparison/role_gap.csv). Dùng checkpoint cuối, không chọn lại theo HProxy. Không cần huấn luyện hay tải file ngoài Git.

- [by_checkpoint.csv](by_checkpoint.csv) lưu bảng ghép cặp, Δ, p thô và p sau Holm. Mỗi hàng gồm 100 cặp.
- [by_level.csv](by_level.csv) lưu trung bình Δ có dấu, trung bình |Δ|, ba giá trị riêng và số seed theo chiều. Hai trung bình khác nhau khi dấu thay đổi.
- [behavior_by_role.csv](behavior_by_role.csv) có 100 lượt mỗi hàng. Các nhãn từ hazard tới other_timeout là [lỗi chính loại trừ nhau](../failure_analysis/failure_taxonomy.md). Các cột ppo và hp có thể trùng trong một lượt. Ô trống chỉ mốc không áp dụng. Với hp, nhân vật luôn là vai đối diện ppo_role.
