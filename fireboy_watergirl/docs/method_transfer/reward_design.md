# Task 5.3 — Thử nghiệm và hoàn thiện reward function

**Trạng thái 17/12/2026: final pilot 8/8 và representative replication 8/8 hoàn thành; giữ nguyên H1N dùng chung.** [Kết quả xác minh](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/README.md). Khả năng học đa seed có bằng chứng nhưng L5 yếu, L8 biến động; không khẳng định mọi layout ổn định. Không đồng nhất design lock với nghiệm thu full task hoặc official training.

## Mục tiêu và cấu hình khóa

Mục tiêu chính: cả hai nhân vật về exit đúng vai và sống sót. Success rate / death rate / timeout rate là chỉ số chính, không dùng tổng shaped return làm tiêu chí hoàn thành. [Config H1N](../../configs/method_transfer/h1n_locked.json), dùng **giống nhau** cho SP và PPO-BC; variant, weights, cadence, horizon, budget, task evaluation và observation không thay đổi theo phương pháp/level.

| Thành phần | Giá trị/công thức | Mục đích và chống khai thác |
|---|---|---|
| Success | +30 | Chỉ terminal success; mục tiêu chung |
| Death | 0 trực tiếp | Episode kết thúc; mất cơ hội success, có terminal potential correction. Không đồng nghĩa tổng reward death = 0 |
| Timeout | 0 trực tiếp | Truncated; bootstrap final observation; không thưởng timeout |
| Hazard crossing | +3 | Mỗi role/hazard một lần khi đáp cùng mặt sàn, phía đối nghịch; không tính nếu chết |
| Exit | +3 | Lần đầu mỗi role vào đúng exit; tối đa +6, không thay success |
| Interaction | +1 | Verified door/interaction milestone một lần/id |
| Cooperation | +2 | Verified coordination milestone một lần/id, không chỉ dựa trên nút active |
| Control activation | +0.5 | Lần đầu chuyển inactive→active cho từng control có liên kết; không lặp lại khi toggle; zero on death |
| Progress cũ | 0 | Không dùng signed x-progress chỉ thích hợp L1 |
| Subgoal progress | gamma_tick*Phi(next)-Phi(current) | State potential: 6 goal, 4 setup, 5 mechanism; zero Phi tại success/death; chưa terminal khi timeout |
| Navigation | 0.002*(D(current)-D(next)) | D tổng min Manhattan distance từ foot-center mỗi role đến own exit; signed lùi bị trừ, zero on death; giúp học di chuyển |

Tính reward per tick; macro reward là tổng discount trong block. State potential có thể âm trong raw sums do discount, không tự suy ra lỗi. H1N có navigation heuristic không discount-consistent và one-time bonuses nên **không chứng minh policy invariance**. Paper/repo cơ sở: [references và mapping](../../experiments/method_transfer/references.md). Không sao chép thuật toán epsilon-greedy/STRIPS/DAgger; công thức/weights là thiết kế thực nghiệm của nhóm.

## Quá trình thiết kế (4 phase, không tách vặt)

| Phase | Kết quả và quyết định |
|---|---|
| [01 Initial transfer](../../experiments/method_transfer/01_initial_transfer/) | 59 runs baseline; L1 chưa học vượt hazard ổn định. Chưa kết luận PPO không có khả năng học; xem lại biểu diễn và cadence |
| [02 Platformer adaptation](../../experiments/method_transfer/02_platformer_adaptation/) | Diagnostic absolute/non-relative 0/200 vs relative 186/200 stochastic tại r4; 3 seed proxy training native eval 97/99/99%, mean 98.33%, sample SD 1.15 pp; native 664-d L1 học được; L1/L2/L3 100/97/100% (5M); L5/L7 0%. Distinguish proxy-to-native tests from full native training |
| [03 Cooperation shaping](../../experiments/method_transfer/03_cooperation_shaping/) | C3 r2 L7 đạt verified lift milestone 95% nhưng full success 0%; P1 L5 seed0 4%, seed1/2 0%; H1 r2 L5 98% stochastic ở 5M, 0% greedy, L1 0%, L8 6%. Curriculum/discount alternatives vẫn L7 full spawn 0%. Không kết luận một reward riêng lẻ gây mất kỹ năng vì cấu hình khác nhau |
| [04 Integrated final pilot](../../experiments/method_transfer/04_integrated_final_pilot/) | L1 H1N r2 100% both modes ở 2M; H1N r4 76% stoch, 0% greedy; H1 r4 0%. H1 r2 historical 0/10 screen, không so sánh như 50 independent report; không coi factorial ablation đồng nhất. Chọn H1N r2 common recipe |

## Final pilot độc lập trên mỗi layout

Native, random init, seed 0, 2M ticks/layout, 64 env, rollout 64 decisions, MLP, no curriculum; 10 stochastic screen mỗi 500k, selection success/milestones/goal/death/tie checkpoint, report độc lập 50 greedy + 50 stochastic. Không dùng screen như independent report. [Summary](../../experiments/method_transfer/04_integrated_final_pilot/results/summary.csv), [learning curve](../../experiments/method_transfer/04_integrated_final_pilot/results/learning_curve.csv), [outcome audit](../../experiments/method_transfer/04_integrated_final_pilot/results/outcome_audit.csv), [native reward gate](../../experiments/method_transfer/04_integrated_final_pilot/results/native_reward_gate.json).

| L | Greedy success | Stochastic success | Stochastic death/timeout | Selected | Hành vi |
|---|---:|---:|---:|---:|---|
| 1 | 100% | 100% | 0/0% | 2M | 100 hazard crossings/50 episodes |
| 2 | 100% | 96% | 4/0% | 2M | Navigation, 48/50 success |
| 3 | 100% | 100% | 0/0% | 2M | Hai lever/hai gate 50/50 |
| 4 | 0% | 0% | 0/100% | 1.5M | Fire lever 50/50 stochastic, water lever 0, không cross/gate; 2M screen 100% death |
| 5 | 0% | 14% | 0/86% | 1M | Front plate 50/50, back 13/50, gate 9/50, success 7/50 |
| 6 | 0% | 0% | 0/100% | 2M | 8042 takeoffs/50 stochastic, no controls/cross/verified milestones |
| 7 | 0% | 0% | 2/98% | 2M | Low lever 48/50, no verified lift/top gate |
| 8 | 100% | 100% | 0/0% | 2M | Fire/water/team lever và 2 gates 50/50 |

Stochastic tổng 205/400 (51.25%); greedy 200/400 (50%). 4/8 layout đạt >=96% stochastic, 5/8 có ít nhất một success; L4/L6/L7 không thành công. 16M native ticks, source hash kiểm tra khớp, archive COMPLETE_REVIEW_REQUIRED; **không phải policy duy nhất chơi 8 layout**. H1N không vượt H1 mọi layout/budget (L5 H1 98% stochastic at 5M vs H1N 14% at 2M, không kết luận causal). H1N kết hợp bằng chứng vượt hazard L1, lever L3/L8, partial button L5.

## Failure/hacking audit

- L4 trajectory Fire bật lever nhưng Water không; gate đóng và chưa qua hazard. L5 timeout mẫu cả hai ở trước gate sau khi nhả button. L6 lặp jump mà không đến control. L7 low lever nhưng không boarding/lift milestone. Đây là quan sát trajectory, chưa xác lập nguyên nhân nhân quả.
- Native scripted replay reward gate PASS 8/8 ở repeat 1, có đủ success/exit, one-time verified milestones và discounted potential telescoping; idle 100 ticks reward <=0, không tăng reward do đứng yên; không chứng nhận solvability repeat 2.
- H1N synthetic arithmetic: signed navigation cycle raw delta 0, control repeat không trả thưởng, death suppress navigation/control. Có thể vẫn hưởng lợi từ timing discount, nhận reward sớm và kết thúc; không nói reward hacking đã loại trừ.
- Independent eval: timeout raw return âm toàn bộ; 2 death L2 stochastic có raw return dương (mean +0.715); L6 stochastic timeout mean discounted +0.018, L7 stochastic timeout +0.333. Cần theo dõi death/timeout policy, không đánh giá chỉ raw return. L8 một successful trajectory có raw return không dương vì delay.
- Potential geometric distance không phải đường đi khả thi; credit assignment khó trên chuỗi dài. Gamma .995 theo tick làm giảm mạnh success reward xa (L6 scripted 2449 ticks); giả thuyết cần kiểm chứng, không tự đổi gamma ở riêng L6/L7.
- Không sử dụng L9/10; không loại bỏ seed/layout thất bại khỏi report.

## Chốt và tái lập

Giữ **H1N common reward + 664-d + repeat 2 + horizon 3600**, không tối ưu reward riêng từng level. Khóa thiết kế này cho các bước tích hợp, giữ lại tất cả failure. 5M physics ticks/seed/method/layout, 3 seed và 100 eval episodes là budget formal đề xuất, **chưa chạy**. Cùng H1N/config cho PPO-SP và PPO-BC, chỉ khác partner policy; BC frozen, HProxy riêng, report native task success.

Proxy 3-seed ở phase 2 không thay thế H1N replication. Đã hoàn thành [replication seed1/2](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/README.md) trên L1/L3/L5/L8: stochastic mean ± sample SD 87,33±18,58; 100±0; 14±6; 81,33±30,62 điểm phần trăm (với historical seed0). L1 seed1 greedy fail; L8 seed2 stoch 46%; L5 8–20%. L4/L6/L7 vẫn fail seed0, chưa replicate; không ngoại suy. Replication xác nhận khả năng học hazard và lever trên nhiều seed, button chưa ổn định. Reward-risk audit cho thấy death L1 và một số timeout L5/L8 có discounted return dương; phải tiếp tục theo dõi outcome, không tuyên bố đã loại trừ reward hacking. Giữ nguyên H1N, hoàn thành Human Model và integrated pilot trước formal; không tune theo replication seeds. Native parity/conversion report PASS, fixture smoke PASS; actual BC và formal gate vẫn pending.
