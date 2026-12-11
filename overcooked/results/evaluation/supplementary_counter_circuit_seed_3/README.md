# Supplementary Counter Circuit seed 3

Executed notebook reports PASS for all three 100-episode cells, runner exit 0 and no notebook error output. Reported rewards: SP+SP 158.0, SP+HProxy 22.4, HProxy+SP 16.8. Reported total cell wall time 424.16 seconds. The same selected HProxy seed 5 and protocol as the primary run are used.

**Evidence status:** This is a transcription of executed notebook outputs, not an independent audit of the supplementary episode CSVs. The source output ZIP has not been supplied yet. The notebook links to `supplementary_counter_circuit_seed_3_1797006778808490491.zip`. Preserve that archive and executed notebook. Do not infer within-episode SD/SE or claim independent checksum/episode verification from the notebook alone.

`seed_summary.csv` records the three reported cell means. `sensitivity_summary.csv` combines these with primary seed means independently read from the original formal archive, retaining seed 2. Across-training-seed SE for a single seed is undefined. The four-seed exploratory analysis gives 117.90 ± 39.31 (SP+SP), 15.00 ± 4.53 (SP+HProxy), 12.00 ± 3.62 (HProxy+SP). Qualitative performance drop with HProxy remains. This is not a replacement for the primary three-seed result or a preregistered four-seed cohort.

Primary results remain unchanged in [formal_selfplay](../formal_selfplay/).
