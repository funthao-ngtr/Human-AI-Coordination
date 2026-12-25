# Đánh giá chuyển giao phương pháp PPO

Đọc [báo cáo](method_transfer_evaluation_report.md), [môi trường](environment_comparison.md), [thành phần](method_component_comparison.md) và [điều chỉnh](adaptation_analysis.md). Bản HTML gộp bốn phần, có nhúng hình. Tên tệp theo nội dung.

### [State distribution shift khi đổi đồng đội](method_transfer_evaluation_report.md#state-distribution-shift)

Ở L2, khi Watergirl do SP điều khiển đã tới cửa, số quyết định mới trung vị tăng từ 0 khi tự chơi lên 48 khi ghép HProxy. Xem [bảng theo vai và seed](l2_post_exit.csv). Để tạo lại bảng, chạy `python post_exit_exposure.py` trong thư mục này bằng Python 3.10 trở lên. Script chỉ đọc log đánh giá đã lưu và dùng thư viện chuẩn.

Mỗi vai có một hàng gộp (train_seed = all) và ba hàng theo seed. Chỉ cộng các hàng cùng cấp. Hai hàng SP + SP theo vai dùng chung 300 episode. Với các lượt đã tới đích, số quyết định mới bằng tổng số quyết định trừ số thứ tự quyết định chứa tick chạm cửa đầu tiên, tính từ 1. Số tick còn lại tính tới khi lượt chơi kết thúc, bao gồm cả thời gian ở ngoài vùng đích.

## Tái tạo kết quả

Giải nén và chạy trong thư mục có notebook, dùng Python 3.12. Chạy kiểm tra SHA trước khi tái tạo vì việc ghi lại hình có thể làm thay đổi byte theo nền tảng.

```bash
sha256sum -c SHA256SUMS
python -m pip install -r requirements.txt
jupyter lab cross_environment_analysis.ipynb
```

Chọn Run All. Notebook đọc dữ liệu cục bộ và ghi lại CSV tổng hợp cùng các hình PNG. Không huấn luyện hoặc tải trọng số khi chạy notebook. Mã tái mô phỏng cần runtime riêng, xem [hướng dẫn](ablation_results/README.md). Tệp Markdown và HTML là bản chốt theo dữ liệu kèm theo.

## Cách đọc dữ liệu

- `data/sources.csv` liệt kê 28 bản chụp đầu vào, đường dẫn tương ứng ở [commit nguồn](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/edfece2a65559b980f63b930f31f45cf602adb90) và SHA-256. Tệp episode chính thức giữ riêng từng phương pháp. Pilot và số ước lượng Figure 4a giữ riêng khỏi dữ liệu formal.
- `overcooked_experiment_summary.csv` có 105 hàng. Cột n là số episode, reward là điểm đội trung bình, soups là số súp trung bình, sd_episode là SD mẫu giữa episode, rows là số dòng chứng cứ log huấn luyện. Cột trống có nghĩa không áp dụng hoặc không có log. Chọn partner=hproxy và player_order=combined cho 30 trung bình theo seed. Loại combined khi cộng số lượt gốc. Không cộng lặp ngân sách huấn luyện qua các thứ tự.
- `overcooked_configuration.csv`, `overcooked_by_order.csv`, `overcooked_seed_effects.csv`, `overcooked_paper_comparison.csv` lần lượt lưu cấu hình, trung bình và SD giữa seed, chênh lệch từng seed và so sánh mốc ước lượng của bài gốc. Tên Counter Circuit rút gọn từ counter_circuit_o_1order.
- `fwg_by_level_pct.csv`, `fwg_seed_effects.csv` lưu tỷ lệ 0–100, chênh lệch bằng đpt. sp là PPO Self-play, pbc là PPO-BC, hp là HProxy, bc là BC. Ví dụ sp_hp nghĩa là ghép SP với HProxy, có cả hai vai. `fwg_role_metrics.csv` dùng tỷ lệ 0–1, mỗi ô n=100. time_s tính giây chỉ trong lượt thắng, partner_dead ghi nhận đối tác chết, support là mốc hỗ trợ relay, both là cả hai từng ở đúng cửa, missed là cả hai từng đến nhưng không thắng. Ô trống là không áp dụng hoặc không có lượt thắng.
- `fwg_win_contributions.csv` đếm lượt thắng, `fwg_training_budget.csv` ghi ngân sách, `seed_consistency.csv` và `sensitivity_by_game.csv` đo độ nhạy theo seed và theo màn. Giữ đơn vị từng game, Δ luôn lấy PPO-BC trừ SP ngoại trừ đối chứng đầu vào.
- `ablation_results/` chứa dữ liệu cấp episode khi che quan sát, mô tả thiết kế, mã mô phỏng, bảng chấm lại reward và trích xuất đối chứng pilot L1. Không gộp 240 episode mới vào mẫu formal.
