"""Use the upstream TensorFlow RLlib model without changing checkpoint architecture."""
from pathlib import Path
import yaml

CONFIG = Path(__file__).resolve().parents[2] / "configs/self_play/model_config.yaml"

def load_config():
    with CONFIG.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)

def ppo_params():
    config = load_config()
    if config["shared_policy"] is not True:
        raise ValueError("Self-play requires a shared policy")
    params = config["model_params"]
    if params["use_lstm"] or params["D2RL"]:
        raise ValueError("This implementation uses the original nonrecurrent CNN")
    return dict(params)

def build_model(obs_space, action_space):
    from human_aware_rl.ppo.ppo_rllib import RllibPPOModel
    return RllibPPOModel(obs_space, action_space, action_space.n,
                        {"custom_model_config": ppo_params()}, "MyPPOModel")

def sacred_overrides():
    return [f"model_params.{k}={v}" for k,v in ppo_params().items()] + ["shared_policy=True"]
