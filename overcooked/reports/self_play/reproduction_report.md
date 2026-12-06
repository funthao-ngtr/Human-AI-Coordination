# Báo cáo mức độ tái hiện — PPO Self-play

**Task 6.3 | Preliminary | 06/12/2026**

## 1. Mục tiêu và phạm vi

Tái hiện PPO Self-play theo Carroll et al. (2019) bằng source Overcooked-AI/RLlib được ghim, nhằm phục vụ đồ án DS201. Không phát triển thuật toán mới. Không bao gồm BC/Human Model/PPO-BC và không tuyên bố tái hiện các kết luận human-AI của paper.

## 2. Mức độ hoàn thành

| Mức | Bằng chứng | Trạng thái |
|---|---|---|
| Implementation | Shared policy, upstream CNN/PPO, event shaping, runner, log/checkpoint | Đã triển khai; có sai khác đã ghi nhận |
| Model verification | 5 PASS trong summary Task 2; Counter Circuit ID cũ cần phân biệt | Kiểm tra kiến trúc/forward, không chứng minh recipe formal trên 5 layout |
| Training pipeline | Smoke, restore trong process mới, resource pilot A | Đã kiểm tra theo báo cáo Task 3–4 |
| Formal training | Cramped Room seeds 0/1/2, mỗi run 417 iterations | 3/15 hoàn tất |
| Performance reproduction | Chưa có evaluation độc lập và đối chiếu metric với paper | Chưa xác nhận |

## 3. Kết quả thực nghiệm đã có

Nguồn: [training_results.csv](../../results/self_play/cramped_room/training_results.csv), [training_report.md](../../results/self_play/cramped_room/training_report.md), [experiment_manifest.csv](../../results/self_play/cramped_room/experiment_manifest.csv).

| Layout | Seeds hoàn tất | Steps/seed | Trạng thái |
|---|---:|---:|---|
| Cramped Room | 3/3 | 2,001,600 | COMPLETE |
| Asymmetric Advantages | 0/3 xác nhận | 2,001,600 dự kiến | Chờ dữ liệu |
| Coordination Ring | 0/3 xác nhận | 2,001,600 dự kiến | Chờ dữ liệu |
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

## 4. Thành phần tái hiện và giới hạn

- Giữ nguyên nguyên lý self-play, CNN 3 conv/25 filters, 3 FC layers, nhiều PPO hyperparameters và cơ chế event shaping tuyến tính.
- Điều chỉnh encoder 20→26, FC width 32→64, worker/batch/minibatch, seeds 5→3, steps/run, shaping horizon và checkpoint interval.
- Chưa xác minh chính xác simulator/optimizer và từng reward weight so với code năm 2019. Upstream đã ghim không phải bằng chứng bản gốc 2019.
- Chưa hoàn thành 4 layout, chưa kiểm tra generalization/cross-play/human proxy. Không thay hyperparameters giữa formal runs chỉ dựa trên kết quả CR; nếu thử bổ sung thì tách experiment.
- Chưa xác minh resume qua reset Kaggle thật; lưu ZIP đầy đủ ngoài GitHub, repo chỉ giữ checkpoint cuối.

Chi tiết: [paper_implementation_comparison.md](paper_implementation_comparison.md) và [hyperparameter_comparison.csv](hyperparameter_comparison.csv).

## 5. Điều kiện cập nhật báo cáo

Khi có kết quả từng layout: đối chiếu resolved configs với cấu hình đã chốt, xác minh 3 seeds/417 iterations/2,001,600 steps, kiểm tra checkpoint, metric integrity, runtime và lỗi; cập nhật bảng tổng hợp và learning curves. Khi đủ 15 runs, kết luận training reproduction; chỉ kết luận performance reproduction sau evaluation độc lập với metric/horizon/partner protocol phù hợp, và phân biệt SD/SEM. BC/PPO-BC cần báo cáo riêng của người phụ trách.

## 6. Kết luận preliminary

PPO Self-play đã được triển khai và huấn luyện thành công trên Cramped Room với recipe điều chỉnh theo tài nguyên. Hiện chưa đủ bằng chứng để kết luận tái hiện chính xác kết quả paper trên toàn bộ layouts.
