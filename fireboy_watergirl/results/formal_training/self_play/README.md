# PPO Self-play · Fireboy & Watergirl

**24/24 run đạt ngân sách 5 triệu tick vật lý.** Ở checkpoint cuối, hai nhân vật cùng dùng policy của một seed và hoàn thành 1.272/2.400 lượt tự chơi (53,00%). Có 209 lượt chết và 919 lượt hết giờ. Giữ cả các seed đạt 0%.

| Level | Seed 0 | Seed 1 | Seed 2 | Trung bình | SD (điểm %) |
|---|---:|---:|---:|---:|---:|
| L01 | 99% | 100% | 100% | 99,67% | 0,58 |
| L02 | 100% | 100% | 99% | 99,67% | 0,58 |
| L03 | 100% | 0% | 100% | 66,67% | 57,74 |
| L04 | 0% | 98% | 0% | 32,67% | 56,58 |
| L05 | 0% | 76% | 0% | 25,33% | 43,88 |
| L06 | 0% | 0% | 0% | 0,00% | 0,00 |
| L07 | 0% | 0% | 0% | 0,00% | 0,00 |
| L08 | 100% | 100% | 100% | 100,00% | 0,00 |

Mỗi seed có 100 lượt stochastic với seed môi trường 810000–810099. SD mẫu tính trên ba tỷ lệ của ba seed huấn luyện. Trung bình chung cho trọng số bằng nhau giữa các level. L03–L05 biến động mạnh theo seed. L06 và L07 đều đạt 0%, trong đó L06 hết giờ cả 300 lượt, L07 hết giờ 293 lượt và chết 7 lượt.

## Đường học

![Tỷ lệ hoàn thành tại 10 mốc kiểm tra của từng seed trên tám level](learning_curves.png)

Mỗi mốc trên hình dùng 10 lượt kiểm tra, tách riêng với 100 lượt ở bảng trên. Chẳng hạn L04 seed 1 đạt 9/10 ở mốc cuối và 98/100 khi đánh giá lại checkpoint cuối. Dùng `final.pt` ở update đầu tiên đạt ngân sách, kể cả khi mốc trước có điểm cao hơn.

## Dữ liệu và nguồn gốc

| Tệp | Nội dung |
|---|---|
| [by_level.csv](by_level.csv) · [final_self.csv](final_self.csv) | Tổng hợp theo level và chi tiết 24 seed. Các cột `_pct` tính theo %, `success_rate` nằm trong [0, 1]. |
| [final_self_episodes.csv](final_self_episodes.csv) | 2.400 lượt tự chơi, gồm kết cục, số tick, return và tương tác. |
| [training_summary.csv](training_summary.csv) | Ngân sách thực tế, số mẫu, kết cục khi train và thời gian tới 1 triệu tick. Thời gian tính bằng giây. |
| [learning_curves.csv](learning_curves.csv) · [screens.csv](screens.csv) | Các khoảng 100.000 tick có episode kết thúc và 240 mốc kiểm tra. Nhãn 5.100.000 là cận trên của khoảng cuối nếu rollout vượt 5 triệu tick. |
| [evaluation_inputs.csv](evaluation_inputs.csv) | 24 checkpoint cuối với đường dẫn tính từ `runs/`, SHA-256 file, digest trọng số, run ID và số tick. |
| [checkpoint_manifest.csv](checkpoint_manifest.csv) · [source_archives.csv](source_archives.csv) | SHA-256 của 288 checkpoint và 16 ZIP nguồn, kèm phiên bản môi trường chạy. |
| [run_provenance.json](run_provenance.json) | Cấu hình chung, commit và SHA-256 từng tệp nguồn từ hồ sơ huấn luyện. |

Đã đối chiếu log cập nhật, run ID, số mẫu PPO, SHA-256 checkpoint, digest trọng số cuối và số liệu từng lượt. Giữ nguyên trạng thái gốc `COMPLETE_REVIEW_REQUIRED`. Trọng số và log thô lưu ngoài Git. Kết quả này tách riêng với [pilot](../../../experiments/method_transfer/) và [thí nghiệm bổ sung L05](../../../supplementary_experiment/level_05/).

## Chuẩn bị đánh giá phối hợp

1. Dùng [mã nguồn huấn luyện f49d816](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/f49d8165b5a573ac2238a05c74a251b62abaa8f2/fireboy_watergirl) với xuống dòng LF. Bộ đánh giá kiểm tra hash của mã nguồn và cấu hình H1N. HEAD của nhánh lưu báo cáo khác commit này.
2. Giải nén gói riêng `FWG_Eval_Inputs_SP_24_Human_16.zip` vào `fireboy_watergirl/` trong checkout riêng. Gói có 24 checkpoint SP, 8 BC, 8 HProxy đã chọn, bộ `coordination_evaluation` và hướng dẫn. Dùng `python coordination_evaluation/check_sp_inputs.py --root runs` để kiểm tra riêng các đầu vào này.
3. Sau khi có đủ PPO-BC, thêm 24 run vào `runs/ppo_bc/Lxx/seed_n/`. Chạy `python coordination_evaluation/evaluate.py --profile formal --root runs --check` trước khi đánh giá toàn bộ.

**Phạm vi số liệu.** [Bộ đo cuối train](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/f49d8165b5a573ac2238a05c74a251b62abaa8f2/fireboy_watergirl/evaluation/native_eval.py) dùng chung một bộ sinh số cho cả loạt. Protocol phối hợp khởi tạo lại theo từng episode. Cần đo lại cả `sp_sp` trong cùng protocol với `sp_hp` và `pbc_hp`. Bảng trên chỉ phản ánh khả năng tự chơi cuối train. Chưa có kết quả phối hợp HProxy trong thư mục này.
