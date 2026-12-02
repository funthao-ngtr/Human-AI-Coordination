"""Inspect the official Task 3 Gymnasium environment.

Run from fireboy_watergirl:
    python -m scripts.inspect_rl
"""

import json
import numpy as np

from environment import FireWaterEnv


def main():
    env = FireWaterEnv(level_id=9, max_steps=3600)

    print("===== ENVIRONMENT =====")
    print("Class:", type(env).__name__)
    print("Action space:", env.action_space)
    print("Observation space:", env.observation_space)

    obs, info = env.reset(seed=42)

    print("\n===== INITIAL OBSERVATION =====")
    print("Agent keys:", list(obs.keys()))

    for agent, vector in obs.items():
        print(
            f"{agent}: shape={vector.shape}, "
            f"dtype={vector.dtype}, "
            f"finite={bool(np.isfinite(vector).all())}"
        )

    print("\n===== INITIAL TRUE STATE =====")
    state = info["true_state"]
    print("State keys:", list(state.keys()))
    print("Level:", state["level_id"])
    print("Step:", state["step"])

    print("\n===== ACTION =====")
    action = env.action_space.sample()
    print("Sampled action:", action)

    next_obs, reward, terminated, truncated, next_info = env.step(action)

    print("\n===== STEP RESULT =====")
    print("Reward:", reward)
    print("Reward type:", type(reward).__name__)
    print("Terminated:", terminated)
    print("Truncated:", truncated)

    print("\n===== REWARD BREAKDOWN =====")
    print(json.dumps(next_info["reward_breakdown"], indent=2, default=str))

    print("\n===== NEXT OBSERVATION =====")
    for agent, vector in next_obs.items():
        print(
            f"{agent}: shape={vector.shape}, "
            f"dtype={vector.dtype}"
        )

    print("\n===== VERIFICATION =====")
    assert set(obs.keys()) == {"fire", "water"}
    assert all(v.dtype == np.float32 for v in obs.values())
    assert isinstance(reward, float)
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)

    print("PASS: Official Task 3 environment inspection")

    env.close()


if __name__ == "__main__":
    main()
