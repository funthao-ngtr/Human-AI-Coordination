#!/usr/bin/env python3
"""Launcher for the original Overcooked-AI PPO Self-play implementation."""

import argparse
import os
import runpy
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=None)
    parser.add_argument("--mode", choices=["smoke", "train"], default="smoke")
    parser.add_argument("--layout", default="cramped_room")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--iterations", type=int, default=None)
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--gpus", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--minibatch-size", type=int, default=None)
    parser.add_argument("--save-freq", type=int, default=None)
    parser.add_argument("--results-dir", type=Path, default=None)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    # Locate the original Overcooked-AI repository.
    if args.repo_root is not None:
        root = args.repo_root.expanduser().resolve()
    elif os.getenv("OVERCOOKED_REPO_ROOT"):
        root = Path(os.environ["OVERCOOKED_REPO_ROOT"]).expanduser().resolve()
    else:
        candidates = [
            Path("/kaggle/working/overcooked_ai"),
            Path.home() / "Overcooked_Project/overcooked_ai-master",
        ]
        root = next(
            (p for p in candidates
             if (p / "src/human_aware_rl/ppo/ppo_rllib_client.py").is_file()),
            None,
        )
        if root is None:
            raise FileNotFoundError(
                "Cannot locate Overcooked-AI. Set --repo-root."
            )

    source = root / "src/human_aware_rl/ppo/ppo_rllib_client.py"
    if not source.is_file():
        raise FileNotFoundError(f"Original PPO source not found: {source}")

    sys.path.insert(0, str(root / "src"))

    # Compatibility patch verified in the previous Ray 2.2 smoke test.
    from human_aware_rl.rllib.rllib import TrainingCallbacks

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

    # Smoke settings reproduce the already-tested small run.
    if args.mode == "smoke":
        defaults = {
            "iterations": 2,
            "workers": 2,
            "gpus": 1,
            "batch_size": 800,
            "minibatch_size": 800,
            "save_freq": 1,
        }
    else:
        # Original upstream PPO defaults.
        defaults = {
            "iterations": 420,
            "workers": 30,
            "gpus": 1,
            "batch_size": 12000,
            "minibatch_size": 2000,
            "save_freq": 25,
        }

    iterations = args.iterations or defaults["iterations"]
    workers = args.workers if args.workers is not None else defaults["workers"]
    gpus = args.gpus if args.gpus is not None else defaults["gpus"]
    batch = args.batch_size or defaults["batch_size"]
    minibatch = args.minibatch_size or defaults["minibatch_size"]
    save_freq = args.save_freq or defaults["save_freq"]

    results_dir = (
        args.results_dir.expanduser().resolve()
        if args.results_dir
        else (Path.cwd() / "overcooked/results/ppo_selfplay").resolve()
    )
    results_dir.mkdir(parents=True, exist_ok=True)

    # Reuse the same architecture configuration as the model diagnostic.
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from overcooked.training.self_play.model import sacred_overrides

    sacred_args = [
        "with",
        f"training_params.num_gpus={gpus}",
        f"training_params.num_workers={workers}",
        f"training_params.train_batch_size={batch}",
        f"training_params.sgd_minibatch_size={minibatch}",
        f"num_training_iters={iterations}",
        f"save_freq={save_freq}",
        f"layout_name={args.layout}",
        f"seeds=[{args.seed}]",
        "verbose=" + ("True" if args.verbose else "False"),
        f"results_dir={results_dir}",
    ]

    sacred_args.extend(sacred_overrides())

    print("===== PPO SELF-PLAY LAUNCHER =====", flush=True)
    print(f"Original source: {source}", flush=True)
    print(f"Mode: {args.mode}", flush=True)
    print(f"Layout: {args.layout}", flush=True)
    print(f"Seed: {args.seed}", flush=True)
    print(f"Iterations: {iterations}", flush=True)
    print(f"Workers: {workers} | GPUs: {gpus}", flush=True)
    print(f"Batch: {batch} | Minibatch: {minibatch}", flush=True)
    print(f"Results: {results_dir}", flush=True)

    sys.argv = [str(source)] + sacred_args
    runpy.run_path(str(source), run_name="__main__")


if __name__ == "__main__":
    main()
