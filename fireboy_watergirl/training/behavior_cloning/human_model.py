"""Pilot role-conditioned BC/HProxy. The final environment is not frozen."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import random
import sys

import numpy as np
import torch
from torch import nn

ACTIONS = ('IDLE', 'LEFT', 'RIGHT', 'JUMP', 'LEFT_JUMP', 'RIGHT_JUMP')
INTERFACE = 'fw-hm-prep-v1-native-1952-tick1'
ROOT = Path(__file__).resolve().parents[2]
# Original main-branch encoder and actions, not the V2.x PPO interface.
NATIVE_BLOBS = {'observations.py': '5bf4c083605a2b49c0729da74f504c6dc39a9e80',
                'actions.py': 'f9b94cc747f771b8e85557455c27a820a6d221a9'}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_text_blob(path):
    raw = Path(path).read_bytes().replace(b'\r\n', b'\n')
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()


class HumanPolicy(nn.Module):
    def __init__(self, obs_dim, n_actions=6, hidden=(256, 128), dropout=0.1):
        super().__init__()
        self.spec = dict(obs_dim=obs_dim, n_actions=n_actions, hidden=list(hidden), dropout=dropout)
        layers = []
        for a, b in zip((obs_dim, *hidden), hidden):
            layers += [nn.Linear(a, b), nn.ReLU(), nn.Dropout(dropout)]
        self.net = nn.Sequential(*layers, nn.Linear(hidden[-1], n_actions))

    def forward(self, x):
        return self.net(x)


class Metrics:
    def __init__(self):
        self.cm = np.zeros((6, 6), dtype=np.int64)
        self.nll = 0.0

    def add(self, y, pred, nll):
        np.add.at(self.cm, (y, pred), 1)
        self.nll += float(np.sum(nll))

    def result(self):
        c = self.cm
        support = c.sum(axis=1)
        predicted = c.sum(axis=0)
        tp = np.diag(c)
        recall = np.divide(tp, support, out=np.zeros(6), where=support > 0)
        f1 = np.divide(2 * tp, support + predicted, out=np.zeros(6), where=support + predicted > 0)
        n = int(c.sum())
        return dict(samples=n, loss=self.nll/max(n, 1), accuracy=float(tp.sum()/max(n, 1)),
                    idle_baseline=float(support[0]/max(n, 1)), macro_f1=float(f1[support > 0].mean()) if n else 0.,
                    per_action={a: dict(support=int(support[i]), predicted=int(predicted[i]),
                        recall=float(recall[i]), f1=float(f1[i])) for i, a in enumerate(ACTIONS)}, confusion_matrix=c.tolist())


def open_handoff(root, set_name):
    root = Path(root).resolve()
    prep = root / 'preprocessing'
    config = json.loads((root / 'configs/preprocessing_config.json').read_text())
    if (config['version'], config['obs_dim'], tuple(config['action_names'])) != ('fw-hm-prep-v1', 1952, ACTIONS):
        raise ValueError('Unsupported handoff schema; implement a new converter, never pad/truncate.')
    # The bundled loader resolves SAMPLE_DIR relative to its own common.py.
    sys.path.insert(0, str(prep))
    from dataset import HumanModelData
    if Path(sys.modules['dataset'].__file__).resolve() != prep / 'dataset.py':
        raise RuntimeError('Wrong dataset module imported')
    # Recheck group isolation across all four manifests, before training either model.
    import pandas as pd
    participants, pairs, episodes = set(), set(), set()
    hashes = {}
    for group in ('bc', 'hproxy'):
        for subset in ('train', 'val'):
            path = root / group / f'{subset}_manifest.csv'
            m = pd.read_csv(path)
            p = set(m.fire_id) | set(m.water_id)
            q, e = set(m.pair_key), set(m.episode_id)
            if participants & p or pairs & q or episodes & e or len(e) != len(m):
                raise ValueError('Cross-split overlap or duplicated episode')
            participants |= p; pairs |= q; episodes |= e
            hashes[f'{group}_{subset}'] = digest(path)
    train = HumanModelData(set_name, 'train', normalize=False)
    val = HumanModelData(set_name, 'val', normalize=False)
    hashes.update({f'{set_name}_{s}_index': digest(root / 'data/samples' / f'{set_name}_{s}.npz') for s in ('train', 'val')})
    hashes['preprocessing_config'] = digest(root / 'configs/preprocessing_config.json')
    hashes['split_config'] = digest(root / 'configs/split_config.json')
    hashes['dataset_loader'] = digest(prep / 'dataset.py')
    for ds in (train, val):
        if (not len(ds) or not np.isin(ds.y, np.arange(6)).all() or not np.isin(ds.role, [0, 1]).all()
                or not np.isin(ds.level, np.arange(1, 9)).all() or np.any(ds.ep_idx < 0)
                or np.any(ds.ep_idx >= len(ds.episode_ids)) or np.any(ds.t < 0)):
            raise ValueError('Invalid sample index')
    return train, val, hashes


def epoch(model, ds, device, batch_size, seed, number, strategy='uniform', optimizer=None, weights=None, limit=None):
    training = optimizer is not None
    model.train(training)
    indices = ds.epoch_indices(seed, number, strategy if training else 'uniform', shuffle=training)
    if limit is not None:
        indices = indices[:limit * batch_size]
    overall = Metrics()
    groups = {}
    objective = 0.0
    denominator = 0.0
    for start in range(0, len(indices), batch_size):
        ix = indices[start:start+batch_size]
        x, y = ds.get_batch(ix)
        if x.shape != (len(ix), model.spec['obs_dim']) or not np.isfinite(x).all() or not np.isin(y, np.arange(6)).all():
            raise ValueError('Invalid batch')
        if model.spec['obs_dim'] == 1952 and not np.array_equal(x[:, 0], ds.role[ix]):
            raise ValueError('Role encoding mismatch')
        x = torch.as_tensor(x, dtype=torch.float32, device=device)
        target = torch.as_tensor(y, dtype=torch.long, device=device)
        with torch.set_grad_enabled(training):
            logits = model(x)
            nll = nn.functional.cross_entropy(logits, target, reduction='none')
            w = weights[target] if training and weights is not None else torch.ones_like(nll)
            loss = (nll * w).sum() / w.sum()
            if not torch.isfinite(loss):
                raise RuntimeError('Nonfinite loss')
            if training:
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                nn.utils.clip_grad_norm_(model.parameters(), 5.0, error_if_nonfinite=True)
                optimizer.step()
        pred = logits.detach().argmax(1).cpu().numpy()
        raw = nll.detach().cpu().numpy()
        overall.add(y, pred, raw)
        objective += float((nll.detach()*w).sum()); denominator += float(w.sum())
        for key, values in [('level', ds.level[ix]), ('role', ds.role[ix])]:
            for value in np.unique(values):
                mask = values == value
                groups.setdefault(f'{key}_{int(value)}', Metrics()).add(y[mask], pred[mask], raw[mask])
    if denominator == 0:
        raise ValueError('Empty split')
    result = overall.result()
    result['optimization_loss'] = objective / denominator
    result['groups'] = {k: v.result() for k, v in groups.items()}
    return result


def fit(args):
    random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)
    device = torch.device('cuda' if args.device == 'auto' and torch.cuda.is_available() else 'cpu' if args.device == 'auto' else args.device)
    train, val, hashes = open_handoff(args.data, args.model)
    out = Path(args.out); out.mkdir(parents=True, exist_ok=False)
    model = HumanPolicy(1952, hidden=tuple(args.hidden), dropout=args.dropout).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    weights = None if args.class_weights == 'none' else torch.as_tensor(train.class_weights(args.class_weights), device=device)
    meta = dict(interface=INTERFACE, action_repeat=1, action_names=list(ACTIONS), normalize=False,
                model_group=args.model, pilot_only=True, smoke=args.smoke, split_hashes=hashes,
                native_target_blobs=NATIVE_BLOBS,
                spec=model.spec, torch_version=str(torch.__version__), config=vars(args))
    (out/'run_config.json').write_text(json.dumps(meta, indent=2))
    best, best_epoch, history = float('inf'), 0, []
    for n in range(1, (1 if args.smoke else args.epochs)+1):
        t = epoch(model, train, device, args.batch_size, args.seed, n, args.sampling, opt, weights, 4 if args.smoke else None)
        v = epoch(model, val, device, args.batch_size, args.seed, n, limit=4 if args.smoke else None)
        history.append(dict(epoch=n, train=t, val=v, loss_gap=v['loss']-t['loss']))
        if v['loss'] < best:
            best, best_epoch = v['loss'], n
            torch.save(dict(meta=meta, state_dict=model.state_dict(), epoch=n, val=v), out/'best.pt')
        (out/'history.json').write_text(json.dumps(history, indent=2))
        with (out/'learning_curve.csv').open('w', newline='') as f:
            fields = ['epoch', 'train_loss', 'val_loss', 'train_accuracy', 'val_accuracy', 'train_macro_f1', 'val_macro_f1', 'loss_gap']
            writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader()
            for row in history:
                writer.writerow({'epoch': row['epoch'], 'loss_gap': row['loss_gap'], **{
                    f'{split}_{k}': row[split][k] for split in ('train','val') for k in ('loss','accuracy','macro_f1')}})
        print(f"{args.model} epoch={n} train_NLL={t['loss']:.4f} val_NLL={v['loss']:.4f} val_F1={v['macro_f1']:.4f}", flush=True)
        if n-best_epoch >= args.patience:
            break
    (out/'summary.json').write_text(json.dumps(dict(best_epoch=best_epoch, best_val_nll=best, pilot_only=True, smoke=args.smoke), indent=2))


def load_policy(checkpoint, device='cpu'):
    ckpt = torch.load(checkpoint, map_location=device, weights_only=True)
    m = ckpt['meta']
    if m['interface'] != INTERFACE or m['action_names'] != list(ACTIONS) or m['action_repeat'] != 1 or m['normalize'] or m['spec']['obs_dim'] != 1952 or m['spec']['n_actions'] != 6:
        raise ValueError('Incompatible policy interface')
    model = HumanPolicy(**m['spec']).to(device)
    model.load_state_dict(ckpt['state_dict']); model.eval()
    return model, m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', required=True); p.add_argument('--model', choices=['bc','hproxy'], required=True)
    p.add_argument('--out', required=True); p.add_argument('--seed', type=int, default=2026)
    p.add_argument('--epochs', type=int, default=20); p.add_argument('--patience', type=int, default=5)
    p.add_argument('--batch-size', type=int, default=512); p.add_argument('--lr', type=float, default=3e-4)
    p.add_argument('--hidden', type=int, nargs='+', default=[256,128]); p.add_argument('--dropout', type=float, default=.1)
    p.add_argument('--sampling', choices=['uniform','episode_balanced','participant_balanced','pair_balanced'], default='uniform')
    p.add_argument('--class-weights', choices=['none','sqrt_inverse','inverse'], default='none')
    p.add_argument('--device', default='auto'); p.add_argument('--smoke', action='store_true')
    a = p.parse_args()
    if not 0 <= a.seed < 2**32 or min(a.epochs, a.patience, a.batch_size, *a.hidden) <= 0 or a.lr <= 0 or not 0 <= a.dropout < 1:
        p.error('Invalid training hyperparameters')
    fit(a)


if __name__ == '__main__':
    main()
