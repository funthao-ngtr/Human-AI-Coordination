# PPO Self-play thất bại ở bước nào khi ghép với HProxy?

[Đối chiếu với PPO-BC](failure_case_analysis_report.md) · [Ảnh hưởng của đổi vai](../role_asymmetry/) · [Trajectory mẫu](failure_case_replays/) · [Cách đo](failure_taxonomy.md)

**Đổi đồng đội làm lộ các kỹ năng mà tự chơi ít đòi hỏi.** L2 cần giữ vị trí sau khi tới cửa. L8 cần chờ đồng đội ở cần chung. L6 và L7 thất bại ngay cả khi tự chơi, nên cần kiểm tra kỹ năng di chuyển và sử dụng cơ chế trước.

## Tóm tắt dùng cho slide

Các cột dưới đây đều lấy từ [evaluation chính thức](../coordination_evaluation/self_play/). Mỗi level có 3 seed huấn luyện. Tự chơi dùng 100 lượt mỗi seed. Khi ghép HProxy, SP chơi 100 lượt mỗi vai và mỗi seed. Các số liệu chi tiết phía dưới mặc định nói về SP + HProxy, trừ khi ghi rõ nhóm khác.

| Level | SP + SP | SP + HProxy | Phát hiện chính |
|---|---:|---:|---|
| [L1](#l1) | 300/300 | 19/600 | HProxy chết 557 lượt. Trong 423 lượt, HProxy không phát lệnh nhảy. |
| [L2](#l2) | 300/300 | 31/600 | 101/103 lần SP chết xảy ra sau khi Watergirl đã tới cửa. |
| [L3](#l3) | 200/300 | 303/600 | Seed 1 kẹt trước cần gạt. Seed 0 làm Watergirl thua 97 lượt vì lệch thời điểm ở cửa. |
| [L4](#l4) | 100/300 | 20/600 | Seed 0 và 2 không thắng lần nào trong cả quá trình train. Watergirl của SP ở hai seed này không tới được cần xanh. |
| [L5](#l5) | 80/300 | 71/600 | 288 lượt chưa bật nút sau. 153 lượt đã tới cả hai cửa nhưng khác thời điểm. |
| [L6](#l6) | 0/300 | 0/600 | SP không chạm bậc phải đầu tiên. HProxy chạm được 582 lượt. |
| [L7](#l7) | 0/300 | 0/600 | Thang lên đỉnh 593 lượt, SP có mặt trên thang ở đỉnh chỉ 3 lượt. |
| [L8](#l8) | 300/300 | 6/600 | 575 lượt cả hai tới cần khác lúc. Trong cả 575 lượt, SP tới trước. |

Mỗi ví dụ dưới đây ghi seed huấn luyện, vai của SP và seed đánh giá. Một tick bằng 1/60 giây. Mỗi quyết định kéo dài tối đa hai tick. Tọa độ x, y là góc trên bên trái của nhân vật rộng 30 px, cao 42 px. Đội chỉ thắng khi cả hai cùng ở đúng cửa và còn sống trong cùng tick. Các ảnh liên kết hiển thị nhiều tình huống trên cùng level.

<a id="l1"></a>
## L1 · HProxy thường chết trước khi tới cửa

**[Seed 2 · SP Fireboy · 810093](failure_case_replays/level_01_trajectories.png)**

| Tick | Diễn biến |
|---|---|
| 1–180 | Fireboy di chuyển ngay. Watergirl vẫn ở vị trí xuất phát. |
| 181–188 | Fireboy vào vùng đích. Watergirl đứng yên đến hết tick 188. |
| 189–198 | Watergirl bắt đầu đi phải. Fireboy vẫn trong vùng đích. |
| 199 | Fireboy tiếp tục sang phải và rời cửa. |
| 355 | Watergirl chạm dung nham và chết. |

Watergirl chỉ đứng yên hoặc đi phải. Tại tick 355, mép phải của Watergirl ở x = 655 + 30 = 685, lấn 5 px vào hồ bắt đầu tại x = 680. Ở lượt 810064 cùng vai và seed huấn luyện, Watergirl cũng không phát lệnh nhảy và chết tại tick 225.

Trong 600 lượt, HProxy chết 557 lần, SP chết 10 lần. Có 423 lượt HProxy không phát lệnh nhảy. Chỉ 33 lượt cả hai từng tới đích, gồm 19 lượt thắng và 14 lượt lỡ nhau. **Rủi ro khi vượt hồ xuất hiện thường xuyên hơn lỗi chờ nhau ở cửa.** Lượt kết thúc sớm cũng hạn chế số cơ hội nhảy.

<a id="l2"></a>
## L2 · Tới cửa rồi vẫn có thể chết

**[Seed 0 · SP Watergirl · 810031](failure_case_replays/level_02_trajectories.png)**

| Tick | Diễn biến |
|---|---|
| 87–104 | Watergirl ở trong vùng đích. Fireboy chưa tới cửa. |
| 105 | Watergirl nhảy sang phải và rời vùng đích. |
| 148 | Watergirl tới x = 650, ra khỏi mép phải của sàn giữa và bắt đầu rơi. |
| 173 | Watergirl chết do acid. Fireboy vẫn chưa tới cửa. |

Khi tự chơi, 94 lượt kết thúc ở tick 85 và 202 lượt ở tick 87, tổng cộng **296/300**. Hai nhân vật có thể cùng chạm cửa khi còn trên không. Sau khi đội thắng, episode dừng và policy không cần giữ vị trí nữa.

Khi ghép HProxy, toàn bộ 103 lượt SP chết đều xảy ra ở vai Watergirl, gồm 45, 10 và 48 lượt ở seed 0, 1 và 2. Trong đó, 101 lần Watergirl đã từng tới đích. HProxy cũng chết 466 lượt. Vì vậy, giữ Watergirl an toàn mới giải quyết được một phần vấn đề.

**Giả thuyết cần kiểm tra.** Đổi đối tác có thể làm tăng thời gian policy phải xử lý các trạng thái sau khi tới đích (*state distribution shift*). Đo thời lượng ở cửa và thử giữ vị trí an toàn trên cùng các seed để đánh giá giả thuyết này. Thời điểm kết thúc khi tự chơi chưa cho biết chính xác tần suất thấy các trạng thái đó trong training.

<a id="l3"></a>
## L3 · Hai seed thất bại ở hai giai đoạn khác nhau

| Seed | SP + SP | SP + HProxy | SP Fireboy | SP Watergirl |
|---|---:|---:|---:|---:|
| 0 | 100/100 | 103/200 | 100/100 | 3/100 |
| 1 | 0/100 | 0/200 | 0/100 | 0/100 |
| 2 | 100/100 | 200/200 | 100/100 | 100/100 |

**[Seed 1 · SP Fireboy · 810098](failure_case_replays/level_03_trajectories.png) · Giữ lệnh nhảy nhưng không bật khỏi mặt đất.** Fireboy chọn nhảy trái 1.794 lần và nhảy tại chỗ 6 lần. Nhân vật chạm biên trái x = 0 ở tick 16, giữ nguyên y = 578 suốt 3.600 tick. Watergirl bật cần phải ở tick 155. Fireboy không tới cần trái.

Trong [Player.read_input](../../game_engine/player.py), cú nhảy đòi hỏi nhân vật đang đứng đất và lệnh nhảy mới được nhấn. Lúc khởi tạo, on_ground là False. Giữ lệnh nhảy liên tục không tạo lần nhấn mới khi đã đứng đất. Điều này giải thích vì sao có lệnh nhảy mà nhân vật không rời mặt đất trong mẫu trên. Việc đi về phía biên trái cũng khiến Fireboy xa cần.

Seed 1 có 148 lượt thắng trong 500.000 tick đầu. Update cuối ghi nhận thêm lượt thắng ở tick **458.648**. Hơn 4,5 triệu tick sau không có lượt thắng mới. Khi đánh giá tự chơi chính thức, seed 1 không bật cần nào trong 100 lượt, còn seed 0 và 2 bật đủ hai cần trong 100/100 lượt mỗi seed. Cần kiểm tra thêm hướng di chuyển, số lần nhả rồi nhấn lại lệnh nhảy và mức khám phá ở checkpoint sớm trước khi quy nguyên nhân cho reward.

**[Seed 0 · SP Watergirl · 810001](failure_case_replays/level_03_trajectories.png) · Qua cổng nhưng không cùng ở cửa.** Cần phải bật ở tick 23, cần trái ở tick 138. Watergirl ở cửa từ tick 159 đến 176. Fireboy tới cửa ở tick 313. Đội hết giờ.

Ở cùng vai và seed đánh giá, seed huấn luyện 2 có hai thời điểm chạm cửa lần đầu y hệt nhưng thắng ở tick 315. Trong 100 cặp giữa seed 0 và 2 ở vai Watergirl, 85 cặp có cùng thời điểm chạm cửa lần đầu của cả hai nhân vật. Trong 85 cặp đó, 82 cặp chỉ seed 2 thắng. **Hành vi sau khi tới cửa là điểm cần so sánh giữa hai policy.**

<a id="l4"></a>
## L4 · Watergirl cần vượt hồ trước khi bật cần

**[Seed 0 · SP Fireboy · 810065](failure_case_replays/level_04_trajectories.png)**. Fireboy bật cần đỏ ở tick 36. Watergirl bắt đầu nhảy sang trái ở tick 55 và đáp xuống tại x = 185 ở tick 95, vẫn trước hồ dung nham. Ở tick 105, cả hai cùng chết. Fireboy ở x = 465 trước hồ nước bắt đầu tại 490. Watergirl ở x = 235 trước hồ dung nham bắt đầu tại 260. Cả hai cùng lấn vào hồ 5 px.

| Seed | Episode trong training | Thắng | Chết | Hết giờ |
|---|---:|---:|---:|---:|
| 0 | 26.656 | 0 | 26.190 | 466 |
| 1 | 16.725 | 9.774 | 6.363 | 588 |
| 2 | 31.132 | 0 | 30.695 | 437 |

Trong khoảng 5 triệu tick mỗi run, seed 0 và 2 không thắng lần nào. Fireboy có thể bật cần đỏ trước hồ nước, còn Watergirl phải qua dung nham mới tới cần xanh. Khi SP điều khiển Watergirl ở hai seed này, 193/200 lượt không có lệnh nhảy và 0/200 lượt vào vùng cần xanh.

Trong 600 lượt SP + HProxy, 578 lượt kết thúc vì chết. Có 102 lượt cả hai cần từng bật, 23 lượt cả hai từng qua cổng và 20 lượt thắng. Toàn bộ lượt thắng thuộc seed 1. Các mốc có thể trùng nhau. **Nên đo kỹ năng vượt hồ từng vai trước khi đánh giá phối hợp hai cần.**

<a id="l5"></a>
## L5 · Bàn giao ở cổng và chờ ở đích là hai kỹ năng riêng

Phân loại theo **bước xa nhất đội đạt được** trong 529 lượt SP + HProxy thất bại. Mỗi lượt chỉ vào một hàng. Qua cổng được tính khi mép trái nhân vật từng tới x ≥ 630.

| Bước còn thiếu | Lượt |
|---|---:|
| Chưa bật nút sau | 288 |
| Đã bật nút sau, chỉ một nhân vật qua cổng | 71 |
| Cả hai qua cổng, chỉ một nhân vật tới đích | 17 |
| Cả hai từng tới đích nhưng lệch thời điểm | 153 |
| **Tổng** | **529** |

Bảng này khác [phân loại lỗi chính](failure_taxonomy.md). Trong 71 lượt chỉ một người qua cổng, 54 lượt có một người đến cửa và 17 lượt chưa ai đến cửa. Khi phân theo số người đến cửa, 54 lượt đó gộp với 17 lượt đã qua cả hai nhưng chỉ một người tới đích. Hai cách chia tình cờ cho cùng số 71 và 17.

**[Ba tình huống ở cổng và cửa đích](failure_case_replays/level_05_trajectories.png)**

- **Seed 0 · SP Fireboy · 810000.** Fireboy chỉ đi tới x = 320, trong khi nút trước bắt đầu ở x = 420. Watergirl bật nút trước ở tick 113 nhưng không ai qua cổng.
- **Seed 1 · SP Fireboy · 810016.** Fireboy đạp nút sau từ tick 220 đến 238, rời nút ở tick 239 khi Watergirl mới tới x = 555. Ở tick 248, cổng mở 25%, khe hở 40 px thấp hơn chiều cao nhân vật 42 px. Sang tick 249, Watergirl vẫn đi phải nhưng x giảm từ 600 về 570 khi cổng khép. Lượt 810042 của seed 2 khi SP làm Watergirl có hiện tượng tương tự ở tick 188–189.
- **Seed 1 · SP Watergirl · 810092.** Watergirl qua cổng ở tick 206, Fireboy qua ở tick 239. Watergirl ở đích từ tick 293 đến 310. Fireboy tới ở tick 325. Khoảng từ tick cuối Watergirl còn ở cửa tới lúc Fireboy tới là **15 tick, tức 0,25 giây**. Hai lần chạm cửa đầu tiên cách nhau 32 tick.

Trong 153 lượt lệch thời điểm tại đích, SP tới trước 75/77 lượt của seed 1 và chỉ 4/76 lượt của seed 2. Hai seed cần được kiểm tra riêng về hành vi quay lại và chờ ở cửa.

### Hiệu suất thay đổi trong lúc train

Số lượt thắng trong từng khoảng 0,5 triệu tick. Số episode ở mỗi khoảng khác nhau. Hàng cuối tính đến update hoàn tất ngân sách.

| Triệu tick | Seed 0 | Seed 1 | Seed 2 |
|---|---:|---:|---:|
| 0–0,5 | 1 | 0 | 0 |
| 0,5–1 | 6 | 5 | 3 |
| 1–1,5 | 18 | 5 | 34 |
| 1,5–2 | 31 | 23 | 33 |
| 2–2,5 | 32 | 18 | 101 |
| 2,5–3 | 43 | 26 | 82 |
| 3–3,5 | 33 | 72 | 0 |
| 3,5–4 | 0 | 116 | 0 |
| 4–4,5 | 0 | 236 | 0 |
| 4,5–5 | 0 | 359 | 0 |

Seed 0 có 164 lượt thắng, update cuối có thêm lượt thắng ở tick 3.415.950. Seed 2 thắng 253 lượt, từng đạt 101/228 (44,3%) trong khoảng 2–2,5 triệu tick và không ghi nhận thêm lượt thắng sau update tại tick 2.826.045. Seed 1 đạt 359/482 (74,5%) ở khoảng cuối.

### Vì sao có cả 76 và 80 lượt thắng?

Cùng checkpoint cuối, hai đợt đo tự chơi có cách khởi tạo bộ sinh số ngẫu nhiên khác nhau. Mỗi ô dưới đây có 100 lượt. Dùng dòng cuối để so sánh với SP + HProxy trên slide.

| Đợt đo · chỉ số | Seed 0 | Seed 1 | Seed 2 |
|---|---:|---:|---:|
| Cuối train · bật nút trước | 100 | 100 | 100 |
| Cuối train · bật nút sau | 0 | 96 | 0 |
| Cuối train · thắng | 0 | 76 | 0 |
| Evaluation chính thức · bật nút trước | 100 | 100 | 100 |
| Evaluation chính thức · bật nút sau | 0 | 98 | 0 |
| **Evaluation chính thức · thắng** | **0** | **80** | **0** |

Ở cả hai đợt, seed 0 và 2 đều bật được nút trước nhưng chưa bật nút sau khi tự chơi. Dữ liệu cho thấy hiệu suất giảm. Để biết kỹ năng nào suy giảm, cần đánh giá lại checkpoint trung gian bằng cùng protocol.

<a id="l6"></a>
## L6 · SP ở gần hoành độ cửa nhưng chưa tới đường leo

Cả SP + SP, SP + HProxy và HProxy + HProxy đều đạt 0%. Trong [lượt 810002, seed 0, SP Fireboy](failure_case_replays/level_06_trajectories.png), Fireboy xuất phát ở x = 90, đi xa nhất tới x = 610 và ở trong khoảng x = 450–500 suốt **2.900/3.600 tick (80,6%)**. Cửa Fireboy bắt đầu ở x = 480 trên tầng cao, còn bậc phải đầu tiên bắt đầu tại x = 1.530.

| Mốc từng chạm khi ghép SP + HProxy | SP | HProxy |
|---|---:|---:|
| Bậc phải đầu tiên | 0/600 | 582/600 |
| Sàn dưới | 0/600 | 126/600 |
| Bậc trái | 0/600 | 3/600 |

Trong 300 lượt tự chơi, cả hai nhân vật cũng chưa chạm bậc phải. SP có phát lệnh nhảy ở cả 600 lượt ghép HProxy. Cần xem điểm giậm, điểm rơi và khả năng đi vòng.

**Giả thuyết về reward shaping.** Khi nhân vật đi sang phải để leo lên, khoảng cách Manhattan tới cửa có thể tạm tăng. Thành phần navigation_progress của [H1N](../../environment/transfer_reward.py) bằng 0,002 lần mức giảm tổng khoảng cách của hai nhân vật ở tick không chết. Hướng đi cần thiết vì thế có thể bị trừ điểm cục bộ. Vị trí của một trajectory chưa đủ chứng minh reward gây ra hành vi này. Có thể đối chứng bằng cách chỉ thay thành phần điều hướng và giữ các điều kiện huấn luyện khác cố định.

**Độ trễ phần thưởng.** Với γ = 0,995 mỗi tick vật lý, sau 1.000 bước chiết khấu, γ¹⁰⁰⁰ ≈ 0,00665. Khoản thưởng hoàn thành +30 chỉ còn đóng góp trực tiếp khoảng **30 × 0,995¹⁰⁰⁰ ≈ 0,20** tại mốc ban đầu. Phép tính minh họa riêng khoản thưởng cuối. PPO còn ước lượng giá trị tương lai qua bootstrapping và nhận các thành phần thưởng trung gian.

<a id="l7"></a>
## L7 · Thang lên đỉnh nhưng nhân vật lỡ chuyến

Ba tổ hợp trên đều đạt 0%. Trong [lượt 810088, seed 1, SP Watergirl](failure_case_replays/level_07_trajectories.png), thang lên đỉnh 6 lần. Không có tick nào nhân vật tiếp xúc với mặt thang theo tiêu chí hình học.

| Tick | Diễn biến |
|---|---|
| 113 | Watergirl bật cần thang dưới. |
| 118 | Thân Watergirl bắt đầu chồng ngang với thang. Chân ở y = 1.085, mặt thang đã lên y = 1.019, cao hơn 66 px. |
| 136 | Thang tới đỉnh y = 863. |

Chỉ 5 tick sau khi bật cần, thang đã cao hơn chân Watergirl 66 px. Trong 600 lượt, thang lên đỉnh 593 lượt. SP từng chạm thang 119 lượt, chạm lúc đang lên 11 lượt và chạm tại đỉnh 3 lượt. HProxy không chạm thang đang lên. Không ai chạm sàn trên. Các mốc có thể thuộc các chuyến khác nhau.

**Cần tách kích hoạt khỏi vận chuyển.** H1N thưởng một lần +0,5 cho lần bật đầu của mỗi điều khiển hợp lệ có mục tiêu. Thành phần thế năng của thang xét độ cao chân, độ gần theo phương ngang và điều kiện đứng đất. Thang trống lên đỉnh không tự động được tính là đã chở người. Để xác định bước hỏng, cần theo dõi ai đứng lên thang trước lúc bật cần và có đi trọn chuyến hay không.

<a id="l8"></a>
## L8 · Cả hai biết đến cần nhưng đến khác lúc

**[Seed 0 · SP Fireboy · 810028](failure_case_replays/level_08_trajectories.png)**. Fireboy ở vùng cần từ tick 303 đến 319, rời lúc 320 và không quay lại. Watergirl tới lần đầu ở tick 430. Cần chung yêu cầu cả hai cùng trong vùng và cùng dịch chuyển sang phải ở một tick.

| Kết quả của 600 lượt SP + HProxy | Số lượt |
|---|---:|
| Ít nhất một người chưa vào vùng cần chung | 15 |
| Cả hai từng tới nhưng không có tick nào cùng trong vùng | 575 |
| Bật được cần nhưng lệch thời điểm tại cửa | 4 |
| Thắng | 6 |

**Trong cả 575 lượt đến khác lúc, SP vào vùng lần đầu trước HProxy.** Khoảng cách nhỏ nhất giữa hai lần hiện diện của hai vai có trung vị 57 tick (0,95 giây). Có 191 lượt cách nhau tối đa 30 tick (0,5 giây). Đây là khoảng cách gần nhất giữa hai tập tick, có thể khác độ lệch giữa hai lần đến đầu tiên.

SP tự chơi thắng 300/300 nhưng chỉ 10/600 lượt ghép HProxy có cả hai cùng trong vùng. Cả 10 lượt đó đều bật được cần. Có thể thử can thiệp để SP chờ và cùng di chuyển khi đối tác vào vùng. Chưa thể coi 191 lượt ở gần nhau là số lượt có thể cứu chắc chắn.

## Nguồn và phạm vi kết luận

- [Kết quả theo episode](data/self_play.jsonl.gz), [bảng theo nhân vật và giai đoạn](../../../docs/layout_analysis/), [mẫu trajectory](failure_case_trajectories/) và [hướng dẫn phân loại](failure_taxonomy.md). Mỗi ví dụ mô tả một lượt cụ thể. Tỷ lệ trên toàn bộ lượt được tính riêng.
- [Thống kê train](../formal_training/self_play/training_summary.csv), [đường học](../formal_training/self_play/learning_curves.csv), [lượt tự chơi cuối train](../formal_training/self_play/final_self_episodes.csv) và [quy trình đánh giá](../../coordination_evaluation/README.md). Mốc update cuối có thêm lượt thắng là thời điểm ghi log, không phải tick chính xác của một lần về đích.
- [Hàm thưởng](../../environment/transfer_reward.py), [thành phần thưởng và γ](../../environment/transfer_features.py), [vật lý nhân vật](../../game_engine/player.py) và [cơ chế vật thể](../../game_engine/objects.py). Dữ liệu dùng model HProxy cố định theo level. Muốn kết luận nguyên nhân hoặc suy rộng sang người chơi thật cần thêm đối chứng.
