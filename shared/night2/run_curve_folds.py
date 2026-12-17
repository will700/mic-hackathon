# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "scipy", "tifffile", "imagecodecs"]
# ///
"""Runs `closed_loop_lamella_curve.py` unchanged on a subset of its folds, so two GPU processes can share its 25 fold x seed units.
Both append to the same rows.jsonl (resumable, keyed by fold/seed/K/strategy/draw); a final plain run of the curve script then
skips all cached units and writes the full report. Night 2 runner, 17 Dec 06:20 UK.
Usage: shared/overnight/launch -n n2-cl-lam-curve-f34 -m 8 -t 4 -g 24 -- uv run shared/night2/run_curve_folds.py 3 4
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import closed_loop_lamella_curve as C  # noqa: E402

folds = [int(x) for x in sys.argv[1:]]
assert folds and all(0 <= f <= 4 for f in folds), folds
C.CONFIG["folds"] = folds
sys.argv = [sys.argv[0]]
C.main()
