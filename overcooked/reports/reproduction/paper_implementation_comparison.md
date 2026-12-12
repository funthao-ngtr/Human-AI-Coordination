# Task 6 — Đối chiếu implementation thực tế với paper

Ngày chốt: 12/12/2026. Phạm vi: implementation và training Overcooked, không phân tích formal evaluation, không kết luận khả năng phối hợp với người. Đây là báo cáo chung, kế thừa báo cáo Self-play ngày 10/12/2026; các báo cáo cũ được giữ làm lịch sử.

## Nguồn và phương pháp kiểm chứng
- [Carroll et al. 2019](https://arxiv.org/pdf/1910.05789), Appendix A/Table 1, B/Table 2, C/Table 3.
- [Upstream RLlib commit 739950a](https://github.com/HumanCompatibleAI/overcooked_ai/tree/739950a079cdaed5a44fcc662efc40244c205d06), đặc biệt `ppo/run_experiments.sh`, `ppo/ppo_rllib_client.py`, `imitation/behavior_cloning_tf2.py` trong src/human_aware_rl.
- Snapshot nhóm b8b0db6de6f4c27c143c029c0ce934156e07efb1; [báo cáo SP trước đây](../self_play/paper_implementation_comparison.md), [config SP](../../configs/self_play/rllib_reference/), [PPO-BC source metadata](../../results/ppo_bc/rllib_reference/summary/source_metadata/), [BC artifacts](../../data/ppo_bc/human_models/), [HProxy artifacts](../../data/human_models/).
- Phân biệt cấu hình recorded/expected với bằng chứng thực thi; không coi config template là runtime assertion. Không chạy lại training hay đánh giá.

## 6.1 Kiến trúc và thuật toán

### PPO Self-play (kế thừa audit trước)
| Component | Original paper | Actual PPO Self-play | Assessment |
|---|---|---|---|
| Task | Five cooperative Overcooked layouts | All five, old dynamics compatibility setting | Method scope retained; version differs |
| PPO learning | Self-play PPO with convolutional policy | Shared trainable PPO policy for both players, no BC partner, RLlib PPO | Same method family, different implementation |
| Observation | 20 spatial masks | Modern upstream lossless encoder | Port adaptation; do not assert identical features |
| Network | 3 convolution layers, 25 filters each; 3 dense layers, width 32 | 3 convolution layers, 25 filters each; 3 dense layers, width 64; no LSTM/D2RL | Counts retained; width follows author RLlib, not paper |
| Reward | Task reward with linearly decaying shaping | Shared sparse task score, native individual dense shaping; no phi | Schedule principle retained; exact reward aggregation differs from earlier local profile |
| Training metric | Mean episode reward (Figure 8) | Team sparse reward counted once | Compare metric semantics and environment before claiming numerical equivalence; RLlib total reward sums agent returns |
| Rollout/update | Parallel rollouts, PPO minibatch updates | RLlib sampling, GAE, minibatch PPO with layout-specific parameters | Method retained, port parameters differ |

### BC Human Model
Paper Appendix A huấn luyện imitation model riêng trên các nhóm trajectory người-người; MLP 2 lớp 64, feature 64 chiều, phân loại hành động, 85/15 validation trong từng nhóm. Upstream TF2 dùng Adam, sparse categorical cross-entropy, MLP ReLU; cấu hình mặc định LR 0.001 và validation split 0.15. Nhóm có 5 BC TRAIN seed 0, dữ liệu 2019_hh_trials_train.pickle (SHA256 5c9e67f62284b233dde900ca54f34e97e09925c1d5f5066bf8633cee6e7cd97d). HProxy TEST dùng file riêng (metadata Ring: SHA256 4ec605a7560bfeb7f59be2d9e34fbd6b4ecb1419a22de1971082018c1239d42b). Đây là bằng chứng phân tách nguồn file, không chứng minh độc lập trajectory-level.

| Thành phần | Paper | Nhóm | Phân loại |
|---|---|---|---|
| MLP | 2 × 64 | 96→64→64→6; ReLU, logits | Giữ kiến trúc ẩn, đổi featurizer |
| Input | 64 | 96 | Port |
| Objective | classification | history có loss và sparse categorical accuracy; upstream cross-entropy | Cùng họ; optimizer runtime chưa xác minh |
| Training model | chọn trong nhiều candidate | BC seed 0 cố định | Điều chỉnh |
| HProxy | model riêng | TEST model riêng, candidates 0–7/layout theo manifest | Điều chỉnh quy mô candidate |
| Validation split, Adam epsilon | 85/15; 1e-8 | chưa đọc config huấn luyện đầy đủ | Chưa xác minh |
| Stuck handling | random action khi stuck | chưa xác minh train-time behavior | Chưa xác minh |

Artifact frozen_mlp.npz, metadata.pickle, inference_reference.npz và data_info.json lưu trọng số, metadata, reference logits; [loader](../../scripts/evaluation/evaluation_human_models.py) mô tả kích thước và kiểm tra tương đương logits. Dùng loader chỉ như bằng chứng cấu trúc model, không dùng kết quả evaluation. BC và HProxy không đồng nhất. Không phân tích chất lượng/selection rollout HProxy trong Task 6.

| Layout | BC samples | Epochs thực tế | Seed |
|---|---:|---:|---:|
| cramped_room | 33576 | 100 | 0 |
| asymmetric_advantages | 33702 | 120 | 0 |
| coordination_ring | 31278 | 120 | 0 |
| forced_coordination | 21662 | 90 | 0 |
| counter_circuit_o_1order | 31270 | 110 | 0 |

Các epoch BC khớp Table 1. LR/epsilon thực tế không suy diễn từ mặc định upstream. 

### PPO-BC
Paper Appendix C dùng PPO tối ưu task reward cùng BC partner, không phải supervised loss trên PPO; chuyển dần SP sang BC trừ Forced Coordination bắt đầu cùng BC. Nhóm lưu config với cùng CNN như SP (3 conv × 25; 3 dense × 64; no LSTM/D2RL), bc_schedule và BC TRAIN weights riêng. Ring template ghi SHA BC ed4730b4501656d0f8369014ab11cd7a6fea13180b399ccbf738b30cc56a33f4 khớp metadata BC TRAIN; proxy hash là trường riêng, không phải chứng cứ proxy là training partner. [Ring config](../../results/ppo_bc/rllib_reference/summary/source_metadata/ppo_bc_ring_5m_results_seed0/config_template.json). [Checkpoint config adapter](../../scripts/evaluation/ppo_bc_eval_prepare_config.py) kiểm tra serialized schedule và shared_policy cho Ring seed 0; không phải bằng chứng độc lập cho mọi run. Provenance lưu upstream commit và patch hash, nhưng training launcher/patch đầy đủ và runtime policy mapping, policies_to_train, bất biến trọng số BC chưa kiểm tra trực tiếp. Vì vậy thiết kế PPO-BC được đối chiếu ở cấp config/artifact, không chứng nhận freeze ở mọi rollout.

| Layout | Paper BC transition (start–end) | Nhóm BC probability 0→1 |
|---|---|---|
| cramped_room | 500000–3000000 | 624000–3756000 |
| asymmetric_advantages | 1000000–7000000 | 540000–3756000 |
| coordination_ring | 2000000–6000000 | 1248000–3756000 |
| forced_coordination | no SP | 1 ngay từ đầu |
| counter_circuit_o_1order | 1000000–4000000 | 936000–3756000 |

Tất cả schedule kết thúc tại 5004000. Đây là curriculum đã cấu hình, không phải tỷ lệ partner đo thực tế. Nhóm dùng PPO coefficient theo recipe SP upstream để đồng nhất baseline, thay vì Table 3; LR constant, không giữ LR annealing factor gốc. Việc rút lịch phù hợp ngân sách chung 5M là cách giải thích thiết kế, không khẳng định tác động nhân quả.

## 6.2 Training settings
| Parameter | Paper / author reference | SP và PPO-BC nhóm |
|---|---|---|
| Framework | Baselines / RLlib TensorFlow | RLlib TensorFlow |
| Batch | 12000 | 12000 |
| Minibatch | SP 2000; BC 800–1200 theo layout | 2000 cả hai |
| SGD epochs | 8 | 8 |
| Parallel | 30 environments / 30 workers | 2 workers |
| Seed | 5 / 0,10,20,30,40 (SP recipe) | 0,1,2 |
| Budget | upstream SP 550 CR, 650 others | 417 × 12000 = 5004000 |
| Horizon | 400 | 400 |
| Rollout fragment | upstream 400 | 400 |
| Entropy | 0.1 / 0.2→0.1 | 0.2→0.1 / 300000 schedule units |
| Reward shaping | linear decay | native per-agent dense + shared sparse; no team shaping |
| Checkpoint | paper không quy định interval | SP every 5; PPO-BC Ring template every 10; others unverified |

Worker count không đồng nghĩa chính xác số env. 2 workers, 3 seeds và budget 5M giảm chi phí tính toán; thay đổi width và PPO coefficients xuất phát từ port. Các config PPO-BC expected/template của 5 layout khớp các hệ số SP dưới đây, không phải lấy SP thay thế dữ liệu thiếu.

| Layout | Paper LR (SP) | RLlib / actual LR | Gamma | Lambda | Clip | Grad clip | Initial KL | VF | Shaping horizon paper → actual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| cramped_room | 0.001 | 0.000163 | 0.964 | 0.6 | 0.132 | 0.247 | 0.197 | 0.00995 | 2500000 → 4500000 |
| asymmetric_advantages | 0.001 | 0.00021 | 0.964 | 0.5 | 0.229 | 0.256 | 0.185 | 0.022 | 2500000 → 5000000 |
| coordination_ring | 0.0006 | 0.00016 | 0.975 | 0.5 | 0.069 | 0.359 | 0.156 | 0.00933 | 3500000 → 5000000 |
| forced_coordination | 0.0008 | 0.000277 | 0.972 | 0.6 | 0.258 | 0.295 | 0.31 | 0.016 | 2500000 → 4000000 |
| counter_circuit_o_1order | 0.0008 | 0.000229 | 0.978 | 0.6 | 0.146 | 0.229 | 0.299 | 0.00992 | 2500000 → 5000000 |


PPO-BC paper LR: CR/AA/Ring 0.001, FC/CC 0.0015; VF 0.5 cho CR/AA/Ring, 0.1 cho FC/CC. Shaping horizon paper PPO-BC: 1M/6M/5M/4M/4M theo thứ tự CR/AA/Ring/FC/CC. Actual horizon tương ứng 4.5M/5M/5M/4M/5M. GAE, gamma, clip, grad clip, KL và VF theo bảng actual SP ở trên; chi tiết từng thông số trong [CSV](hyperparameter_comparison.csv).

Rollout/update: RLlib thu rollout song song, tính GAE và cập nhật PPO minibatch; 6 minibatch/epoch theo nominal batch, 8 epochs. Không khẳng định số gradient step thực tế nếu chưa đọc runtime counter. SP resume từ milestone 2.004M theo báo cáo cũ; PPO-BC checkpoint cuối có manifest và provenance; không suy diễn lịch resume chung cho mọi seed.

## 6.3 Kết luận
- SP: kiến trúc và config được đối chiếu; 15/15 primary runs hoàn thành. BC: 5/5 artifacts có metadata và epoch; HProxy artifact riêng. PPO-BC: 15/15 primary checkpoints, recorded curriculum và cấu hình được đối chiếu.
- Giữ nguyên nguyên lý PPO, imitation MLP, curriculum và 5 layout. Điều chỉnh framework, feature, hidden width, coefficients, minibatch PPO-BC, schedule, workers và seeds. Không tái hiện chính xác Baselines 2019.
- Hạn chế còn lại: training launcher/patch PPO-BC chưa đọc đầy đủ; freeze và mapping chưa kiểm chứng mọi run; BC optimizer/split và stuck handling chưa xác minh; không claim trajectory-level independence.
- Task 6 hoàn thành ở mức tài liệu đối chiếu có giới hạn; không đồng nghĩa exact replication hoặc runtime certification. Xem [reproduction report](reproduction_report.md). Formal evaluation thuộc task khác, không dùng trong kết luận này.
