# Trajectory và chuỗi hành động

SP và PPO-BC đều ghép HProxy. Một mẫu hp_hp dùng đối chiếu. Trong tên file, s là seed huấn luyện, fire hoặc water là vai PPO, cụm cuối là seed đánh giá. Mỗi biểu đồ có trục tick riêng cho từng lượt. Vùng vàng trên L8 đánh dấu x có thể chạm cần, còn phải kiểm tra y và hướng.

[Bảng mốc](case_evidence.csv) · [Chuỗi lệnh](joint_actions.csv) · [Kiểm tra native](../native_verification.csv) · [Bảng chọn mẫu](../representatives.csv)

Mã hành động 0 đứng, 1 trái, 2 phải, 3 nhảy, 4 nhảy trái, 5 nhảy phải. Hàng lệnh ghi các đoạn từ start đến end, bao gồm cả hai đầu. Trường last_commands gồm 10 quyết định cuối cùng.

## L1

![Dấu vết L1](level_01_trajectories.png)

| Trace gốc | Kết quả | Tick | Lý do chọn |
|---|---|---:|---|
| [L01_pbc_hp_s0_water_810082](../failure_case_trajectories/L01_pbc_hp_s0_water_810082.jsonl.gz) | Chạm hồ nguy hiểm | 266 | modal |
| [L01_pbc_hp_s2_fire_810093](../failure_case_trajectories/L01_pbc_hp_s2_fire_810093.jsonl.gz) | Thắng | 1087 | paired_win |
| [L01_sp_hp_s2_fire_810064](../failure_case_trajectories/L01_sp_hp_s2_fire_810064.jsonl.gz) | Chạm hồ nguy hiểm | 225 | modal |
| [L01_sp_hp_s2_fire_810093](../failure_case_trajectories/L01_sp_hp_s2_fire_810093.jsonl.gz) | Chạm hồ nguy hiểm | 355 | paired_loss |

## L2

![Dấu vết L2](level_02_trajectories.png)

| Trace gốc | Kết quả | Tick | Lý do chọn |
|---|---|---:|---|
| [L02_pbc_hp_s0_water_810031](../failure_case_trajectories/L02_pbc_hp_s0_water_810031.jsonl.gz) | Thắng | 517 | paired_win |
| [L02_pbc_hp_s1_fire_810060](../failure_case_trajectories/L02_pbc_hp_s1_fire_810060.jsonl.gz) | Chạm hồ nguy hiểm | 251 | modal |
| [L02_sp_hp_s0_water_810031](../failure_case_trajectories/L02_sp_hp_s0_water_810031.jsonl.gz) | Chạm hồ nguy hiểm | 173 | paired_loss |
| [L02_sp_hp_s2_water_810065](../failure_case_trajectories/L02_sp_hp_s2_water_810065.jsonl.gz) | Chạm hồ nguy hiểm | 208 | modal |

## L3

![Dấu vết L3](level_03_trajectories.png)

| Trace gốc | Kết quả | Tick | Lý do chọn |
|---|---|---:|---|
| [L03_pbc_hp_s0_water_810001](../failure_case_trajectories/L03_pbc_hp_s0_water_810001.jsonl.gz) | Thắng | 313 | paired_win |
| [L03_pbc_hp_s1_fire_810098](../failure_case_trajectories/L03_pbc_hp_s1_fire_810098.jsonl.gz) | Thắng | 305 | paired_win |
| [L03_pbc_hp_s1_water_810055](../failure_case_trajectories/L03_pbc_hp_s1_water_810055.jsonl.gz) | Chỉ một vai từng tới đích | 3600 | modal |
| [L03_sp_hp_s0_water_810001](../failure_case_trajectories/L03_sp_hp_s0_water_810001.jsonl.gz) | Lệch thời điểm ở đích | 3600 | paired_loss |
| [L03_sp_hp_s1_fire_810098](../failure_case_trajectories/L03_sp_hp_s1_fire_810098.jsonl.gz) | Chững sau kích hoạt | 3600 | modal · paired_loss |

## L4

![Dấu vết L4](level_04_trajectories.png)

| Trace gốc | Kết quả | Tick | Lý do chọn |
|---|---|---:|---|
| [L04_pbc_hp_s0_fire_810052](../failure_case_trajectories/L04_pbc_hp_s0_fire_810052.jsonl.gz) | Chạm hồ nguy hiểm | 140 | modal |
| [L04_pbc_hp_s1_water_810032](../failure_case_trajectories/L04_pbc_hp_s1_water_810032.jsonl.gz) | Chạm hồ nguy hiểm | 193 | paired_loss |
| [L04_sp_hp_s0_fire_810065](../failure_case_trajectories/L04_sp_hp_s0_fire_810065.jsonl.gz) | Chạm hồ nguy hiểm | 105 | double_death |
| [L04_sp_hp_s1_fire_810044](../failure_case_trajectories/L04_sp_hp_s1_fire_810044.jsonl.gz) | Chạm hồ nguy hiểm | 123 | modal |
| [L04_sp_hp_s1_water_810032](../failure_case_trajectories/L04_sp_hp_s1_water_810032.jsonl.gz) | Thắng | 1694 | paired_win |

## L5

![Dấu vết L5](level_05_trajectories.png)

| Trace gốc | Kết quả | Tick | Lý do chọn |
|---|---|---:|---|
| [L05_pbc_hp_s0_fire_810051](../failure_case_trajectories/L05_pbc_hp_s0_fire_810051.jsonl.gz) | Chỉ một vai từng tới đích | 3600 | modal |
| [L05_pbc_hp_s0_water_810024](../failure_case_trajectories/L05_pbc_hp_s0_water_810024.jsonl.gz) | Thiếu nút sau | 3600 | front_only |
| [L05_pbc_hp_s1_fire_810084](../failure_case_trajectories/L05_pbc_hp_s1_fire_810084.jsonl.gz) | Thắng | 277 | undetected_support |
| [L05_pbc_hp_s1_water_810092](../failure_case_trajectories/L05_pbc_hp_s1_water_810092.jsonl.gz) | Thắng | 325 | paired_win |
| [L05_pbc_hp_s2_water_810023](../failure_case_trajectories/L05_pbc_hp_s2_water_810023.jsonl.gz) | Chỉ một vai từng tới đích | 3600 | paired_loss |
| [L05_sp_hp_s0_fire_810000](../failure_case_trajectories/L05_sp_hp_s0_fire_810000.jsonl.gz) | Thiếu nút sau | 3600 | modal |
| [L05_sp_hp_s1_fire_810016](../failure_case_trajectories/L05_sp_hp_s1_fire_810016.jsonl.gz) | Chỉ một vai từng tới đích | 3600 | static |
| [L05_sp_hp_s1_water_810092](../failure_case_trajectories/L05_sp_hp_s1_water_810092.jsonl.gz) | Lệch thời điểm ở đích | 3600 | paired_loss |
| [L05_sp_hp_s2_water_810023](../failure_case_trajectories/L05_sp_hp_s2_water_810023.jsonl.gz) | Thắng | 599 | paired_win |
| [L05_sp_hp_s2_water_810042](../failure_case_trajectories/L05_sp_hp_s2_water_810042.jsonl.gz) | Hết giờ khác | 3600 | other |

## L6

![Dấu vết L6](level_06_trajectories.png)

| Trace gốc | Kết quả | Tick | Lý do chọn |
|---|---|---:|---|
| [L06_pbc_hp_s0_fire_810000](../failure_case_trajectories/L06_pbc_hp_s0_fire_810000.jsonl.gz) | Chưa bật cơ chế | 3600 | modal · reversal |
| [L06_sp_hp_s0_fire_810002](../failure_case_trajectories/L06_sp_hp_s0_fire_810002.jsonl.gz) | Chưa bật cơ chế | 3600 | modal |

## L7

![Dấu vết L7](level_07_trajectories.png)

| Trace gốc | Kết quả | Tick | Lý do chọn |
|---|---|---:|---|
| [L07_pbc_hp_s0_water_810017](../failure_case_trajectories/L07_pbc_hp_s0_water_810017.jsonl.gz) | Chững sau kích hoạt | 3600 | modal |
| [L07_pbc_hp_s1_water_810066](../failure_case_trajectories/L07_pbc_hp_s1_water_810066.jsonl.gz) | Chững sau kích hoạt | 3600 | after_lift |
| [L07_sp_hp_s1_water_810088](../failure_case_trajectories/L07_sp_hp_s1_water_810088.jsonl.gz) | Chững sau kích hoạt | 3600 | modal |

## L8

![Dấu vết L8](level_08_trajectories.png)

| Trace gốc | Kết quả | Tick | Lý do chọn |
|---|---|---:|---|
| [L08_hp_hp_sNA_both_810064](../failure_case_trajectories/L08_hp_hp_sNA_both_810064.jsonl.gz) | Cùng vùng, thiếu hướng chung | 3600 | reference |
| [L08_pbc_hp_s0_fire_810069](../failure_case_trajectories/L08_pbc_hp_s0_fire_810069.jsonl.gz) | Chưa đủ hai vai tới cần | 3600 | modal |
| [L08_pbc_hp_s0_water_810073](../failure_case_trajectories/L08_pbc_hp_s0_water_810073.jsonl.gz) | Chưa đủ hai vai tới cần | 3600 | paired_loss |
| [L08_sp_hp_s0_fire_810028](../failure_case_trajectories/L08_sp_hp_s0_fire_810028.jsonl.gz) | Đến cần chung khác lúc | 3600 | modal |
| [L08_sp_hp_s0_fire_810086](../failure_case_trajectories/L08_sp_hp_s0_fire_810086.jsonl.gz) | Lệch thời điểm ở đích | 3600 | after_team |
| [L08_sp_hp_s0_water_810073](../failure_case_trajectories/L08_sp_hp_s0_water_810073.jsonl.gz) | Thắng | 253 | paired_win |
