# Method-transfer analysis — canonical Task 5 index

1. [Task 5.1: Overcooked → FWG reuse matrix and source audit](overcooked_to_fwg_comparison.md).
2. [Task 5.2: Environment interface, observation/action/repeat/human compatibility](task_5_2_environment_interface.md).
3. [Task 5.3: Reward design, research provenance, final pilot evidence](task_5_3_reward_design.md).
4. [Task 5.4–5.7: Integrated PPO-SP, Human Model, PPO-BC, validation plan](tasks_5_4_to_5_7_integration.md).
5. [Four-phase pilot results](../../experiments/method_transfer/README.md) — preliminary, final seed-0 H1N results and representative seeds 1/2 replication plus source/protocol provenance.
6. [Training source, configuration, launchers](../../training/README.md).

The research foundation is Carroll et al. (2019), not an exact code/weight copy. H1N design is selected and locked; native parity and Human Dataset conversion reports PASS, and representative seed replication completed. Integrated official training remains blocked pending actual trained BC/HProxy, integrated PPO pilots and source approval. Do not duplicate historical payloads or create additional reward version phases.

## Environment and reward design — evidence checklist (17/12/2026)

| Requirement | Evidence | Status |
|---|---|---|
| Role-aware observation/action, horizon, repeat and unchanged physics | [Environment interface](task_5_2_environment_interface.md), [locked recipe](../../configs/method_transfer/h1n_locked.json) | Design locked |
| Native reset/step/reward/termination, simultaneous actions, pilot-to-wrapper fidelity | [Native parity report](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/native_parity.json) | 8/8 PASS |
| Diagnostic jump, egocentric observation and action-repeat comparison, proxy/native L1 | [Platformer adaptation](../../experiments/method_transfer/02_platformer_adaptation/README.md) | Recorded |
| Human replay, cadence conversion and split preservation | [Conversion report](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/conversion_report.json) | 372 episodes, 336,306 retained labels; report PASS |
| Training/evaluation checkpoint and shared interface | [Native integration smoke](../../results/formal_training/integration_smoke/README.md) | PASS with random frozen BC fixture; actual trained BC pending |
| Reward objectives, component rationale and research provenance | [Reward design](task_5_3_reward_design.md), [references](../../experiments/method_transfer/references.md) | Recorded |
| Preliminary failures, diagnostic, cooperation shaping and final ablation | [Four-phase experiment evidence](../../experiments/method_transfer/README.md) | Recorded |
| Multi-layout native final pilot, curves and outcome metrics | [Final pilot](../../experiments/method_transfer/04_integrated_final_pilot/README.md) | All eight layouts tested; failures retained |
| Reproducibility and reward-risk audit | [Verification evidence](../../experiments/method_transfer/04_integrated_final_pilot/results/verification/README.md) | 8/8 representative runs complete; L5 weak, L8 variable; not proven free from reward hacking |
| Matched environment/reward for PPO-SP and PPO-BC | [Common config](../../configs/formal_training/common.json), [integration analysis](tasks_5_4_to_5_7_integration.md) | Shared design and smoke checked; real-BC integrated pilot and final audit pending |

**Disposition:** evidence for the environment/reward design and representative experiments is sufficient to move to Human Model training without additional reward tuning. Full end-to-end compatibility, private shard audit and final matched-method certification remain dependencies of later integration stages. No Human Model training or official training is claimed here. Original archives, private demonstrations and raw weights remain external; reviewed summaries, logs/curves and hashes are in Git.

The locked H1N JSON is the historical configuration snapshot; its embedded initial gate-status fields are not a live status tracker. Updating that file would change the hashed source artifact. Current gate statuses are recorded in [release_gate.json](../../configs/formal_training/release_gate.json), and official launch remains blocked.

**Self-play integration lock (17/12/2026):** [implementation, roles, shared configuration and evidence](self_play_implementation.md) locked at source commit dc5139c. Existing pilot/replication and historical integration smoke accepted for design lock; remaining final common verification explicitly not claimed as completed.

## Final implementation consistency and Task 5 products

[Consistency verification and checklist](implementation_consistency.md) — 48 method config pairs PASS offline; final runtime/artifact review pending. Product paths: [method transfer analysis](method_transfer_analysis.md), [environment interface](environment_interface.md), [reward design](reward_design.md), [pilot results index](../../results/pilot_results/README.md), [train_selfplay.py](../../training/train_selfplay.py), [train_bc.py](../../training/train_bc.py), [train_hproxy.py](../../training/train_hproxy.py), [train_ppo_bc.py](../../training/train_ppo_bc.py). All eight product entry points exist; availability of raw results and runtime verification remains explicitly scoped. Use [05 consistency verification](../../notebooks/formal_training/05_consistency_verification.ipynb) to audit actual outputs and smoke the updated pipeline, not launch formal training.
