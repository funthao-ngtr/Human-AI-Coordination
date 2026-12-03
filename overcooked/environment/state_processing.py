"""PPO lossless state encoding; preserve upstream channel and spatial ordering."""
import numpy as np

def encode_state(base_env, state):
    raw = base_env.lossless_state_encoding_mdp(state)
    if len(raw) != 2:
        raise ValueError("Expected two player observations")
    obs = tuple(np.asarray(x, dtype=np.float32) for x in raw)
    if any(x.ndim != 3 or not np.isfinite(x).all() for x in obs):
        raise ValueError("Expected finite rank-3 player observations")
    if obs[0].shape != obs[1].shape:
        raise ValueError("Player shapes differ")
    return obs
