"""Pack only the final, verified RLlib Reference 5M Self-play checkpoints.

Usage (from repo root):
  python overcooked/scripts/evaluation/pack_selfplay_checkpoints.py "C:/path/to/original/zips"
No Ray, TensorFlow, PyYAML, or pickle deserialization is required.
"""
import argparse
import csv
import hashlib
import json
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from evaluation_inventory import validate_run, sha256_file

PROJECT = Path(__file__).resolve().parents[3]
DEFAULT_OUT = PROJECT / "overcooked/data/self_play/selfplay_final_5m.zip"
SOURCE_MANIFEST = PROJECT / "overcooked/results/self_play/rllib_reference/summary/source_archives.csv"
CFG = {
    "environment": {"upstream_commit": "739950a079cdaed5a44fcc662efc40244c205d06"},
    "checkpoint_inventory": {"self_play": {
        "profile": "rllib_reference", "iterations": 417, "batch_size": 12000,
        "environment_steps": 5004000,
        "project_commit": "fa535c1eea1df7299c7390e6d8681047c96f7f42"
    }}
}

def safe_rel(name):
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or "\\" in name or not p.parts:
        raise ValueError(f"Unsafe ZIP path: {name}")
    return p

def extract_final(archive, layout, stage):
    found = set()
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        if len(names) != len(set(names)):
            raise ValueError(f"Duplicate ZIP members in {archive}")
        members = set(names)
        for name in names:
            if not name.endswith("/session_state.json"):
                continue
            prefix = name.rsplit("/", 1)[0]
            resolved_name = prefix + "/resolved_config.json"
            if resolved_name not in members:
                continue
            c = json.loads(z.read(resolved_name))
            if c.get("layout") != layout or c.get("seed") not in (0, 1, 2) or c.get("profile") != "rllib_reference" or c.get("method") != "self_play":
                continue
            seed = c["seed"]
            if seed in found:
                raise ValueError(f"Duplicate run: {layout}/{seed}")
            state = json.loads(z.read(name))
            rel = safe_rel(state["checkpoint"])
            checkpoint = prefix + "/" + str(rel)
            required = [name, resolved_name, prefix + "/actual_rllib_config.json",
                        str(PurePosixPath(checkpoint).parent) + "/config.pkl"]
            required += [m for m in names if m.startswith(checkpoint + "/") and not m.endswith("/")]
            run = stage / "self_play" / "rllib_reference" / layout / f"seed_{seed}"
            for m in required:
                info = z.getinfo(m)
                if stat.S_ISLNK(info.external_attr >> 16):
                    raise ValueError(f"Unexpected ZIP symlink: {m}")
                local = safe_rel(str(PurePosixPath(m).relative_to(PurePosixPath(prefix))))
                dest = run.joinpath(*local.parts)
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, dest.open("xb") as dst:
                    shutil.copyfileobj(src, dst)
            cp, _, _ = validate_run(run, CFG, layout, seed)
            found.add(seed)
            print(f"PASS {layout} seed {seed}: {cp.name}", flush=True)
    if found != {0, 1, 2}:
        raise RuntimeError(f"Incomplete original archive {archive}: found seeds {sorted(found)}")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sources", nargs="+", type=Path, help="One or more original ZIPs or folders containing them")
    p.add_argument("--output", type=Path, default=DEFAULT_OUT)
    a = p.parse_args()
    output = a.output.resolve()
    if output.exists():
        raise FileExistsError(f"Output already exists: {output}")
    with SOURCE_MANIFEST.open(newline="", encoding="utf-8") as f:
        records = list(csv.DictReader(f))
    expected = {r["sha256"]: r for r in records}
    if len(expected) != 5:
        raise ValueError("Expected five distinct original archives")
    candidates = set()
    for source in a.sources:
        source = source.expanduser().resolve()
        if source.is_file() and source.suffix.lower() == ".zip":
            candidates.add(source)
        elif source.is_dir():
            candidates.update(x.resolve() for x in source.rglob("*.zip") if x.is_file())
        else:
            raise FileNotFoundError(source)
    original = {}
    # Exact checksum, not filenames; copies and renamed originals are supported.
    for z in sorted(candidates):
        h = sha256_file(z)
        if h in expected:
            original.setdefault(h, z)
    missing = [r["source_archive"] for h, r in expected.items() if h not in original]
    if missing:
        raise RuntimeError("Missing original SHA-256-matching ZIPs:\n" + "\n".join(missing))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="selfplay_final_pack_") as temp:
        stage = Path(temp)
        for h, r in expected.items():
            extract_final(original[h], r["layout"], stage)
        files = sorted(x for x in stage.rglob("*") if x.is_file())
        manifest = {
            "format": "selfplay-final-5m-v1", "runs": 15, "steps_per_run": 5004000,
            "original_archives": [{"layout": r["layout"], "source_archive": r["source_archive"],
                                   "sha256": r["sha256"]} for r in records],
            "files": {f.relative_to(stage).as_posix(): sha256_file(f) for f in files},
        }
        tmp = output.with_suffix(".zip.partial")
        try:
            with zipfile.ZipFile(tmp, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
                for f in files:
                    z.write(f, f.relative_to(stage).as_posix())
                z.writestr("bundle_manifest.json", json.dumps(manifest, indent=2))
            if tmp.stat().st_size >= 100_000_000:
                raise RuntimeError("Bundle too large for ordinary GitHub file; do not push this archive.")
            tmp.replace(output)
        finally:
            if tmp.exists():
                tmp.unlink()
    print(f"PASS: 15 final checkpoints; {output.stat().st_size/1048576:.2f} MiB")
    print(f"Archive SHA-256: {sha256_file(output)}")
    print(f"Saved: {output}")

if __name__ == "__main__":
    main()
