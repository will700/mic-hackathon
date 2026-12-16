# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn"]
# ///
"""E46: with 3 to 5 given 3D masks, does judge v6's Accept keep its promise, and does it still if the order is Fred's average of ranks (E41)?
v6's Accept with 3+ masks (vesicle; placenta) = the top mask's median overlap with the others >= accept_floor (shared/app/mask_inbox/judge/numbers.json:
0.748 vesicle, 0.792 placenta), the same in every mode. Replayed exactly from the E41 cache (data/_work/dayrun/e41/: per draw the v6 rank score, the
reference, the median overlap, the truth), so only the choice of top mask differs between rules.
Bad = truth below the fair line: the 25% quantile of the given masks' leave-one-out Dice (data/_work/dayrun/e22fix/loo.json; E22 audit), per object.
Truth per given mask = its leave-one-out Dice (fixed, independent of the draw; the E41 draw-wise truth changes scale with the parity of the masks left out). Mask ids recovered by replaying E41's seeded draws, checked against the stored reference values.
Labelled volumes: truth = real label; bad = below the 25% quantile of the given masks' real Dice on those volumes.
usage (repo root): uv run workspaces/will/dayrun/e46/accept_small.py"""
import glob, json, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
FLOOR = {"vesicle": 0.748, "placenta": 0.792}
L = pd.DataFrame(json.load(open(f"{REPO}/data/_work/dayrun/e22fix/loo.json"))).T
LINE = {ds: float(d.loo.astype(float).quantile(.25)) for ds, d in L.groupby("ds")}
W = f"{REPO}/data/_work/overnight"; T1 = json.load(open(f"{W}/t1/split.json"))
SRC = {"vesicle": ("data/cryoet/CryoET_Synaptic_Vesicle", ".tiff"), "placenta": ("data/placenta/Hackathon", ".tif")}
RECIPES = ["u2d_s0", "u2d_s1", "u2d_short", "u2d_small", "u2d_3dir", "u3d_s0", "u3d_s1", "u3d_few", "u2d_s2", "u2d_lowres", "u3d_long"]


def draw_ids(c, ds):
    """Replays the seeded draws of e41/v6_small.run_case (same rng, same order) to recover which masks each cached row holds."""
    d, ext = SRC[ds]; info = T1[c]
    gk = sorted(f"{c}/given_{f.split('_pred_')[1][:-len('.tif')]}" for f in glob.glob(f"{REPO}/{d}/segmentations/{c}_pred_*.tif"))
    h = 1 - info["half"] if info["part"] == "loop" else 0
    ok = sorted(f"{c}/{r}" for r in RECIPES if os.path.exists(f"{W}/t1/masks/{c}__{r}__h{h}.npz"))
    rng = np.random.default_rng(int.from_bytes(c.encode(), "little") % 2**32); sets = []
    for k in (3, 4, 5):
        for _ in range(8):
            if info["part"] == "labelled": sets.append(("labelled", list(rng.choice(gk, k, replace=False))))
            elif len(gk) - k >= 3: sets.append(("given", list(rng.choice(gk, k, replace=False))))
            sets.append(("own", list(rng.choice(ok, k, replace=False))))
    return [x for x in sets if not (x[0] == "own" and info["part"] == "labelled")]


import sys; sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "../e1"))
import evaluate as E
X = E.load_checks()["e3sub_ens1_dice"]
rows = []; checked = 0
for f in glob.glob(f"{REPO}/data/_work/dayrun/e41/*.json"):
    d = json.load(open(f)); ids_all = draw_ids(d["case"], d["ds"]); assert len(ids_all) == len(d["rows"]), (d["case"], len(ids_all), len(d["rows"]))
    for r, (kind, ids) in zip(d["rows"], ids_all):
        assert kind == r["kind"]
        assert np.allclose([float(X.get(i, np.nan)) for i in ids], r["ref"], equal_nan=True), (d["case"], ids); checked += 1
        if r["kind"] == "own": continue
        if r["kind"] == "given": r["truth"] = [float(L.loo[i]) for i in ids]   # fixed per-mask truth: Dice with the vote of the 7 other given masks
        t = np.array(r["truth"]); ref = np.array(r["ref"]); ag = np.array(r["agree"]); v6 = np.array(r["v6"])
        if np.isnan(ref).any(): continue
        avg = pd.Series(ref).rank().values + pd.Series(ag).rank().values
        for name, s in (("v6 as it is", v6), ("average of ranks (Fred)", avg), ("reference", ref)):
            top = int(np.argmax(s + 1e-9 * np.arange(len(s))))
            rows.append(dict(ds=d["ds"], case=d["case"], kind=r["kind"], k=r["k"], rule=name, accept=ag[top] >= FLOOR[d["ds"]], truth=t[top], best=t[top] >= t.max() - 1e-12))
R = pd.DataFrame(rows)
lab_line = {ds: float(np.quantile([x for f in glob.glob(f"{REPO}/data/_work/dayrun/e41/*.json") for r in json.load(open(f))["rows"] if r["kind"] == "labelled"
                                   and json.load(open(f))["ds"] == ds for x in r["truth"]], .25)) for ds in ("vesicle", "placenta")}
R["bad"] = [t < (lab_line[ds] if kind == "labelled" else LINE[ds]) for t, ds, kind in zip(R.truth, R.ds, R.kind)]
rng = np.random.default_rng(0)
out = ["# E46: judge v6's Accept with 3 to 5 given 3D masks, with v6's order and with Fred's average of ranks", "",
       f"Bad line (25% quantile): given vesicle {LINE['vesicle']:.3f}, placenta {LINE['placenta']:.3f}; labelled (real Dice) vesicle {lab_line['vesicle']:.3f}, placenta {lab_line['placenta']:.3f}.",
       "Accepted = share of draws where the top mask is accepted; bad among accepted with a 95% interval from redrawing volumes. Placenta v6 = the version before 19:02 (image-coupled vote at every size).", "",
       "| object | masks | rule | draws | accepted | bad among accepted | top mask is bad (all draws) |", "|---|---|---|---|---|---|---|"]
for (ds, kind, k, rule), g in R.groupby(["ds", "kind", "k", "rule"]):
    a = g[g.accept]
    cases = a.case.unique()
    if len(a):
        per = a.groupby("case").bad.agg(["sum", "count"])
        bs = []
        for _ in range(1000):
            s = per.loc[rng.choice(per.index, len(per))]; bs.append(s["sum"].sum() / s["count"].sum())
        ci = f"{a.bad.mean():.1%} ({np.percentile(bs, 2.5):.1%} to {np.percentile(bs, 97.5):.1%})"
    else:
        ci = "none accepted"
    out.append(f"| {ds} ({kind}) | {k} | {rule} | {len(g)} | {g.accept.mean():.0%} | {ci} | {g.bad.mean():.0%} |")
print("rows checked", checked); txt = "\n".join(out); print(txt)
if __name__ == "__main__": open(os.path.join(HERE, "report_e46_tables.md"), "w").write(txt)   # report_e46.md holds the summary; imports must not overwrite it
