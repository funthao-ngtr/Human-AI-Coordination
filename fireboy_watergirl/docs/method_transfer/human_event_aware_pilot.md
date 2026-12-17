# Event-aware human-model pilot

**Status:** Experimental, not approved for formal PPO training. The shared H1N contract, PPO reward, decision frequency, observation schema, role-conditioned MLP and four disjoint participant/pair splits remain unchanged.

## Motivation

The prior diagnostic found 160/160 greedy timeouts, no takeoffs, and no correctly detected even-tick jump onsets (BC 0/124, HProxy 0/164), despite high aggregate accuracy. Predicting the preceding action is a strong baseline. More epochs alone may reinforce the hold-action imbalance.

Using the original raw action immediately before an even physics tick, categorize each retained training label as hold, transition, or jump onset (current action 3–5, previous action 0–2). No previous action is added to the model's input. The unchanged repeat-2 cadence mask determines which labels are retained. Train-only per-layout and purpose weights are proportional to inverse event frequency relative to half the hold count, clipped to [1,10] for transition and [1,40] for onset, then normalized to mean one. These caps are engineering hypotheses, not paper parameters. Validation weighted NLL uses identical training-derived weights. Record ordinary NLL, onset support/recall/exact action accuracy and nonjump false positives. No early stopping; train 100 epochs. Select epoch on weighted validation NLL, then ordinary NLL, macro F1, and epoch.

Pilot L1 (hazard), L3 (previously strong), L6 (previously failing) trains BC/HProxy seed 0; 10 separate stochastic and greedy rollouts for comparison with the old diagnostic. L3 HProxy has zero retained jump-onset labels in its training and validation splits; null onset recall is not evidence of success or failure. HProxy seed 0 is not necessarily the previously selected HProxy. The comparison to the 30-epoch baseline changes objective and epoch budget, not an isolated ablation.

If acceptable, run all eight layouts, 1 BC + 5 HProxy seeds/layout. Resume compatible complete seed 0 candidates. Across HProxy candidates select success descending, raw undiscounted H1N return descending, death ascending, ordinary validation NLL ascending, seed ascending on 50 stochastic screening episodes. Separately report 50 episodes at 830000 + 1000 * layout (disjoint from screening and pilot). Do not reselect using report scores. Pilot output never contains a selected checkpoint.

Only code/configuration and aggregate documentation are tracked in Git; source demonstrations and trained model outputs remain private. The default human training configuration and release gate are not changed; review event-aware results before any adoption. NumPy event grouping/capping tests and Python/notebook syntax checks passed locally. PyTorch and native simulation execution must be verified on Kaggle.
