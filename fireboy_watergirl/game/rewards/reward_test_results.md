# Task 1 — Reward test results

## Execution
- Command: `python -m unittest -v test_reward`
- Dependencies: Python >= 3.10, PyYAML (`pip install pyyaml`).
- Scope: synthetic snapshots and verified-event inputs; not actual game simulation.
- Result: **24/24 passed**. No failures or errors.

## Representative checks
| Test | Expected | Actual |
|---|---|---|
| Idle / unproductive toggle (20 steps) | 0 each | 0 each |
| Progress (.5,.2) | .7 | .7 |
| Backtrack then revisit | 0,0 | 0,0 |
| New progress .5 -> .7 | .2 | .2 |
| Red gem, then repeated snapshot | 1,0 | 1,0 |
| Exit, leave, revisit | 3,0,0 | 3,0,0 |
| Exits at different times | Not done | Not done |
| Normal Good (both exits, no gem) | 36 | 36 |
| Normal Perfect (both exits, all gems) | 43 | 43 |
| Death + gems + exits same tick | -30, Retry | -30, Retry |
| Both dead | -30 | -30 |
| Retry + progress | -10 | -10 |
| Hard both exits missing gray | -10, Retry | -10, Retry |
| Hard both exits + first of 3 gems gray | 44.6667, Perfect | 44.6667, Perfect |
| First gray then second gray | 4,1 (2-gem level) | 4,1 |
| Duplicate cooperation/interaction/subgoal | 3.5 first tick, 0 next | 3.5,0 |
| Unknown milestone / single-actor cooperation | Reject | Reject |
| Duplicate tick, invalid progress, disappearing gem | Reject | Reject |
| Step after done; reset | Reject; 0 | Reject; 0 |
| Initial credit | 0 | 0 |
| Shared reward | Same for both | Same for both |

## Design adjustments (preventive, not empirical tuning)
| Rejected initial design option | Implemented adjustment | Reason |
|---|---|---|
| Reward every movement / positive distance delta | Route progress high-water mark | Avoid repeated back-and-forth gains |
| Reward every button/lever toggle | Verified outcome + fixed milestone IDs | Avoid toggle farming |
| Reward holding button every tick | Reward once after beneficiary outcome | Avoid idle farming without penalizing legitimate waiting |
| Fixed reward per gem regardless of level | Normalize by level gem count | Bound gem shaping across layouts |
| Success when one agent exits or hard lacks gray | Joint exit + grade conditions | Match source rules |
| Add death penalty to positive events | Failure overrides positive components | Prevent credit on failed transition |

No weight changes were made after the successful test run; no empirical evidence yet supports optimal weights. These are design revisions relative to naive alternatives, not claims of prior failed experiments.

## Remaining work
Game adapter, route graph, collision validation, event detectors and game rollout tests are not included because actual game code/layouts were not provided. Synthetic tests verify reward arithmetic and bookkeeping, not physical or causal correctness. Evaluate milestone budgets, discount, exploitability and training performance on real layouts before freezing the baseline.

## Raw unittest output
```
test_backtrack_loop (test_reward.TestReward.test_backtrack_loop) ... ok
test_both_dead_once (test_reward.TestReward.test_both_dead_once) ... ok
test_cooperation_requires_two (test_reward.TestReward.test_cooperation_requires_two) ... ok
test_death_priority (test_reward.TestReward.test_death_priority) ... ok
test_duplicate_tick (test_reward.TestReward.test_duplicate_tick) ... ok
test_exit_once (test_reward.TestReward.test_exit_once) ... ok
test_gem_disappears (test_reward.TestReward.test_gem_disappears) ... ok
test_gem_once (test_reward.TestReward.test_gem_once) ... ok
test_good (test_reward.TestReward.test_good) ... ok
test_gray_once (test_reward.TestReward.test_gray_once) ... ok
test_hard_missing_gray (test_reward.TestReward.test_hard_missing_gray) ... ok
test_hard_perfect (test_reward.TestReward.test_hard_perfect) ... ok
test_idle (test_reward.TestReward.test_idle) ... ok
test_initial_credit (test_reward.TestReward.test_initial_credit) ... ok
test_interactions (test_reward.TestReward.test_interactions) ... ok
test_invalid_progress (test_reward.TestReward.test_invalid_progress) ... ok
test_not_simultaneous_exit (test_reward.TestReward.test_not_simultaneous_exit) ... ok
test_perfect (test_reward.TestReward.test_perfect) ... ok
test_progress (test_reward.TestReward.test_progress) ... ok
test_retry (test_reward.TestReward.test_retry) ... ok
test_shared (test_reward.TestReward.test_shared) ... ok
test_terminal_guard_reset (test_reward.TestReward.test_terminal_guard_reset) ... ok
test_unknown_event (test_reward.TestReward.test_unknown_event) ... ok
test_unproductive_toggle (test_reward.TestReward.test_unproductive_toggle) ... ok

----------------------------------------------------------------------
Ran 24 tests in 0.039s

OK
```
