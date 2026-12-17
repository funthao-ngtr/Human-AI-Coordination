# Thu thập và bàn giao Human–Human

Hai người đồng ý tham gia, chơi trên cùng máy, mỗi người điều khiển một vai và sử dụng mã riêng. Thu thập L1–L8. Giữ L9–L10 cho đánh giá. [Hướng dẫn người chơi](HUONG_DAN_NGUOI_CHOI.md) và [quản lý phiên, đồng ý tham gia và xuất dữ liệu](HUONG_DAN_QUAN_LY_DATA.md).

Kế hoạch có 15 cặp, hai lượt đổi vai, tám level, tổng cộng 240 ô cần một lần thành công mỗi ô. [Dữ liệu bàn giao](../../human-data/README.md) có 30 người, 15 cặp, 372 episode gồm 232 thành công và 140 lần chết. Không suy ra số ô phủ chính xác từ tổng số thành công. Hai cặp chỉ xuất hiện với một cách gán vai.

[Recorder](../../src/firewater/collection.py) ghi từng tick theo [schema](trajectory_schema.md). Công cụ [xuất dữ liệu](../../scripts/human_data_collection/export_dataset.py) kiểm tra checksum và tách lượt không hợp lệ. Loại practice, pilot, verification và lượt hủy khỏi tập chính. Giữ thất bại hợp lệ để mô tả hành vi chưa phối hợp hiệu quả.

Dùng [ZIP đã tiền xử lý](../../human-data/FireWater_Human_Model_Data.zip) và giữ nguyên manifest theo cặp. [Cấu hình chia tập](../../configs/human_data_collection/dataset_split_config.yaml) mô tả các tập gốc, [script tiền xử lý](../../scripts/human_data_collection/preprocess_human_data.py) kiểm tra manifest và gọi lại bộ chuyển đổi H1N. [Báo cáo dataset](../../human-data/dataset_validation_report.md) và [kết quả huấn luyện](../method_transfer/human_model_validation_report.md) phân biệt dữ liệu gốc với nhãn sau chuyển đổi.
