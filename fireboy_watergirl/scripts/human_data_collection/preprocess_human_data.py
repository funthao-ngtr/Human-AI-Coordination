"""Validate the processed HH handoff and preserve its splits for native H1N replay."""
import argparse
import csv
from pathlib import Path
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "configs/human_data_collection/dataset_split_config.yaml"


def validate_manifests(data):
    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    used = set()
    people = set()
    pairs = set()
    for split, spec in config["splits"].items():
        with (data / spec["manifest"]).open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
        ids = {r["episode_id"] for r in rows}
        group = {r["pair_key"] for r in rows}
        players = {r[role].casefold() for r in rows for role in ("fire_id", "water_id")}
        if len(ids) != len(rows) or len(rows) != spec["episodes"] or len(group) != spec["pairs"]:
            raise ValueError(f"{split}: unexpected episode or pair count")
        if used & ids or people & players or pairs & group:
            raise ValueError(f"{split}: overlapping episode, participant or pair")
        if {int(r["level_id"]) for r in rows} != set(config["levels"]):
            raise ValueError(f"{split}: unexpected level coverage")
        if any(not key or Path(key).name != key or key in (".", "..") for key in ids):
            raise ValueError(f"{split}: invalid episode identifier")
        if any(int(r["T"]) <= 0 for r in rows):
            raise ValueError(f"{split}: empty episode")
        used.update(ids)
        people.update(players)
        pairs.update(group)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True, help="Extracted FireWater_Human_Model_Data directory")
    parser.add_argument("--output", type=Path, required=True, help="New private output directory")
    args = parser.parse_args()
    validate_manifests(args.data)
    subprocess.run([sys.executable, "-m", "training.behavior_cloning.convert_h1n_dataset",
                    "--data", str(args.data.resolve()), "--output", str(args.output.resolve())],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
