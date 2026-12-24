# SP và PPO-BC phối hợp ra sao trên từng màn?

**8 màn Fireboy & Watergirl · 5 layout Overcooked · 3 seed huấn luyện · 2 vai hoặc vị trí**

Khi ghép HProxy, PPO-BC thắng thêm 401 lượt trên Fireboy & Watergirl. L3 đóng góp 282 lượt và L5 đóng góp 124. Gộp sáu màn còn lại, SP thắng 76/3.600 và PPO-BC thắng 71/3.600. Ở Overcooked, PPO-BC dẫn điểm trung bình trên bốn layout, nhưng chỉ dẫn ở cả hai vị trí trên ba layout.

**Đọc nhanh theo tình huống**

- [L3 · Hỏng ở cần gạt hay ở cửa đích](#l3--mirror-chambers)
- [L5 · Đã qua cổng nhưng vẫn thua](#l5--reference-temple-i--relay)
- [L8 · Khác biệt giữa tiếp cận và đồng bộ](#l8--team-synchronization)
- [Overcooked · Đảo vị trí làm thay đổi thứ hạng](#forced-coordination)

## Cách đọc kết quả

**SP** là PPO Self-play. **PPO-BC** là PPO học với đối tác BC đóng băng theo lịch huấn luyện. **HProxy** là mô hình hành vi dùng khi đánh giá. Hai phương pháp dùng cùng HProxy trong mỗi màn. Các bảng chính ghép PPO với HProxy. Dòng tự chơi và ghép BC dùng làm mốc đối chiếu. Không có người thật trong những lượt này.

**Mỗi màn** có 600 lượt cho mỗi phương pháp ghép HProxy, gồm ba seed huấn luyện × hai vai hoặc vị trí × 100 seed đánh giá. Khi ghép cặp kết quả, giữ nguyên bốn khóa này. Sau khi PPO hành động khác đi, quan sát và phản ứng của HProxy có thể khác. Mỗi seed chỉ tương ứng một lần huấn luyện của phương pháp trên màn. 600 lượt không đại diện cho 600 mô hình độc lập. Các chênh lệch mô tả bộ thử nghiệm hiện có.

**FWG** có 17.600 trajectory với 32.963.834 tick, trong đó 9.600 lượt thuộc so sánh chính. Mỗi lượt tối đa 3.600 tick ở 60 Hz. Một quyết định kéo dài tối đa hai tick. Cột thời gian chỉ tính các lượt thắng. “Từng tới” tính một lần mỗi lượt, không buộc hai nhân vật cùng tới một lúc. Hình lấy từ 39 mẫu đã kiểm tra bằng replay. Mốc bằng tọa độ là phép đo hình học. Số lượng ở hai mốc khác nhau không nhất thiết tạo thành tập con của nhau.

**Overcooked** có 7.500 bản ghi theo lượt, thêm 1.000 lượt của BC được báo cáo ở dạng tổng hợp. Mỗi lượt kéo dài 400 bước, mỗi súp giao thành công cho 20 điểm. Trắng điểm nghĩa là không giao được súp. Các file đánh giá này không ghi chuỗi hành động hoặc vị trí theo tick. Các đề xuất đo đường đi và bàn giao ở phần sau là giả thuyết cần kiểm tra. Không quy đổi điểm Overcooked thành tỷ lệ thắng FWG.

## Fireboy & Watergirl · Kết quả theo màn

| Màn | SP | PPO-BC | Δ thắng | Chỉ SP | Chỉ PPO-BC | Cả hai thắng | Cùng thua |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L1 | 3,17% | 3,50% | +2 | 15 | 17 | 4 | 564 |
| L2 | 5,17% | 6,67% | +9 | 21 | 30 | 10 | 539 |
| L3 | 50,50% | 97,50% | +282 | 8 | 290 | 295 | 7 |
| L4 | 3,33% | 1,67% | -10 | 12 | 2 | 8 | 578 |
| L5 | 11,83% | 32,50% | +124 | 3 | 127 | 68 | 402 |
| L6 | 0,00% | 0,00% | +0 | 0 | 0 | 0 | 600 |
| L7 | 0,00% | 0,00% | +0 | 0 | 0 | 0 | 600 |
| L8 | 1,00% | 0,00% | -6 | 6 | 0 | 0 | 594 |

Δ thắng lấy số lượt thắng của PPO-BC trừ SP. Bốn cột cuối chia 600 cặp theo kết quả. Cả hai thắng ở đây nghĩa là hai phương pháp cùng thắng ở một khóa đánh giá.

**Độ nhạy theo seed.** Qua tám màn, các seed 0, 1, 2 của SP thắng 130, 108, 212 lượt trên 1.600. PPO-BC thắng 210, 421, 220. Riêng seed 1 đóng góp 313/401 lượt chênh lệch. Bỏ seed 1 ở cả hai phương pháp, chênh lệch còn 88/3.200 lượt, tương đương 2,75 điểm phần trăm. Đây là kiểm tra độ nhạy, toàn bộ seed vẫn được giữ trong kết quả chính.

## L1 · Basic Navigation

### Vì sao hai đội gần bằng nhau dù PPO đi được rất khác nhau?

Mỗi nhân vật cần vượt hồ nguy hiểm với mình rồi cùng có mặt ở hai cửa. Fireboy gặp nước trước, Watergirl gặp dung nham sau. Không có công tắc để người còn lại mở đường.

**SP.** Trong 600 lượt, nhân vật PPO qua mốc ngang cuối hồ nguy hiểm 541 lần và chạm đích 376 lần. Trong số đó, 342 lượt nó rời vùng đích ít nhất một lần. HProxy chỉ chạm đích 33 lần và chết trong 557 lượt. Vì vậy, dù SP tự chơi thắng 300/300, ghép HProxy chỉ thắng 19. Số lượt rời đích cao còn phản ánh việc SP tới sớm và có nhiều thời gian di chuyển tiếp.

**PPO-BC.** PPO qua mốc cuối hồ 190 lượt và chạm đích 80 lượt. HProxy chạm đích 32 lượt, cả hai từng tới đích trong 27 lượt và thắng 21. Tỷ lệ thắng trong nhóm đã từng tới cả hai cửa là 21/27 so với 19/33 của SP. Đây là hai nhóm nhỏ được chọn sau khi chơi. Trung bình một lượt thắng mất 26,15 giây với PPO-BC và 12,05 giây với SP.

**Vai và đối tác.** Khi HProxy là Fireboy, nó chỉ tới cửa 4/300 lượt ở mỗi phương pháp. Khi HProxy là Watergirl, con số tăng lên 29 với SP và 28 với PPO-BC. Trong 423 lượt ghép SP và 390 lượt ghép PPO-BC, HProxy không phát lệnh nhảy suốt lượt. Lượt kết thúc sớm có thể rút ngắn cơ hội nhảy của cả hai.

**Đọc lại cùng tình huống.** Seed 2, PPO Fireboy, eval 810093. SP vào cửa ở tick 181–198. Watergirl đi phải trong 10 quyết định cuối, đến tick 355 mép phải thân vượt x=680 và chạm dung nham. Ở lượt PPO-BC, Watergirl chạm đích lần đầu tại tick 461 và hai nhân vật cùng ở đích tại tick 1.087. Cần kiểm tra tỷ lệ nhảy theo khoảng cách tới hồ của HProxy trước khi quy hai lượt thắng chênh lệch cho khả năng hỗ trợ.

| Tổ hợp | Lượt | Thắng | Tỷ lệ | Chết | Hết giờ | Giây khi thắng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP + HProxy | 600 | 19 | 3,17% | 567 | 14 | 12,05 |
| PPO-BC + HProxy | 600 | 21 | 3,50% | 570 | 9 | 26,15 |
| SP + SP | 300 | 300 | 100,00% | 0 | 0 | 3,20 |
| PPO-BC + BC | 600 | 37 | 6,17% | 557 | 6 | 15,19 |
| HProxy + HProxy | 100 | 1 | 1,00% | 99 | 0 | 32,62 |

| PPO ghép HProxy | S0 /100 | S1 /100 | S2 /100 | Thắng /300 | Chết /300 | Hết giờ /300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · Fireboy | 10 | 6 | 0 | 16 | 271 | 13 |
| SP · Watergirl | 1 | 2 | 0 | 3 | 296 | 1 |
| PPO-BC · Fireboy | 2 | 7 | 10 | 19 | 274 | 7 |
| PPO-BC · Watergirl | 0 | 2 | 0 | 2 | 296 | 2 |

**Thời gian trên 4 cặp cùng thắng.** SP trung bình 14,10 giây, PPO-BC 25,38 giây. Đợt kiểm tra riêng mô hình hành vi (50 lượt mỗi mô hình) ghi nhận BC seed 0 thắng 2/50 và HProxy seed 0 thắng 1/50.

[Xem hình trajectory L1](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/level_01_trajectories.png) · [Chuỗi lệnh hai vai](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/joint_actions.csv) · [Cấu hình màn](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/game/levels/level_01.json)

## L2 · Independent Routes

### Đi tới cửa rồi vẫn có thể chết

Hai nhân vật xuất phát đối diện, đi qua các bậc quanh vùng acid. Điều kiện thắng xét cùng tick. Một lần chạm cửa chưa kết thúc lượt nếu đối tác vẫn ở xa.

**SP.** PPO từng đến đích 585/600 lượt, HProxy chỉ 35. Cả 103 lần nhân vật PPO chết đều xảy ra khi PPO điều khiển Watergirl. Trong đó 101 lần đã từng tới cửa. Fireboy do SP điều khiển không chết lần nào. Đây là một rủi ro rất cụ thể sau khi tới đích, bên cạnh khó khăn của HProxy trên đường đi.

**PPO-BC.** PPO tới đích 569 lượt. Trong 33 lần PPO chết, 16 là Fireboy và 17 là Watergirl, 31 lần xảy ra sau khi từng tới đích. Số lượt HProxy chết lại tăng từ 466 lên 523, trong đó chạm acid tăng từ 447 lên 491. Một lượt dừng ngay khi có người chết, nên việc một vai sống lâu hơn có thể làm lộ rủi ro của vai kia. Tổng số lượt kết thúc do chết chỉ giảm 13.

**Đọc lại cùng tình huống.** Seed 0, PPO Watergirl, eval 810031. SP tới cửa tại tick 87–104. Chín lệnh cuối đều đi trái, Watergirl rơi xuống acid ở tick 173. PPO-BC tới lần đầu ở tick 95 và có mặt khi Fireboy tới ở tick 517. Dữ liệu này chỉ xác nhận hai mốc có mặt.

**Kiểm tra tiếp.** So sánh chính sách gốc với một can thiệp giữ vị trí khi đã đứng an toàn trong cửa. Chỉ áp dụng khi nhân vật có thể dừng và đối tác chưa về. Theo dõi riêng tử vong sau chạm đích, thời gian chờ và số lượt thắng. Trong 10 cặp cả hai phương pháp đều thắng, thời gian trung bình gần nhau hơn hẳn so với khi tính trên toàn bộ lượt thắng riêng.

| Tổ hợp | Lượt | Thắng | Tỷ lệ | Chết | Hết giờ | Giây khi thắng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP + HProxy | 600 | 31 | 5,17% | 569 | 0 | 5,95 |
| PPO-BC + HProxy | 600 | 40 | 6,67% | 556 | 4 | 9,53 |
| SP + SP | 300 | 300 | 100,00% | 0 | 0 | 1,44 |
| PPO-BC + BC | 600 | 19 | 3,17% | 575 | 6 | 5,34 |
| HProxy + HProxy | 100 | 1 | 1,00% | 99 | 0 | 10,02 |

| PPO ghép HProxy | S0 /100 | S1 /100 | S2 /100 | Thắng /300 | Chết /300 | Hết giờ /300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · Fireboy | 6 | 0 | 0 | 6 | 294 | 0 |
| SP · Watergirl | 8 | 10 | 7 | 25 | 275 | 0 |
| PPO-BC · Fireboy | 1 | 6 | 5 | 12 | 288 | 0 |
| PPO-BC · Watergirl | 11 | 5 | 12 | 28 | 268 | 4 |

**Thời gian trên 10 cặp cùng thắng.** SP trung bình 4,78 giây, PPO-BC 4,57 giây. Đợt kiểm tra riêng mô hình hành vi (50 lượt mỗi mô hình) ghi nhận BC seed 0 thắng 0/50 và HProxy seed 2 thắng 0/50.

[Xem hình trajectory L2](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/level_02_trajectories.png) · [Chuỗi lệnh hai vai](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/joint_actions.csv) · [Cấu hình màn](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/game/levels/level_02.json)

## L3 · Mirror Chambers

### Cùng một mô hình có thể hỏng ở hai khâu khác nhau

Fireboy bật cần trái mở cổng phải cho Watergirl. Watergirl bật cần phải mở cổng trái cho Fireboy. Sau khi giúp nhau qua cổng, cả hai còn phải trùng thời điểm ở cửa đích.

**SP.** Seed 0 thắng 100/100 khi điều khiển Fireboy và 3/100 khi điều khiển Watergirl. Trong cả 97 lượt thua của Watergirl, cả hai đã từng tới đích nhưng khác lúc. Seed 1 thua cả 200 lượt. PPO không vào vùng cần của mình trong khi HProxy vẫn kích hoạt cần bên kia đủ 200 lượt. SP tự chơi seed 1 cũng không thắng trong cả 10 đợt kiểm tra huấn luyện, mỗi đợt 10 lượt. Seed 2 lại thắng 200/200. Gộp cả ba thành 50,5% sẽ che khuất cả hai kiểu lỗi.

**PPO-BC.** PPO bật đúng cần 600/600, HProxy bật cần 595 lượt. Cả hai từng qua cổng và tới đích trong 589 lượt, chỉ bốn lượt trong nhóm này hết giờ. PPO điều khiển Fireboy thắng 99/100 ở từng seed. Watergirl thắng 97, 97, 94. HProxy tự ghép đã thắng 97/100 và PPO-BC ghép BC thắng 576/600. Điểm đáng chú ý là kết quả vẫn cao khi thay đối tác và đảo vai.

**Hai tình huống phân biệt được lỗi.** Seed 0, Watergirl, eval 810001. Cả hai đội bật cần ở tick 23 và 138. Fireboy tới cửa ở tick 313. SP Watergirl chỉ ở cửa trong tick 159–176, PPO-BC Watergirl ở cửa trong tick 308–313 và thắng. Seed 1, Fireboy, eval 810098 lại khác. SP không vượt x=75 sau bước đầu, mười quyết định cuối đều nhảy trái. HProxy bật cần ở tick 155 ở cả hai lượt. PPO-BC bật cần còn lại ở tick 220 và thắng ở tick 305.

**Kiểm tra tiếp.** Với seed 0 đo hành vi sau khi chạm cửa. Với seed 1 đo khả năng tiếp cận cần ngay ở self-play. Chỉ điều chỉnh thời gian chờ sẽ bỏ sót 200 thất bại của seed 1.

| Tổ hợp | Lượt | Thắng | Tỷ lệ | Chết | Hết giờ | Giây khi thắng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP + HProxy | 600 | 303 | 50,50% | 0 | 297 | 4,41 |
| PPO-BC + HProxy | 600 | 585 | 97,50% | 0 | 15 | 7,39 |
| SP + SP | 300 | 200 | 66,67% | 0 | 100 | 1,35 |
| PPO-BC + BC | 600 | 576 | 96,00% | 0 | 24 | 5,75 |
| HProxy + HProxy | 100 | 97 | 97,00% | 0 | 3 | 12,84 |

| PPO ghép HProxy | S0 /100 | S1 /100 | S2 /100 | Thắng /300 | Chết /300 | Hết giờ /300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · Fireboy | 100 | 0 | 100 | 200 | 0 | 100 |
| SP · Watergirl | 3 | 0 | 100 | 103 | 0 | 197 |
| PPO-BC · Fireboy | 99 | 99 | 99 | 297 | 0 | 3 |
| PPO-BC · Watergirl | 97 | 97 | 94 | 288 | 0 | 12 |

**Thời gian trên 295 cặp cùng thắng.** SP trung bình 4,27 giây, PPO-BC 7,13 giây. Đợt kiểm tra riêng mô hình hành vi (50 lượt mỗi mô hình) ghi nhận BC seed 0 thắng 44/50 và HProxy seed 3 thắng 45/50.

[Xem hình trajectory L3](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/level_03_trajectories.png) · [Chuỗi lệnh hai vai](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/joint_actions.csv) · [Cấu hình màn](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/game/levels/level_03.json)

## L4 · Reservoir Split

### Vị trí hồ khiến hai vai gặp khó ở những thời điểm khác nhau

Cần đỏ nằm trên vùng dung nham x=260–345, cần xanh trên vùng nước x=490–575. Fireboy có thể tiếp cận cần đỏ rồi mới phải vượt nước. Watergirl cần vượt dung nham trước khi đến cần xanh. Cổng AND cần cả hai cần hoạt động. Cơ chế kiểm tra chủ sở hữu, nên đi qua vị trí cần khác màu chưa chứng minh kéo nhầm cần.

**SP.** Chỉ seed 1 thắng. Khi PPO là Watergirl ở seed 0 và 2, nó không vào vùng cần xanh lần nào trong 200 lượt và 193 lượt không phát lệnh nhảy. Sang seed 1, nó kích hoạt cần 98/100 lượt nhưng chỉ thắng 15. Trên cả hai vai, hai cần từng được bật trong 102 lượt, cả hai qua cổng trong 23 lượt và thắng 20.

**PPO-BC.** Cũng chỉ seed 1 thắng. Watergirl của seed 0 và 2 không vào vùng cần trong 200 lượt, 198 lượt không phát lệnh nhảy. Seed 1 bật cần xanh 58/100 và thắng 7. Hai cần từng được bật 69 lượt, cả hai qua cổng 11 lượt, thắng 10. Số lần nhân vật PPO chết thấp hơn SP (28 so với 111), nhưng HProxy chết nhiều hơn (553 so với 478). Có thể hai vai cùng chết, vì vậy không cộng hai cột để suy ra số lượt chết.

**Đổi vai.** HProxy làm Watergirl chỉ bật cần của mình 11/300 khi ghép SP và 15/300 khi ghép PPO-BC. So với tỷ lệ bật cần của PPO Watergirl seed 1, đây là lý do phải tách vai khi kiểm tra đường đến cần. Hai cần từng bật có thể xảy ra ở các tick khác nhau.

**Đọc lại cùng tình huống.** Seed 1, Watergirl, eval 810032. Đội SP bật cần xanh tại tick 70, cần đỏ tại tick 100 và thắng tại tick 1.694. Đội PPO-BC chỉ bật cần đỏ tại tick 100, Fireboy do HProxy điều khiển chạm nước ở tick 193. Va chạm là nguyên nhân kết thúc trực tiếp. Cần kiểm tra thêm thời điểm nhảy của từng vai trước hồ.

| Tổ hợp | Lượt | Thắng | Tỷ lệ | Chết | Hết giờ | Giây khi thắng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP + HProxy | 600 | 20 | 3,33% | 578 | 2 | 17,81 |
| PPO-BC + HProxy | 600 | 10 | 1,67% | 581 | 9 | 14,31 |
| SP + SP | 300 | 100 | 33,33% | 198 | 2 | 3,09 |
| PPO-BC + BC | 600 | 23 | 3,83% | 537 | 40 | 8,21 |
| HProxy + HProxy | 100 | 1 | 1,00% | 99 | 0 | 31,95 |

| PPO ghép HProxy | S0 /100 | S1 /100 | S2 /100 | Thắng /300 | Chết /300 | Hết giờ /300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · Fireboy | 0 | 5 | 0 | 5 | 295 | 0 |
| SP · Watergirl | 0 | 15 | 0 | 15 | 283 | 2 |
| PPO-BC · Fireboy | 0 | 3 | 0 | 3 | 294 | 3 |
| PPO-BC · Watergirl | 0 | 7 | 0 | 7 | 287 | 6 |

**Thời gian trên 8 cặp cùng thắng.** SP trung bình 15,87 giây, PPO-BC 15,83 giây. Đợt kiểm tra riêng mô hình hành vi (50 lượt mỗi mô hình) ghi nhận BC seed 0 thắng 2/50 và HProxy seed 0 thắng 0/50.

[Xem hình trajectory L4](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/level_04_trajectories.png) · [Chuỗi lệnh hai vai](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/joint_actions.csv) · [Cấu hình màn](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/game/levels/level_04.json)

## L5 · Reference Temple I – Relay

### Bàn giao qua cổng và chờ ở đích là hai kỹ năng khác nhau

Một người giữ nút trước cổng. Người qua trước đạp nút sau để đồng đội đi tiếp. Khi tới hai cửa, cả hai phải cùng ở trong vùng đích. Mỗi lượt có thể có nhiều lần hỗ trợ.

**SP.** Nút trước từng bật trong cả 600 lượt, nút sau trong 312 lượt. Cả hai qua cổng trong 241 lượt và từng tới đích trong 224 lượt, nhưng 153 lượt trong số đó hết giờ. Trong nhóm này chỉ 71/224 lượt hoàn tất. Seed 0 có 23/200 lượt bật nút sau và không có lượt cả hai tới đích. Seed 2 có 79 lượt cả hai từng tới đích nhưng chỉ thắng 3. Hai seed này cần hai cách sửa khác nhau.

**PPO-BC.** Nút sau từng bật trong 426 lượt, cả hai qua cổng trong 207 lượt. Trong 196 lượt cả hai tới đích, đội thắng 195. Toàn bộ 195 lượt thắng đều thuộc seed 1. Ở seed 0 và 2, riêng PPO qua cổng 96 và 62 lượt nhưng không chạm đích lần nào trong 400 lượt. Ở seed 2, có 33 lượt PPO đã qua x=630 rồi lùi về x≤570. Nếu bỏ seed 1, SP thắng 3/400 còn PPO-BC thắng 0/400.

**Đọc lại cùng tình huống.** Seed 1, Watergirl, eval 810092. Cả hai đội có hỗ trợ tại tick 206 và 239, nút sau bật ở tick 224. Fireboy tới đích tại tick 325. Watergirl SP đã rời cửa sau khoảng 293–310, sớm 15 tick so với lúc Fireboy tới. PPO-BC chạm cửa muộn hơn, ở đó từ tick 311 đến 325 và thắng. Chiều ngược lại xuất hiện tại seed 2, Watergirl, eval 810023. SP thắng ở tick 599. Với PPO-BC, có hỗ trợ ở tick 142 nhưng chỉ HProxy tới đích.

**Theo dõi trong huấn luyện.** Khi ghép BC, PPO-BC seed 0 đạt 25/40 tại 1 triệu tick, seed 2 đạt 23/40 tại 2 triệu. Cả hai về 0 từ mốc 2,5 triệu đến cuối. Seed 1 đi từ 0/40 tại 3 triệu lên 184/200 tại 5 triệu. Cần đánh giá lại nhiều checkpoint trên một tập validation cố định, giữ riêng HProxy dùng cho kiểm tra cuối. Chưa có đối chứng để quy sự suy giảm cho reward.

| Tổ hợp | Lượt | Thắng | Tỷ lệ | Chết | Hết giờ | Giây khi thắng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP + HProxy | 600 | 71 | 11,83% | 0 | 529 | 4,94 |
| PPO-BC + HProxy | 600 | 195 | 32,50% | 0 | 405 | 8,50 |
| SP + SP | 300 | 80 | 26,67% | 0 | 220 | 3,50 |
| PPO-BC + BC | 600 | 181 | 30,17% | 0 | 419 | 6,90 |
| HProxy + HProxy | 100 | 92 | 92,00% | 0 | 8 | 22,29 |

| PPO ghép HProxy | S0 /100 | S1 /100 | S2 /100 | Thắng /300 | Chết /300 | Hết giờ /300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · Fireboy | 0 | 13 | 0 | 13 | 0 | 287 |
| SP · Watergirl | 0 | 55 | 3 | 58 | 0 | 242 |
| PPO-BC · Fireboy | 0 | 99 | 0 | 99 | 0 | 201 |
| PPO-BC · Watergirl | 0 | 96 | 0 | 96 | 0 | 204 |

**Thời gian trên 68 cặp cùng thắng.** SP trung bình 4,77 giây, PPO-BC 7,83 giây. Đợt kiểm tra riêng mô hình hành vi (50 lượt mỗi mô hình) ghi nhận BC seed 0 thắng 24/50 và HProxy seed 3 thắng 45/50.

[Xem hình trajectory L5](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/level_05_trajectories.png) · [Chuỗi lệnh hai vai](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/joint_actions.csv) · [Cấu hình màn](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/game/levels/level_05.json)

## L6 · Loopback Temple

### Cả hai phương pháp dừng trước khi có cơ hội phối hợp

Đường leo đổi hướng qua bậc phải, sàn dưới, bậc trái rồi sàn giữa. Nút đầu ở độ cao y=707–715. Trục y giảm khi nhân vật đi lên. Phép đo bên dưới ghi nhận bàn chân chạm đúng độ cao mặt bậc và thân chồng lấn theo trục x.

**SP.** PPO chưa chạm bậc phải (x=1.530–1.630, y=1.030) hoặc sàn dưới y=925 trong bất kỳ lượt nào. HProxy chạm bậc phải 582 lần, sàn dưới 126 lần và bậc trái 3 lần. Không ai chạm sàn giữa y=715. 93 lượt chết đều là HProxy, còn lại 507 lượt hết giờ. Có 402 lượt hết giờ với dấu hiệu đi xa rồi quay về gần vị trí cũ trong đoạn cuối.

**PPO-BC.** PPO cũng có 0/600 lần chạm bậc phải và sàn dưới. HProxy lần lượt đạt 574, 111, 3 và 0 ở bốn mốc. Có 82 lượt HProxy chết và 518 lượt hết giờ, 437 lượt có dấu hiệu đi vòng. Cả hai PPO đều có phát lệnh nhảy trong mọi lượt. Cần đo vị trí giậm nhảy và điểm rơi. Số lần chết bằng 0 của PPO đi cùng mức tiếp cận địa hình rất thấp.

**Hai ví dụ riêng.** Seed 0, PPO Fireboy. Ở eval 810002, SP kết thúc tại (610, 1.093), HProxy tại (1.615, 988). Mười lệnh cuối của SP đều chứa nhảy. Ở eval 810000, PPO-BC kết thúc tại (1.030, 1.070), HProxy tại (1.645, 1.093). Cả hai lượt đều hết 3.600 tick mà chưa kích hoạt cơ chế.

**Kiểm tra tiếp.** Replay theo kịch bản trong bộ kiểm thử level đã hoàn tất trong 2.449 bước. Nên so vị trí và vận tốc ở lần nhảy lên bậc phải với replay này, rồi thử bắt đầu từ sàn dưới để kiểm tra riêng kỹ năng leo tiếp. Chưa có bằng chứng trực tiếp để chấm lỗi từ chối hỗ trợ ở nút.

| Tổ hợp | Lượt | Thắng | Tỷ lệ | Chết | Hết giờ | Giây khi thắng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP + HProxy | 600 | 0 | 0,00% | 93 | 507 | — |
| PPO-BC + HProxy | 600 | 0 | 0,00% | 82 | 518 | — |
| SP + SP | 300 | 0 | 0,00% | 0 | 300 | — |
| PPO-BC + BC | 600 | 0 | 0,00% | 61 | 539 | — |
| HProxy + HProxy | 100 | 0 | 0,00% | 21 | 79 | — |

| PPO ghép HProxy | S0 /100 | S1 /100 | S2 /100 | Thắng /300 | Chết /300 | Hết giờ /300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · Fireboy | 0 | 0 | 0 | 0 | 46 | 254 |
| SP · Watergirl | 0 | 0 | 0 | 0 | 47 | 253 |
| PPO-BC · Fireboy | 0 | 0 | 0 | 0 | 49 | 251 |
| PPO-BC · Watergirl | 0 | 0 | 0 | 0 | 33 | 267 |

**Không có cặp cùng thắng** để so thời gian hoàn thành. Đợt kiểm tra riêng mô hình hành vi (50 lượt mỗi mô hình) ghi nhận BC seed 0 thắng 0/50 và HProxy seed 4 thắng 0/50.

[Xem hình trajectory L6](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/level_06_trajectories.png) · [Chuỗi lệnh hai vai](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/joint_actions.csv) · [Cấu hình màn](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/game/levels/level_06.json)

## L7 · Central Lift

### Thang lên đỉnh thường xuyên nhưng hiếm khi có người ở trên

Đội cần điều khiển thang, tiếp cận các sàn bên rồi lên tầng trên để thực hiện phần chuyển tiếp qua cửa. Tách ba sự kiện gồm thang tới đỉnh, nhân vật chạm thang khi thang đang lên và nhân vật có mặt trên thang lúc ở đỉnh.

**SP.** Thang tới đỉnh 593/600 lượt. PPO chạm mặt thang 119 lượt, chạm khi thang đi lên 11 lượt và có mặt ở đỉnh 3 lượt. HProxy không chạm thang khi đang lên hoặc tại đỉnh. PPO chạm sàn bên y=875 trong hai lượt, HProxy trong 0 lượt. Không có lượt hỗ trợ được bộ đo xác nhận.

**PPO-BC.** Thang tới đỉnh 596/600 lượt. PPO chạm mặt thang 227 lượt và chạm lúc đang lên 67 lượt, gồm 52 lần khi điều khiển Fireboy. Tại đỉnh chỉ có 2 lượt PPO và 4 lượt HProxy. PPO chạm sàn bên 9 lượt, HProxy 3. Chỉ hai lượt có hỗ trợ được xác nhận. Không nhân vật nào của hai phương pháp chạm được sàn trên y=665. Các lượt chạm ở từng mốc có thể khác nhau, nên chưa thể suy ra xác suất đi trọn chuyến từ các tổng này.

**Hai ví dụ riêng.** Seed 1, PPO Watergirl. SP eval 810088 bật cần thấp ở tick 113 rồi hết giờ. PPO-BC eval 810066 bật cần thấp tại tick 212, có hỗ trợ thang ở tick 914, bật cần cao tại tick 1.780 nhưng chưa qua cửa tầng trên. HProxy tự ghép cũng có 11/100 lượt hỗ trợ mà không thắng.

**Kiểm tra tiếp.** Đối chiếu từng chuyến thang với replay đã hoàn tất trong 1.400 bước. Ghi thêm lúc bước lên, rời mặt thang, tiếp đất và vị trí đối tác khi điều khiển cần. Các dấu hiệu hiện có chưa phân biệt một cú nhảy sớm với việc đánh mất tiếp xúc khi thang di chuyển.

| Tổ hợp | Lượt | Thắng | Tỷ lệ | Chết | Hết giờ | Giây khi thắng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP + HProxy | 600 | 0 | 0,00% | 1 | 599 | — |
| PPO-BC + HProxy | 600 | 0 | 0,00% | 2 | 598 | — |
| SP + SP | 300 | 0 | 0,00% | 4 | 296 | — |
| PPO-BC + BC | 600 | 0 | 0,00% | 6 | 594 | — |
| HProxy + HProxy | 100 | 0 | 0,00% | 2 | 98 | — |

| PPO ghép HProxy | S0 /100 | S1 /100 | S2 /100 | Thắng /300 | Chết /300 | Hết giờ /300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · Fireboy | 0 | 0 | 0 | 0 | 0 | 300 |
| SP · Watergirl | 0 | 0 | 0 | 0 | 1 | 299 |
| PPO-BC · Fireboy | 0 | 0 | 0 | 0 | 0 | 300 |
| PPO-BC · Watergirl | 0 | 0 | 0 | 0 | 2 | 298 |

**Không có cặp cùng thắng** để so thời gian hoàn thành. Đợt kiểm tra riêng mô hình hành vi (50 lượt mỗi mô hình) ghi nhận BC seed 0 thắng 0/50 và HProxy seed 3 thắng 0/50.

[Xem hình trajectory L7](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/level_07_trajectories.png) · [Chuỗi lệnh hai vai](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/joint_actions.csv) · [Cấu hình màn](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/game/levels/level_07.json)

## L8 · Team Synchronization

### SP đến khác lúc, PPO-BC chưa tới cần chung

Sau cổng AND, hai người phải đồng thời chạm vùng cần chung và cùng tác động đúng hướng. Khi mở được cổng cuối, đội vẫn phải về đích đồng thời.

**SP.** Tự chơi thắng đủ 300/300. Với HProxy, cổng đầu mở hết trong 588 lượt, cả hai từng vào vùng cần trong 585 lượt. Chỉ 10 lượt có chung tick, cả 10 bật được cần. Sáu lượt thắng đều là PPO Watergirl. Bốn lượt còn lại đều là PPO Fireboy và lệch ở cửa đích. Trong 575 lượt khác thời điểm, trung vị khoảng cách gần nhất giữa hai lần có mặt là 57 tick (0,95 giây). Có 191 lượt cách nhau tối đa 30 tick. Đây là số cơ hội đáng thử giữ vị trí, không đảm bảo sẽ thêm 191 lượt thắng.

**PPO-BC.** Cổng đầu mở hết trong 587 lượt và PPO vượt mốc x=700 trong 574 lượt. Tuy nhiên x lớn nhất của PPO chỉ là 865. Để thân rộng 30 chạm vùng bắt đầu ở x=925 cần x>895. HProxy vào vùng trong 584 lượt, PPO không vào lần nào ở cả sáu tổ hợp vai và seed. Ghép BC cũng cho 0/600 lần PPO vào vùng. Cần kiểm tra đường đi sau cổng trước khi tối ưu thời điểm chờ.

**Đối chứng và ví dụ.** HProxy tự ghép có 93/100 lượt cả hai từng vào vùng, 90 cùng lúc, 48 bật cần và 34 thắng. Seed 0, PPO Watergirl, eval 810073. SP cùng Fireboy bật cần tại tick 166, thắng tick 253. PPO-BC chỉ đạt x=750 dù Fireboy đã vào vùng ở tick 166. Trong một lượt SP thất bại khác, seed 0, Fireboy, eval 810028, Fireboy vào vùng tick 303–319 còn Watergirl tới lần đầu ở tick 430.

**Trong huấn luyện có hai bước suy giảm.** PPO-BC seed 2 với BC ở 4 triệu tick bật cần chung 37/40 và thắng 21/40. Tại 4,5 triệu, vẫn bật 37/40 nhưng thắng 0/40. Đến 5 triệu, không còn lần bật nào trong 200 lượt. Seed 0 từng thắng 26/40 tại 1,5 triệu. Cần kiểm tra checkpoint trung gian theo thứ tự tiếp cận, đồng bộ, qua cổng và về đích. Các mốc ghép BC chưa xác nhận checkpoint cũ sẽ thắng với HProxy.

| Tổ hợp | Lượt | Thắng | Tỷ lệ | Chết | Hết giờ | Giây khi thắng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP + HProxy | 600 | 6 | 1,00% | 0 | 594 | 4,18 |
| PPO-BC + HProxy | 600 | 0 | 0,00% | 0 | 600 | — |
| SP + SP | 300 | 300 | 100,00% | 0 | 0 | 4,15 |
| PPO-BC + BC | 600 | 0 | 0,00% | 0 | 600 | — |
| HProxy + HProxy | 100 | 34 | 34,00% | 0 | 66 | 34,05 |

| PPO ghép HProxy | S0 /100 | S1 /100 | S2 /100 | Thắng /300 | Chết /300 | Hết giờ /300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · Fireboy | 0 | 0 | 0 | 0 | 0 | 300 |
| SP · Watergirl | 2 | 2 | 2 | 6 | 0 | 294 |
| PPO-BC · Fireboy | 0 | 0 | 0 | 0 | 0 | 300 |
| PPO-BC · Watergirl | 0 | 0 | 0 | 0 | 0 | 300 |

**Không có cặp cùng thắng** để so thời gian hoàn thành. Đợt kiểm tra riêng mô hình hành vi (50 lượt mỗi mô hình) ghi nhận BC seed 0 thắng 20/50 và HProxy seed 4 thắng 16/50.

[Xem hình trajectory L8](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/level_08_trajectories.png) · [Chuỗi lệnh hai vai](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays/joint_actions.csv) · [Cấu hình màn](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/game/levels/level_08.json)

## Overcooked · Kết quả theo layout

| Layout | Điểm SP | Điểm PPO-BC | Δ điểm | SP trắng /600 | PPO-BC trắng /600 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cramped Room | 65,27 | 121,77 | 56,50 | 106 | 5 |
| Asymmetric Advantages | 115,93 | 106,07 | -9,87 | 47 | 16 |
| Coordination Ring | 83,10 | 100,07 | 16,97 | 19 | 4 |
| Forced Coordination | 13,97 | 24,80 | 10,83 | 309 | 279 |
| Counter Circuit | 11,47 | 50,73 | 39,27 | 345 | 121 |

Vị trí 1 là PPO đứng trước trong thứ tự người chơi (ppo_first), vị trí 2 là HProxy đứng trước (partner_first). Mỗi dòng vị trí gồm 300 lượt. Cột súp khi có giao chỉ tính lượt có ít nhất một món được giao. Mốc BC thay PPO bằng BC ở cùng vị trí. Các seed là 0, 1 và 2, không thay thế seed có điểm thấp.

## Cramped Room

### Seed tốt nhất khi tự chơi lại yếu nhất khi đổi đối tác

**SP.** Cùng một checkpoint seed 1 đạt 236,6 điểm khi tự chơi, cao nhất trong ba seed. Khi ghép HProxy chỉ còn 23,2 điểm, thấp nhất nhóm. 94/200 lượt không giao được súp, so với 10 và 2 ở seed 0 và 2. Tách vị trí cũng thấy vấn đề ở cả hai phía, với trung bình 0,84 và 1,48 súp. Điểm tự chơi cao không dự báo chắc chắn khả năng đổi đối tác trong căn bếp này.

**PPO-BC.** Trung bình 121,77 điểm, cao hơn SP ở cả sáu tổ hợp seed và vị trí. Cả năm lượt trắng điểm đều thuộc seed 0. Ngay cả khi chỉ tính lượt có giao súp, đội vẫn giao trung bình 6,14 so với 3,96 của SP. Lợi thế xuất hiện ở cả việc giao được món đầu tiên và tổng sản lượng khi đã giao được món.

**Đối chứng.** BC ghép HProxy đạt 77,7 điểm, cao hơn trung bình SP. Bỏ seed 1, SP còn 86,3 và PPO-BC còn 116,65. Thứ hạng giữa SP và BC thay đổi, còn PPO-BC vẫn dẫn. Muốn kiểm tra giả thuyết hai đầu bếp cản đường nhau trong không gian chật, cần log ô đứng, lệnh di chuyển bị chặn và thời điểm giao món đầu.

| PPO · vị trí | Điểm S0 | Điểm S1 | Điểm S2 | Gộp | Trắng /300 | Súp khi có giao |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · 1 | 74,8 | 16,8 | 94,8 | 62,13 | 67 | 4,00 |
| SP · 2 | 83,4 | 29,6 | 92,2 | 68,40 | 39 | 3,93 |
| PPO-BC · 1 | 98,2 | 134,0 | 130,4 | 120,87 | 1 | 6,06 |
| PPO-BC · 2 | 102,2 | 130,0 | 135,8 | 122,67 | 4 | 6,22 |

**Điểm đối chiếu.** SP tự chơi theo seed 0, 1, 2 lần lượt đạt 221,8, 236,6, 232,2 (gộp 230,20). BC ở vị trí 1 đạt 76,2, ở vị trí 2 đạt 79,2.

| Vị trí | SP hơn | Bằng | PPO-BC hơn | Súp SP / PPO-BC phổ biến nhất | Ví dụ seed · eval |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 35 | 26 | 239 | 0 / 8 (18 cặp) | 1 · 20261202 |
| 2 | 42 | 25 | 233 | 4 / 7 (17 cặp) | 0 · 20261203 |

## Asymmetric Advantages

### Đổi vị trí làm đảo chiều phương pháp dẫn đầu

**SP.** Khi PPO ở vị trí 1, đội đạt 132,73 điểm dù có 45/300 lượt không giao súp. Trong 255 lượt có giao, trung bình đạt 7,81 súp. Khi PPO ở vị trí 2, chỉ hai lượt trắng điểm nhưng trung bình giảm còn 99,13 điểm. Sản lượng cao trong những lượt thuận lợi bù được nhiều lượt thất bại ở vị trí 1.

**PPO-BC.** Ở vị trí 1, đội đạt 93,27 điểm, 16 lượt trắng điểm và 4,93 súp mỗi lượt có giao. Vị trí 2 đạt 118,87 điểm và giao được ít nhất một súp trong cả 300 lượt. SP dẫn ở vị trí 1 và PPO-BC dẫn ở vị trí 2 trong từng seed. Nếu ưu tiên hạn chế lượt trắng điểm, PPO-BC có lợi thế ở cả hai vị trí.

**Đối chứng.** BC cùng HProxy cũng lệch mạnh theo vị trí (53,8 và 101,4). Nếu tỷ lệ PPO ở vị trí 1 thay đổi, thứ hạng trung bình có thể đảo. Từ hai trung bình quan sát, điểm hòa theo trọng số nằm gần 33,3% lượt ở vị trí 1. Đây là phép tính lại trọng số. Cần log các lần lấy nguyên liệu, nấu và giao theo người để xác định công đoạn nào tạo khác biệt.

| PPO · vị trí | Điểm S0 | Điểm S1 | Điểm S2 | Gộp | Trắng /300 | Súp khi có giao |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · 1 | 131,2 | 145,6 | 121,4 | 132,73 | 45 | 7,81 |
| SP · 2 | 92,2 | 101,8 | 103,4 | 99,13 | 2 | 4,99 |
| PPO-BC · 1 | 80,8 | 93,6 | 105,4 | 93,27 | 16 | 4,93 |
| PPO-BC · 2 | 111,6 | 132,0 | 113,0 | 118,87 | 0 | 5,94 |

**Điểm đối chiếu.** SP tự chơi theo seed 0, 1, 2 lần lượt đạt 437,4, 430,6, 441,8 (gộp 436,60). BC ở vị trí 1 đạt 53,8, ở vị trí 2 đạt 101,4.

| Vị trí | SP hơn | Bằng | PPO-BC hơn | Súp SP / PPO-BC phổ biến nhất | Ví dụ seed · eval |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 187 | 16 | 97 | 0 / 6 (9 cặp) | 0 · 20261268 |
| 2 | 112 | 31 | 157 | 1 / 1 (10 cặp) | 0 · 20261222 |

## Coordination Ring

### Lợi thế vẫn còn sau khi loại các lượt không giao được súp

**SP.** Tự chơi trung bình 184,6 điểm, ghép HProxy còn 83,1. Có 581/600 lượt giao được súp. Trong nhóm đã giao được, trung bình 4,29 súp. Từ seed 0 đến seed 2, điểm tăng 74,2 lên 89,9 nhưng số lượt trắng điểm cũng tăng từ 2 lên 10. Cần xem đồng thời hai chỉ số khi chọn checkpoint.

**PPO-BC.** Trung bình 100,33 và 99,80 ở hai vị trí. Cả ba seed đều vượt SP ở từng vị trí. Có 596/600 lượt giao được súp, trung bình nhóm này đạt 5,04. Trong 600 cặp có cùng khóa, PPO-BC giao nhiều hơn 336 cặp, bằng nhau 103 và ít hơn 161. Đây là layout có chênh lệch nhỏ giữa hai vị trí của PPO-BC và ít lượt trắng điểm.

**Đối chứng.** BC ghép HProxy đạt 45,5 điểm. Chênh lệch giữa hai PPO vẫn còn khi chỉ xét lượt dương. Cần ghi khoảng cách thời gian giữa các lần giao, số lần quay đầu và lượt bị chặn trên đường vòng để kiểm tra giả thuyết duy trì luồng công việc đều hơn.

| PPO · vị trí | Điểm S0 | Điểm S1 | Điểm S2 | Gộp | Trắng /300 | Súp khi có giao |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · 1 | 71,6 | 84,4 | 89,0 | 81,67 | 11 | 4,24 |
| SP · 2 | 76,8 | 86,0 | 90,8 | 84,53 | 8 | 4,34 |
| PPO-BC · 1 | 104,0 | 94,0 | 103,0 | 100,33 | 1 | 5,03 |
| PPO-BC · 2 | 97,6 | 99,4 | 102,4 | 99,80 | 3 | 5,04 |

**Điểm đối chiếu.** SP tự chơi theo seed 0, 1, 2 lần lượt đạt 170,4, 188,6, 194,8 (gộp 184,60). BC ở vị trí 1 đạt 43,8, ở vị trí 2 đạt 47,2.

| Vị trí | SP hơn | Bằng | PPO-BC hơn | Súp SP / PPO-BC phổ biến nhất | Ví dụ seed · eval |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 79 | 54 | 167 | 4 / 6 (21 cặp) | 0 · 20261206 |
| 2 | 82 | 49 | 169 | 5 / 6 (24 cặp) | 0 · 20261214 |

## Forced Coordination

### Điểm gộp che khuất vai mà PPO-BC gặp khó

**SP.** Tự chơi đạt 178,6 điểm và không trắng điểm trong 300 lượt. Ghép HProxy còn 15,53 điểm ở vị trí 1 và 12,40 ở vị trí 2. Tương ứng có 142 và 167 lượt trắng điểm. Kết quả thấp ở cả hai phía của quy trình bàn giao.

**PPO-BC.** Vị trí 1 đạt 46,80 điểm, có 280/300 lượt giao được súp. Vị trí 2 đạt 2,80 điểm, chỉ 41/300 lượt giao được. Tổng cộng 42 súp trong 41 lượt dương nghĩa là 40 lượt giao đúng một súp và một lượt giao hai súp. Vấn đề xuất hiện cả ở việc có món đầu tiên và lặp lại quy trình.

**Đối chứng.** Vị trí 2 của PPO-BC thấp hơn cả SP (12,4) và BC ghép HProxy theo cùng thứ tự (9,0). Vị trí 1 lại vượt cả SP và BC (15,4). Xu hướng SP so với PPO-BC đảo chiều ở cả ba seed. Ghi lại vật được đặt và nhặt qua quầy, vai thực hiện và thời gian chờ sau từng lần bàn giao sẽ giúp phân biệt thiếu nguyên liệu với lỗi ở bước sau.

| PPO · vị trí | Điểm S0 | Điểm S1 | Điểm S2 | Gộp | Trắng /300 | Súp khi có giao |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · 1 | 12,8 | 13,6 | 20,2 | 15,53 | 142 | 1,47 |
| SP · 2 | 19,0 | 8,6 | 9,6 | 12,40 | 167 | 1,40 |
| PPO-BC · 1 | 49,8 | 38,8 | 51,8 | 46,80 | 20 | 2,51 |
| PPO-BC · 2 | 1,4 | 5,6 | 1,4 | 2,80 | 259 | 1,02 |

**Điểm đối chiếu.** SP tự chơi theo seed 0, 1, 2 lần lượt đạt 178,6, 179,4, 177,8 (gộp 178,60). BC ở vị trí 1 đạt 15,4, ở vị trí 2 đạt 9,0.

| Vị trí | SP hơn | Bằng | PPO-BC hơn | Súp SP / PPO-BC phổ biến nhất | Ví dụ seed · eval |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 23 | 53 | 224 | 0 / 2 (40 cặp) | 0 · 20261209 |
| 2 | 122 | 154 | 24 | 0 / 0 (143 cặp) | 0 · 20261202 |

## Counter Circuit

### Một seed SP thất bại ngay trong self-play, nhưng chưa giải thích hết chênh lệch

**SP.** Seed 2 tự chơi không giao được súp trong cả 100 lượt và ghép HProxy chỉ đạt 2,6 điểm với 174/200 lượt trắng điểm. Vì thất bại đã xuất hiện ở tự chơi, chưa thể quy toàn bộ vấn đề cho đổi đối tác. Seed 0 và 1 tự chơi lần lượt đạt 155 và 158,6 nhưng ghép HProxy chỉ còn 19,8 và 12,0.

**PPO-BC.** Trung bình 50,73 điểm với 121 lượt trắng điểm so với 345 của SP. Trung vị là ba súp so với 0. Vị trí 1 và 2 có điểm gần nhau (51,07 và 50,40), nhưng số lượt trắng điểm lần lượt là 75 và 46. Vị trí 1 bù bằng 3,40 súp trong các lượt có giao so với 2,98 ở vị trí 2.

**Đối chứng.** Giữ cùng seed 0 và 1 ở hai bên, SP đạt 15,90 và PPO-BC 51,35. Chênh lệch còn 35,45 điểm. BC ghép HProxy đạt 24,7. Nên kiểm tra checkpoint seed 2 trong self-play trước, rồi đo thời gian vận chuyển và các lần chuyển vật qua quầy của seed 0 và 1 khi đổi đối tác. Biến thể ở đây là `counter_circuit_o_1order`.

| PPO · vị trí | Điểm S0 | Điểm S1 | Điểm S2 | Gộp | Trắng /300 | Súp khi có giao |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SP · 1 | 21,8 | 12,6 | 3,2 | 12,53 | 161 | 1,35 |
| SP · 2 | 17,8 | 11,4 | 2,0 | 10,40 | 184 | 1,34 |
| PPO-BC · 1 | 57,4 | 44,6 | 51,2 | 51,07 | 75 | 3,40 |
| PPO-BC · 2 | 53,4 | 50,0 | 47,8 | 50,40 | 46 | 2,98 |

**Điểm đối chiếu.** SP tự chơi theo seed 0, 1, 2 lần lượt đạt 155,0, 158,6, 0,0 (gộp 104,53). BC ở vị trí 1 đạt 25,0, ở vị trí 2 đạt 24,4.

| Vị trí | SP hơn | Bằng | PPO-BC hơn | Súp SP / PPO-BC phổ biến nhất | Ví dụ seed · eval |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 42 | 44 | 214 | 0 / 0 (36 cặp) | 0 · 20261208 |
| 2 | 21 | 43 | 236 | 0 / 4 (45 cặp) | 0 · 20261203 |

Mỗi bảng ghép cặp tính trong cùng layout và vị trí. Ví dụ lấy khóa đầu tiên của một tổ hợp số súp xuất hiện nhiều nhất. Nếu đồng hạng, chọn tổ hợp có số súp SP nhỏ hơn rồi xét số súp PPO-BC. Các ví dụ minh họa kết quả đầu ra, không cho biết diễn biến trong bếp.

## Kết luận và hướng kiểm tra

1. **Ưu tiên phân tách theo giai đoạn.** L2 cần theo dõi hành vi sau khi đến cửa, L6 cần đo giậm nhảy, L7 cần theo dõi từng chuyến thang. Ở L8, thử chờ tại cần cho SP và kiểm tra đường đi ngay sau cổng đầu cho PPO-BC.
2. **Kiểm tra độ bền của checkpoint.** L3 có PPO-BC cao ở cả sáu tổ hợp. L5 phụ thuộc hoàn toàn seed 1 với PPO-BC. L8 đã có checkpoint kích hoạt được cần khi ghép BC. So sánh checkpoint cuối với checkpoint được chọn trên validation độc lập theo cùng ngân sách. Giữ HProxy đánh giá cuối tách khỏi quá trình chọn.
3. **Đảo vai khi đánh giá.** Ở Forced Coordination và Asymmetric Advantages, phương pháp dẫn điểm phụ thuộc vị trí ở cả ba seed. Tại L4, khả năng tới cần xanh khác mạnh giữa các seed và giữa các chính sách điều khiển Watergirl. Nên báo cáo cả hai vai cùng số trung bình.
4. **Giới hạn suy luận.** Xét nhiều màn và nhiều mốc sau khi thấy kết quả dễ làm nổi bật các trường hợp cực đoan. Cần thêm seed độc lập, nhiều HProxy và thử nghiệm với người chơi thật để kiểm tra tính tổng quát. Không có thí nghiệm can thiệp trong phân tích này. Chưa thể quy nguyên nhân cho reward, chất lượng demonstration hoặc ý định của agent.

## Nguồn và kiểm tra

[Dữ liệu thất bại, mốc hành vi và replay](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/) · [Kiểm thử level](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/game/levels/level_validation_results.md) · [Huấn luyện FWG](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/formal_training) · [BC và HProxy](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/human_models) · [Đánh giá Overcooked](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/84a634bf3157db161f6ed3f9bba23ed13fead35f/overcooked/results/evaluation)

Bản nguồn cố định tại commit `84a634bf3157`. Các mốc bổ sung được trích từ hai archive trajectory của cùng đợt đánh giá và nối bằng đường dẫn trace. Bảng kết quả khớp số thắng, chết và hết giờ của 40 tổ hợp màn và đối tác đã công bố. Xem README trong gói dữ liệu để chạy lại phép tổng hợp.
