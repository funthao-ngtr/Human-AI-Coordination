# Lộ trình project — Giai đoạn 2–6

Theo kế hoạch người thực hiện cung cấp ngày 02/12/2026. Giai đoạn 1 chưa được cung cấp, không tự bổ sung. Số task dùng dạng Giai đoạn.Task; tên Task 1–3 trong artifact Fireboy & Watergirl là tên lịch sử, tương ứng 5.3–5.5.

## Giai đoạn 2 — Xây dựng và tái hiện môi trường thực nghiệm Overcooked

| Task | Công việc | Sản phẩm |
|---|---|---|
| 2.1 | Thiết lập và tích hợp môi trường Overcooked theo phiên bản và repository được sử dụng trong paper. | Môi trường được cài đặt và có thể khởi chạy episode trên hệ thống thực nghiệm. |
| 2.2 | Phân tích và đối chiếu gameplay, state, observation, action space, reward và cơ chế tương tác giữa hai agent với paper và code. | Tài liệu mô tả các thành phần và mức độ tương ứng với paper. |
| 2.3 | Kiểm tra implementation PPO, BC, Human Model và PBT trong repository. | Xác định module dùng trực tiếp, cần tích hợp hoặc điều chỉnh. |
| 2.4 | Kiểm tra và cài đặt dependencies phục vụ huấn luyện. | Môi trường phần mềm đáp ứng yêu cầu chạy các phương pháp được lựa chọn. |
| 2.5 | Kiểm tra dữ liệu Human-Human được sử dụng trong paper. | Dữ liệu được tải, đọc và xác minh cấu trúc, định dạng và khả năng xử lý. |
| 2.6 | Kiểm thử reset, step, action, reward, state transition và episode termination. | Môi trường vượt qua kiểm thử cơ bản và vận hành ổn định. |
| 2.7 | Thiết lập môi trường Kaggle và kiểm tra tài nguyên tính toán. | Kaggle có thể chạy chương trình huấn luyện và sử dụng GPU. |
| 2.8 | Chạy thử PPO Self-play trên Cramped Room để kiểm tra pipeline, tốc độ và checkpoint. | Pipeline hoạt động, có log, checkpoint và runtime ban đầu. |

## Giai đoạn 3 — Tái hiện phương pháp và huấn luyện trên Overcooked

| Task | Công việc | Sản phẩm |
|---|---|---|
| 3.1 | Triển khai Self-play (PPO SP) và PPO-BC theo paper. | Các module thuật toán, bao gồm thành phần cần tích hợp hoặc tự xây dựng. |
| 3.2 | Thiết lập kiến trúc mô hình, xử lý dữ liệu, state và observation theo phương pháp. | Kiến trúc mạng và đầu vào/đầu ra được cấu hình. |
| 3.3 | Xây dựng training pipeline cho hai phương pháp. | Khởi tạo, rollout, cập nhật policy, checkpoint và logging. |
| 3.4 | Thiết lập hyperparameter và quy mô huấn luyện cho 5 layout. | Bảng cấu hình từng phương pháp và layout. |
| 3.5 | Huấn luyện và theo dõi chỉ số qua nhiều random seeds. | Checkpoint, log và learning curves. |
| 3.6 | Ghi nhận khác biệt implementation thực tế và paper. | Bảng đối chiếu thành phần giữ nguyên, điều chỉnh hoặc chưa tái hiện. |

## Giai đoạn 4 — Đánh giá và xác minh kết quả tái hiện trên Overcooked

| Task | Công việc | Sản phẩm |
|---|---|---|
| 4.1 | Thiết lập evaluation protocol theo paper và tài nguyên thực tế. | Layout, đối tác, horizon, số rollout và seeds. |
| 4.2 | Đánh giá Self-play và PPO-BC trên 5 layout. | Bảng kết quả theo phương pháp, layout và seed. |
| 4.3 | Tổng hợp reward, learning curves và performance. | Bảng và biểu đồ thực nghiệm. |
| 4.4 | Đối chiếu kết quả tái hiện với paper gốc. | Báo cáo tương đồng, khác biệt và nguyên nhân. |
| 4.5 | Đánh giá tính ổn định và mức tái hiện thành công. | Báo cáo kết quả, hạn chế và sai khác còn tồn tại. |

## Giai đoạn 5 — Chuyển giao và thích nghi phương pháp sang Fireboy and Watergirl

| Task | Công việc | Sản phẩm |
|---|---|---|
| 5.1 | Khảo sát mechanics và tình huống yêu cầu phối hợp. | Tài liệu gameplay, tương tác, điều kiện hoàn thành và tình huống phối hợp. |
| 5.2 | Thiết kế state, observation và action space từng agent. | Bản thiết kế true state, observation và action space. |
| 5.3 | Thiết kế reward baseline phù hợp gameplay. | Hàm reward baseline cho tiến độ, hoàn thành, chết và tương tác. |
| 5.4 | Thiết kế level với độ khó phù hợp để đánh giá phối hợp. | Bộ level huấn luyện và đánh giá. |
| 5.5 | Xây dựng môi trường Gymnasium và kiểm thử. | Môi trường hỗ trợ reset(), step(), termination và unit test. |
| 5.6 | Thu thập dữ liệu Human-Human để huấn luyện Human Model. | Demonstration Human-Human ghi state, observation, action của hai người chơi. |
| 5.7 | Tích hợp và điều chỉnh Self-play và PPO-BC sang môi trường mới. | Implementation hai phương pháp và tài liệu ghi nhận điều chỉnh. |

## Giai đoạn 6 — Đánh giá phương pháp trên Fireboy and Watergirl

| Task | Công việc | Sản phẩm |
|---|---|---|
| 6.1 | Xây dựng evaluation protocol phù hợp. | Level, seed, số episode và giới hạn thời gian. |
| 6.2 | Huấn luyện và đánh giá phương pháp trên level được chọn. | Checkpoint và bảng kết quả. |
| 6.3 | Đánh giá performance và phối hợp. | Success rate, completion time, death rate, coordination failures. |
| 6.4 | Phân tích khác biệt phương pháp gốc và sau chuyển giao. | Thành phần giữ nguyên, điều chỉnh và ảnh hưởng. |
| 6.5 | Phân tích failure cases và khó khăn chuyển giao. | Báo cáo thất bại, hạn chế và insight. |
| 6.6 | Đề xuất hướng áp dụng và điều chỉnh cho các môi trường phối hợp khác nhau. | Đề xuất dựa trên thực nghiệm và phân tích. |
