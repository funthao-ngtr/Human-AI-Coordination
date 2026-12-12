# Evaluation protocol — Overcooked (v4)
Status (2026-12-12): primary formal SP 45/45 cells (4500 episodes), PPO-BC 30/30 (3000), BC reported 10/10 (1000). SP/PPO-BC raw episode audit passed; BC raw archive not independently accessible. Same selected HProxy across PPO methods. All five HProxy selections are fallback. Historical planning/gate text below describes pre-execution protocol, not current completion status. See [Task 3](../overcooked/results/performance_analysis/) and [final assessment](../overcooked/reports/stability_and_reproduction/overcooked_replication_conclusion.md).

## 1. Scope
Reference: Carroll et al. (2019), Section 5 and Figure 4, https://arxiv.org/abs/1910.05789.
Use pinned modern RLlib runtime 739950a079cdaed5a44fcc662efc40244c205d06, not the 2019 Baselines implementation. Do not claim exact replication.

| Layout | Runtime ID |
|---|---|
| Cramped Room | cramped_room |
| Asymmetric Advantages | asymmetric_advantages |
| Coordination Ring | coordination_ring |
| Forced Coordination | forced_coordination |
| Counter Circuit | counter_circuit_o_1order |

PPO cells use each layout and training seed 0, 1, 2. BC baseline uses one selected training BC model per layout, without a PPO seed:
| Method | Partner | Order | Purpose |
|---|---|---|---|
| PPO-SP | PPO from same checkpoint | symmetric | baseline |
| PPO-SP | HProxy | PPO first | main |
| PPO-SP | HProxy | partner first | main |
| PPO-BC | HProxy | PPO first | main |
| PPO-BC | HProxy | partner first | main |
| BC | HProxy | BC first | imitation baseline |
| BC | HProxy | partner first | imitation baseline |

PPO-BC + training BC is excluded from evaluation. BC and HProxy are fitted on separate human trajectory subsets; HProxy must never be used in training the evaluated PPO agents. Fix one HProxy per layout across both methods and seeds, record data split/model identity and hash. Do not silently substitute BC or random agents. PBT and gold-standard PPO-HProxy are out of scope. BC + HProxy is implemented using the author's evaluate_hp_bc model-loading convention, and requires independent BC/HProxy model provenance. The gold-standard PPO-HProxy requires separate training and remains out of scope.

Self-play checkpoint resolution: under the training output root, self_play/rllib_reference/<layout>/seed_<seed>/session_state.json gives the selected checkpoint path relative to run directory; resolved_config.json gives provenance. Formal evaluation requires completed 417 iterations / 5,004,000 environment steps and the exact selected checkpoint. For the current 5M cohort, accept the original completed run tree or the committed final checkpoint exports with checkpoint_manifest.csv, checkpoint_sha256.csv, source archive SHA-256 and the archived original experiment_manifest.csv completion record. The export validator verifies every file and the original configuration fingerprint before restore; an isolated checkpoint without this evidence remains insufficient. The inventory verifies the resolved config fingerprint, actual trainer config, native shaping and the exact state-selected checkpoint. Checkpoint must contain algorithm_state.pkl, rllib_checkpoint.json, PPO policy and sibling trainer config.pkl. Legacy archived runs are not eligible. PPO-BC owner supplies equivalent checkpoint provenance; formal PPO-BC currently deliberately blocked in evaluator until schema agreed. The provisional Ring seed-0 PPO-BC checkpoint and provisional human models have passed smoke; final inventory remains incomplete.

## 2. Settings
| Setting | Paper | Planned project |
|---|---|---|
| Horizon | 400 | 400 |
| Rollouts per cell | 100 | 100 retained after measured pilot |
| Training seeds | 5 | 3: 0,1,2 |
| Initial RNG | independent | 20261202 + episode index (0-based), shared across conditions |
| Primary reward | team sparse | team sparse, counted once |
| Dynamics | original | old_dynamics=True |
| Policy action selection | original BC includes an unsticking rule; deterministic models explicitly described for planning | pinned port stochastic RlLibAgent, explicit deviation; validate or implement original behavior before exact reproduction claim |

Smoke 3 episodes, timing pilot 10 episodes on a completed checkpoint for both partner types. Record seconds per rollout and restore overhead. Planned SP 45 cells, PPO-BC 30 cells, plus 10 fixed BC baseline cells, total 85 cells = 8500 episodes / 3,400,000 environment steps. Three seeds reflect training resource limit; if rollouts must be reduced, approve and document before formal batch, identically for comparable conditions. Timing pilot projects 2.669789 hours serial for 8500 episodes (two layouts, seed 0; setup and retries excluded). Formal gate remains false pending final selected model verification and complete checkpoint inventory. Do not confuse training internal evaluation (5 games) with final evaluation.

## 3. Metrics and aggregation
Episode team return R_e = sum over t of sparse environment reward r_t. Validate against terminal ep_sparse_r and sum(ep_rewards). Never add duplicate per-agent team rewards or training shaping. Extract terminal info from last timestep of ep_infos[0], count soup_delivery event lists across players, report episode length and shaped reward separately. For this fixed-horizon task require 400 steps and complete metrics; exceptions, truncated episodes, mismatched returns and missing metrics are invalid, not zeros.

For N valid episodes of a single seed/condition: mean m_s = sum(R_e)/N; sample SD = sqrt(sum((R_e-m_s)^2)/(N-1)); SE = SD/sqrt(N). For S independent training runs: mean M = sum(m_s)/S; sample SD = sqrt(sum((m_s-M)^2)/(S-1)); SE = SD/sqrt(S). Report SD/SE as undefined for n<2. Apply same rules to length and soup count. Keep both orders separate for paper-style reporting; if reporting an order-averaged supplementary score average within each seed first. Do not pool episodes to inflate training sample size. For the fixed selected BC model, report the episode mean and within-cell rollout SD/SE separately; across-training-seed SD/SE is undefined. Do not duplicate a BC checkpoint under three PPO seed labels. A cell is complete only when all requested episodes succeed; preserve failed rows and rerun into new output files. Report n_valid, n_failed and expected seed count; never silently omit incomplete seeds.

Example schema (no fabricated results): method,layout,partner,player_order,n_seeds,mean_sparse_reward,sd_across_seeds,se_across_seeds,mean_soups.

## 4. Pipeline
Use Python 3.10 / TensorFlow 2.12 / Ray 2.2 validated environment and trusted checkpoint/model artifacts only. Run evaluation separately from training. Check out the pinned evaluation commit from main in a separate working directory, never change a training run's project fingerprint. Use the pinned upstream clone. Restore the selected checkpoint via isolated single-checkpoint adapter; trainer config determines model and layout. Explicitly pair policies using get_agent_from_trainer and AgentPair; separate HProxy supports modern model.keras and metadata.pickle or the verified frozen_mlp.npz export with metadata.pickle, inference_reference.npz and data_info.json. Frozen policy uses float32 affine/ReLU inference and upstream RlLibAgent action sampling; validates role, layout, horizon, observation shape, weights hash and reference logits. No retraining; audit and rollout still required before formal evaluation. Record model hash, order, mode, training seed and checkpoint path. No optimizer updates. Save per-cell CSVs and stop Ray; existing outputs are rejected to avoid duplicate rows.

Example (replace paths and seed/layout with verified values):
```sh
python overcooked/scripts/evaluation/evaluate.py --repo-root /kaggle/working/overcooked_ai --method ppo_self_play --partner ppo --layout asymmetric_advantages --training-seed 0 --checkpoint /path/to/checkpoint_000417 --mode smoke --episodes 3 --output /kaggle/working/evaluation_smoke_test.csv --error-output /kaggle/working/evaluation_smoke_errors.csv --summary-output /kaggle/working/evaluation_smoke_summary.csv
```
For HProxy pass --partner hproxy --hproxy-model /path/to/held_out_model --player-order ppo_first or partner_first. Do not use historical 2M/paper_faithful checkpoints for this cohort. The 5M smoke notebook accepts the original archives or extracted run trees.

BC baseline command: use --method bc_baseline --partner hproxy --bc-model /path/to/training_bc --hproxy-model /path/to/held_out_model --player-order bc_first (or partner_first); omit PPO checkpoint and training seed. Both model files and data audit are required, and hashes must differ; hash inequality alone is not evidence of disjoint data. Set checkpoint_inventory.bc_models and hproxy_models before batch. Formal remains gated.

## 5. Acceptance
1.1 planned matrix defined, physical artifact inventory pending.
1.2 Timing pilot PASS 7/7, retain 100 rollouts/cell and 3 training seeds. See [pilot and audit evidence](../overcooked/results/evaluation/timing_pilot/README.md). Formal approval pending.
1.3 metric definitions and per-cell computation implemented; across-seed aggregation requires complete cells.
1.4 Smoke PASS on all seven conditions: SP/BC on Asymmetric Advantages seed 0 and PPO-BC on Coordination Ring seed 0. See [smoke evidence](../overcooked/results/evaluation/evaluation_smoke/summary.csv). PPO-BC isolated adapter remains scoped to Ring seed 0. Preserve historical overcooked/results/evaluation/legacy/evaluation_smoke_test.csv unchanged and do not call it current evidence. Current smoke CSV must be produced by the actual evaluator.

## 6. Human data audit and selection

The 2019 upstream TRAIN/TEST files were verified against all ten provisional seed-0 models. 63/23 trials, 151488/54794 human action samples; zero shared trial IDs or exact whole-trajectory digests, zero participant overlap within any layout, 22 shared participants globally across layouts. PASS_TRIAL_SPLIT is not a participant-disjoint or universal leakage guarantee. Final selected models must be audited again. The [selection manifest](../overcooked/results/evaluation/hproxy_selection/selection_manifest.json) records fallback selections; no candidate exceeded the corresponding BC on selection rollouts. Record this paper deviation, verify selected artifacts, and do not use PPO evaluation scores for selection.

## 7. Repository locations

- [Evaluation config](../overcooked/configs/evaluation/evaluation_config.yaml)
- [Evaluation notebooks](../overcooked/notebooks/evaluation/)
- [Evaluation scripts](../overcooked/scripts/evaluation/)
- [Evaluation results](../overcooked/results/evaluation/)

### Self-play formal entry point
The pinned `overcooked/notebooks/evaluation/formal_evaluation_selfplay.ipynb` clones the committed checkpoint exports and selected HProxy artifacts directly. No Kaggle input is required. It verifies the 15 primary runs and excludes supplementary Counter Circuit seed 3. Scoped formal approval is generated only after preflight; the global PPO-BC gate is unchanged. Original archive byte equivalence is documented by the checkpoint export manifest, and runtime restore remains to be verified.

### Supplementary Counter Circuit seed 3
Run `overcooked/notebooks/evaluation/supplementary_counter_circuit_seed_3.ipynb` for the independent 5.004M-step seed 3 only. The runner uses the same 100 rollouts per pairing, 400-step horizon, evaluation seeds, pinned runtime and exact selected HProxy as the primary cohort. All three pairings yield 300 supplementary episodes. The scoped configuration does not change the primary seed list [0,1,2] or the global formal gate. Report results separately; within-seed episode SD/SE is not across-training-seed uncertainty. Any four-seed sensitivity analysis must retain seed 2 and be explicitly labelled supplementary.

### Primary Self-play result (2026-12-11)
Completed 45/45 formal cells (4500/4500 valid episodes). See [formal Self-play evidence](../overcooked/results/evaluation/formal_selfplay/README.md). All 15 primary exports and five selected HProxy models passed runtime verification. The primary seed list is unchanged. PPO-BC and BC baseline remain pending; global formal approval is not changed.

### Final artifact status (12/12/2026)

PPO-BC and BC baseline have subsequently completed according to committed artifacts. See [PPO-BC](../overcooked/results/evaluation/formal_ppo_bc/) and [BC](../overcooked/results/evaluation/formal_bc/). The 85-cell planned matrix is reported complete; BC raw audit and final trajectory-level verification remain limitations. This documentation update does not change any runtime gate or config.
