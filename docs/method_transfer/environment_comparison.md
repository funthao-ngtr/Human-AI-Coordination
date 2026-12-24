# Đặc điểm hai môi trường

Đơn vị cần tối ưu thay đổi từ số lần hoàn tất một chuỗi sản xuất trong thời hạn cố định sang khả năng cả đội vượt qua một chuỗi điều kiện trong một mạng chơi. Hai nhiệm vụ đều cần phối hợp, nhưng cách ghi nhận tiến bộ và hậu quả của hành động sai khác nhau.

| Khía cạnh | Overcooked của nhóm | FWG trong thí nghiệm H1N | Hệ quả cho chuyển giao |
|---|---|---|---|
| Mục tiêu | Chuẩn bị nguyên liệu, nấu, lấy súp và giao nhiều lần | Cả hai còn sống và ở đúng cửa riêng cùng một tick | FWG có thể mất toàn bộ kết quả vì lệch thời điểm ở bước cuối |
| Không gian | Lưới nhà bếp, vị trí, hướng, vật cầm, nồi và quầy | Vật lý 2D, trọng lực, vận tốc, trạng thái giữ nhảy, va chạm, nút và thang | Cùng vị trí nhưng vận tốc khác có thể cần hành động khác |
| Quan sát PPO | Tensor không gian từ bộ mã hóa lossless của bản RLlib | Một vector float32 664 chiều cho mỗi vai | Phải biểu diễn khoảng cách đến mép hồ và trạng thái cơ chế |
| Quan sát BC/HProxy | 96 đặc trưng mỗi người chơi | Dùng cùng giao diện 664 chiều với PPO | Phải dựng lại trạng thái từ bản ghi hành động người thật |
| Hành động | Lên, xuống, trái, phải, đứng yên, tương tác | Đứng yên, trái, phải, nhảy, nhảy trái, nhảy phải | Cùng sáu lựa chọn nhưng ý nghĩa khác, cơ chế phụ thuộc va chạm và hướng |
| Thời gian | Chọn đồng thời mỗi bước, đánh giá đủ 400 bước | 60 tick/giây, giữ lệnh tối đa 2 tick, tối đa 1.800 quyết định | Nhảy sớm hay muộn một quyết định có thể đổi điểm tiếp đất |
| Kết thúc | Tính tổng giao súp đến hết thời hạn | Thắng hoặc chết dừng ngay, hết 3.600 tick mà chưa kết thúc là timeout | Tách kết quả cuối cùng khỏi tổng shaping và thời gian có điều kiện |
| Reward | Điểm đội +20/súp, thêm shaping cá nhân giảm dần khi train | Reward chung cho điều hướng, vượt hồ, cơ chế và đích, +30 khi cùng thắng | Không so trực tiếp tổng reward hai game |
| Vai | Hai đầu bếp có cùng tập kỹ năng, vị trí và bố cục có thể giới hạn việc ai làm được gì | Fireboy chết trong nước, Watergirl chết trong dung nham, acid nguy hiểm cho cả hai. Cửa đích có chủ | Tách thống kê theo vai, mô hình dùng chung cần biết vai và rủi ro riêng |
| Sai lầm | Có thể mất thời gian, cản đường, giảm sản lượng, thường còn cơ hội sửa | Một lần rơi sai hồ kết thúc cả lượt. Đứng sai vị trí có thể làm hỏng cả chuỗi tiếp sức | Ghi nhận chết, kẹt, mốc mở cửa và lệch thời điểm riêng |

### Mức độ phụ thuộc theo nhiệm vụ

Ở Cramped Room, đường đi hẹp làm tăng nguy cơ chặn nhau. Asymmetric Advantages phân bổ cơ hội theo vị trí, còn Forced Coordination cần chuyển vật qua vùng ngăn cách. Trong Coordination Ring và Counter Circuit, phân luồng và tổ chức chuyển vật ảnh hưởng số vòng giao súp. Cùng mức điểm có thể đến từ nhiều cách phân công. Không thể gán lỗi hành vi cụ thể chỉ từ điểm episode.

| Level | Điều kiện cần kiểm tra | Dấu hiệu nên đo trước khi kết luận lỗi phối hợp |
|---|---|---|
| L1–2 | Điều hướng và nhảy riêng, cùng kết thúc | Nhân vật chết, loại hồ, thời điểm cất và tiếp đất |
| L3 | Mỗi bên mở đường cho bên kia | Hai cần gạt, hai lần chạm đích đầu tiên và thời gian cùng ở đích |
| L4 | Kích hoạt đúng hai cần theo màu để mở cửa AND | Đã tới cần của mình chưa, có chết trước lúc đủ hai điều kiện không |
| L5 | Giữ nút trước, bạn qua giữ nút sau, người đầu đi tiếp | Bàn giao hỗ trợ, từng người có qua cửa và ở lại đích không |
| L6 | Vượt nhiều tầng, tiếp sức ở cửa giữa, mở cửa cuối | Tách khả năng tiếp cận khỏi lỗi thứ tự hỗ trợ |
| L7 | Phối hợp gọi và dùng thang trước khi đổi lượt ở cửa | Phân biệt bật công tắc, lên được tầng và hỗ trợ cửa cuối |
| L8 | Hai cần cá nhân và tác động chung đúng hướng | Cửa sổ cả hai ở vùng kích hoạt, hướng và thời điểm tác động |

L3 và L5 đều cần kết thúc đồng thời, nhưng chỉ L5 có trao đổi nhiệm vụ giữ nút. Tỷ lệ hỗ trợ relay để trống ở level không áp dụng. Việc hai người từng chạm cửa nhưng không thắng là dấu hiệu lệch thời điểm có thể kiểm tra lại. Nó chưa xác định ai sai, lý do rời cửa hay lỗi kỹ thuật. Timeout đơn lẻ cũng có thể do điều khiển hoặc chưa tiếp cận được cơ chế.

Nguồn đối chiếu gồm [cấu hình Overcooked](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/overcooked/reports/reproduction/paper_implementation_comparison.md), [giao diện FWG](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/docs/method_transfer/environment_interface.md) và [mô tả level dùng khi đánh giá](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/edfece2a65559b980f63b930f31f45cf602adb90/fireboy_watergirl/coordination_evaluation/evaluation_levels.yaml).
