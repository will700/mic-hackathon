"""Lamella paths, dev ids and key for this folder's validation scripts (dev images only; holdout never listed)."""
import csv, json
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
LAM = ROOT / "data/fibsem"
_S = json.load(open(ROOT / "shared/splits/lamella_split.json"))
DEV = sorted(_S["dev"])
ROWS = {r["image_id"]: r for r in csv.DictReader(open(LAM / "data.csv"))}
KEY = {r["image_id"]: r for r in csv.DictReader(open(LAM / "key.csv"))}
