# asymmetric_advantages — PPO Self-play formal results

Verified ZIP CRC, 3 seeds × 417 iterations, exact 4,800 step increments, finite metrics, no duplicate iterations, aggregate means/SD, final policy copies match original run trees and three distinct policy hashes. Config matches formal recipe (LR 0.001, shaping 600,000). No inference or independent evaluation performed.

Final sparse reward: 2.7333 ± 3.3005 (sample SD); mean over last 50 iterations: 3.0000. High between-seed variation; learning quality requires independent evaluation.

Original ZIP SHA-256: 23d12b88947a5e8fd4d349940115db199d5f738ab7ceea5e046b39e86c47a2b1. Repository retains final checkpoint copies, logs, CSVs, plots and report; keep original ZIP with all 252 checkpoint directories for resume and intermediate evaluation.
