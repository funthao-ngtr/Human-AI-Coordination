# Fireboy & Watergirl · Hiệu quả và khả năng phối hợp

**PPO Self-play và PPO-BC (BC100) · 23/12/2026**

Khi chơi với cùng HProxy, **PPO-BC thắng 851/4.800 lượt (17,73%) và Self-play thắng 450/4.800 (9,38%)**. Chênh lệch +8,35 điểm phần trăm chủ yếu đến từ việc giảm timeout. PPO-BC có 384 lượt hết giờ và 17 lượt chết ít hơn. Kết quả đáng tin cậy nhất về tính lặp lại của chính PPO-BC nằm ở L3, nơi cả ba seed đều đạt ít nhất 96,5%.

**Giới hạn của kết luận.** L3 và L5 đóng góp thêm 406 lượt thắng. Sáu level khác cộng lại giảm 5 lượt. Chỉ một seed của PPO-BC thắng tại L5. Vì vậy, dữ liệu ủng hộ lợi ích trên một số cơ chế với bộ HProxy đã chọn, chưa đủ để khẳng định ưu thế rộng trên level, seed hoặc người chơi mới.

## Thiết kế và kiểm tra dữ liệu

- [Snapshot d05da6e](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/d05da6e631a6588f4a236656a57f8662f2e8ca8e/fireboy_watergirl) gồm 24 checkpoint cuối mỗi phương pháp, L1–8 × seed 0–2. Cùng ngân sách tối thiểu 5 triệu tick/run. SP học với bản sao, PPO-BC tăng xác suất ghép BC đóng băng tới 100%. Không trộn pilot, BC75, điểm đo cuối train hoặc L9–10.
- [Protocol](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/d05da6e631a6588f4a236656a57f8662f2e8ca8e/fireboy_watergirl/coordination_evaluation/evaluation_protocol.md) dùng H1N, một mạng, 60 tick/giây mô phỏng, lặp hành động tối đa 2 tick, giới hạn 3.600 tick. Lấy mẫu stochastic. Ghép theo level, seed train, vai PPO và seed đánh giá 810000–810099. HProxy cố định theo level và dùng chung giữa hai phương pháp.
- Kiểm tra 176 ô × 100 lượt, trong đó 96 ô so sánh chính. Đối chiếu hash 48 checkpoint theo manifest và bảng training, trọng số HProxy, hai ZIP gốc, 17.600 SHA-256 trajectory, chuỗi hành động, mốc kết thúc, reward và cờ trên 32.963.834 tick. Tính lại 13 chỉ số trên cả 40 tổ hợp level × cặp và so với bảng GitHub. Đây là phân tích lại log đã ghi. Không train lại hay chạy policy mới.
- Gộp đều vai trong seed, seed trong level rồi level. Các đại lượng có điều kiện bỏ qua đơn vị không quan sát được và ghi số mẫu riêng. Các bảng dưới đây trình bày tỷ lệ theo %, Δ là PPO-BC trừ SP theo điểm phần trăm (đpt). Khi một ô chứa hai kết quả, thứ tự là **SP / PPO-BC**, trừ khi tiêu đề ghi cách đọc khác. Dấu — nghĩa là thiếu quan sát hoặc không áp dụng.

## 3.1 · Mức độ hoàn thành nhiệm vụ

![Tỷ lệ thắng theo level khi cùng chơi với HProxy](figures/success_rate_by_level.png)

**Tỷ lệ thành công theo seed khi chơi với HProxy** · Mỗi seed có 200 lượt, mỗi vai 100. SD là độ lệch chuẩn mẫu giữa ba seed.

| Level | SP · 0 / 1 / 2 | SP · TB ± SD | PPO-BC · 0 / 1 / 2 | PPO-BC · TB ± SD | Δ đpt |
|:---|---:|---:|---:|---:|---:|
| L1 | 5,50 · 4,00 · 0,00 | 3,17 ± 2,84 | 1,00 · 4,50 · 5,00 | 3,50 ± 2,18 | 0,33 |
| L2 | 7,00 · 5,00 · 3,50 | 5,17 ± 1,76 | 6,00 · 5,50 · 8,50 | 6,67 ± 1,61 | 1,50 |
| L3 | 51,50 · 0,00 · 100,00 | 50,50 ± 50,01 | 98,00 · 98,00 · 96,50 | 97,50 ± 0,87 | 47,00 |
| L4 | 0,00 · 10,00 · 0,00 | 3,33 ± 5,77 | 0,00 · 5,00 · 0,00 | 1,67 ± 2,89 | -1,67 |
| L5 | 0,00 · 34,00 · 1,50 | 11,83 ± 19,21 | 0,00 · 97,50 · 0,00 | 32,50 ± 56,29 | 20,67 |
| L6 | 0,00 · 0,00 · 0,00 | 0,00 ± 0,00 | 0,00 · 0,00 · 0,00 | 0,00 ± 0,00 | 0,00 |
| L7 | 0,00 · 0,00 · 0,00 | 0,00 ± 0,00 | 0,00 · 0,00 · 0,00 | 0,00 ± 0,00 | 0,00 |
| L8 | 1,00 · 1,00 · 1,00 | 1,00 ± 0,00 | 0,00 · 0,00 · 0,00 | 0,00 ± 0,00 | -1,00 |

PPO-BC cao hơn tại L1, L2, L3, L5, thấp hơn ở L4, L8 và hòa ở L6–7. Trong 4.800 trường hợp ghép cặp, hai bên cùng thắng 385, chỉ PPO-BC thắng 466, chỉ SP thắng 65 và cả hai thất bại 3.884. Dùng cùng seed giúp đối chiếu điều kiện xuất phát, song hành động và trạng thái sau đó có thể khác nhau.

### Đổi đối tác

![Năm cặp agent trên tám level](figures/success_rate_by_partner.png)

| Level | SP + SP | PPO-BC + BC | HProxy + HProxy | Δ đổi đối tác của SP | Δ đổi đối tác của PPO-BC |
|:---|---:|---:|---:|---:|---:|
| L1 | 100,00 | 6,17 | 1,00 | -96,83 | -2,67 |
| L2 | 100,00 | 3,17 | 1,00 | -94,83 | 3,50 |
| L3 | 66,67 | 96,00 | 97,00 | -16,17 | 1,50 |
| L4 | 33,33 | 3,83 | 1,00 | -30,00 | -2,17 |
| L5 | 26,67 | 30,17 | 92,00 | -14,83 | 2,33 |
| L6 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| L7 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| L8 | 100,00 | 0,00 | 34,00 | -99,00 | 0,00 |

Δ đổi đối tác = SR với HProxy trừ SR với đối tác quen của chính phương pháp. SP giảm từ 53,33% xuống 9,38% (−43,96 đpt). PPO-BC từ 17,42% lên 17,73% (+0,31 đpt). Mức thay đổi nhỏ của PPO-BC cần đọc cùng đường cơ sở thấp. Trên L8, SP tự chơi thắng 100%, khi đổi đối tác chỉ đạt 1%. HProxy + HProxy vẫn đạt 34%. Trên L5, hai HProxy đạt 92%, cao hơn cả hai đội có PPO. Trên L6–7, cả năm cặp đều 0%, nên SR không phân hạng được mô hình.

### Tham chiếu Human–Human

| Level | Thắng / lượt thử | HH theo lượt | HH đều 15 cặp | SP / PPO-BC với HProxy |
|:---|---:|---:|---:|---:|
| L1 | 30 / 58 | 51,72 | 61,43 | 3,17 / 3,50 |
| L2 | 29 / 35 | 82,86 | 87,22 | 5,17 / 6,67 |
| L3 | 29 / 29 | 100,00 | 100,00 | 50,50 / 97,50 |
| L4 | 29 / 48 | 60,42 | 66,00 | 3,33 / 1,67 |
| L5 | 30 / 30 | 100,00 | 100,00 | 11,83 / 32,50 |
| L6 | 29 / 72 | 40,28 | 50,97 | 0,00 / 0,00 |
| L7 | 28 / 72 | 38,89 | 53,92 | 0,00 / 0,00 |
| L8 | 28 / 28 | 100,00 | 100,00 | 1,00 / 0,00 |

Bộ pilot của người thật có 372 lượt từ 15 cặp, giới hạn 3.600 bước, ghi nhận 232 thắng và 140 chết. Số lượt thử lặp không đều, dữ liệu phục vụ xây dựng mô hình người và cách ra quyết định khác rollout chính thức. L3, L5, L8 chỉ có minh họa thành công. Ở L6, trọng số đều cho từng cặp làm tỷ lệ tăng từ 40,28% lên 50,97%. Dùng bảng để mô tả bối cảnh. Không suy ra khoảng cách năng lực với người thật hay dùng làm nhóm kiểm định độc lập.

## 3.2 · Thời gian hoàn thành

Chỉ dùng tick cuối chia 60 ở lượt thắng. Trung bình theo protocol gộp đều các vai và seed có ít nhất một lượt thắng. Trung vị, Q1 và Q3 tính trực tiếp trên toàn bộ lượt thắng của mỗi đội. Không gán 0 hoặc 60 giây cho lượt thất bại.

| Level | Số thắng | TB theo protocol (s) | SP · trung vị [Q1–Q3] | PPO-BC · trung vị [Q1–Q3] |
|:---|---:|---:|---:|---:|
| L1 | 19 / 21 | 8,20 / 24,75 | 7,60 [4,67–11,80] | 21,35 [11,65–39,32] |
| L2 | 31 / 40 | 5,77 / 8,32 | 4,70 [3,70–6,70] | 7,17 [4,32–12,47] |
| L3 | 303 / 585 | 3,69 / 7,37 | 3,45 [2,50–5,25] | 5,92 [3,82–8,53] |
| L4 | 20 / 10 | 14,99 / 15,55 | 14,38 [7,98–26,39] | 7,97 [7,59–10,32] |
| L5 | 71 / 195 | 6,72 / 8,49 | 4,40 [3,82–5,28] | 5,37 [4,29–7,89] |
| L6 | 0 / 0 | — / — | — | — |
| L7 | 0 / 0 | — / — | — | — |
| L8 | 6 / 0 | 4,18 / — | 4,18 [4,15–4,22] | — |

![Phân bố giây hoàn thành trên các lượt thắng](figures/completion_time_distribution.png)

Nếu mỗi lượt thắng có trọng số bằng nhau, thời gian trung bình là **5,52 giây cho SP và 8,29 giây cho PPO-BC**. Trung bình theo protocol là 7,26 và 12,90 giây, lần lượt chỉ có 6 và 5 level có thắng. Hai cách gộp trả lời hai câu hỏi khác nhau. Đặc biệt ở L4, trung vị của PPO-BC thấp hơn nhưng trung bình cân bằng vai lại cao hơn. Chỉ có 10 lượt thắng PPO-BC, dài nhất 44,73 giây. Không xếp hạng tốc độ chung khi tập thắng khác nhau.

| Level | SP · thời gian seed 0 / 1 / 2 (s) | PPO-BC · thời gian seed 0 / 1 / 2 (s) |
|:---|---:|---:|
| L1 | 11,43 · 4,97 · — | 28,89 · 19,61 · 25,74 |
| L2 | 7,11 · 6,06 · 4,13 | 7,62 · 8,24 · 9,11 |
| L3 | 2,55 · — · 4,83 | 5,88 · 8,18 · 8,06 |
| L4 | — · 14,99 · — | — · 15,55 · — |
| L5 | — · 4,48 · 8,95 | — · 8,49 · — |
| L6 | — · — · — | — · — · — |
| L7 | — · — · — | — · — · — |
| L8 | 4,18 · 4,18 · 4,18 | — · — · — |

**Khi cần đánh giá đồng thời tốc độ và xác suất thành công**, xét tỷ lệ đội đã thắng trước hoặc đúng thời điểm t trên tất cả 600 lượt. Các lượt chưa thắng không đóng góp vào tử số. Chỉ số này không gán thời gian giả cho thất bại.

![Xác suất đã hoàn thành theo giây trên toàn bộ lượt](figures/success_by_deadline.png)

- L3 có 295 cặp cùng thắng. Riêng trong nhóm ấy, SP mất trung bình 4,27 giây và PPO-BC 7,13 giây. Nhưng tới giây 10, PPO-BC đã thắng 80% toàn bộ lượt, SP mới đạt 47,67%.
- L5 cũng có đánh đổi tương tự. Trong 68 cặp cùng thắng, SP mất 4,77 giây và PPO-BC 7,83 giây. Tới giây 10, tỷ lệ thắng trên mọi lượt là 11,33% và 26,33%.
- L8 có 6/600 lượt thắng của SP, trung vị 4,18 giây. Cả 594 lượt còn lại hết giờ. Đây là ví dụ hoàn thành nhanh khi thắng nhưng xác suất thắng rất thấp.

## 3.3 · An toàn và thất bại

![Kết quả loại trừ nhau trên mỗi episode](figures/episode_outcomes.png)

| Level | SP chết ± SD | PPO-BC chết ± SD | SP hết giờ ± SD | PPO-BC hết giờ ± SD |
|:---|---:|---:|---:|---:|
| L1 | 94,50 ± 1,32 | 95,00 ± 2,65 | 2,33 ± 2,36 | 1,50 ± 0,50 |
| L2 | 94,83 ± 1,76 | 92,67 ± 1,53 | 0,00 ± 0,00 | 0,67 ± 0,29 |
| L3 | 0,00 ± 0,00 | 0,00 ± 0,00 | 49,50 ± 50,01 | 2,50 ± 0,87 |
| L4 | 96,33 ± 6,35 | 96,83 ± 2,84 | 0,33 ± 0,58 | 1,50 ± 2,18 |
| L5 | 0,00 ± 0,00 | 0,00 ± 0,00 | 88,17 ± 19,21 | 67,50 ± 56,29 |
| L6 | 15,50 ± 1,00 | 13,67 ± 1,15 | 84,50 ± 1,00 | 86,33 ± 1,15 |
| L7 | 0,17 ± 0,29 | 0,33 ± 0,58 | 99,83 ± 0,29 | 99,67 ± 0,58 |
| L8 | 0,00 ± 0,00 | 0,00 ± 0,00 | 99,00 ± 0,00 | 100,00 ± 0,00 |

Ở L1, L2 và L4, tỷ lệ chết từ 92,67% đến 96,83%. L4 rủi ro nhất cho cả hai phương pháp. Ở L3, L5 và L8 không có hồ gây chết, nên mọi lượt thất bại là timeout. L6 vừa có ca chết vừa có nhiều lượt hết giờ. L7 gần như toàn bộ lượt hết giờ. Mức giảm death rate chung chỉ **0,35 đpt** so với mức giảm timeout **8,00 đpt**.

### Vai nào gặp nguy hiểm?

| Level | Fireboy chết | Watergirl chết | Nhân vật do PPO điều khiển chết | Nhân vật do HProxy điều khiển chết |
|:---|---:|---:|---:|---:|
| L1 | 48,00 / 49,50 | 46,50 / 45,50 | 1,67 / 3,50 | 92,83 / 91,50 |
| L2 | 28,67 / 44,50 | 66,17 / 48,17 | 17,17 / 5,50 | 77,67 / 87,17 |
| L3 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 |
| L4 | 50,50 / 48,17 | 47,67 / 48,67 | 18,50 / 4,67 | 79,67 / 92,17 |
| L5 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 |
| L6 | 7,83 / 5,50 | 7,67 / 8,17 | 0,00 / 0,00 | 15,50 / 13,67 |
| L7 | 0,00 / 0,17 | 0,17 / 0,17 | 0,17 / 0,17 | 0,00 / 0,17 |
| L8 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 |

Mẫu số là 600 lượt mỗi đội mỗi level. SP có 11 lượt cả hai cùng chết tại L4. Do đó tổng tỷ lệ theo nhân vật có thể lớn hơn death rate đội. Trên 4.800 lượt mỗi phương pháp, nhân vật PPO chết 225 lần với SP và 83 lần với PPO-BC. Nhân vật HProxy chết 1.594 và 1.708 lần tương ứng. Lợi ích an toàn cho riêng PPO không chuyển trọn vẹn sang cả đội. Không quy lỗi cho HProxy chỉ vì nhân vật này là nạn nhân.

### Va chạm và lệnh hành động

Kiểm tra hình chữ nhật nhân vật 30 × 42 px ở tick cuối với từng vùng nguy hiểm trong JSON của level. Fireboy chết khi chạm nước, Watergirl chết khi chạm dung nham, acid gây chết cả hai. Đối chiếu lại danh sách nạn nhân của engine. Bảng dùng tỷ lệ lượt có ít nhất một nạn nhân theo loại hồ.

| Level | SP · nước / dung nham / acid | PPO-BC · nước / dung nham / acid |
|:---|---:|---:|
| L1 | 48,00 / 46,50 / 0,00 | 49,50 / 45,50 / 0,00 |
| L2 | 1,67 / 10,50 / 82,67 | 3,17 / 2,17 / 87,33 |
| L4 | 50,50 / 47,67 / 0,00 | 48,17 / 48,67 / 0,00 |
| L6 | 7,83 / 7,67 / 0,00 | 5,50 / 8,17 / 0,00 |
| L7 | 0,00 / 0,17 / 0,00 | 0,17 / 0,17 / 0,00 |

| Đội | Vùng va chạm | Số nạn nhân | Có lệnh nhảy trong 30 tick cuối | Tỷ lệ % |
|:---|---:|---:|---:|---:|
| PPO-BC + HProxy | Acid | 524 | 306 | 58,40 |
| PPO-BC + HProxy | Dung nham | 628 | 147 | 23,41 |
| PPO-BC + HProxy | Nước | 639 | 76 | 11,89 |
| SP + HProxy | Acid | 496 | 284 | 57,26 |
| SP + HProxy | Dung nham | 675 | 135 | 20,00 |
| SP + HProxy | Nước | 648 | 87 | 13,43 |

Riêng L2, acid gây ra 496/569 lượt chết của SP và 524/556 lượt chết của PPO-BC. Hơn một nửa nạn nhân của acid có lệnh nhảy ngay trước va chạm. Đây là mô tả có điều kiện trên ca chết. Lệnh nhảy trong tối đa 0,5 giây cuối không bảo đảm nhân vật thực hiện được cú nhảy và không đo tác động nhân quả của hành động. Ví dụ L4, PPO-BC điều khiển Fireboy, seed 0, lượt 810000. Ở tick 385, Watergirl đi phải tới x = 235, thân rộng 30 px giao với dung nham bắt đầu tại x = 260. Engine ghi death. Chưa có cơ sở gán lỗi phối hợp cho tình huống này.

## 3.4 · Khả năng phối hợp

### Định nghĩa và phạm vi đo

Theo [quy tắc đã chốt trước đánh giá](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/d05da6e631a6588f4a236656a57f8662f2e8ca8e/fireboy_watergirl/coordination_evaluation/evaluation_metrics.md), **tỷ lệ nghi thất bại phối hợp** là số lượt timeout có ít nhất một trong ba dấu hiệu dưới đây chia cho **mọi lượt hợp lệ ở L3–8**. Một lượt có thể mang nhiều dấu hiệu nhưng chỉ tính một lần. Không có nhãn độc lập xác nhận nguyên nhân phối hợp thực sự.

1. **Một vai ở đích** vào tick 3.600.
2. **Lỡ thời điểm cùng về** khi cả hai đã từng ở đúng đích nhưng chưa đồng thời.
3. **Chững ở cơ chế** khi đã kích hoạt nút hoặc cần gạt, còn thiếu cửa hoặc thang được xác nhận và ít nhất 300 tick trôi qua từ mốc mới cuối. Mốc mới gồm lần đầu kích hoạt điều khiển, xác nhận cơ chế hoặc chạm đích của từng vai.

Timeout không cờ vẫn là timeout. Death được giữ riêng. Bất nhất hash, tick, hành động hoặc terminal phải dừng kiểm tra dữ liệu. Không phát hiện bất nhất trong các kiểm tra này, song tính nhất quán của log chưa loại trừ mọi lỗi vật lý hoặc hạn chế của tracker.

![Cờ timeout, độ phủ và hỗ trợ](figures/coordination_metrics.png)

| Level | Có cờ (%) | Lỡ đồng bộ (%) | Chững (%) | Độ phủ (%) | Hỗ trợ (%) | Lệch đích (s) |
|:---|---:|---:|---:|---:|---:|---:|
| L1 | — / — | — / — | — / — | — / — | — / — | 2,35 / 5,42 |
| L2 | — / — | — / — | — / — | — / — | — / — | 4,21 / 6,34 |
| L3 | 49,50 / 2,50 | 16,17 / 0,67 | 33,33 / 1,83 | 65,83 / 93,42 | — / — | 1,20 / 0,66 |
| L4 | 0,17 / 1,33 | 0,17 / 0,00 | 0,00 / 1,17 | 11,33 / 3,33 | — / — | 1,26 / 0,81 |
| L5 | 73,67 / 31,33 | 25,50 / 0,17 | 49,00 / 28,17 | 51,00 / 70,17 | 51,00 / 70,17 | 2,34 / 1,13 |
| L6 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | — / — |
| L7 | 98,67 / 99,17 | 0,00 / 0,00 | 98,67 / 99,17 | 0,00 / 0,17 | 0,00 / 0,33 | — / — |
| L8 | 99,00 / 100,00 | 0,67 / 0,00 | 98,33 / 100,00 | 49,83 / 48,92 | — / — | 0,05 / — |

**SP có 1.926/3.600 lượt bị gắn cờ (53,50%), PPO-BC có 1.406/3.600 (39,06%).** Số lượt lỡ đồng bộ giảm từ 255 xuống 5. Độ phủ trung bình ID cửa/thang được xác nhận tăng từ 29,67% lên 36,00%. Chỉ L5–7 có detector hỗ trợ, tỷ lệ có ít nhất một sự kiện cooperation tăng từ 17,00% lên 23,50%. Lệch đích đo chênh lệch tuyệt đối giữa hai lần đầu tới đích trên lượt thắng. Nó có thể khác thời gian chờ thực tế.

### Thời điểm tương tác và đổi vai

| Level | SP · kích hoạt / xác nhận / giây | PPO-BC · kích hoạt / xác nhận / giây | Ở đích một mình ≥5 giây (%) | SR SP · F / W | SR PPO-BC · F / W |
|:---|---:|---:|---:|---:|---:|
| L1 | — / — / — | — / — / — | 1,83 / 0,50 | 5,33 / 1,00 | 6,33 / 0,67 |
| L2 | — / — / — | — / — / — | 0,17 / 0,00 | 2,00 / 8,33 | 4,00 / 9,33 |
| L3 | 100,00 / 66,67 / 2,47 | 100,00 / 99,83 / 3,70 | 0,33 / 0,83 | 66,67 / 34,33 | 99,00 / 96,00 |
| L4 | 89,67 / 11,33 / 2,70 | 89,33 / 3,33 / 4,51 | 0,33 / 1,17 | 1,67 / 5,00 | 1,00 / 2,33 |
| L5 | 100,00 / 51,00 / 6,02 | 100,00 / 70,17 / 7,63 | 2,17 / 1,50 | 4,33 / 19,33 | 33,00 / 32,00 |
| L6 | 0,00 / 0,00 / — | 0,00 / 0,00 / — | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 |
| L7 | 98,83 / 0,00 / — | 99,50 / 0,33 / 9,82 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 |
| L8 | 100,00 / 98,00 / 5,79 | 100,00 / 97,83 / 6,51 | 0,50 / 0,00 | 0,00 / 2,00 | 0,00 / 0,00 |

Hai số đầu của mỗi cột tương tác là % lượt có kích hoạt và % lượt có ít nhất một cơ chế được xác nhận. Số thứ ba là thời gian từ lần kích hoạt đầu tiên tới sự kiện đầu tiên trong các ô có đủ hai mốc, có thể khác cơ chế. Chờ được mô tả bằng một vai ở đích một mình liên tiếp ≥300 tick. Trên cả tám level có 32 lượt SP và 24 lượt PPO-BC đạt ngưỡng này. Một số khoảng chờ có thể cần thiết. F / W là tỷ lệ thắng khi gán PPO lần lượt cho Fireboy / Watergirl.

- **L1–2** yêu cầu tự di chuyển và cùng về đích, không có cửa hay thang. Đổi vai có thể đổi tuyến đường và rủi ro va chạm.
- **L3** cần mở chéo hai cửa. Độ phủ tăng từ 65,83% lên 93,42%. SP lệch 32,33 đpt khi đổi vai, PPO-BC chỉ lệch 3 đpt. SP seed 1 không xác nhận được cửa nào, trong khi seed 2 thắng 100%.
- **L4** cần bật hai cần đúng màu cho cửa AND. Độ phủ thấp đi kèm tỷ lệ chết rất cao. Nhiều lượt có thể kết thúc trước khi đủ cơ hội phối hợp.
- **L5** cần giữ nút để người kia qua cửa rồi đổi vai. Tỷ lệ từng bật nút trước rồi mới bật nút sau là 52,00 / 71,00%. Tỷ lệ hỗ trợ được xác nhận là 51,00% và 70,17%, nhưng chỉ 11,83% và 32,50% thắng. Trong 421 lượt PPO-BC có hỗ trợ, 187 lượt thắng. Có thêm 8 lượt thắng mà tracker không ghi nhận hỗ trợ, cho thấy giới hạn của detector. Có hỗ trợ qua cửa vẫn chưa bảo đảm cùng về đích.
- **L6** cần vượt hồ, đổi lượt ở cửa giữa và bật cần tầng trên. Không có ID cơ chế được xác nhận. Không có cờ cũng không bảo đảm phối hợp tốt khi đội chưa tiếp cận được cơ chế.
- **L7** có thang và cửa. SP ghi nhận 0 lượt hỗ trợ, PPO-BC chỉ 2/600. Cờ chững xuất hiện ở hơn 98% lượt của cả hai. Cần kiểm tra riêng khả năng đi tới thang và thời điểm đổi công tắc.
- **L8** đòi hỏi hai cần riêng và cần chung cùng hướng. Tỷ lệ từng kích hoạt cần chung là 1,67 / 0,00%. SP thắng 6 lượt, PPO-BC không thắng. Có tiến độ ở cửa đầu vẫn có thể bị kẹt ở cửa cuối.

### Đọc bốn tình huống từ sáu trajectory

![L5 cùng vai và seed, hai phương pháp qua cửa và chạm đích khác nhau](figures/relay_trajectory_L5.png)

1. **L5, seed 1, PPO là Fireboy, 810021.** PPO-BC có hai lần hỗ trợ được ghi nhận ở tick 164 và 206. Fireboy vào đích ở 265, rời ở 268 rồi trở lại ở 275. Watergirl tới ở 293, đội thắng sau 4,88 giây. Với SP, cả hai nút đều từng bật nhưng tracker không xác nhận hỗ trợ. Fireboy ở đích từ 241 đến 268, Watergirl đến ở 298. Họ bỏ lỡ nhau và hết giờ. Đây cũng là ví dụ vì sao cờ chững có thể xuất hiện dù nhân vật đã đi qua cửa.
2. **L3, seed 0, PPO là Watergirl, 810077.** Hai đội đều có xác nhận cả hai cửa. Với SP, Watergirl đến ở 315, rời ở 333, Fireboy đến ở 353. Không có lần đồng thời nào trước timeout. Với PPO-BC, Fireboy đến ở 353 và Watergirl ở 364, đội thắng. Đây là bằng chứng trực tiếp của khác biệt đồng bộ trong cặp lượt này.
3. **L8, seed 0, PPO là Fireboy, 810000.** PPO-BC có mốc mới cuối ở 756. Đến 3.600, hai cần cá nhân đang bật, cần chung chưa từng bật, cửa đầu mở hoàn toàn và cửa cuối đóng. Hai tọa độ x là 720 và 1.050. Dữ liệu cho thấy chưa hoàn tất trình tự chung, chưa xác định ai gây ra.
4. **L4, seed 0, PPO là Fireboy, 810000.** Va chạm với dung nham đã mô tả ở mục 3.3 là trường hợp đối chiếu với lỗi đồng bộ. Các ví dụ chọn có chủ đích để giải thích cơ chế. Tần suất được tính từ toàn bộ log.

## 3.5 · Độ ổn định và độ tin cậy

![Điểm số của từng seed theo phương pháp](figures/success_rate_by_seed.png)

Lấy trung bình đều các level trong từng seed, sau đó tính trung bình ± SD mẫu của ba seed. Đơn vị dưới đây là %. Với chỉ số phối hợp, chỉ dùng các level có detector tương ứng.

| Chỉ số | SP + HProxy | PPO-BC + HProxy |
|:---|---:|---:|
| Thành công | 9,38 ± 3,43 | 17,73 ± 7,44 |
| Chết | 37,67 ± 0,73 | 37,31 ± 0,23 |
| Hết giờ | 52,96 ± 4,08 | 44,96 ± 7,22 |
| Cờ nghi lỗi · L3–8 | 53,50 ± 4,81 | 39,06 ± 4,81 |
| Độ phủ · L3–8 | 29,67 ± 2,69 | 36,00 ± 4,53 |
| Hỗ trợ · L5–7 | 17,00 ± 13,31 | 23,50 ± 8,81 |

**Độ nhạy theo seed.** Δ trung bình tám level theo seed 0, 1, 2 là +5,00, +19,56 và +0,50 đpt. L3, SP thay đổi từ 0% đến 100%, trong khi PPO-BC nằm trong 96,50–98,00%. Dù vậy SP cao hơn 3,50 đpt tại seed 2. L5, 195/195 lượt thắng của PPO-BC đến từ seed 1. Hai seed còn lại có hỗ trợ ở 42,50% và 74,00% lượt nhưng không thắng. Bỏ seed 1 trên mọi level làm Δ giảm xuống +2,75 đpt.

**Độ nhạy theo level.** Bỏ L3 còn +2,83 đpt, bỏ L5 còn +6,60 đpt. Bỏ đồng thời L3 và L5 còn −0,14 đpt. Đây là phân tích độ nhạy sau khi xem kết quả. Kết quả chính vẫn giữ cả 8 level, kể cả những seed không thắng lượt nào.

**Khoảng tin cậy thăm dò.** Coi ba mức Δ theo seed sau khi gộp level là ba quan sát độc lập xấp xỉ chuẩn, áp dụng trung bình ± 4,303 × SD / √3. Δ = **8,35 ± 9,96 đpt** (TB ± SD), khoảng t 95% **[-16,40 đến 33,11] đpt**. Khoảng này chứa 0. Không thể kiểm tra tốt giả định phân phối với n = 3. Khoảng mô tả biến động giữa các lần train trong bộ level và HProxy cố định, không bao hàm bất định do lấy mẫu người chơi, HProxy hay level mới. Các khoảng từng level trong CSV chưa hiệu chỉnh đa so sánh, có thể vượt biên lý thuyết. Khi SD quan sát bằng 0, không đưa khoảng suy biến thành bảo đảm chắc chắn. Hàng nghìn rollout lặp lại không thay thế số seed huấn luyện.

## 3.6 · Tổng hợp và trả lời câu hỏi nghiên cứu

| Cặp | Số lượt | Thắng (%) | Chết (%) | Hết giờ (%) | TB giây khi thắng¹ | Cờ L3–8 (%) | Hỗ trợ L5–7 (%) |
|:---|---:|---:|---:|---:|---:|---:|---:|
| SP + HProxy | 4800 | 9,38 | 37,67 | 52,96 | 5,52 | 53,50 | 17,00 |
| PPO-BC + HProxy | 4800 | 17,73 | 37,31 | 44,96 | 8,29 | 39,06 | 23,50 |
| SP + SP | 2400 | 53,33 | 8,42 | 38,25 | 2,73 | 28,00 | 10,89 |
| PPO-BC + BC | 4800 | 17,42 | 36,17 | 46,42 | 6,48 | 40,06 | 21,78 |
| HProxy + HProxy | 800 | 28,25 | 40,00 | 31,75 | 20,04 | 29,00 | 36,00 |

¹ Thời gian gộp theo từng lượt thắng, nhạy với cơ cấu level. Hai cặp chính có cùng đối tác. Ba dòng còn lại chỉ làm mốc.

**RQ1 · Mỗi phương pháp hoàn thành với đối tác quen ở mức nào?** SP + SP đạt 53,33% và PPO-BC + BC đạt 17,42%. SP giải tốt L1, L2, L8 với bản sao cùng checkpoint. PPO-BC + BC mạnh nhất ở L3 (96%). Khác đối tác nên không tách được ảnh hưởng của riêng thuật toán từ hai hàng này.

**RQ2 · Khi cùng ghép HProxy, PPO-BC có tăng tỷ lệ hoàn thành?** Có trong trung bình quan sát (+8,35 đpt). Bằng chứng rõ nhất về hiệu quả lặp lại của PPO-BC nằm ở L3. Không có đủ số lần train để khẳng định lợi thế ổn định trên tất cả level.

**RQ3 · Vai và cơ chế nào làm thay đổi kết quả?** Ở L3 và L5, khoảng cách tuyệt đối giữa hai vai của SP là 32,33 và 15,00 đpt, còn PPO-BC là 3,00 và 1,00 đpt. L1–2 và L4 chủ yếu vướng an toàn. L6 chưa kích hoạt được điều khiển nào. Ở L7, có kích hoạt nhưng gần như không ghi nhận hỗ trợ. Ở L8, chỉ 10/600 lượt SP kích hoạt được cần chung, trong đó 6 lượt thắng. PPO-BC chưa kích hoạt được lần nào. PPO-BC vẫn bỏ lỡ nhiều tình huống đòi hỏi hai vai hành động đồng thời.

**RQ4 · Phương pháp nào giữ hiệu suất khi đổi đối tác?** SP mất 43,96 đpt, PPO-BC tăng 0,31 đpt so với từng mốc quen. Kết quả đo tính tương thích với HProxy đã cố định. Các policy không cập nhật online. Không suy ra khả năng học thích nghi với từng cá nhân hay phối hợp với người thật.

**RQ5 · Chiều lợi ích ở Overcooked có lặp lại trong FWG?** Có về dấu trung bình. Trong [kết quả Overcooked của cùng repo](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/d05da6e631a6588f4a236656a57f8662f2e8ca8e/overcooked/results/performance_analysis), Δ reward đội trung bình 400 bước là +22,74, dương 4/5 layout. Ở FWG, Δ tỷ lệ hoàn thành dương 4/8, âm 2/8 và hòa 2/8. Khi đổi vị trí của PPO, dấu của chênh lệch đảo chiều ở Asymmetric Advantages và Forced Coordination. Đây là chuyển phương pháp giữa game. Hai thang đo không cộng chung và không có chuyển trực tiếp trọng số.

| Overcooked · layout | Reward SP | Reward PPO-BC | Δ gộp | Δ PPO đứng trước | Δ HProxy đứng trước |
|:---|---:|---:|---:|---:|---:|
| Asymmetric Advantages | 115,93 | 106,07 | -9,87 | -39,47 | 19,73 |
| Coordination Ring | 83,10 | 100,07 | 16,97 | 18,67 | 15,27 |
| Counter Circuit | 11,47 | 50,73 | 39,27 | 38,53 | 40,00 |
| Cramped Room | 65,27 | 121,77 | 56,50 | 58,73 | 54,27 |
| Forced Coordination | 13,97 | 24,80 | 10,83 | 31,27 | -9,60 |

### Kết luận thực nghiệm

Nếu mục tiêu là tối đa số lượt hoàn thành với bộ HProxy hiện tại, PPO-BC có kết quả trung bình cao hơn. SP vẫn đáng chọn làm mốc tốc độ trên lượt thắng và thể hiện lợi thế khi tự chơi ở các level đã giải được. Death rate đội gần tương đương. Trong 401 lượt thắng tăng thêm, chênh lệch số lượt hết giờ chiếm 384. Lỡ đồng bộ là một dấu hiệu nằm trong nhóm timeout, nên không cộng hai số này với nhau.

Ưu tiên kiểm chứng thêm seed ở L5, đánh giá với nhiều HProxy độc lập và gắn nhãn thủ công một mẫu timeout có cờ lẫn không cờ. Ở L6 cần kiểm tra đường tiếp cận nút trước khi chấm hỗ trợ. Ở L8 nên đo khoảng thời gian hai nhân vật cùng đứng đúng vùng và di chuyển đúng hướng trước khi kết luận lỗi nằm ở bước nào.

### Dữ liệu và tái lập

Nguồn chính là [bộ evaluation](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/d05da6e631a6588f4a236656a57f8662f2e8ca8e/fireboy_watergirl/results/coordination_evaluation), [training](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/d05da6e631a6588f4a236656a57f8662f2e8ca8e/fireboy_watergirl/results/formal_training), [Human–Human](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/d05da6e631a6588f4a236656a57f8662f2e8ca8e/fireboy_watergirl/human-data) và hai archive gốc trùng SHA-256 với validation.json. Trong gói phân tích, README hướng dẫn chạy hai notebook độc lập, giải thích mẫu số, cách đọc scope và bước kiểm tra lại trajectory khi có đầy đủ hai ZIP nguồn. Các số trong nội dung được tính trước khi làm tròn.
