# Phân loại thất bại từ dấu vết hành vi

Phạm vi chính gồm SP + HProxy và PPO-BC + HProxy. Dùng cùng luật cho cả hai. Một dòng dữ liệu tương ứng một episode của đội. Nhãn chính mô tả trạng thái đã quan sát. Các cờ phụ giúp tìm những tình huống cần xem lại. Không suy đoán ý định, khả năng nhận thức hoặc trách nhiệm chỉ từ nhãn.

## Kiểm tra kỹ thuật trước khi phân loại

Đối chiếu SHA-256 của hai archive và từng trace, khóa episode, checkpoint HProxy giữa hai phương pháp, thứ tự tick, action repeat, điều kiện dừng, điểm, số lần ra lệnh, mốc cơ chế và tọa độ cuối. Tính lại trạng thái đích từ hình chữ nhật nhân vật 30 × 42 và cửa theo vai ở mọi tick. Xác minh hồ gây chết theo hình học ở tick cuối. Chết ưu tiên hơn thắng, thắng ưu tiên hơn timeout tại tick 3.600. Thiếu dữ liệu, hash sai, kết thúc mâu thuẫn hoặc replay khác log sẽ dừng quy trình để kiểm tra. Tách lượt chưa xác minh khỏi thống kê hành vi đến khi xử lý. Không tự chuyển lỗi đọc file thành timeout.

Không phát hiện bản ghi bất hợp lệ trong 17.600 lượt. Kiểm tra bằng cách chạy lại vật lý chỉ áp dụng cho 39 mẫu. Tái lập được hành vi không loại trừ lỗi logic có thể lặp lại trong engine.

## Thứ tự xác định nhãn chính

Sau bước kiểm tra, bỏ các lượt thắng ra khỏi danh sách thất bại. Áp dụng từ trên xuống, dừng ở điều kiện đầu tiên thỏa mãn. Từ hàng thứ hai trở đi chỉ xét timeout. Mọi lượt thất bại nhận đúng một nhãn.

| Mã | Điều kiện | Giới hạn diễn giải |
|---|---|---|
| hazard | Ít nhất một vai chạm hồ gây chết, khớp trường dead | Fireboy gặp nước, Watergirl gặp dung nham hoặc một trong hai gặp acid. Nếu cùng chết vẫn tính một episode |
| exit_timing | Mỗi vai đều từng ở cửa riêng nhưng không cùng tick | Bao gồm L1–2 có điều hướng độc lập. Chưa biết ai cần chờ |
| team_separate | L8, mỗi vai từng vào vùng cần chung nhưng không có tick cùng vào | Lệch thời điểm tiếp cận |
| team_direction | L8, cả hai cùng vùng ít nhất một tick nhưng chưa từng đồng thời dịch sang phải tại đó | Dùng chuyển động thật, không suy từ lệnh. Gặp trong đối chứng HProxy + HProxy |
| team_access | L8, còn ít nhất một vai chưa từng vào vùng cần chung | Không có cơ hội đồng bộ tại cần. Có thể bị kẹt từ trước cửa AND |
| relay_gap | L5, nút trước từng bật, nút sau chưa từng bật | Thiếu một bước tiếp sức. Có thể đội đã hỗ trợ được lần qua cửa đầu |
| solo_exit | Chỉ một vai từng tới đúng cửa | Khác với chỉ một người đang đứng tại cửa khi hết giờ |
| no_activation | L3–8, chưa ghi nhận nút hoặc cần gạt nào bật, sau khi đã xét các trường hợp trên | Chưa đủ dấu hiệu để gọi là từ chối hỗ trợ |
| mechanism_stall | Đã kích hoạt điều khiển, thiếu ít nhất một ID cơ chế xác nhận và không có mốc mới trong ít nhất 300 tick | Mốc mới gồm lần đầu đến đích của mỗi vai, ID điều khiển hoặc ID sự kiện interaction/cooperation mới |
| other_timeout | Hết giờ và chưa thỏa các điều kiện trên | Giữ nhóm chưa rõ để xem lại, không gán cưỡng ép nguyên nhân |

Ví dụ L8 có thể vừa chững vừa tới cần khác lúc. Nhãn chính là team_separate, cờ mechanism_stall vẫn giữ. Nếu đã bật cần chung rồi cả hai tới cửa khác lúc, ưu tiên exit_timing. Nếu một vai từng tới cửa rồi rơi vào hồ, lấy hazard. Các mã áp dụng theo cơ chế của tám level đã quan sát, cần hiệu chỉnh trước khi dùng trên level mới.

## Cờ bổ sung và quan hệ với nhóm lỗi đề xuất

| Nhóm | Dấu hiệu có thể kiểm tra | Điều chưa xác định |
|---|---|---|
| Điều khiển cá nhân | no_jump khi ít nhất một người chết không có action 3–5 trong 30 tick cuối tính cả tick chết. Có cờ riêng theo vai và policy | Có thể đã nhảy từ trước, đang ở trên không hoặc không còn cơ hội né. Có lệnh nhảy cũng chưa chắc đã cất chân |
| Nguy hiểm | hazard, loại hồ, nhân vật và policy điều khiển. victim=both khi cả hai chết | Vai bị chết chưa xác định được người gây ra tình huống |
| Thời điểm | exit_timing, team_separate, team_direction. near_miss nếu khoảng cách nhỏ nhất giữa hai tập tick ở cửa ≤30 tick trong lượt lệch đích | Không dùng chênh lần đến đầu tiên để thay cho khoảng cách nhỏ nhất |
| Hỗ trợ | relay_gap, support và các ID cửa/thang theo bộ đo chính thức | Không ghi nhận sự kiện hỗ trợ chưa đủ kết luận không hỗ trợ. L5 có lượt thắng thiếu cờ |
| Chờ hoặc bế tắc | static300 khi timeout, không thêm mốc ≥300 tick và tọa độ x,y của cả hai bất biến suốt 300 tick cuối. lone_wait khi chỉ một vai ở đích liên tiếp ≥300 tick trong timeout | Chặn bởi vật cản hoặc chờ hợp lý cũng có thể thỏa điều kiện. Không gọi mọi chững là deadlock |
| Điều hướng kém hiệu quả | loop khi timeout, không có mốc mới ≥300 tick và ít nhất một vai đi ngang tích lũy ≥300 px trong 300 tick cuối, dịch chuyển ròng ngang ≤30 px | Có thể đang căn nhảy hay chờ cửa. Đây là tín hiệu đảo chiều, không đo tối ưu đường đi |
| Thích nghi đối tác | So sánh SP + SP với SP + HProxy, PPO-BC + BC với PPO-BC + HProxy theo level. Kiểm tra thêm HProxy + HProxy | Khác đối tác thay cả động lực học. Không gán lỗi thích nghi cho từng episode |
| Kỹ thuật | Kiểm tra tính toàn vẹn trước phân loại, phát lại mẫu, rà sự khác biệt giữa trạng thái và bộ đo | Lỗi chỉ số cần đánh giá riêng với lỗi vật lý hoặc checkpoint |

300 tick là 5 giây. Chọn mốc này theo cửa sổ chững của protocol. 30 tick là 0,5 giây. Các ngưỡng khoảng cách, đảo chiều và chờ là quy tắc mô tả bổ sung. Có kiểm tra độ nhạy static ở 150 và 600 tick. Các cờ có thể chồng lấn, không cộng các tỷ lệ cờ để ra tỷ lệ thất bại.

## Đo cơ chế đặc thù

- L7, thang đạt đỉnh khi y = 863. Chạm ở đỉnh khi thân nhân vật chồng theo chiều ngang với đoạn [805,895) và chân cách đỉnh thang tối đa 4 px tại cùng tick. Đây là kiểm tra hình học, chưa chứng minh đi trọn chuyến. Mốc hỗ trợ chính thức còn cần đi từ đầu đến cuối và đối tác cần thiết cho chuyển động thang.
- L8, theo Lever.update, mở rộng hình chữ nhật cần chung [940,610,30,10] thêm 30 px ngang và 34 px dọc quanh tâm. Vùng va chạm là [925,985) × [593,637). Kiểm tra giao dương với thân mỗi nhân vật sau chuyển động. Muốn bật cần, cả hai phải có Δx > 0 cùng tick trong vùng. Dùng tọa độ spawn cho Δx đầu tiên. Kiểm tra chéo với ID L15_TEAM.
- L3–8 có cờ chính thức one_exit, missed_overlap và mechanism_stall. Phân tích này dùng thêm lịch sử tới cửa của L1–2, không thay thế chỉ số coordination failure proxy trong báo cáo trước.

Nguồn triển khai gồm [tính metric](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/adf934a4966fd2df98f414474e9eb0b5be46a341/fireboy_watergirl/coordination_evaluation/metrics_calculator.py), [vật thể](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/adf934a4966fd2df98f414474e9eb0b5be46a341/fireboy_watergirl/game_engine/objects.py), [mốc hợp tác](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/adf934a4966fd2df98f414474e9eb0b5be46a341/fireboy_watergirl/environment/milestones.py) và [protocol](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/adf934a4966fd2df98f414474e9eb0b5be46a341/fireboy_watergirl/coordination_evaluation/evaluation_protocol.md). Quy tắc thực thi nằm trong `patterns.py`, `extract_evidence.py` và `mechanism_evidence.py`.
