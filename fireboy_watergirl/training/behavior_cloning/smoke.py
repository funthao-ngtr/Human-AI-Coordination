"""Synthetic test only; does not establish dataset or native-env compatibility."""
import tempfile
from pathlib import Path
import torch
from torch.utils.data import DataLoader, TensorDataset
from .model import load_policy
from .pipeline import fit

def main():
    g = torch.Generator().manual_seed(1)
    with tempfile.TemporaryDirectory() as tmp:
        for purpose in ("bc", "hproxy"):
            x = torch.randn(64, 1952, generator=g)
            y = torch.randint(6, (64,), generator=g)
            train = DataLoader(TensorDataset(x[:48], y[:48]), batch_size=16)
            val = DataLoader(TensorDataset(x[48:], y[48:]), batch_size=16)
            out = Path(tmp)/purpose
            h = fit(train, val, output=out, purpose=purpose, interface_id="synthetic",
                    split_id=purpose, epochs=2)
            model = load_policy(out/"best.pt", interface_id="synthetic")
            assert model.act(x[:4]).shape == (4,)
            assert torch.isfinite(torch.tensor(h[-1]["validation"]["loss"]))
    print("Synthetic smoke PASS")

if __name__ == "__main__":
    main()
