# PPO-BC actual trained BC — smoke and L1 seed0 pilot

**PASS technical integration at tested scope; learning performance variable.** Current approved training source is not automatically released. Actual BC checkpoint is the original archived L1 baseline seed0 (unchanged by reselection); selected HProxy is not used for training.

- [Real BC smoke](smoke_report.json): commit cf5dfdb, 512 ticks, 256 decisions, 8 PPO updates, 256 PPO and 256 BC samples, both roles tested, checkpoint reload.
- [Integrated pilot review](pilot_review.json): source commit 2d9ca671fbec195f27752b3b975dc31f64dcf906, source SHA-256 c58be86a75ba421eb6a4df29d7ce3b18da76e01a009e35356b9d538975adf5a2; 2,000,106 ticks, 245 updates, 1,002,368 decisions, 1,423,751 PPO samples, 580,985 BC samples. Runtime 814.054 s. All scheduled partner probabilities, sample masks, finite losses/gradients and frozen checks audited for every update.
- [Status](status.json), [learning updates](ppo_updates.csv), [PPO/PPO diagnostic screens](ppo_screens.csv), [verification](verification_summary.json).

| Actual ticks | PPO/PPO success (10 episodes) | Mean raw return |
|---:|---:|---:|
| 506499 | 40% | 12.0838 |
| 1005320 | 20% | 9.3579 |
| 1503906 | 70% | 30.4333 |
| 2000106 | 30% | 13.8777 |

Across 10,202 completed training episodes: 1,162 success, 9,015 death, 25 timeout. Training pair mixture changes with schedule, so training phase success rates are not comparable final-policy evaluation. PPO/PPO screens are descriptive, not HProxy performance. Original `pilot.zip` SHA-256 de328b0749a6ac381eb1caa73332ee83335302105a67374a39d06c9c9ce68fcf; final.pt SHA-256 f5158c7ab3b20fe8084d172febb23cbe839c4766173885253bec280ac9255524. Checkpoint bytes and 34 storage arrays verified across final/latest/final milestone without unsafe deserialization; actual model reload was executed in Kaggle. No raw weights or private participant data committed.
