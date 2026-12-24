# Ảnh hưởng của các điều chỉnh

Phân biệt bốn nguồn bằng chứng. Pilot cho biết cấu hình nào từng học được kỹ năng. Evaluation chính thức so sánh hai phương pháp ở checkpoint cuối. Đối chứng che thông tin thay đổi đầu vào của policy đã học. Replay giữ nguyên hành động và thay cách cộng điểm. Chỉ hai phép sau được chạy bổ sung cho báo cáo này.

### Kết quả pilot theo câu hỏi thiết kế

| Câu hỏi | Điều kiện đã chạy | Kết quả | Giới hạn |
|---|---|---|---|
| Chuyển trực tiếp sang platformer có đủ không? | 59 lượt chạy ban đầu gồm smoke và pilot, tổng 11.547.632 bước | Chưa vượt L1 ổn định | Các lượt chạy không cùng ngân sách |
| Khoảng cách tương đối có ích khi nhảy? | Bài nhảy giản lược, repeat 4, seed 0, khoảng 0,5 triệu tick | S1 tuyệt đối 0/200, S4 tương đối 186/200 stochastic | Bài giản lược chưa đo phối hợp hai vai |
| Có cần giữ vector chuyên biệt L1? | Native L1, 2 triệu tick, repeat 4 | Vector 18 chiều đạt 97%, bản tổng quát 664 đạt 80%, greedy cùng 100% | Bản tổng quát biểu diễn được cơ chế khác, chưa chắc tốt hơn trên L1 |
| Kỹ năng điều hướng có đủ để hoàn tất? | Native 5 triệu tick, seed 0, repeat 4 | L1/2/3 đạt 100/97/100%, L5/7 đều timeout 100% | Thành công ở cửa chéo chưa bảo đảm biết đổi lượt |
| Reward theo mốc giúp đến đâu? | C3, repeat 2, L7 | 95/100 lượt đạt mốc thang, 0/100 thắng | Chưa giải quyết chuỗi sau thang |
| Potential và điều khiển kết hợp? | P1 repeat 4, L5 ba seed. H1 repeat 2, 5 triệu tick, seed 0 | P1 đạt 4/0/0%. H1 đạt 49/50 stochastic ở L5 nhưng greedy 0/50, L1 stochastic 0% | Đổi nhiều yếu tố, chưa tách được tác động của reward |
| Một cấu hình H1N cho tám level? | Self-play, repeat 2, 2 triệu tick, seed 0, 50 lượt mỗi chế độ | Tỷ lệ thắng stochastic L1–8 lần lượt 100/96/100/0/14/0/0/100%. Greedy 100% ở L1/2/3/8 và 0% còn lại | Sàng lọc 10 lượt mỗi 500.000 tick. Ví dụ L5 dùng mốc 1 triệu. Formal giữ checkpoint cuối |

Lặp lại H1N trên bốn level cho kết quả stochastic trung bình ± SD ba seed lần lượt là L1 87,33 ± 18,58%, L3 100 ± 0%, L5 14 ± 6%, L8 81,33 ± 30,62%. L8 seed 0 đạt 100% nhưng seed 2 chỉ 46%. Pilot tự chơi đánh giá khả năng giải màn cùng bản sao. Không dùng trực tiếp làm kết quả với HProxy.

### Đối chứng có sẵn trên L1

Cùng seed 0, ngân sách 2 triệu tick và 50 lượt stochastic đánh giá độc lập ở checkpoint cuối. H1N bổ sung tiến độ điều hướng có dấu vào H1.

| Cấu hình | Thắng | Chết | Hết giờ |
|---|---:|---:|---:|
| H1, giữ 4 tick | 0/50 | 0/50 | 50/50 |
| H1N, giữ 4 tick | 38/50 | 12/50 | 0/50 |
| H1N, giữ 2 tick | 50/50 | 0/50 | 0/50 |

Ở repeat 4, khi có tín hiệu điều hướng tỷ lệ thắng tăng 76 đpt. Giữ H1N và giảm repeat còn 2 cho thêm 24 đpt. Cấu hình H1 repeat 2 chỉ có 10 lượt sàng lọc, không đủ để hoàn thiện thiết kế 2 × 2 tương ứng. Số lần ra quyết định cũng đổi theo repeat. Đây là cơ sở chọn giao diện thử nghiệm, chưa đủ xác định cấu hình tối ưu trên mọi level.

### Đối chứng mới trên L3 · PPO có nhạy với thông tin đồng đội?

Chọn L3 vì có cơ chế mở cửa chéo, không có hồ gây chết và đủ lượt thắng để quan sát suy giảm. Mỗi phương pháp dùng ba checkpoint cuối, hai vai PPO và 10 seed đánh giá mới 970000–970009. Mỗi trường hợp chạy hai lần với cùng seed, HProxy seed 3 và chính sách stochastic. Tổng cộng 120 cặp, 240 episode riêng. Đã kiểm tra mã nguồn và bảy bộ trọng số.

Ở điều kiện can thiệp, gán 0 cho sáu phần tử có chỉ số 9, 10, 17, 20, 21, 22 trong vector PPO tại mọi quyết định. Chúng mô tả tọa độ đồng đội, độ lệch ngang và dọc, trạng thái chạm đất và ở đích. HProxy vẫn quan sát bình thường. Kết quả sau khi hành động khác nhau được mô phỏng lại bằng engine native. Δ dưới đây bằng tỷ lệ khi che trừ tỷ lệ đầu vào đầy đủ.

| Phương pháp | Đầy đủ | Che thông tin | Thắng chuyển thua | Thua chuyển thắng | Δ | Δ Fire / Water |
|---|---:|---:|---:|---:|---:|---:|
| SP | 30/60 | 21/60 | 10 | 1 | −15,00 đpt | −33,33 / +3,33 |
| PPO-BC | 60/60 | 32/60 | 28 | 0 | −46,67 đpt | −36,67 / −56,67 |

![Số lượt thắng theo seed và điều kiện](figures/partner_observation.png)

**Tác động không đồng nhất.** PPO-BC ban đầu cùng đạt 20/20 ở mỗi seed. Khi che thông tin, seed 0, 1 và 2 còn 11, 19 và 2 lượt thắng. SP seed 1 vốn 0/20, nên không thể suy giảm thêm. Ở seed 2, SP vẫn 20/20 trong cả hai điều kiện. Việc so hai mức giảm thô chịu ảnh hưởng của mức ban đầu và hiệu ứng sàn.

**Bước nào bị ảnh hưởng?** Với PPO-BC, tỷ lệ bao phủ ID cơ chế trung bình chỉ giảm từ 97,5% xuống 92,5%. Số lượt cả hai từng chạm đích giảm từ 60 xuống 46. Trong 46 lượt này có 14 lượt không trùng thời điểm, còn 32 lượt thắng. Với SP, độ bao phủ giữ nguyên 66,67% nhưng số lượt cả hai từng tới đích giảm từ 40 xuống 30. Đo riêng việc bật cơ chế sẽ bỏ qua một phần quan trọng của sự suy giảm.

**Giới hạn suy luận.** Đặt nhiều biến bằng 0 có thể tạo trạng thái quan sát ngoài phân phối. Các dấu hiệu gián tiếp qua cửa và các cơ chế vẫn còn. Phép thử đo độ nhạy với thay đổi cụ thể của đầu vào, chưa xác định đặc trưng nào có tác dụng riêng, khả năng suy luận ý định hay hiệu quả huấn luyện lại khi bỏ đặc trưng. Kết quả 60/60 trong mẫu nhỏ này tách khỏi 585/600 lượt chính thức.

### Chấm lại reward trên sáu trajectory thực

Replay đối chiếu hash trajectory, hành động, vị trí hai vai, lý do kết thúc và reward từng tick với log chính thức. Sau đó loại từng thành phần khỏi tổng chưa chiết khấu, giữ nguyên quỹ đạo.

| Mẫu | Tổng gốc | Bỏ điều hướng | Bỏ tiến độ thế năng | Bỏ hợp tác | Chỉ thưởng kết thúc |
|---|---:|---:|---:|---:|---:|
| L3 PPO-BC thắng | 13,01 | 11,41 | 40,60 | 13,01 | 30 |
| L3 SP timeout | −180,92 | −181,61 | 9,69 | −180,92 | 0 |
| L4 PPO-BC chết | −7,61 | −8,25 | 1,14 | −7,61 | 0 |
| L5 PPO-BC thắng | 29,01 | 25,35 | 42,66 | 27,01 | 30 |
| L5 SP timeout | −194,74 | −198,11 | 10,37 | −194,74 | 0 |
| L8 PPO-BC timeout | −105,94 | −109,04 | 5,10 | −105,94 | 0 |

Khi Φ dương và gần như đứng yên, γΦ − Φ âm mỗi tick vì γ nhỏ hơn 1. Cộng thô qua lượt dài có thể tạo tổng âm lớn dù không có phạt timeout trực tiếp. Ví dụ L5 SP hết giờ vẫn nhận +2 cho hợp tác. Sáu mẫu được chọn để minh họa. Chấm lại không thay đổi xác suất thắng và không dự báo agent sẽ học thế nào nếu bỏ reward khi huấn luyện.

### Chất lượng mô hình người và các giả thuyết còn mở

Trong chẩn đoán baseline 30 epoch trước khi chọn lại, HProxy đạt 96,44% accuracy trên nhãn ổn định. Sao chép hành động ngay trước đó từ bản ghi đạt 96,52%. HProxy phát hiện đúng 0/164 thời điểm bắt đầu lệnh nhảy ở tick chẵn, BC là 0/124. Sao chép từ bản ghi chỉ là đối chứng offline. Khi ép lặp hai tick trên quỹ đạo ghi sẵn, 9/32 lượt thắng gốc còn thắng, 6 chết và 17 hết bản ghi trước khi kết thúc. Không xem các lượt hết bản ghi là timeout.

Pilot tăng trọng số chuyển trạng thái trên L1, L3, L6 với sáu model seed 0, 100 epoch, vẫn timeout cả 60 lượt greedy. Pilot thay cả hàm mục tiêu và ngân sách. Đối tác chính thức được chọn lại từ baseline. Không gán các số chẩn đoán trên cho từng HProxy cuối cùng. Trong đánh giá chính thức, HProxy + HProxy đạt 97% ở L3 và 92% ở L5 nhưng 0% ở L6–7. Chất lượng proxy có thể giới hạn tỷ lệ thắng trong các màn cần cả hai thực hiện đúng chuỗi. Mỗi màn chỉ có một proxy được chọn nên chưa tách được chất lượng proxy khỏi độ khó.

**Các thí nghiệm ưu tiên tiếp theo** gồm giữ checkpoint PPO và thay nhiều HProxy cùng level, đo thời điểm nhảy theo từng vai, cân số mẫu PPO song song với cân tick, huấn luyện lại H1/H1N × repeat 2/4 với nhiều seed và so che từng nhóm đặc trưng với giá trị thay thế hợp lệ. Cần đánh giá riêng trên người thật để kiểm tra giá trị đại diện của HProxy.

Nguồn gồm [chuỗi pilot](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/experiments/method_transfer/README.md), [chẩn đoán mô hình người](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/results/human_models/diagnostics/README.md), [pilot dự đoán thời điểm hành động](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/docs/method_transfer/human_event_aware_pilot.md) và bảng kết quả kèm mã chạy trong `ablation_results/`.
