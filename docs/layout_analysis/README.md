# Tình huống theo màn, phương pháp, vai và seed

[Đọc báo cáo](layout_model_analysis.md) · [Mở 39 trajectory minh họa trên GitHub](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_case_replays)

## Tái lập

Dùng Python 3.11 trở lên, NumPy và pandas. Từ thư mục này trong repo, chạy `python build_tables.py ../..` để tái tạo các CSV từ dữ liệu đã công bố và `stage_evidence.csv.gz`. Nếu chạy bản tải riêng thì truyền đường dẫn tuyệt đối tới repo thay cho `../..`. Bản dữ liệu gốc được phân tích nằm ở commit `84a634bf3157db161f6ed3f9bba23ed13fead35f`. Không cần huấn luyện hay tải checkpoint.

Để tính lại cả mốc vật lý từ đầu, cần hai archive gốc ngoài Git `FWG_SP_8000_full.zip` và `FWG_PPOBC_9600_full.zip`. Chạy `python trace_stages.py ../.. /duong/dan/thu_muc_archive` tại đây trước khi tạo bảng. Script kiểm tra SHA-256 từng archive và từng trace, độ dài, kết quả và tick tới đích. Có thể cài thêm orjson để tăng tốc. So sánh nội dung CSV giải nén vì thời gian ghi trong gzip có thể khác nhau. Phần nhận xét trong báo cáo được biên soạn riêng.

## Đọc dữ liệu

- `fwg_by_model.csv` gồm số lượt, thắng, chết, hết giờ, giây mỗi lượt thắng và mốc cửa. `ever_both` đếm lượt cả hai từng ở đích, `missed` yêu cầu cả hai từng ở đích nhưng kết thúc vì hết giờ. Lượt chết sau tiếp cận cửa có thể nằm ngoài hai nhóm thắng và missed.
- `fwg_matched_outcomes.csv` ghép 4.800 khóa level, train_seed, role và eval_seed. Thời gian để trống nếu thua. Vai là nhân vật do PPO điều khiển.
- `fwg_actor_stages.csv` và `fwg_team_stages.csv` là số lượt có sự kiện, mỗi lượt tính tối đa một lần mỗi cột. Ngoại lệ gồm mã định danh, cỡ mẫu, tọa độ cực đại và trung vị số tick. Chọn một scope duy nhất trong all, seed, role, cell. Không cộng các mức tổng hợp, cũng không cộng nhóm actor fire/water với ppo/partner. Ô trống biểu thị không áp dụng hoặc không có mẫu. no_command là không phát lệnh nhảy cả lượt, no_jump là chết và không có lệnh nhảy trong 30 tick cuối. both_near ở L8 yêu cầu khoảng cách 1–30 tick giữa hai lần hiện diện gần nhất. support theo sự kiện xác nhận của bộ đánh giá. Xem [định nghĩa](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/84a634bf3157db161f6ed3f9bba23ed13fead35f/fireboy_watergirl/results/failure_analysis/failure_taxonomy.md).
- `stage_evidence.csv.gz` lưu cờ từng vai, số lệnh nhảy, thời gian liên tục ở cửa lần đầu và mốc đặc thù theo từng trace, ghép bằng trường trace với dữ liệu failure_analysis/data. Vị trí trong trace lấy ở góc trên trái. Mốc qua cổng dựa trên mép hình học được ghi trong trace_stages.py. Việc chạm mặt thang tính với sai số 4 px. Các mốc chạm không khẳng định đã đứng yên trên thang.
- `human_model_diagnostics.csv` là đợt kiểm tra riêng của BC và HProxy được chọn. `training_screens.csv` là kiểm tra trong huấn luyện, số mẫu có thể khác giữa các mốc. team_on chỉ có cho PPO-BC ở L8. Không có dòng nghĩa là không có log tại mốc đó.
- `overcooked_by_model.csv` có điểm, súp, phân vị, số lượt trắng và số súp trung bình khi có giao. `overcooked_matched_soups.csv` ghép 3.000 khóa layout, training_seed, player_order, evaluation_seed. delta_soups là PPO-BC trừ SP. `overcooked_bc_reference.csv` dùng bảng BC ghép HProxy theo thứ tự, 100 lượt mỗi vị trí.
- Tỷ lệ trong CSV dùng thang 0–1. sp_hp, pbc_hp, sp_sp, pbc_bc, hp_hp lần lượt chỉ SP ghép HProxy, PPO-BC ghép HProxy, SP tự chơi, PPO-BC ghép BC và hai HProxy. Trong bảng có giá trị all, chọn đúng cấp tổng hợp. Các lượt bị ghép theo khóa thử nghiệm không có nghĩa là cùng hành vi đối tác.
