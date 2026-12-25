"""Reproduce role sensitivity from the archived final-checkpoint evaluations."""
from collections import Counter, defaultdict
from itertools import product
from math import comb, isclose
from pathlib import Path
from statistics import mean
import csv
import gzip
import json

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent
FAIL = RESULTS / "failure_analysis"
STAGES = RESULTS.parents[1] / "docs/layout_analysis/stage_evidence.csv.gz"
METHODS = {"sp_hp": "self_play", "pbc_hp": "ppo_bc"}
ROLES = ("fire", "water")
TAGS = ("hazard", "exit_timing", "team_separate", "team_direction", "team_access",
        "relay_gap", "solo_exit", "no_activation", "mechanism_stall", "other_timeout")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def save(name, rows):
    with (HERE / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def exact_p(b, c):
    """Two-sided exact binomial tail on discordant pairs. A tie-only cell gets p=1."""
    n = b + c
    return min(1.0, 2 * sum(comb(n, j) for j in range(min(b, c) + 1)) / 2**n)


def holm(ps):
    adjusted = [None] * len(ps)
    previous = 0.0
    for k, i in enumerate(sorted(range(len(ps)), key=ps.__getitem__)):
        previous = max(previous, min(1.0, (len(ps) - k) * ps[i]))
        adjusted[i] = previous
    return adjusted


def load():
    cells = defaultdict(dict)
    traces = {}
    for pair, method in METHODS.items():
        with gzip.open(FAIL / "data" / (method + ".jsonl.gz"), "rt", encoding="utf8") as f:
            for r in map(json.loads, f):
                if r["pair"] != pair:
                    continue
                role = r["role"]
                other = "water" if role == "fire" else "fire"
                require(role in ROLES and r[role] == method and r[other] == "hproxy", "role mismatch")
                key = (pair, r["level"], r["train_seed"])
                obs = (role, r["eval_seed"])
                require(obs not in cells[key] and r["trace"] not in traces, "duplicate key")
                require(r["outcome"] in ("success", "timeout", "death"), "outcome")
                cells[key][obs] = traces[r["trace"]] = r
    require(set(cells) == set(product(METHODS, range(1, 9), range(3))), "scope")
    require(all(set(v) == set(product(ROLES, range(810000,810100))) for v in cells.values()), "missing pair")
    with (FAIL / "failure_cases.csv").open(encoding="utf-8-sig") as f:
        for e in csv.DictReader(f):
            r = traces[e["trace"]]
            require("tag" not in r and e["tag"] in TAGS and e["outcome"] == r["outcome"]
                    and e["trace_sha256"] == r["trace_sha256"], "failure mismatch")
            r["tag"] = e["tag"]
    with gzip.open(STAGES, "rt", encoding="utf-8-sig") as f:
        for e in csv.DictReader(f):
            r = traces.get(e["trace"])
            if r is not None:
                require("events" not in r, "duplicate evidence")
                r["events"] = e
    require(all(("tag" in r) == (r["outcome"] != "success") and "events" in r
                for r in traces.values()), "unmatched evidence")
    require(sum("tag" in r for r in traces.values()) == 8299, "wrong failure count")
    return cells


def describe(pair, level, seed, role, rows):
    other = "water" if role == "fire" else "fire"
    tags = Counter(r.get("tag", "success") for r in rows)
    result = dict(pair=pair, level=level, train_seed=seed, ppo_role=role, n=len(rows),
                  wins=tags["success"], **{tag: tags[tag] for tag in TAGS})
    for name, who in (("ppo", role), ("hp", other)):
        result[name + "_dead"] = sum(who in r["dead"] for r in rows)
        result[name + "_reached_exit"] = sum(who in r["first_exit"] for r in rows)
        for lv, event in ((None, "died_after_exit"), (4, "own_lever_on"), (7, "ascending_contact")):
            field = name + "_" + event
            result[field] = ""
            if lv is None or level == lv:
                flags = [r["events"][who + "_" + event] for r in rows]
                require(set(flags) <= {"0", "1"}, "missing stage flag " + field)
                result[field] = sum(map(int, flags))
    return result


def analyze(cells):
    per_seed, behavior = [], []
    ref = RESULTS / "coordination_evaluation/comparison/role_gap.csv"
    with ref.open(encoding="utf-8-sig") as f:
        reference = {(r["pair"], int(r["level"]), int(r["train_seed"])): float(r["fire_minus_water_pp"])
                     for r in csv.DictReader(f) if r["pair"] in METHODS}
    require(set(reference) == set(cells), "inconsistent role_gap coverage")
    for (pair, level, seed), data in sorted(cells.items()):
        for role in ROLES:
            rows = [data[role, i] for i in range(810000,810100)]
            behavior.append(describe(pair, level, seed, role, rows))
        table = Counter(tuple(data[role, i]["outcome"] == "success" for role in ROLES)
                        for i in range(810000,810100))
        a,b,c,d = (table[k] for k in [(1,1), (1,0), (0,1), (0,0)])
        n = a+b+c+d
        gap = 100*(b-c)/n
        require(isclose(gap, reference[pair,level,seed], abs_tol=1e-8), "role gap mismatch")
        per_seed.append(dict(pair=pair, level=level, train_seed=seed, n_pairs=n, both_win=a,
                             fire_only=b, water_only=c, neither_win=d, fire_pct=100*(a+b)/n,
                             water_pct=100*(a+c)/n, gap_pp=gap, discordant=b+c, p_exact=exact_p(b,c)))
    for r, p in zip(per_seed, holm([r["p_exact"] for r in per_seed])):
        r.update(p_holm=p, reject_005=p <= 0.05)
    levels = []
    for level, pair in product(range(1, 9), METHODS):
        group = [r for r in per_seed if (r["pair"],r["level"]) == (pair,level)]
        gaps = [r["gap_pp"] for r in group]
        pos, neg = sum(g > 0 for g in gaps), sum(g < 0 for g in gaps)
        levels.append(dict(level=level, pair=pair,
                           fire_pct=round(mean(r["fire_pct"] for r in group),6),
                           water_pct=round(mean(r["water_pct"] for r in group),6),
                           signed_gap_pp=round(mean(gaps),6), mean_abs_gap_pp=round(mean(map(abs,gaps)),6),
                           gap_s0=gaps[0], gap_s1=gaps[1], gap_s2=gaps[2],
                           fire_leads=pos, water_leads=neg, ties=3-pos-neg,
                           sign_p_raw=exact_p(pos,neg) if pos+neg else ""))
    return per_seed, levels, behavior


if __name__ == "__main__":
    checkpoints, levels, events = analyze(load())
    save("by_checkpoint.csv", checkpoints)
    save("by_level.csv", levels)
    save("behavior_by_role.csv", events)
    print("48 checkpoints, 4,800 pairs. Holm-adjusted p <= 0.05:")
    for r in checkpoints:
        if r["reject_005"]:
            print(r["pair"], r["level"], r["train_seed"], r["gap_pp"], r["p_holm"])
