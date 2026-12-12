# Tiến độ project — cập nhật 12/12/2026

## Task 3 Overcooked — training metrics và performance (12/12/2026)

[Task 3 outputs](../overcooked/results/task3/) tách riêng SP, PPO-BC, BC và comparison. Đã audit 6.255 training rows PPO-BC, 540 BC epochs, 264 SP milestones; tính lại 7.500 PPO formal episodes, đối chiếu mean/SD khớp, xác nhận BC summary nội tại khớp. Đã có PNG learning curves và reward/soups comparison, báo cáo mô tả 5 layouts. **Còn hai giới hạn dữ liệu:** raw SP 5M training CSV và raw BC evaluation archive chưa truy cập được; SP full-resolution curves đã có trong notebook, được tái sử dụng nguyên bản. Không sửa dữ liệu gốc, không chạy lại thí nghiệm, không kết luận ý nghĩa thống kê hay nguyên nhân (Task 4). Task 3 hoàn thành sản phẩm từ dữ liệu truy cập được, còn partial audit cho hai nguồn thiếu.

## Task 6 Overcooked — chốt đối chiếu implementation (12/12/2026)

**Hoàn thành ba sản phẩm tài liệu Task 6 với giới hạn kiểm chứng được ghi rõ.** Báo cáo chung kế thừa phần Self-play và bổ sung BC/HProxy/PPO-BC từ config, metadata, training history, provenance và checkpoint manifest. SP và PPO-BC đều có 15/15 primary runs tại 5.004M steps/seed. Xem [báo cáo đối chiếu](../overcooked/reports/reproduction/paper_implementation_comparison.md), [CSV hyperparameter](../overcooked/reports/reproduction/hyperparameter_comparison.csv), [reproduction report](../overcooked/reports/reproduction/reproduction_report.md). Các mục chưa kiểm chứng runtime (PPO-BC policy mapping/freeze; BC optimizer/split/stuck logic) không được coi là exact replication. Mục này thay thế trạng thái tài liệu Task 6 partial ở snapshot cũ; không thay đổi trạng thái evaluation hay Fireboy & Watergirl. Formal evaluation thuộc task riêng.

## Fireboy & Watergirl — chuyển giao phương pháp (11/12/2026)

Theo breakdown Task 5.1–5.3 hiện hành của người thực hiện (không ghi đè cách đánh số lịch sử bên dưới):

- **5.1 Partial:** [bảng chuyển giao và reuse matrix](../fireboy_watergirl/docs/method_transfer/overcooked_to_fwg_comparison.md). PyTorch pilot giữ nguyên lý PPO Self-play, chưa chứng minh parity với RLlib Reference. Actual PPO-BC audit hoãn đến khi bạn phụ trách train xong.
- **5.2 Partial:** [environment interface và consistency gate](../fireboy_watergirl/docs/environment_integration/environment_interface.md). Native verification đã có trong repo, Self-play smoke đã được báo cáo; BC/HProxy runtime và human-data/GUI parity chưa xác minh.
- **5.3 In progress:** smoke A–E được báo cáo ở 10,240 environment steps/run; pilot 500k, skill shaping, decay, reward selection và official freeze chưa nghiệm thu. Không coi kết quả smoke là official training. Chưa archive artifact pilot trong lần cập nhật tài liệu này.

Không thay đổi code training, reward, data, checkpoint hay trạng thái nghiệm thu Overcooked.

## Evaluation Overcooked — 11/12/2026

Smoke test PASS 7/7 điều kiện, 21/21 episodes, không có lỗi rollout. PPO-SP/BC trên Asymmetric Advantages, PPO-BC trên Coordination Ring seed 0; không so sánh giữa layout. Xem [evaluation](evaluation_protocol.md). Timing pilot, Human Data Audit, chọn HProxy, rollout verification và đủ PPO-BC checkpoint chưa hoàn thành; formal gate vẫn khóa.


## Trạng thái hiện hành — 10/12/2026

**Task 6 phần PPO Self-play: hoàn thành.** Ba sản phẩm đã đồng bộ theo thực nghiệm RLlib Reference 5M: [paper_implementation_comparison.md](../overcooked/reports/self_play/paper_implementation_comparison.md), [hyperparameter_comparison.csv](../overcooked/reports/self_play/hyperparameter_comparison.csv), [reproduction_report.md](../overcooked/reports/self_play/reproduction_report.md). 5/5 layout, 15/15 run hoàn thành 5.004M steps/seed; giữ Counter Circuit seed 2 bị learning failure. Seed 3 chỉ bổ sung, đã hoàn thành 5.004M steps với sparse reward 161.6 và diagnostic 156. Formal evaluation là giai đoạn tiếp theo. Task 6 toàn nhóm vẫn cần đối chiếu actual BC/HProxy/PPO-BC; không xác nhận thay bạn phụ trách. Các mục phía dưới là lịch sử tiến độ, không dùng trạng thái cũ để diễn giải hiện tại.


Nguồn: kế hoạch người thực hiện, báo cáo và artifact trong repository. Trạng thái hiện tại do người thực hiện xác nhận: **Giai đoạn 2, Task 3–4**. Các việc đã chạy trước không làm thay đổi thứ tự lộ trình.

| Task | Trạng thái | Bằng chứng / việc còn lại |
|---|---|---|
| 2.1 | Đã chạy môi trường | Báo cáo Overcooked environment verification; cần đối chiếu chính xác phiên bản paper |
| 2.2 | Có tài liệu kiểm tra môi trường | Xem báo cáo môi trường; chưa xác nhận đầy đủ tương ứng paper |
| 2.3 | Đang thực hiện | Rà PPO, BC, Human Model, PBT; lập bảng module và khác biệt với paper |
| 2.4 | Đang thực hiện | Dependencies smoke test đã chạy; cần xác minh đủ cho BC/Human Model/PPO-BC |
| 2.5 | Chưa xác minh | Kiểm tra dữ liệu Human-Human thực tế |
| 2.6 | Đã kiểm tra cơ bản | Báo cáo môi trường; reward dương chưa xác minh trong episode ngẫu nhiên |
| 2.7 | Đã chạy thử | Kaggle GPU T4, báo cáo tài nguyên và package versions |
| 2.8 | PASS kỹ thuật | 2 iteration, 1600 timestep, 39.591 giây; hai checkpoint; chưa kiểm thử restore trong lần đóng gói này |
| 3.1–3.6 | Chưa xác minh hoàn thành | Huấn luyện chính thức chưa được chứng minh bởi smoke test |
| 4.1–4.5 | Chưa xác minh hoàn thành | Có evaluation protocol/CSV smoke test, không phải kết quả chính thức |
| 5.1 | Có tài liệu mechanics | game/mechanics/Mechanics Design.pdf |
| 5.2 | Đã thiết kế | environment_design.md |
| 5.3 | Đạt có giới hạn | Reward baseline Task 1, mode V3 tương thích |
| 5.4 | Có bộ level V3 | 10 level, 8 train / 2 test; replay 10/10 |
| 5.5 | PASS WITH LIMITATIONS | Native 67/67 test, checker 10/10, replay 10/10, smoke 30/30 |
| 5.6 | Chưa xác minh hoàn thành | Có human_logger.py, chưa có demonstration đã xác minh |
| 5.7 | Chưa triển khai chính thức | Chuyển giao sau khi xác minh phương pháp gốc |
| 6.1–6.6 | Chưa xác minh hoàn thành | Đánh giá chuyển giao sau khi có implementation và dữ liệu |

## Việc tiếp theo

Hoàn thiện 2.3–2.4: đối chiếu paper với source được pin, lập bảng PPO/BC/Human Model/PBT, kiểm tra dependency và ghi rõ compatibility patch. Smoke run sử dụng commit `739950a079cdaed5a44fcc662efc40244c205d06` theo source_info.json; chưa khẳng định đây chính là phiên bản paper. Không thay đổi phương pháp để dễ chạy. Tiếp tục 2.5–2.8 theo các điều kiện nghiệm thu còn thiếu trước khi huấn luyện chính thức.

## Hạn chế Fireboy & Watergirl cần xử lý trước training

Observation bounds vô cực; progress reward chưa có route graph; V3 không có gem xám (level 05–10 dùng v3_no_gray); retry chưa có action; cooperation detector có thể bỏ sót. Scripted replay không chứng minh hiệu suất policy RL. Giữ environment chính thức và legacy tách riêng. Không dùng reward prototype cho training mới.

## Bằng chứng

- [Overcooked environment verification](../overcooked/reports/Overcooked_Environment_Verification_Report.md)
- [Overcooked smoke test](../overcooked/reports/self_play/algorithm_smoke_test.md)
- [Fireboy & Watergirl Task 3 report](../fireboy_watergirl/docs/task3/environment_test_report.md)
- [Native summary](../fireboy_watergirl/results/task3/native_summary.json)

## Cập nhật Giai đoạn 3 — PPO Self-play

Task 1–4: cấu hình Paper-faithful, CPU 8/8 PASS, GPU smoke AA seed 0 10 iterations/48000 steps PASS, resume và shared team reward verified. Formal training và evaluation chưa hoàn thành. Ba pilot đang chạy theo thông tin người thực hiện. Xem [báo cáo hiện hành](../overcooked/reports/self_play/paper_faithful_report.md). Các dòng trạng thái trước là snapshot giai đoạn chuẩn bị; không thay đổi trạng thái PPO-BC và Fireboy & Watergirl.

## Cập nhật Self-play 09/12/2026 — RLlib Reference

Coordination Ring đã hoàn thành 3 seed ở 2.004M steps; mean training sparse reward 130.47 ± 66.32 (sample SD). Layout chia thành 3 notebook: seed 0 (2M), seeds 1–2 (2M), seeds 0–2 resume lên 5.004M (mới chuẩn bị). Cramped Room đang chạy 3 seed ở 2M theo người thực hiện; AA/FC/CC chưa bắt đầu bản RLlib Reference 5M. Mục tiêu mới là 5.004M steps mỗi seed, chưa xác nhận hoàn thành. Formal evaluation 100 episodes còn pending. Xem [báo cáo Ring](../overcooked/reports/self_play/rllib_reference_coordination_ring_report.md). Không thay đổi PPO-BC hay Fireboy & Watergirl.

## Cập nhật Self-play — Cramped Room hoàn thành 5M

Cramped Room: 3/3 seeds, 417 iterations, 5.004M environment steps/seed; mean training sparse reward 230.07 ± 6.92, diagnostic 233.33 ± 8.33 (5 games/seed), shaping factor bằng 0. Hai notebook, ba phiên chạy (2M fresh, 5M resume partial, 5M resume complete). [Báo cáo](../overcooked/reports/self_play/rllib_reference_cramped_room_report.md). Tiến độ mục tiêu 5M: 1/5 layouts, 3/15 runs hoàn thành; Ring 2M verified, AA/FC đang chạy theo người thực hiện, CC chưa có kết quả xác minh. Formal evaluation 100 episodes còn pending; không thay đổi phần PPO-BC và Fireboy & Watergirl.

## Cập nhật Self-play 10/12/2026

Đã hoàn thành 5M (5.004M steps/seed) cho Cramped Room, [Coordination Ring](../overcooked/reports/self_play/rllib_reference_coordination_ring_report.md) và [Forced Coordination](../overcooked/reports/self_play/rllib_reference_forced_coordination_report.md). Ring resume đúng 3 seed từ 2M; Forced Coordination chạy bằng script ở ACLAB, notebook tổng hợp lại output từ artifact. Asymmetric Advantages và Counter Circuit còn seed 2 theo ZIP partial đã báo cáo. 3/5 layout hoàn thành, 13/15 seed theo kết quả đã báo cáo (9 seed thuộc layout hoàn thành đã lưu bằng chứng vào Git). Formal evaluation 100 episodes chưa thực hiện. Không thay đổi PPO-BC hay Fireboy & Watergirl.

## Chốt training PPO Self-play — 10/12/2026

5/5 layouts, 15/15 runs hoàn thành 417 iterations, 5.004M steps/seed, tổng 75.06M steps. 14/15 runs có task reward cao; Counter Circuit seed 2 fail học nhiệm vụ nhưng giữ nguyên trong kết quả chính. [Báo cáo tổng hợp](../overcooked/reports/self_play/reproduction_report.md), [CSV tổng hợp](../overcooked/results/self_play/rllib_reference/summary/README.md). Tái lập phương pháp Self-play có điều chỉnh tài nguyên; chưa kết luận tái lập toàn bộ paper. Formal evaluation còn pending. Seed 3 Counter Circuit là đề xuất bổ sung, chưa chạy, không thay seed chính thức. Không thay đổi PPO-BC hoặc Fireboy & Watergirl.

## Cập nhật seed bổ sung — 10/12/2026

Counter Circuit seed 3 hoàn thành 5.004M steps, sparse reward cuối 161.6, diagnostic 156. [Kết quả riêng](../overcooked/results/self_play/rllib_reference/supplementary/counter_circuit_seed_3/README.md). Tổng training chính 15 runs, bổ sung 1 run; tổng tài nguyên 80.064M steps. Seed 2 vẫn giữ nguyên; formal evaluation chưa thực hiện. Trạng thái 'chưa có kết quả seed 3' trước đây đã được cập nhật, Task 6 Self-play vẫn hoàn thành. Chưa thay đổi PPO-BC.
