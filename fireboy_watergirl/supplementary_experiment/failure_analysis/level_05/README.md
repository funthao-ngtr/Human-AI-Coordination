# Thực nghiệm bổ sung về phối hợp qua cửa ở Level 5

Thư mục này nằm trong `fireboy_watergirl/supplementary_experiment/failure_analysis/level_05/`. Chỉ chạy sau khi nhóm đã hoàn thành training và evaluation chính. Đây là thử nghiệm riêng cho PPO Self-play, không dùng HProxy hay PPO-BC. Không có bước nào tự chạy khi import hoặc khi chạy pipeline formal.

## Cách chạy

Dùng thư mục `supplementary_experiment/` trong `fireboy_watergirl/` của đúng phiên bản đã train seed tương ứng. Dùng môi trường Python của formal. Tất cả lệnh bên dưới chạy từ `fireboy_watergirl/`. Đưa ZIP kết quả gốc vào đường dẫn tương ứng, hoặc truyền trực tiếp thư mục seed chứa status.json, checkpoints/final.pt, evaluation/final_self/summary.json và episodes_both.json.

Bản seed 0 đã kiểm tra dùng commit `f49d8165b5a573ac2238a05c74a251b62abaa8f2` của funthao-ngtr/Human-AI-Coordination. Nếu bản đang mở có hash cấu hình khác, tạo worktree riêng từ thư mục gốc repo rồi chép thư mục thử nghiệm vào đó để đọc đúng checkpoint đã lưu. Giữ nguyên cấu hình và quy trình phê duyệt formal của nhóm. Chỉ dùng phiên bản tương ứng với lần huấn luyện đã hoàn tất.

```bash
git worktree add --detach ../fwg-l5-supp f49d8165b5a573ac2238a05c74a251b62abaa8f2
cp -R fireboy_watergirl/supplementary_experiment ../fwg-l5-supp/fireboy_watergirl/
cd ../fwg-l5-supp/fireboy_watergirl
```

**Kiểm tra đầu vào, không huấn luyện**

```bash
python -m supplementary_experiment.failure_analysis.level_05 check --formal FWG_PPO_SP_L05_formal_5M_s0.zip
```

Lệnh này xác nhận trạng thái train, method, level, seed, cấu hình, mã nguồn liên quan, hash checkpoint và 100 lượt stochastic self-play. COMPLETE_REVIEW_REQUIRED nghĩa là đã chạy hết ngân sách, nhóm vẫn cần rà soát kết quả. Lệnh không kiểm tra tình trạng toàn bộ các level hay các phương pháp khác.

**Chạy khi đã hoàn tất phần chính**

```bash
python -m supplementary_experiment.failure_analysis.level_05 run --formal FWG_PPO_SP_L05_formal_5M_s0.zip
```

Mặc định chạy cả rear và full. Có thể thêm `--variant rear` hoặc `--variant full` để tách phiên. Dùng `--resume` với cùng đầu vào và thư mục kết quả để tiếp tục, kể cả khi chuyển sang chạy nhánh thứ hai. Lưu cả thư mục kết quả khi kết thúc phiên Kaggle. Có thể chọn nơi lưu bằng `--out /kaggle/working/supplementary`. Mỗi lần chạy dùng một seed lấy từ file formal. Lặp lại với ZIP từng seed còn lại.

## Thiết kế

| Nhánh | Cách thực hiện |
|---|---|
| baseline | Dùng lại checkpoint cuối H1N, tái hiện 100 lượt và kiểm tra outcome, ticks, raw return với log. |
| rear | Học từ đầu với H1N cộng takeover và return_pass. |
| full | Học từ đầu như rear, thêm front_progress và first_pass. |

Mỗi nhánh mới dùng cùng seed, cấu hình PPO, action repeat 2, horizon 3.600 tick, ngân sách 5 triệu tick vật lý. Tổng chi phí thêm khoảng 10 triệu tick train cho mỗi seed nếu chạy cả hai. Collector có thể vượt nhẹ ngân sách ở bước vector cuối. Cứ khoảng 500.000 tick có screening 10 lượt và lưu latest.pt. Khi chạy lại, phần chưa lưu từ checkpoint gần nhất sẽ được tính lại. Chỉ đánh giá checkpoint cuối. Mọi nhánh đều đánh giá bằng H1N gốc với cùng 100 lượt stochastic và cùng seed gốc. Nếu tái hiện baseline lệch, kiểm tra phiên bản PyTorch và source trước khi train.

## Reward bổ sung khi train

Các trọng số dưới đây là giả thuyết ban đầu. Hai nhân vật có thể đổi vai. Trạng thái giữ nút được xét ngay trước chuyển động của từng tick, kể cả tick thứ hai trong action repeat.

| Tên | Điểm | Điều kiện |
|---|---:|---|
| front_progress | Tổng tối đa 1 | Một agent giữ nút trước, agent kia tiến xa hơn mốc x tốt nhất của chính nó, không cùng đè nút. Chuẩn hóa phần tăng theo khoảng cách từ điểm sinh đến mép xa của cửa. |
| first_pass | 0,5 | Agent đầu qua hẳn cửa với hỗ trợ từ nút trước liên tục trong lúc đi qua. |
| takeover | 0,5 | Agent qua trước giữ nút sau liên tục 10 tick khi đồng đội vẫn cần qua cửa. |
| return_pass | 1 | Cả hai đã qua, người đi trước hỗ trợ liên tục bằng nút sau trong suốt lần qua của người thứ hai và đã giữ ít nhất 10 tick. |

Ba sự kiện rời rạc chỉ thưởng một lần mỗi episode. Giữ nút đứng yên không sinh điểm lặp. H1N gốc vẫn giữ nguyên cả control_activation và cooperation. Một lần qua cửa có thể nhận cả điểm gốc và điểm có điều kiện bổ sung. Vì vậy chỉ so sánh hiệu suất đánh giá chung, không so trực tiếp return khi train. Nếu cả hai cùng qua trong một tick, ghi nhận qua cửa nhưng không suy đoán vai trò.

## Đọc kết quả

Mặc định lưu tại `runs/supplementary_experiment/L05/seed_<n>/`. File comparison.csv có một hàng cho mỗi nhánh hoàn tất. Trong episodes.csv, mốc sự kiện dùng tick vật lý tính từ 1, ô trống nghĩa là chưa quan sát được. first và both dựa trên mép trái nhân vật đã vượt mép phải cửa. first_pass và return_pass dùng điều kiện hỗ trợ chặt hơn.

- first_passage_rate đo tỷ lệ có ít nhất một người qua.
- second_given_first bằng số lượt cả hai qua chia cho số lượt có người qua trước. Để trống khi mẫu số bằng 0.
- success_rate đo tỷ lệ hai người cùng ở đúng cửa thoát.
- Đối chiếu rear với baseline để kiểm tra tác dụng của đổi vai. Đối chiếu full với rear để kiểm tra phần hỗ trợ phía trước. Báo cáo từng seed trước khi tổng hợp. Một seed chưa đủ để kết luận.

## Kiểm thử

```bash
python -m unittest -v supplementary_experiment.failure_analysis.level_05.test_relay
```

Sáu kiểm thử bao gồm đối xứng vai trò, nhả nút sớm, chống lặp thưởng, mẫu số bằng 0, tính tương đương với môi trường gốc và hai lần smoke train 512 tick trong thư mục tạm. Kết quả smoke không phải kết quả thực nghiệm.
