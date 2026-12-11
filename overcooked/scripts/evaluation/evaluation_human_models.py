"""Evaluation-only loader for trusted human-model artifacts.

Frozen MLP uses the exact exported weights and reference observations/logits.
The upstream RlLibAgent still controls action selection and player indexing.
No TensorFlow graph or training is needed for frozen MLP inference.
"""
from pathlib import Path
import hashlib
import json
import pickle
import numpy as np
from evaluation_inventory import canonical_layout

FROZEN_FILES = ("frozen_mlp.npz", "metadata.pickle", "inference_reference.npz", "data_info.json")
KERAS_FILES = ("model.keras", "metadata.pickle")

def model_files(path):
    path = Path(path)
    if (path/"frozen_mlp.npz").exists():
        if (path/"model.keras").exists():
            raise ValueError("Ambiguous model format")
        names = FROZEN_FILES
    else:
        names = KERAS_FILES
    for name in names:
        if not (path/name).is_file():
            raise FileNotFoundError(path/name)
    return names

def model_hash(path):
    path = Path(path)
    names = model_files(path)
    h = hashlib.sha256()
    # Preserve existing Keras identity convention. Frozen identity binds weights and metadata.
    for name in (names[0], "metadata.pickle"):
        with (path/name).open("rb") as f:
            for chunk in iter(lambda: f.read(1048576), b""):
                h.update(chunk)
    return h.hexdigest()

def model_available(path):
    try:
        if not path:
            return False
        model_files(path)
        return True
    except (ValueError, OSError):
        return False

class FrozenMLPPolicy:
    def __init__(self, weights):
        self.weights = weights
        self.model = self
    def get_initial_state(self):
        return []
    def logits(self, observations):
        x = np.asarray(observations, dtype=np.float32)
        if x.ndim != 2 or x.shape[1] != self.weights[0].shape[0]:
            raise ValueError("Unexpected observation shape: " + str(x.shape))
        for i in (0, 2, 4):
            x = x @ self.weights[i] + self.weights[i+1]
            if i < 4:
                x = np.maximum(x, 0)
        if not np.isfinite(x).all():
            raise ValueError("Nonfinite logits")
        return x
    def compute_actions(self, obs_batch, state_batches=None, **kwargs):
        logits = self.logits(obs_batch)
        # Match upstream BehaviorCloningPolicy's sampled action; RlLibAgent
        # independently samples its actual action from the returned logits.
        from human_aware_rl.imitation.behavior_cloning_tf2 import softmax
        probs = softmax(logits)
        actions = np.array([np.random.choice(logits.shape[1], p=p) for p in probs])
        return actions, [], {"action_dist_inputs": logits}

def load_frozen(path, layout, role):
    path = Path(path)
    if model_files(path) != FROZEN_FILES:
        raise ValueError("Expected frozen model")
    info = json.loads((path/"data_info.json").read_text())
    if info["role"] != role or canonical_layout(info["layout"]) != layout or info["old_dynamics"] is not True:
        raise ValueError("Frozen model role/layout/dynamics mismatch")
    if hashlib.sha256((path/"frozen_mlp.npz").read_bytes()).hexdigest() != info["weights_sha256"]:
        raise ValueError("Frozen weights hash mismatch")
    # Only load trusted own-project pickle artifacts.
    with (path/"metadata.pickle").open("rb") as f:
        params = pickle.load(f)
    validate_metadata(params, layout)
    if params["use_lstm"] or tuple(params["observation_shape"]) != tuple(info["observation_shape"]) or tuple(params["action_shape"]) != (6,):
        raise ValueError("Unsupported frozen model metadata")
    n = params["observation_shape"][0]
    if params["mlp_params"]["net_arch"] != [64,64]:
        raise ValueError("Unsupported frozen MLP architecture")
    shapes = ((n,64),(64,),(64,64),(64,),(64,6),(6,))
    with np.load(path/"frozen_mlp.npz", allow_pickle=False) as data:
        if set(data.files) != {f"w{i}" for i in range(6)}:
            raise ValueError("Unexpected weight keys")
        weights = [data[f"w{i}"].copy() for i in range(6)]
    if any(w.shape != shape or w.dtype != np.float32 or not np.isfinite(w).all() for w,shape in zip(weights,shapes)):
        raise ValueError("Invalid frozen MLP weights")
    policy = FrozenMLPPolicy(weights)
    with np.load(path/"inference_reference.npz", allow_pickle=False) as ref:
        x = ref["observations"]
        y = ref["logits"]
        if x.ndim != 2 or len(x) == 0 or y.shape != (len(x),6) or not np.isfinite(y).all():
            raise ValueError("Invalid inference reference")
        actual = policy.logits(x)
        np.testing.assert_allclose(actual, y, rtol=1e-5, atol=1e-5)
        err = float(np.max(np.abs(actual-y)))
    print(f"Frozen {role} {layout}: verified weights and reference logits, max error={err:.8g}", flush=True)
    return policy, params

def validate_metadata(params, layout):
    mdp = params["mdp_params"]
    if canonical_layout(mdp["layout_name"]) != layout or mdp.get("old_dynamics") is not True:
        raise ValueError("Human-model layout/dynamics mismatch")
    if params["env_params"]["horizon"] != 400:
        raise ValueError("Human-model horizon mismatch")

def load_human_policy(path, layout, role):
    path = Path(path)
    if model_files(path) == FROZEN_FILES:
        return load_frozen(path, layout, role)
    from human_aware_rl.imitation.behavior_cloning_tf2 import BehaviorCloningPolicy, load_bc_model
    model, params = load_bc_model(str(path))
    validate_metadata(params, layout)
    return BehaviorCloningPolicy.from_model(model, params, stochastic=True), params

def verify_featurizer(env, params):
    obs = env.featurize_state_mdp(env.mdp.get_standard_start_state())
    if len(obs) != 2 or any(tuple(x.shape) != tuple(params["observation_shape"]) for x in obs):
        raise ValueError("Human-model feature shape mismatch")
