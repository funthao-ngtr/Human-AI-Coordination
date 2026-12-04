"""Run from project root using the existing Ray/TensorFlow environment."""
import argparse
import copy
import sys
from pathlib import Path
import numpy as np

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--layout", default="cramped_room")
    args = parser.parse_args()
    sys.path.insert(0, str(args.repo_root.resolve() / "src"))
    from human_aware_rl.rllib.rllib import OvercookedMultiAgent
    from overcooked.environment.observations import observation_batch
    from overcooked.training.self_play.model import build_model
    import tensorflow as tf
    config = copy.deepcopy(OvercookedMultiAgent.DEFAULT_CONFIG)
    config["mdp_params"]["layout_name"] = args.layout
    env = OvercookedMultiAgent.from_config(config)
    actual = env.reset()
    batch = observation_batch(env.base_env, env.base_env.state)
    assert set(actual) == {"ppo_0", "ppo_1"}
    for i in range(2):
        np.testing.assert_array_equal(batch[i], actual[f"ppo_{i}"])
        assert env.ppo_observation_space.contains(batch[i])
    model = build_model(env.ppo_observation_space, env.shared_action_space)
    logits, _ = model.forward({"obs": tf.convert_to_tensor(batch)}, [], None)
    values = model.value_function()
    def array(x):
        return x.numpy() if tf.executing_eagerly() else tf.keras.backend.get_value(x)
    logits, values = array(logits), array(values)
    n = env.shared_action_space.n
    assert logits.shape == (2,n) and values.shape == (2,)
    assert np.isfinite(logits).all() and np.isfinite(values).all()
    probs = np.exp(logits - logits.max(axis=1, keepdims=True))
    probs /= probs.sum(axis=1, keepdims=True)
    np.testing.assert_allclose(probs.sum(axis=1), 1, atol=1e-6)
    actions = {f"ppo_{i}": int(a) for i,a in enumerate(probs.argmax(axis=1))}
    assert all(env.shared_action_space.contains(a) for a in actions.values())
    env.step(actions)
    print(f"PASS: {args.layout}: observation={batch.shape}, logits={logits.shape}, values={values.shape}")

if __name__ == "__main__":
    main()
