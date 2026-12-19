# Từ điển chỉ số và cách tổng hợp

**Đơn vị tính** là một episode của đội. Một ô gồm cùng level, cặp, seed PPO và vai agent thứ nhất. Gọi N là số episode hợp lệ trong ô, Tᵢ là tick cuối và Sᵢ, Dᵢ, Qᵢ lần lượt là biến 0/1 cho success, death, timeout. Tỷ lệ trong CSV thuộc [0,1]. Nhân 100 khi trình bày dưới dạng phần trăm.

## 1. Kết thúc và tính toàn vẹn

Xét mỗi tick theo thứ tự sau, kể cả tick thứ 3.600.

1. Có nhân vật chết → death, terminated=true, truncated=false. Hai nhân vật cùng chết vẫn chỉ là một episode death.
2. Không chết, cả hai đang chạm đúng đích → success, terminated=true, truncated=false. Đã từng đến rồi rời đi chưa đủ.
3. Chưa terminal và đạt 3.600 tick → timeout, terminated=false, truncated=true.
4. Trường hợp khác phải tiếp tục. Mất tick, hành động đổi giữa hai tick của một quyết định, dòng sau terminal, cờ trái ngược hay reward không hữu hạn đều làm kiểm tra thất bại. Không chuyển lỗi kỹ thuật thành timeout.

Kiểm tra Sᵢ + Dᵢ + Qᵢ = 1. Thời lượng một quyết định là một hoặc hai tick, singleton chỉ có thể nằm cuối. Mỗi lượt đếm ceil(Tᵢ/2) quyết định cho từng vai. Fireboy chết do nước hoặc acid, Watergirl chết do dung nham hoặc acid. Dùng dead_agents của engine.

## 2. Hoàn thành, an toàn, thời gian và reward

| Cột | Công thức trong một ô | Diễn giải |
|---|---|---|
| success_rate (SR) | Σ Sᵢ / N | Chỉ số chính. Cả đội hoàn thành. |
| death_rate | Σ Dᵢ / N | Rủi ro chết trước khi hoàn thành. |
| timeout_rate | Σ Qᵢ / N | Không chết và chưa cùng về đích khi hết giờ. |
| fire_death_rate, water_death_rate | Σ 1[vai có trong deadᵢ] / N | Rủi ro theo nhân vật trên mọi lượt. Có thể cùng chết nên không cộng hai tỷ lệ để suy ra death_rate. |
| mean_ticks | Σ Tᵢ / N | Độ dài mọi lượt. Chết sớm cũng làm số này nhỏ. |
| success_ticks | Σ SᵢTᵢ / Σ Sᵢ | Hiệu quả thời gian có điều kiện thành công. Đọc kèm số lượt thành công. Chia 60 để đổi sang giây mô phỏng. |
| raw_return | Trung bình của Σ từ t=1 tới Tᵢ của rᵢₜ | Tổng H1N chưa chiết khấu, tính một lần cho đội. |
| discounted_return | Trung bình của Σ từ t=1 tới Tᵢ của 0,995^(t−1) × rᵢₜ | Chiết khấu theo physics tick. Đối chiếu với tổng reward macro nhân 0,995 lũy thừa số tick đã qua trước quyết định. |

Ở đây rᵢₜ là tổng các thành phần H1N tại một tick. Không cộng lại reward của hai vai hay chiết khấu lần hai. Do shaping, một lượt thành công có thể có raw return âm. Reward hỗ trợ chẩn đoán và không quyết định nhãn kết thúc.

## 3. Phối hợp

Gọi fᵢ và wᵢ là tick đầu tiên Fireboy và Watergirl chạm đích tương ứng. Gọi Mₗ là tập ID cửa và thang nâng của level trong YAML. Vᵢ gồm các ID khác nhau mà MilestoneTracker xác nhận là interaction hoặc cooperation trong toàn bộ episode. Thu sự kiện ở **từng tick** để không bỏ qua tick thứ nhất của action repeat.

| Cột | Công thức | Phạm vi và giới hạn |
|---|---|---|
| exit_gap | Trung bình trị tuyệt đối của fᵢ − wᵢ trên lượt thành công | Độ lệch lần đến đầu, tính bằng tick. Không đồng nghĩa với tổng thời gian chờ vì một vai có thể rời đi rồi trở lại. |
| one_exit_timeout_rate | Σ 1[timeout và đúng một vai đang ở đích lúc kết thúc] / N | Mẫu số gồm mọi lượt, áp dụng cả L1–2. |
| mechanism_coverage | Trung bình của số ID trong Vᵢ chia cho số ID trong Mₗ | L3–8. Mỗi ID tính tối đa một lần. Chạm cần gạt hoặc cửa mở chưa đủ để tính. L1–2 để trống. |
| support_rate | Σ 1[có ít nhất một sự kiện cooperation] / N | Chỉ L5–7 có detector hỗ trợ qua cửa nút bấm hoặc thang nâng. L3, L4, L8 dùng interaction nên ô này để trống. Không coi giá trị thiếu là 0. |
| flag_rate | Σ 1[ít nhất một cờ ở dưới] / N | L3–8. Một lượt có nhiều cờ chỉ tính một lần. Không áp dụng L1–2. |

Tracker xác nhận cơ chế theo quy tắc bảo thủ của engine. Cửa cần có chuyển động đi qua hợp lệ và tác nhân điều khiển truy được. Với sự kiện cooperation cần hỗ trợ từ đối tác. Thang cần hành trình nâng đủ điều kiện. Độ phủ 100% chưa bảo đảm cả hai đến đích. Thành công cũng có thể xảy ra khi tracker không ghi đủ mọi ID. Không dùng số lần bật công tắc làm bằng chứng trực tiếp cho hợp tác thành công.

### Cờ nghi ngờ thất bại phối hợp

Chỉ gắn trên **timeout ở L3–8**. Giữ nguyên nhãn timeout. Xem lại trajectory để phân biệt lỗi định hướng, sai nhịp, thiếu khả năng nhảy và hạn chế của đối tác.

| Cờ | Điều kiện quan sát được |
|---|---|
| one_exit | Đúng một nhân vật ở đúng đích tại tick 3.600. |
| missed_overlap | Hai vai đều đã chạm đúng đích ít nhất một lần nhưng chưa bao giờ cùng ở đích khi còn sống. |
| mechanism_stall | Đã kích hoạt ít nhất một nút hoặc cần gạt, còn thiếu ID trong Mₗ và Tᵢ − last_progress ≥ 300. |

last_progress là tick gần nhất có **một mốc mới** gồm lần đầu kích hoạt một điều khiển, lần đầu có một ID trong Vᵢ hoặc lần đầu một vai tới đích. Khởi tạo bằng 0. Bật lại cùng nút không làm mới mốc. Ngưỡng 300 tick tương ứng 5 giây mô phỏng, do protocol này đề xuất trước formal. Đây là bộ lọc tình huống đáng xem, chưa có nhãn người để ước lượng độ chính xác. Timeout không cờ vẫn được giữ. Death không được suy diễn thành lỗi phối hợp.

## 4. So sánh theo cặp và tổng hợp

1. Trong mỗi ô tính các công thức trên. Tách vai theo agent thứ nhất. Cặp đối xứng dùng một ô both.
2. Trong mỗi level và seed train, lấy trung bình đều hai vai cho từng cặp bất đối xứng. Chênh vai bằng 100 × (SR_fire − SR_water) đpt. Số âm nghĩa là vai Watergirl có SR cao hơn.
3. Với cùng level l và seed s, tính Δₗₛ = 100 × [SRₗₛ(PPO-BC + HProxy) − SRₗₛ(SP + HProxy)]. Dương có lợi cho PPO-BC. Báo cáo Δₗ là trung bình ba Δₗₛ, SD mẫu bằng căn bậc hai của tổng bình phương độ lệch chia (n − 1). Không trừ hai SD. Để trống SD khi n < 2.
4. Với mỗi cặp, by_level lấy trung bình đều các seed sau khi gộp vai. by_role giữ vai rồi lấy trung bình qua seed. HProxy + HProxy có một nhóm, không tính SD giữa seed PPO. Macro là trung bình đều các level đã chạy. Macro của Δ bằng trung bình các Δₗ. In danh sách level và n cùng mọi báo cáo.
5. Không có lượt thành công thì success_ticks và exit_gap không xác định. Ở mỗi tầng chỉ lấy các giá trị xác định, ghi số đơn vị hợp lệ. Không gán 0 hoặc 3.600 cho thời gian thành công bị thiếu. SR, death_rate và timeout_rate luôn dùng mọi lượt, kể cả seed thất bại hoàn toàn.

Ví dụ minh họa, nếu SP đạt 20% và 40% giữa hai vai, còn PPO-BC đạt 30% và 50%, SR gộp lần lượt là 30% và 40%. Δ bằng +10 đpt. Đây là ví dụ tính toán, không phải kết quả formal.
