"""Stage the pinned FWG runtime and 64 policies from a single checkout."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
FWG = HERE.parent
RESULTS = FWG / "results/formal_training/self_play"
COMMIT = "f49d8165b5a573ac2238a05c74a251b62abaa8f2"
SOURCE = "64caf0240737318bd2a6d616859d1695eb7193d583589b0d77f24877f8284d30"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def put(root, name, data, expected):
    if digest(data) != expected:
        raise ValueError(f"SHA-256 mismatch for {name}")
    target = root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as handle:
        handle.write(data)


def stage_runtime(root):
    snapshot = json.loads((RESULTS / "run_provenance.json").read_text(encoding="utf-8"))
    files = snapshot["files"]
    fingerprint = digest(json.dumps(files, sort_keys=True, separators=(",", ":")).encode())
    if snapshot["source_commit"] != COMMIT or snapshot["source_sha256"] != SOURCE or fingerprint != SOURCE:
        raise ValueError("Unrecognized training source manifest")
    for name, expected in files.items():
        source = HERE / "source_delta" / name
        if not source.is_file():
            source = FWG / name
        data = source.read_bytes()
        if digest(data) != expected:
            data = data.replace(b"\r\n", b"\n")
        put(root, name, data, expected)
    dest = root / HERE.name
    dest.mkdir()
    for path in HERE.iterdir():
        if path.suffix in {".py", ".yaml"} and path.name != "prepare.py":
            (dest / path.name).write_bytes(path.read_bytes())
    print(f"Verified {len(files)} source files from {COMMIT}")


def expected_paths(level, method):
    names = {f"runs/human_models_reselected/L{level:02}/{kind}/selected.pt"
             for kind in ("bc", "hproxy")} if method == "self_play" else set()
    for seed in range(3):
        names.update(f"runs/{method}/L{level:02}/seed_{seed}/{file}" for file in (
            "checkpoints/final.pt", "logs/updates.jsonl", "config.json", "status.json"))
    return names


def stage_inputs(root, method="self_play"):
    inputs = HERE / "inputs"
    if method == "ppo_bc":
        inputs = inputs / method
    lines = (inputs / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    hashes = {name: sha for sha, name in (line.split("  ", 1) for line in lines)}
    expected = set().union(*(expected_paths(i, method) for i in range(1, 9)))
    if set(hashes) != expected or len(lines) != len(expected):
        raise ValueError(f"Expected exactly {len(expected)} registered files for {method}")
    with (RESULTS.parent / method / "evaluation_inputs.csv").open(encoding="utf-8", newline="") as f:
        finals = {"runs/" + row["path"]: row["sha256"] for row in csv.DictReader(f)}
    if finals != {k: v for k, v in hashes.items() if k.endswith("/final.pt")}:
        raise ValueError(f"{method} checkpoint selection differs from training records")
    for i in range(1, 9):
        pending = expected_paths(i, method)
        with tarfile.open(inputs / f"L{i:02}.tar.xz", "r:xz") as archive:
            for item in archive:
                if item.name not in pending or not item.isfile() or item.size > 16 * 1024**2:
                    raise ValueError(f"Unexpected archive entry {item.name!r}")
                pending.remove(item.name)
                with archive.extractfile(item) as stream:
                    put(root, item.name, stream.read(), hashes[item.name])
        if pending:
            raise ValueError(f"Missing inputs for L{i:02}: {sorted(pending)}")
    print(f"Verified {len(expected)} input files including {len(finals)} {method} checkpoints.")


def prepare(dest, sp_only=False):
    dest = dest.absolute()
    if dest.exists():
        raise FileExistsError(f"Choose a new directory. Already exists: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        root = Path(tmp) / "fwg"
        stage_runtime(root)
        stage_inputs(root)
        if not sp_only:
            stage_inputs(root, "ppo_bc")
        root.rename(dest)
    print(f"Ready in {dest}. No training or rollouts executed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, required=True)
    parser.add_argument("--sp-only", action="store_true", help="Stage only SP and selected human models")
    args = parser.parse_args()
    prepare(args.dest, args.sp_only)
