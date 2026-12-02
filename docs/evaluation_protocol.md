# Evaluation Protocol — Overcooked Human–AI Coordination

**Version:** 1.0  
**Scope:** Task 1.1–1.4  
**Status:** Protocol and evaluator implementation prepared; the smoke test passed. The full research batch is **not yet cleared to run** because the checkpoint manifest and resource timing pilot remain outstanding.

## 1. Evaluation scope (Task 1.1)

### 1.1 Methods

The evaluation covers the two methods currently retained in the project:

1. **PPO Self-play (PPO-SP):** both player slots use the trained PPO policy (`ppo` / `ppo`).
2. **PPO-BC:** the trained PPO policy is evaluated with the BC policy saved in the same trainer checkpoint (`ppo` / `bc`). Player order must be recorded because the pairing is asymmetric.

PBT is excluded from this evaluation scope. PPO + HProxy is a distinct human-proxy condition in the source repository; it is **not** silently treated as PPO-BC and is not included in the current two-method matrix.

### 1.2 Layouts

| Layout | Repository ID |
|---|---|
| Cramped Room | `cramped_room` |
| Asymmetric Advantages | `asymmetric_advantages` |
| Coordination Ring | `coordination_ring` |
| Forced Coordination | `forced_coordination` |
| Counter Circuit | `counter_circuit_o_1order` |

### 1.3 Evaluation unit and checkpoint manifest

One evaluation cell is identified by:

`(method, layout, training_seed, checkpoint, partner, player_order)`

A valid manifest must identify an existing checkpoint for every planned cell. PPO-BC checkpoints must contain both policy IDs (`ppo` and `bc`) in the same trainer. A PPO-SP checkpoint must contain `ppo`.

The current smoke-test artifact only establishes one **pipeline-test** cell:

- Method: PPO Self-play
- Layout: `cramped_room`
- Checkpoint: `checkpoint_000002`
- Pairing: `ppo` / `ppo`
- CSV seed field: `2026` (this is an artifact/run seed label; it is **not accepted as a verified training seed** until checked against the training configuration)
- Episodes: 3
- Horizon: 400

This checkpoint was trained for only two smoke-test iterations. It must not be used to support research-performance conclusions.

**Checkpoint manifest template:** maintain one row per planned evaluation cell with method, layout, verified training seed, absolute checkpoint path, partner policy, player order, and verification status. Do not run a cell whose checkpoint or required policy is missing.

## 2. Evaluation settings (Task 1.2)

| Setting | Protocol |
|---|---|
| Episode horizon | 400 environment timesteps |
| Paper reference rollouts | 100 episodes per checkpoint |
| Paper reference training runs | 5 independent training seeds |
| Resource-adjusted settings | Do not reduce until a timing pilot has been run on a trained research checkpoint and total runtime has been estimated |
| Evaluation RNG | Fixed base evaluation seed; derive a distinct deterministic episode seed; keep it separate from training seed |
| Environment dynamics | `old_dynamics=True`, matching the repository's paper-evaluation helper |
| Primary outcome | Cumulative sparse episode return |
| Additional outcomes | Episode length, successful soup-delivery count, horizon completion |
| Diagnostic outcome | Shaped episode reward; report separately from sparse task reward |

The 100-rollout / 5-training-seed values are paper-scale reference settings. They are not evidence that the full experiment fits the available Kaggle quota. Before the batch run:

1. Select a properly trained checkpoint (not the two-iteration smoke checkpoint).
2. Time a small pilot using the intended method/layout/pairing.
3. Estimate total runtime for all planned cells.
4. Lock the final rollout count and training-seed count in `evaluation_config.yaml`.
5. If reducing either paper value, record the chosen value and the measured Kaggle runtime/resource rationale.

A three-seed plan has been considered for resource reasons, but it is **not locked** until the timing pilot and checkpoint inventory are complete.

## 3. Metrics and aggregation (Task 1.3)

### 3.1 Per-episode metrics

For episode \(e\):

- `episode_return`: cumulative sparse task reward returned by the evaluator.
- `sparse_reward`: `ep_sparse_r` from the environment episode info. It should agree with `episode_return`; preserve both fields to make the source explicit.
- `shaped_reward`: `ep_shaped_r`, when available. This is diagnostic and must not replace sparse return.
- `episode_length`: actual number of environment timesteps executed.
- `soups_delivered`: number of successful `soup_delivery` events, counted from the episode's `ep_game_stats` event lists. Do not infer this count from reward.
- `reached_horizon`: true when `episode_length == configured horizon`. An episode that legitimately terminates earlier remains valid and is marked false.
- `episode_info_available`: whether the environment supplied episode statistics.

The repository's environment creates per-event lists for each player and places them in `ep_game_stats`; the smoke-test CSV confirmed the event key `soup_delivery`. Count the lengths of both player lists.

### 3.2 Within one checkpoint/training seed

For \(N\) valid episodes with metric values \(x_1,\ldots,x_N\), report:

\[
\bar{x} = \frac{1}{N}\sum_{i=1}^{N}x_i
\]

\[
s_x = \sqrt{\frac{1}{N-1}\sum_{i=1}^{N}(x_i-\bar{x})^2}
\]

\[
SE(\bar{x}) = \frac{s_x}{\sqrt{N}}
\]

Apply this to sparse return, episode length, shaped reward, and soup deliveries where available. Always report `n_valid` and `n_failed`. If fewer than two valid episodes exist, sample SD and SE are undefined and should be blank/NaN.

### 3.3 Across independent training seeds

First compute one mean per training seed from its valid evaluation episodes. Then compute the mean, sample SD, and SE across those seed-level means. Training seeds—not individual episodes—are the independent units for cross-training-run uncertainty. Do not pool all episodes from all seeds and treat them as independent training runs.

### 3.4 Failures and incomplete runs

- Write failed episodes to `evaluation_errors.csv` with method, partner, layout, training seed, evaluation seed, episode index, checkpoint, and exception.
- Exclude failed episodes from metric aggregates and report the failure count.
- Keep legitimate early terminal episodes; do not require every episode to reach the horizon.
- Treat exceptions, process crashes, and interrupted episodes as invalid. Never pad or fabricate missing rewards/lengths.
- A checkpoint restore failure invalidates that evaluation cell.

## 4. Evaluation pipeline (Task 1.4)

The implementation follows the repository-native API:

1. Validate the checkpoint directory and its `rllib_checkpoint.json`.
2. Build a small restore adapter because the repository loader expects `config.pkl` beside a directory containing `checkpoint_*` folders.
3. Restore the checkpoint using `load_agent_pair`.
4. Select the correct policy pair:
   - PPO-SP: `ppo` / `ppo`
   - PPO-BC: `ppo` / `bc` (or `bc` / `ppo` when explicitly requested)
5. Initialize `AgentEvaluator` with the requested layout, `old_dynamics=True`, and horizon 400 (or the configured horizon).
6. Run one evaluator call per episode after setting the episode RNG seed.
7. Extract sparse/shaped reward, length, and soup event count.
8. Save episode rows, error rows, and a per-cell summary to CSV.

### 4.1 Smoke-test result

The already-completed Kaggle smoke test passed:

- 3 episodes executed on `cramped_room`.
- All 3 episodes reached the 400-step horizon.
- Each episode had sparse return 0 and shaped reward 0.
- No soup deliveries were recorded (`soup_delivery` event count 0).
- The CSV contained 3 rows and was validated.

These zero-reward outcomes describe only the smoke-test checkpoint. They are **not** a performance result and do not indicate whether a properly trained policy succeeds.

### 4.2 Acceptance status

| Subtask | Status | Evidence / remaining work |
|---|---|---|
| 1.1 Scope | Defined | PPO-SP, PPO-BC, five layouts; full checkpoint/seed manifest still required |
| 1.2 Settings | Partly locked | Horizon 400 confirmed; 100 rollouts and 5 seeds retained as paper references; resource pilot required before final lock |
| 1.3 Metrics | Defined | Sparse/shaped reward, episode length, soup event count, horizon completion, aggregation and failure rules specified |
| 1.4 Pipeline | PASS for smoke-test cell | PPO/PPO checkpoint restored; 3 episodes; CSV validated. PPO-BC branch is implemented in the evaluator but still requires a real PPO-BC checkpoint smoke test |

**Overall Task 1 status:** protocol and evaluator are prepared, and Task 1.4 PPO-SP smoke test is complete. Do not label the entire Task 1 fully complete until the checkpoint manifest, trained-checkpoint timing pilot, final resource settings, and PPO-BC smoke test are verified.
