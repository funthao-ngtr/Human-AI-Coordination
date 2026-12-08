"""Opt-in, deterministic compatibility patch for a dedicated Self-play clone.

Do not point this at a clone used by PPO-BC. The pinned original is unchanged.
"""
from pathlib import Path
import subprocess

WRAPPER = "src/human_aware_rl/rllib/rllib.py"
OLD = '            dense_reward = info["shaped_r_by_agent"]'
NEW = '            team_dense = sum(info["shaped_r_by_agent"])\n            dense_reward = (team_dense, team_dense)'


def patched_source(source):
    if source.count(OLD) != 1:
        raise ValueError("Expected one upstream reward anchor")
    result = source.replace(OLD, NEW, 1)
    compile(result, WRAPPER, "exec")
    return result


def prepare_team_shaping(repo, expected_commit):
    repo = Path(repo).resolve()
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo, text=True)
    if git("rev-parse", "HEAD").strip() != expected_commit:
        raise RuntimeError("Unexpected upstream commit")
    changed = set(git("diff", "--name-only", "HEAD").splitlines())
    if changed - {WRAPPER}:
        raise RuntimeError("Use a clean dedicated upstream clone")
    original = git("show", "HEAD:" + WRAPPER)
    expected = patched_source(original)
    path = repo / WRAPPER
    if path.read_text(encoding="utf-8") not in (original, expected):
        raise RuntimeError("Unexpected wrapper modifications")
    path.write_text(expected, encoding="utf-8")
