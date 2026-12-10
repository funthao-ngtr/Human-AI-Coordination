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
from evaluation_inventory import discover_run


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
        for pair in cfg["partner_matrix"]:
            m, partner, order = (pair[k] for k in ("method", "partner", "player_order"))
            if method != "all" and m != method:
                continue
            for seed in ([None] if m == "bc_baseline" else cfg["evaluation"]["training_seeds"]):
                checkpoint = ""
                status = "missing_checkpoint"
                if m == "ppo_self_play":
                    try:
                        p, state, resolved = discover_run(root, cfg, layout, seed)
                        checkpoint = str(p)
                        status = "candidate"
                    except (ValueError, OSError, KeyError, TypeError) as exc:
                        status = "invalid_checkpoint: " + str(exc)
                elif m == "bc_baseline":
                    status = "candidate"
                else:
                    checkpoint = inv["ppo_bc_checkpoints"].get(layout, {}).get(str(seed), "")
                    status = "ppo_bc_provenance_pending"
                proxy = inv["hproxy_models"].get(layout, "") if partner == "hproxy" else ""
                if partner == "hproxy" and not (proxy and (Path(proxy)/"model.keras").is_file() and (Path(proxy)/"metadata.pickle").is_file()):
                    status += "+missing_hproxy"
                bc = inv["bc_models"].get(layout, "") if m == "bc_baseline" else ""
                if m == "bc_baseline" and not (bc and (Path(bc)/"model.keras").is_file() and (Path(bc)/"metadata.pickle").is_file()):
                    status += "+missing_bc_model"
                rows.append(dict(method=m, layout=layout, training_seed=seed, partner=partner,
                                 player_order=order, checkpoint=checkpoint, hproxy_model=proxy, bc_model=bc, status=status))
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
               or e["player_order"] != r["player_order"] or e["training_seed"] != ("" if r["training_seed"] is None else str(r["training_seed"]))
               or e["checkpoint"] != r["checkpoint"] or int(e["episode_length"]) != cfg["environment"]["horizon"]
               or e["method"] != cfg["methods"][r["method"]]["display_name"] for e in episodes):
            raise RuntimeError(f"Cell identity mismatch: {path}")
        metrics = {k: statistics.mean(float(e[k]) for e in episodes)
                   for k in ("sparse_reward","episode_length","soups_delivered")}
        hashes = {e["partner_sha256"] for e in episodes}
        if len(hashes) != 1 or (r["partner"] == "hproxy" and not next(iter(hashes))):
            raise RuntimeError("Inconsistent HProxy identity")
        key = tuple(r[k] for k in ("method","layout","partner","player_order"))
        bc_hashes = {e["bc_sha256"] for e in episodes}
        if len(bc_hashes) != 1 or (r["method"] == "bc_baseline" and (not next(iter(bc_hashes)) or next(iter(bc_hashes)) == next(iter(hashes)) or any(e["bc_model"] != str(Path(r["bc_model"]).resolve()) for e in episodes))):
            raise RuntimeError("Invalid BC model identity")
        groups.setdefault(key, []).append((r["training_seed"], metrics, next(iter(hashes)), next(iter(bc_hashes))))
    output = []
    proxy_hashes = {}
    baseline_hashes = {}
    for key, values in groups.items():
        expected_seeds = {None} if key[0] == "bc_baseline" else set(cfg["evaluation"]["training_seeds"])
        if {v[0] for v in values} != expected_seeds or len(values) != len(expected_seeds):
            raise RuntimeError("Missing or duplicate training seed")
        if key[2] == "hproxy":
            proxy_hashes.setdefault(key[1], set()).update(v[2] for v in values)
        row = dict(zip(("method","layout","partner","player_order"),key))
        baseline = key[0] == "bc_baseline"
        if baseline:
            baseline_hashes.setdefault(key[1], set()).update(v[3] for v in values)
        row["n_seeds"] = 0 if baseline else len(values)
        row["n_bc_models"] = 1 if baseline else 0
        row["uncertainty_unit"] = "fixed_bc_model_no_across_seed_se" if baseline else "training_seed"
        for metric in values[0][1]:
            xs = [v[1][metric] for v in values]
            sd = statistics.stdev(xs) if len(xs)>1 else None
            row[metric+"_mean"] = statistics.mean(xs)
            row[metric+"_sd"] = sd
            row[metric+"_se"] = sd/math.sqrt(len(xs)) if sd is not None else None
        output.append(row)
    if any(len(hashes)!=1 for hashes in proxy_hashes.values()):
        raise RuntimeError("Different HProxy models used within a layout")
    if any(len(hashes)!=1 for hashes in baseline_hashes.values()):
        raise RuntimeError("Different BC models between player orders")
    return output


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, default=Path("overcooked/configs/evaluation_config.yaml"))
    p.add_argument("--training-root", type=Path, required=True)
    p.add_argument("--repo-root", type=Path)
    p.add_argument("--output-root", type=Path, required=True)
    p.add_argument("--method", choices=("ppo_self_play","ppo_bc","bc_baseline","all"), default="all")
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
               "--partner", r["partner"], "--player-order", "ppo_first" if r["player_order"]=="symmetric" else r["player_order"],
               "--mode", "formal", "--output", str(d/"episodes.csv"), "--error-output", str(d/"errors.csv"),
               "--summary-output", str(d/"summary.csv")]
        if r["method"] == "bc_baseline":
            cmd += ["--bc-model", r["bc_model"]]
        else:
            cmd += ["--training-seed", str(r["training_seed"]), "--checkpoint", r["checkpoint"]]
        if r["partner"] == "hproxy":
            cmd += ["--hproxy-model", r["hproxy_model"]]
        subprocess.run(cmd, check=True)
    write_csv(a.output_root/"layout_summary.csv", aggregate(cfg, rows, a.output_root))


if __name__ == "__main__":
    main()
