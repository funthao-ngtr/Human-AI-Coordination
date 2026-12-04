"""Index RLlib checkpoints, retaining the original trainer configuration."""
import json
from pathlib import Path

def write_json(path, data):
    path = Path(path); tmp = path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(data, indent=2, default=str)); tmp.replace(path)

def index(root):
    root = Path(root)
    records = []
    for p in sorted(root.rglob('checkpoint_*')):
        if not p.is_dir() or not (p/'algorithm_state.pkl').is_file():
            continue
        config = next((a/'config.pkl' for a in p.parents if (a/'config.pkl').is_file()), None)
        records.append({'checkpoint': str(p.relative_to(root)), 'config': str(config.relative_to(root)) if config and config.is_relative_to(root) else None, 'iteration': int(p.name.rsplit('_',1)[-1])})
    if not records:
        raise RuntimeError('No complete RLlib checkpoint found')
    write_json(root/'checkpoint_manifest.json', records)
    return records
