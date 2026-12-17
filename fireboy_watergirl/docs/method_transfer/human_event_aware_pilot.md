# Human Model event-aware pilot and baseline reselection

**Status:** Historical pilot completed, not adopted. Baseline reselection is the active integration candidate; official approval remains pending. The shared H1N contract, PPO reward, decision frequency, observation schema, role-conditioned MLP and four disjoint participant/pair splits remain unchanged.

## Motivation

The prior diagnostic found 160/160 greedy timeouts, no takeoffs, and no correctly detected even-tick jump onsets (BC 0/124, HProxy 0/164), despite high aggregate accuracy. Predicting the preceding action is a strong baseline. More epochs alone may reinforce the hold-action imbalance.

Using the original raw action immediately before an even physics tick, categorize each retained training label as hold, transition, or jump onset (current action 3–5, previous action 0–2). No previous action is added to the model's input. The unchanged repeat-2 cadence mask determines which labels are retained. Train-only per-layout and purpose weights are proportional to inverse event frequency relative to half the hold count, clipped to [1,10] for transition and [1,40] for onset, then normalized to mean one. These caps are engineering hypotheses, not paper parameters. Validation weighted NLL uses identical training-derived weights. Record ordinary NLL, onset support/recall/exact action accuracy and nonjump false positives. No early stopping; train 100 epochs. Select epoch on weighted validation NLL, then ordinary NLL, macro F1, and epoch.

Pilot L1 (hazard), L3 (previously strong), L6 (previously failing) trains BC/HProxy seed 0; 10 separate stochastic and greedy rollouts for comparison with the old diagnostic. L3 HProxy has zero retained jump-onset labels in its training and validation splits; null onset recall is not evidence of success or failure. HProxy seed 0 is not necessarily the previously selected HProxy. The comparison to the 30-epoch baseline changes objective and epoch budget, not an isolated ablation.

The original conditional plan (not executed) was to run all eight layouts, 1 BC + 5 HProxy seeds/layout. Resume compatible complete seed 0 candidates. Across HProxy candidates select success descending, raw undiscounted H1N return descending, death ascending, ordinary validation NLL ascending, seed ascending on 50 stochastic screening episodes. Separately report 50 episodes at 830000 + 1000 * layout (disjoint from screening and pilot). Do not reselect using report scores. Pilot output never contains a selected checkpoint.

Only code/configuration and aggregate documentation are tracked in Git; source demonstrations and trained model outputs remain private. The default human training configuration and release gate are not changed; review event-aware results before any adoption. NumPy event grouping/capping tests and Python/notebook syntax checks passed locally. The subsequent six-run Kaggle pilot completed; results are recorded below.

## Pilot result and disposition (17/12/2026)

All six seed-0 candidates completed 100 epochs; checkpoint hashes passed. Native greedy evaluation: all 60 episodes timed out, zero takeoffs. The following matched 10-episode stochastic diagnostic scores are descriptive (different epoch budgets and some different HProxy seeds).

| Level | Model | Baseline success | Event-aware success | Stable onset recall |
|---|---|---:|---:|---:|
| 1 | BC | 0% | 10% | 1/6 |
| 1 | HProxy | 0% | 0% | 0/5 |
| 3 | BC | 80% | 70% | 0/1 |
| 3 | HProxy | 90% | 60% | N/A |
| 6 | BC | 0% | 0% | 9/32 |
| 6 | HProxy | 0% | 0% | 40/67 |

L6 stochastic death was 100% for both candidate models. Better onset prediction does not establish autonomous task success. Do not expand this pilot to all eight layouts; the original notebook is available at [historical snapshot](https://github.com/funthao-ngtr/Human-AI-Coordination/blob/c1d685d20dfe412c5aab25749a050c9247c60e7a/fireboy_watergirl/notebooks/formal_training/human_models_event_aware.ipynb). Retain executed source/configuration and results for reproducibility, not as the active candidate.

## Baseline HProxy reselection

Reuse the completed original 30-epoch/early-stopping baseline. Preserve all BC weights and all 40 HProxy candidate weights. Rerank on the existing 50 stochastic screening episodes per candidate using **success → raw undiscounted return → lower death → ordinary NLL → smaller seed**. Offline audit of the actual submitted baseline archive verified all 48 checkpoint hashes, training histories, validation NLL, screening outcome counts/seeds and raw episode returns.

| Layout | Old seed | New seed | Screening success | Old → new mean raw return | Old → new death rate |
|---|---:|---:|---:|---:|---:|
| 1 | 3 | 0 | 0% | 0.685 → 0.916 | 100% → 100% |
| 2 | 2 | 2 | 4% | -3.391 → -3.391 | 96% → 96% |
| 3 | 1 | 3 | 94% | -31.172 → -22.199 | 0% → 0% |
| 4 | 1 | 0 | 2% | -3.757 → -2.171 | 98% → 98% |
| 5 | 3 | 3 | 88% | -43.916 → -43.916 | 0% → 0% |
| 6 | 1 | 4 | 0% | -41.770 → -30.638 | 6% → 10% |
| 7 | 1 | 3 | 0% | -78.762 → -75.796 | 0% → 2% |
| 8 | 4 | 4 | 32% | -94.411 → -94.411 | 0% → 0% |

The five changed checkpoints must receive new 50-episode native reports (same report seeds as the baseline, independent of screening). Report results cannot change selection. Original baseline checkpoint selection is archived and untouched. The selection criterion changed after inspecting prior results; this is a documented methodological decision, not a preregistered comparison. No claim of improved task success when candidates tie at zero.

[Kaggle selection notebook](../../notebooks/formal_training/human_model_selection.ipynb) — no training. Output `human_models_reselected.zip` with original BCs, all candidates, selected HProxy weights and independent reports; status COMPLETE_REVIEW_REQUIRED only after audit and reporting. The full runtime re-export and native evaluation remain pending. The consistency verifier checks this output rather than the failed event-aware pilot. The official release gate remains closed.

## Aggregate results and provenance

- [Candidate screening and proposed reselection](../../results/human_models/candidate_screening.csv): 8 BC and 40 HProxy candidates; original vs proposed selection, all screening scores, epoch counts and candidate fingerprints. Report columns belong only to the original selected seed; five newly proposed HProxy reports are pending.
- [Event-aware pilot metrics](../../results/human_models/event_aware_pilot.csv): all six completed candidates, 10 episodes per inference mode, onset support/recall, losses and observed behavior. The pilot was not adopted.
- [Learning curves](../../results/human_models/learning_curves.csv): 1,287 original baseline epochs and 600 event-aware pilot epochs; no training-episode duplication. Missing event metrics in the baseline rows mean not measured, not zero.

Source user-provided archives, retained outside Git:
- `human_models.zip`: SHA-256 `6b45af2456beb3a50f8456f2029381c6c60ae23ef38db3a692c18a69e9ef2145`.
- `human_models_event_aware.zip`: SHA-256 `af811438353491f2fa2a83977585a64023c2fbeb8b480b73d5b9d2fc933a6f25`.

The aggregate CSVs were extracted and checkpoint hashes checked against the submitted archives. Rankings are computed from archived screening, not from the old independent report. No model binaries, player identifiers or individual human trajectories are published. Reselected checkpoint export and native reports remain pending.
