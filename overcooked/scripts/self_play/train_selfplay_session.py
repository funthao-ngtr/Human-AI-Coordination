"""Checkpointed single-experiment runner. No automatic external upload.
Use a trusted local checkpoint only. Run from the verified Ray 2.2 environment.
"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from overcooked.training.self_play.session_config import resolve, fingerprint, LAYOUTS
from overcooked.training.self_play.checkpoint_manager import write_json

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo-root", required=True, type=Path)
    p.add_argument("--output-root", required=True, type=Path)
    p.add_argument("--profile", required=True, choices=["resume_smoke","pilot_a","pilot_b","pilot_c","pilot_d","formal","shaping_recovery","paper_faithful"])
    p.add_argument("--layout", required=True, choices=LAYOUTS)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--max-hours", type=float, default=7)
    p.add_argument("--reserve-minutes", type=float, default=30)
    p.add_argument("--segment-iterations", type=int, default=None,
                   help="Optional cap on additional iterations, for interruption tests")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--isolated-team-shaping", action="store_true",
                   help="Explicitly authorize patching a dedicated upstream clone for paper_faithful only")
    a = p.parse_args()
    if not (0 < a.max_hours <= 7 and 0 <= a.reserve_minutes < a.max_hours*60):
        p.error("Use a budget <=7 hours with a valid reserve")
    if a.segment_iterations is not None and a.segment_iterations < 1:
        p.error("Invalid segment cap")
    started = time.monotonic()
    deadline = started + a.max_hours*3600 - a.reserve_minutes*60
    c = resolve(a.profile, a.layout, a.seed)
    repo = a.repo_root.resolve()
    sha = subprocess.check_output(["git","rev-parse","HEAD"],cwd=repo,text=True).strip()
    if sha != c["upstream_commit"]:
        raise RuntimeError("Upstream commit mismatch: "+sha)
    if c.get("team_shaping"):
        if not a.isolated_team_shaping:
            p.error("paper_faithful requires a dedicated upstream clone and --isolated-team-shaping")
        from overcooked.training.self_play.team_shaping import prepare_team_shaping
        prepare_team_shaping(repo, c["upstream_commit"])
    elif a.isolated_team_shaping:
        p.error("--isolated-team-shaping is only for paper_faithful")
    # Preserve the known upstream and record local modifications for exact resume.
    diff = subprocess.check_output(["git","diff","HEAD","--binary"],cwd=repo)
    import hashlib
    c["upstream_diff_sha256"] = hashlib.sha256(diff).hexdigest()
    project = Path(__file__).resolve().parents[3]
    c["project_commit"] = subprocess.check_output(["git","rev-parse","HEAD"],cwd=project,text=True).strip()
    c["project_diff_sha256"] = hashlib.sha256(subprocess.check_output(["git","diff","HEAD","--binary"],cwd=project)).hexdigest()
    run = (a.output_root/"self_play"/a.profile/a.layout/f"seed_{a.seed}").resolve()
    run.mkdir(parents=True, exist_ok=True)
    state_path = run/"session_state.json"
    config_path = run/"resolved_config.json"
    digest = fingerprint(c)
    if state_path.exists():
        state = json.loads(state_path.read_text())
        if not a.resume:
            raise RuntimeError("Run exists; use --resume or a different output root")
        if state["fingerprint"] != digest:
            raise RuntimeError("Configuration or source changed; refusing resume")
        if state["status"] == "completed":
            print("Already completed; skipping")
            return
        if not state.get("checkpoint"):
            raise RuntimeError("No durable checkpoint yet; preserve this run and restart in a new output root")
    else:
        if a.resume or any(run.iterdir()):
            raise RuntimeError("No valid state; refusing to overwrite existing run")
        state = dict(fingerprint=digest, status="initialized", iteration=0, timesteps=0, checkpoint=None)
        # JSON infinity is nonstandard: use string for the human-readable snapshot.
        snapshot = dict(c)
        if math.isinf(snapshot["shaping_horizon"]):
            snapshot["shaping_horizon"] = "inf"
        write_json(config_path,snapshot)
        write_json(state_path,state)
    sys.path.insert(0,str(repo/"src"))
    os.environ["RUN_ENV"]="production"
    import dill
    import ray
    from human_aware_rl.ppo import ppo_rllib_client as upstream
    from human_aware_rl.rllib.rllib import TrainingCallbacks, gen_trainer_from_params

    def anneal(trainer, steps):
        trainer.workers.foreach_worker(lambda w: w.foreach_env(lambda e: e.anneal_reward_shaping_factor(steps)))
        trainer.workers.foreach_worker(lambda w: w.foreach_env(lambda e: e.anneal_bc_factor(steps)))

    def callback(self, trainer=None, result=None, algorithm=None, **kwargs):
        anneal(trainer if trainer is not None else algorithm, result["timesteps_total"])
    TrainingCallbacks.on_train_result = callback

    # Sacred captures the original configuration; replace only the orchestration
    # function, not PPO's rollout, loss, optimizer, or policy implementation.
    segment = run/"segments"/time.strftime("%Y%m%dT%H%M%S",time.gmtime())
    segment.mkdir(parents=True,exist_ok=False)
    last_result = {}
    def segment_run(params):
        nonlocal last_result
        params["results_dir"] = str(segment/"ray")
        trainer = None
        previous = state["iteration"]
        if time.monotonic() >= deadline:
            raise RuntimeError("No usable session time remains")
        try:
            trainer = gen_trainer_from_params(params)
            if set(trainer.config["multiagent"]["policies"]) != {"ppo"}:
                raise RuntimeError("Not a shared Self-play policy")
            if c.get("team_shaping"):
                actual = trainer.config
                assert math.isclose(actual["lr"], c["lr"])
                assert actual.get("lr_schedule") is None
                assert actual["kl_coeff"] == 0.0
                assert set(actual["multiagent"]["policies_to_train"]) == {"ppo"}
                model = trainer.get_policy("ppo").config["model"]["custom_model_config"]
                assert model["SIZE_HIDDEN_LAYERS"] == 32
                ma = params["environment_params"]["multi_agent_params"]
                assert all(float(v) == 0 for _, v in ma["bc_schedule"])
                assert ma["reward_shaping_horizon"] == c["shaping_horizon"] and not ma["use_phi"]
                keys = ("lr", "lr_schedule", "kl_coeff", "gamma", "lambda", "clip_param", "grad_clip",
                        "vf_loss_coeff", "train_batch_size", "sgd_minibatch_size", "num_sgd_iter",
                        "num_workers", "framework", "entropy_coeff_schedule")
                snapshot = {k: actual.get(k) for k in keys}
                snapshot.update(model_params=model, policy_ids=["ppo"], team_shaping=True,
                                shaping_horizon=ma["reward_shaping_horizon"], bc_partner_enabled=False)
                write_json(run/"actual_rllib_config.json", snapshot)
            if state["checkpoint"]:
                checkpoint = (run/state["checkpoint"]).resolve()
                if not checkpoint.is_relative_to(run) or not (checkpoint/"algorithm_state.pkl").is_file():
                    raise RuntimeError("Missing or invalid checkpoint")
                trainer.restore(str(checkpoint))
                if trainer.iteration != previous:
                    raise RuntimeError("Restored iteration differs from saved state")
                anneal(trainer,state["timesteps"])
            state["status"]="running"
            write_json(state_path,state)
            metrics_path = segment/"metrics.jsonl"
            cap = min(c["iterations"],previous+a.segment_iterations) if a.segment_iterations else c["iterations"]
            iteration = previous
            while iteration < cap and time.monotonic() < deadline:
                result = trainer.train()
                iteration = int(result["training_iteration"])
                steps = int(result["timesteps_total"])
                if iteration != previous+1 and iteration != last_result.get("training_iteration",previous)+1:
                    raise RuntimeError("Unexpected iteration sequence")
                if steps <= state["timesteps"]:
                    raise RuntimeError("Timesteps failed to advance")
                last_result=result
                diagnostics = {}
                if c.get("team_shaping"):
                    learner = result.get("info", {}).get("learner", {}).get("ppo", {})
                    stats = learner.get("learner_stats", learner)
                    for key in ("cur_lr", "kl", "cur_kl_coeff", "entropy", "policy_loss", "vf_loss", "vf_explained_var"):
                        try:
                            value = float(stats[key])
                            diagnostics[key] = value if math.isfinite(value) else None
                        except (KeyError, TypeError, ValueError):
                            diagnostics[key] = None
                    diagnostics.update(shaping_factor_next=max(1-steps/c["shaping_horizon"], 0),
                                       shaped_reward_mean=result.get("custom_metrics", {}).get("shaped_reward_mean"))
                with metrics_path.open("a",encoding="utf-8") as f:
                    f.write(json.dumps(dict(iteration=iteration,timesteps=steps,
                        episode_reward_mean=result.get("episode_reward_mean"),
                        sparse_reward_mean=result.get("custom_metrics",{}).get("sparse_reward_mean"),
                        elapsed_seconds=result.get("time_total_s"), **diagnostics),default=str)+"\n")
                if iteration % c["checkpoint_every"] == 0 or iteration == cap or time.monotonic() >= deadline:
                    target=run/"checkpoints"/f"segment_{segment.name}_iter_{iteration:06d}"
                    target.mkdir(parents=True,exist_ok=False)
                    saved=trainer.save(str(target))
                    saved=getattr(saved,"checkpoint",saved)
                    saved=Path(str(saved)).resolve()
                    if not saved.is_relative_to(run) or not (saved/"algorithm_state.pkl").is_file():
                        raise RuntimeError("Checkpoint not verified")
                    with (saved.parent/"config.pkl").open("wb") as f:
                        dill.dump(params,f)
                    state.update(iteration=iteration,timesteps=steps,
                                 checkpoint=str(saved.relative_to(run)),status="running")
                    write_json(state_path,state)
                if time.monotonic() >= deadline:
                    break
            if iteration != state["iteration"]:
                # Deadline may be crossed between iterations, after a non-save iteration.
                target=run/"checkpoints"/f"segment_{segment.name}_iter_{iteration:06d}"
                target.mkdir(parents=True,exist_ok=False)
                saved=Path(str(trainer.save(str(target)))).resolve()
                if not saved.is_relative_to(run) or not (saved/"algorithm_state.pkl").is_file():
                    raise RuntimeError("Checkpoint not verified")
                with (saved.parent/"config.pkl").open("wb") as f:
                    dill.dump(params,f)
                state.update(iteration=iteration,timesteps=int(last_result["timesteps_total"]),checkpoint=str(saved.relative_to(run)))
            state["status"]="completed" if state["iteration"]>=c["iterations"] else "paused"
            write_json(state_path,state)
            print("SESSION STATUS",json.dumps(state,indent=2),flush=True)
            return last_result or {"custom_metrics":{"sparse_reward_mean":0.0},"episode_reward_mean":0.0}
        except BaseException:
            state["status"]="failed"
            write_json(state_path,state)
            raise
        finally:
            if trainer is not None:
                trainer.stop()
            if ray.is_initialized():
                ray.shutdown()

    upstream.run = segment_run
    # Override nested values exactly as the verified Sacred launcher does.
    # Keep one seed per process. Use constant entropy via equal schedule endpoints.
    overrides = {
        "layout_name":c["layout"], "seeds":[c["seed"]], "verbose":False,
        "shared_policy":True, "num_training_iters":c["iterations"],
        "results_dir":str(segment/"ray"),
        "model_params":c["model_params"],
        "training_params":{
            "num_workers":c["workers"],"num_gpus":c["num_gpus"],
            "train_batch_size":c["batch_size"],"sgd_minibatch_size":c["minibatch_size"],
            "rollout_fragment_length":c["rollout_fragment_length"],"lr":c["lr"],
            "gamma":c["gamma"],"lambda":c["lambda"],"clip_param":c["clip_param"],
            "grad_clip":c["grad_clip"],"num_sgd_iter":c["num_sgd_iter"],"kl_coeff":c["kl_coeff"],
            "vf_loss_coeff":c["vf_loss_coeff"],"evaluation_interval":c["evaluation_interval"],
            "entropy_coeff_schedule":[[0,c["entropy_start"]],[c["entropy_horizon"],c["entropy_end"]]]},
        "environment_params":{"mdp_params":{"layout_name":c["layout"],"old_dynamics":c["old_dynamics"]},
          "env_params":{"horizon":c["horizon"]},
          "multi_agent_params":{"use_phi":c["use_phi"],"reward_shaping_horizon":c["shaping_horizon"]}}
    }
    if c.get("team_shaping"):
        overrides["training_params"]["lr_schedule"] = None
        overrides["evaluation_params"] = {"num_games": 5}
    experiment=upstream.ex.run(config_updates=overrides)
    if experiment.status!="COMPLETED":
        raise RuntimeError("Sacred run did not complete")
    print("Back up the ENTIRE run directory before ending this Kaggle session:",run)

if __name__=="__main__":
    main()
