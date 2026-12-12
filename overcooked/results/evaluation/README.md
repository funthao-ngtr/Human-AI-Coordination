# Evaluation results

`evaluation_smoke/`: current smoke summary (7/7 conditions, 21/21 episodes). `legacy/`: historical two-iteration smoke, not research evidence. [timing_pilot/](timing_pilot/): timing pilot PASS 7/7, 70/70 episodes, and provisional human data audit PASS_TRIAL_SPLIT. [hproxy_selection/](hproxy_selection/): frozen selection manifest; same final selected HProxy hashes verified in both PPO formal manifests; all fallback. Formal results are listed separately below.


[formal_selfplay/](formal_selfplay/): primary formal PPO Self-play PASS, 45/45 cells and 4500/4500 episodes. Episode reward projection, per-seed and across-seed tables, and provenance. Supplementary seed 3, PPO-BC and BC baseline are separate.

[supplementary_counter_circuit_seed_3/](supplementary_counter_circuit_seed_3/): notebook-reported PASS for 300 episodes; independent supplementary ZIP audit pending. Four-seed sensitivity analysis is separate from primary results.

[formal_ppo_bc/](formal_ppo_bc/): primary formal PPO-BC PASS, 30/30 cells and 3000/3000 episodes. Same episode projection schema as formal Self-play, per-seed and layout summaries, combined player-order summary and verification. Same five selected HProxy hashes as Self-play.

[formal_bc/](formal_bc/): separate BC baseline summaries (1000 reported episodes); pooled means/SD/SE verified from order summaries; raw episode audit unavailable.

[Task 3 unified tables](../performance_analysis/) · [Task 4 paper comparison](../../reports/paper_comparison/) · [Task 5 final stability/conclusion](../../reports/stability_and_reproduction/).
