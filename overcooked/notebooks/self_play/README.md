# Paper-faithful training notebooks

Use the five layout notebooks here. They pin runtime-smoke-tested revision 8963b02 and call the paper_faithful profile. Default seed 0, independent run. Existing running notebooks must finish without changes; do not resume their checkpoints with a different project fingerprint. Historical notebooks are in outdated_repo.

## Current RLlib Reference workflow (2026-12-09)

Coordination Ring now uses the [three seed-labelled notebooks](rllib_reference/coordination_ring/README.md): seed 0 at 2M, seeds 1–2 at 2M, and all three seeds resumed to 5M. The paper-faithful notebooks above are earlier experimental configurations, not the current Ring workflow. Do not mix checkpoints. See the [current Ring report](../../reports/self_play/rllib_reference_coordination_ring_report.md).
