# Báo cáo mức độ tái hiện — PPO Self-play

**Task 6.3 | Preliminary cập nhật 3/5 layouts | 06/12/2026**

## 1. Mục tiêu và phạm vi

Tái hiện PPO Self-play theo Carroll et al. (2019) bằng source Overcooked-AI/RLlib được ghim, nhằm phục vụ đồ án DS201. Không phát triển thuật toán mới. Không bao gồm BC/Human Model/PPO-BC và không tuyên bố tái hiện các kết luận human-AI của paper.

## 2. Mức độ hoàn thành

| Mức | Bằng chứng | Trạng thái |
|---|---|---|
| Implementation | Shared policy, upstream CNN/PPO, event shaping, runner, log/checkpoint | Đã triển khai; có sai khác đã ghi nhận |
| Model verification | 5 PASS trong summary Task 2; Counter Circuit ID cũ cần phân biệt | Kiểm tra kiến trúc/forward, không chứng minh recipe formal trên 5 layout |
| Training pipeline | Smoke, restore trong process mới, resource pilot A | Đã kiểm tra theo báo cáo Task 3–4 |
| Formal training | Cramped Room, Asymmetric Advantages, Coordination Ring; seeds 0/1/2, mỗi run 417 iterations | 9/15 hoàn tất |
| Performance reproduction | Chưa có evaluation độc lập và đối chiếu metric với paper | Chưa xác nhận |

## 3. Kết quả thực nghiệm đã có

Nguồn: [training_results.csv](../../results/self_play/cramped_room/training_results.csv), [training_report.md](../../results/self_play/cramped_room/training_report.md), [experiment_manifest.csv](../../results/self_play/cramped_room/experiment_manifest.csv).

| Layout | Seeds hoàn tất | Steps/seed | Trạng thái |
|---|---:|---:|---|
| Cramped Room | 3/3 | 2,001,600 | COMPLETE |
| Asymmetric Advantages | 3/3 | 2,001,600 | COMPLETE |
| Coordination Ring | 3/3 | 2,001,600 | COMPLETE |
| Forced Coordination | 0/3 xác nhận | 2,001,600 dự kiến | Chờ dữ liệu |
| Counter Circuit (counter_circuit_o_1order) | 0/3 xác nhận | 2,001,600 dự kiến | Chờ dữ liệu |

| Seed | Sparse cuối | Total cuối | Sparse trung bình 50 iterations cuối | Runtime (s) |
|---|---:|---:|---:|---:|
| 0 | 7.0000 | 14.0000 | 5.9560 | 3266.19 |
| 1 | 5.4000 | 10.8000 | 6.5320 | 3240.36 |
| 2 | 5.4000 | 10.8000 | 4.5040 | 3226.99 |
| Mean | 5.9333 | 11.8667 | 5.6640 | 3244.51 |
| Sample SD | 0.9238 | 1.8475 | 1.0451 | — |

Tổng 1,251 metric rows, 6,004,800 environment steps, 9,733.53 s (~2.70 giờ) wall time training. Final sparse SEM=0.5333. Mean reward cuối là thống kê training, không phải điểm đánh giá độc lập. Checkpoint cuối mỗi seed được lưu trong repo; chưa chạy inference độc lập từ các checkpoint formal này.

Sparse reward tăng ở giai đoạn đầu, giảm quanh giai đoạn giảm shaping, sau đó phục hồi một phần. Không quy kết nguyên nhân cho shaping horizon vì thiếu đối chứng; chưa kết luận hội tụ. Total reward tại các mốc cuối bằng 2× sparse trong dữ liệu quan sát, phù hợp cơ chế reward cho hai agent. Không so trực tiếp với Figure 8 khi đơn vị chưa được chuẩn hóa.

### Bổ sung Asymmetric Advantages và Coordination Ring

Nguồn: [Asymmetric Advantages](../../results/self_play/asymmetric_advantages/), [Coordination Ring](../../results/self_play/coordination_ring/). Thống kê tính lại từ training_results.csv và runtime.csv; manifest và resolved configs được đối chiếu.

| Layout | Seed | Sparse cuối | Total cuối | Sparse trung bình 50 iterations cuối | Runtime (s) |
|---|---:|---:|---:|---:|---:|
| Asymmetric Advantages | 0 | 1.8 | 3.6 | 4.584 | 3694.99 |
| Asymmetric Advantages | 1 | 6.4 | 12.8 | 4.096 | 3696.47 |
| Asymmetric Advantages | 2 | 0 | 0 | 0.320 | 3663.27 |
| Coordination Ring | 0 | 0 | 0 | 0.072 | 3449.89 |
| Coordination Ring | 1 | 0 | 0 | 0.000 | 3368.62 |
| Coordination Ring | 2 | 0 | 0 | 0.144 | 3440.62 |

| Layout | Final sparse mean ± sample SD | Final SEM | Mean sparse 50 iterations cuối | Peak mean sparse (steps) | Runtime cộng 3 seeds (h) |
|---|---|---:|---:|---|---:|
| Cramped Room | 5.9333 ± 0.9238 | 0.5333 | 5.664 | 11.0667 (326400) | 2.704 |
| Asymmetric Advantages | 2.7333 ± 3.3005 | 1.9055 | 3.000 | 11.8000 (316800) | 3.071 |
| Coordination Ring | 0 ± 0 | 0 | 0.072 | 3.3333 (379200) | 2.850 |

Tổng 9/15 runs, 3,753 metric rows, 18,014,400 environment steps; tổng wall time các run 31,047.39 s (~8.62 giờ), không phải elapsed time chung hoặc GPU quota đo trực tiếp. Mỗi seed đủ 417 iteration liên tiếp, steps tăng 4800 và metrics hữu hạn; manifest ghi completed. Cấu hình chung của 9 runs khớp nhau, LR theo layout đúng. Checkpoint đã lưu và kiểm tra checksum, chưa inference.

**Phân tích:** AA có đỉnh reward cao nhưng suy giảm, biến động lớn giữa seeds; Ring có cả ba final sparse bằng 0, trung bình cửa sổ cuối chỉ 0.072. SD=0 của Ring phản ánh cả ba giá trị cuối bằng 0, không phải bằng chứng policy tốt hoặc hội tụ. Cả ba layout có peak mean trước 600k steps và final mean thấp hơn peak. Peak được tính hồi cứu từ training, không phải checkpoint được chọn trên validation. Giả thuyết shaping horizon quá ngắn đáng kiểm tra (Ring 600k so với 3.5M trong paper), nhưng không thể tách ảnh hưởng của budget, encoder, kiến trúc và các yếu tố khác khi chưa có đối chứng.

**Hướng xử lý đề xuất:** giữ nguyên formal results và cấu hình hai layout còn lại. Kiểm tra load/inference và evaluation độc lập với Random baseline; ưu tiên Ring, sau đó AA. Nếu chọn checkpoint trung gian, sử dụng validation tách biệt khỏi evaluation cuối. Nếu cần thử shaping horizon dài hơn, thực hiện experiment bổ sung riêng có đối chứng, không ghi đè kết quả formal. Không kết luận lỗi implementation chỉ từ reward thấp; cũng không coi training COMPLETE là performance reproduction.

## 4. Thành phần tái hiện và giới hạn

- Giữ nguyên nguyên lý self-play, CNN 3 conv/25 filters, 3 FC layers, nhiều PPO hyperparameters và cơ chế event shaping tuyến tính.
- Điều chỉnh encoder 20→26, FC width 32→64, worker/batch/minibatch, seeds 5→3, steps/run, shaping horizon và checkpoint interval.
- Chưa xác minh chính xác simulator/optimizer và từng reward weight so với code năm 2019. Upstream đã ghim không phải bằng chứng bản gốc 2019.
- Chưa hoàn thành 2 layout, chưa kiểm tra generalization/cross-play/human proxy. Không thay hyperparameters giữa formal runs chỉ dựa trên kết quả training hiện có; nếu thử bổ sung thì tách experiment.
- Chưa xác minh resume qua reset Kaggle thật; lưu ZIP đầy đủ ngoài GitHub, repo chỉ giữ checkpoint cuối.

Chi tiết: [paper_implementation_comparison.md](paper_implementation_comparison.md) và [hyperparameter_comparison.csv](hyperparameter_comparison.csv).

## 5. Điều kiện cập nhật báo cáo

Khi có kết quả từng layout: đối chiếu resolved configs với cấu hình đã chốt, xác minh 3 seeds/417 iterations/2,001,600 steps, kiểm tra checkpoint, metric integrity, runtime và lỗi; cập nhật bảng tổng hợp và learning curves. Khi đủ 15 runs, kết luận training reproduction; chỉ kết luận performance reproduction sau evaluation độc lập với metric/horizon/partner protocol phù hợp, và phân biệt SD/SEM. BC/PPO-BC cần báo cáo riêng của người phụ trách.

## 6. Kết luận preliminary

PPO Self-play đã được triển khai và hoàn thành quy trình huấn luyện trên 3/5 layouts với recipe điều chỉnh theo tài nguyên. Chất lượng policy còn hạn chế, đặc biệt Coordination Ring; chưa đạt cơ sở xác nhận performance reproduction. Hiện chưa đủ bằng chứng để kết luận tái hiện chính xác kết quả paper trên toàn bộ layouts.
