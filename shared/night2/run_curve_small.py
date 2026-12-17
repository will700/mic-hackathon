# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "scipy", "tifffile", "imagecodecs"]
# ///
"""Exploratory extra (not pre-registered), Night 2 runner, 17 Dec 08:50 UK: `closed_loop_lamella_curve.py` unchanged except
budgets K = 3 and 5 and its own output folder, on the folds given. Question: 4A (3 seeds) found no clear gain at K = 3 or 5
but was under-powered (random draws differ by ~0.55 pp); does the 25-run design settle it?
Rows: data/_work/night2/closed_loop_lamella_curve_small/rows.jsonl; report: shared/night2/out_closed_loop_lamella_curve_small.md.
Usage: shared/overnight/launch -n n2-curve-small-a -m 8 -t 3 -g 24 -- uv run shared/night2/run_curve_small.py 0 1
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import closed_loop_lamella_curve as C  # noqa: E402

folds = [int(x) for x in sys.argv[1:]]
assert folds and all(0 <= f <= 4 for f in folds), folds
C.CONFIG["folds"] = folds
C.CONFIG["budgets"] = [3, 5]
C.OUT_DIR = C.REPO / "data/_work/night2/closed_loop_lamella_curve_small"
C.REPORT_MD = HERE / "out_closed_loop_lamella_curve_small.md"
sys.argv = [sys.argv[0]]
C.main()
