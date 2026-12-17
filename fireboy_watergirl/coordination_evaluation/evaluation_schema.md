# Dữ liệu đầu vào và kết quả · fwg-eval-v1

Tất cả đường dẫn đầu vào tính từ --root. Thư mục code là fireboy_watergirl/coordination_evaluation. Đặt kết quả ở một thư mục mới ngoài các cây mã nguồn được runner băm.

## 1. Đầu vào

| Nguồn | Đường dẫn mẫu | Cách dùng |
|---|---|---|
| human_models_reselected.zip | human_models_reselected/L01/hproxy/selected.pt và human_models_reselected/L01/bc/selected.pt | Dùng file gốc. Mỗi level có một cặp riêng. |
| ZIP kiểm thử tích hợp SP có thư mục self_play/continuous | self_play_smoke/self_play/continuous/checkpoints/final.pt | Chỉ kiểm tra kỹ thuật SP L1 seed 0. |
| pilot.zip | pilot/ppo_bc/L01/seed_0/checkpoints/final.pt | Chỉ kiểm tra kỹ thuật PPO-BC L1 seed 0. |
| ZIP formal SP | self_play/L01/seed_0/checkpoints/final.pt | Kèm status.json và logs/updates.jsonl cùng thư mục seed_0. |
| ZIP formal PPO-BC | ppo_bc/L01/seed_0/checkpoints/final.pt | Cùng cấu trúc với SP. BC train phải khớp SHA-256 tensor trong YAML. |

Đường dẫn formal chấp nhận thêm một thư mục cha do giải nén ZIP. Nếu có nhiều ứng viên trong các thư mục con, chương trình báo lỗi. Ưu tiên đường dẫn trực tiếp nếu có. Các YAML được đọc từ thư mục script hoặc --config. Khi thay cấu hình, lưu cả ba file. Điền level bằng số nguyên và tên cặp theo bảng trong protocol. Vai first_roles có thể rút gọn trong smoke. Formal luôn cần đủ hai vai cho cặp khác loại.

## 2. Một thư mục cho mỗi lần chạy

| Tệp | Nội dung và khóa |
|---|---|
| manifest.json | Phiên bản schema, profile, ba cấu hình đã giải, cells theo đúng thứ tự chạy, eval_seeds, danh sách models, môi trường phần mềm, hash code đánh giá và provenance của repo. |
| episodes.jsonl | Một đối tượng JSON cho mỗi lượt. Khóa duy nhất trong run gồm level, pair, train_seed, role, eval_seed. |
| traces/L01/sp_hp/s0_fire/930000.jsonl.gz | Một dòng cho mỗi physics tick của lượt. Tên thư mục HProxy + HProxy dùng sNone_both. |
| cells.csv | Một dòng mỗi level × pair × train_seed × role, số lượt, ba số đếm outcome và các chỉ số. |
| by_seed.csv | Gộp đều vai trong từng seed. |
| by_role.csv | Từng vai riêng, gộp seed, kèm SD mẫu. |
| by_level.csv | Gộp seed sau khi gộp vai, kèm SD mẫu. |
| macro.csv | Trung bình đều các level theo pair. |
| paired.csv, contrast.csv | Chỉ formal. Δ theo level × seed, sau đó Δ trung bình và SD từng level. Dòng macro cuối dùng n là số level. |
| role_gap.csv | Chỉ formal. Chênh SR Fireboy trừ Watergirl theo từng cặp bất đối xứng, level và seed, đơn vị đpt. |
| COMPLETE.json | Chỉ xuất khi đủ lượt, kiểm tra lại tensor thành công và đã xuất CSV. Có số episode, frozen và digest các file cấp gốc đã ghi trước nó. |

JSON dùng UTF-8. null biểu thị không áp dụng hoặc không có dữ liệu. CSV biểu diễn null bằng ô trống. Các cột n_roles, n_seeds và n_levels là số đơn vị được gộp. Hậu tố _valid_roles, _valid_seeds, _valid_levels cho biết mẫu số khả dụng của các chỉ số có thể thiếu. _sd là SD mẫu. Không tính trung bình trực tiếp các dòng có cấp tổng hợp khác nhau.

## 3. Bản ghi episode

| Trường | Kiểu và ý nghĩa |
|---|---|
| level, pair, train_seed, role, eval_seed | Số level, mã cặp, seed PPO hoặc null, vai của agent thứ nhất thuộc fire/water/both, seed môi trường và policy. |
| fire, water, fire_id, water_id | Loại agent và khóa tra manifest.models của từng nhân vật. Mỗi khóa trỏ đến đường dẫn, hash file và tensor. PPO có thêm config, ticks, run_id, partner, commit và source_sha256. |
| trace | Đường dẫn gzip tương đối từ run. |
| outcome, ticks, decisions | success/death/timeout, số tick thật và số quyết định chung. |
| dead, final_goals | Danh sách vai chết, hai cờ chạm đúng đích cuối lượt theo thứ tự fire, water. |
| first_exit, exit_gap | Từ điển vai → tick chạm đích đầu tiên, thiếu khóa nếu chưa đến. Độ lệch tick chỉ có khi thành công. |
| raw_return, discounted_return | Hai tổng reward đội, kiểu số thực. |
| activated, verified, last_progress | Các ID điều khiển từng bật, ID mốc được tracker xác nhận và tick tiến triển mới cuối. |
| one_exit_timeout, mechanism_coverage, support | Cờ timeout chỉ một vai ở đích, tỷ lệ mốc, cờ có sự kiện hỗ trợ. |
| flags, flagged | Danh sách dấu hiệu nghi ngờ và cờ tổng hợp. flagged là null ở L1–2. |
| action_counts | Ma trận 2 × 6 đếm hành động tại quyết định. Tổng mỗi hàng bằng decisions. |

## 4. Bản ghi tick và replay

Mảng hai vai luôn theo thứ tự Fireboy, Watergirl. tick và decision bắt đầu từ 1. a là hai ID hành động, xy là tọa độ góc trên trái hai nhân vật. goals là hai cờ. active là danh sách điều khiển đang bật. doors ánh xạ ID cửa tới độ mở, lifts ánh xạ ID thang tới độ cao y. events chứa các bộ [kind, id, actors] từ tracker. dead là danh sách nhân vật chết. r là reward H1N mỗi tick. reason là null trước terminal. terminated và truncated là boolean.

Đây là trajectory có thể tái lập từ hình học đã ghim, seed, spawn và hành động. Dữ liệu không chứa video, tên người tham gia hay toàn bộ vector quan sát. Có thể dựng lại quan sát bằng reset và step đúng phiên bản.

- Chạy metrics_calculator.py với thư mục run để kiểm tra digest, độ đầy đủ, gán vai, thời lượng, reward và từng chỉ số từ trajectory, rồi tạo lại CSV trong thư mục tạm để so khớp.
- Chạy evaluate.py --replay với thư mục run để kiểm tra thêm bằng mô phỏng lại. Lấy hành động ở các tick 1, 3, 5, … và gọi step một lần cho mỗi quyết định. So sánh tất cả trường ở mọi tick. Không cần checkpoint khi replay. Cần đúng mã nguồn.
- Nếu thiếu COMPLETE.json, không dùng thư mục đó làm kết quả cuối. Chạy lại với thư mục mới. Giữ nguyên bản gốc khi phân tích lỗi.

### Ví dụ kiểm tra một lượt phối hợp thất bại

Giải nén thư mục evidence của gói kiểm thử riêng vào fireboy_watergirl rồi đọc diễn biến L5 seed 940001. Đoạn mã in các lần vào và rời đích cùng sự kiện cơ chế.

```python
import gzip, json
path = "evidence/human_smoke/traces/L05/hp_hp/sNone_both/940001.jsonl.gz"
previous = [False, False]
with gzip.open(path, "rt", encoding="utf-8") as stream:
    for line in stream:
        tick = json.loads(line)
        if tick["goals"] != previous or tick["events"] or tick["reason"]:
            print(tick["tick"], tick["goals"], tick["events"], tick["reason"])
        previous = tick["goals"]
```
