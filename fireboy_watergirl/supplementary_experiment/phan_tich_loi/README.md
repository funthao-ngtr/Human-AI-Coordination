# Phân tích lỗi và thử nghiệm Self-play theo level

Các thí nghiệm chạy độc lập với pipeline formal. [Bảng kết quả](results.csv) tổng hợp 13 lần train PPO Self-play, mỗi lần khoảng 5 triệu physics tick và 100 episode đánh giá checkpoint cuối từ spawn gốc. Mỗi dòng ứng với một variant và training seed. Không gộp các seed khác nhau để suy ra tác động của một thay đổi.

| Level | Câu hỏi | Kết quả cuối theo từng cấu hình |
|---|---|---|
| [L3](level_03/self_play/) | Thưởng tiếp cận lever có duy trì được hành vi trên seed 1 từng thất bại? | lever đạt 100/100 ở cả seed 0 và 1. |
| [L4](level_04/self_play/) | Thực thi jump hay thưởng vượt hazard? | Seed 0 đạt 100/100 với jump_pulse, 0/100 với mixed_hazard và hazard_dense. jump_pulse thay đổi cả cách thực thi action khi đánh giá. |
| [L5](level_05/self_play/) | Thưởng tiếp cận nút sau và LR thấp có giúp duy trì phối hợp? | Seed 0 đạt 20/100 với relay_complete_lr. relay, relay_complete và relay_lr đều đạt 0/100. |
| [L6](level_06/self_play/) | Tín hiệu về bậc đệm có giúp chuyển tầng? | curriculum và platform_full đều đạt 0/100. Với platform_full, cả hai từng lên tầng 1 trong 99 lượt và tầng 2 trong 10 lượt. |
| [L7](level_07/self_play/) | Hai nhân vật có cùng tiến được sau thang máy? | curriculum và platform_full đều đạt 0/100. Với platform_full, Watergirl lên tầng 2 trong 94 lượt, Fireboy lên tầng 1 trong 0 lượt. |

[Thiết kế và mã L5 ban đầu](level_05/) so sánh H1N với hai cách thưởng hỗ trợ qua cửa. [Bảng replay L5](level_05/self_play/L5_R2_replay_100.csv) là phân tích lại 100 episode relay_complete_lr đã tính trong bảng trên. Có 56 lượt chưa ai qua cửa, 7 lượt chỉ một người qua, 17 lượt cả hai qua và chạm đích lệch nhau, 20 lượt thắng. Cột pushback đánh dấu dịch chuyển lùi quá 5 px trong một tick.

## Dữ liệu từng level

- `configs.jsonl` giữ cấu hình gốc, phiên bản thư viện và định danh run.
- `training.csv.gz` chứa mỗi episode đã kết thúc, tick tại cuối update, kết quả, số lần nhảy và các mốc hành vi. `prefix=0` là xuất phát từ đầu màn.
- `bins.csv` chia theo cuối update, mỗi khoảng 500.000 tick và gộp phần vượt ngân sách của update cuối vào khoảng cuối. Tách riêng spawn và partial. Cột hit trống nghĩa là không ghi nhận mốc đó trong nhóm. Một số variant không có detector tương ứng.
- `screens.jsonl` ghi các lượt kiểm tra định kỳ trên 10 episode. `evaluation.csv` ghi 100 episode cuối mỗi run, bắt đầu từ seed 810000. Cột sự kiện ghi tick đầu tiên, ô trống là không ghi nhận. Cùng eval seed không đảm bảo cùng chuỗi hành động vì bộ sinh số ngẫu nhiên chạy liên tục.
- Round 1 lấy từ hai gói FWG_SP_results, Round 2 từ FWG_L345_R2_results và FWG_Platform_results. Checkpoint và output đầy đủ được lưu riêng theo quy ước repo.

## Chạy lại

[Mã dùng chung](../sp_trials/) và [mô tả platform](../sp_trials/PLATFORMS.md). Chạy từ thư mục `fireboy_watergirl/` trong môi trường Python của dự án.

```bash
python -m unittest supplementary_experiment.sp_trials.tests supplementary_experiment.sp_trials.test_round2 supplementary_experiment.sp_trials.test_platforms supplementary_experiment.sp_trials.test_button supplementary_experiment.sp_trials.test_color supplementary_experiment.sp_trials.test_l5_limit
python -m supplementary_experiment.sp_trials.run 5 list
python -m supplementary_experiment.sp_trials.run 5 relay_complete_lr_900 --profile smoke --seeds 0 --out runs/l5_horizon
```

Đổi profile thành `5m` để train đầy đủ. Dùng thư mục output riêng cho từng phiên bản. Notebook Kaggle dưới đây giữ nguyên commit nguồn từng đợt để có thể chạy lại đúng phiên bản. Bật Internet và chọn Run All.

| Notebook | Phạm vi | Trạng thái |
|---|---|---|
| [Round 1](../notebooks/FWG_SP_Kaggle.ipynb) | L3–L7, chỉnh JOBS theo results.csv | Đã có kết quả |
| [Round 2 L3–L5](../notebooks/FWG_L345_R2_Kaggle.ipynb) | Sáu job | Đã có kết quả |
| [Round 2 L6–L7](../notebooks/FWG_Platform_Kaggle.ipynb) | platform_full | Đã có kết quả |
| [L5 horizon](../notebooks/FWG_L5_Horizon_Kaggle.ipynb) | Giả thuyết giảm thời gian mắc kẹt bằng cách cắt lượt train ở 900 tick, vẫn đánh giá 3.600 tick. So sánh với relay_complete_lr seed 0. | Chưa có kết quả 5M |
| [L6–L7 màu](../notebooks/FWG_Color_Kaggle.ipynb) | platform_color và đối chứng tùy chọn platform_blind. Giữ các tín hiệu platform và curriculum. | Chưa có kết quả 5M |
| [L6–L7 cặp nút](../notebooks/FWG_Button_Kaggle.ipynb) | Bản thử nghiệm cũ dùng liên kết thật và giả định bố trí nút hai bên cửa cùng tầng. | Lưu tham khảo, chưa có kết quả 5M |
