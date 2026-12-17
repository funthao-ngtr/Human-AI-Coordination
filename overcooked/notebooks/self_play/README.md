# Self-play notebooks — RLlib Reference 5M current

**Current:** use `rllib_reference/` notebooks below. The five superseded top-level `paper_faithful` 2M launchers were removed from main; [historical source snapshot](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/3760c67ab98c422e5064a41d63f9484b4145833b/overcooked/notebooks/self_play) preserves them. They pin runtime-smoke-tested revision 8963b02 and are not the current 5M runs. Do not mix fingerprints. Older artifacts are in the [historical archive](https://github.com/funthao-ngtr/Human-AI-Coordination/tree/564c9e59b0f2c7973462f22f9550010a1154630e/outdated_repo).

## Current RLlib Reference workflow (2026-12-09)

Coordination Ring now uses the [three seed-labelled notebooks](rllib_reference/coordination_ring/README.md): seed 0 at 2M, seeds 1–2 at 2M, and all three seeds resumed to 5M. The historical paper-faithful launchers are earlier configurations, not the current Ring workflow. Do not mix checkpoints. See the [current Ring report](../../reports/self_play/rllib_reference_coordination_ring_report.md).

Cramped Room completed 5.004M steps for seeds 0, 1, 2 using [two seed-labelled notebooks across three Kaggle execution sessions](rllib_reference/cramped_room/README.md). See [Cramped Room report](../../reports/self_play/rllib_reference_cramped_room_report.md). Both the 2M and final continuation notebooks preserve the submitted outputs.

Coordination Ring 5M continuation is now complete, with the executed final notebook replacing the prepared version. Forced Coordination is complete with [lab-result notebook and provenance note](rllib_reference/forced_coordination/README.md). Both layouts retain all three seeds.

## Final RLlib Reference training status — 2026-12-10

All five layouts complete. [Asymmetric Advantages](rllib_reference/asymmetric_advantages/README.md), [Counter Circuit](rllib_reference/counter_circuit_o_1order/README.md) final executed continuation notebooks added. [Consolidated report](../../reports/self_play/reproduction_report.md). Optional seed 3 is supplementary only; completed separately as described below.

Supplementary [Counter Circuit seed 3](rllib_reference/counter_circuit_o_1order/counter_circuit_seed_3_5m.ipynb) completed training; the submitted executed notebook is retained. Full three-seed notebooks use shortened filenames; the two distinct 2M Ring notebooks retain their subset labels. Counter Circuit keeps its seed labels to distinguish the primary and supplementary runs.
