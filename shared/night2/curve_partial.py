# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""Partial report of the lamella learning curve (closed_loop_lamella_curve.py) from its cached rows, while it still runs.

Uses only fold x seed units with every (budget, strategy, draw) row present, and the same maths as the
script's own report (per-sequence mean error per strategy, difference to random, guards.cluster_bootstrap_ci).
Writes shared/night2/out_closed_loop_lamella_curve_PARTIAL.md (no receipt; the full run writes its own).

Usage: uv run shared/night2/curve_partial.py [--small]
"""
from __future__ import annotations

import json
import pathlib
import sys
from collections import defaultdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guards  # noqa: E402

SMALL = "--small" in sys.argv  # the K = 3, 5 extra (run_curve_small.py)
ROWS = HERE.parents[1] / ("data/_work/night2/closed_loop_lamella_curve" + ("_small" if SMALL else "") + "/rows.jsonl")
OUT = HERE / ("out_closed_loop_lamella_curve" + ("_small" if SMALL else "") + "_PARTIAL.md")
BUDGETS = [3, 5] if SMALL else [10, 15, 20]
ORDER = ["base", "random", "arrival", "mc_worst_1m", "mc_diverse_1m", "mc_diverse_3m", "oracle"]


def main():
    rows, seen = [], set()
    for l in open(ROWS):  # keep the first row per (fold, seed, budget, strategy, draw): two processes may overlap
        r = json.loads(l)
        key = (r["fold"], r["seed"], r["budget"], r["strategy"], r["draw"])
        if key not in seen:
            seen.add(key)
            rows.append(r)
    by_unit = defaultdict(list)
    for r in rows:
        by_unit[(r["fold"], r["seed"])].append(r)
    strategies = [s for s in ORDER if any(r["strategy"] == s for r in rows)]
    need = {(k, s, d) for k in BUDGETS for s in strategies for d in (range(3) if s == "random" else [0])}
    done = sorted(u for u, rs in by_unit.items() if need <= {(r["budget"], r["strategy"], r["draw"]) for r in rs})
    use = [r for u in done for r in by_unit[u]]
    lines = [f"# Lamella learning curve, PARTIAL ({len(done)} of 25 fold x seed units complete)", "",
             f"Units used (fold, seed): {done}. Rows read: {len(rows)}. Same maths as `closed_loop_lamella_curve.py`; "
             "no receipt. Held-out wrong pixels, mean over sequences; difference to random in pp with a 95% sequence-bootstrap CI "
             "(negative = fewer wrong pixels than random).", "",
             "| K | Strategy | Held-out seq error | Δ vs random (pp, 95% CI) | fold×seed runs beating random |", "|---:|---|---:|---|---:|"]
    for k in BUDGETS:
        seq = {}
        for s in strategies:
            acc = defaultdict(list)
            for r in use:
                if r["budget"] == k and r["strategy"] == s:
                    for sq, v in r["per_seq_err"].items():
                        acc[sq].append(v)
            seq[s] = {sq: float(np.mean(v)) for sq, v in acc.items()}
        unit_err = defaultdict(dict)
        for u in done:
            for s in strategies:
                e = [r["seq_err"] for r in by_unit[u] if r["budget"] == k and r["strategy"] == s]
                unit_err[u][s] = float(np.mean(e))
        for s in strategies:
            m = 100 * np.mean(list(seq[s].values()))
            if s in ("base", "random"):
                ci_s, win = "—", "—"
            else:
                ci = guards.cluster_bootstrap_ci({q: 100 * (seq[s][q] - seq["random"][q]) for q in seq[s]})
                ci_s = f"{ci['mean']:+.2f} ({ci['ci_lo']:+.2f} to {ci['ci_hi']:+.2f})"
                win = f"{sum(unit_err[u][s] < unit_err[u]['random'] for u in done)}/{len(done)}"
            lines.append(f"| {k} | `{s}` | {m:.2f}% | {ci_s} | {win} |")
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
