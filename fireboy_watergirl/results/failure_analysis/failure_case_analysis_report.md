# Vì sao đội không hoàn thành Fireboy & Watergirl?

[Self-play từng level và các mốc theo tick](self_play_by_level.md) · [Chênh lệch giữa hai vai và kiểm định McNemar](../role_asymmetry/)

PPO Self-play và PPO-BC với cùng HProxy · 8 level · 3 seed huấn luyện · 2 vai · 9.600 lượt chính

**PPO-BC thắng thêm 401 lượt, chủ yếu nhờ ít hết giờ hơn.** Tuy nhiên, cùng một kết quả hết giờ có thể xuất phát từ các bước hoàn toàn khác nhau. Ở L8, hai nhân vật của đội Self-play thường tới cần gạt chung vào hai thời điểm khác nhau. Trong đội PPO-BC, chính PPO chưa từng tới vùng cần gạt. Cách can thiệp phù hợp cho hai đội vì thế cũng khác nhau.

## Phạm vi và độ tin cậy của dữ liệu

Đã đọc hai archive đánh giá chính thức, kiểm tra hash và tính lại chỉ số từ **17.600 trajectory, 32.963.834 tick**. Trong đó 9.600 lượt của SP + HProxy và PPO-BC + HProxy có 18.844.418 tick. 8.000 lượt còn lại là SP + SP, PPO-BC + BC và HProxy + HProxy dùng làm tham chiếu. Các checkpoint cuối cùng ở ngân sách 5 triệu tick mỗi run, HProxy cố định theo level. Không có cập nhật policy trong evaluation.

Mỗi phương pháp có 600 lượt mỗi level, chia đều cho ba training seed và hai vai PPO. Ghép theo level, seed huấn luyện, vai PPO và seed đánh giá 810000–810099. Cùng khóa cho phép đối chiếu điều kiện ban đầu, nhưng sau khi policy hành động khác, HProxy có thể quan sát và phản ứng khác. Mỗi lượt có một mạng, tối đa 3.600 tick ở 60 Hz. Một lệnh kéo dài tối đa hai tick.

Danh sách chính có **8.299 lượt thất bại**. Mỗi lượt có đúng một nhãn chính và có thể mang nhiều cờ phụ. Chọn 16 ca thuộc nhóm thất bại phổ biến nhất ở từng tổ hợp phương pháp × level, bổ sung tám cặp thắng–thua và các ngoại lệ, sau đó loại trùng. Kết quả là 29 thất bại chính, 9 thành công chính và 1 thất bại HProxy + HProxy. Phát lại 39 ca từ chuỗi hành động gốc trong runtime native khớp cả 79.409 tick về vị trí, trạng thái cơ chế, sự kiện, reward và kết thúc. Các tỷ lệ dưới đây tính trên toàn bộ mẫu tương ứng.

## Từ chỉ số tổng thể đến kiểu thất bại

| Kết quả | SP + HProxy | PPO-BC + HProxy | PPO-BC trừ SP |
|---|---:|---:|---:|
| Thành công | 450/4.800 (9,38%) | 851/4.800 (17,73%) | +401 |
| Chết | 1.808 (37,67%) | 1.791 (37,31%) | −17 |
| Hết giờ | 2.542 (52,96%) | 2.158 (44,96%) | −384 |
| Tổng thất bại | 4.350 | 3.949 | −401 |
| Thời gian trung bình khi thắng | 5,52 giây | 8,29 giây | +2,77 giây |

Chênh lệch timeout chiếm 384/401, tức 95,8% mức tăng ròng số lượt thắng theo phép phân rã tổng. Không suy ra 384 cặp cụ thể đã đổi từ timeout sang thắng. Các lượt thắng thuộc những tình huống khác nhau nên chênh lệch thời gian không đo trực tiếp tác động làm chậm của PPO-BC.

![Phân bố nhóm thất bại không trùng lặp](figures/failure_frequency.png)

| Nhãn chính | SP, số lượt và % trong 4.350 thất bại | PPO-BC, số lượt và % trong 3.949 thất bại |
|---|---:|---:|
| Chạm hồ gây chết | 1.808 · 41,56% | 1.791 · 45,35% |
| Đã tới cả hai đích nhưng lệch lúc | 269 · 6,18% | 11 · 0,28% |
| L8, cả hai tới cần chung nhưng khác lúc | 575 · 13,22% | 0 |
| L8, thiếu ít nhất một vai tại cần chung | 15 · 0,34% | 600 · 15,19% |
| L8, cùng vùng nhưng thiếu cùng hướng | 0 | 0 |
| L5, bật nút trước nhưng thiếu nút sau | 288 · 6,62% | 174 · 4,41% |
| Chỉ một vai từng tới đích | 72 · 1,66% | 251 · 6,36% |
| Chưa kích hoạt cơ chế | 514 · 11,82% | 521 · 13,19% |
| Chững sau khi kích hoạt | 792 · 18,21% | 601 · 15,22% |
| Hết giờ khác | 17 · 0,39% | 0 |

Đọc mẫu số trước khi kết luận về an toàn. Chết chiếm tỷ trọng cao hơn trong số thất bại của PPO-BC vì đội này có ít timeout hơn. Trên tổng số lượt của mỗi bên, tỷ lệ chết chỉ chênh khoảng 0,35 điểm phần trăm. Tương tự, số lần lệch đích thấp có thể phản ánh ít cơ hội tới đích. Vì vậy, cần theo dõi cả các bước trước đó.

![Tỷ lệ trên toàn bộ lượt từng level](figures/patterns_by_level.png)

## Khi hai phương pháp cho kết quả khác nhau

| Level | Cả hai thắng | Chỉ SP thắng | Chỉ PPO-BC thắng | Cả hai thua | Δ lượt thắng |
|---|---:|---:|---:|---:|---:|
| L1 | 4 | 15 | 17 | 564 | +2 |
| L2 | 10 | 21 | 30 | 539 | +9 |
| L3 | 295 | 8 | 290 | 7 | +282 |
| L4 | 8 | 12 | 2 | 578 | −10 |
| L5 | 68 | 3 | 127 | 402 | +124 |
| L6 | 0 | 0 | 0 | 600 | 0 |
| L7 | 0 | 0 | 0 | 600 | 0 |
| L8 | 0 | 6 | 0 | 594 | −6 |
| Tổng | 385 | 65 | 466 | 3.884 | +401 |

Trong 466 cặp chỉ PPO-BC thắng, 417 nằm ở L3 và L5. Ngược lại, 48/65 cặp chỉ SP thắng thuộc L1, L2 và L4. Mức tăng ròng ở L3 và L5 là 406, sáu level còn lại cộng lại là −5. Kết quả ưu tiên kiểm tra cơ chế ở từng level trước khi chọn một phương pháp chung.

### L1, L2, L4 · Ai gặp nguy hiểm?

| Vai hoặc policy gặp nạn | SP | PPO-BC |
|---|---:|---:|
| Fireboy, mọi level | 810 | 887 |
| Watergirl, mọi level | 1.009 | 904 |
| Chỉ PPO chết | 214 | 83 |
| Chỉ HProxy chết | 1.583 | 1.708 |
| Cả hai chết | 11 | 0 |

Hai hàng theo nhân vật có thể đếm trùng một lượt. Tính cả trường hợp cùng chết, PPO gặp nạn 225 lần với SP và 83 lần với PPO-BC. HProxy gặp nạn lần lượt 1.594 và 1.708 lần. Trong các lượt HProxy chết, 1.171 và 1.233 lần HProxy không có lệnh nhảy ở 30 tick cuối. Số tương ứng của PPO là 142 và 29. Đây là hành động quan sát được, chưa chứng minh nhảy vào thời điểm đó có thể cứu lượt chơi. Khi PPO sống lâu hơn, HProxy cũng có thêm thời gian đối mặt với rủi ro.

- **L1, seed 2, PPO là Fireboy, eval 810093.** SP từng ở cửa trong tick 181–198. Watergirl do HProxy điều khiển đi phải trong 10 quyết định cuối, tại tick 355 thân từ x=655 đến 685 chạm dung nham bắt đầu tại x=680. Đội PPO-BC cùng khóa thắng ở tick 1.087. Chưa thể quy việc né hồ của HProxy cho một hành động riêng của PPO.
- **L2, seed 0, PPO là Watergirl, eval 810031.** SP ở cửa từ tick 87 đến 104 rồi rời vùng, dịch trái khi rơi từ y=425 ở tick 159 xuống y=576 ở tick 173 và chạm acid. PPO-BC từng tới đích ở tick 95 và có mặt tại cửa khi Fireboy đến ở tick 517. Đã từng tới đích không loại trừ rủi ro chết sau đó.
- **L4, seed 1, PPO là Watergirl, eval 810032.** Trong đội SP, cần Watergirl bật ở tick 70 và cần Fireboy ở tick 100, đội thắng tại tick 1.694. Trong đội PPO-BC, chỉ cần Fireboy bật, Fireboy chạm nước ở tick 193. Nhãn chính là chạm hồ. Thiếu cần thứ hai không chứng minh đó là nguyên nhân gây chết. Một ví dụ khác, SP seed 0 vai Fireboy eval 810065 có cả hai cùng chết ở tick 105, chỉ tính một lần.

### L3 · Thất bại trước và sau khi mở đường

SP có 297 timeout, trong đó 200 lượt chỉ kích hoạt một cần và 97 lượt tới cả hai đích lệch lúc. Cả 200 lượt đầu thuộc seed 1. Đổi vai PPO vẫn chỉ thấy cần của HProxy được bật. PPO-BC có 15 timeout, gồm 11 lượt chỉ một vai từng đến cửa và 4 lượt lệch đích. Trong 290 cặp chỉ PPO-BC thắng, SP chững sau kích hoạt 196 lần và lệch đích 94 lần.

**Cặp seed 1, PPO Fireboy, eval 810098.** Fireboy SP không vượt quá x=75 sau bước đầu, 10 quyết định cuối đều là nhảy trái, kết thúc ở x=0. HProxy bật cần phải ở tick 155. Với PPO-BC, cần phải cũng bật ở tick 155, cần trái bật ở tick 220, đội thắng ở tick 305. Lệnh nhảy liên tiếp và số lần thật sự rời mặt đất là hai phép đo khác nhau.

**Cặp seed 0, PPO Watergirl, eval 810001.** Cả hai đội bật cần phải ở tick 23 và cần trái ở tick 138. Fireboy đều đến cửa lần đầu ở tick 313. Watergirl SP chỉ chạm cửa ở tick 159–176 rồi rời đi, trong khi Watergirl PPO-BC ở cửa từ tick 308 đến 313. Trường hợp này tách rõ lỗi thời điểm kết thúc khỏi việc bật cần.

### L5 · Hỗ trợ đúng một lần chưa đủ

| Mốc trên 600 lượt | SP | PPO-BC |
|---|---:|---:|
| Đã bật nút trước nhưng chưa bật nút sau | 288 | 174 |
| Có ít nhất một hỗ trợ được xác nhận | 306 | 421 |
| Cả hai từng tới đích | 224 | 196 |
| Từng tới cả hai đích nhưng không thắng | 153 | 1 |
| Thắng | 71 | 195 |

Các mốc có thể trùng. Trong nhóm cả hai từng tới đích, tỷ lệ hoàn tất là 71/224 (31,7%) với SP và 195/196 (99,5%) với PPO-BC. Tuy nhiên, toàn bộ 196 lượt PPO-BC đó thuộc seed 1. Tại seed 0 và 2, PPO-BC chưa từng tự tới đích trong 400 lượt dù HProxy đã từng tới 230 lượt. Các nhóm có điều kiện này không tương đương về năng lực ban đầu.

**Cặp seed 1, PPO Watergirl, eval 810092.** Cùng hai lần hỗ trợ ở tick 206 và 239, cùng bật nút sau ở tick 224, cùng Fireboy tới cửa ở tick 325. Khác biệt quyết định nằm ở thời gian chạm cửa của Watergirl.

| Tick | SP | PPO-BC |
|---|---|---|
| 293 | Watergirl x=1.065, bắt đầu chạm cửa | x=995, còn ở bên trái cửa |
| 310–311 | Rời cửa sau tick 310, x=1.155 tại tick 311 | x=1.065 tại tick 311, bắt đầu chạm cửa |
| 325 | Hai vai cùng phát lệnh nhảy phải và nhảy tại chỗ theo thứ tự Fireboy, Watergirl. Watergirl đã ở x=1.170 | Cùng hai lệnh, Watergirl ở x=1.100. Cả hai chạm cửa, đội thắng |

Đội SP hết giờ vì Watergirl không trở lại cửa. Ngay cả cùng lệnh tại tick cuối của lượt thắng cũng cho kết quả khác do vị trí tích lũy trước đó. Chiều ngược lại có ở seed 2, PPO Watergirl, eval 810023. SP thắng ở tick 599, còn PPO-BC có lần hỗ trợ ở tick 142 nhưng chỉ HProxy tới đích.

### L6 và L7 · Hai kiểu không tiến triển

**L6** có 507 timeout của SP và 518 của PPO-BC, chưa lượt nào kích hoạt cơ chế. Tọa độ y nhỏ nhất của góc trên nhân vật trên cả hai đội là 760, trong khi nút đầu ở y=707–715. Họ chưa lên đủ cao để chạm nút. 402 lượt SP và 437 lượt PPO-BC có dấu hiệu đi ngang rồi quay lại ở cuối lượt. Cần đo khả năng lên tầng trước khi chấm thiếu hỗ trợ. Ví dụ seed 0 vai Fireboy, SP eval 810002 và PPO-BC eval 810000 đều chưa có mốc nào ở tick 3.600.

**L7** có thang lên đỉnh ở 593/600 lượt SP và 596/600 lượt PPO-BC. Chỉ 3 và 6 lượt tương ứng ghi nhận nhân vật chạm mặt thang khi ở đỉnh. Không lượt nào có cả hai từng chạm thang tại đỉnh. Bộ đo xác nhận 0 và 2 lượt hỗ trợ. Trong mẫu PPO-BC seed 1 vai Watergirl eval 810066, thang có mốc hỗ trợ ở tick 914, cần cao bật ở tick 1.780 nhưng không có mốc qua cửa trên. Điều tra riêng việc lên thang và hành động sau khi lên sẽ hữu ích hơn tăng thưởng cho bật cần.

![Tần suất đạt từng mốc ở L7 và L8](figures/mechanism_stages.png)

### L8 · Lỗi tiếp cận và lỗi đồng bộ

| Tổ hợp | Số lượt | Cửa AND mở hết | Cả hai từng vào vùng cần | Cùng tick | Bật cần | Thắng |
|---|---:|---:|---:|---:|---:|---:|
| SP + SP | 300 | 300 | 300 | 300 | 300 | 300 |
| SP + HProxy | 600 | 588 | 585 | 10 | 10 | 6 |
| PPO-BC + BC | 600 | 600 | 0 | 0 | 0 | 0 |
| PPO-BC + HProxy | 600 | 587 | 0 | 0 | 0 | 0 |
| HProxy + HProxy | 100 | 94 | 93 | 90 | 48 | 34 |

- **SP với HProxy.** Trong 585 lượt cả hai từng tới cần, 575 lượt không hề chung tick. Theo seed 0, 1, 2 là 192, 192, 191. Ở seed 0 vai Fireboy eval 810028, Fireboy chỉ vào vùng từ tick 303 đến 319, Watergirl tới lần đầu ở tick 430. Bốn lượt đã bật cần nhưng vẫn lệch đích đều có PPO Fireboy. Cả sáu lượt thắng đều có PPO Watergirl.
- **PPO-BC với HProxy.** PPO tới được x≥700 ở 574 lượt nhưng x lớn nhất chỉ là 865. Để thân rộng 30 px chạm vùng cần bắt đầu ở x=925, góc trái phải vượt x=895. HProxy từng vào vùng 584 lượt, PPO là 0 ở cả hai vai và ba seed. Khi ghép lại với BC, cả đội cũng chưa có lượt nào đủ hai vai tại cần. Vì vậy chưa thể quy riêng cho thay đổi HProxy.
- **Cặp seed 0, PPO Watergirl, eval 810073.** SP đi qua vùng cùng Fireboy, cần chung bật ở tick 166, đội thắng tick 253. Watergirl PPO-BC chỉ đạt x tối đa 750 trong khi Fireboy đã vào vùng từ tick 166. Việc PPO tiếp tục gửi lệnh di chuyển không bảo đảm đi đến cơ chế.
- **Hai HProxy.** Có 90 lượt cùng vùng nhưng chỉ 48 lượt bật cần. Đây là nhóm tham chiếu thể hiện rõ thiếu điều kiện di chuyển cùng hướng. Không lấy 42 lượt này cộng vào hai nhóm PPO.

![Các trajectory L8 theo vị trí và thời gian](failure_case_replays/level_08_trajectories.png)

## Độ nhạy và ưu tiên nghiên cứu

Ở ngưỡng 5 giây cuối, SP có 93 lượt cả hai đứng yên, PPO-BC có 14. Khi thay ngưỡng thành 2,5 giây, số lượt tăng lên 174 và 41. Ở ngưỡng 10 giây chỉ còn 42 và 1. Ngược lại, cờ đi ngang và quay lại xuất hiện 1.456 lần với SP và 1.646 lần với PPO-BC. Như vậy một đội vẫn có thể di chuyển nhiều nhưng không đạt thêm mốc. Chưa có cơ sở đồng nhất trạng thái đứng yên với chờ vô ích hoặc di chuyển nhiều với nỗ lực hỗ trợ.

**Ưu tiên tiếp theo** là kiểm tra khả năng đi tới vùng cần ở L8 cho PPO-BC, đồng bộ thời điểm tới cho SP, kiểm tra khả năng giữ vị trí tại cửa trên L3–5, sau đó tách lỗi cất nhảy của từng policy trên L1–2–4. Những kết quả này mô tả hành vi với mô hình đối tác đã chọn. Chưa chứng minh năng lực phối hợp với người thật hoặc nguyên nhân nhân quả của từng thiết kế reward.

Xem [quy tắc phân loại](failure_taxonomy.md), [khó khăn chuyển giao](transfer_challenges.md), [giới hạn nghiên cứu](research_limitations.md) và [chỉ mục trajectory](failure_case_replays/README.md). Nguồn từ [đợt đánh giá FWG](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/adf934a4966fd2df98f414474e9eb0b5be46a341/fireboy_watergirl/results/performance_analysis/README.md) và [phân tích chuyển giao](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/adf934a4966fd2df98f414474e9eb0b5be46a341/docs/method_transfer/method_transfer_evaluation_report.md).
