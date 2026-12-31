# Thử nghiệm huấn luyện lại HProxy

**Nhóm chưa quyết định đưa các kết quả này vào nghiên cứu chính thức.** Các bảng dưới đây phục vụ đối chiếu nội bộ và không thay thế kết quả hay checkpoint hiện hành.

- [So sánh HProxy](HProxy_Results/comparison.csv)
- [Thử nghiệm BC v3](FWG_BC_v3_Results/comparison.csv)
- [BC với 5 seed](FWG_BC_5Seeds_Results/summary.csv)

| Đánh giá | L01–L04 | L05–L08 | Tổng episode |
|---|---|---|---:|
| PPO-SP | [4.000](FWG_SP_v3_L01_L04_4000/by_level.csv) | [4.000](FWG_SP_v3_L05_L08_4000/by_level.csv) | 8.000 |
| PPO-BC | [4.800](FWG_PPOBC_v3_L01_L04_4800/by_level.csv) | [4.800](FWG_PPOBC_v3_L05_L08_4800/by_level.csv) | 9.600 |

Mỗi thư mục đánh giá có bảng theo màn, vai, seed và kết quả từng lượt trong `episodes.jsonl`. Các tệp mô tả gốc có thể tham chiếu tới dữ liệu ngoài thư mục này. Checkpoint, trajectory thô và ZIP gốc được lưu riêng.
