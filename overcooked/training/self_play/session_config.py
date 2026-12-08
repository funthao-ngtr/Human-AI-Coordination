"""Resolve explicit, validated configuration for segmented PPO Self-play."""
import hashlib
import json
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2] / "configs/self_play"
LAYOUTS = ("cramped_room", "asymmetric_advantages", "coordination_ring",
           "forced_coordination", "counter_circuit_o_1order")

def load(path):
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)

def resolve(profile, layout, seed, config_dir=ROOT):
    if layout not in LAYOUTS:
        raise ValueError("Unknown layout")
    c = load(config_dir / "training_config.yaml")
    seeds = load(config_dir / "seed_config.yaml")
    if profile in ("formal", "shaping_recovery", "paper_faithful"):
        if c["formal_approved"] is not True:
            raise ValueError("Formal profile locked until pilot and resume verification pass")
        if seed not in seeds["formal_seeds"]:
            raise ValueError("Seed not in formal plan")
    elif seed != seeds["pilot_seed"]:
        raise ValueError("Use the declared pilot seed")
    p = dict(c["profiles"][profile])
    r = dict(c["recipes"][p["recipe"]])
    l = load(config_dir / "layouts" / (layout + ".yaml"))
    if l["layout"] != layout or l["method"] != "self_play":
        raise ValueError("Layout config mismatch")
    if p["recipe"] == "paper_adapted":
        r["lr"] = l["paper"]["lr"]
    if profile == "shaping_recovery":
        if layout not in ("coordination_ring", "forced_coordination", "counter_circuit_o_1order"):
            raise ValueError("Recovery is restricted to the three low-performing layouts")
        r["shaping_horizon"] = l["paper"]["shaping_horizon"]
        # 4M nominal for all layouts; preserve a post-shaping period.
        if p["iterations"] * p["batch_size"] <= r["shaping_horizon"]:
            raise ValueError("Recovery budget must exceed shaping horizon")
    if p["batch_size"] % p["minibatch_size"] or p["batch_size"] % (p["workers"] * c["common"]["rollout_fragment_length"]):
        raise ValueError("Batch must divide into minibatches and complete worker fragments")
    if min(p["iterations"], p["checkpoint_every"], p["workers"], p["minibatch_size"]) < 1:
        raise ValueError("Invalid training budget")
    model = load(config_dir / "model_config.yaml")
    if model["upstream_commit"] != c["upstream_commit"] or model["shared_policy"] is not True:
        raise ValueError("Model/upstream mismatch")
    model_params = dict(model["model_params"])
    common = dict(c["common"])
    if profile == "paper_faithful":
        model_params.update(model["profile_model_overrides"][profile])
        common["kl_coeff"] = 0.0
        r.update(shaping_horizon=l["paper"]["shaping_horizon"],
                 lr_schedule=None, team_shaping=True)
    return dict(method="self_play", profile=profile, layout=layout, seed=seed,
                upstream_commit=c["upstream_commit"], model_params=model_params,
                **p, **common, **r)

def fingerprint(config):
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
