# PPO Self-play — hyperparameter reference

Scope: Self-play only. Sources: Carroll et al. (2019), Appendix B, Table 2 and Fig. 8, https://arxiv.org/pdf/1910.05789 (printed p.14); pinned implementation https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/ppo_rllib_client.py .

| Setting | Paper | Pinned upstream | Proposed resource-adjusted recipe |
|---|---|---|---|
| LR by layout (CR, AA, Ring, FC, CC) | .001,.001,.0006,.0008,.0008 | .00005 | paper |
| VF coefficient | .5 | .0001 | .5 |
| Entropy | .1 | .2 to .1 over 300k | .1 |
| Shaping horizon | 2.5M,2.5M,3.5M,2.5M,2.5M | infinity | 600k (pilot A) |
| Reward type | event shaping | potential (use_phi=True) | event shaping (use_phi=False) |
| Dynamics | original game | old_dynamics=False | old_dynamics=True; pilot A exercised on CR |
| Gamma / GAE lambda | .99 / .98 | same | same |
| Clip / grad norm | .05 / .1 | same | same |
| SGD epochs | 8 | 8 production | 8 |
| KL coefficient | not stated | .2 | .2 |
| Batch / minibatch | 12000 inferred / 2000 | same | 4800 / 800 (pilot A) |
| Parallel simulation | 30 environments | 30 workers | 2 workers selected from pilot A; not equivalent by definition |
| Model dense width | 32 | 64 | 64 for compatibility |
| Spatial masks | 20 | 26 observed in Task 2 | existing encoder |
| Seeds | 5 | 1 default | 3 |
| Training horizon | not independently specified in Table 2 | 400 | 400 |

Figure 8 approximate plotted endpoints: CR 6M, AA 7M, Ring 10M, FC roughly 7.5M, CC 8M. These are visual approximations, not exact stop settings. Upstream 420 x 12000 nominally gives 5.04M. Approved Self-play budget after pilot A: 417 x 4800 = 2,001,600 nominal steps/run; fallback 209 x 4800 = 1,003,200. Self-play owner approved the 2M budget on 2026-12-05; PPO-BC may use it as reference. Verify actual remaining GPU quota before launching. Reduced shaping horizon is a deliberate deviation, not a value taken from paper. Pilot A exercised event shaping and old dynamics on cramped_room: sparse reward mean 6.4 at 96k timesteps. Other layouts are not yet verified with this recipe. Do not claim exact reproduction. Original Task 3 smoke used upstream recipe; the paper-adapted recipe passed a 20-iteration cramped_room resource pilot; this is not evidence of convergence or exact reproduction.


## Paper-faithful resource-adjusted profile

See [paper_faithful_report.md](paper_faithful_report.md) for the new candidate profile, source references, deviations, commands and pending verification. The historical formal and recovery results are not relabeled or discarded. This profile is not yet validated by a GPU run.
