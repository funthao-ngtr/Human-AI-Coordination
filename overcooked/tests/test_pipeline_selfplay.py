"""Compatibility test entry point for existing discovery commands."""
import runpy
from pathlib import Path

PipelineTests = runpy.run_path(str(Path(__file__).resolve().parent / "self_play" / "test_pipeline_selfplay.py"))["PipelineTests"]
