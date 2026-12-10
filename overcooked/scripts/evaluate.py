#!/usr/bin/env python3
"""Evaluate Overcooked PPO checkpoints or an independent BC/HProxy baseline.

Run from the Overcooked repository root using the repository's compatible
Python/Ray environment, e.g. the project's .venv/bin/python.

The checkpoint argument must point to checkpoint_XXXXXX. The script creates
the adapter directory expected by this repository's load_agent_pair loader.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import shutil
import statistics
import sys
import tempfile
import time
import math
import hashlib
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from evaluation_inventory import validate_run, canonical_layout


LAYOUTS = {
    "cramped_room",
    "asymmetric_advantages",
    "coordination_ring",
    "forced_coordination",
    "counter_circuit_o_1order",
}
CSV_FIELDS = [
    "method", "partner", "player_order", "partner_model", "partner_sha256", "bc_model", "bc_sha256", "mode", "layout", "training_seed", "evaluation_seed",
    "episode", "checkpoint", "horizon", "episode_length", "reached_horizon",
    "episode_return", "sparse_reward", "shaped_reward", "soups_delivered",
    "soup_event_key", "episode_info_available", "runtime_seconds",
]
ERROR_FIELDS = [
    "method", "partner", "player_order", "partner_model", "partner_sha256", "bc_model", "bc_sha256", "mode", "layout", "training_seed", "evaluation_seed",
    "episode", "checkpoint", "exception",
]


def scalar(value: Any) -> Any:
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass
    return value


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    try:
        import tensorflow as tf
        tf.random.set_seed(seed)
    except Exception:
        # TensorFlow is used by the repository's BC stack; seeding it is
        # best-effort and should not prevent PPO-SP evaluation.
        pass


def first_episode_info(result: dict) -> dict:
    infos = result.get("ep_infos", [])
    if infos is None or len(infos) == 0:
        return {}
    info = infos[0]
    if isinstance(info, (list, tuple, np.ndarray)):
        info = info[-1] if len(info) else {}
    if isinstance(info, dict):
        # Some versions wrap the terminal payload under "episode".
        nested = info.get("episode")
        return nested if isinstance(nested, dict) else info
    return {}


def count_soup_deliveries(info: dict, event_key: str) -> int | None:
    game_stats = info.get("ep_game_stats")
    if not isinstance(game_stats, dict) or event_key not in game_stats:
        return None
    per_player = game_stats[event_key]
    if isinstance(per_player, (list, tuple, np.ndarray)):
        total = 0
        for player_events in per_player:
            if isinstance(player_events, (list, tuple, np.ndarray)):
                total += len(player_events)
            elif player_events is not None:
                # Unexpected schema: do not guess a count.
                return None
        return total
    return None


def append_rows(path: Path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        if write_header:
            writer.writeheader()
        writer.writerows(rows)


def summarize(rows: list[dict]) -> dict:
    def vals(key):
        return [float(r[key]) for r in rows if r.get(key) not in (None, "")]

    summary = {}
    for key in ("episode_return", "sparse_reward", "shaped_reward",
                "episode_length", "soups_delivered"):
        xs = vals(key)
        summary[f"{key}_mean"] = statistics.mean(xs) if xs else None
        summary[f"{key}_sd"] = statistics.stdev(xs) if len(xs) >= 2 else None
        summary[f"{key}_se"] = (
            statistics.stdev(xs) / (len(xs) ** 0.5) if len(xs) >= 2 else None
        )
    summary["n_valid"] = len(rows)
    summary["n_failed"] = 0
    return summary


def model_hash(path):
    h = hashlib.sha256()
    for name in ("model.keras", "metadata.pickle"):
        with (path/name).open("rb") as f:
            for chunk in iter(lambda: f.read(1048576), b""):
                h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("overcooked/configs/evaluation_config.yaml"))
    parser.add_argument("--method", choices=("ppo_self_play", "ppo_bc", "bc_baseline"), required=True)
    parser.add_argument("--checkpoint", type=Path,
                        help="Path to checkpoint_XXXXXX, not the run directory.")
    parser.add_argument("--layout", choices=sorted(LAYOUTS), required=True)
    parser.add_argument("--training-seed", type=int,
                        help="Verified training seed from the training config/manifest.")
    parser.add_argument("--episodes", type=int, default=None)
    parser.add_argument("--evaluation-seed", type=int, default=None)
    parser.add_argument("--player-order", choices=("ppo_first", "partner_first", "bc_first"), default="ppo_first")
    parser.add_argument("--partner", choices=("ppo", "hproxy"), required=True)
    parser.add_argument("--hproxy-model", type=Path)
    parser.add_argument("--bc-model", type=Path, help="Independent human-training BC model for bc_baseline")
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--mode", choices=("smoke", "pilot", "formal"), default="smoke")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--error-output", type=Path, default=None)
    parser.add_argument("--summary-output", type=Path, default=None)
    args = parser.parse_args()

    config_path = args.config.resolve()
    if not config_path.is_file():
        raise FileNotFoundError(f"Config not found: {config_path}")
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    baseline = args.method == "bc_baseline"
    if baseline:
        if args.checkpoint is not None or args.training_seed is not None or args.bc_model is None or args.partner != "hproxy" or args.player_order not in ("bc_first", "partner_first"):
            parser.error("BC baseline requires --bc-model, --hproxy-model, --partner hproxy and bc_first/partner_first; no PPO checkpoint or seed")
    elif args.checkpoint is None or args.training_seed is None or args.bc_model is not None or args.player_order == "bc_first":
        parser.error("PPO evaluation requires checkpoint and training seed, not --bc-model or bc_first")
    horizon = int(cfg["environment"]["horizon"])
    episodes = int(args.episodes if args.episodes is not None else (cfg["evaluation"]["rollouts_per_checkpoint"] if args.mode == "formal" else cfg["evaluation"][args.mode + "_episodes"]))
    if args.mode == "formal" and (episodes != cfg["evaluation"]["rollouts_per_checkpoint"] or (not baseline and args.training_seed not in cfg["evaluation"]["training_seeds"]) or not cfg["resource_policy"]["formal_batch_approved"]):
        raise ValueError("Formal run requires approved settings, configured seed and rollout count")
    base_eval_seed = int(
        args.evaluation_seed if args.evaluation_seed is not None
        else cfg["evaluation"]["evaluation_seed_base"]
    )
    if args.mode == "formal" and base_eval_seed != cfg["evaluation"]["evaluation_seed_base"]:
        raise ValueError("Formal evaluation seed base is fixed")
    event_key = cfg["evaluation"].get("soup_event_key", "soup_delivery")
    old_dynamics = bool(cfg["environment"].get("old_dynamics", True))

    if episodes < 1 or horizon < 1:
        raise ValueError("episodes and horizon must be positive")
    checkpoint = args.checkpoint.resolve() if not baseline else ""
    if not baseline:
        if not checkpoint.is_dir() or not (checkpoint / "rllib_checkpoint.json").is_file() or not (checkpoint / "algorithm_state.pkl").is_file():
            raise FileNotFoundError(f"Invalid RLlib checkpoint directory: {checkpoint}")
        source_config = checkpoint.parent / "config.pkl"
        if not source_config.is_file():
            raise FileNotFoundError(
                f"Expected repository trainer config beside checkpoint: {source_config}"
            )

    method_name = cfg["methods"][args.method]["display_name"]
    partner = args.partner
    if (args.method, partner) not in {("ppo_self_play","ppo"), ("ppo_self_play","hproxy"), ("ppo_bc","hproxy"), ("bc_baseline","hproxy")}:
        raise ValueError("Unsupported method/partner")
    order = "symmetric" if partner == "ppo" else args.player_order
    if args.method == "ppo_self_play":
        run = next((p for p in checkpoint.parents if (p/"session_state.json").is_file()), None)
        if run is None:
            raise ValueError("Use the original rllib_reference 5M run tree, not an isolated checkpoint export")
        validate_run(run, cfg, args.layout, args.training_seed, checkpoint)
    if args.mode == "formal" and args.method == "ppo_bc":
        raise ValueError("PPO-BC formal provenance gate pending teammate's checkpoint schema")
    repo_root = args.repo_root.resolve()
    if subprocess.check_output(["git","rev-parse","HEAD"],cwd=repo_root,text=True).strip() != cfg["environment"]["upstream_commit"]:
        raise ValueError("Upstream commit mismatch")
    sys.path.insert(0, str(repo_root / "src"))
    from human_aware_rl.rllib.rllib import load_trainer, get_agent_from_trainer, RlLibAgent, AgentPair
    from overcooked_ai_py.agents.benchmarking import AgentEvaluator
    import dill
    import ray
    if not baseline:
        with source_config.open("rb") as f:
            params = dill.load(f)
        mdp_params = params["environment_params"]["mdp_params"]
        if mdp_params["layout_name"] != args.layout or mdp_params.get("old_dynamics", False) != old_dynamics:
            raise ValueError("Checkpoint layout/dynamics mismatch")
        # Upstream removes the seeds list before invoking each training run.
        actual_seed = params["training_params"].get("seed")
        if actual_seed != args.training_seed:
            raise ValueError(f"Training seed mismatch: {actual_seed!r} != {args.training_seed}")
        if args.method == "ppo_self_play":
            if params["model_params"]["SIZE_HIDDEN_LAYERS"] != 64 or params["training_params"]["train_batch_size"] != 12000:
                raise ValueError("Serialized PPO config does not match RLlib Reference 5M")
            if any(float(v) != 0 for _, v in params["environment_params"]["multi_agent_params"]["bc_schedule"]):
                raise ValueError("Self-play config contains BC schedule")
    partner_model = ""
    partner_sha256 = ""
    if partner == "hproxy":
        if args.hproxy_model is None:
            raise ValueError("HProxy requires a separately verified held-out model directory")
        proxy = args.hproxy_model.resolve()
        partner_model = str(proxy)
        h = hashlib.sha256()
        for name in ("model.keras", "metadata.pickle"):
            with (proxy/name).open("rb") as f:
                for chunk in iter(lambda: f.read(1048576), b""):
                    h.update(chunk)
        partner_sha256 = h.hexdigest()
    elif args.hproxy_model is not None:
        raise ValueError("HProxy path supplied for non-HProxy pairing")
    bc_model = str(args.bc_model.resolve()) if baseline else ""
    bc_sha256 = model_hash(Path(bc_model)) if baseline else ""
    if baseline and (bc_model == partner_model or bc_sha256 == partner_sha256):
        raise ValueError("BC and HProxy must be distinct models; verify disjoint human data separately")
    identity = dict(bc_model=bc_model, bc_sha256=bc_sha256, method=method_name, partner=partner, player_order=order,
        partner_model=partner_model, partner_sha256=partner_sha256, mode=args.mode,
        layout=args.layout, training_seed=args.training_seed, checkpoint=str(checkpoint))
    output = args.output or Path(cfg["outputs"]["episode_csv"])
    error_output = args.error_output or Path(cfg["outputs"]["error_csv"])
    summary_output = args.summary_output or Path(cfg["outputs"]["summary_csv"])
    if len({p.resolve() for p in (output,error_output,summary_output)}) != 3:
        raise ValueError("Output paths must be distinct")
    for p in (output,error_output,summary_output):
        if p.exists():
            raise FileExistsError(f"Use fresh per-cell output paths: {p}")
    seed_everything(base_eval_seed)
    if not baseline:
        ray.init(num_cpus=2, include_dashboard=False, ignore_reinit_error=True)

    # load_trainer() expects config.pkl one directory above save_path and
    # checkpoint_* directories inside save_path. The adapter recreates that
    # expected layout without modifying the original checkpoint.
    adapter_root = None
    if not baseline:
        adapter_root = Path(tempfile.mkdtemp(prefix="overcooked_eval_adapter_"))
        restore_dir = adapter_root / "checkpoints"
        restore_dir.mkdir(parents=True)
        shutil.copy2(source_config, adapter_root / "config.pkl")
        linked_checkpoint = restore_dir / checkpoint.name
        linked_checkpoint.symlink_to(checkpoint, target_is_directory=True)

    trainer = None
    try:
        if baseline:
            from human_aware_rl.imitation.behavior_cloning_tf2 import BehaviorCloningPolicy, _get_base_ae, load_bc_model
            model, bc_params = load_bc_model(bc_model)
            proxy_net, proxy_params = load_bc_model(str(proxy))
            for params_ in (bc_params, proxy_params):
                if canonical_layout(params_["mdp_params"]["layout_name"]) != args.layout:
                    raise ValueError("BC/HProxy layout mismatch")
            # Same featurization convention as upstream evaluate_hp_bc.
            base_env = _get_base_ae(bc_params).env
            bc_index = 0 if order == "bc_first" else 1
            bc_agent = RlLibAgent(BehaviorCloningPolicy.from_model(model, bc_params, stochastic=True),
                                  bc_index, base_env.featurize_state_mdp)
            hp_agent = RlLibAgent(BehaviorCloningPolicy.from_model(proxy_net, proxy_params, stochastic=True),
                                  1-bc_index, base_env.featurize_state_mdp)
            agent_pair = AgentPair(bc_agent, hp_agent) if bc_index == 0 else AgentPair(hp_agent, bc_agent)
        else:
            trainer = load_trainer(str(restore_dir))
            ppo_index = 1 if order == "partner_first" else 0
            ppo_agent = get_agent_from_trainer(trainer, "ppo", ppo_index)
            if args.method == "ppo_self_play" and set(trainer.config["multiagent"]["policies"]) != {"ppo"}:
                raise ValueError("Restored trainer is not shared-policy PPO Self-play")
            if ppo_agent.policy is None:
                raise ValueError("Missing PPO policy")
            if partner == "hproxy":
                from human_aware_rl.imitation.behavior_cloning_tf2 import BehaviorCloningPolicy, _get_base_ae, load_bc_model
                model, proxy_params = load_bc_model(str(proxy))
                if canonical_layout(proxy_params["mdp_params"]["layout_name"]) != args.layout:
                    raise ValueError("HProxy layout mismatch")
                proxy_env = _get_base_ae(proxy_params).env
                proxy_policy = BehaviorCloningPolicy.from_model(model, proxy_params, stochastic=True)
                other = RlLibAgent(proxy_policy, 1-ppo_index, proxy_env.featurize_state_mdp)
            else:
                other = get_agent_from_trainer(trainer, partner, 1-ppo_index)
            agent_pair = AgentPair(ppo_agent, other) if ppo_index == 0 else AgentPair(other, ppo_agent)
        evaluator = AgentEvaluator.from_layout_name(
            mdp_params={"layout_name": args.layout, "old_dynamics": old_dynamics},
            env_params={"horizon": horizon},
        )
    except BaseException:
        if trainer is not None:
            trainer.stop()
        if ray.is_initialized():
            ray.shutdown()
        if adapter_root is not None:
            shutil.rmtree(adapter_root, ignore_errors=True)
        raise

    good_rows: list[dict] = []
    error_rows: list[dict] = []

    try:
        for episode_idx in range(episodes):
            eval_seed = base_eval_seed + episode_idx
            seed_everything(eval_seed)
            try:
                # Positional arguments match the repository helper's established usage.
                started = time.monotonic()
                result = evaluator.evaluate_agent_pair(agent_pair, 1, horizon, info=False)
                returns = result.get("ep_returns", [])
                lengths = result.get("ep_lengths", [])
                if len(returns) != 1 or len(lengths) != 1:
                    raise RuntimeError(
                        f"Expected one episode return; received {len(returns)}"
                    )
                info = first_episode_info(result)
                ep_return = scalar(returns[0])
                ep_length = scalar(lengths[0])
                if ep_length is None:
                    raise RuntimeError("Episode length was not returned by evaluator/info")
                sparse = scalar(info.get("ep_sparse_r"))
                shaped = scalar(info.get("ep_shaped_r"))
                soups = count_soup_deliveries(info, event_key)
                if int(ep_length) != horizon or not info or sparse is None or soups is None:
                    raise RuntimeError("Incomplete horizon or missing terminal metrics")
                if not math.isfinite(float(ep_return)) or not math.isclose(float(ep_return), float(sparse)) or not math.isclose(float(ep_return), sum(float(r) for r in result["ep_rewards"][0])):
                    raise RuntimeError("Sparse reward mismatch")
                good_rows.append({
                    **identity,
                    "runtime_seconds": time.monotonic()-started,
                    "method": method_name,
                    "partner": partner,
                    "layout": args.layout,
                    "training_seed": args.training_seed,
                    "evaluation_seed": eval_seed,
                    "episode": episode_idx + 1,
                    "checkpoint": str(checkpoint),
                    "horizon": horizon,
                    "episode_length": int(ep_length),
                    "reached_horizon": bool(int(ep_length) == horizon),
                    "episode_return": ep_return,
                    "sparse_reward": sparse,
                    "shaped_reward": shaped,
                    "soups_delivered": soups,
                    "soup_event_key": event_key,
                    "episode_info_available": bool(info),
                })
                print(
                    f"Episode {episode_idx + 1}/{episodes}: "
                    f"return={ep_return}, length={ep_length}, soups={soups}",
                    flush=True,
                )
            except Exception as exc:
                error_rows.append({
                    **identity,
                    "method": method_name,
                    "partner": partner,
                    "layout": args.layout,
                    "training_seed": args.training_seed,
                    "evaluation_seed": eval_seed,
                    "episode": episode_idx + 1,
                    "checkpoint": str(checkpoint),
                    "exception": repr(exc),
                })
                print(f"Episode {episode_idx + 1} FAILED: {exc!r}", flush=True)
    finally:
        # Release the restored trainer and temporary checkpoint adapter.
        if trainer is not None:
            trainer.stop()
        if ray.is_initialized():
            ray.shutdown()
        if adapter_root is not None:
            shutil.rmtree(adapter_root, ignore_errors=True)

    append_rows(output, CSV_FIELDS, good_rows)
    append_rows(error_output, ERROR_FIELDS, error_rows)

    summary = {
        "method": method_name,
        "partner": partner,
        "layout": args.layout,
        "training_seed": args.training_seed,
        "checkpoint": str(checkpoint),
        "horizon": horizon,
        **identity,
        "requested_episodes": episodes,
        **summarize(good_rows),
    }
    summary["n_failed"] = len(error_rows)
    summary_output.parent.mkdir(parents=True, exist_ok=True)
    summary_exists = summary_output.exists() and summary_output.stat().st_size > 0
    with summary_output.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary.keys()), extrasaction="ignore")
        if not summary_exists:
            writer.writeheader()
        writer.writerow(summary)

    print(f"Episode results: {output.resolve()}")
    print(f"Error log: {error_output.resolve()}")
    print(f"Cell summary: {summary_output.resolve()}")
    print(f"Valid episodes: {len(good_rows)}; failed episodes: {len(error_rows)}")
    return 0 if len(good_rows) == episodes else 2


if __name__ == "__main__":
    raise SystemExit(main())
