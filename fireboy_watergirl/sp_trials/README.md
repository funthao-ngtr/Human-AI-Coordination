# PPO Self-play · Thí nghiệm bổ sung L3–L7

Giải nén ZIP ở thư mục gốc của [Human-AI-Coordination](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/790065fd4e17a04b4451bec8b3686ebbe7604901). Kiểm tra có file `fireboy_watergirl/sp_trials/run.py` cạnh các thư mục `environment`, `training` và `supplementary_experiment`. Gói chỉ thêm thư mục sp_trials. Dùng code hiện có của repo, gồm cả `supplementary_experiment/level_05/relay.py`. Chạy từ fireboy_watergirl.

## Bắt đầu

```bash
cd fireboy_watergirl
python -m unittest -v sp_trials.tests
python -m sp_trials.check
python -m sp_trials.run 6 list
python -m sp_trials.run 6 curriculum --profile smoke
python -m sp_trials.run 7 curriculum --profile smoke
```

Dùng môi trường Python của repo. Đã kiểm tra trên Python 3.12, PyTorch 2.5.1 CPU, NumPy 2.3.5, pygame 2.6.1 và gymnasium 1.4.0. Không khởi động train khi import.

| Profile | Ngân sách mỗi seed | Đánh giá checkpoint cuối |
|---|---:|---:|
| smoke (mặc định) | 512 tick, 4 môi trường | 1 episode kiểm tra đường chạy |
| pilot | 2 triệu tick | 100 episode |
| 5m | 5 triệu tick | 100 episode |

Hai profile dài dùng cấu hình pilot PPO của repo và ngân sách tương ứng. Đây là các run bổ sung, không tạo trạng thái duyệt formal. Mỗi lần chạy học lại từ đầu trừ khi dùng `--resume`. CPU một luồng, 64 môi trường cho profile dài. Batch cuối có thể vượt nhẹ ngân sách. Đánh giá stochastic với bộ sinh số chung khởi tạo 810000, hai vai dùng cùng checkpoint. Tất cả đánh giá bắt đầu từ spawn gốc, horizon 3600, repeat 2, điều kiện thắng và reward H1N gốc. Những nhánh thay observation giữ đúng encoder của nhánh khi đánh giá.

## Chọn từng level

Mỗi dòng là một run độc lập cho các seed đã chọn. Có thể thay `--seeds 0 1 2` bằng một seed riêng, thay `5m` bằng `pilot` hoặc `smoke`. Đổi tên variant thành `baseline` để đối chứng với cùng runner. Các seed chạy lần lượt. Tên variant chỉ có nghĩa trong level tương ứng.

### L3 · Giữ khả năng mở đủ hai cần

```bash
python -m sp_trials.run 3 lr --profile 5m --seeds 0 1 2
python -m sp_trials.run 3 lever --profile 5m --seeds 0 1 2
```

Các nhánh đơn yếu tố gồm lr 0,0001, entropy 0,02, clip 0,1 và epochs 2. Mặc định lần lượt 0,0003, 0,01, 0,2 và 4. Nhánh lever thưởng tiến gần cần đúng vai tới 0,6 mỗi bên và +1 lần đầu cả hai cần cùng bật. Xem lever_fire, lever_water, pair. Screening mỗi 100K tick ở L3 để quan sát trước mốc 500K. Các màn khác dùng 500K. Mỗi screening có 10 lượt, dùng để chẩn đoán.

### L4 · Tách phân bổ reward và kỹ năng vượt hồ

```bash
python -m sp_trials.run 4 individual --profile 5m --seeds 0 1 2
python -m sp_trials.run 4 mixed --profile 5m --seeds 0 1 2
python -m sp_trials.run 4 hazard --profile 5m --seeds 0 1 2
python -m sp_trials.run 4 mixed_hazard --profile 5m --seeds 0 1 2
```

Với F, W là tổng điểm kích hoạt cần, qua hồ và chạm đích lần đầu của mỗi vai trong tick, đặt d = hệ số × (F − W). Hai reward là R + d và R − d. Hệ số bằng 1 ở individual và 0,5 ở mixed. Giữ trung bình hai vai bằng R, giữ success và các thành phần khác dùng chung. R là reward chung của nhánh. GAE nhận hai kênh, policy dùng chung. Log raw_return vẫn là tổng reward chung trước chiết khấu. Nhánh hazard trả tối đa 0,5 cho tiến độ trên hồ sau giậm nhảy trong vùng phù hợp, +1 khi đáp an toàn. mixed_hazard cộng phần này vào mixed. Xem safe_fire, safe_water và lever_water. So hazard với baseline, mixed_hazard với mixed.

### L5 · Bàn giao nút

```bash
python -m sp_trials.run 5 rear --profile 5m --seeds 0 1 2
python -m sp_trials.run 5 full --profile 5m --seeds 0 1 2
python -m sp_trials.run 5 relay --profile 5m --seeds 0 1 2
python -m sp_trials.run 5 relay_lr --profile 5m --seeds 0 1 2
```

rear và full tái sử dụng Relay của repo, gồm điều kiện giữ 10 tick. rear thưởng takeover và return_pass. full thêm front_progress và first_pass. relay thêm tiến độ người thứ hai và thưởng khi xác nhận return_pass, mỗi mục tối đa 1. relay_lr kết hợp relay với lr thấp. L5 cũng có lr, entropy, clip, epochs như L3. Dùng bảng 2 × 2 baseline, lr, relay, relay_lr để tách hai ảnh hưởng. Xem first, both, takeover, return_pass và đường học giai đoạn 2–4 triệu tick. Runner này tự train baseline, không yêu cầu ZIP checkpoint formal.

### L6 · Kiểm tra đường vòng và nhiệm vụ dài

```bash
python -m sp_trials.run 6 no_nav --profile 5m --seeds 0 1 2
python -m sp_trials.run 6 gamma --profile 5m --seeds 0 1 2
python -m sp_trials.run 6 path --profile 5m --seeds 0 1 2
python -m sp_trials.run 6 features --profile 5m --seeds 0 1 2
python -m sp_trials.run 6 path_features --profile 5m --seeds 0 1 2
python -m sp_trials.run 6 full --profile 5m --seeds 0 1 2
python -m sp_trials.run 6 curriculum --profile 5m --seeds 0 1 2
```

gamma chỉ thay discount từ 0,995 lên 0,999 khi train, đồng bộ trong potential, repeat và GAE. Các nhánh điều hướng mô tả bên dưới. L6 đi qua bậc phải, sàn dưới, bậc trái, sàn giữa, bậc phải trên và sàn đích. Đọc floor_fire_1 đến floor_fire_6 và tương tự cho water. Kiểm tra thêm both_passed và last_lever.

### L7 · Vận chuyển, đổi vai và leo bậc trái

```bash
python -m sp_trials.run 7 lift --profile 5m --seeds 0 1 2
python -m sp_trials.run 7 path_features --profile 5m --seeds 0 1 2
python -m sp_trials.run 7 full --profile 5m --seeds 0 1 2
python -m sp_trials.run 7 curriculum --profile 5m --seeds 0 1 2
```

lift thưởng lên thang ở đáy 0,5, có partner hỗ trợ lúc đi lên 1, tiến độ được nâng tối đa 1, đáp sàn gần nhất sau hỗ trợ 2, lần đầu đáp sàn 0,5, hạ thang sau khi một vai đã lên 0,5, cả hai cùng có mặt trên sàn 2. Điều kiện delivery là đã có hỗ trợ theo tracker trong lúc đi lên và đáp sàn trong 55 tick từ tiếp xúc đi lên gần nhất, không rơi lại nền. Đây là chỉ báo cho phép nhảy ra sớm. Không yêu cầu hai lever đổi trạng thái cùng tick. Xem board, assisted, delivery cho từng vai, reset_lift, both_landed, floor_*_2 (bậc trái), floor_*_3 (tầng cửa) và both_passed.

## Các đối chứng điều hướng dùng ở L6 và L7

- baseline giữ H1N. no_nav chỉ tắt navigation_progress. hybrid_potential vẫn có thành phần gần đích.
- path thay navigation_progress bằng tiến bộ tốt nhất tới từng điểm trung gian, giới hạn 2 điểm mỗi mục tiêu theo vai và giai đoạn, +1 cho mỗi lần đáp bề mặt kế tiếp lần đầu. Điểm trung gian khai báo riêng theo bản đồ trong l06.py và l07.py. Đây là shaping theo tuyến đặt trước, chưa chứng minh bảo toàn policy tối ưu.
- features chỉ bổ sung thông tin hình học và trạng thái phối hợp vào 16 ô padding của platform thứ 8. Giữ 664 chiều nhưng ý nghĩa khác. Dùng Trial khi load checkpoint. path_features kết hợp cả hai.
- relay chỉ bổ sung hỗ trợ qua cổng tại đúng độ cao, theo thứ tự đi trước và đổi vai. full ghép path_features, relay và riêng L7 có lift. Các bonus cộng vào H1N có thể cùng xuất hiện với cooperation gốc, không so raw return giữa các nhánh.
- curriculum dùng full với trạng thái khởi đầu trung gian đã được tạo bằng các hành động hợp lệ trên engine gốc. Trong 75% ngân sách đầu, mỗi lần reset có 25% xác suất về spawn, còn lại lấy mẫu từ các mốc gần đích rồi mở rộng dần về đầu bản đồ. Từ 75% trở đi mọi lần reset về spawn. Episode đã chạy được tiếp tục. Không học từ nhãn hành động, không chèn hành động mẫu trong rollout PPO hay evaluation. Tick dựng trạng thái ban đầu không tính vào ngân sách PPO. Mốc thời gian và lịch sử phần thưởng của trạng thái đó được giữ nguyên. So full với curriculum để đo tác dụng của hỗ trợ khởi tạo. Không gộp thắng từ giữa màn với thắng từ đầu.
- Các nhánh dùng tuyến và curriculum có thêm tri thức bản đồ. Khi báo cáo nên tách chúng khỏi PPO thuần. Các trọng số là giả thuyết thử nghiệm.

## Kết quả và tiếp tục chạy

```bash
python -m sp_trials.run 7 curriculum --profile 5m --seeds 0 1 2 --out runs/sp_trials --resume
python -m sp_trials.curves --out runs/sp_trials --width 100000
python -m sp_trials.summary --out runs/sp_trials
```

Mỗi run lưu vào `<out>/L07/curriculum/5m/seed_0/` theo level, nhánh, profile và seed. Trên Kaggle có thể dùng `--out /kaggle/working/sp_trials_runs`. Lưu cả thư mục kết quả để nối phiên. Resume cần latest.pt, đúng phiên bản mã, cấu hình và thư viện. Nếu phiên dừng trước checkpoint đầu và chỉ có log dở, dùng thư mục output mới. Nên để mỗi job ghi một thư mục riêng.

- config.json, updates.jsonl, episodes.jsonl lưu cấu hình, số thắng mỗi update và thời điểm đạt mốc tính từ lúc bắt đầu episode. prefix > 0 là lượt bắt đầu giữa màn. latest.pt chứa optimizer và trạng thái replay. screen_*.pt và screens.jsonl dùng theo dõi suy giảm. final.pt là checkpoint cuối.
- curves.csv chia theo tick cuối update, tách spawn và partial. Ô tỷ lệ trống khi chưa có episode kết thúc. hit là số episode chạm mốc. Một mốc có thể xuất hiện ở cùng episode với mốc khác.
- final_episodes.json và summary.json chỉ tính đánh giá từ đầu. seeds.csv và comparison.csv tổng hợp run hoàn tất theo profile, gồm cả seed đạt 0. Tỷ lệ nằm trong [0,1]. Kiểm tra đủ seed trước khi kết luận. Dùng success_rate ở checkpoint cuối, không lấy lượt thắng theo kịch bản hay kết quả smoke làm thành tích học.
- File sp_trials/check.py phát lại đường đi cố định để kiểm tra vật lý và reward. L6 hoàn thành ở tick 1369, L7 ở tick 955. Các mốc này chỉ xác nhận nhiệm vụ khả thi. Chưa có kết quả 5 triệu tick cho mã bổ sung.
