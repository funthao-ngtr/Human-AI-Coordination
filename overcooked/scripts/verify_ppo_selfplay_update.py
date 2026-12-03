#!/usr/bin/env python3
"""Verify a trained Overcooked PPO Self-play checkpoint can update and restore.

Run inside the same Python environment used for the original Overcooked-AI
implementation. This diagnostic resumes an existing checkpoint, performs one
additional PPO iteration, saves a new checkpoint, and verifies restoration.
It does not claim that one iteration demonstrates learning quality.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import dill
import numpy as np


def load_params(checkpoint: Path):
    config_path = checkpoint.parent / "config.pkl"
    if not config_path.is_file():
        raise FileNotFoundError(
            f"Missing config.pkl beside checkpoint: {config_path}"
        )
    with config_path.open("rb") as handle:
        return dill.load(handle)


def snapshot_policy(policy):
    weights = policy.get_weights()
    return {key: np.array(value, copy=True) for key, value in weights.items()}


def compare_weights(before, after):
    if before.keys() != after.keys():
        raise AssertionError("Policy weight keys changed during training")
    changed = []
    total_delta = 0.0
    for key in before:
        if before[key].shape != after[key].shape:
            raise AssertionError(f"Weight shape changed for {key}")
        delta = float(np.max(np.abs(after[key] - before[key]))) if before[key].size else 0.0
        total_delta += float(np.sum(np.abs(after[key] - before[key])))
        if not np.array_equal(before[key], after[key]):
            changed.append(key)
    return changed, total_delta


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True, type=Path,
                        help="Existing RLlib checkpoint directory (checkpoint_XXXXXX)")
    parser.add_argument("--repo-root", type=Path, default=None,
                        help="Overcooked-AI repository root; defaults to OVERCOOKED_REPO_ROOT")
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="Directory in which the verification checkpoint will be saved")
    args = parser.parse_args()

    checkpoint = args.checkpoint.expanduser().resolve()
    if not checkpoint.is_dir():
        raise FileNotFoundError(f"Checkpoint directory not found: {checkpoint}")

    repo_root = args.repo_root or (
        Path(os.environ["OVERCOOKED_REPO_ROOT"])
        if os.getenv("OVERCOOKED_REPO_ROOT")
        else Path("/kaggle/working/overcooked_ai")
    )
    repo_root = repo_root.expanduser().resolve()
    sys.path.insert(0, str(repo_root / "src"))

    from human_aware_rl.rllib.rllib import (
        load_trainer,
        save_trainer,
    )

    params = load_params(checkpoint)
    args.output_dir.expanduser().resolve().mkdir(parents=True, exist_ok=True)

    trainer = None
    restored = None
    try:
        print(f"Loading checkpoint: {checkpoint}", flush=True)
        trainer = load_trainer(str(checkpoint), true_num_workers=False)

        policy_ids = list(trainer.config["multiagent"]["policies"].keys())
        if policy_ids != ["ppo"]:
            raise AssertionError(f"Expected one shared PPO policy, got {policy_ids}")

        mapping_fn = trainer.config["multiagent"]["policy_mapping_fn"]
        mapped_ids = {
            agent_id: mapping_fn(agent_id, None, None)
            for agent_id in ("ppo_0", "ppo_1")
        }
        print(f"Policy IDs: {policy_ids}", flush=True)
        print(f"Agent-to-policy mapping: {mapped_ids}", flush=True)
        if mapped_ids != {"ppo_0": "ppo", "ppo_1": "ppo"}:
            raise AssertionError(f"Agents do not share PPO policy: {mapped_ids}")

        policy = trainer.get_policy("ppo")
        before = snapshot_policy(policy)

        result = trainer.train()
        after = snapshot_policy(policy)
        changed, total_delta = compare_weights(before, after)
        if not changed:
            raise AssertionError("No PPO policy weights changed after trainer.train()")

        print("UPDATE PASS", flush=True)
        print(f"Changed tensors: {len(changed)}/{len(before)}", flush=True)
        print(f"Total absolute weight delta: {total_delta:.8g}", flush=True)
        print(f"Training iteration: {result.get('training_iteration')}", flush=True)
        print(f"Timesteps total: {result.get('timesteps_total')}", flush=True)
        print(f"Episode reward mean: {result.get('episode_reward_mean')}", flush=True)

        save_path = save_trainer(
            trainer, params, path=str(args.output_dir.expanduser().resolve())
        )
        print(f"Saved verification checkpoint: {save_path}", flush=True)

        expected = snapshot_policy(trainer.get_policy("ppo"))
        trainer.stop()
        trainer = None

        restored = load_trainer(save_path, true_num_workers=False)
        actual = snapshot_policy(restored.get_policy("ppo"))
        if expected.keys() != actual.keys() or any(
            not np.array_equal(expected[key], actual[key]) for key in expected
        ):
            raise AssertionError("Restored policy weights do not match saved weights")

        print("RESTORE PASS: restored PPO weights exactly match saved weights", flush=True)
        print("OVERALL PASS: shared policy, PPO update, checkpoint save and restore", flush=True)
    finally:
        if trainer is not None:
            trainer.stop()
        if restored is not None:
            restored.stop()
        try:
            import ray
            if ray.is_initialized():
                ray.shutdown()
        except Exception:
            pass


if __name__ == "__main__":
    main()
