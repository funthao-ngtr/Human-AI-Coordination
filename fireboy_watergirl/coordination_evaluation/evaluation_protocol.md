# Quy trình đánh giá phối hợp trong Fireboy and Watergirl

**Phiên bản 1.0 · Cập nhật tên thư mục ngày 18/12/2026**  
Đối tượng so sánh chính là PPO Self-play (SP) và PPO-BC khi ghép với **cùng một HProxy đã cố định cho từng level**. Đại lượng chính là chênh lệch tỷ lệ hoàn thành, tính bằng điểm phần trăm (đpt), theo chiều PPO-BC trừ SP. Báo cáo riêng từng vai, từng level và trung bình đều các level. Chỉ gọi đây là kết quả phối hợp với mô hình mô phỏng người chơi.

## 1. Mục tiêu và câu hỏi nghiên cứu

| Mã | Câu hỏi | Đối chứng và kết quả cần đọc |
|---|---|---|
| RQ1 | Sau cùng ngân sách, mỗi phương pháp giải được nhiệm vụ với đối tác quen thuộc ở mức nào? | SP + SP và PPO-BC + BC. Đọc tỷ lệ thành công, chết, hết giờ và thời gian trong lượt thành công. Đối tác khác nhau nên đây là hai đường cơ sở riêng. |
| RQ2 | Khi thay đối tác bằng HProxy, PPO-BC có tăng tỷ lệ hoàn thành so với SP không? | Ghép cặp theo level, seed train, vai PPO và seed rollout. So sánh hai cặp chính, công bố Δ, ba giá trị theo seed, trung bình và độ lệch chuẩn. |
| RQ3 | Kết quả thay đổi thế nào khi đổi vai hoặc đổi loại cơ chế? | Đọc chênh lệch Fireboy trừ Watergirl, đối chiếu L1–2 với L3–4, L5–7 và L8. Xem mốc qua cửa, hỗ trợ, khoảng cách thời gian đến đích và cờ thất bại. |
| RQ4 | Khi đổi từ đối tác quen sang HProxy, mỗi phương pháp mất hoặc tăng bao nhiêu hiệu suất? | Tính SR(SP + HProxy) trừ SR(SP + SP) và SR(PPO-BC + HProxy) trừ SR(PPO-BC + BC), theo cùng level và seed. Đọc thêm HProxy + HProxy để phát hiện hiệu ứng sàn. |
| RQ5 | Chiều lợi ích của huấn luyện với BC quan sát ở Overcooked có lặp lại trong FWG không? | So sánh dấu và mức nhất quán của chênh lệch trong từng game, số layout/level có lợi, bất lợi, hòa và độ nhạy theo vai. |

SP học với bản sao policy. PPO-BC học với BC đóng băng theo lịch pha trộn. HProxy là đối tác đánh giá độc lập về mục đích và tập người chơi. BC và HProxy đều là mô hình học từ dữ liệu. Cần thí nghiệm riêng với người thật để kết luận về trải nghiệm, khả năng tin cậy hay mức độ phối hợp thực tế.

RQ3 đo độ nhạy khi đổi vai và cơ chế trong điều kiện đã huấn luyện. Mỗi level có policy riêng, không có cập nhật online. Không suy ra khả năng một policy tự thích nghi với level lạ. RQ5 xét việc chuyển phương pháp. Không chuyển trực tiếp trọng số Overcooked sang FWG. Trong Overcooked dùng điểm đội hoặc số súp theo protocol 400 bước của dự án. FWG dùng thành công đồng thời trong 3.600 tick. Không cộng, chia hay chuẩn hóa chung hai thang điểm.

## 2. Môi trường và phạm vi

Bám [source f49d816](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/f49d8165b5a573ac2238a05c74a251b62abaa8f2/fireboy_watergirl) được ghim trong hai notebook L1 seed 0. Đối chiếu [cấu hình H1N](../configs/method_transfer/h1n_locked.json), [cấu hình formal](../configs/formal_training/common.json), [TransferEnv](../environment/transfer_env.py), [ma trận level](../game/levels/level_difficulty_matrix.csv) và [quy tắc chia level](../game/levels/level_usage_config.yaml).

| Level và độ khó | Phụ thuộc¹ | Chướng ngại và hành vi cần kiểm tra | Seed HProxy |
|---|---:|---|---:|
| L1 Basic Navigation · Easy | 0 | Vượt hồ nước và dung nham đúng thuộc tính. Mốc nền cho điều hướng và nhảy. | 0 |
| L2 Independent Routes · Easy | 0 | Xuất phát đối diện, ba bậc và ba loại hồ gồm acid. Hai vai theo đường riêng. | 2 |
| L3 Mirror Chambers · Normal | 2 | Hai cần gạt mở chéo hai cửa. Kiểm tra mỗi bên có mở đường cho đối tác. | 3 |
| L4 Reservoir Split · Normal | 2 | Nước và dung nham. Cửa AND đòi hỏi cả hai cần gạt đúng màu cùng bật. | 0 |
| L5 Reference Temple I – Relay · Hard | 3 | Hai nút hai bên cửa. Một người giữ, người kia qua cửa rồi đổi nhiệm vụ. | 3 |
| L6 Loopback Temple · Hard | 3 | Sáu bậc, ba loại hồ, đổi lượt ở cửa giữa và bật cần gạt tầng trên. | 4 |
| L7 Central Lift · Hard | 3 | Hai hồ, thang nâng, công tắc hai độ cao và hai nút mở cửa cuối. | 3 |
| L8 Team Synchronization · Hard | 4 | Hai cần gạt cá nhân, cửa AND và cần gạt chung đòi hỏi hai người cùng tác động đúng hướng. | 4 |

¹ Điểm phối hợp từ ma trận thiết kế, không phải tỷ lệ thành công dự đoán. L1, L3, L5, L8 là bốn ví dụ đại diện để trình bày. Giữ đủ tám level khi báo cáo toàn bộ, kể cả level có kết quả thấp. Đợt train đầu chỉ có kế hoạch L1 seed 0. Đợt đó chưa đại diện cho tám level hay ba seed.

**Giữ riêng L9 Color Network và L10 Supreme Cross Temple.** L9 kết hợp hai cần gạt và đổi lượt theo hướng ngược. L10 kết hợp cửa AND, thang nâng và đổi lượt nhiều tầng. TransferEnv hiện chỉ cho L1–8 và model người cũng gắn với level. Chưa dùng L9–10 để train, chỉnh thông số hay đánh giá trong gói này. Muốn thử tổng quát hóa cần định trước policy nguồn, đối tác, tính tương thích encoder và cách mở rộng môi trường, sau đó chạy một báo cáo riêng trên level giữ lại.

### Điều kiện chung cho mọi cặp

- Dùng đúng JSON V3, kiểm tra SHA-256 và tọa độ xuất phát trong [evaluation_levels.yaml](evaluation_levels.yaml). Reset toàn bộ trạng thái, một mạng, không dịch spawn, không khởi động từ gần đích. Cả hai xuất phát ở tick 0.
- H1N, 60 tick vật lý/giây mô phỏng. Mỗi vai nhận 664 số float32, phần tử đầu là 0 cho Fireboy và 1 cho Watergirl. Không thêm chuẩn hóa hay đưa true_state vào policy.
- Hai hành động đồng thời theo thứ tự fire, water. ID 0–5 lần lượt là đứng yên, trái, phải, nhảy, nhảy trái, nhảy phải. Giữ tối đa hai tick và dừng ngay khi kết thúc. Giới hạn 3.600 tick tương ứng 60 giây mô phỏng, tối đa 1.800 quyết định chung.
- Chết khi Fireboy chạm nước, Watergirl chạm dung nham hoặc bất kỳ ai chạm acid. Thành công khi cả hai đang ở đúng đích trong cùng tick và còn sống. Nếu hết giờ mà chưa kết thúc thì timeout. Không yêu cầu thu đủ hoa. Xem [định nghĩa chỉ số](evaluation_metrics.md).

## 3. Tổ hợp, vai và đối tác

| ID | Fireboy / Watergirl | Vai trò trong nghiên cứu | Episode mỗi level khi đủ 3 seed |
|---|---|---|---:|
| sp_hp | SP / HProxy và HProxy / SP | Chính, RQ2–5 | 600 |
| pbc_hp | PPO-BC / HProxy và HProxy / PPO-BC | Chính, RQ2–5 | 600 |
| sp_sp | SP / cùng SP | Đường cơ sở tự chơi, RQ1 và RQ4 | 300 |
| pbc_bc | PPO-BC / BC và BC / PPO-BC | Đối tác đã dùng khi huấn luyện, RQ1 và RQ4 | 600 |
| hp_hp | HProxy / cùng HProxy | Mốc tham chiếu mô hình người, RQ4 | 100 |

Trong cặp đồng nhất, một checkpoint dùng cho cả hai quan sát, lấy mẫu riêng từng vai. Không nhân đôi do đổi tên vị trí. HProxy + HProxy chỉ chạy một lần mỗi level vì không có seed PPO. SP + SP dùng cùng seed, chưa đo cross-play khác seed. Hai cặp chính cần **9.600 episode** trên tám level. Nếu bật cả năm cặp cần **17.600 episode**, gồm 176 ô, mỗi ô 100 lượt. L1 seed 0 riêng có 400 lượt chính hoặc 800 lượt đủ năm cặp.

### Khóa checkpoint

1. Hai PPO dùng MLP 64 × 64 tanh, chung trunk actor–critic, 6 hành động. Mỗi method × level × seed có một lần huấn luyện độc lập. Dùng 64 môi trường, rollout 64, minibatch 512, 4 epoch, LR 0,0003, entropy 0,01, clip 0,2, γ 0,995 và λ 0,95 mỗi tick. SP không nhận BC. Trong PPO-BC, xác suất dùng BC ở reset bằng 0 tới 15% ngân sách, tăng tuyến tính tới 1 ở 75%, sau đó giữ 1.
2. Chỉ dùng checkpoints/final.pt sau update đầu tiên đạt ít nhất 5.000.000 physics tick. Cho phép vượt mốc do kết thúc rollout. Kiểm tra status, log, số mẫu, hash source, cấu hình, đối tác và digest trọng số. Không chọn theo màn đánh giá 10 lượt mỗi 500.000 tick, điểm tự chơi hay HProxy.
3. Theo [evaluation_pairings.yaml](evaluation_pairings.yaml), BC seed 0 và HProxy đã chọn riêng cho từng level, cùng kiến trúc 64 × 64 ReLU. Dùng kho human_models_reselected.zip. Bản reselection xếp theo success, raw return, death, validation NLL rồi seed. Raw return được bổ sung sau screening. Ghi nhận đây là lựa chọn đã có trước protocol này. Không chọn lại từ kết quả PPO.
4. BC và HProxy dùng các nhóm người chơi tách biệt theo báo cáo chuyển đổi của dự án. Kiểm tra dataset, mục đích, level, seed, SHA-256 file và tensor. Chỉ BC được phép xuất hiện trong metadata đối tác train PPO-BC. HProxy cố định giữa hai phương pháp, các seed và hai vai. Không dùng HProxy điều chỉnh lịch, reward, checkpoint hay quyết định có chạy tiếp seed khác.
5. Bản BC dùng với notebook tương thích có mã file khác vì thay metadata của recipe H1N. Cả hai mã file đều được ghi rõ, cùng mã tensor. Xem [báo cáo kiểm tra](evaluation_validation_report.md). Không tắt kiểm tra interface.

## 4. Seed, lấy mẫu và báo cáo

[Danh sách seed](evaluation_seeds.yaml) quy định seed train 0, 1, 2. Mỗi ô formal dùng dãy đầy đủ 810000, 810001, …, 810099. Mỗi episode tạo mới bộ sinh số PyTorch CPU và gọi reset bằng cùng seed e. Cùng lịch seed cho mỗi level, cặp và vai. Lấy mẫu categorical từ softmax, không dùng argmax. Dùng eval(), inference_mode(), tắt gradient và so lại digest sau chạy.

Evaluator cũ của repo giữ một luồng RNG cho cả lô. Ở đây mỗi episode có luồng riêng để lượt trước kết thúc sớm không làm lệch cặp so sánh sau. Không ghép số liệu self-play có sẵn trong notebook vào bảng mới. Chạy lại tất cả cặp bằng cùng script. Seed môi trường không làm thay đổi spawn cố định. Khác biệt giữa lượt chủ yếu đến từ lấy mẫu hành động.

Tách seed kỹ thuật 930000–930002 và 940000–940001 khỏi seed formal. Dùng log train hoặc kiểm thử kỹ thuật để kiểm tra lỗi trước khi khóa thí nghiệm. Khi xem điểm cuối rồi mới đổi thiết kế, ghi rõ kết quả cũ là thăm dò và đăng ký tập đánh giá mới. Không bỏ seed học thất bại. Một seed chỉ cho mô tả, không đủ ước lượng độ lệch chuẩn giữa seed.

Báo cáo từng vai, trung bình đều hai vai trong seed, trung bình và SD mẫu giữa các seed, sau cùng trung bình đều các level. Nêu riêng số thành công làm mẫu số cho thời gian. Với ba seed, trình bày mức biến thiên và từng điểm thay vì suy rộng từ hàng nghìn lượt như các lần huấn luyện độc lập.

## 5. Chạy và kiểm tra

Chạy từ thư mục `fireboy_watergirl/` trên nhánh `fwg-transfer-cleanup`. Các module huấn luyện và môi trường phải khớp fingerprint của commit `f49d816`. Lệnh `--plan` chỉ đếm số lượt và không cần checkpoint. Đặt các file mới ngoài training/, evaluation/ và configs/ để không làm đổi mã nguồn mà notebook kiểm tra. Dùng checkout LF.

```bash
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install numpy==2.3.5 gymnasium==1.4.0 pygame==2.6.1 PyYAML==6.0.3
python coordination_evaluation/evaluate.py --profile formal --plan
```

Repo lưu [báo cáo kiểm tra](evaluation_validation_report.md) và hai bảng CSV tóm tắt. Log, trajectory và trọng số được lưu riêng. Nếu có thư mục `evidence/` từ gói kiểm thử, có thể kiểm tra ngoại tuyến bằng `python coordination_evaluation/metrics_calculator.py evidence/smoke` và phát lại bằng `python coordination_evaluation/evaluate.py --replay evidence/human_smoke`.

Để chạy lại smoke, giải nén ZIP kiểm thử tích hợp SP vào `runs/self_play_smoke/`, ZIP pilot PPO-BC vào `runs/pilot/` và ZIP mô hình người vào `runs/human_models_reselected/`. Kiểm tra không có lớp thư mục lặp. Các đường dẫn cụ thể nằm trong [schema](evaluation_schema.md).

```bash
python coordination_evaluation/evaluate.py --profile smoke --root runs --out runs/coordination_evaluation/smoke_01
python coordination_evaluation/evaluate.py --profile human_smoke --root runs --out runs/coordination_evaluation/human_01
python coordination_evaluation/evaluate.py --replay runs/coordination_evaluation/smoke_01
```

Khi có các ZIP formal, giải nén dưới runs/ hoặc trong một thư mục con riêng cho từng ZIP. Nếu chỉ đánh giá L1 seed 0, sao chép ba YAML sang một thư mục cấu hình riêng và đặt levels thành [1], train_seeds thành [0] trong formal. Thêm --config đường_dẫn_thư_mục cho từng lệnh. Có thể giữ riêng pairs bằng [sp_hp, pbc_hp] để chạy hai cặp chính. Dùng --check để xác nhận đầu vào mà không xem điểm cuối.

```bash
python coordination_evaluation/evaluate.py --profile formal --root runs --check
python coordination_evaluation/evaluate.py --profile formal --root runs --out runs/coordination_evaluation/formal_01
python coordination_evaluation/metrics_calculator.py runs/coordination_evaluation/formal_01
python coordination_evaluation/evaluate.py --replay runs/coordination_evaluation/formal_01
```

Mỗi lần chạy dùng thư mục mới. Chỉ dùng bảng khi có COMPLETE.json, kiểm tra offline thành công và đúng phạm vi đã công bố. Không tự bỏ qua checkpoint thiếu. Pipeline không tự gộp nhiều lần chạy rời. Muốn công bố macro tám level, dùng cùng cấu hình hoàn chỉnh cho toàn bộ ma trận.
