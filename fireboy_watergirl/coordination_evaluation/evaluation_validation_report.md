# Báo cáo kiểm tra evaluation pipeline

**17/12/2026 · Đạt kiểm tra kỹ thuật trên checkpoint hiện có. Chưa đánh giá formal 5M.**

Đã chạy 40 episode trên môi trường native, tổng cộng 40.419 physics tick. Phát lại 40/40 trajectory trùng từng tick. Có đủ ba trạng thái kết thúc. Không dùng kết quả kỹ thuật này để xếp hạng phương pháp.

## 1. Nguồn và môi trường

- [Human-AI-Coordination tại f49d816](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/f49d8165b5a573ac2238a05c74a251b62abaa8f2/fireboy_watergirl) theo hai notebook FWG_L1_Seed0_SelfPlay_Formal_5M_Kaggle.ipynb và FWG_PPOBC_L1_Seed0_5M_Kaggle.ipynb. Các file nguồn phục vụ thực thi được lấy theo commit qua GitHub. Hash tập nguồn do training.common.runner.provenance tính là `64caf0240737318bd2a6d616859d1695eb7193d583589b0d77f24877f8284d30`, khớp notebook. Vì thực thi trên bản tập hợp file, commit cục bộ trong manifest có thể là null.
- Python 3.12.16, PyTorch 2.8.0+cpu, NumPy 2.3.5, Gymnasium 1.4.0, Pygame 2.6.1, PyYAML 6.0.3. Một luồng Torch, deterministic algorithms, stochastic categorical. Không huấn luyện.
- Nguồn checkpoint gồm ZIP kiểm thử tích hợp Self-play, pilot.zip và human_models_reselected.zip. SP smoke L1 seed 0 ở 512 tick, SHA-256 file bắt đầu 18ba41effa4e. PPO-BC pilot L1 seed 0 ở 2.000.106 tick, SHA-256 bắt đầu f5158c7ab3b2. BC L1 seed 0 bắt đầu 04a37ecae54a. HProxy L1 seed 0 bắt đầu 06ef683cedc1. Mã đầy đủ nằm trong YAML và manifest. Các manifest lưu đường dẫn và hash mã nguồn tại thời điểm chạy. Sau khi đổi tên thư mục, dữ liệu kiểm thử gốc được giữ nguyên.
- Nạp và kiểm tra 8 BC cùng 8 HProxy đã chọn. Smoke chính dùng SP, PPO-BC, BC và HProxy L1. Smoke nhiều level dùng HProxy riêng từng level. Checkpoint PPO-BC smoke dùng fixture trong archive cũ không tham gia.

### Sai khác interface đã xác minh

Hàm load_human của commit đã ghim từ chối BC gốc L1 với lỗi “Human checkpoint has wrong type/scope/interface”. Các checkpoint cũ ghi hash recipe bắt đầu aaae8c60. Cấu hình mới trả về d25ff3a6. Khi biểu diễn ba giá trị goal, setup, mechanism từ 6, 4, 5 thành 6.0, 4.0, 5.0 rồi băm lại đúng các trường interface, hash khớp hoàn toàn bản cũ. Hệ số tính toán giữ nguyên.

Evaluator kiểm tra cả hai recipe, chỉ nhận file lịch sử đã liệt kê đúng hash, kiểm tra metadata, kiến trúc và digest tensor. PPO formal vẫn qua loader gốc. Notebook tương thích đi riêng sử dụng bản sao BC đã cập nhật trường interface_sha256 và đóng gói lại. Đã kiểm tra giải nén, SHA-256, nạp qua load_human gốc và so digest tensor **8/8 BC giống bản gốc**. Không sửa repo hoặc ZIP gốc. Chưa chạy notebook 5M trên Kaggle.

## 2. Dữ liệu kiểm thử thực

| Hồ sơ | Số ô × lượt | Thành công | Chết | Hết giờ | Tick |
|---|---:|---:|---:|---:|---:|
| smoke · L1 · 930000–930002 | 8 × 3 | 0 | 22 | 2 | 16.313 |
| human_smoke · L1–8 · 940000–940001 | 8 × 2 | 5 | 7 | 4 | 24.106 |
| Tổng kiểm tra | 40 lượt | 5 | 29 | 6 | 40.419 |

| Cặp L1 | Vai thứ nhất | Thành công | Chết | Hết giờ |
|---|---|---:|---:|---:|
| SP + HProxy | Fireboy | 0 | 2 | 1 |
| SP + HProxy | Watergirl | 0 | 3 | 0 |
| PPO-BC + HProxy | Fireboy | 0 | 3 | 0 |
| PPO-BC + HProxy | Watergirl | 0 | 3 | 0 |
| SP + SP | Cả hai | 0 | 3 | 0 |
| PPO-BC + BC | Fireboy | 0 | 2 | 1 |
| PPO-BC + BC | Watergirl | 0 | 3 | 0 |
| HProxy + HProxy | Cả hai | 0 | 3 | 0 |

Hai PPO có ngân sách và phiên bản train khác nhau. Không tính Δ từ smoke. Không dùng tỷ lệ của ba lượt để kết luận về thành tích. Trong báo cáo 50 lượt riêng mỗi level của archive reselection, HProxy + HProxy chỉ đạt 1/50 ở L1 và 0/50 ở L2, L4, L6, L7. Mức nền thấp có thể che khuất khác biệt giữa hai PPO. Cần trình bày điểm với đối tác quen, lỗi theo vai và baseline HProxy cùng bảng chính. Các lượt reselection không cộng vào 40 lượt hoặc bảng formal.

## 3. Đối chiếu

| Phép kiểm tra | Kết quả |
|---|---|
| Khởi tạo, hành động và terminal | Reset đúng spawn 8 level. Kiểm tra thứ tự vai, observation 664, repeat, cờ kết thúc và số tick thực ở từng lượt. |
| Chạy lặp | Chạy lại hai ma trận kỹ thuật với cùng seed. Hai file episodes.jsonl trùng từng byte với lần đầu. |
| Replay native | Reset lại bằng seed, phát từng joint action qua step, so tất cả trường từng tick. 40/40 lượt trùng. |
| Evaluator của repo | Chạy riêng evaluation.native_eval.evaluate với episodes=1 và seed của từng lượt. 40/40 khớp outcome, ticks, action_counts, hai return với sai số tuyệt đối dưới 10⁻⁷ cho số thực. |
| Dữ liệu đầu ra | Đọc lại gzip, dựng lại chỉ số episode và CSV. Kiểm tra đủ khóa, hash, phân vai cùng digest trọng số trước và sau. Hai hồ sơ đều đạt. |
| Lỗi có chủ đích | Từ chối BC thay HProxy, BC sai level, hai checkpoint lịch sử ở chế độ formal, L9, seed trùng, 10 lượt formal, thiếu một cặp chính, mất tick cuối và đổi hành động giữa repeat. |
| Biên thời gian mô phỏng | Với dữ liệu kiểm thử tạo riêng, thành công hoặc chết ở tick 3.600 vẫn là terminal. Nếu cùng lúc có dấu hiệu chết và hai đích, ưu tiên death. |
| Tổng hợp formal mô phỏng | Sinh 17.600 bản ghi kiểm thử số học. Thu được 24 chênh lệch level × seed, Δ = +30 đpt, chênh vai +5 đpt đúng giá trị đặt trước. HProxy + HProxy chỉ có một nhóm mỗi level. |
| Loader formal mô phỏng | Dùng cấu trúc checkpoint và log giả lập cho cả hai phương pháp để thử đường nạp. Từ chối khi update áp chót đã đạt 5M. Chưa có checkpoint 5M thật để xác nhận đầu cuối. |

### Ba trajectory cần xem

- **L5, seed 940001.** Tracker ghi hỗ trợ qua cửa tại tick 2.924 và 3.147. Fireboy tới đích lần đầu ở 2.993 rồi rời đi. Watergirl tới lần đầu ở 3.234. Hai vai không ở đích đồng thời. Tick 3.600 chỉ còn Fireboy ở đích. Ghi timeout, one_exit và missed_overlap, đếm đúng một episode có cờ.
- **L7, seed 940000.** Đã kích hoạt L11_LIFT_LOW. Mốc mới cuối ở tick 104, chưa có sự kiện xác nhận hoàn tất thang hay cửa. Không tiến thêm mốc trong 3.496 tick. Ghi mechanism_stall để xem lại.
- **L3, seed 940001.** Cả hai ở đích tại tick 313, độ lệch lần đến đầu là 8 tick. Tracker chỉ xác nhận một trong hai ID cửa nên coverage bằng 0,5. Giữ success theo trạng thái engine. Không suy luận rằng một ID bị thiếu đồng nghĩa với một người không hợp tác.

## 4. Phạm vi đã xác minh

Repo lưu [kết quả L1](../results/coordination_evaluation/smoke/cells.csv) và [kết quả HProxy nhiều level](../results/coordination_evaluation/human_smoke/cells.csv) dưới dạng CSV. Log và trajectory đầy đủ nằm trong gói kiểm thử riêng. Khi có gói này, chạy các lệnh audit và replay trong [protocol](evaluation_protocol.md) để tự kiểm tra. Kết quả formal chỉ có thể lập khi có final.pt và log của các lần train tương ứng. Pipeline đã kiểm tra logic và đường thực thi trên dữ liệu hiện có. Chưa đánh giá người thật, chưa xác nhận nhãn lỗi bằng người chấm, chưa kiểm thử thang nâng thành công trong 40 lượt, chưa có kết quả PPO trên L2–8 trong đợt này.
