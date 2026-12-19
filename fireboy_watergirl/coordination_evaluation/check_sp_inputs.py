"""Read only. Check the SP and selected human inputs before PPO-BC is available."""
import argparse
from pathlib import Path

import yaml
import evaluate as ev


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ev.ROOT/"runs")
    root = parser.parse_args().root
    ev.torch.set_num_threads(1)
    levels, pairs, seeds = (
        yaml.safe_load((ev.HERE / f"evaluation_{name}.yaml").read_text(encoding="utf-8"))
        for name in ("levels", "pairings", "seeds")
    )
    spec = ev.check_config(levels, pairs, seeds, "formal")
    ev.require(ev.provenance()["source_sha256"] == pairs["formal_source_sha256"],
               "Use the pinned FWG source with LF line endings.")
    cells = [c for c in ev.matrix(pairs, spec) if c["pair"] in ("sp_sp", "sp_hp", "hp_hp")]
    models, _ = ev.load_all(cells, root, pairs, True)
    ev.require(len(models) == 32, "Expected 24 SP and 8 HProxy models.")
    for level in range(1, 9):
        path = root / pairs["paths"]["human"].format(level=level, kind="bc")
        ev.human_model(path, "bc", level, pairs)
    print("Verified 24 SP, 8 HProxy, 8 BC. No PPO-BC inputs checked. No rollouts executed.")


if __name__ == "__main__":
    main()
