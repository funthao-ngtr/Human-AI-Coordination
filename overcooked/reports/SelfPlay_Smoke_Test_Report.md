# Overcooked PPO Self-Play Smoke Test Report

## 1. Tổng quan

**Mục tiêu:** kiểm tra ở quy mô nhỏ xem pipeline huấn luyện PPO
Self-play trên môi trường Overcooked có thể được khởi chạy, tương tác
với môi trường, thực hiện các iteration và lưu kết quả hay không.

**Phạm vi lần chạy:** - Thuật toán: PPO Self-play - Môi trường:
Overcooked - Layout: `cramped_room` - Số iteration yêu cầu: 2 - Số
workers: 2 - Số GPU yêu cầu: 1 - Train batch size: 800 - Minibatch size:
800

Đây là **smoke test kỹ thuật**, không phải thí nghiệm chính thức để đánh
giá chất lượng học hoặc tái lập đầy đủ kết quả của paper.

## 2. Môi trường thực thi

Smoke test được chạy trên Kaggle với thông tin tài nguyên được ghi nhận:

  Thành phần                            Thông tin
  ------------------------------------- ------------------------------
  Python trên môi trường Kaggle         3.13.16
  GPU                                   2 × NVIDIA Tesla T4
  VRAM mỗi GPU                          Khoảng 14.56 GB được báo cáo
  RAM tổng                              Khoảng 31.35 GiB
  RAM khả dụng tại thời điểm ghi nhận   Khoảng 30.10 GiB
  GPU sử dụng theo cấu hình chạy        1 GPU

Để tương thích với mã nguồn RLlib cũ của repository, quá trình chuẩn bị
sử dụng virtual environment `.venv_tf212` với các phiên bản thư viện
chính:

  Thư viện       Phiên bản
  ------------ -----------
  TensorFlow        2.12.0
  Ray RLlib          2.2.0
  NumPy             1.23.5
  Gym               0.23.1
  Gymnasium         0.26.3
  Sacred             0.8.7
  protobuf          3.20.3
  pydantic         1.10.13

Các phiên bản trên được ghi nhận trong `package_versions.json` của gói
kết quả.

## 3. Công việc đã thực hiện

### 3.1. Chuẩn bị môi trường và dependencies

-   Thiết lập môi trường chạy trên Kaggle.
-   Tạo virtual environment riêng để cô lập các dependencies phục vụ
    chạy PPO.
-   Cài đặt các phiên bản TensorFlow, Ray/RLlib, NumPy, Gym và các thư
    viện liên quan theo cấu hình tương thích đã kiểm tra.
-   Kiểm tra tài nguyên GPU và RAM trước khi chạy.
-   Xác nhận TensorFlow nhận diện được hai GPU Tesla T4 trong môi trường
    Kaggle.

### 3.2. Xử lý vấn đề tương thích giữa Ray RLlib và callback

Trong quá trình khởi chạy PPO, phát hiện khác biệt về interface callback
giữa Ray RLlib 2.2.0 và mã callback của repository:

-   Ray gọi `TrainingCallbacks.on_train_result` với tham số `algorithm`.
-   Callback gốc trong repository sử dụng tham số `trainer`.
-   Sự khác biệt này gây lỗi tương thích khi bắt đầu training.

Để smoke test có thể tiếp tục, callback được bọc/điều chỉnh ngay trong
tiến trình chạy để chấp nhận `algorithm` hoặc `trainer`, sau đó lấy
runner tương ứng. Phần xử lý vẫn gọi hai thao tác annealing có trong
callback: `anneal_reward_shaping_factor(timestep)` và
`anneal_bc_factor(timestep)` trên các environment.

**Lưu ý:** đây là compatibility patch phục vụ lần chạy thử. Cần lưu lại
và kiểm tra patch khi chuyển sang pipeline thí nghiệm chính thức; không
nên mặc định rằng đây là thay đổi nguyên bản của repository hoặc của
paper.

### 3.3. Khởi chạy PPO Self-play

Chương trình chạy smoke test gọi script `ppo_rllib_client.py` bằng
`runpy.run_path`, với cấu hình rút gọn:

``` text
Algorithm: PPO Self-play
Layout: cramped_room
Iterations: 2
Workers: 2
GPU: 1
Train batch size: 800
Minibatch size: 800
Save frequency: 1
```

Kết quả được ghi vào thư mục Ray results dưới đường dẫn:

``` text
/kaggle/working/overcooked_ppo_smoke/ray_results
```

Tên thư mục thí nghiệm do Ray tạo tự động, thường chứa thuật toán,
layout, một số hyperparameter, thời điểm chạy và mã định danh của lần
chạy.

## 4. Kết quả smoke test

Theo `summary.json` và log của lần chạy:

  Chỉ số                                               Kết quả
  ------------------------------------ -----------------------
  Trạng thái                                              PASS
  Exit code                                                  0
  Số iteration yêu cầu                                       2
  Số workers                                                 2
  Số GPU cấu hình sử dụng                                    1
  Tổng timesteps được báo cáo                            1,600
  Thời gian chạy ghi nhận                          39.591 giây
  Throughput ước tính                    40.414 timesteps/giây
  Thư mục checkpoint                                        Có
  Số mục checkpoint được summary đếm                         6

Log training cũng ghi nhận: - `average_sparse_reward`: 0.0 -
`average_total_reward`: khoảng 27.4383 - Quá trình training kết thúc với
thông báo hoàn tất sau khoảng 27 giây trong log.

Thời gian trong log và thời gian tổng hợp trong `summary.json` có thể
khác nhau do cách tính thời gian/ghi nhận ở các lớp chạy khác nhau. Khi
trích dẫn kết quả tổng thể của smoke test, sử dụng thời gian
`39.591 giây` từ `summary.json`.

**Lưu ý về checkpoint:** số lượng 6 trong summary là số mục checkpoint
được bộ tổng hợp đếm; không nên diễn giải thành sáu checkpoint mô hình
độc lập. Summary chỉ rõ các checkpoint iteration chính gồm
`checkpoint_000001` và `checkpoint_000002`.

## 5. Ý nghĩa và giới hạn của kết quả

### Những gì đã xác nhận

1.  Môi trường Kaggle và bộ dependencies đã chuẩn bị đủ để khởi chạy
    pipeline PPO Self-play trong cấu hình smoke test.
2.  Vấn đề không tương thích callback giữa Ray RLlib 2.2.0 và repository
    đã được xử lý bằng compatibility patch trong lần chạy.
3.  PPO đã thực hiện đủ 2 iteration theo cấu hình yêu cầu và tiến trình
    kết thúc với exit code 0.
4.  Pipeline đã ghi nhận metrics và tạo các checkpoint/thư mục kết quả.
5.  Log có các trường reward, bao gồm sparse reward và total reward.

### Những gì chưa thể kết luận

-   Chưa thể kết luận agent đã học được chiến lược phối hợp hiệu quả.
-   `average_sparse_reward = 0.0` trong lần chạy ngắn này không đủ để
    kết luận reward implementation bị lỗi; cần đánh giá trên nhiều
    episode và thời gian huấn luyện dài hơn.
-   `average_total_reward` có giá trị dương không tự nó chứng minh agent
    đã học tốt, vì đây là reward tổng có thể bao gồm reward shaping.
-   Chưa đánh giá hiệu năng trên nhiều random seeds.
-   Chưa thực hiện evaluation đủ số episode hoặc so sánh với kết quả
    trong paper.
-   Chưa xác nhận khả năng tái lập kết quả định lượng của paper.
-   Chưa kiểm tra đầy đủ các layout còn lại.

Do đó, kết quả PASS chỉ xác nhận **pipeline chạy được ở mức kiểm tra kỹ
thuật**, không phải xác nhận chất lượng mô hình hoặc hoàn thành
reproduction.

## 6. Artifact cần lưu trữ

Các artifact được tạo/đóng gói trong lần chạy gồm:

-   Notebook Kaggle dùng để thiết lập môi trường và chạy smoke test.
-   Script `run_ppo_smoke.py` dùng để khởi chạy.
-   `package_versions.json`: phiên bản dependencies.
-   `resource_report.json`: thông tin tài nguyên.
-   `summary.json`: trạng thái và các chỉ số tổng hợp.
-   `training.log`: log quá trình chạy.
-   Thông tin source/repository được sử dụng.
-   Ray results, progress metrics và checkpoint được tạo trong quá trình
    training.

Nên giữ nguyên cấu trúc bên trong thư mục Ray results để không làm mất
liên kết giữa log, progress file và checkpoint. Nếu cần đổi tên thư mục
thí nghiệm cho dễ quản lý, chỉ đổi tên thư mục cha sau khi đã sao lưu và
kiểm tra các đường dẫn tham chiếu.

## 7. Kết luận

Smoke test PPO Self-play trên layout `cramped_room` đã **hoàn thành
thành công về mặt kỹ thuật**: pipeline khởi chạy, thực hiện đủ hai
iteration, ghi nhận 1,600 timesteps, xuất metrics và tạo checkpoint;
tiến trình kết thúc với exit code 0.

Kết quả này là một mốc kiểm tra quan trọng trước khi triển khai thí
nghiệm lớn hơn. Tuy nhiên, do số iteration và batch size được giảm đáng
kể, smoke test không đại diện cho cấu hình huấn luyện đầy đủ trong paper
và không được dùng làm kết quả đánh giá cuối cùng.

## 8. Công việc tiếp theo đề xuất

1.  Lưu notebook, script, cấu hình, log và summary của smoke test vào
    repository.
2.  Kiểm tra lại checkpoint và progress file có thể đọc được.
3.  Chốt cấu hình training chính thức phù hợp với giới hạn GPU/time
    quota, đồng thời ghi rõ các khác biệt so với paper.
4.  Chạy thử evaluation độc lập để xác nhận cách tính sparse reward,
    shaped reward và episode metrics.
5.  Sau khi pipeline ổn định, mới chạy các thí nghiệm chính thức với số
    iteration, seeds và evaluation episodes đã xác định.

------------------------------------------------------------------------

**Trạng thái công việc:** PPO Self-play smoke test trên `cramped_room`
--- **PASS (technical smoke test only)**.

**Ngày chạy:** 27 November 2026 (the timestamp in the run summary is
2026-11-27 17:17:34 UTC).
