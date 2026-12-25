"""Bin completed training episodes by update end, separating start conditions."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


def curve(folder, width):
    cfg = json.loads((folder / "config.json").read_text())["config"]
    checkpoints = {}
    bins = defaultdict(Counter)
    with (folder / "updates.jsonl").open() as f:
        for line in f:
            u = json.loads(line)
            end = ((u["ticks"] - 1) // width + 1) * width
            checkpoints[u["update"]] = end
            r = bins[end]
            r["updates"] += 1
            r["entropy"] += u["entropy"]
            r["approx_kl"] += u["approx_kl"]
    with (folder / "episodes.jsonl").open() as f:
        for line in f:
            e = json.loads(line)
            r = bins[checkpoints[e["update"]]]
            start = "partial" if e["prefix"] else "spawn"
            r[start + "_episodes"] += 1
            r[start + "_" + e["outcome"]] += 1
            r.update(start + "_hit_" + h for h in e["hits"])
    for end, r in sorted(bins.items()):
        row = {key: cfg[key] for key in ("level", "variant", "profile", "seed")}
        row.update(
            bin_end=end,
            updates=r["updates"],
            entropy=r["entropy"] / r["updates"],
            approx_kl=r["approx_kl"] / r["updates"],
        )
        for start in ("spawn", "partial"):
            for key in ("episodes", "success", "death", "timeout"):
                row[start + "_" + key] = r[start + "_" + key]
            n = r[start + "_episodes"]
            row[start + "_rate"] = r[start + "_success"] / n if n else ""
        row.update({k: v for k, v in r.items() if "_hit_" in k})
        yield row


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("runs/sp_trials"))
    p.add_argument("--width", type=int, default=100000)
    a = p.parse_args()
    if a.width <= 0:
        p.error("width must be positive")
    rows = [
        r
        for log in sorted(a.out.glob("L*/*/*/seed_*/episodes.jsonl"))
        for r in curve(log.parent, a.width)
    ]
    if not rows:
        raise ValueError("No updates")
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with (a.out / "curves.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys, restval=0)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
