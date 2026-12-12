# Task 5.1 — Chuyển giao Overcooked sang Fireboy & Watergirl

Cập nhật 12/12/2026. **Hoàn thành đối chiếu thiết kế chuyển giao SP, BC và PPO-BC; runtime FWG chưa chứng nhận.**

## Nguồn và phạm vi
- [Overcooked actual implementation audit](../../../overcooked/reports/reproduction/paper_implementation_comparison.md).
- [RLlib Reference configuration](../../../overcooked/configs/self_play/rllib_reference/training_config.yaml), upstream pinned commit 739950a079cdaed5a44fcc662efc40244c205d06.
- [FWG environment design](../gymnasium_environment/environment_design.md), [environment tests](../gymnasium_environment/environment_test_report.md).
- FWG smoke/pilot sử dụng PyTorch PPO riêng để kiểm tra pipeline/reward, không phải chuyển nguyên mã RLlib/TensorFlow. Không chứng nhận tương đương số học hay official training.

## So sánh môi trường
| Thành phần | Overcooked RLlib Reference | FWG Gymnasium V3 |
|---|---|---|
| Observation | Lossless spatial encoder | Dict fire/water, float32 1952 mỗi agent, chung world và ID riêng |
| Action | 6 categorical actions/agent | 6 categorical actions/agent, joint MultiDiscrete([6,6]) |
| Policy | CNN + dense, shared PPO | MLP actor-critic shared trong pilot |
| Episode | 400 steps, giao nhiều súp | 3600 physics ticks mặc định, cùng đến đúng exit hoặc death |
| Reward | Shared sparse delivery, individual dense, decay | Shared scalar, milestones, exit/gem/success/death; progress gốc bằng 0 |
| Cooperation | Phân công nấu và giao súp | Button/lever/door/lift, vượt hazard theo nguyên tố |
| Timeout | Horizon cố định | truncated nếu chưa terminal; terminal ưu tiên |
| Training/evaluation | RLlib multi-agent | Gymnasium joint-action adapter; policy gọi riêng mỗi agent |

## Component reuse matrix
| Thành phần | Quyết định | Evidence / giới hạn |
|---|---|---|
| PPO clipped objective, GAE, advantage normalization, gradient clipping | Giữ nguyên nguyên lý | PyTorch smoke/pilot; chưa chứng minh parity RLlib |
| Shared policy, stochastic sampling | Giữ nguyên nguyên lý Self-play | Hai observation, hai action, cùng trọng số |
| Rollout, bootstrap, minibatch, checkpoint | Điều chỉnh | Joint env step, hai agent samples; cần đối chiếu GAE timeout semantics và restore đầy đủ |
| CNN encoder | Thay MLP cho vector FWG | Kiến trúc pilot, chưa freeze |
| Observation/action adapter | Xây dựng mới theo FWG | environment/observations.py, actions.py, env.py |
| Reward/termination | Điều chỉnh theo nhiệm vụ | Task 5.3 đang pilot; không bê reward nấu súp |
| Adaptive KL, entropy schedule, VF coefficient, batch size | Cần audit/đối chiếu | Không mặc định PyTorch pilot tương đương RLlib |
| BC frozen partner, mixing schedule | Giữ nguyên nguyên lý PPO-BC; adapter mới | Overcooked 15/15 runs; config và logged flags đã đối chiếu |
| HProxy | Độc lập với BC training partner | FWG checkpoint/interface và split chưa xác minh |


## Đối chiếu implementation tác giả và quyết định chuyển giao

Nguồn upstream cố định: [RLlib multi-agent](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/rllib/rllib.py) dòng 123–124, 263–271, 370–385, 734–755; [PPO config](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/ppo_rllib_client.py); [BC TF2](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/imitation/behavior_cloning_tf2.py) dòng 208,262,369–372. Actual Overcooked: [joint implementation audit](../../../overcooked/reports/reproduction/), [training audit](../../../overcooked/results/performance_analysis/ppo_bc/training_audit.csv), [final assessment](../../../overcooked/reports/stability_and_reproduction/). 6255 PPO-BC records log ppo_updated=True và bc_frozen=True; đây không phải independent weight-hash audit.

| Component | Upstream/Overcooked | FWG decision | Status |
|---|---|---|---|
| PPO actor/critic | CNN spatial encoder, categorical logits, value | vector MLP actor/critic, 6 logits và scalar value | adapt; architecture chưa freeze |
| PPO objective | clipped ratio, value, entropy, KL | giữ objective và GAE; adaptive KL cần implement hoặc công bố deviation | principle retained |
| SP | bc_schedule=0, shared PPO | cùng policy cho fire/water, lấy mẫu riêng từ hai obs | retain; exploratory only |
| BC | Adam, categorical cross entropy, 2×64 hidden, 96 features actual | 1952 input, đề xuất 2×64 ReLU, 6 logits; train lại từ HH | adapt; not trained |
| PPO-BC | chọn partner theo bc_factor mỗi reset, randomize slots; policies_to_train={ppo} | sample partner mỗi episode; giữ cố định trong episode; freeze BC; chỉ PPO samples vào update | retain principle; adapter pending |
| Roles | randomize player slots | fire/water có hazard khác nhau, không đổi identity feature; nếu train cả hai role, randomize assignment giữa episodes | adapt |
| HProxy | riêng TEST human model, không train PPO | split theo pair trên levels 1–8, không dùng held-out levels 9–10 để fit; freeze proxy riêng | design only |
| Rollout | RLlib multi-agent | joint tick, log role/action/logprob/value/reward/terminated/truncated; mask BC | adapt |
| GAE | per-agent trajectories | terminal bootstrap=0; timeout bootstrap từ final obs; stop recursion qua reset; không nối role hoặc episode | adapt |
| Policy update | minibatch PPO, 8 epochs upstream recipe | retain ratio clipping, value/entropy, grad clip; tune chỉ train levels | design |
| Checkpoint | RLlib trainer state | model, optimizer, RNG, env-step counter, schedule, config, role mode, data split/hash | adapt |
| Reward | sparse soup + dense decay | common FWG task return; shaping riêng có version và schedule giống SP/PPO-BC | new task semantics |
| Evaluation | fixed proxy, both orders | fixed role-aware proxy, report fire/water separately; success/death/timeout/time | adapt |

### Role scope
Nếu mục tiêu thực nghiệm chỉ đánh giá Fireboy, phương án gần upstream nhất là train shared PPO với cả hai role trong SP, PPO-BC có ít nhất một PPO và randomize role, sau đó cố định PPO ở Fireboy khi evaluation. Nếu nhóm quyết định chỉ PPO Fireboy được cập nhật ngay từ training, Watergirl phải có đối tác xác định (shared snapshot hoặc BC); đây là asymmetric adaptation, không gọi là identical shared-policy self-play. Không tự chốt lựa chọn này khi chưa có config được nhóm duyệt.

### Accounting and transfer limits
Một joint tick = 1 environment step; SP có tối đa 2 PPO samples/tick, mixed PPO-BC có 1 hoặc 2 tùy partner; không tính BC samples vào PPO loss. Log cả environment steps và trainable agent steps. Team reward chỉ cộng một lần khi report. Không chuyển checkpoint Overcooked vì feature/action semantics khác. Không bê nguyên hyperparameter theo layout Overcooked; giữ nguyên objective, xác định batch unit, discount theo physics ticks, entropy/KL, clip, LR, GAE, value coefficient và curriculum trước formal training. Không suy diễn parity từ PyTorch pilot.

**Chốt 5.1:** hoàn thành tài liệu và reuse decisions cho cả hai phương pháp. Runtime implementation và numerical parity là gate tiếp theo; không tuyên bố FWG PPO-BC đã chạy.
