# V2.4 — Cooperation reward shaping and learnability refinement

**Status (14/12/2026): implementation prepared; native gate and full training not yet run.** This is a Task 5.3/5.4 pilot extension after V2.3, not a final reward selection.

## Motivation from V2.3

V2.3 achieved 100%/100% greedy/stochastic success on Level 1, 100%/97% on Level 2, and 100%/100% on Level 3. Levels 5 and 7 achieved 0% success and 100% timeout in both evaluation modes at the 5M-tick seed-0 checkpoints. Level 5 did not activate its controls in the evaluated episodes. Level 7 had some lower-lever activations in stochastic episodes, but no upper lever, lift milestone or success. The failures indicate a sparse-reward/long-horizon exploration problem; they do not by themselves prove reward sparsity is the only cause.

## Experimental variants

| Variant | Control activation signal | Bounded subgoal progress | Repeat |
|---|---|---|---:|
| C0 | none; reuse V2.3 | none; reuse V2.3 | 4 |
| C1 | +0.5 once per first actual OFF→ON linked control per episode | no | 4 |
| C2 | no | high-watermark progress, capped at +15/episode | 4 |
| C3 | yes | yes | 4 |
| C4 | selected C1/C2/C3 profile | selected profile | 2 on Level 7 |

The base V2.3 reward is retained: team success +30, individual exit +3, verified safe hazard crossing +3, verified interaction +1, verified cooperation +2, death 0, timeout 0; no direct jump reward. The original V2.3 signed horizontal progress remains Level-1-only and is not used on Levels 5/7.

## Shaping details and limitations

Control activation is a first-use signal for a linked button/lever; it is not equivalent to verified cooperation and does not require proof that the partner used the opened route. It is paid at most once per control per episode. Subgoal progress uses bounded geometric/task-stage scores and pays only increases over a per-episode high-water mark. Total added progress reward is capped at 15 per episode. No per-tick hold bonus, idle bonus or death-transition shaping is added. Either player can perform a role-symmetric subgoal.

This is bounded high-watermark shaping, **not** standard potential-based reward shaping as defined by Ng et al. It is history-dependent, can change the optimal policy and its history is not fully encoded in the existing 664-dimensional observation. Geometric proximity scores are not a shortest-path solver and may reward approach to an intermediate point without guaranteeing successful completion. These are hypotheses to test, not validated final reward properties.

## Verification status

| Check | Status | Evidence scope |
|---|---|---|
| Synthetic reward fixtures | PASS | no idle credit, no loop farming, death suppression, lift ascent bookkeeping, finite observation |
| Synthetic PPO smoke | PASS | mock 256-tick runs, one update, repeat 2/4, logs/evaluation/ranking/CSV/ZIP |
| Native Level 5/7 reward replay gate | NOT RUN | required before full training |
| Native shaped observation/physics regression | NOT RUN | required before interpreting pilot |
| Full C1/C2/C3 training | NOT RUN | 5M ticks per run planned |
| C4 repeat-2 Level 7 | NOT RUN | depends on all three L7 repeat-4 runs |
| Level 1–3 regression | NOT RUN | required after promising candidate |

The local smoke log contains zero success and 100% timeout because it is a short mock plumbing run, not because a real V2.4 policy was trained. No V2.4 training result is claimed.

## Run configuration

See [pilot_config.json](../../configs/self_play/v2_4_cooperation/pilot_config.json) and [local validation evidence](../../results/self_play/v2_4_cooperation/local_validation/README.md). The full source package and Kaggle notebook are retained as working attachments for now; this commit records only the completed result evidence and experiment specification.

## References

- Ng, Harada & Russell (1999), *Policy Invariance Under Reward Transformations: Theory and Application to Reward Shaping*.
- Devlin & Kudenko (2016), *Plan-based reward shaping for multi-agent reinforcement learning*.

The cited works motivate the distinction between potential-based shaping and task/subgoal signals; they do not validate the weights or geometry heuristics used in this pilot.
