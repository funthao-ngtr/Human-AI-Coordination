
import os, sys, runpy
from pathlib import Path

root = Path("/kaggle/working/overcooked_ai")
sys.path.insert(0, str(root / "src"))

# Patch the actual callback class in the same Python process as the training script.
from human_aware_rl.rllib.rllib import TrainingCallbacks

def compatible_on_train_result(self, trainer=None, result=None, algorithm=None, **kwargs):
    runner = trainer if trainer is not None else algorithm
    if runner is None:
        raise TypeError("Ray callback did not provide trainer or algorithm")
    if result is None:
        raise TypeError("Ray callback did not provide result")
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
print("[PATCH] TrainingCallbacks.on_train_result supports Ray 2.2 algorithm keyword", flush=True)

sys.argv = [
    str(root / "src/human_aware_rl/ppo/ppo_rllib_client.py"),
    "with",
    "training_params.num_gpus=1",
    "training_params.num_workers=2",
    "training_params.train_batch_size=800",
    "training_params.sgd_minibatch_size=800",
    "num_training_iters=2",
    "save_freq=1",
    "layout_name=cramped_room",
    "verbose=False",
    "results_dir=/kaggle/working/overcooked_ppo_smoke/ray_results",
]
runpy.run_path(
    str(root / "src/human_aware_rl/ppo/ppo_rllib_client.py"),
    run_name="__main__"
)
