"""Read the original RLlib Reference 5M run tree; no model deserialization here."""
import hashlib
import json
from pathlib import Path

def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()

def canonical_layout(layout):
    return {"random0": "forced_coordination", "random3": "counter_circuit_o_1order"}.get(layout, layout)

def validate_run(run, cfg, layout, seed, checkpoint=None):
    run = Path(run).resolve()
    policy = cfg["checkpoint_inventory"]["self_play"]
    state = json.loads((run/"session_state.json").read_text())
    resolved = json.loads((run/"resolved_config.json").read_text())
    actual = json.loads((run/"actual_rllib_config.json").read_text())
    expected = dict(profile=policy["profile"], method="self_play", layout=layout, seed=seed,
                    iterations=policy["iterations"], batch_size=policy["batch_size"],
                    upstream_commit=cfg["environment"]["upstream_commit"],
                    project_commit=policy["project_commit"], team_shaping=False, old_dynamics=True,
                    workers=2, minibatch_size=2000, use_phi=False)
    for key, value in expected.items():
        if resolved.get(key) != value:
            raise ValueError(f"Run configuration mismatch: {key}={resolved.get(key)!r}, expected {value!r}")
    if state.get("fingerprint") != hashlib.sha256(json.dumps(resolved, sort_keys=True).encode()).hexdigest():
        raise ValueError("Resolved config fingerprint mismatch")
    if state.get("status") != "completed" or state.get("iteration") != policy["iterations"] or state.get("timesteps") != policy["environment_steps"]:
        raise ValueError("Run is not a completed 5M checkpoint")
    if not state.get("checkpoint"):
        raise ValueError("Missing selected checkpoint")
    selected = (run/state["checkpoint"]).resolve()
    if not selected.is_relative_to(run) or (checkpoint is not None and Path(checkpoint).resolve() != selected):
        raise ValueError("Selected checkpoint path mismatch")
    for p in (selected/"algorithm_state.pkl", selected/"rllib_checkpoint.json",
              selected/"policies"/"ppo"/"policy_state.pkl", selected.parent/"config.pkl"):
        if not p.is_file():
            raise FileNotFoundError(p)
    if actual.get("policy_ids") != ["ppo"] or actual.get("bc_partner_enabled") is not False or actual.get("team_shaping") is not False:
        raise ValueError("Not native shared-policy Self-play")
    if resolved["model_params"]["SIZE_HIDDEN_LAYERS"] != 64 or actual["model_params"]["SIZE_HIDDEN_LAYERS"] != 64:
        raise ValueError("Model width mismatch")
    for k, rk in (("lr","lr"),("gamma","gamma"),("lambda","lambda"),("clip_param","clip_param"),
                  ("grad_clip","grad_clip"),("kl_coeff","kl_coeff"),("vf_loss_coeff","vf_loss_coeff"),
                  ("train_batch_size","batch_size"),("sgd_minibatch_size","minibatch_size"),
                  ("num_workers","workers"),("shaping_horizon","shaping_horizon")):
        if actual.get(k) != resolved.get(rk):
            raise ValueError(f"Actual trainer mismatch: {k}")
    # The notebook uses pristine upstream; verify its recorded empty diff.
    if resolved.get("upstream_diff_sha256") != hashlib.sha256(b"").hexdigest():
        raise ValueError("Expected unmodified upstream source")
    return selected, state, resolved

def discover_run(root, cfg, layout, seed):
    root = Path(root).resolve()
    tail = Path(cfg["checkpoint_inventory"]["self_play_run_template"].format(layout=layout, seed=seed))
    paths = [p.parent for p in root.rglob("session_state.json") if p.parent.parts[-len(tail.parts):] == tail.parts]
    if len(paths) != 1:
        raise ValueError(f"Expected exactly one original run for {layout} seed {seed}; found {len(paths)}")
    return validate_run(paths[0], cfg, layout, seed)
