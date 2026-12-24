# Thành phần giữ lại, điều chỉnh và xây mới

Ba mốc đối chiếu là [nghiên cứu 2019](https://arxiv.org/pdf/1910.05789), bản tái hiện Overcooked dựa trên [mã RLlib của tác giả](https://github.com/HumanCompatibleAI/overcooked_ai/tree/739950a079cdaed5a44fcc662efc40244c205d06) và FWG H1N dùng khi huấn luyện chính thức. “Giữ” áp dụng cho nguyên lý thuật toán. Không có phép chuyển trọng số, cũng chưa kiểm chứng hai framework cho cùng cập nhật số học.

| Thành phần | Overcooked tái hiện | FWG | Phân loại và lý do |
|---|---|---|---|
| Học PPO | Policy categorical, value, PPO clip, GAE, minibatch | Giữ các nguyên lý trên | Giữ · cùng bài toán quyết định tuần tự |
| Self-play | Hai vị trí dùng chung PPO, xác suất BC bằng 0 | Hai vai dùng chung trọng số, lấy mẫu riêng | Giữ · đánh giá được hiệu quả với bản sao |
| PPO-BC | BC cố định theo lịch, chỉ cập nhật PPO | Chọn đối tác đầu episode, gán vai ngẫu nhiên đều, loại mẫu BC khỏi loss PPO | Giữ nguyên lý, điều chỉnh bộ thu thập để tách mẫu theo vai |
| HProxy | Cố định trước đánh giá, tách khỏi BC huấn luyện | Cùng một HProxy mỗi level cho cả hai phương pháp | Giữ · tránh chọn đối tác theo kết quả PPO |
| Mã hóa | Không gian lossless và CNN | 24 giá trị theo vai và 40 ô vật thể × 16 | Xây mới do vận tốc, hình học, nguy hiểm và cơ chế |
| Hành động | Sáu lệnh trên lưới | MultiDiscrete([6,6]), thứ tự Fireboy rồi Watergirl, giữ tối đa hai tick | Xây mới do vật lý và điều khiển đồng thời |
| Kiến trúc PPO | Ba lớp tích chập 25 bộ lọc mỗi lớp, ba dense rộng 64, không LSTM | Thân chung 664 → 64 → 64 tanh, đầu ra 6 logits và value vô hướng | Điều chỉnh theo đầu vào vector, độ rộng là lựa chọn triển khai |
| Human Model | 96 → 64 → 64 → 6, ReLU | 664 → 64 → 64 → 6, ReLU theo vai | Giữ lớp ẩn, đổi đầu vào và nhãn theo giao diện mới |
| Dữ liệu người | File TRAIN và TEST từ bộ Overcooked 2019 | Replay native theo tick, tách bốn nhóm, lọc nhãn theo vai | Xây mới do tần số điều khiển, tránh trùng người giữa các tập |
| Reward | Sparse chung và shaping cá nhân giảm tuyến tính | H1N chung, mốc một lần, tiến độ theo trạng thái | Xây mới theo mục tiêu và cơ chế FWG |
| Kết thúc và GAE | Đánh giá 400 bước | Phân biệt terminal và truncation, chiết khấu theo số tick thực | Điều chỉnh theo nhịp vật lý và mạng chơi |
| Runtime | RLlib, TensorFlow 2 | PyTorch và bộ thu thập joint action | Xây mới do lựa chọn triển khai. Môi trường không bắt buộc dùng PyTorch |
| Lịch và tối ưu | Hệ số theo layout, lịch entropy và KL | Một cấu hình chung, entropy cố định, theo dõi KL xấp xỉ | Điều chỉnh triển khai để đồng nhất các level, chưa có đối chứng chứng minh tối ưu |
| Đánh giá | Điểm đội, số súp, hoán đổi vị trí | Tỷ lệ thắng, chết, timeout, thời gian thắng, phối hợp theo vai | Giữ nguyên tắc đổi đối tác, xây mới cách đo theo nhiệm vụ |

### Cấu hình Overcooked và khác biệt với nghiên cứu gốc

SP và PPO-BC cùng dùng 2 rollout worker, batch 12.000, minibatch 2.000, 8 epoch, entropy 0,2 → 0,1 trong 300.000 đơn vị lịch của RLlib, learning rate cố định theo layout. Mỗi phương pháp dùng tổng 75,06 triệu bước. Trong bảng, lịch BC là khoảng số bước tăng xác suất từ 0 lên 1 cho PPO-BC. SP luôn bằng 0. Các cột chi tiết về gradient, value loss và KL có trong `overcooked_configuration.csv`.

| Layout | LR | γ | λ | Clip | Shaping đến (triệu bước) | Lịch BC (triệu bước) | Epoch BC / seed HProxy |
|---|---:|---:|---:|---:|---:|---|---:|
| Cramped Room | 0,000163 | 0,964 | 0,6 | 0,132 | 4,5 | 0,624–3,756 | 100 / 1 |
| Asymmetric Advantages | 0,000210 | 0,964 | 0,5 | 0,229 | 5 | 0,540–3,756 | 120 / 4 |
| Coordination Ring | 0,000160 | 0,975 | 0,5 | 0,069 | 5 | 1,248–3,756 | 120 / 3 |
| Forced Coordination | 0,000277 | 0,972 | 0,6 | 0,258 | 4 | BC từ đầu | 90 / 0 |
| Counter Circuit | 0,000229 | 0,978 | 0,6 | 0,146 | 5 | 0,936–3,756 | 110 / 5 |

Bài gốc mô tả 20 kênh không gian, dense rộng 32 và BC đầu vào 64. Bản tái hiện dùng encoder mới, dense rộng 64 và BC đầu vào 96. PPO-BC dùng cùng cấu hình tối ưu cơ sở với SP thay cho bộ hệ số riêng và minibatch 800–1.200 của bài gốc. Hai worker hiện tại và 30 môi trường của bài gốc là hai đơn vị khác nhau. Số seed và ngân sách là giới hạn triển khai.

Bài gốc chọn từ năm BC và năm proxy, kỳ vọng proxy tự chơi nhỉnh hơn BC. Nhóm cố định BC seed 0, thử tám HProxy mỗi layout, mỗi ứng viên tự chơi 100 lượt. Cả năm dùng ứng viên có reward cao nhất theo quy tắc dự phòng. Hai file dữ liệu không trùng mã trial trong kiểm tra đã lưu, nhưng có người tham gia trùng khi xét toàn bộ. Không khẳng định chia tách tuyệt đối theo người. Log PPO-BC ghi 6.255 lần PPO được cập nhật và BC đóng băng. Các cờ này không thay thế kiểm tra hash sau mỗi lần cập nhật. SP chỉ còn 16–18 mốc mỗi run.

### Giao diện và cấu hình FWG thực chạy

- **Quan sát.** ID vai 0 hoặc 1, trạng thái bản thân và đồng đội, vận tốc, tiếp đất, giữ nhảy, lịch sử vượt hồ và tới cửa, khoảng cách tương đối đến nguy hiểm và đích. Các ô có cờ hiện diện cho nền, hồ, nút, cần, cửa, thang, thùng, hoa và đích. Vector 1.952 chiều thuộc phiên bản trước. H1N 664 chiều không chứa toàn bộ lịch sử tính thưởng.
- **Reward.** Thắng +30, qua hồ nguy hiểm hợp lệ +3 mỗi vai và hồ, tới cửa lần đầu +3 mỗi vai, tương tác +1 hoặc hợp tác +2 theo ID xác nhận, lần đầu bật điều khiển có liên kết +0,5. Phần thế năng là γΦ(s′) − Φ(s), với trọng số đích 6, chuẩn bị 4, cơ chế 5 và Φ kế bằng 0 khi chết hoặc thắng. Thêm 0,002 × mức giảm tổng khoảng cách Manhattan từ chân tới đích của từng vai, bỏ thành phần này khi chết. Chết và hết giờ không có phạt trực tiếp. Tổng reward vẫn có thể âm. Không giả định toàn bộ H1N bảo toàn policy tối ưu.
- **Thời gian.** Với d tick thực của một quyết định, cộng reward trong khối có chiết khấu từng tick, bootstrap dùng γ mũ d, GAE dùng (γλ) mũ d. γ = 0,995 và λ = 0,95. Thắng hoặc chết dừng bootstrap. Timeout dùng giá trị tại quan sát cuối và cắt đệ quy khi reset.
- **Tối ưu.** 64 môi trường × 64 quyết định chung mỗi rollout, 4 epoch, minibatch 512, LR 0,0003, entropy 0,01, PPO clip 0,2, hệ số value 0,5, gradient clip 0,5. PPO-BC dùng xác suất BC bằng 0 trong 15% ngân sách đầu, tăng tuyến tính đến 1 tại 75%, rồi giữ 1. Mốc 75% là thời điểm đạt xác suất tối đa.
- **Mô hình người.** Dữ liệu 372 lượt, 15 cặp và 30 người tách theo người, cặp, episode giữa bốn tập train/validation của BC và HProxy. Replay lại thay vì cắt vector cũ. Giữ nhãn từng vai ổn định trong khối hai tick và khối cuối hợp lệ, tổng 336.306/346.104. BC seed 0, năm ứng viên HProxy mỗi level. Baseline dùng Adam LR 0,001, batch 512, tối đa 30 epoch, theo dõi NLL validation. Xếp ứng viên theo thắng, tổng reward, ít chết, NLL thấp và seed nhỏ trên bước chọn. Seed HProxy L1–8 lần lượt 0, 2, 3, 0, 3, 4, 3, 4. Đánh giá chính dùng checkpoint PPO cuối cố định.
- **Ngân sách.** 24 run mỗi phương pháp đều vượt ngưỡng 5 triệu tick. SP dùng 120.001.821 tick và 120.376.448 mẫu PPO. PPO-BC dùng 120.001.472 tick, 86.046.111 mẫu PPO và 34.082.145 mẫu BC. Tổng mẫu hai vai bằng hai lần số quyết định chung. Trạng thái COMPLETE_REVIEW_REQUIRED ghi nhận hoàn tất ngân sách và còn yêu cầu rà soát, không tự chứng nhận mọi tiêu chí phát hành.

Nguồn gồm [kiểm toán tái hiện](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/overcooked/reports/reproduction/paper_implementation_comparison.md), [chọn HProxy](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/overcooked/results/evaluation/hproxy_selection/README.md), [cấu hình formal](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/coordination_evaluation/source_delta/configs/formal_training/common.json), [đặc trưng](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/environment/transfer_features.py), [reward](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/environment/transfer_reward.py) và [ghi nhận huấn luyện](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/results/formal_training/README.md).
