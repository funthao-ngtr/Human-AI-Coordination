# L6 và L7 · Bệ đệm

Từ fireboy_watergirl chạy python -m unittest -v supplementary_experiment.sp_trials.test_platforms supplementary_experiment.sp_trials.tests.
Mỗi lần chọn một cấu hình, ví dụ python -m supplementary_experiment.sp_trials.run 6 platform_full --profile 5m --seeds 0 --out runs/platform_v2 --resume.
Dùng 7 cho Central Lift. Chạy từ đầu trong thư mục output mới. Giữ notebook cũ để resume checkpoint curriculum cũ.

| Variant | 16 đặc trưng mới | Thưởng bổ sung |
| --- | --- | --- |
| curriculum | Không | Không |
| platform_obs | Có | Không |
| platform_reward | Không | Có |
| platform_full | Có | Có |

Cả bốn dùng cùng curriculum và waypoint cũ. Chỉ bộ nhận diện bậc mới suy ra quan hệ từ hình học. Thử các điểm giậm cách nhau 5 px với một cú nhảy giữ hướng, gọi Mechanics._move từng tick. Đòi hỏi đáp chồng ít nhất 10 px, tránh hazard của từng vai. Cửa và thang dùng vị trí ban đầu. Đây là tập cú nhảy khả thi bảo thủ, chưa xét mọi cách điều khiển trên không hay trạng thái động. Không ghi đè hành động.

Slot padding thứ 7 của platform (120–135, vẫn 664 chiều) mô tả bậc, mặt nguồn, trạng thái nhảy, mục tiêu cao hơn, hướng, khoảng cách và vùng giậm. Thưởng mỗi vai trên từng cạnh gồm tiến độ tốt nhất tới vùng giậm (tối đa 1), giậm đúng hướng trong vùng (0,5), đáp bậc (2) hoặc đáp sàn tiếp theo (3). Thêm 2 khi cả hai từng leo từ bậc lên cùng sàn, không bắt buộc cùng tick. Thưởng cộng vào shaping cũ và chỉ dùng khi train. Không so trực tiếp raw return khác nhánh.

Đọc curves.csv tách spawn và partial. zone, takeoff, step, upper và pair_upper lần lượt ghi vào vùng, giậm đúng, đáp bậc, lên sàn và cả hai từng lên sàn. Số cuối là chỉ số platform trong JSON map, ground được gán chỉ số bằng số platform. Ví dụ step_water_0_4 ở L6 và step_water_0_3 ở L7. Tỷ lệ thắng cuối chỉ lấy từ 100 lượt full spawn. Theo dõi screens.jsonl để kiểm tra suy giảm. Bài kiểm tra dùng đường đi mẫu không tính là kết quả học.
