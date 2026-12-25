# Chuyển giao PPO Self-play và PPO-BC từ Overcooked sang Fireboy & Watergirl

Phân tích thực nghiệm · 30 lần huấn luyện Overcooked · 48 lần huấn luyện FWG · 25.100 episode chính thức · 240 lượt đối chứng bổ sung

**Ưu thế trung bình của PPO-BC khi chơi với HProxy lặp lại ở cả hai môi trường. Độ ổn định của ưu thế đó thay đổi rõ rệt.** Trên Overcooked, PPO-BC dẫn ở cả ba seed tại 4/5 layout. Trên Fireboy & Watergirl (FWG), PPO-BC dẫn trung bình ở 4/8 level nhưng không dẫn cả ba seed tại bất kỳ level nào. Riêng L3 và L5 mang lại 406 lượt thắng tăng thêm, lớn hơn mức tăng ròng 401 lượt trên toàn bộ tám level.

## Câu hỏi và thiết kế so sánh

Câu hỏi nghiên cứu là liệu huấn luyện với mô hình bắt chước người chơi có giúp PPO phối hợp tốt hơn với một mô hình người chơi khác sau khi đổi môi trường. SP học cùng bản sao policy. PPO-BC dần ghép với BC đóng băng. HProxy được giữ riêng để đánh giá. Mỗi màn có checkpoint và HProxy riêng. Chuyển giao ở đây là áp dụng lại cách huấn luyện và đánh giá, huấn luyện mới trọng số cho FWG. L9–10 nằm ngoài mẫu.

Trong mỗi game, lấy kết quả PPO-BC trừ SP khi chơi với **cùng HProxy**. Gộp đều hai vị trí hoặc vai trong từng training seed trước, sau đó lấy trung bình đều seed 0, 1, 2 và cuối cùng là các màn. Mỗi phương pháp có 600 lượt với HProxy trên từng màn. Mỗi cặp so sánh dùng cùng chỉ số seed và điều kiện đánh giá, nhưng hành động có thể làm các trạng thái sau tách nhau. Một lượt chơi không đại diện cho một lần huấn luyện mới.

| Tiêu chí với HProxy | Overcooked | Fireboy & Watergirl |
|---|---:|---:|
| Chỉ số chính | Điểm giao súp trong 400 bước | Tỷ lệ cả đội thắng trong 3.600 tick |
| SP → PPO-BC | 57,95 → 80,69 điểm | 9,38% → 17,73% |
| Δ trung bình | +22,74 điểm, tương đương +1,137 súp | +8,35 điểm phần trăm (đpt) |
| Số màn Δ dương / âm / bằng 0 | 4 / 1 / 0 | 4 / 2 / 2 |
| Số tổ hợp màn × seed dương / âm / hòa | 12 / 3 / 0 | 7 / 8 / 9 |
| Δ theo seed 0 · 1 · 2 | +15,50 · +31,16 · +21,56 điểm | +5,00 · +19,56 · +0,50 đpt |
| Khoảng Δ khi lần lượt bỏ một màn | +14,30 đến +30,89 điểm | +2,83 đến +9,79 đpt |

![Chênh lệch từng seed ở hai thang đo riêng](figures/seed_consistency.png)

Đọc dấu, số màn cùng chiều và mức phân tán trong từng đồ thị. Không quy đổi điểm súp thành tỷ lệ thắng hay so độ dài hai trục. Với ba seed, báo cáo dùng độ lệch chuẩn mẫu (SD) và kiểm tra độ nhạy. Không suy diễn ý nghĩa thống kê từ hàng nghìn rollout dùng chung checkpoint.

## Overcooked · Mức độ tái hiện

**Dữ liệu đủ làm mốc so sánh xu hướng trong phạm vi nhóm đã chạy.** Có 15 checkpoint cuối mỗi phương pháp, 417 vòng × 12.000 bước = 5.004.000 bước mỗi run. Đánh giá stochastic gồm 1.500 lượt SP + SP và 3.000 lượt mỗi phương pháp với HProxy. Mỗi ô có 100 seed đánh giá từ 20261202 đến 20261301. Cả 75 ô đều đủ, không có lỗi trong hai hồ sơ xác minh. Tất cả 7.500 lượt dài 400 bước và thỏa điểm đội = 20 × số súp. Tính lại khớp cả 35 dòng tổng hợp theo tổ hợp và thứ tự. Không đưa seed bổ sung 3 vào thay seed 2 của Counter Circuit dù SP tự chơi đạt 0 ở seed 2.

| Layout | SP với HProxy, seed 0 · 1 · 2 | PPO-BC với HProxy, seed 0 · 1 · 2 | SP, TB ± SD | PPO-BC, TB ± SD | Δ |
|---|---|---|---:|---:|---:|
| Cramped Room | 79,1 · 23,2 · 93,5 | 100,2 · 132,0 · 133,1 | 65,27 ± 37,14 | 121,77 ± 18,69 | +56,50 |
| Asymmetric Advantages | 111,7 · 123,7 · 112,4 | 96,2 · 112,8 · 109,2 | 115,93 ± 6,74 | 106,07 ± 8,73 | −9,87 |
| Coordination Ring | 74,2 · 85,2 · 89,9 | 100,8 · 96,7 · 102,7 | 83,10 ± 8,06 | 100,07 ± 3,07 | +16,97 |
| Forced Coordination | 15,9 · 11,1 · 14,9 | 25,6 · 22,2 · 26,6 | 13,97 ± 2,53 | 24,80 ± 2,31 | +10,83 |
| Counter Circuit | 19,8 · 12,0 · 2,6 | 55,4 · 47,3 · 49,5 | 11,47 ± 8,61 | 50,73 ± 4,19 | +39,27 |

**Đổi đối tác.** SP tự chơi trung bình đạt 226,91 điểm và còn 57,95 khi ghép HProxy. Mức giảm lớn nhất ở Forced Coordination (178,60 xuống 13,97, giảm 92,18%). BC + HProxy đạt trung bình 47,54 từ bảng tham chiếu riêng. PPO-BC vượt BC + HProxy ở cả năm layout. Bảng BC này không phải phép đo PPO-BC + BC, vì vậy chưa tính được độ giảm tương ứng của PPO-BC khi rời đối tác huấn luyện trong Overcooked.

![Chênh lệch theo hai vị trí xuất phát](figures/overcooked_player_order.png)

**Vị trí che khuất sự đảo chiều.** Tại Asymmetric Advantages, khi PPO ở vị trí 1, PPO-BC kém SP 39,47 điểm. Chuyển PPO sang vị trí 2 thì PPO-BC hơn 19,73. Tại Forced Coordination hai chênh lệch lần lượt là +31,27 và −9,60. Cả hai trường hợp đều giữ dấu theo từng vị trí trên cả ba seed. Báo cáo riêng vị trí giúp nhận ra cấu hình mà PPO-BC gặp khó ngay cả khi trung bình chung dương.

### Đối chiếu nghiên cứu gốc

Mốc tham khảo là [Carroll và cộng sự, NeurIPS 2019, Figure 4a](https://arxiv.org/pdf/1910.05789#page=6), đánh giá với mô hình đối tác. Các giá trị có dấu ≈ là **ước lượng thị giác đã lưu trong repo**, trung bình hai thứ tự. Không dùng chúng để kiểm định hay tính sai số tái hiện chính xác. Gộp hai thứ tự giúp tránh phụ thuộc cách ánh xạ cột tô đặc và gạch chéo.

| Layout | Bài gốc ≈ SP → PPO-BC | Nhóm SP → PPO-BC | Xu hướng |
|---|---:|---:|---|
| Cramped Room | 103 → 160 | 65,27 → 121,77 | Cùng chiều, cả hai thấp hơn mốc |
| Asymmetric Advantages | 70 → 125 | 115,93 → 106,07 | Đảo chiều, SP cao hơn mốc |
| Coordination Ring | 70 → 128 | 83,10 → 100,07 | Cùng chiều, khoảng cách thu hẹp |
| Forced Coordination | 30,5 → 67 | 13,97 → 24,80 | Cùng chiều, phụ thuộc vị trí |
| Counter Circuit | 30,5 → 62,5 | 11,47 → 50,73 | Cùng chiều, dùng biến thể o_1order |

**Giới hạn tái hiện.** Nhóm dùng bản RLlib/TF2 của tác giả thay cho Baselines, ba seed so với năm, ngân sách ngắn hơn các đường học gốc, encoder và một số siêu tham số khác. Cả năm layout đều phải chọn HProxy bằng quy tắc dự phòng vì không ứng viên nào vượt BC trong lượt sàng lọc. Log SP chỉ còn các mốc và độ tương đương xử lý kẹt chưa được xác minh. Sai khác quan sát được có thể liên quan đồng thời đến nhiều yếu tố. Dữ liệu không tách riêng ảnh hưởng của từng yếu tố. Phạm vi gồm hai phương pháp và HProxy, chưa tái hiện nghiên cứu người thật, PBT hay planner.

## FWG · Lợi thế tập trung ở đâu?

Đánh giá stochastic với seed 810000–810099, 176 ô × 100 episode, gồm 9.600 lượt chính, 2.400 SP + SP, 4.800 PPO-BC + BC và 800 HProxy + HProxy. Bảng dùng tỷ lệ thắng (%) từ **cùng đợt đánh giá phối hợp**. Các cột Fire và Water là Δ theo vai PPO, đơn vị đpt. H + H là hai bản HProxy.

| Level | SP + SP | PPO-BC + BC | H + H | SP + H | PPO-BC + H | Δ chung | Δ Fire | Δ Water | Số thắng tăng |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L1 | 100 | 6,17 | 1 | 3,17 | 3,50 | +0,33 | +1,00 | −0,33 | +2 |
| L2 | 100 | 3,17 | 1 | 5,17 | 6,67 | +1,50 | +2,00 | +1,00 | +9 |
| L3 | 66,67 | 96 | 97 | 50,50 | 97,50 | +47,00 | +32,33 | +61,67 | +282 |
| L4 | 33,33 | 3,83 | 1 | 3,33 | 1,67 | −1,67 | −0,67 | −2,67 | −10 |
| L5 | 26,67 | 30,17 | 92 | 11,83 | 32,50 | +20,67 | +28,67 | +12,67 | +124 |
| L6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| L7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| L8 | 100 | 0 | 34 | 1 | 0 | −1,00 | 0 | −2,00 | −6 |

**L3 cho bằng chứng mạnh nhất về khả năng lặp lại của bản thân PPO-BC.** Ba seed đạt 98%, 98%, 96,5% so với SP lần lượt 51,5%, 0%, 100%. PPO-BC đạt cao ở cả ba, song SP vẫn hơn ở seed 2. Hai HProxy cũng đạt 97%, nên cần thận trọng khi quy thành tích chung cho riêng PPO.

**L5 cho thấy khác biệt giữa hỗ trợ và hoàn tất.** PPO-BC đạt 0%, 97,5%, 0% theo seed. SP đạt 0%, 34%, 1,5%. Tại seed 1, số lượt có hỗ trợ gần bằng nhau (188 và 186 trên 200). Với PPO-BC, cả hai từng đến đích ở 196 lượt, chỉ 1 lượt lỡ thời điểm. Với SP, các số tương ứng là 145 và 77. Số thắng tăng 127 bằng 51 lượt tăng ở bước cùng từng đến đích cộng 76 lượt giảm ở bước lệch thời điểm. Đây là phân rã số đếm. Ở seed 2, đội PPO-BC có 148 lượt hỗ trợ nhưng chính PPO chưa từng tới cửa.

**L1, L2 và L4 gặp rủi ro trước khi có thể hoàn thành.** Tỷ lệ chết ở hai phương pháp dao động 92,67–96,83%. L6 chưa ghi nhận kích hoạt cơ chế, còn L7 có cờ chững ở hơn 98% lượt với HProxy. Kết quả 0% ở cả năm cách ghép trên L6–7 chỉ cho biết chỉ số thắng không phân biệt được các policy. L8 minh họa rủi ro khi thay đối tác ở nhiệm vụ đồng bộ. SP + SP thắng 100%, SP + HProxy 1%, PPO-BC + HProxy 0% và hai HProxy 34%. Chỉ 10/600 lượt SP + HProxy bật cần chung, PPO-BC + HProxy không có lượt nào.

**Đánh đổi.** Trong 4.800 episode mỗi phương pháp, PPO-BC có 851 thắng, 1.791 chết, 2.158 timeout. SP có 450 thắng, 1.808 chết, 2.542 timeout. Chênh lệch 401 lượt thắng đi cùng 384 lượt hết giờ và 17 lượt chết ít hơn. Các lượt thắng PPO-BC dài trung bình 8,29 giây so với 5,52 giây của SP. Tại L3, số tương ứng là 7,39 và 4,41 giây. Thành phần lượt thắng khác nhau nên không thể suy ra PPO-BC làm chậm cùng một nhiệm vụ trong cùng tình huống.

## State distribution shift

**Khi đổi đồng đội, cùng một policy có thể phải ra quyết định trong những tình huống ít gặp khi tự chơi.** Trong Overcooked, câu hỏi là cách phân công và di chuyển của đối tác thay đổi trạng thái nhà bếp như thế nào. Trong Fireboy & Watergirl, điều kiện kết thúc còn quyết định liệu agent có phải tiếp tục hành động sau khi đã tới cửa hay không.

### Overcooked · Thay đổi quy ước phối hợp

Khi tự chơi, hai đầu bếp dùng chung policy. Qua huấn luyện, họ có thể hình thành quy ước ổn định về người lấy nguyên liệu, người giao súp và vị trí bàn giao. Những quy ước này ảnh hưởng đến các trạng thái mà mỗi đầu bếp thường gặp.

Khi thay một đầu bếp bằng HProxy, đối tác có thể chọn công việc khác, đổi thứ tự thao tác hoặc đi qua lối mà SP định dùng. Chẳng hạn, nếu cả hai cùng đi lấy nguyên liệu, SP có thể phải đổi đường hoặc chuyển sang lấy đĩa. Khả năng thích nghi lúc này phụ thuộc vào việc SP có thay đổi hành động khi trạng thái nhà bếp lệch khỏi quy ước quen thuộc hay không.

Điểm trung bình của SP giảm từ **226,91 xuống 57,95** khi đổi đối tác. Riêng Forced Coordination giảm từ 178,60 xuống 13,97. [Log Overcooked](data/oc_self_play_episodes.csv) ghi điểm và số súp theo lượt. Các tình huống trên là giả thuyết. Để kiểm tra, cần so sánh tần suất hai agent cùng chọn một nhiệm vụ, chặn đường hoặc bỏ lỡ bàn giao giữa hai cách ghép.

### Fireboy & Watergirl · Khi tới cửa vẫn phải tiếp tục hành động

Ở L2, **Watergirl do SP điều khiển chạm cửa lần đầu tại tick 87 theo trung vị ở cả hai cách ghép**. Khác biệt lớn xuất hiện sau lần chạm đó. Đội chỉ thắng khi cả hai nhân vật cùng ở đúng cửa trong một tick. Nếu đối tác chưa tới, Watergirl vẫn phải giữ an toàn và có mặt ở cửa khi đồng đội đến.

| L2 · Vai do SP điều khiển | Từng tới cửa | Có quyết định mới sau khi tới | Số quyết định mới trung vị | Chết sau khi tới |
|---|---:|---:|---:|---:|
| Watergirl · SP + SP | 300/300 | 2/300 | 0 | 0/300 |
| Watergirl · SP + HProxy | 291/300 | 290/291 | 48 | 101/291 |
| Fireboy · SP + SP | 300/300 | 298/300 | 4 | 0/300 |
| Fireboy · SP + HProxy | 294/300 | 294/294 | 86 | 0/294 |

Ba cột cuối chỉ xét các lượt nhân vật đã tới cửa. Một lệnh có thể kéo dài hai tick. Chỉ tính những quyết định bắt đầu sau lần chạm đầu tiên, kể cả khi nhân vật đã rời cửa. Hai hàng tự chơi cùng mô tả 300 lượt theo hai vai.

Khi tự chơi, 296/300 lượt kết thúc tại tick 85 hoặc 87. Khi SP làm Watergirl và ghép HProxy, 264/291 lượt Watergirl tới cửa nhưng Fireboy chưa từng tới cửa trước khi lượt chơi kết thúc. Trong [lượt 810031, seed 0](../../fireboy_watergirl/results/failure_analysis/self_play_by_level.md#l2), Watergirl ở cửa từ tick 87 đến 104, nhảy sang phải ở tick 105 rồi rơi xuống acid ở tick 173. Fireboy cũng phải ra nhiều quyết định hơn sau khi đổi đối tác nhưng không chết sau khi tới cửa. Vì vậy, thời gian phải tiếp tục chơi chỉ giải thích một phần khác biệt giữa hai vai.

**Giới hạn bằng chứng.** [Kết quả theo seed](l2_post_exit.csv) đo sự thay đổi về cơ hội ra quyết định sau khi tới cửa giữa hai điều kiện đánh giá với checkpoint cuối. Việc SP ít gặp các trạng thái này trong suốt quá trình huấn luyện vẫn là giả thuyết. Có thể kiểm tra bằng cách ghi cùng chỉ số trong rollout huấn luyện và thử can thiệp giữ vị trí an toàn ở cửa trên cùng các seed đánh giá.

## Khả năng chuyển giao và độ tin cậy

- **Điểm chung** là SP mất nhiều hiệu suất khi rời đối tác quen. Trên FWG, SP giảm từ 53,33% xuống 9,38%. PPO-BC thay đổi từ 17,42% với BC sang 17,73% với HProxy. Độ giảm nhỏ phải đọc cùng mức xuất phát thấp và khác biệt về đối tác quen.
- **Điểm khác** là ưu thế của PPO-BC trên FWG phụ thuộc mạnh vào từng level và seed. Nếu bỏ hai màn có Δ lớn nhất trong từng game, ba layout Overcooked còn lại đạt +5,98 điểm, sáu level FWG còn lại đạt −0,14 đpt (71 so với 76 lượt thắng). Đây là kiểm tra hậu nghiệm, tỷ lệ số màn bị loại cũng khác nhau. Kết quả chính vẫn dùng đủ các màn.
- **Phép đối chứng mới ở L3** cho thấy số thắng PPO-BC giảm từ 60 xuống 32 trên 60 cặp thử khi che sáu đặc trưng đồng đội, SP giảm từ 30 xuống 21. Trong 28 thất bại mới của PPO-BC, một nửa có cả hai từng đến đích nhưng lệch thời điểm. Điều này gợi ý nên kiểm tra riêng bước kết thúc đồng thời. Dữ liệu chưa chứng minh policy hiểu ý định của đồng đội.
- **Điều kiện áp dụng** gồm mã hóa theo vai, mô phỏng đúng nhịp vật lý, cập nhật PPO đúng mẫu, reward kiểm tra được từng mốc và HProxy có năng lực thực hiện hành động quan trọng. Với cùng ngân sách tick, PPO-BC có ít hơn 28,5% mẫu PPO, nên chưa thể tách ảnh hưởng của đối tác khỏi số mẫu học.

**Kết luận.** Có thể triển khai cả SP và PPO-BC trong FWG. SP cung cấp mốc năng lực điều khiển và phối hợp với bản sao. PPO-BC phù hợp để ưu tiên thử ở cơ chế hỗ trợ chéo như L3. Với L5 nên bổ sung seed trước khi chọn phương pháp. Với L6–7 cần đo đường tiếp cận từng cơ chế và với L8 cần kiểm tra cửa sổ đồng bộ. Chưa có căn cứ khẳng định ưu thế phổ quát, khả năng chuyển sang level chưa học hoặc hiệu quả với người thật.

## Nguồn và cách kiểm tra

Dữ liệu gốc từ [Human-AI-Coordination tại edfece2](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/edfece2a65559b980f63b930f31f45cf602adb90). Xem [đánh giá SP](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/overcooked/results/evaluation/formal_selfplay/README.md), [đánh giá PPO-BC](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/overcooked/results/evaluation/formal_ppo_bc/README.md), [đối chiếu bài gốc](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/overcooked/reports/paper_comparison/paper_vs_implementation.md), [quy trình FWG](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/coordination_evaluation/evaluation_protocol.md) và [phân tích hành vi FWG](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/results/performance_analysis/performance_evaluation_report.md).

Trong gói dữ liệu, xem [so sánh môi trường](environment_comparison.md), [cấu hình và thành phần](method_component_comparison.md) và [phân tích điều chỉnh](adaptation_analysis.md). Mở `cross_environment_analysis.ipynb` để tái tạo bảng và biểu đồ. Tệp `overcooked_experiment_summary.csv` chứa 75 dòng gốc và 30 dòng gộp. Lọc bỏ `player_order=combined` khi đếm episode. Quy ước các cột, nguồn và lệnh chạy có trong README.
