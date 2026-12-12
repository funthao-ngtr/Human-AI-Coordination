"""Reference HH-v2 transition adapter; no training or implicit split."""
import gzip
import json
import numpy as np
from src.firewater.collection import validate_episode, AGENTS, OBS_SIZE

def iter_samples(path, *, include_timeout=True):
    """Yield (role, pre-action float32 observation, integer action).
    Caller must split complete episodes by pair BEFORE calling this function.
    Only valid non-practice training-level episodes are admitted.
    """
    with open(path, "rb") as f:
        meta = validate_episode(f)
    if not meta["valid"] or meta["split"] != "train":
        raise ValueError("Expected valid training-level episode")
    if meta["truncated"] and not include_timeout:
        return
    with gzip.open(path, "rt", encoding="utf-8") as f:
        obs = json.loads(next(f))["observation"]
        for line in f:
            row = json.loads(line)
            if row["type"] == "footer":
                break
            for i, role in enumerate(AGENTS):
                x = np.asarray(obs[role], dtype=np.float32)
                if x.shape != (OBS_SIZE,) or x[0] != i or not np.isfinite(x).all():
                    raise ValueError("Invalid role observation")
                yield role, x, int(row["action"][i])
            obs = row["next_observation"]
