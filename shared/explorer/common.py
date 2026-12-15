"""Shared paths for the 1.8 explorer.

Raw data follows the team layout in README.md: data/{fibsem,cryoet,placenta}/ at the repository root (git-ignored).
The small files the browser loads are derived into data/_web/. Set MIC18_DATA to use another data folder.
"""
import json
import os
from pathlib import Path

# the repository root is the nearest folder above this file that holds AGENTS.md
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
DATA = Path(os.environ.get("MIC18_DATA", ROOT / "data"))
RAW = {"fibsem": DATA / "fibsem", "cryoet": DATA / "cryoet", "placenta": DATA / "placenta"}
WEB = DATA / "_web"  # safe to delete and rebuild


def out_dir(dataset: str) -> Path:
    d = WEB / dataset
    d.mkdir(parents=True, exist_ok=True)
    return d


def write_index(dataset: str, index: dict) -> None:
    (out_dir(dataset) / "index.json").write_text(json.dumps(index, separators=(",", ":")))
