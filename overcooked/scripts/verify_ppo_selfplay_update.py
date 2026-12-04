"""Compatibility entry point for existing notebooks; use scripts/self_play/verify_ppo_selfplay_update.py for new runs."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parent / "self_play" / "verify_ppo_selfplay_update.py"), run_name="__main__")
