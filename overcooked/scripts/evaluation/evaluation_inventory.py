"""Read the original RLlib Reference 5M run tree; no model deserialization here."""
import csv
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

def validate_run(run, cfg, layout, seed, checkpoint=None, *, _manifest_state=None):
    run = Path(run).resolve()
    policy = cfg["checkpoint_inventory"]["self_play"]
    state = json.loads((run/"session_state.json").read_text()) if _manifest_state is None else _manifest_state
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


def validate_export(project, cfg, layout, seed, checkpoint=None):
    """Validate the committed final-checkpoint export, without inventing session_state.json.

    The archived experiment manifest preserves the original completion record;
    the export manifest binds it to the relocated final checkpoint and original
    archive digest. Every exported file must match the committed SHA-256 table.
    """
    project = Path(project).resolve()
    base = project / "overcooked/results/self_play/rllib_reference"
    def read_rows(p):
        with p.open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    scope = cfg["evaluation"].get("cohort", "primary")
    if scope == "supplementary_counter_circuit_seed_3":
        if (layout, seed) != ("counter_circuit_o_1order", 3) or cfg["evaluation"]["training_seeds"] != [3]:
            raise ValueError("Supplementary scope is restricted to Counter Circuit seed 3")
        export_scope = "supplementary"
        archive_dir = base/"supplementary/counter_circuit_seed_3"
    elif scope == "primary":
        if seed not in (0, 1, 2) or seed not in cfg["evaluation"]["training_seeds"] or layout not in {x["id"] for x in cfg["environment"]["layouts"]}:
            raise ValueError("Not a primary formal training seed/layout")
        export_scope = "primary"
        archive_dir = base/layout
    else:
        raise ValueError("Unknown checkpoint cohort")
    matches = [r for r in read_rows(base/"checkpoint_manifest.csv")
               if r["layout"] == layout and int(r["seed"]) == seed and r["scope"] == export_scope]
    if len(matches) != 1:
        raise ValueError("Missing or duplicate primary checkpoint export")
    rec = matches[0]
    cp = (project/rec["checkpoint_path"]).resolve()
    expected = archive_dir/"checkpoints"/f"seed_{seed}"/"checkpoint_000417"
    if cp != expected or (checkpoint is not None and Path(checkpoint).resolve() != cp):
        raise ValueError("Export checkpoint path mismatch")
    run = cp.parent
    if export_scope == "supplementary":
        source = json.loads((archive_dir/"source_archive.json").read_text())
        if source["sha256"] != rec["archive_sha256"] or source["fingerprint"] != rec["fingerprint"] or source["upstream_commit"] != cfg["environment"]["upstream_commit"] or source["project_commit"] != cfg["checkpoint_inventory"]["self_play"]["project_commit"] or source["metrics_rows"] != 417:
            raise ValueError("Supplementary source archive provenance mismatch")
    else:
        source = [r for r in read_rows(base/"summary/source_archives.csv") if r["layout"] == layout]
        if len(source) != 1 or source[0]["sha256"] != rec["archive_sha256"]:
            raise ValueError("Export source archive digest mismatch")
    originals = [r for r in read_rows(archive_dir/"experiment_manifest.csv")
                 if r["layout"] == layout and int(r["seed"]) == seed and r["method"] == "self_play"]
    if len(originals) != 1:
        raise ValueError("Missing or duplicate original completion record")
    original = originals[0]
    if original["status"] != "completed" or original["fingerprint"] != rec["fingerprint"] or int(original["iteration"]) != int(rec["iteration"]) or int(original["timesteps"]) != int(rec["environment_steps"]):
        raise ValueError("Export and original completion record mismatch")
    if Path(original["checkpoint"]).name != cp.name or (run/"latest_checkpoint.txt").read_text().strip() != cp.name:
        raise ValueError("Final checkpoint name mismatch")
    # All files in this export, including the two config JSONs and RLlib metadata.
    prefix = run.relative_to(project).as_posix()+"/"
    checks = [r for r in read_rows(base/"checkpoint_sha256.csv") if r["path"].startswith(prefix)]
    actual = {p.relative_to(project).as_posix() for p in run.rglob("*") if p.is_file()}
    expected_files = {r["path"] for r in checks}
    if len(checks) != len(expected_files) or not checks or actual != expected_files:
        raise ValueError("Checkpoint export file inventory mismatch")
    for r in checks:
        p = (project/r["path"]).resolve()
        if not p.is_relative_to(run) or p.stat().st_size != int(r["size_bytes"]) or sha256_file(p) != r["sha256"]:
            raise ValueError("Export file digest/size mismatch: "+r["path"])
    # In-memory translation of the archived completion row to the relocated path;
    # no synthetic training state is written to disk.
    state = {"status": original["status"], "fingerprint": original["fingerprint"],
             "iteration": int(original["iteration"]), "timesteps": int(original["timesteps"]),
             "checkpoint": cp.name}
    selected, _, resolved = validate_run(run, cfg, layout, seed, cp, _manifest_state=state)
    evidence = {"source": "committed_checkpoint_export", "source_archive_sha256": rec["archive_sha256"],
                "original_completion": original, "export_manifest_record": rec,
                "verified_files": len(checks), "policy_sha256": sha256_file(cp/"policies/ppo/policy_state.pkl")}
    return selected, evidence, resolved
