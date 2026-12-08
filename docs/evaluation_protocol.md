# Evaluation protocol — Overcooked (v2)
Status: implementation prepared; new checkpoint smoke, timing pilot, HProxy provenance and PPO-BC integration not yet verified. Historical smoke CSV is legacy evidence only.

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

Each layout and training seed 0, 1, 2 has these planned cells:
| Method | Partner | Order | Purpose |
|---|---|---|---|
| PPO-SP | PPO from same checkpoint | symmetric | baseline |
| PPO-SP | HProxy | PPO first | main |
| PPO-SP | HProxy | partner first | main |
| PPO-BC | HProxy | PPO first | main |
| PPO-BC | HProxy | partner first | main |

PPO-BC + training BC is optional diagnostics, not the held-out comparison. BC and HProxy are fitted on separate human trajectory subsets; HProxy must never be used in training the evaluated PPO agents. Fix one HProxy per layout across both methods and seeds, record data split/model identity and hash. Do not silently substitute BC or random agents. PBT and gold-standard PPO-HProxy are out of scope.

Self-play checkpoint resolution: under the training output root, self_play/paper_faithful/<layout>/seed_<seed>/session_state.json gives the selected checkpoint path relative to run directory; resolved_config.json gives provenance. Formal evaluation requires completed 417 iterations / 2,001,600 environment steps and the exact selected checkpoint. Paused/smoke runs are pilot evidence only. Checkpoint must contain algorithm_state.pkl, rllib_checkpoint.json, PPO policy and sibling trainer config.pkl. Legacy archived runs are not eligible. PPO-BC owner supplies equivalent checkpoint provenance; formal PPO-BC currently deliberately blocked in evaluator until schema agreed. No claim that actual checkpoint paths or held-out model artifacts already exist.

## 2. Settings
| Setting | Paper | Planned project |
|---|---|---|
| Horizon | 400 | 400 |
| Rollouts per cell | 100 | 100 pending measured pilot |
| Training seeds | 5 | 3: 0,1,2 |
| Initial RNG | independent | 20261202 + episode index (0-based), shared across conditions |
| Primary reward | team sparse | team sparse, counted once |
| Dynamics | original | old_dynamics=True |
| Policy action selection | human models deterministic with unsticking rule | pinned port stochastic RlLibAgent, explicit deviation; validate or implement original behavior before exact reproduction claim |

Smoke 3 episodes, timing pilot 10 episodes on a completed checkpoint for both partner types. Record seconds per rollout and restore overhead. Planned SP 45 cells, PPO-BC 30 cells, total 75 cells = 7500 episodes / 3,000,000 environment steps. Three seeds reflect training resource limit; if rollouts must be reduced, approve and document before formal batch, identically for comparable conditions. Formal gate remains false pending timing and verified inventory. Do not confuse training internal evaluation (5 games) with final evaluation.

## 3. Metrics and aggregation
Episode team return R_e = sum over t of sparse environment reward r_t. Validate against terminal ep_sparse_r and sum(ep_rewards). Never add duplicate per-agent team rewards or training shaping. Extract terminal info from last timestep of ep_infos[0], count soup_delivery event lists across players, report episode length and shaped reward separately. For this fixed-horizon task require 400 steps and complete metrics; exceptions, truncated episodes, mismatched returns and missing metrics are invalid, not zeros.

For N valid episodes of a single seed/condition: mean m_s = sum(R_e)/N; sample SD = sqrt(sum((R_e-m_s)^2)/(N-1)); SE = SD/sqrt(N). For S independent training runs: mean M = sum(m_s)/S; sample SD = sqrt(sum((m_s-M)^2)/(S-1)); SE = SD/sqrt(S). Report SD/SE as undefined for n<2. Apply same rules to length and soup count. Keep both orders separate for paper-style reporting; if reporting an order-averaged supplementary score average within each seed first. Do not pool episodes to inflate training sample size. A cell is complete only when all requested episodes succeed; preserve failed rows and rerun into new output files. Report n_valid, n_failed and expected seed count; never silently omit incomplete seeds.

Example schema (no fabricated results): method,layout,partner,player_order,n_seeds,mean_sparse_reward,sd_across_seeds,se_across_seeds,mean_soups.

## 4. Pipeline
Use Python 3.10 / TensorFlow 2.12 / Ray 2.2 validated environment and trusted checkpoint/model artifacts only. Run evaluation separately from training. Check out evaluation-paper-faithful in a separate working directory, never change a training run's project fingerprint. Use the pinned upstream clone. Restore the selected checkpoint via isolated single-checkpoint adapter; trainer config determines model and layout. Explicitly pair policies using get_agent_from_trainer and AgentPair; separate HProxy uses modern model.keras and metadata.pickle. Record model hash, order, mode, training seed and checkpoint path. No optimizer updates. Save per-cell CSVs and stop Ray; existing outputs are rejected to avoid duplicate rows.

Example (replace paths and seed/layout with verified values):
```sh
python overcooked/scripts/evaluate.py --repo-root /kaggle/working/overcooked_ai --method ppo_self_play --partner ppo --layout asymmetric_advantages --training-seed 0 --checkpoint /path/to/checkpoint_000010 --mode smoke --episodes 3 --output /kaggle/working/evaluation_smoke_test.csv --error-output /kaggle/working/evaluation_smoke_errors.csv --summary-output /kaggle/working/evaluation_smoke_summary.csv
```
For HProxy pass --partner hproxy --hproxy-model /path/to/held_out_model --player-order ppo_first or partner_first. Do not use historical 2-iteration checkpoint as research evidence.

## 5. Acceptance
1.1 planned matrix defined, physical artifact inventory pending.
1.2 proposed settings recorded, timing pilot and formal approval pending.
1.3 metric definitions and per-cell computation implemented; across-seed aggregation requires complete cells.
1.4 new evaluator implemented; real restore/rollout smoke not yet run. Preserve historical overcooked/results/evaluation_smoke_test.csv unchanged and do not call it current evidence. Current smoke CSV must be produced by the actual evaluator.
