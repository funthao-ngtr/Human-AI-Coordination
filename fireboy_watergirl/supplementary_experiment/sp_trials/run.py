"""Supplementary experiments only. Import with python -m supplementary_experiment.sp_trials.run."""

import argparse
import random
from collections import Counter
from functools import partial
from pathlib import Path
import numpy as np
import torch
from training.common import ppo
from training.common.contract import load_config, write_json, hash_obj, sha_file, ROOT
from training.common.models import ActorCritic, sample
from training.common.rollout import Collector, stack
from training.common.logging import append, trim
from training.common.checkpoint import load, save, state_digest
from . import role_ppo, l05
from .env import CURRICULA, Trial, LEVELS, SPLIT, LONG_GAMMA


class Rollouts(Collector):
    def reset(self, i):
        env = self.envs[i]
        env.prefix = 0
        if self.cfg["variant"] in CURRICULA:
            f = self.ticks / self.cfg["budget"]
            starts = LEVELS[self.cfg["level"]].STARTS
            # Reverse curriculum. Keep 25% original spawns, finish on 100%.
            if f < 0.75 and self.rng.random() >= 0.25:
                count = 1 + int(f / 0.75 * len(starts))
                env.prefix = int(self.rng.choice(starts[-count:]))
        super().reset(i)
        self.live[i]["prefix"] = env.prefix

    def restore(self, state):
        for env, r in zip(self.envs, state["live"]):
            env.prefix = r["prefix"]
        super().restore(state)

    def collect(self, model):
        for e in self.envs:
            e.offsets.clear()
            e.finished.clear()
        batch, rows = super().collect(model)
        if self.cfg["variant"] in SPLIT:
            offset = np.array([e.offsets for e in self.envs], dtype=np.float32).T
            batch["reward"] = batch["reward"][..., None] + np.stack(
                [offset, -offset], axis=-1
            )
        for row in rows:
            row["hits"] = self.envs[row["env_index"]].finished.pop(0)
        return batch, rows


@torch.no_grad()
def evaluate(model, cfg, n, seed):
    """No auxiliary rewards, curriculum starts or scripted actions."""
    env = Trial(cfg["level"], cfg["variant"], training=False)
    gen = torch.Generator().manual_seed(seed)
    model.eval()
    rows = []
    try:
        for i in range(n):
            ob, _ = env.reset(seed=seed + i)
            total = 0.0
            while not env.done:
                logits, _ = model(torch.from_numpy(stack(ob)))
                act = sample(logits, "stochastic", gen).numpy()
                ob, _, _, _, info = env.step(act)
                total += info["raw_reward"]
            rows.append(
                dict(
                    seed=seed + i,
                    ticks=env.state["step"],
                    outcome=info["termination_reason"],
                    raw_return=total,
                    events=env.events.copy(),
                )
            )
    finally:
        env.close()
    cnt = Counter(r["outcome"] for r in rows)
    return (
        dict(
            episodes=n,
            seed_base=seed,
            success=cnt["success"],
            death=cnt["death"],
            timeout=cnt["timeout"],
            success_rate=cnt["success"] / n,
            milestones=dict(Counter(k for r in rows for k in r["events"])),
        ),
        rows,
    )


def config(l, v, seed, profile):
    if v not in LEVELS[l].VARIANTS:
        raise ValueError(f"L{l}: {LEVELS[l].VARIANTS}")
    cfg = load_config("smoke" if profile == "smoke" else "pilot", "self_play", l, seed)
    cfg.update(profile="supplementary_" + profile, variant=v)
    if profile == "5m":
        cfg["budget"] = 5_000_000
    if profile == "smoke":
        cfg["budget"] = 512
    if v == l05.SHORT:
        cfg["evaluation_horizon"] = cfg["horizon"]
        cfg["horizon"] = l05.TRAIN_LIMIT
    if v in ("lr", "relay_lr", "relay_complete_lr", l05.SHORT):
        cfg["learning_rate"] = 1e-4
    elif v == "entropy":
        cfg["entropy"] = 0.02
    elif v == "epochs":
        cfg["epochs"] = 2
    elif v == "clip":
        cfg["ppo_clip"] = 0.1
    if v == "jump_pulse":
        cfg["jump_execution"] = "press_then_release"
    if v == "gamma":
        cfg["gamma_tick"] = LONG_GAMMA
    if l == 3 and profile != "smoke":
        cfg["checkpoint_interval"] = 100_000
    if l >= 6 and v in ("features", "path_features", "full", *CURRICULA):
        cfg["interface"] = "sp-trials-platform-slot-v1"
    if v in ("platform_obs", "platform_full"):
        cfg["interface"] = "sp-trials-step-slot-v2"
    if v == "platform_button":
        cfg["interface"] = "sp-trials-button-pair-v1"
    if v in ("platform_color", "platform_blind"):
        cfg["interface"] = "sp-trials-" + v + "-v1"
    return cfg


def train(cfg, out, resume=False, stop=None):
    torch.set_num_threads(1)
    s = cfg["seed"]
    torch.manual_seed(s)
    np.random.seed(s)
    random.seed(s)
    rng = np.random.default_rng(s)
    l, v = cfg["level"], cfg["variant"]
    files = [
        p
        for d in [
            "supplementary_experiment/sp_trials",
            "training/common",
            "environment",
            "game_engine",
            "game/rewards",
        ]
        for p in (ROOT / d).rglob("*.py")
    ]
    files += [
        ROOT / "supplementary_experiment/failure_analysis/level_05/relay.py",
        ROOT / f"game/levels/level_{l:02}.json",
        ROOT / "game/rewards/reward_config.yaml",
    ]
    identity = hash_obj(
        [
            cfg,
            str(torch.__version__),
            np.__version__,
            {str(p.relative_to(ROOT).as_posix()): sha_file(p) for p in files},
        ]
    )
    last = out / "latest.pt"
    if not resume and out.exists() and any(out.iterdir()):
        raise FileExistsError(f"{out} already exists. Use --resume or another --out.")
    out.mkdir(parents=True, exist_ok=True)
    model = ActorCritic()
    opt = torch.optim.Adam(
        model.parameters(), lr=cfg["learning_rate"], eps=cfg["adam_eps"]
    )
    step = 0
    interval = cfg["checkpoint_interval"]
    due = interval
    old = load(last) if resume else None
    if old:
        if old["identity"] != identity:
            raise ValueError(
                "Resume requires identical code, configuration and versions"
            )
        model.load_state_dict(old["model"])
        opt.load_state_dict(old["optimizer"])
        step, due = old["update"], old["due"]
    write_json(
        out / "config.json",
        dict(
            config=cfg,
            identity=identity,
            torch=str(torch.__version__),
            numpy=np.__version__,
        ),
    )
    logs = [out / (name + ".jsonl") for name in ("updates", "episodes", "screens")]
    for p in logs:
        trim(p, step)
    col = Rollouts(
        cfg,
        rng,
        restore=old["collector"] if old else None,
        env_factory=partial(Trial, variant=v),
    )
    if old:
        rng.bit_generator.state = old["numpy"]
        torch.set_rng_state(old["torch"])
    optimizer = role_ppo if v in SPLIT else ppo
    try:
        while col.ticks < cfg["budget"]:
            model.train()
            batch, episodes = col.collect(model)
            scores = optimizer.update(model, opt, batch, cfg, rng)
            step += 1
            append(
                logs[0],
                [
                    dict(
                        update=step,
                        ticks=col.ticks,
                        completed=col.completed,
                        wins=sum(r["outcome"] == "success" for r in episodes),
                        spawn_wins=sum(
                            r["outcome"] == "success" and not r["prefix"]
                            for r in episodes
                        ),
                        **scores,
                    )
                ],
            )
            append(logs[1], [dict(r, update=step) for r in episodes])
            if col.ticks < due and col.ticks < cfg["budget"] and step != stop:
                continue
            if col.ticks >= due or col.ticks >= cfg["budget"]:
                while due <= col.ticks:
                    due += interval
                if cfg["screen_n"]:
                    stats, _ = evaluate(
                        model, cfg, cfg["screen_n"], 500000 + l * 1000 + s * 100
                    )
                    append(logs[2], [dict(update=step, ticks=col.ticks, **stats)])
                    save(
                        out / f"screen_{col.ticks:08}.pt",
                        dict(model=model.state_dict(), cfg=cfg, ticks=col.ticks),
                    )
                    print(out, col.ticks, stats, flush=True)
            save(
                last,
                dict(
                    identity=identity,
                    model=model.state_dict(),
                    optimizer=opt.state_dict(),
                    collector=col.snapshot(),
                    numpy=rng.bit_generator.state,
                    torch=torch.get_rng_state(),
                    update=step,
                    due=due,
                ),
            )
            if step == stop:
                return
        save(
            out / "final.pt",
            dict(
                kind="sp_trials",
                identity=identity,
                model=model.state_dict(),
                cfg=cfg,
                ticks=col.ticks,
                model_sha256=state_digest(model),
            ),
        )
        n = 1 if cfg["profile"].endswith("smoke") else 100
        stats, rows = evaluate(model, cfg, n, 810000)
        write_json(out / "final_episodes.json", rows)
        summary = dict(
            level=l, variant=v, seed=s, ticks=col.ticks, profile=cfg["profile"], **stats
        )
        write_json(out / "summary.json", summary)
        print(out, summary, flush=True)
        return summary
    finally:
        col.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("level", type=int, choices=LEVELS)
    p.add_argument("variant", help="Use list to see variants")
    p.add_argument("--profile", choices=["smoke", "pilot", "5m"], default="smoke")
    p.add_argument("--seeds", nargs="+", type=int, default=[0])
    p.add_argument("--out", type=Path, default=Path("runs/sp_trials"))
    p.add_argument("--resume", action="store_true")
    a = p.parse_args()
    if a.variant == "list":
        print(*LEVELS[a.level].VARIANTS)
        return
    for s in a.seeds:
        cfg = config(a.level, a.variant, s, a.profile)
        out = a.out / f"L{a.level:02}" / a.variant / a.profile / f"seed_{s}"
        if a.resume and (out / "summary.json").exists():
            import json

            if json.loads((out / "config.json").read_text())["config"] != cfg:
                raise ValueError("Completed run has different configuration")
            print("Already complete:", out)
            continue
        train(cfg, out, a.resume and (out / "latest.pt").exists())


if __name__ == "__main__":
    main()
