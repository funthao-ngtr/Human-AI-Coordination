"""Compatibility entry point for existing notebooks; use scripts/self_play/train_selfplay.py for new runs."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parent / "self_play" / "train_selfplay.py"), run_name="__main__")
