"""Native contract checks, not PPO training certification."""
import uuid
import numpy as np
import pytest
from environment import FireWaterEnv
from environment.actions import AGENTS
from environment.observations import SIZE
from src.firewater.collection import EpisodeRecorder, MAX_STEPS, OBS_SIZE
from training.behavior_cloning.trajectory_interface import iter_samples

@pytest.mark.parametrize("level", range(1, 11))
def test_policy_joint_contract(level):
    env = FireWaterEnv(level_id=level, max_steps=3)
    obs, info = env.reset(seed=42)
    assert SIZE == OBS_SIZE == 1952
    assert env.observation_space.contains(obs)
    for i, role in enumerate(AGENTS):
        assert obs[role].dtype == np.float32 and obs[role][0] == i
        assert np.isfinite(obs[role]).all()
    for tick in range(1, 4):
        obs, reward, term, trunc, info = env.step([0, 0])
        assert env.observation_space.contains(obs) and np.isfinite(reward)
        assert info["true_state"]["step"] == tick
        assert not (term and trunc)
        if term or trunc:
            break
    assert term or trunc
    with pytest.raises(RuntimeError):
        env.step([0, 0])
    obs, info = env.reset(seed=42)
    assert info["true_state"]["step"] == 0
    env.close()

def test_collector_bc_pre_action_alignment(tmp_path):
    env = FireWaterEnv(level_id=1, max_steps=MAX_STEPS)
    obs, info = env.reset(seed=42)
    rec = EpisodeRecorder(tmp_path, level_id=1, fire_id="P001",
        water_id="P002", session_id=uuid.uuid4().hex, attempt=1,
        initial_obs=obs, initial_info=info)
    expected = []
    for t in range(MAX_STEPS):
        action = [t % 6, (t + 1) % 6]
        for i, role in enumerate(AGENTS):
            expected.append((role, obs[role].copy(), action[i]))
        obs, reward, term, trunc, info = env.step(action)
        rec.record(action, obs, reward, term, trunc, info)
        if term or trunc:
            break
    path = rec.finish()
    actual = list(iter_samples(path))
    assert len(actual) == len(expected)
    for (role, x, a), (r, y, b) in zip(actual, expected):
        assert role == r and a == b and np.array_equal(x, y)
    env.close()
