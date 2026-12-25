"""Aggregate completed evaluations only, keeping every seed including zeros."""

import argparse
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path


def summarize(root):
    groups = defaultdict(list)
    rows = []
    for file in sorted(root.glob("L*/*/*/seed_*/summary.json")):
        r = json.loads(file.read_text())
        metrics = r.pop("milestones")
        groups[(r["level"], r["variant"], r["profile"])].append(r)
        rows.append({**r, **{"hit_" + k: v for k, v in metrics.items()}})
    if not rows:
        raise ValueError("No completed runs")
    for r in rows:
        for key in set().union(*(x.keys() for x in rows)):
            r.setdefault(key, 0)
    with (root / "seeds.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=sorted(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with (root / "comparison.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "level",
                "variant",
                "profile",
                "seeds",
                "mean",
                "sample_sd",
                "worst",
                "seeds_with_win",
            ]
        )
        for group, records in sorted(groups.items()):
            rates = [r["success_rate"] for r in records]
            w.writerow(
                [
                    *group,
                    " ".join(str(r["seed"]) for r in records),
                    statistics.mean(rates),
                    statistics.stdev(rates) if len(rates) > 1 else "",
                    min(rates),
                    sum(s > 0 for s in rates),
                ]
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("runs/sp_trials"))
    summarize(p.parse_args().out)
