# HƯỚNG DẪN NGƯỜI CHƠI — FIREBOY & WATERGIRL

**Human-Human Data Collection | Windows 64-bit**

## 1. Mục đích và điều kiện tham gia

Hai người cùng chơi trên một máy tính, mỗi người điều khiển một nhân vật. Dữ liệu dùng để nghiên cứu hành vi phối hợp trong game: trạng thái, observation, hành động, reward, kết quả và mã người chơi. Game không ghi hình, âm thanh hoặc phím ngoài game.

Chỉ tham gia khi cả hai đồng ý ghi và gửi dữ liệu. Dùng mã được cấp, không nhập tên thật. Có thể từ chối hoặc dừng bất cứ lúc nào; liên hệ người phụ trách để yêu cầu xóa dữ liệu.

## 2. Tải và mở game

1. Nhận file `Fireboy_Watergirl_Human_Collection.zip` (bản đã build khoảng 26,7 MB) từ người phụ trách.
2. Nhấp chuột phải vào ZIP → Extract All (Giải nén tất cả).
3. Mở thư mục `FireWaterCollector` vừa giải nén, chạy `FireWaterCollector.exe`.
4. Không chạy trực tiếp từ ZIP, không tách riêng EXE khỏi `collector.json` và `_internal/`. Không chỉnh cấu hình hay chia sẻ ZIP công khai.
5. Không cần cài Python, WSL, Conda hay Railway. Nếu Windows chặn hoặc game không mở, báo người phụ trách; không tắt phần mềm bảo mật.

## 3. Đăng ký và điều khiển

Nhập mã được cấp vào ô Fireboy và Watergirl; Tab chuyển ô, Enter xác nhận cả hai đồng ý và tiếp tục, Esc từ chối. Ví dụ cặp 01: P001 và P002. Giữ nguyên mã của từng người suốt quá trình thu thập.

| Nhân vật | Sang trái | Sang phải | Nhảy |
|---|---|---|---|
| Fireboy | ← | → | ↑ |
| Watergirl | A | D | W |

Có thể kết hợp di chuyển và nhảy. Phối hợp dùng công tắc, cửa, thang nâng và các cơ chế theo từng màn; tránh hồ nguy hiểm và đưa cả hai đến cửa đích tương ứng. Mỗi episode tối đa 3.600 bước mô phỏng, tương đương 60 giây ở tốc độ mục tiêu 60 bước/giây.

| Phím | Chức năng |
|---|---|
| 1–8 hoặc mũi tên tại menu | Chọn level |
| Enter tại menu | Bắt đầu chơi |
| F2 tại menu | Bật/tắt luyện tập |
| S tại menu | Đổi vai Fireboy/Watergirl (mã đi theo người) |
| R trong màn chơi | Kết thúc lượt với lý do restart |
| Esc trong màn chơi | Kết thúc lượt bỏ ngang |
| R tại kết quả | Chơi lại cùng level |
| Enter tại kết quả | Quay lại menu |
| Esc tại menu/kết quả | Thoát game |

## 4. Quy trình thu thập chính thức

Chỉ có level 01–08; level 09–10 được giữ riêng để đánh giá AI. Có thể luyện tập bằng F2 (`PRACTICE: local only`) trước khi thu chính thức. Khi bắt đầu thu phải thấy `OFFICIAL` ở menu. Không dùng lời giải scripted, công cụ tự động hoặc sửa game.

**Mỗi cặp thực hiện hai lượt vòng:**

- Vòng 1: giữ vai ban đầu, chơi level 01 đến 08, đạt ít nhất một SUCCESS cho mỗi level.
- Vòng 2: về menu, nhấn S một lần, kiểm tra hai mã đã đổi vị trí; chơi lại level 01 đến 08, đạt ít nhất một SUCCESS mỗi level.
- Nếu chết/hết giờ, có thể chơi lại. Lượt thất bại vẫn được lưu và không tính vào số SUCCESS mục tiêu. Không cố chơi vô hạn nếu quá khó; báo người phụ trách.
- Mục tiêu 16 episode thành công/cặp, không phải giới hạn tự động. Game không tự theo dõi đủ chỉ tiêu thay người chơi.

| Level | Vòng 1 SUCCESS | Vòng 2 SUCCESS |
|---|---|---|
| 01 | [ ] | [ ] |
| 02 | [ ] | [ ] |
| 03 | [ ] | [ ] |
| 04 | [ ] | [ ] |
| 05 | [ ] | [ ] |
| 06 | [ ] | [ ] |
| 07 | [ ] | [ ] |
| 08 | [ ] | [ ] |

## 5. Đồng bộ dữ liệu

Game tự lưu và upload sau mỗi episode chính thức; không cần nút Submit.

| Trạng thái | Ý nghĩa / xử lý |
|---|---|
| Pending 0 | Không còn episode chờ gửi |
| Sent N | N episode đã được xác nhận trên kho local hiện tại, không phải số lượt thành công của cặp |
| All episodes synced | Queue đã đồng bộ hết |
| Pending retry (URLError) | Kiểm tra mạng, mở game để gửi lại |
| Pending retry (HTTP 401) | Báo người phụ trách; không tự sửa token |
| LOCAL ONLY | Bản game chưa cấu hình server; báo người phụ trách trước khi thu chính thức |

Mất mạng không làm mất episode đã lưu hoàn chỉnh. Game thử lại khi đang mở; nếu đã thoát, mở lại trên cùng máy và tài khoản Windows để tiếp tục đồng bộ. Không cần chơi lại chỉ vì upload lỗi. Game đã đóng không tự upload ngầm.

Trước khi kết thúc, kiểm tra `Pending 0 | All episodes synced`; báo người phụ trách mã hai người, số level hoàn thành mỗi vòng và trạng thái đồng bộ. Nếu còn Pending, giữ dữ liệu và báo người phụ trách. Không xóa `%LOCALAPPDATA%\FireWaterResearch\task4\` hoặc di chuyển dữ liệu trong đó khi chưa được xác nhận.

## 6. Khi gặp sự cố

Gửi ảnh màn hình lỗi và mã người chơi cho người phụ trách (không gửi token/cấu hình). Nếu mất focus, quay lại cửa sổ game để tiếp tục. Nếu game bị crash, episode đang ghi có thể chưa hoàn chỉnh; các episode hoàn chỉnh trước đó vẫn được giữ. Không tự gửi dữ liệu qua kênh công khai.
