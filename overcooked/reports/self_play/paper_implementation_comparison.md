# Task 6 — Paper vs actual implementation

Updated 2026-12-10. **Self-play Task 6 complete; BC/HProxy and PPO-BC actual implementation audit pending teammate evidence.** Supplementary Counter Circuit seed 3 is not an acceptance condition. This document supersedes the old 2M paper_faithful comparison, which remains in Git history and historical reports. No training code or checkpoint modified in this update.

## Reference and evidence

- [Carroll et al. (2019), original paper](https://arxiv.org/pdf/1910.05789): Sections 4–5, Appendix A/Table 1, Appendix B/Table 2/Figure 8 and Appendix C/Table 3/Figure 9.
- [Original neurips2019 code](https://github.com/HumanCompatibleAI/human_aware_rl/tree/2507b93885ceba21475f157fc1824bd3945e6a8e) is a historical reference.
- Author's later RLlib port pinned at `739950a079cdaed5a44fcc662efc40244c205d06`: [run_experiments.sh](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/run_experiments.sh), [ppo_rllib_client.py](https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/ppo_rllib_client.py).
- Actual group runs pin project `fa535c1eea1df7299c7390e6d8681047c96f7f42` plus notebook-local patches. [Recorded 5M configurations](../../configs/self_play/rllib_reference/README.md), [executed notebooks](../../notebooks/self_play/README.md), [result summary](../../results/self_play/rllib_reference/summary/README.md).
- [Machine-readable comparison](hyperparameter_comparison.csv) distinguishes original paper, later author port, actual group values and pending evidence.

## 6.1 Algorithm and architecture

| Component | Original paper | Actual PPO Self-play | Assessment |
|---|---|---|---|
| Task | Five cooperative Overcooked layouts | All five, old dynamics compatibility setting | Method scope retained; version differs |
| PPO learning | Self-play PPO with convolutional policy | Shared trainable PPO policy for both players, no BC partner, RLlib PPO | Same method family, different implementation |
| Observation | 20 spatial masks | Modern upstream lossless encoder | Port adaptation; do not assert identical features |
| Network | 3 convolution layers, 25 filters each; 3 dense layers, width 32 | 3 convolution layers, 25 filters each; 3 dense layers, width 64; no LSTM/D2RL | Counts retained; width follows author RLlib, not paper |
| Reward | Task reward with linearly decaying shaping | Shared sparse task score, native individual dense shaping; no phi | Schedule principle retained; exact reward aggregation differs from earlier local profile |
| Training metric | Mean episode reward (Figure 8) | Team sparse reward counted once | Compare metric semantics and environment before claiming numerical equivalence; RLlib total reward sums agent returns |
| Rollout/update | Parallel rollouts, PPO minibatch updates | RLlib sampling, GAE, minibatch PPO with layout-specific parameters | Method retained, port parameters differ |

### BC Human Model / HProxy (paper reference only)
The original study uses two independently trained human imitation models from separate human-human trajectory groups, split into single-agent examples. Within each group it uses 85% training and 15% validation, hand-designed 64-dimensional features, a two-layer width-64 MLP and classification loss. It trains multiple candidates and selects a BC and HProxy model for each layout. Stuck-handling and selection details are specified in Appendix A. **Actual teammate data split, network, accuracy, selection, checkpoints and independence of HProxy have not been audited here.** These remain acceptance items, not assumed matches.

### PPO-BC (paper reference only)
Appendix C retains the PPO network structure but embeds a human imitation partner. It transitions from self-play toward BC play in four layouts; Forced Coordination omits the self-play warm-up. The agent optimizes task reward, not an imitation loss on the PPO policy. The intended protocol freezes BC and reserves independent HProxy for evaluation. **Actual teammate architecture, policy mapping, frozen BC weights, partner schedule, LR/shaping schedule, seed count and checkpoints remain to be verified.** No PPO-BC result or success status is fabricated from Self-play settings.

## 6.2 Training configuration

| Parameter | Paper 2019 | Author later RLlib | Actual 5M |
|---|---|---|---|
| Framework | Baselines | RLlib / TensorFlow | RLlib / TensorFlow |
| Batch / minibatch | 12000 / 2000 | 12000 / 2000 | 12000 / 2000 |
| SGD epochs | 8 | 8 | 8 |
| Parallel sampling | 30 environments | 30 workers | 2 workers |
| Seed count | 5 | 5 | 3 (0,1,2) |
| Seed IDs | not specified in paper | 0,10,20,30,40 | 0,1,2 |
| Steps per seed | layout-dependent Figure 8 | 6.6M CR; 7.8M others | 5,004,000 all layouts |
| PPO iterations | not tabulated | 550 CR; 650 others | 417 |
| Dense width | 32 | 64 | 64 |
| Entropy | constant 0.1 | 0.2 to 0.1 / 300000 schedule units | same as RLlib |
| LR | Table 2 | layout-specific constant | same as RLlib |
| Horizon / fragments | episode 400; fragment not tabulated | 400 / 400 | 400 / 400 |
| Checkpoints | not specified | not compared | every 5 iterations; segmented resume |
| Diagnostic | not the formal protocol | not compared | 5 games; every 25 iterations, final diagnostic |

| Layout | Paper LR | RLlib / actual LR | Gamma | Lambda | Clip | Grad clip | Initial KL | VF | Shaping horizon paper → actual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| cramped_room | 0.001 | 0.000163 | 0.964 | 0.6 | 0.132 | 0.247 | 0.197 | 0.00995 | 2500000 → 4500000 |
| asymmetric_advantages | 0.001 | 0.00021 | 0.964 | 0.5 | 0.229 | 0.256 | 0.185 | 0.022 | 2500000 → 5000000 |
| coordination_ring | 0.0006 | 0.00016 | 0.975 | 0.5 | 0.069 | 0.359 | 0.156 | 0.00933 | 3500000 → 5000000 |
| forced_coordination | 0.0008 | 0.000277 | 0.972 | 0.6 | 0.258 | 0.295 | 0.31 | 0.016 | 2500000 → 4000000 |
| counter_circuit_o_1order | 0.0008 | 0.000229 | 0.978 | 0.6 | 0.146 | 0.229 | 0.299 | 0.00992 | 2500000 → 5000000 |

Table 2 uses gamma 0.99, GAE lambda 0.98, clip 0.05, max grad norm 0.1 and VF 0.5 for every layout. KL coefficient is not specified there. The actual layout-specific values above follow the later author RLlib script. Initial KL coefficient can adapt; not its final value. The batch, minibatch and SGD epochs match Table 2. Worker count, seed count and budget were reduced to fit available compute. Dense width, PPO coefficients, entropy and shaping horizons reflect the different author implementation rather than resource reductions alone. Worker count and parallel environment count are not strictly interchangeable. No claim of controlled causal effect from individual changes.

The primary 2M milestone is 167 iterations (2,004,000 steps), the endpoint is 417 iterations. Resume preserves original seed, training state and prior metric rows as recorded in prior artifact audits. Archive/fingerprint checks are structural checks, not fresh GPU execution. Forced Coordination executed via extracted lab script; notebook outputs reconstructed from artifacts, separate launcher not supplied.

BC/HProxy and PPO-BC paper hyperparameters from Tables 1 and 3 are included separately in the CSV as reference values; actual group values remain explicitly unverified, not replaced by Self-play values.

## 6.3 Reproduction scope and limits

| Requirement | Self-play | BC/HProxy and PPO-BC |
|---|---|---|
| Architecture and algorithm comparison | Complete | Paper baseline documented; actual audit pending |
| Training setting comparison | Complete | Actual values pending |
| Implementation and training | 5/5 layouts, 15/15 runs completed at 5.004M | Teammate scope; not certified here |
| Learning outcome | 14 runs high task reward; Counter Circuit seed 2 failed at budget | Pending verified evidence |
| Reproduction report | Complete for Self-play | Joint conclusion pending |
| Formal evaluation | Pending next phase | Pending next phase |

The original paper's Figure 8 reports aggregate curves, not seed-level raw traces. A comparable numerical mean alone does not prove equivalence or convergence. The author's individual seed failure rate is unknown. Retain Counter Circuit seed 2 in every primary aggregate. No exact 2019 replication or paper-wide conclusion claimed. The central human-coordination comparison requires matched formal evaluation with independent HProxy; PBT, planning and human-subject studies are not established by these runs.

The optional seed 3 run is separate, not required for Task 6, not a substitute for seed 2, and not included in the primary 15-run statistics. Completed with final sparse reward 161.6 and diagnostic 156; separate supplementary evidence is linked in the reproduction report. See [reproduction report](reproduction_report.md) for results and limitations.

## Task 6 deliverables

- This architecture/implementation comparison: current Self-play complete.
- [hyperparameter_comparison.csv](hyperparameter_comparison.csv): actual Self-play and clearly separated BC/PPO-BC paper references.
- [reproduction_report.md](reproduction_report.md): Self-play completion, results, deviations, limitations and pending joint evaluation.

Group-level Task 6 remains partial until teammate BC/HProxy and PPO-BC actual implementation evidence is checked. No need to wait for supplementary seed 3 to close the Self-play portion.
