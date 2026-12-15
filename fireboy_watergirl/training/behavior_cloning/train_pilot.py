"""Run pilot BC/HProxy with the existing Task 4 dataset; no environment needed."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import DataLoader, Subset

from .model import load_policy
from .pipeline import fit, seed_all

INTERFACE = "hh-v2-1952-native-tick"
ACTIONS = ["IDLE", "LEFT", "RIGHT", "JUMP", "LEFT_JUMP", "RIGHT_JUMP"]

def load_archive(root):
    root = root.resolve()
    prep = root / "preprocessing"
    if not (prep / "dataset.py").is_file():
        raise FileNotFoundError("Extract the dataset archive first: " + str(prep))
    sys.path.insert(0, str(prep))
    import dataset
    if Path(dataset.__file__).resolve() != prep / "dataset.py":
        raise RuntimeError("Imported the wrong dataset module")
    if dataset.ROOT.resolve() != root:
        raise RuntimeError("Archive ROOT does not match --data")
    return dataset

def audit(ds):
    memberships = {}
    for name, d in ds.items():
        m = d.manifest
        memberships[name] = (set(m.pair_key), set(m.fire_id) | set(m.water_id), set(m.episode_id))
        if len(d) == 0 or not np.isin(d.role, [0, 1]).all() or not np.isin(d.y, np.arange(6)).all():
            raise ValueError("Invalid sample metadata: " + name)
        if not ((d.ep_idx >= 0) & (d.ep_idx < len(m))).all():
            raise ValueError("Invalid episode index: " + name)
    keys = list(memberships)
    for i, a in enumerate(keys):
        for b in keys[i+1:]:
            if any(x & y for x,y in zip(memberships[a], memberships[b])):
                raise ValueError("Split overlap: " + a + " / " + b)

def indices(d, limit, seed):
    if limit is None or limit >= len(d):
        return np.arange(len(d))
    return np.sort(np.random.default_rng(seed).choice(len(d), limit, replace=False))

def summarize(c):
    support = c.sum(1)
    tp = c.diagonal()
    f1 = np.divide(2*tp, support+c.sum(0), out=np.zeros(6), where=(support+c.sum(0))>0)
    recall = np.divide(tp, support, out=np.zeros(6), where=support>0)
    return dict(samples=int(c.sum()), accuracy=float(tp.sum()/c.sum()),
                macro_f1=float(f1[support>0].mean()), support=support.tolist(),
                recall=[float(r) if s else None for r,s in zip(recall,support)],
                confusion_matrix=c.tolist())

@torch.inference_mode()
def evaluate(model, loader, d, idx, majority, device):
    groups = {"all": np.ones(len(idx), dtype=bool)}
    for role in np.unique(d.role[idx]):
        groups["role/" + ("fire" if role == 0 else "water")] = d.role[idx] == role
    for level in np.unique(d.level[idx]):
        groups["level/" + str(int(level))] = d.level[idx] == level
    matrices = {k: np.zeros((6,6), dtype=np.int64) for k in groups}
    base = {k: c.copy() for k,c in matrices.items()}
    pos = 0
    for x,y in loader:
        actual = y.numpy()
        if not np.array_equal(actual, d.y[idx[pos:pos+len(y)]]):
            raise ValueError("Validation loader order mismatch")
        pred = model(x.to(device)).argmax(-1).cpu().numpy()
        for k,mask in groups.items():
            selected = mask[pos:pos+len(y)]
            np.add.at(matrices[k], (actual[selected], pred[selected]), 1)
            np.add.at(base[k], (actual[selected], np.full(selected.sum(), majority)), 1)
        pos += len(y)
    if pos != len(idx):
        raise ValueError("Validation sample count mismatch")
    return {k: {"model": summarize(c), "train_majority_baseline": summarize(base[k])}
            for k,c in matrices.items()}

def plot_history(history, out):
    import csv
    rows = [{"epoch": h["epoch"], **{s+"_"+k: h[s][k] for s in ("train","validation")
                                      for k in ("loss","accuracy","macro_f1")}} for h in history]
    with (out/"learning_curve.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib unavailable; CSV curve saved", flush=True)
        return
    for metric in ("loss","accuracy","macro_f1"):
        fig, ax = plt.subplots()
        for s in ("train","validation"):
            ax.plot([r["epoch"] for r in rows], [r[s+"_"+metric] for r in rows], marker="o", label=s)
        ax.set(xlabel="Epoch", ylabel=metric, title=metric)
        ax.legend()
        fig.tight_layout()
        fig.savefig(out/(metric+".png"), dpi=140)
        plt.close(fig)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=Path("human-data/FireWater_Human_Model_Data"))
    p.add_argument("--purpose", choices=["bc","hproxy","both"], default="both")
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--epochs", type=int, default=5)
    p.add_argument("--batch-size", type=int, default=256)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--device", choices=["cpu","cuda"], default="cpu")
    p.add_argument("--threads", type=int, default=2)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    if a.smoke and a.device != "cpu":
        p.error("Smoke test is CPU-only")
    if min(a.epochs,a.batch_size,a.threads) < 1:
        p.error("Positive epochs, batch size and threads required")
    torch.set_num_threads(a.threads)
    seed_all(a.seed)
    archive = load_archive(a.data)
    datasets = {f"{purpose}_{split}": archive.HumanModelData(purpose, split, normalize=False)
                for purpose in ("bc","hproxy") for split in ("train","val")}
    audit(datasets)
    print("Four-split pair/player/episode overlap audit PASS", flush=True)
    a.output.mkdir(parents=True, exist_ok=False)
    for purpose in ("bc","hproxy") if a.purpose == "both" else (a.purpose,):
        tr, va = datasets[purpose+"_train"], datasets[purpose+"_val"]
        ti = indices(tr, 2048 if a.smoke else None, a.seed)
        vi = indices(va, 1024 if a.smoke else None, a.seed)
        train = DataLoader(Subset(archive.make_torch_dataset(tr), ti.tolist()), batch_size=a.batch_size,
                           shuffle=True, generator=torch.Generator().manual_seed(a.seed), num_workers=0)
        val = DataLoader(Subset(archive.make_torch_dataset(va), vi.tolist()), batch_size=a.batch_size,
                         shuffle=False, num_workers=0)
        print(f"{purpose}: train={len(ti)}, val={len(vi)}", flush=True)
        out = a.output/purpose
        fingerprint = hashlib.sha256()
        for split in ("train","val"):
            for path in (a.data/purpose/(split+"_manifest.csv"),
                         a.data/"data"/"samples"/(purpose+"_"+split+".npz")):
                with path.open("rb") as f:
                    for chunk in iter(lambda: f.read(1024*1024), b""):
                        fingerprint.update(chunk)
        mode = "smoke" if a.smoke else "pilot"
        split_id = "fw-hm-prep-v1/"+purpose+"/"+mode+"/"+fingerprint.hexdigest()
        h = fit(train, val, output=out, purpose=purpose, interface_id=INTERFACE,
                split_id=split_id, seed=a.seed, epochs=1 if a.smoke else a.epochs,
                device=a.device)
        np.savez_compressed(out/"sample_indices.npz", train=ti, validation=vi)
        policy = load_policy(out/"best.pt", interface_id=INTERFACE, device=a.device)
        majority = int(np.bincount(tr.y[ti].astype(int), minlength=6).argmax())
        result = evaluate(policy,val,va,vi,majority,a.device)
        best = min(h, key=lambda row: row["validation"]["loss"])
        report = dict(mode=mode, purpose=purpose, interface_id=INTERFACE, split_id=split_id,
                      seed=a.seed, best_epoch=best["epoch"], train_samples=len(ti), val_samples=len(vi),
                      majority_action=ACTIONS[majority], action_labels=ACTIONS,
                      macro_f1_definition="mean over actions present in the evaluated group",
                      groups=result)
        (out/"evaluation.json").write_text(json.dumps(report, indent=2))
        plot_history(h,out)
        overall = result["all"]["model"]
        print(f"{purpose.upper()} {mode.upper()} PASS | best_epoch={best['epoch']} | "
              f"val_loss={best['validation']['loss']:.4f} | accuracy={overall['accuracy']:.4f} | "
              f"macro_f1={overall['macro_f1']:.4f}", flush=True)
    print("Completed " + ("real-data smoke (not a model-quality test)" if a.smoke else "pilot training"), flush=True)

if __name__ == "__main__":
    main()
