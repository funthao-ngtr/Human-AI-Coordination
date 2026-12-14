# V2.4 sources and provenance

This document preserves the sources and provenance notes bundled with the V2.4 cooperation-refinement implementation.

1. Carroll, M., Shah, R., Ho, M. K., Griffiths, T., Seshia, S., Abbeel, P., & Dragan, A. (2019). On the Utility of Learning about Humans for Human-AI Coordination. NeurIPS 32. https://papers.nips.cc/paper/2019/hash/f5b1b89d98b7286673128a5fb112cb9a-Abstract.html — research basis for self-play and human-aware coordination; this FWG pilot is not a reproduction of the paper's results.
2. Schulman, J., Wolski, F., Dhariwal, P., Radford, A., & Klimov, O. (2017). Proximal Policy Optimization Algorithms. arXiv:1707.06347. https://arxiv.org/abs/1707.06347 — clipped PPO objective.
3. Dabney, W., Ostrovski, G., & Barreto, A. (2021). Temporally-Extended ε-Greedy Exploration. ICLR. https://arxiv.org/abs/2006.01782 — temporal persistence in exploration. FWG V2 uses fixed action repeat in PPO; it does not implement this paper's epsilon-greedy algorithm.
4. An Analysis of Frame-skipping in Reinforcement Learning (2021), arXiv:2102.03718. https://arxiv.org/abs/2102.03718 — action repetition and reduced decision frequency; it does not establish repeat 4 as optimal for FWG.
5. Cobbe, K., Klimov, O., Hesse, C., Kim, T., & Schulman, J. (2019). Quantifying Generalization in Reinforcement Learning. ICML, PMLR 97. https://proceedings.mlr.press/v97/cobbe19a.html — CoinRun sparse positive reward at coin, death terminates without separate negative penalty, 1000-step cap. FWG reward shaping is a separate design.
6. Farama Foundation. Gymnasium: Handling Time Limits. https://gymnasium.farama.org/tutorials/gymnasium_basics/handling_time_limits/ — distinguishes termination and truncation for bootstrapping.
7. AyushG225. FireboyWatergirlRL. https://github.com/AyushG225/FireboyWatergirlRL and https://github.com/AyushG225/FireboyWatergirlRL/blob/main/firewater/temple_env.py — public reference implementation with relative hazard features; not a peer-reviewed paper. FWG features are independently implemented; no BC/DAgger from this repository is used.
8. funthao-ngtr/Human-AI-Coordination, commit dcf839f97217347a19d49a2a443af377f2faa492. https://github.com/funthao-ngtr/Human-AI-Coordination/tree/dcf839f97217347a19d49a2a443af377f2faa492/fireboy_watergirl — native physics, action IDs and Level 1 geometry. Files directly compared include game_engine/player.py, environment/mechanics.py, environment/actions.py, environment/observations.py and game/levels/level_01.json.
9. Ng, A. Y., Harada, D., & Russell, S. J. (1999). Policy Invariance Under Reward Transformations: Theory and Application to Reward Shaping. ICML, pp. 278–287. https://people.eecs.berkeley.edu/~pabbeel/cs287-fa09/readings/NgHaradaRussell-shaping-ICML1999.pdf — distinguishes heuristic distance/subgoal rewards from discount-consistent potential-based shaping. V2.4 uses bounded history-dependent high-watermark shaping rather than gamma*Phi(s')-Phi(s); no policy-invariance guarantee is claimed.
10. Devlin, S., & Kudenko, D. (2016). Plan-based reward shaping for multi-agent reinforcement learning. The Knowledge Engineering Review, 31(1), 44–58. https://doi.org/10.1017/S0269888915000181 — motivates subgoal/joint-task signals for sparse multi-agent rewards. V2.4 does not implement STRIPS planning or the paper's potential-generation algorithm; weights and stage definitions are original pilot choices.

## V2.4 project provenance

- User-provided V2.3 results archive: summary.csv, Level 5 and Level 7 result records, and native_v2.py/run_v2_3.py. C0 reuses these baseline records in baseline_v2_3.json.
- Pinned native repository, game/levels/level_05.json and game/levels/level_07.json: Level 5 front/back plates and OR-linked gate; Level 7 low/high levers, lift, upper platform/stair and top relay. Stage geometry and control IDs follow these level definitions.
- V2.3 only screens five representative layouts with seed 0. Repeat-4 trace projection is a nonblocking feasibility diagnostic, not training data or proof of infeasibility.
- All V2.4 results are still unmeasured. Local synthetic validation is not native engine or learnability evidence.

## Reporting guidance

Separate literature motivation, repository-derived facts and project-specific pilot results. The cited papers do not validate V2.4 reward weights or geometry heuristics.
