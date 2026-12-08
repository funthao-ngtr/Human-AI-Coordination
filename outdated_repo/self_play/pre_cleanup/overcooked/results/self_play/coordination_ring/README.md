# coordination_ring — PPO Self-play formal results

Verified ZIP CRC, 3 seeds × 417 iterations, exact 4,800 step increments, finite metrics, no duplicate iterations, aggregate means/SD, final policy copies match original run trees and three distinct policy hashes. Config matches formal recipe (LR 0.0006, shaping 600,000). No inference or independent evaluation performed.

Final sparse reward: 0.0000 ± 0.0000 (sample SD); mean over last 50 iterations: 0.0720. All three final sparse rewards are zero; learning quality requires investigation.

Original ZIP SHA-256: 2cdcbdd326053e207343d3ba4919572ecb975731a77d3a0c0427ca19b1c0b43a. Repository retains final checkpoint copies, logs, CSVs, plots and report; keep original ZIP with all 252 checkpoint directories for resume and intermediate evaluation.
