"""Player-indexed inputs for the shared PPO policy."""
import numpy as np
from .state_processing import encode_state

def observation(base_env, state, player_index):
    if player_index not in (0, 1):
        raise ValueError("Player index must be 0 or 1")
    return encode_state(base_env, state)[player_index]

def joint_observations(base_env, state):
    return encode_state(base_env, state)

def observation_batch(base_env, state):
    return np.stack(joint_observations(base_env, state), axis=0)
