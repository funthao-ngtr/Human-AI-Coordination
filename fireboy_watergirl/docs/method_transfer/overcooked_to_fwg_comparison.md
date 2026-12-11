# Task 5.1 — Chuyển giao Overcooked sang Fireboy & Watergirl

Cập nhật 11/12/2026. Trạng thái: **partial — Self-play design reviewed; official implementation alignment pending**. PPO-BC actual audit hoãn theo yêu cầu chủ dự án đến khi bạn phụ trách train xong.

## Nguồn và phạm vi
- [Overcooked actual implementation audit](../../../overcooked/reports/self_play/paper_implementation_comparison.md).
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
| BC frozen partner, mixing schedule | Giữ nguyên nguyên lý PPO-BC; adapter mới | Actual implementation audit pending teammate |
| HProxy | Độc lập với BC training partner | FWG checkpoint/interface và split chưa xác minh |

## Acceptance gate
Self-play core concept mapped; exact official training implementation, hyperparameters and upstream code alignment remain open. PPO-BC audit deferred, not PASS. Before formal comparison both methods must share environment, task objective, reward schedule, evaluation protocol and compatible observations/actions. Record explicit deviations, environment-step budget and seeds. Do not use held-out human proxy or scripted test trajectories for training/tuning. No new runtime tests claimed in this document.
