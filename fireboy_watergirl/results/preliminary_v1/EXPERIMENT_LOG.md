# V1 — Preliminary experiments / Nhật ký thực nghiệm
Ngày cập nhật: 13/12/2026. Tất cả là pilot PPO Self-play, không phải official SP vs PPO-BC. Tên run và artifact cũ được giữ nguyên. Environment commit: `dcf839f97217347a19d49a2a443af377f2faa492`. Seed chính 0. Không cộng evaluation vào training budget.

| Nhóm mới | Tên cũ | Runs | Environment training steps | Trạng thái |
|---|---|---:|---:|---|
| V1.1 | Smoke | 1 | 10240 | Hoàn thành |
| V1.2 | V2 A–E | 5 | 51200 | Hoàn thành |
| V1.3 | V3 A,D,F,G,H | 27 | 7622880 | Hoàn thành |
| V1.4 | V4 I–M | 6 | 2510240 | Hoàn thành training; aggregation phục hồi |
| V1.5 | G1 technical verification | 0 | 0 | PASS trong phạm vi test |
| V1.6 | G2 N1–N6 | 7 | 601024 | Hoàn thành |
| V1.7 | G3 O0–O3 | 5 | 401024 | Hoàn thành |
| V1.8 | G4 R0–R6 | 8 | 351024 | Hoàn thành |
| **Tổng** | | **59** | **11547632** | **23095264 agent steps** |

G5/G6 notebooks đã chuẩn bị nhưng không có kết quả hoàn chỉnh trong nguồn kiểm tra; không tính vào tổng. ZIP smoke trùng tên (1) không tính hai lần. G1 replay không phải training. V2 mới (research-based diagnosis) không tính vào V1. Tổng cũ 39/10194560 chỉ đến V1.4.

## V1.1 — Initial smoke
Level 1, shared actor-critic, 10240 steps. Model weights changed, checkpoint roundtrip PASS. Evaluation 10/10 timeout; success 0%. Xác nhận pipeline chạy, không chứng minh reward là nguyên nhân thất bại.

## V1.2 — Progress, timeout, gamma and GAE
Level 1; 10240/run; 20 episodes mỗi mode tại checkpoint cuối.
| Run | Gamma | Lambda | Progress budget | Timeout | Stochastic death % | Timeout % | Fire/Water progress % |
|---|---:|---:|---:|---:|---:|---:|---|
| A | .975 | .5 | 0 | 0 | 0 | 100 | .55/.41 |
| B | .995 | .95 | 0 | 0 | 5 | 95 | 12.74/9.20 |
| C | .995 | .95 | 0 | -5 | 0 | 100 | 4.31/3.10 |
| D | .995 | .95 | 2 | 0 | 90 | 10 | 24.18/24.23 |
| E | .995 | .95 | 2 | -5 | 90 | 10 | 24.18/24.23 |

Success 0% tất cả; greedy timeout 100%, gần như đứng yên. Random progress 19.66/19.21%. B thay cả gamma và lambda, không tách tác động. D vs B và E vs C cho tín hiệu progress; timeout -5 chưa cải thiện success. Không kết luận nhân quả từ một seed.

## V1.3 — Skill shaping and decay
A baseline; D progress +2 (Level 1 only), gamma .995/lambda .95; F thêm safe hazard jump +3, higher platform +1, linked lever/button +1, interaction .5→2, cooperation 2→3; G như F nhưng shaping giảm tuyến tính về 0 ở 400k; H như G cộng timeout -5. Skill reward cụ thể là adaptation của dự án, không phải reward Carroll.
- 12 smoke F/G × levels 1,2,3,5,7,8 × 10240; 5 Level 1 A/D/F/G/H × 500000; 10 coordination D/H × levels 2,3,5,7,8 × 500000. Total 27, 7622880 steps. Mỗi run độc lập.
- Level 1 final: tất cả 0 success, 0 death, 100% timeout ở cả hai mode (20 episodes/mode). Không có hazard jump được ghi nhận.
- Level 3 D final: greedy 20/20 success, stochastic 2/20; H 0%. Level 2,5,7,8 D/H final đều 0% greedy success.
- Level 8 F/G smoke: greedy 5/5 mỗi run; stochastic 0/5 mỗi run. Không coi đây là kết quả 500k.
- H được chọn để khảo sát tiếp, không chứng minh tốt nhất; Level 1 không kiểm tra được coordination. Progress chỉ hỗ trợ Level 1. Entropy gần ln(6) nhưng chưa chứng minh là nguyên nhân.

## V1.4 — Progressive death penalty
Level 1, 500k/run và smoke M 10240. I fixed -30; J fixed -.5; K ramp -.5→-30; L fixed -30 + decay; M ramp + decay. Ramp/decay giữ nguyên đến 100k, tuyến tính đến 400k, giữ cuối đến 500k. Progress +2, skill như F. 
| Run | Fire/Water progress %, stochastic 50k | Greedy death/timeout % cuối | Training deaths | Positive-return deaths |
|---|---|---|---:|---:|
| I | .95/1.13 | 0/100 | 25 | 0 |
| J | 26.06/28.33 | 100/0 | 162 | 126 |
| K | 26.06/28.33 | 0/100 | 131 | 94 |
| L | .95/1.13 | 0/100 | 25 | 0 |
| M | 26.06/28.33 | 0/100 | 126 | 94 |

Final stochastic: all timeout 100%; success 0% both modes, 10 episodes/mode. Thay các số 0/8/16/24/32% trong nhật ký cũ bằng số thực tế 50k. M progress giảm xuống .63/.41% ở 100k khi penalty vẫn -.5 và alpha=1. Không quy toàn bộ suy giảm cho schedule. Positive-return death là lỗ hổng objective, không chứng minh cố ý chết. Training hoàn thành, cell aggregate thiếu pandas import; log/checkpoint còn nguyên.

## V1.5 — Technical verification (G1)
Native scripted replay Level 1–8: 8/8 success; detector events khớp oracle hình học theo test: 9 hazard jumps, 19 platform landings, 10 lever activations, 6 button activations (44 total). 15 scenario/level (120). Level 1 original 45; progress +2; skill +6; training total 53 lúc alpha=1, 35 lúc alpha=0. Không chứng minh detector bao phủ mọi trajectory. Kiểm thử GAE/PPO clipping và reward arithmetic đã được báo cáo trước; không chứng minh RLlib parity.
So với Coordination Ring RLlib reference (upstream 739950a079cdaed5a44fcc662efc40244c205d06): FWG .995/.95 gamma/lambda vs .975/.5; vf .5 vs .00933; không adaptive KL vs .156; entropy .1 fixed vs .2→.1; rollout 512 env steps vs 12000 batch; MLP vs CNN. Khác biệt là audit targets, không tự động là bug. Human data parity chưa xác nhận.

## V1.6 — G2 Progress × death penalty
6 pilot ×100k + smoke 1024. Level 1; gamma .995, lambda .95, entropy .1, vf .5, no decay, timeout 0.
| Run | Progress | Death penalty | Final death % (both modes) | Timeout % | Training episodes | Training deaths | Positive-return deaths |
|---|---:|---:|---:|---:|---:|---:|---:|
| N1 | 2 | -.5 | 0 | 100 | 174 | 161 | 124 |
| N2 | 5 | -.5 | 0 | 100 | 293 | 284 | 284 |
| N3 | 10 | -.5 | 100 | 0 | 589 | 589 | 589 |
| N4 | 2 | -5 | 0 | 100 | 34 | 9 | 0 |
| N5 | 5 | -5 | 0 | 100 | 72 | 52 | 0 |
| N6 | 10 | -5 | 0 | 100 | 76 | 60 | 0 |

Success 0%; 10 episodes/mode. N3 90k greedy: progress 53.91/52.25%, 1 hazard jump per episode, death 100%; at 100k jump disappeared. Greedy at 100k runs into hazard (47 ticks, return about +1.89); stochastic progress 26.96/25.77%. Other runs below 1%. Skill occurrence is not robust skill mastery. Held jump/release mechanism is a diagnostic hypothesis.

## V1.7 — G3 Enhanced exploration (not entropy ablation)
4 pilot ×100k + smoke 1024. Progress +10, death -5. O0 control=N6; O1 novelty only; O2 dense jump milestones only; O3 both. Novelty +.1/new 32×32 cell, team budget 5. Near-hazard valid takeoff +.5, airborne midpoint +1, safe landing remains +3. Platform/lever/button/interaction/cooperation unchanged vs V4. Earlier proposed increases were NOT implemented.
| Run | Novelty | Dense | Final success/death/timeout % both modes | Training deaths | Positive-return deaths |
|---|---|---|---|---:|---:|
| O0 | no | no | 0/0/100 | 60 | 0 |
| O1 | yes | no | 0/0/100 | 59 | 59 |
| O2 | no | yes | 0/0/100 | 65 | 5 |
| O3 | yes | yes | 0/0/100 | 36 | 36 |

Final progress <1%; no successful hazard crossing recorded in final evaluation. O1/O3 can earn ~1.4 with zero progress, consistent with local exploration not task completion. N6/O0 reproduced control outcomes with same seed, not independent-seed replication.

## V1.8 — G4 PPO hyperparameter ablation (not multi-level verification)
Level 1, 7×50k + smoke 1024. Reward fixed N6/O0; final stochastic n=5 and greedy n=1.
| Run | Entropy | VF | Lambda | Stochastic death/timeout % | Fire/Water progress % |
|---|---:|---:|---:|---|---|
| R0 | .1 | .5 | .95 | 0/100 | .63/.20 |
| R1 | .01 | .5 | .95 | 0/100 | .32/.20 |
| R2 | .001 | .5 | .95 | 0/100 | .42/.20 |
| R3 | .1 | .1 | .95 | 100/0 | 27.38/26.23 |
| R4 | .1 | .01 | .95 | 100/0 | 24.95/30.64 |
| R5 | .1 | .5 | .97 | 0/100 | .85/.41 |
| R6 | .1 | .5 | .99 | 80/20 | 24.21/23.87 |

All success 0%. Lower entropy coefficient did not improve task success; lower VF and lambda .99 show exploration signal only. Small sample, short budget, single seed; no official hyperparameter choice.

## V1 conclusion / remaining problems
Observed: near-zero progress/stationary policies; positive-return deaths; greedy/stochastic discrepancy; rare crossing lost across checkpoints; incomplete task learning; expensive evaluations. Timeout alone is not proof of immobility. Hypotheses: reward sparsity, death/progress imbalance, observation representation, temporal exploration, critic/actor gradient balance, credit assignment, decay timing. G1 reduced detector/calculation concerns on known trajectories; full PPO parity, observation suitability, human collector parity, multi-seed/generalization and complex-map progress remain open. Level 3 and Level 8 provide limited coordination success; Level 5 without hazard failed too. V1 did not establish a successful Level 1 policy or freeze reward. Do not use held-out levels 9–10 for tuning.

## Evidence index
- V1.1: fwg_smoke_20261210_185507.zip (summary/evaluation/config).
- V1.2: fwg-pilot.ipynb executed output (original archive fwg_pilot_20261211_065314_528441.zip not present in current inputs).
- V1.3: fwg_pilot_20261211_104903_314100.zip.
- V1.4: fwg_penalty_v4_20261212_050555_297671.zip.
- V1.5: fwg_g1_native_20261212_152330_758910.zip.
- V1.6: fwg_v5_g2_20261212_212911_598108.zip.
- V1.7: fwg_v5_g3_20261212_212911_637008.zip.
- V1.8: fwg_v5_g4_20261212_213043_829852.zip.
These are source artifact filenames; original ZIPs/checkpoints are not embedded in this markdown. Summaries and tables are derived from available artifacts and prior episode-level analysis. V2 diagnostic is tracked separately.
