# Frozen HProxy selection

BC seed 0 is fixed for all layouts. HProxy selection uses 100 self-play episodes per candidate, horizon 400, eight candidates per layout. All five layouts used the maximum-reward fallback; no candidate exceeded its corresponding BC on the selection rollouts. This is a documented deviation from the original paper. Independent confirmation is diagnostic only. No PPO evaluation reward was used for selection.

The selection manifest records the frozen weights SHA-256 and intended model paths. Binary checkpoint files must be installed separately from the trusted frozen artifact before evaluation; the manifest is not itself a checkpoint. Raw second-round rollout archive was not supplied for this commit; selected reward values come from the executed notebook output.

The three training and selection notebooks are under `overcooked/notebooks/evaluation/`, with execution outputs cleared for version control.
