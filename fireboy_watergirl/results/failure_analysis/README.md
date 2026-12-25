# Phân tích thất bại khi phối hợp với HProxy

[Self-play từng level và các mốc theo tick](self_play_by_level.md) · [Chênh lệch giữa hai vai và kiểm định McNemar](../role_asymmetry/)

[Báo cáo](failure_case_analysis_report.md) · [Phân loại](failure_taxonomy.md) · [Notebook](failure_analysis.ipynb) · [39 trajectory](failure_case_replays/README.md) · [Khó khăn](transfer_challenges.md) · [Giới hạn](research_limitations.md)

Có 8.299 thất bại trong 9.600 lượt chính. L8 cho thấy hai kiểu thất bại khác nhau. SP thường đến cần khác lúc với HProxy. PPO-BC chưa vào được vùng cần chung. L7 cho thấy khoảng cách giữa việc đưa thang lên và việc nhân vật thực sự ở trên thang.

![Phân bố từng level](figures/patterns_by_level.png)

## Đọc kết quả

- `failure_cases.csv` lưu mỗi thất bại chính một lần. Lọc included=True để lấy 29 lượt có trace chi tiết. case_id_other, outcome_other và tag_other chỉ lượt đối chứng của phương pháp còn lại. Cột role là vai PPO, hp chỉ HProxy. first là tick đến đích đầu, zone đếm tick ở vùng cần, hit là loại hồ. Ô trống biểu thị thiếu sự kiện hoặc không áp dụng. Dùng pandas.read_csv với low_memory=False.
- `failure_patterns.csv` có số lượt và hai tỷ lệ phần trăm. Dùng scope=pair cho tổng, pair+level cho từng level, pair+level+train_seed+role cho từng ô. Không cộng qua các scope. `performance_links.csv` ghép kết quả với cờ hành vi, cột primary_ chỉ nhãn độc quyền. `paired_outcomes.csv` đối chiếu 4.800 cặp. `partner_comparison.csv` gồm năm tổ hợp. `mechanism_stages.csv` và `team_lever_by_role.csv` tách bước L7–8.
- `representatives.csv` có 39 mẫu. Mỗi phương pháp × level lấy nhóm thất bại có tần suất cao nhất, chọn lượt gần trung vị nhất theo tổng khoảng cách tuyệt đối tới trung vị ticks và last_progress, phá hòa bằng case_id. Bổ sung tám cặp cùng khóa có kết quả ngược nhau và các ngoại lệ theo `select_examples.py`. Dấu | nối nhiều lý do chọn. `native_verification.csv` lưu kết quả phát lại và tổng reward thô theo thành phần.
- `failure_case_trajectories/` chứa trace gốc JSON Lines nén gzip. Mỗi dòng là một tick, gồm lệnh a, vị trí xy, cờ goals, active, doors, lifts, events, dead, reward r và trạng thái dừng. Thứ tự Fireboy rồi Watergirl. `failure_case_replays/` có ảnh, bảng tóm tắt và chuỗi lệnh nén các đoạn giống nhau, tick đầu và cuối đều tính. Tọa độ tại cuối đoạn.
- Nguồn công khai tại [bản chốt của repo](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/adf934a4966fd2df98f414474e9eb0b5be46a341). Trong data, log episode, feature cũ, metric, level và cấu hình từ [performance_analysis](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/adf934a4966fd2df98f414474e9eb0b5be46a341/fireboy_watergirl/results/performance_analysis/README.md). Bảng ngân sách, người chơi và ablation từ [method_transfer](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/adf934a4966fd2df98f414474e9eb0b5be46a341/docs/method_transfer/README.md). `native_sources.json` là phần files của [manifest](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/adf934a4966fd2df98f414474e9eb0b5be46a341/fireboy_watergirl/results/formal_training/self_play/run_provenance.json). Hai bảng tick_evidence và mechanism_evidence được trích mới. Không kèm dữ liệu người thô hay trọng số.

## Chạy lại

Từ thư mục này, dùng Python 3.12. Kiểm tra hash trước khi tạo lại các hình vì khác máy có thể thay đổi byte của PNG.

```bash
sha256sum --quiet -c SHA256SUMS
python -m pip install -r requirements.txt
jupyter lab failure_analysis.ipynb
```

Chọn Run All để tái tạo các bảng và hình, kiểm tra 39 trace với bộ tính metric. Các bước này không cần model, archive gốc hay môi trường game. Notebook dùng feature đã trích sẵn cho 17.600 lượt. Trên Windows có thể bỏ bước shell kiểm SHA nếu không có sha256sum.

### Tùy chọn tái trích xuất toàn bộ

Cần hai archive gốc `FWG_SP_8000_full.zip` và `FWG_PPOBC_9600_full.zip` nằm ngoài Git. Tên và SHA-256 ở hai tệp validation. Bước này ghi lại feature và trích các mẫu từ bản gốc. orjson là tùy chọn tăng tốc.

```bash
python extract_evidence.py /path/to/archives 6
python mechanism_evidence.py /path/to/archives
python select_examples.py /path/to/archives
```

### Tùy chọn xác minh vật lý cho 39 mẫu

Cần checkout đầy đủ tại commit nguồn, pygame 2.6.1, gymnasium 1.4.0 và PyYAML. Dùng đường dẫn đích runtime chưa tồn tại. Không suy luận model hay huấn luyện lại.

```bash
fwg=/path/to/Human-AI-Coordination/fireboy_watergirl
runtime="$(mktemp -d)/prepared"
python "$fwg/coordination_evaluation/prepare.py" --dest "$runtime"
python verify_native.py "$runtime"
```

Đối chiếu từng tick, không suy diễn từ tổng reward. Sau các bước tùy chọn, chạy lại notebook. Không bật python -O vì các kiểm tra dùng assert.
