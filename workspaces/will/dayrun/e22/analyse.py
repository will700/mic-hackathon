# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""E22 report: share accepted and share of accepted top masks that are bad, per object, configuration and mode, each volume counted once
(intervals from redrawing volumes). Bad lines: (1) as E12: vote-Dice below the dataset's 25% quantile of GIVEN masks (loop + sealed);
(2) vote-Dice below 0.75; (3) below 0.70. Labelled volumes: real-label Dice of the accepted top, apart.
usage (repo root): uv run workspaces/will/dayrun/e22/analyse.py  -> e22/report_e22.md
"""
import glob, json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import evaluate as E  # noqa: E402
Q = E.truth_table().set_index("mask_id")
R = []
for f in glob.glob(f"{E.DW}/e22/*.json"):
    d = json.load(open(f))
    for r in d["rows"]:
        R.append(dict(case=d["case"], ds=d["dataset"], part=d["part"], config=r["config"], n=len(r["ids"]), top=r["top"],
                      top_src="given" if "/given_" in r["top"] else r["top"].split("/")[1],
                      q=Q.quality.get(r["top"], np.nan), real=r["real_dice_top"], **{m: r["verdict"][m] == "accept" for m in ("cautious", "balanced", "lenient")}))
R = pd.DataFrame(R)
MODES = {"cautious": .05, "balanced": .10, "lenient": .20}
out = ["# E22: the shipped judge's Accept on masks with real model mistakes (our own 11 models per volume)", "",
       "`judge_with_reference_accept` unchanged. Accepted = the verdict is accept; the accepted mask = the judge's top mask. Bad among accepted, each volume once "
       "(mean over volumes of the volume's bad share among its accepted draws, then over volumes that had an accept); 95% interval from redrawing volumes.", ""]


def vol_rate(g, col, bad):
    acc = g[g[col]]
    if not len(acc): return np.nan, np.nan, 0
    pv = acc.assign(b=bad[acc.index]).groupby("case").b.mean(); rng = np.random.default_rng(0)
    bs = [pv.iloc[rng.integers(0, len(pv), len(pv))].mean() for _ in range(2000)]
    return pv.mean(), (np.quantile(bs, .025), np.quantile(bs, .975)), acc.case.nunique()


for ds in ["vesicle", "placenta"]:
    G = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])]; line = E.fair_line(ds)   # audit fix: leave-one-out line (was the full-vote line, biased against own masks)
    D = R[(R.ds == ds) & (R.part != "labelled")]
    out += [f"## {ds}: {D.case.nunique()} volumes (loop + sealed; one and two masks on sealed only); bad line (E12) = vote Dice below {line:.3f}", "",
            "| configuration | draws | mode | accepted | bad among accepted, E12 line | below 0.75 | below 0.70 |", "|---|---|---|---|---|---|---|"]
    for cfg in ["one", "two", "rand3", "fam3", "all11", "g2o1"]:
        g = D[D.config == cfg]
        if not len(g): continue
        for m, tgt in MODES.items():
            cells = []
            for b in (g.q < line, g.q < .75, g.q < .70):
                v, ci, nv = vol_rate(g, m, b); cells.append("-" if not np.isfinite(v) else f"{v:.0%} ({ci[0]:.0%} to {ci[1]:.0%})")
            out.append(f"| {cfg} | {len(g)} ({g.case.nunique()} vol) | {m} (target {tgt:.0%}) | {g[m].mean():.0%} | " + " | ".join(cells) + " |")
    out.append("")
    one = D[D.config == "one"]
    if len(one):
        out += ["One mask, by recipe (balanced): accepted share and mean vote Dice of the accepted / rejected", "", "| recipe | accepted | Dice accepted | Dice not accepted |", "|---|---|---|---|"]
        for s, g in one.groupby("top_src"):
            out.append(f"| {s} | {g.balanced.mean():.0%} | {g.q[g.balanced].mean():.3f} | {g.q[~g.balanced].mean():.3f} |")
        out.append("")
    acc = D[D.balanced].sort_values("q").head(10)
    out += ["10 worst accepted (balanced):", ""] + [f"- {r.case} {r.config} top {r.top_src}: vote Dice {r.q:.3f}" for r in acc.itertuples()] + [""]
    L = R[(R.ds == ds) & (R.part == "labelled")]
    if len(L):
        out += [f"Labelled volumes ({L.case.nunique()}), real labels, nothing chosen from them:", ""]
        for cfg, g in L.groupby("config"):
            a = g[g.balanced]
            out.append(f"- {cfg}: {len(g)} draws, balanced accepts {g.balanced.mean():.0%}; accepted top real Dice min {a.real.min():.3f}, median {a.real.median():.3f}; not accepted median {g.real[~g.balanced].median():.3f}" if len(a) else f"- {cfg}: {len(g)} draws, none accepted")
        out.append("")
txt = "\n".join(out); open(os.path.join(HERE, "report_e22.md"), "w").write(txt); print(txt)
