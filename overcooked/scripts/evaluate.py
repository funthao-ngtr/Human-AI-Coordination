#!/usr/bin/env python3
"""Evaluate Overcooked PPO Self-play or PPO-BC checkpoints.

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
from pathlib import Path
from typing import Any

import numpy as np
import yaml


LAYOUTS = {
    "cramped_room",
    "asymmetric_advantages",
    "coordination_ring",
    "forced_coordination",
    "counter_circuit_o_1order",
}
CSV_FIELDS = [
    "method", "partner", "layout", "training_seed", "evaluation_seed",
    "episode", "checkpoint", "horizon", "episode_length", "reached_horizon",
    "episode_return", "sparse_reward", "shaped_reward", "soups_delivered",
    "soup_event_key", "episode_info_available",
]
ERROR_FIELDS = [
    "method", "partner", "layout", "training_seed", "evaluation_seed",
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
    infos = result.get("ep_infos") or []
    if not infos:
        return {}
    info = infos[0]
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
    if isinstance(per_player, (list, tuple)):
        total = 0
        for player_events in per_player:
            if isinstance(player_events, (list, tuple)):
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("overcooked/configs/evaluation_config.yaml"))
    parser.add_argument("--method", choices=("ppo_self_play", "ppo_bc"), required=True)
    parser.add_argument("--checkpoint", type=Path, required=True,
                        help="Path to checkpoint_XXXXXX, not the run directory.")
    parser.add_argument("--layout", choices=sorted(LAYOUTS), required=True)
    parser.add_argument("--training-seed", type=int, required=True,
                        help="Verified training seed from the training config/manifest.")
    parser.add_argument("--episodes", type=int, default=None)
    parser.add_argument("--evaluation-seed", type=int, default=None)
    parser.add_argument("--player-order", choices=("ppo_first", "bc_first"), default="ppo_first")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--error-output", type=Path, default=None)
    parser.add_argument("--summary-output", type=Path, default=None)
    args = parser.parse_args()

    config_path = args.config.resolve()
    if not config_path.is_file():
        raise FileNotFoundError(f"Config not found: {config_path}")
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    horizon = int(cfg["environment"]["horizon"])
    episodes = int(args.episodes or cfg["evaluation"]["rollouts_per_checkpoint"])
    base_eval_seed = int(
        args.evaluation_seed if args.evaluation_seed is not None
        else cfg["evaluation"]["evaluation_seed_base"]
    )
    event_key = cfg["evaluation"].get("soup_event_key", "soup_delivery")
    old_dynamics = bool(cfg["environment"].get("old_dynamics", True))

    if episodes < 1 or horizon < 1:
        raise ValueError("episodes and horizon must be positive")
    checkpoint = args.checkpoint.resolve()
    if not checkpoint.is_dir() or not (checkpoint / "rllib_checkpoint.json").is_file():
        raise FileNotFoundError(f"Invalid RLlib checkpoint directory: {checkpoint}")
    source_config = checkpoint.parent / "config.pkl"
    if not source_config.is_file():
        raise FileNotFoundError(
            f"Expected repository trainer config beside checkpoint: {source_config}"
        )

    method_name = cfg["methods"][args.method]["display_name"]
    partner = cfg["methods"][args.method]["partner"]
    if args.method == "ppo_self_play":
        policy_ids = ("ppo", "ppo")
    else:
        policy_ids = (
            ("ppo", "bc") if args.player_order == "ppo_first"
            else ("bc", "ppo")
        )

    repo_root = Path(__file__).resolve().parents[2]
    src_dir = repo_root / "src"
    if src_dir.exists():
        sys.path.insert(0, str(src_dir))

    from human_aware_rl.rllib.rllib import load_agent_pair
    from overcooked_ai_py.agents.benchmarking import AgentEvaluator

    # load_trainer() expects config.pkl one directory above save_path and
    # checkpoint_* directories inside save_path. The adapter recreates that
    # expected layout without modifying the original checkpoint.
    adapter_root = Path(tempfile.mkdtemp(prefix="overcooked_eval_adapter_"))
    restore_dir = adapter_root / "checkpoints"
    restore_dir.mkdir(parents=True)
    shutil.copy2(source_config, adapter_root / "config.pkl")
    linked_checkpoint = restore_dir / checkpoint.name
    linked_checkpoint.symlink_to(checkpoint, target_is_directory=True)

    print(f"Restoring {method_name} from {checkpoint}", flush=True)
    print(f"Policy pair: {policy_ids[0]} / {policy_ids[1]}", flush=True)
    agent_pair = load_agent_pair(str(restore_dir), policy_ids[0], policy_ids[1])

    evaluator = AgentEvaluator.from_layout_name(
        mdp_params={"layout_name": args.layout, "old_dynamics": old_dynamics},
        env_params={"horizon": horizon},
    )

    output = args.output or Path(cfg["outputs"]["episode_csv"])
    error_output = args.error_output or Path(cfg["outputs"]["error_csv"])
    summary_output = args.summary_output or Path(cfg["outputs"]["summary_csv"])

    good_rows: list[dict] = []
    error_rows: list[dict] = []

    try:
        for episode_idx in range(episodes):
            eval_seed = base_eval_seed + episode_idx
            seed_everything(eval_seed)
            try:
                # Positional arguments match the repository helper's established usage.
                result = evaluator.evaluate_agent_pair(agent_pair, 1, horizon)
                returns = result.get("ep_returns", [])
                lengths = result.get("ep_lengths", [])
                if len(returns) != 1:
                    raise RuntimeError(
                        f"Expected one episode return; received {len(returns)}"
                    )
                info = first_episode_info(result)
                ep_return = scalar(returns[0])
                ep_length = scalar(lengths[0]) if lengths else info.get("ep_length")
                if ep_length is None:
                    raise RuntimeError("Episode length was not returned by evaluator/info")
                sparse = scalar(info.get("ep_sparse_r", ep_return))
                shaped = scalar(info.get("ep_shaped_r"))
                soups = count_soup_deliveries(info, event_key)
                good_rows.append({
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
        # load_agent_pair returns an AgentPair rather than the trainer handle.
        # Do not delete the adapter until all evaluation episodes have ended.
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
    return 0 if good_rows else 2


if __name__ == "__main__":
    raise SystemExit(main())
