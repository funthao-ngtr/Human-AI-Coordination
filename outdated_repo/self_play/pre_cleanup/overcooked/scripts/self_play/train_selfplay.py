"""Run from the project root using the verified Python environment."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from overcooked.training.self_play.training_pipeline import parser, run

if __name__ == '__main__':
    run(parser().parse_args())
