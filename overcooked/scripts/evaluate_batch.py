#!/usr/bin/env python3
"""Plan formal evaluation, run verified cells sequentially, aggregate by training seed."""
import argparse
import csv
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import yaml


def write_csv(path, rows):
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def plan(cfg, root, method):
    rows = []
    inv = cfg["checkpoint_inventory"]
    for layout in (x["id"] for x in cfg["environment"]["layouts"]):
        for seed in cfg["evaluation"]["training_seeds"]:
            for pair in cfg["partner_matrix"]:
                m, partner, order = (pair[k] for k in ("method", "partner", "player_order"))
                if method != "all" and m != method:
                    continue
                checkpoint = ""
                status = "missing_checkpoint"
                if m == "ppo_self_play":
                    run = root / inv["self_play_run_template"].format(layout=layout, seed=seed)
                    state_file = run / "session_state.json"
                    if state_file.is_file():
                        state = json.loads(state_file.read_text())
                        if state.get("checkpoint"):
                            p = (run / state["checkpoint"]).resolve()
                            checkpoint = str(p)
                            if (p.is_relative_to(run.resolve()) and state.get("status") == "completed"
                                and state.get("iteration") == 417 and state.get("timesteps") == 2001600
                                and (p/"algorithm_state.pkl").is_file() and (p/"rllib_checkpoint.json").is_file()
                                and (p.parent/"config.pkl").is_file()):
                                status = "candidate"
                            else:
                                status = "incomplete_or_invalid_checkpoint"
                else:
                    checkpoint = inv["ppo_bc_checkpoints"].get(layout, {}).get(str(seed), "")
                    status = "ppo_bc_provenance_pending"
                proxy = inv["hproxy_models"].get(layout, "") if partner == "hproxy" else ""
                if partner == "hproxy" and not (proxy and (Path(proxy)/"model.keras").is_file() and (Path(proxy)/"metadata.pickle").is_file()):
                    status += "+missing_hproxy"
                rows.append(dict(method=m, layout=layout, training_seed=seed, partner=partner,
                                 player_order=order, checkpoint=checkpoint, hproxy_model=proxy, status=status))
    return rows


def cell_dir(root, row):
    return root / row["method"] / row["layout"] / str(row["training_seed"]) / row["partner"] / row["player_order"]


def aggregate(cfg, rows, root):
    groups = {}
    for r in rows:
        path = cell_dir(root, r)/"episodes.csv"
        if not path.is_file():
            raise RuntimeError(f"Missing evaluation cell: {path}")
        with path.open(newline="", encoding="utf-8") as f:
            episodes = list(csv.DictReader(f))
        expected = cfg["evaluation"]["rollouts_per_checkpoint"]
        if len(episodes) != expected or {int(e["evaluation_seed"]) for e in episodes} != set(range(cfg["evaluation"]["evaluation_seed_base"], cfg["evaluation"]["evaluation_seed_base"]+expected)):
            raise RuntimeError(f"Invalid episode coverage: {path}")
        if any(e["mode"] != "formal" or e["layout"] != r["layout"] or e["partner"] != r["partner"]
               or e["player_order"] != r["player_order"] or int(e["training_seed"]) != r["training_seed"]
               or e["checkpoint"] != r["checkpoint"] or int(e["episode_length"]) != cfg["environment"]["horizon"]
               or e["method"] != cfg["methods"][r["method"]]["display_name"] for e in episodes):
            raise RuntimeError(f"Cell identity mismatch: {path}")
        metrics = {k: statistics.mean(float(e[k]) for e in episodes)
                   for k in ("sparse_reward","episode_length","soups_delivered")}
        hashes = {e["partner_sha256"] for e in episodes}
        if len(hashes) != 1 or (r["partner"] == "hproxy" and not next(iter(hashes))):
            raise RuntimeError("Inconsistent HProxy identity")
        key = tuple(r[k] for k in ("method","layout","partner","player_order"))
        groups.setdefault(key, []).append((r["training_seed"], metrics, next(iter(hashes))))
    output = []
    proxy_hashes = {}
    for key, values in groups.items():
        if {v[0] for v in values} != set(cfg["evaluation"]["training_seeds"]) or len(values) != len(cfg["evaluation"]["training_seeds"]):
            raise RuntimeError("Missing or duplicate training seed")
        if key[2] == "hproxy":
            proxy_hashes.setdefault(key[1], set()).update(v[2] for v in values)
        row = dict(zip(("method","layout","partner","player_order"),key))
        row["n_seeds"] = len(values)
        for metric in values[0][1]:
            xs = [v[1][metric] for v in values]
            sd = statistics.stdev(xs) if len(xs)>1 else None
            row[metric+"_mean"] = statistics.mean(xs)
            row[metric+"_sd"] = sd
            row[metric+"_se"] = sd/math.sqrt(len(xs)) if sd is not None else None
        output.append(row)
    if any(len(hashes)!=1 for hashes in proxy_hashes.values()):
        raise RuntimeError("Different HProxy models used within a layout")
    return output


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, default=Path("overcooked/configs/evaluation_config.yaml"))
    p.add_argument("--training-root", type=Path, required=True)
    p.add_argument("--repo-root", type=Path)
    p.add_argument("--output-root", type=Path, required=True)
    p.add_argument("--method", choices=("ppo_self_play","ppo_bc","all"), default="all")
    p.add_argument("--run", action="store_true")
    a = p.parse_args()
    cfg = yaml.safe_load(a.config.read_text())
    rows = plan(cfg, a.training_root.resolve(), a.method)
    write_csv(a.output_root/"checkpoint_manifest.csv", rows)
    print(f"Planned {len(rows)} cells; candidate {sum(r['status']=='candidate' for r in rows)}")
    if not a.run:
        return
    if not cfg["resource_policy"]["formal_batch_approved"] or not a.repo_root:
        raise RuntimeError("Formal batch approval and --repo-root required")
    if any(r["status"]!="candidate" for r in rows):
        raise RuntimeError("Inventory incomplete; inspect checkpoint_manifest.csv")
    for r in rows:
        d = cell_dir(a.output_root, r)
        cmd = [sys.executable, str(Path(__file__).with_name("evaluate.py")), "--config", str(a.config),
               "--repo-root", str(a.repo_root), "--method", r["method"], "--layout", r["layout"],
               "--training-seed", str(r["training_seed"]), "--checkpoint", r["checkpoint"],
               "--partner", r["partner"], "--player-order", "ppo_first" if r["player_order"]=="symmetric" else r["player_order"],
               "--mode", "formal", "--output", str(d/"episodes.csv"), "--error-output", str(d/"errors.csv"),
               "--summary-output", str(d/"summary.csv")]
        if r["partner"] == "hproxy":
            cmd += ["--hproxy-model", r["hproxy_model"]]
        subprocess.run(cmd, check=True)
    write_csv(a.output_root/"layout_summary.csv", aggregate(cfg, rows, a.output_root))


if __name__ == "__main__":
    main()
