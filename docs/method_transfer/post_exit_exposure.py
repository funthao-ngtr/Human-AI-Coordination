"""L2 evaluation only. Count decisions made after the SP-controlled avatar first enters its exit."""
import csv
import gzip
import json
from itertools import product
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
ROLES = ("fire", "water")


def load():
    data = {}
    with gzip.open(ROOT / "data/fwg_self_play.jsonl.gz", "rt", encoding="utf-8") as f:
        for r in map(json.loads, f):
            if r["level"] != 2 or r["pair"] not in ("sp_sp", "sp_hp"):
                continue
            key = r["role"], r["train_seed"], r["eval_seed"]
            roles = [role for role in ROLES if r[role] == "self_play"]
            expected = list(ROLES) if r["pair"] == "sp_sp" else [r["role"]]
            if (key in data or roles != expected or (r["role"] == "both") != (len(roles) == 2)
                    or r["decisions"] != (r["ticks"] + 1) // 2
                    or any(not 1 <= t <= r["ticks"] for t in r["first_exit"].values())):
                raise ValueError(f"Invalid episode {key}")
            data[key] = r
    if set(data) != set(product(("both", *ROLES), range(3), range(810000, 810100))):
        raise ValueError("Expected all 900 distinct L2 episodes")
    return data


def summarize(rows, role, seed):
    # A command covers ticks (1,2), (3,4), ... . Exclude the decision that caused entry.
    hits = [r for r in rows if role in r["first_exit"]]
    entry = [r["first_exit"][role] for r in hits]
    extra = [r["decisions"] - (t + 1) // 2 for r, t in zip(hits, entry)]
    remaining = [r["ticks"] - t for r, t in zip(hits, entry)]
    deaths = sum(role in r["dead"] and t < r["ticks"] for r, t in zip(hits, entry))
    return dict(pair=rows[0]["pair"], sp_role=role, train_seed=seed, n=len(rows),
                reached=len(hits), median_first_tick=median(entry),
                continued_ticks=sum(x > 0 for x in remaining),
                median_remaining_ticks=median(remaining),
                with_new_decision=sum(x > 0 for x in extra),
                median_new_decisions=median(extra), died_after_entry=deaths,
                total_sp_role_deaths=sum(role in r["dead"] for r in rows),
                partner_never_reached_given_sp_reached=sum(len(r["first_exit"]) == 1 for r in hits))


def main():
    data = load()
    results = []
    for role, pair in product(ROLES, ("sp_sp", "sp_hp")):
        # Self-play is one shared set of 300 episodes, viewed once per character.
        key = "both" if pair == "sp_sp" else role
        rows = [r for (k, _, _), r in data.items() if k == key]
        results.append(summarize(rows, role, "all"))
        for seed in range(3):
            results.append(summarize([r for r in rows if r["train_seed"] == seed], role, seed))
    with (ROOT / "l2_post_exit.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)


if __name__ == "__main__":
    main()
