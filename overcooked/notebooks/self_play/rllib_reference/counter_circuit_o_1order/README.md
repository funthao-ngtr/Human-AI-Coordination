# Counter Circuit — completed 5M continuation

[Executed notebook](counter_circuit_seeds_0_1_2_resume_5m.ipynb) (20 cells, submitted outputs retained). Seeds 0 and 1 already completed; seed 2 continued from iteration 110 to 417. Historical continuation requires original partial archive or supported unpacked dataset. Do not mix profiles. [Report](../../../../reports/self_play/rllib_reference_counter_circuit_o_1order_report.md).

## Supplementary seed 3 (prepared, not trained)

[counter_circuit_seed_3_5m.ipynb](counter_circuit_seed_3_5m.ipynb) runs fresh independent seed 3, with the same 417 iterations / 5.004M environment steps and RLlib Reference settings. GPU T4, Internet on, Run All; no input for fresh training. The notebook locally permits seed 3 without changing the formal seed plan, verifies resolved config equality except seed ID, and exports `selfplay_rllib_reference_5m_counter_circuit_o_1order_seed_3.zip` into a separate output location. To resume a partial seed-3 run only, attach its own archive or unpacked dataset and set `RESTORE_ZIPS = None`, `REQUIRE_RESTORE = True`. Keep all seed-3 outcomes; do not replace seed 2 or change the primary experiment. Syntax and notebook structure validated locally; GPU execution not verified.

## Supplementary result — completed

Seed 3 completed 417 iterations / 5.004M steps. The executed notebook now replaces the prepared version; sparse training reward 161.6 and five-game diagnostic 156. [Separate supplementary results](../../../../results/self_play/rllib_reference/supplementary/counter_circuit_seed_3/README.md). The previous prepared status above is historical. Formal evaluation pending. Primary seeds 0–2 unchanged.
