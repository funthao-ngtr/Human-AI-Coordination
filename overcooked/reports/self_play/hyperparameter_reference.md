# PPO Self-play — hyperparameter reference

Scope: Self-play only. Sources: Carroll et al. (2019), Appendix B, Table 2 and Fig. 8, https://arxiv.org/pdf/1910.05789 (printed p.14); pinned implementation https://github.com/HumanCompatibleAI/overcooked_ai/blob/739950a079cdaed5a44fcc662efc40244c205d06/src/human_aware_rl/ppo/ppo_rllib_client.py .

| Setting | Paper | Pinned upstream | Proposed resource-adjusted recipe |
|---|---|---|---|
| LR by layout (CR, AA, Ring, FC, CC) | .001,.001,.0006,.0008,.0008 | .00005 | paper |
| VF coefficient | .5 | .0001 | .5 |
| Entropy | .1 | .2 to .1 over 300k | .1 |
| Shaping horizon | 2.5M,2.5M,3.5M,2.5M,2.5M | infinity | provisional 600k |
| Reward type | event shaping | potential (use_phi=True) | event shaping (use_phi=False) |
| Dynamics | original game | old_dynamics=False | old_dynamics=True; validate |
| Gamma / GAE lambda | .99 / .98 | same | same |
| Clip / grad norm | .05 / .1 | same | same |
| SGD epochs | 8 | 8 production | 8 |
| KL coefficient | not stated | .2 | .2 |
| Batch / minibatch | 12000 inferred / 2000 | same | 4800 / 800 candidate |
| Parallel simulation | 30 environments | 30 workers | 2 or 4 workers; not equivalent by definition |
| Model dense width | 32 | 64 | 64 for compatibility |
| Spatial masks | 20 | 26 observed in Task 2 | existing encoder |
| Seeds | 5 | 1 default | 3 |
| Training horizon | not independently specified in Table 2 | 400 | 400 |

Figure 8 approximate plotted endpoints: CR 6M, AA 7M, Ring 10M, FC roughly 7.5M, CC 8M. These are visual approximations, not exact stop settings. Upstream 420 x 12000 nominally gives 5.04M. Proposed formal 209 x 4800 = 1,003,200 steps per run, pending pilot. Reduced shaping horizon is a deliberate deviation, not a value taken from paper. Verify sparse rewards and dynamics before formal approval. Do not claim exact reproduction. Original Task 3 smoke used upstream recipe; the paper-adapted recipe is new and not validated yet.
