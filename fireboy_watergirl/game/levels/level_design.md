# Task 2 — Thiết kế level (V3)

## 1. Phạm vi và nguồn

Nguồn: Fireboy_Watergirl_10_Maps_v3.zip; game/level.py, game/objects.py, game/main.py, env/firewater_env.py, env/state.py, env/observation.py. Bộ 10 level thay thế bộ 8 level thử nghiệm trước đây. Các JSON là bản xuất cấu hình khởi tạo thực tế từ Level, không phải loader mới; game V3 vẫn khởi tạo bằng Python. Tọa độ pixel [x,y,w,h], gốc trên trái; nền đất được biểu diễn ngầm bởi ground_y. Hoa tự sinh trên bậc phụ được tính vào thống kê.

## 2.1. Cơ chế và tiêu chí

- Di chuyển trái/phải, nhảy, bậc nền, hồ lava (nguy hiểm cho Watergirl), water (nguy hiểm cho Fireboy), acid (nguy hiểm cho cả hai).
- Hoa theo màu là mục tiêu phụ; điều kiện thắng RL là cả hai chạm cửa đích đúng màu và không chết.
- Nút nhấn giữ trạng thái khi có nhân vật phù hợp; cần gạt đổi trạng thái theo hướng di chuyển, có thể giới hạn nhân vật hoặc yêu cầu hai người. Cửa/thang nâng liên kết bằng target ID; mặc định OR (any), AND (all) khi khai báo.
- Không có đá trong bộ 10 map. Camera cố định, crop 25% phía trên, không đổi tọa độ vật lý. Observation RL chia sẻ trạng thái có cấu trúc, không đồng nhất biểu diễn với hình ảnh GUI.
- Một lần chết kết thúc episode RL; GUI bắt đầu lại level.

| Điểm | Navigation N | Interaction I | Coordination C |
|---|---|---|---|
|0|Không chướng ngại|Không cơ chế|Không phụ thuộc|
|1|Đường đơn giản|Một thao tác|Phân công độc lập|
|2|Nhiều hồ/bậc|Nhiều thao tác đơn giản|Phụ thuộc bổ sung|
|3|Nhiều tầng, đổi hướng|Chuỗi cơ chế|Hỗ trợ qua lại hoặc tuần tự|
|4|Tuyến dài, nhiều giai đoạn|Nhiều cơ chế kết hợp|Đồng bộ hoặc tổng hợp|

Điểm N/I/C là đánh giá thiết kế định tính, không phải số đo thực nghiệm; nhãn EASY/NORMAL/HARD/SUPREME lấy từ source. Không giả định độ khó tăng đơn điệu trên từng trục.

## 2.2–2.3. Thiết kế từng level

### Level 01 — Basic Navigation
- Map gốc 2; EASY; train; N/I/C = 1/0/0.
- Kích thước 1200×700; spawn Fireboy [80, 578], Watergirl [140, 578]; cửa đích: [('fire', [1010, 542, 62, 78]), ('water', [1100, 542, 62, 78])].
- 0 nền phụ; lava/water/acid = 1/1/0; 0 nút, 0 cần gạt, 0 cửa điều khiển, 0 thang, 2 hoa.
- Yêu cầu dự kiến: Vượt hồ theo thuộc tính; hai nhân vật tự đến đích.
- Kiểm thử: completed. Xem JSON tương ứng để biết tọa độ và liên kết chính xác.

### Level 02 — Independent Routes
- Map gốc 3; EASY; train; N/I/C = 2/0/0.
- Kích thước 1200×700; spawn Fireboy [1030, 578], Watergirl [100, 578]; cửa đích: [('fire', [605, 342, 62, 78]), ('water', [550, 342, 62, 78])].
- 3 nền phụ; lava/water/acid = 1/1/1; 0 nút, 0 cần gạt, 0 cửa điều khiển, 0 thang, 5 hoa.
- Yêu cầu dự kiến: Xuất phát đối diện, dùng bậc trung tâm để hội tụ.
- Kiểm thử: completed. Xem JSON tương ứng để biết tọa độ và liên kết chính xác.

### Level 03 — Mirror Chambers
- Map gốc 6; NORMAL; train; N/I/C = 1/2/2.
- Kích thước 1200×700; spawn Fireboy [80, 578], Watergirl [1080, 578]; cửa đích: [('fire', [510, 542, 62, 78]), ('water', [650, 542, 62, 78])].
- 0 nền phụ; lava/water/acid = 0/0/0; 0 nút, 2 cần gạt, 2 cửa điều khiển, 0 thang, 2 hoa.
- Yêu cầu dự kiến: Fireboy mở cửa bên phải cho Watergirl; Watergirl mở cửa bên trái cho Fireboy.
- Kiểm thử: completed. Xem JSON tương ứng để biết tọa độ và liên kết chính xác.

### Level 04 — Reservoir Split
- Map gốc 8; NORMAL; train; N/I/C = 2/2/2.
- Kích thước 1200×700; spawn Fireboy [80, 578], Watergirl [140, 578]; cửa đích: [('fire', [1000, 542, 62, 78]), ('water', [1090, 542, 62, 78])].
- 0 nền phụ; lava/water/acid = 1/1/0; 0 nút, 2 cần gạt, 1 cửa điều khiển, 0 thang, 2 hoa.
- Yêu cầu dự kiến: Mỗi nhân vật kích hoạt cần gạt đúng màu; cửa AND mở khi cả hai active.
- Kiểm thử: completed. Xem JSON tương ứng để biết tọa độ và liên kết chính xác.

### Level 05 — Reference Temple I - Relay
- Map gốc 1; HARD; train; N/I/C = 1/2/3.
- Kích thước 1200×700; spawn Fireboy [80, 578], Watergirl [140, 578]; cửa đích: [('fire', [1000, 542, 62, 78]), ('water', [1090, 542, 62, 78])].
- 0 nền phụ; lava/water/acid = 0/0/0; 2 nút, 0 cần gạt, 1 cửa điều khiển, 0 thang, 2 hoa.
- Yêu cầu dự kiến: Giữ nút trước cửa, đối tác qua cửa giữ nút sau, rồi người thứ nhất qua.
- Kiểm thử: completed. Xem JSON tương ứng để biết tọa độ và liên kết chính xác.

### Level 06 — Loopback Temple
- Map gốc 7; HARD; train; N/I/C = 3/3/3.
- Kích thước 1750×1200; spawn Fireboy [90, 1093], Watergirl [145, 1093]; cửa đích: [('fire', [480, 427, 62, 78]), ('water', [640, 427, 62, 78])].
- 6 nền phụ; lava/water/acid = 1/1/1; 2 nút, 1 cần gạt, 2 cửa điều khiển, 0 thang, 7 hoa.
- Yêu cầu dự kiến: Leo nhiều tầng; relay ở tầng giữa; cần gạt mở cửa cuối.
- Kiểm thử: smoke only. Xem JSON tương ứng để biết tọa độ và liên kết chính xác.

### Level 07 — Central Lift
- Map gốc 11; HARD; train; N/I/C = 3/3/3.
- Kích thước 1700×1150; spawn Fireboy [260, 1043], Watergirl [330, 1043]; cửa đích: [('fire', [1260, 587, 62, 78]), ('water', [1360, 587, 62, 78])].
- 4 nền phụ; lava/water/acid = 1/1/0; 2 nút, 2 cần gạt, 1 cửa điều khiển, 1 thang, 3 hoa.
- Yêu cầu dự kiến: Điều khiển thang nâng và tiếp cận tầng trên; relay qua cửa cuối.
- Kiểm thử: smoke only. Xem JSON tương ứng để biết tọa độ và liên kết chính xác.

### Level 08 — Team Synchronization
- Map gốc 15; HARD; train; N/I/C = 1/3/4.
- Kích thước 1500×700; spawn Fireboy [80, 578], Watergirl [140, 578]; cửa đích: [('fire', [1320, 542, 62, 78]), ('water', [1410, 542, 62, 78])].
- 0 nền phụ; lava/water/acid = 0/0/0; 0 nút, 3 cần gạt, 2 cửa điều khiển, 0 thang, 2 hoa.
- Yêu cầu dự kiến: Hai cần gạt riêng mở cửa AND; hai nhân vật cùng kích hoạt team lever theo hướng yêu cầu.
- Kiểm thử: completed. Xem JSON tương ứng để biết tọa độ và liên kết chính xác.

### Level 09 — Color Network
- Map gốc 12; HARD; test; N/I/C = 3/3/3.
- Kích thước 1800×1250; spawn Fireboy [90, 1143], Watergirl [145, 1143]; cửa đích: [('fire', [430, 477, 62, 78]), ('water', [530, 477, 62, 78])].
- 6 nền phụ; lava/water/acid = 1/1/1; 2 nút, 2 cần gạt, 3 cửa điều khiển, 0 thang, 7 hoa.
- Yêu cầu dự kiến: Hai cần gạt mở hai cửa; relay ở tầng trên theo hướng từ phải sang trái.
- Kiểm thử: smoke only. Xem JSON tương ứng để biết tọa độ và liên kết chính xác.

### Level 10 — Supreme Cross Temple
- Map gốc 14; SUPREME; test; N/I/C = 4/4/4.
- Kích thước 1800×1250; spawn Fireboy [90, 1143], Watergirl [145, 1143]; cửa đích: [('fire', [650, 477, 62, 78]), ('water', [1250, 477, 62, 78])].
- 6 nền phụ; lava/water/acid = 1/1/1; 2 nút, 4 cần gạt, 2 cửa điều khiển, 1 thang, 6 hoa.
- Yêu cầu dự kiến: Cửa AND, thang nâng, relay tầng trên; hai đích riêng.
- Kiểm thử: smoke only. Xem JSON tương ứng để biết tọa độ và liên kết chính xác.

## 2.4. Phân chia và giới hạn

Train 01–08, test 09–10. Test giữ ngoài quá trình học và tuning; đánh giá tổ hợp cơ chế đã học trên bố trí khác. Chọn checkpoint bằng dữ liệu train hoặc validation tách từ train. Hai test map đều khó nên không đại diện toàn bộ phổ độ khó.

Các cơ chế phối hợp trên là ý đồ thiết kế, chưa chứng minh bắt buộc trong mọi quỹ đạo. Cần kiểm tra đường đi vòng, thang nâng chở đồng thời hai người và tính khả thi của các cửa nhiều tầng. Không có kết quả human study hoặc training RL để xác nhận thứ hạng độ khó.
