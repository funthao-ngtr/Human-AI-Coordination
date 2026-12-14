# Fireboy & Watergirl — PPO Self-play pilot history

Updated 14/12/2026. All entries below are **development/pilot experiments**, not official training or official evaluation. The evaluation episodes reported here are diagnostic checkpoint checks only.

## V2 — observation/action-repeat diagnosis

- Relative hazard/goal features materially improved the proxy jump diagnostic: S1 (non-relative) achieved 0/200 greedy and 0/200 stochastic success; S4 (relative) achieved 200/200 greedy and 186/200 stochastic success after about 500k physics ticks.
- Level-1 proxy pilot L1 (repeat 4, relative features, dense progress) achieved 200/200 greedy and 193/200 stochastic success after about 2M physics ticks.
- Repeat 8 variants did not retain the same performance. These results motivated repeat 4 and relative observations; they do not establish native multi-layout performance.

## V2.1 — seed reproducibility on Level 1

- Three independently initialized seed runs, about 2M physics ticks each.
- Native evaluation: greedy 100/100 for all three seeds; stochastic 97/100, 99/100 and 99/100. Mean stochastic success was 98.33%, sample SD 1.15 percentage points.
- This verifies repeatability of the Level-1 candidate across three seeds, not generalization to other levels. Training used the proxy; native was used for checkpoint evaluation.

## V2.2 — native environment integration

- Native Level-1 training from random initialization was run for two profiles (L1 and general observation), about 2M physics ticks each.
- L1 profile: native greedy 100/100, stochastic 97/100. General profile: native greedy 100/100, stochastic 80/100.
- Adapter parity gate PASS over 22,208 compared ticks: maximum observation error 0; maximum reward error approximately 7.1e-15. The documented parity scope is Level 1 physics, termination, 18-dimensional observation, V2 reward, event counts and repeat aggregation; original legacy reward was separately preserved.
- General observation passed the documented smoke/metadata gates for the inspected levels. This is not proof of Markov sufficiency or complete level generalization.

## V2.3 — representative multi-layout screening

Five independent seed-0 native runs, each approximately 5M joint physics ticks, were completed on Levels 1, 2, 3, 5 and 7. Final checkpoint evaluation used 100 episodes per mode (greedy and stochastic).

| Level | Greedy success | Stochastic success | Stochastic death | Stochastic timeout |
|---|---:|---:|---:|---:|
| 1 | 100% | 100% | 0% | 0% |
| 2 | 100% | 97% | 3% | 0% |
| 3 | 100% | 100% | 0% | 0% |
| 5 | 0% | 0% | 0% | 100% |
| 7 | 0% | 0% | 0% | 100% |

- V2.3 process status was COMPLETE, but representative screening status was NEEDS_DIAGNOSIS; only 3/5 layouts passed the pilot screen.
- Level 5 had no recorded control activation at the evaluated checkpoint. Level 7 showed a lower-lever activation in some stochastic episodes, but no elevator/upper-floor completion and no success.
- One seed only; no training on Levels 4, 6 or 8; Levels 9–10 remained held out. Repeat-4 scripted projection is diagnostic, not proof of reachability or infeasibility.

## V2.4 — cooperation reward refinement (implementation prepared; training pending)

- Targeted layouts: Levels 5 and 7. C0 reuses the V2.3 baseline; C1 adds a one-time first-use control activation signal; C2 adds bounded high-watermark subgoal progress; C3 combines both; optional C4 tests repeat 2 on Level 7.
- Base V2.3 PPO, native physics, observation (664 dimensions), action set, success/death/timeout semantics and action repeat 4 remain unchanged except the explicit C4 repeat-2 diagnostic.
- Local tests PASS on synthetic fixtures for profile separation, no idle reward, no repeat farming, death suppression, elevator ascent bookkeeping and finite observation shape. Synthetic PPO smoke exercised repeat 2/4, logging, evaluation, ranking, CSV and ZIP generation.
- **Not yet run:** native reward replay gate, native physics verification for the new shaping code, full PPO training, 100-episode final checkpoint evaluation, and Level 1–3 regression. The local smoke log is plumbing evidence only; its 256-tick runs are not learnability results.
- No reward configuration is frozen. The high-watermark shaping is explicitly not standard potential-based reward shaping and may change the optimal policy.

## Current boundary

Completed evidence supports implementation development and pilot learnability diagnosis under Task 5. It does **not** include the Fireboy & Watergirl official evaluation protocol, official training, official evaluation, BC/HProxy training, PPO-BC training, held-out-level performance claims or a formal comparison between Self-play and PPO-BC.
