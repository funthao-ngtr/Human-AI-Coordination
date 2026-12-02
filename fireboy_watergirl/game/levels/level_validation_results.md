# Task 2 — Kết quả kiểm thử level V3 (cập nhật)

## 1. Mục tiêu và phạm vi
Xác nhận tính khả thi của toàn bộ 10 level thuộc bản `Fireboy_Watergirl_10_Maps_v3.zip`, gồm 8 level train (01–08) và 2 level test (09–10). Source sử dụng khớp từng file với ZIP V3; không thay đổi map, vật lý, reward hoặc điều kiện thắng để kiểm thử.

## 2. Phương pháp kiểm thử
- Smoke test: khởi tạo cả 10 level, kiểm tra hai cửa đích, không có đá, liên kết target hợp lệ và bước idle đầu tiên.
- Scripted completion: sử dụng `FireWaterEnv` và action hợp lệ (0–5) cho cả hai nhân vật. Với level nhiều tầng, lập kế hoạch đường nhảy trên bản sao trạng thái nhân vật và thực thi bằng `step()`; không teleport hoặc thay đổi trạng thái episode trực tiếp.
- Replay: chạy lại toàn bộ chuỗi joint actions từ khởi tạo mới cho từng level; kiểm tra `success=True`, `terminated=True`, `truncated=False`, `deaths=0`. Giới hạn 3600 steps.
- Backend: Rect shim thay Pygame.Rect do môi trường kiểm thử không có Pygame. Không phải kiểm thử GUI native hoặc huấn luyện policy RL.

## 3. Kết quả

| Level | Split | Smoke | Completion replay | Steps | Deaths |
|---|---|---|---|---:|---:|
| 01 | Train | PASS | PASS | 410 | 0 |
| 02 | Train | PASS | PASS | 320 | 0 |
| 03 | Train | PASS | PASS | 197 | 0 |
| 04 | Train | PASS | PASS | 406 | 0 |
| 05 | Train | PASS | PASS | 441 | 0 |
| 06 | Train | PASS | PASS | 2449 | 0 |
| 07 | Train | PASS | PASS | 1400 | 0 |
| 08 | Train | PASS | PASS | 539 | 0 |
| 09 | Test | PASS | PASS | 2547 | 0 |
| 10 | Test | PASS | PASS | 1864 | 0 |

- Smoke: 10/10 PASS.
- Replay: 10/10 PASS, 8/8 train và 2/2 test; không chết trong các quỹ đạo thành công được replay.
- Các lượt xây dựng quỹ đạo có thử và điều chỉnh hành động; 100% là tỷ lệ replay của quỹ đạo đã tìm được, không phải tỷ lệ thành công của một policy ngẫu nhiên hoặc policy học được.
- Steps là độ dài quỹ đạo cụ thể, không phải thời gian tối ưu hay thước đo độ khó thực nghiệm.

## 4. Kiểm thử bổ sung các level nhiều tầng
| Level | Kịch bản thực hiện |
|---|---|
| 06 — Loopback Temple | Vượt hồ, leo nền trung gian, relay ở tầng giữa, kích hoạt cần gạt và đến đích. |
| 07 — Central Lift | Watergirl đưa Fireboy lên thang; hạ thang, Watergirl lên thang, Fireboy kích hoạt cần gạt trên để đưa Watergirl lên; leo tầng và relay. |
| 09 — Color Network | Kích hoạt hai cần gạt, vượt các cửa tương ứng, vượt hồ và relay ở tầng cuối. |
| 10 — Supreme Cross Temple | Hai cần gạt theo nhân vật mở cửa AND; hỗ trợ thang nâng hai chiều; vượt tầng và relay, đến hai cửa đích. |

## 5. Kiểm tra bổ sung do người phát triển thực hiện
Người dùng báo đã tự kiểm tra hai hạng mục còn lại (Pygame thật và khả năng bỏ qua cơ chế phối hợp) và thấy ổn. Ghi nhận theo báo cáo người dùng; chưa có log hoặc video độc lập để xác minh phạm vi từng trường hợp, không tuyên bố đã kiểm tra exhaustive mọi đường đi. GUI và RL có physics step riêng, nên không suy ra tương đương từng frame từ các kết quả này.

## 6. Kết luận
**PASS — tính khả thi hoàn thành nhiệm vụ trong RL V3 (10/10 level).** Không còn level chỉ kiểm tra khởi tạo. Có ít nhất một quỹ đạo action hợp lệ hoàn thành mỗi map trong giới hạn episode. Giữ nguyên phân chia train 01–08, test 09–10. Hai hạng mục kiểm thử bổ sung được người phát triển báo đã kiểm tra ổn; độ khó định lượng và tính tương đương GUI/RL vẫn chưa được xác lập bằng dữ liệu thực nghiệm. Các quỹ đạo test chỉ dùng xác nhận tính khả thi, không dùng huấn luyện hoặc tuning.

## 7. Tái lập
File `validation_runs.json` chứa 10 chuỗi joint action theo thứ tự `[fire, water]`, trạng thái cuối và kết quả. Chạy `python replay_validation.py "duong_dan_game_V3" --rect-shim` để tái lập backend đã dùng; bỏ `--rect-shim` để kiểm tra với Pygame.Rect thật nếu đã cài Pygame. Replay native vẫn là kiểm thử RL, không phải GUI.

SHA-256 ZIP V3: `db209eaa2de50c781a533dba713bd80ed25863a07edb695d6d899b6625920abe`.
