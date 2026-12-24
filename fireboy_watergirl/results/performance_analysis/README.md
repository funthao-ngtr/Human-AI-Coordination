# Fireboy & Watergirl · Hiệu quả và khả năng phối hợp

[Báo cáo đầy đủ](performance_evaluation_report.md) · [Bản HTML](FWG_Performance_and_Coordination.html) · [Performance](performance_analysis.ipynb) · [Phối hợp](coordination_analysis.ipynb) · [Biểu đồ](figures/)

Khi cùng ghép HProxy, PPO-BC thắng **851/4.800 lượt** và Self-play thắng **450/4.800 lượt**. Trong 401 lượt chênh lệch, số lượt hết giờ giảm 384 và số lượt chết giảm 17. L3 và L5 đóng góp thêm 406 lượt thắng, sáu level còn lại giảm tổng cộng 5 lượt.

![Tỷ lệ hoàn thành theo level](figures/success_rate_by_level.png)

## Hai nhân vật đã tới đích cùng lúc chưa?

Ở L5, seed 1, hai phương pháp gần như ngang nhau về số lượt có hỗ trợ qua cửa. Kết quả khác nhau rõ hơn khi xét hai nhân vật có cùng ở đích hay không.

| L5 · 200 lượt mỗi hàng | Có hỗ trợ | Cả hai từng tới đích | Cả hai từng tới nhưng không thắng | Thắng |
|---|---:|---:|---:|---:|
| SP + HProxy · seed 1 | 186 | 145 | 77 | 68 |
| PPO-BC + HProxy · seed 1 | 188 | 196 | 1 | 195 |
| PPO-BC + HProxy · seed 2 | 148 | 0 | 0 | 0 |

Ở seed 2 của PPO-BC, có 131 lượt chỉ HProxy từng tới đích. Nhân vật PPO chưa chạm đích lần nào trong 200 lượt. Điều này giúp phân biệt khó khăn trong việc đi tới đích với việc hai nhân vật đã tới nhưng lệch thời điểm. Tất cả lượt không thắng ở L5 đều hết giờ. Tỷ lệ hỗ trợ có thể bỏ sót các lần đi qua cửa nếu tracker không xác nhận được vai trò đối tác.

Chạy `python exit_diagnostics.py` để tạo lại [bảng theo level và seed](exit_diagnostics.csv) từ trường `first_exit` và `outcome` của 9.600 lượt chính. Cột hỗ trợ độc lập với các nhóm chạm đích. Không cộng các cột này với nhau. Ở các level có hồ nguy hiểm, cần kiểm tra thêm nhãn chết trước khi diễn giải việc cả hai từng tới đích nhưng không thắng.

## Tái lập

Mở **performance_evaluation_report.md** để đọc kết quả. Hai notebook đã chạy có sẵn bảng và biểu đồ. Dùng **Run All** từ thư mục chứa notebook sau khi clone repo hoặc giải nén toàn bộ. Python 3.12 và các gói trong requirements.txt là đủ cho hai notebook. Không cần GPU, Internet, model hoặc chạy lại training.

```bash
python -m pip install -r requirements.txt
```

- **performance_analysis.ipynb** kiểm tra đầu vào, tính lại kết quả, so sánh theo seed, vai, mốc thời gian và đối tác, vẽ các biểu đồ về tỷ lệ thắng, thời gian, nguyên nhân thất bại và độ ổn định.
- **coordination_analysis.ipynb** chạy độc lập, tính lại chỉ số phối hợp, đọc sáu trajectory, xuất bảng sự kiện và các biểu đồ về phối hợp, trajectory và đối tác.
- **analysis.py** chứa công thức dùng chung. **charts.py** chứa mã vẽ. Nội dung diễn giải gắn với snapshot đã kiểm tra, không tự cập nhật khi thay dữ liệu.
- **data/** có hai log episode nén, manifest, bảng checkpoint, đối chiếu GitHub, level JSON, thống kê người đã bỏ ID và đặc trưng theo tick. **trajectories/** chứa sáu log gốc. Mỗi dòng sau khi giải nén là một tick.
- **rebuild_traces.py** là bước tùy chọn khi muốn kiểm tra lại từng tick từ hai ZIP lớn gốc. Chạy `python rebuild_traces.py /path/to/archives 4` trong thư mục này. Cần hai file đúng tên và SHA-256 trong data/*_validation.json. Có thể cài thêm orjson để tăng tốc. Bước này tái tính data/tick_features.csv.gz bằng mã kiểm tra của repo và kiểm tra va chạm theo hình chữ nhật 30 × 42 px. Không tạo rollout mới.
- **human_pair_counts.csv** trong data/ chỉ giữ level, số lượt, số thắng và tổng tick thắng của từng cặp theo level. Không có định danh hoặc liên kết người giữa các level.

## Đọc bảng

Chọn đúng một `scope` trước khi cộng số lượt. Mỗi lượt xuất hiện ở nhiều mức tổng hợp. `cell` là level × cặp × seed train × vai. `seed` gộp vai. `role` gộp seed. `level` gộp cả hai. `macro` lấy trung bình các level hợp lệ. Vai fire/water thuộc mô hình đứng đầu tên tổ hợp, both là cặp đối xứng. HProxy + HProxy không có seed PPO. Dấu trống là không áp dụng hoặc không có quan sát. Mọi tỷ lệ nằm trong [0,1]. Các cột đuôi pp dùng điểm phần trăm. Đuôi s chỉ giây mô phỏng.

| Bảng | Cách đọc |
|---|---|
| success_rate_results | n là tổng lượt, wins là số thắng, raw_return và discounted_return là reward đội mỗi lượt. |
| completion_time_results | completion_s theo thứ tự gộp vai, seed, level. pooled_mean_s, pooled_sd_s, min, max, median và tứ phân vị tính trực tiếp trên các lượt thắng. |
| failure_rate_results | fire_death và water_death theo nhân vật. ppo_death và partner_death theo người điều khiển khi đổi vai. both_death là giao. Các hit là tỷ lệ lượt có va chạm chết theo chất. |
| coordination_metrics | Tỷ lệ cờ dùng mọi lượt thuộc L3–8, trừ flag_given_timeout chỉ dùng timeout đủ điều kiện. gap_s đo chênh lần đầu tới đích trên lượt thắng. solo_s là tổng giây đúng một vai ở đích trên mọi lượt. long_solo là ít nhất 300 tick liên tiếp cùng một vai ở đích một mình. relay_order là lần bật nút trước sớm hơn lần bật nút sau ở L5. team_on là từng bật cần chung L8. activation_to_event_s đo từ lần kích hoạt đầu tới sự kiện được xác nhận đầu tiên, có điều kiện ghi nhận được cả hai. |
| statistical_summary | Mỗi dòng là một chỉ số. SD mẫu, chỉ có khi ít nhất 2 seed hợp lệ. macro_seed tính trong từng seed rồi gộp 3 seed, có thể khác macro với thời gian có giá trị thiếu. Δ = PPO-BC trừ SP, CI thăm dò chỉ tính cho Δ có biến thiên. |
| paired_effects, sensitivity, joint_outcomes, deadlines | Chênh lệch theo seed, bỏ từng nhóm, kết quả ghép cặp, tỷ lệ thành công tích lũy trên mọi lượt. |
| hazard_details | Số nạn nhân, đếm riêng hai nhân vật. jump_in_last_30_ticks đếm nạn nhân có lệnh nhảy trong tối đa 30 tick cuối. |
| trajectory_events, human_reference | Mốc thay đổi trạng thái trong sáu ví dụ và tham chiếu quan sát Human–Human theo level. |

Mã hành động theo thứ tự 0–5 là đứng yên, trái, phải, nhảy, nhảy trái, nhảy phải. Trong log, thứ tự vai luôn là Fireboy rồi Watergirl.

## Kiểm chứng và nguồn

Snapshot [d05da6e](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/d05da6e631a6588f4a236656a57f8662f2e8ca8e). Đổi tên các log và manifest theo phương pháp trong data/. reference.csv lấy từ fireboy_watergirl/results/coordination_evaluation/comparison/by_level.csv. oc_self_play.csv, oc_ppo_bc.csv và overcooked.csv lần lượt lấy từ các bảng evaluation_summary.csv trong overcooked/results/performance_analysis/{self_play,ppo_bc,comparison}. Các file *_training.csv lấy từ results/formal_training/{self_play,ppo_bc}/evaluation_inputs.csv. human_pair_counts.csv gộp data/episode_index.csv từ bộ pilot theo level_id và pair_key, bỏ pair_key sau khi gộp.

Ngay sau giải nén có thể kiểm tra bằng `sha256sum -c SHA256SUMS`. Sau khi chạy lại, phiên bản thư viện có thể làm thay đổi byte của hình và tệp xuất. Hai notebook được kiểm tra tuần tự từng ô bằng IPython trong cùng tiến trình, với namespace riêng cho mỗi notebook. Bản HTML có đủ tám hình nhúng sẵn, không cần đọc thư mục figures.
