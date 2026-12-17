# Task 5.2 — Điều chỉnh giao diện môi trường và cấu hình huấn luyện

**Trạng thái 17/12/2026: native wrapper parity PASS 8/8, human replay conversion report PASS 372/372; baseline BC/HProxy 30 epoch đã huấn luyện và diagnostic đã chạy; event-aware candidate mới chưa nghiệm thu.** [Bằng chứng xác minh](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/README.md). Không thay thế module thu thập Human Data cũ. [Config khóa](../../configs/method_transfer/h1n_locked.json) · [Audit source](interface_source_audit.json) · [Audit cadence Human Data](human_cadence_audit.json).

## Interface chung

| Thành phần | Quyết định |
|---|---|
| Scope | L1–L8; mỗi layout huấn luyện policy riêng; không L9/L10 |
| Engine | Native Gymnasium FireWaterEnv, cùng physics/geometry commit dcf839f97217347a19d49a2a443af377f2faa492; engine gốc không sửa |
| Entry point | environment.transfer_env.TransferEnv(level_id) |
| Observation | Dict fire/water, float32[664] mỗi role; policy chung nhận role 0/1 ở feature 0; không normalization bổ sung |
| Action | MultiDiscrete([6,6]), fire trước water; IDLE, LEFT, RIGHT, JUMP, LEFT_JUMP, RIGHT_JUMP (0–5) |
| Decision frequency | Hai action đồng thời giữ tối đa 2 physics ticks; stop ngay khi success/death/timeout |
| Horizon | 3.600 physics ticks cho mọi layout (tối đa 1.800 quyết định nếu mọi block đủ 2 tick); script repeat-1 giải được L1–L8 trong 197–2.449 ticks; không bảo đảm tất cả layout giải được ở repeat 2 |
| Reward | Shared H1N; agent samples có cùng team reward, report team return một lần; info có raw_reward, raw reward_components, duration, discount, trace_discount |
| Termination | Cả hai vào đúng exit trong cùng trạng thái và không death, hoặc bất kỳ hazard death; timeout là truncated khi chưa terminal. Reset trước step/episode mới |
| GAE | Bootstrap (gamma^duration V(next)) chỉ khi không terminated; timeout bootstrap final observation; dừng recursion qua reset, với ((gamma lambda)^duration) |
| Policy | MLP actor-critic 64×64 tanh (PPO); 6 categorical actions/role. BC và HProxy dùng cùng 664 input/6 output; mô hình/weights huấn luyện riêng |
| Train/eval | Dùng chính TransferEnv, full spawn, stochastic policy chính; greedy diagnostic. Không dùng diagnostic proxy để báo cáo official |

Ví dụ (chạy trong thư mục fireboy_watergirl):

```python
from environment.transfer_env import TransferEnv
env = TransferEnv(level_id=1)
obs, info = env.reset(seed=0)
obs, reward, terminated, truncated, info = env.step([5, 0])
# obs['fire'], obs['water']: (664,)
# reward: discounted macro reward; info['raw_reward'] for team logging
env.close()
```

## Observation: lý do và feature schema

Từ 1952-d global encoder Task 3 chuyển sang egocentric representation vì raw absolute coordinates không cung cấp trực tiếp khoảng cách đến mép hazard, chân nhân vật và mục tiêu. Diagnostic ở phase 2 giữ repeat 4: S1 0/200 so với S4 186/200 stochastic; native L1 proxy parity đã kiểm tra 22.208 ticks; general 664-d native training đạt 80% stochastic/100% greedy ở 2M ticks. Không suy diễn absolute observation không bao giờ học được hoặc encoder mới Markov đầy đủ. [Phase 2](../../experiments/method_transfer/02_platformer_adaptation/README.md), [nguồn](../../experiments/method_transfer/references.md).

Encoder gồm 24 scalar role/self/partner/nearest hazard/goal, kết hợp absolute và relative: vị trí, tốc độ, on-ground, jump-held, lịch sử crossing/exit, khoảng cách tương đối, goal/partner, level. Sau đó 40 object slots ×16 feature; nhóm theo platforms(8), hazards(4), buttons(4), levers(4), doors(4), elevators(4), crates(2), flowers(8), goals(2). Object slots được sắp theo khoảng cách hình học; padding zero và presence flag; geometry tương đối, owner/deadly, activation, open fraction, required players, direction, target geometry, crossing history. Không truncate overflow; raise error. 24+640=664. Role-specific features nhận biết lava/water/acid khác nhau. Không dùng privileged action planner; reward history không đầy đủ trong observation, nên không cam kết Markov sufficiency.

Action repeat thay đổi decision cadence chứ không thay đổi 60Hz physics, cũng không triển khai epsilon-greedy. Final ablation L1 H1N r2 100/100% greedy/stochastic vs H1N r4 0/76%; H1 r4 0/0%. Chọn r2 một cấu hình chung, không tuyên bố tối ưu mọi layout. 3600 horizon dùng chung để không lẫn thay đổi độ dài episode với phương pháp.

## Human Dataset và Behavioral Cloning

Human dataset gốc fw-hm-prep-v1: 372 episodes, 15 pairs, 30 participants, 345.925 joint ticks, 691.850 role samples, 1952-d/6 actions, tick-level. Audit trực tiếp archive gốc xác nhận bốn split không trùng episode/pair/person và action IDs hợp lệ. Không cắt/pad observation 1952 sang 664.

**Chuyển đổi:** replay toàn bộ joint action gốc từng tick trên native engine. So sánh *từng* legacy observation và legacy reward với archive (abs tolerance 1e-5); so khớp outcome và độ dài; đồng thời tính H1N history/encoder thật tại tick 0,2,4,... Mỗi role chỉ giữ nhãn nếu action không đổi trong block 2 tick; singleton cuối giữ nếu replay xác nhận terminal. Các episode vẫn giữ split gốc. Nhãn ổn định của một role vẫn dùng được khi partner đổi action; đây là offline single-role supervision tại state quan sát được, **không phải trajectory joint repeat-2 tương đương**. Không giả lập trajectory mới rồi dùng lại nhãn cũ. Audit mất cân bằng theo action/level; đặc biệt JUMP có thể mất nhiều hơn IDLE. Không normalize thêm, giữ role feature. Output shard riêng tư, không commit Human Dataset/participant IDs.

| Split | Episodes | Nhãn tại anchor | Nhãn ổn định | Tỷ lệ |
|---|---:|---:|---:|---:|
| BC train | 161 | 148548 | 144630 | 97.36% |
| BC val | 28 | 27696 | 26705 | 96.42% |
| HProxy train | 156 | 139594 | 135656 | 97.18% |
| HProxy val | 27 | 30266 | 29315 | 96.86% |

Các counts trên ban đầu tính từ action archive, nay được xác nhận bởi [conversion report PASS](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/conversion_report.json): 336.306/346.104 (97,17%) role labels, 0 max legacy observation error, max legacy reward error 9,537e-8. Private shards chưa được gửi để audit độc lập; loader sẽ kiểm tra trước training. Train/val giữ độc lập; HProxy không là đối tác train PPO-BC và không dùng chọn PPO checkpoint. [Converter](../../training/behavior_cloning/convert_h1n_dataset.py), [Dataset loader](../../training/behavior_cloning/h1n_dataset.py). H1NDataset chỉ chấp nhận conversion_report PASS. Train BC/HProxy mới trên dữ liệu chuyển đổi; không tái dùng checkpoint 1952-d.

## Evidence/gates

| Yêu cầu | Evidence/status |
|---|---|
| Native physics và layout giữ nguyên | Git blob parity 23 file hiện hữu; 10 pilot source files khớp ZIP nguyên byte |
| Reset, step, shared reward, simultaneous actions, termination | Pilot native chạy đủ 8 level, 16M ticks; scripted reward replay PASS 8/8, repeat-1 |
| Egocentric/action repeat/proxy–native | Phase 2 diagnostic/parity đã có; phase 4 ablation chọn 664/r2 |
| New module parity | Local NumPy-only 400 synthetic transitions, exact equality với source pilot + cadence unit check PASS |
| Train/eval wrapper equivalence | Kaggle native verification PASS 8/8: 6.162 scripted repeat-1 ticks, 39.661 repeat-2 decisions, 24 episode boundaries |
| Human source split/cadence | 372/372 action arrays audited; split disjoint PASS; original dataset report legacy replay parity 372/372 |
| Human conversion + BC/HProxy rollout | Native replay conversion report PASS; 30-epoch baseline and [diagnostics](../../results/human_models/diagnostics/README.md) complete; event-aware candidate pending |
| PPO-BC integration | [Native fixture integration smoke PASS](../../results/formal_training/integration_smoke/README.md); real trained BC integration pending |

### Chạy gate
Từ root fireboy_watergirl, cài gymnasium, pygame, PyYAML, numpy, torch rồi:

```bash
python tests/test_h1n_offline.py
python scripts/method_transfer/verify_h1n.py --output /tmp/h1n-native-parity.json
python -m training.behavior_cloning.convert_h1n_dataset --data /path/FireWater_Human_Model_Data --output /private/h1n-data
```

Kaggle: [verification notebook](../../experiments/method_transfer/04_integrated_final_pilot/verify_and_replicate.ipynb). Native parity so sánh wrapper mới với pilot chính xác trên scripted repeat-1 và stochastic/idle repeat-2; check_env, reset/end và equality observation, state, reward. Native wrapper parity và conversion report đã PASS; baseline BC/HProxy loader, training/rollout đã có; event-aware candidate và PPO-BC thật vẫn cần nghiệm thu. Không claim full end-to-end certification.
