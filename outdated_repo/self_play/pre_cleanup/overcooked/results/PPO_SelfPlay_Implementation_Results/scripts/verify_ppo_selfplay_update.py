#!/usr/bin/env python3
"""Verify PPO Self-play policy sharing, one PPO update, and checkpoint restore.

This diagnostic resumes a prior RLlib checkpoint, runs one additional PPO
iteration, saves a fresh checkpoint, and verifies that its policy weights
restore exactly. One iteration is an implementation test, not a learning
quality or paper-reproduction result.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import dill
import numpy as np


def find_config(checkpoint: Path) -> Path:
    for parent in (checkpoint.parent, *checkpoint.parents):
        candidate = parent / "config.pkl"
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(
        f"Could not find config.pkl in checkpoint ancestors of {checkpoint}"
    )


def snapshot_policy(policy):
    return {
        key: np.array(value, copy=True)
        for key, value in policy.get_weights().items()
    }


def compare_weights(before, after):
    if before.keys() != after.keys():
        raise AssertionError("Policy weight keys changed during training")
    changed = []
    total_delta = 0.0
    for key in before:
        if before[key].shape != after[key].shape:
            raise AssertionError(f"Weight shape changed for {key}")
        total_delta += float(np.sum(np.abs(after[key] - before[key])))
        if not np.array_equal(before[key], after[key]):
            changed.append(key)
    return changed, total_delta


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True, type=Path,
                        help="Existing RLlib checkpoint directory, e.g. checkpoint_000002")
    parser.add_argument("--repo-root", type=Path, default=None)
    parser.add_argument("--output-dir", required=True, type=Path)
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
        TrainingCallbacks,
        gen_trainer_from_params,
    )

    # Match the Ray 2.2 callback compatibility fix used by the existing launcher.
    def compatible_on_train_result(
        self, trainer=None, result=None, algorithm=None, **kwargs
    ):
        runner = trainer if trainer is not None else algorithm
        if runner is None or result is None:
            raise TypeError("Ray callback did not provide runner/result")
        timestep = result["timesteps_total"]
        runner.workers.foreach_worker(
            lambda worker: worker.foreach_env(
                lambda env: env.anneal_reward_shaping_factor(timestep)
            )
        )
        runner.workers.foreach_worker(
            lambda worker: worker.foreach_env(
                lambda env: env.anneal_bc_factor(timestep)
            )
        )

    TrainingCallbacks.on_train_result = compatible_on_train_result

    config_path = find_config(checkpoint)
    with config_path.open("rb") as handle:
        params = dill.load(handle)

    output_dir = args.output_dir.expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    trainer = None
    restored = None
    try:
        print(f"Config: {config_path}", flush=True)
        print(f"Restoring existing checkpoint: {checkpoint}", flush=True)

        # Construct a compatible trainer from the saved experiment parameters.
        # Use one local worker and CPU for this diagnostic to reduce overhead.
        params["training_params"]["num_workers"] = 0
        params["training_params"]["num_gpus"] = 0
        trainer = gen_trainer_from_params(params)
        trainer.restore(str(checkpoint))

        policy_ids = list(trainer.config["multiagent"]["policies"].keys())
        if policy_ids != ["ppo"]:
            raise AssertionError(f"Expected exactly one shared PPO policy, got {policy_ids}")

        mapping_fn = trainer.config["multiagent"]["policy_mapping_fn"]
        mapped = {
            agent_id: mapping_fn(agent_id, None, None)
            for agent_id in ("ppo_0", "ppo_1")
        }
        print(f"Policy IDs: {policy_ids}", flush=True)
        print(f"Agent-to-policy mapping: {mapped}", flush=True)
        if mapped != {"ppo_0": "ppo", "ppo_1": "ppo"}:
            raise AssertionError(f"Agents do not share the same PPO policy: {mapped}")

        before = snapshot_policy(trainer.get_policy("ppo"))
        result = trainer.train()
        after = snapshot_policy(trainer.get_policy("ppo"))
        changed, total_delta = compare_weights(before, after)
        if not changed:
            raise AssertionError("No PPO policy tensors changed after one train() iteration")

        print("UPDATE PASS", flush=True)
        print(f"Changed tensors: {len(changed)}/{len(before)}", flush=True)
        print(f"Total absolute weight delta: {total_delta:.8g}", flush=True)
        print(f"Training iteration: {result.get('training_iteration')}", flush=True)
        print(f"Timesteps total: {result.get('timesteps_total')}", flush=True)
        print(f"Episode reward mean: {result.get('episode_reward_mean')}", flush=True)

        saved_checkpoint = trainer.save(str(output_dir))
        saved_path = getattr(saved_checkpoint, "checkpoint", saved_checkpoint)
        saved_path = str(saved_path)
        print(f"Saved verification checkpoint: {saved_path}", flush=True)
        expected = snapshot_policy(trainer.get_policy("ppo"))

        trainer.stop()
        trainer = None

        # Rebuild from the same saved experiment parameters, then restore.
        restored = gen_trainer_from_params(params)
        restored.restore(saved_path)
        actual = snapshot_policy(restored.get_policy("ppo"))
        if expected.keys() != actual.keys() or any(
            not np.array_equal(expected[key], actual[key]) for key in expected
        ):
            raise AssertionError("Restored policy weights differ from saved weights")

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
