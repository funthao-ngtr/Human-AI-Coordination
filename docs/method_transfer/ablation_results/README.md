# Tái lập đối chứng

Để phân tích kết quả đã chạy, dùng notebook ở thư mục cha. Để chạy lại engine, sử dụng Linux với multiprocessing fork, Python 3.12.16, torch 2.8.0 CPU, numpy 2.3.5, pygame 2.6.1, gymnasium 1.4.0 và PyYAML 6.0.3. Cần bản checkout đầy đủ của repo tại edfece2a65559b980f63b930f31f45cf602adb90, gồm các archive chính thức và sáu trajectory mẫu. Chạy từ thư mục này. Chọn đường dẫn đích runtime chưa tồn tại.

```bash
repo=/path/to/Human-AI-Coordination
fwg="$repo/fireboy_watergirl"
runtime="$(mktemp -d)/prepared"
python "$fwg/coordination_evaluation/prepare.py" --dest "$runtime"
python partner_observation.py "$runtime"
python reward_replay.py "$runtime" "$fwg/results/performance_analysis"
```

Lệnh ghi lại CSV thô tại đây. Chạy lại notebook để tổng hợp. prepare kiểm hash nguồn f49d816 và checkpoint từ archive. Chỉ nạp checkpoint đã được xác minh. Bản phát hành không chứa trọng số, định danh cá nhân hay dữ liệu người thô.

- `partner_observation_design.json` lưu phiên bản, seed, sáu chỉ số tính từ 0 và hash bảy model. `partner_observation_episodes.csv` có hai dòng cho mỗi khóa method, train_seed, ppo_role, eval_seed. Cặp intact và masked dùng cùng seed ban đầu, không ép hai policy đi cùng đường.
- `partner_observation_results.csv` có nhiều cấp tổng hợp. Lọc đúng scope trước khi cộng. lost và gained là số cặp đổi từ thắng sang thua và ngược lại. delta_pp = 100 × (masked_wins − intact_wins) / pairs.
- `partner_observation_stages.csv` lưu độ bao phủ ID cơ chế trung bình trong [0,1], số lượt cả hai từng đến cửa, lỡ thời điểm và thắng.
- `reward_replay.csv` đối chiếu từng tick của sáu quỹ đạo. Các cột without_ loại đúng một thành phần khỏi tổng thô. Không cập nhật trọng số.
- `navigation_repeat_pilot.csv` trích từ pilot L1 đã có, chỉ lấy independent_last và stochastic. Không huấn luyện lại pilot.

Phép che chỉ loại tín hiệu trực tiếp ở đầu vào PPO trên L3. Phạm vi kết luận và các yếu tố gây nhiễu nằm trong [phân tích điều chỉnh](../adaptation_analysis.md).
