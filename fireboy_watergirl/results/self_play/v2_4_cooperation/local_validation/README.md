# V2.4 local validation evidence

These logs were produced before the Kaggle native gate/full training.

- local_reward_checks.log: synthetic snapshot fixtures only. Covers six profile/layout fixtures, no idle credit, no loop farming, death suppression, lift-ascent bookkeeping and finite 664-dimensional observations.
- local_smoke.log: synthetic/mock PPO plumbing only (256 physics ticks per run, 1 PPO update, 16 timeout episodes per run). Exercises repeat 2/4, reward-component logging, evaluation, ranking, CSV and ZIP generation. It explicitly reports Native not tested.

These logs do not establish that the new reward detector is correct on the actual native game engine or that either layout is learnable.
