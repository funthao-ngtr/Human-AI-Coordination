# Giới hạn nghiên cứu và đề xuất kiểm chứng

**Phạm vi kết luận.** Dữ liệu mô tả hai chính sách ghép cùng một HProxy đã chọn ở mỗi level. Có bằng chứng trực tiếp về hành động, vị trí, trạng thái cơ chế, va chạm và kết quả. Mục đích, khả năng hiểu đối tác, lý do chọn hành động và phản ứng của người thật chưa được quan sát.

| Giới hạn | Rủi ro với kết luận | Cách kiểm tra tiếp |
|---|---|---|
| Ba training seed và một HProxy mỗi level | 100 lượt stochastic trong cùng ô dùng lại checkpoint. L5 có 195 lượt PPO-BC thắng nhưng toàn bộ ở seed 1 | Tăng training seed và đánh giá chéo với nhiều checkpoint HProxy độc lập. Báo cáo biến động theo cả hai trục |
| Chênh lệch số mẫu PPO | Cân tick vẫn để lại chênh lệch 28,5% số mẫu PPO trên FWG | Chạy thêm nhánh dừng theo số mẫu PPO, giữ nhánh cân tick để đánh giá chi phí |
| Giới hạn nhiệm vụ | Chính sách riêng từng level L1–8. L6–7 tất cả tổ hợp cùng 0% | Đo phân đoạn từ spawn đến điều khiển, đi qua cơ chế rồi đến đích. Kiểm tra riêng L9–10 với thiết kế đánh giá level mới |
| Human Model | 15 cặp người, dữ liệu lặp khác nhau và thiếu thất bại ở một số level. Chỉ số imitation dễ ưu ái hành động kéo dài | Thu thập thêm thao tác hiếm, lượt chưa hoàn thành và cách phục hồi, tách người chơi. Đo mốc chuyển hành động và khả năng phối hợp với người thật |
| Quy tắc phân loại | Cùng một timeout có nhiều dấu hiệu. Ưu tiên nhãn làm thay đổi tỷ trọng các nhóm | Giữ các cờ gốc. Lấy mẫu ngẫu nhiên phân tầng cả ca có cờ và không có cờ, cho hai người gán nhãn độc lập, báo cáo độ đồng thuận |
| Thiên lệch do cơ hội | Không có lỗi lệch giờ ở cần vì chưa từng tới cần. Đánh giá số lượt lỗi đơn lẻ có thể xếp sai phương pháp | Báo cáo đồng thời mẫu số toàn bộ và mẫu số đã tiếp cận. Với 0 cơ hội, tỷ lệ có điều kiện để trống |
| Cặp cùng seed | Đổi policy thay đổi trạng thái và phản ứng của HProxy. Một lệnh khác có thể phát sinh từ nhiều tick trước | Lưu trạng thái ngay trước quyết định, thay đổi có kiểm soát một điều kiện và mô phỏng phần còn lại theo policy |
| Bộ đo và kiểm thử | Sự kiện hỗ trợ yêu cầu điều kiện chặt. Phát lại trên cùng engine không phát hiện mọi sai lệch của chính engine | Kiểm thử độc lập va chạm, tín dụng hỗ trợ và cửa đang đóng. So với video hoặc nhãn người ở các trường hợp thiếu mốc |
| 39 mẫu minh họa | Mẫu chủ đích ưu tiên tình huống có giá trị chẩn đoán. Không phải mẫu ngẫu nhiên | Dùng toàn bộ episode để tính tỷ lệ. Chọn tập riêng để thẩm định định nghĩa trước khi đánh giá đợt tiếp theo |

## Ba đề xuất có thể kiểm chứng

1. **L8, tách tiếp cận và đồng bộ.** Giữ cùng checkpoint và đo phản ứng trong trạng thái đã qua cửa AND, thay thời điểm HProxy tới cần. Với PPO-BC ưu tiên xác suất vào vùng. Với SP đo tỷ lệ cùng tick trong các lượt cả hai đã tới và tỷ lệ bật đúng hướng khi cùng vùng. Báo cáo riêng từ spawn chuẩn để tránh lẫn với điểm chính thức.
2. **L3 và L5, kiểm tra hành vi ở lại đích.** So sánh chính sách gốc với can thiệp giữ vị trí tạm thời khi đã tới cửa và không còn cần hỗ trợ. Đo số lượt phục hồi từ lệch đích, số lượt chặn đối tác, số lần phải rời cửa trợ giúp và thời gian thắng. Tách theo vai và seed.
3. **L1, L2 và L4, kiểm tra kỹ năng nhảy.** Ghi lệnh bắt đầu nhảy, tiếp đất và khoảng cách tới hồ khi còn có thể nhảy. So sánh nhiều HProxy ở cùng vai với cùng PPO, kiểm soát thời gian tiếp xúc nguy hiểm. Chỉ kết luận có thể tránh chết nếu đã thử hành động thay thế trong cùng trạng thái.

Đây là các phép thử đề xuất. Báo cáo hiện tại không dùng kết quả giả định của chúng. Các liên hệ với reward, dữ liệu người và nhịp điều khiển được ghi trong [phân tích khó khăn](transfer_challenges.md).
