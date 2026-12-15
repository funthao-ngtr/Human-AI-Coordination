"""Environment-independent supervised training on pre-existing split loaders."""
import json
import random
from pathlib import Path
import numpy as np
import torch
from torch import nn
from .model import HumanModel

def seed_all(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

def run_epoch(model, loader, device, optimizer=None):
    training = optimizer is not None
    model.train(training)
    n_actions = model.config["action_dim"]
    cm = torch.zeros(n_actions, n_actions, dtype=torch.long)
    total = count = 0
    with torch.set_grad_enabled(training):
        for x, y in loader:
            x = torch.as_tensor(x, dtype=torch.float32, device=device)
            y = torch.as_tensor(y, device=device)
            if x.ndim != 2 or x.shape[1] != model.config["obs_dim"] or not torch.isfinite(x).all():
                raise ValueError("Invalid observations")
            if y.ndim != 1 or len(y) != len(x) or y.is_floating_point() or ((y < 0) | (y >= n_actions)).any():
                raise ValueError("Invalid action labels")
            y = y.long()
            logits = model(x)
            loss = nn.functional.cross_entropy(logits, y)
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite loss")
            if training:
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                optimizer.step()
            total += loss.item() * len(y)
            count += len(y)
            indices = (y*n_actions + logits.detach().argmax(-1)).cpu()
            cm += torch.bincount(indices, minlength=n_actions**2).reshape(n_actions,n_actions)
    if not count:
        raise ValueError("Empty loader")
    c = cm.numpy()
    tp = c.diagonal()
    support = c.sum(1)
    predicted = c.sum(0)
    recall = np.divide(tp, support, out=np.zeros(n_actions), where=support>0)
    f1 = np.divide(2*tp, support+predicted, out=np.zeros(n_actions), where=support+predicted>0)
    return dict(loss=total/count, accuracy=float(tp.sum()/count),
                macro_f1=float(f1[support>0].mean()), recall=recall.tolist(),
                support=support.tolist(), confusion_matrix=c.tolist(), samples=count)

def fit(train_loader, val_loader, *, output, purpose, interface_id, split_id,
        obs_dim=1952, action_dim=6, hidden=(256,128), seed=0, epochs=20,
        patience=5, lr=0.001, device="cpu"):
    if purpose not in ("bc", "hproxy") or not interface_id or not split_id:
        raise ValueError("Explicit model purpose and interface/split identity required")
    if epochs < 1 or patience < 1:
        raise ValueError("Invalid training schedule")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    seed_all(seed)
    model = HumanModel(obs_dim, action_dim, hidden).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    history = []
    best = float("inf")
    stale = 0
    for epoch in range(1, epochs+1):
        tr = run_epoch(model, train_loader, device, optimizer)
        va = run_epoch(model, val_loader, device)
        history.append(dict(epoch=epoch, train=tr, validation=va))
        (output/"history.json").write_text(json.dumps(history, indent=2))
        improved = va["loss"] < best
        if improved:
            best, stale = va["loss"], 0
            torch.save(dict(model=model.state_dict(), model_config=model.config,
                            interface_id=interface_id, split_id=split_id, purpose=purpose,
                            seed=seed, epoch=epoch, validation=va, stage="pilot"),
                       output/"best.pt")
        else:
            stale += 1
        if stale >= patience:
            break
    return history
