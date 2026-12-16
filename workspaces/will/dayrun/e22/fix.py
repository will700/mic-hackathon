# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E22 fix: the smallest stricter rule that restores the vesicle Accept promise on our own model masks, chosen inside 5 volume folds.
Situations: 1-2 masks (score = the top mask's order score against the @loop reference, as the shipped judge ranks; sealed volumes only)
and 3+ masks (score = the top mask's median overlap with the others, parsed from the judge's 'why'). Bad = vote Dice below the E12 line (0.815).
For each mode (target 5/10/20% bad among accepted): on 4 folds, the lowest cut whose accepted draws are at most the target bad (and at least 5 accepted), applied to the 5th.
Cost on the given masks: share of given masks (1 mask, sealed) / given volumes (all masks) still accepted under the new cut.
usage (repo root): uv run workspaces/will/dayrun/e22/fix.py given    (cache data/_work/dayrun/e22fix/given.json, GPU)
                   uv run workspaces/will/dayrun/e22/fix.py report   -> e22/report_e22_fix.md"""
import glob, json, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "../reference"))
CACHE = os.path.join(REPO, "data/_work/dayrun/e22fix/given.json")
MODES = {"cautious": .05, "balanced": .10, "lenient": .20}


def given():
    import accept_real as A
    from reference_check import ref_agree
    from sam_checks import cases
    out = {}
    for ds in ["vesicle", "placenta"]:
        for c in cases(ds):
            img, g, own, part, gt = A.load(c, ds)
            if part == "labelled": continue
            ms = list(g.values()); ks = list(g)
            if ds == "placenta": ms2 = [m[::2, ::2, ::2] for m in ms]
            else: ms2 = ms
            d = lambda a, b: float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))
            ag = [float(np.median([d(ms2[i], ms2[j]) for j in range(len(ms2)) if j != i])) for i in range(len(ms2))]
            row = dict(ds=ds, part=part, ids=ks, agree=ag)
            if part == "sealed":
                ctx = {}; r = [ref_agree(img, m, ctx, object=ds + "@loop") for m in ms]; row["ref"] = [x["value"] for x in r]; row["order"] = [x["order_value"] for x in r]
            out[c] = row; print(c, flush=True)
    os.makedirs(os.path.dirname(CACHE), exist_ok=True); json.dump(out, open(CACHE, "w"))


def report():
    import pandas as pd, evaluate as E
    Q = E.truth_table().set_index("mask_id"); G = json.load(open(CACHE)); R = []
    for f in glob.glob(f"{E.DW}/e22/*.json"):
        d = json.load(open(f))
        if d["part"] == "labelled": continue
        for r in d["rows"]:
            few = len(r["ids"]) <= 2
            if few: s = max(r["scores"])
            else:
                m = re.search(r"agrees with the others at ([0-9.]+)", r["why"]); s = float(m.group(1).rstrip(".")) if m else np.nan
            R.append(dict(case=d["case"], ds=d["dataset"], sit="1-2" if few else "3+", config=r["config"], s=s, q=Q.quality.get(r["top"], np.nan),
                          shipped=r["verdict"]["balanced"] == "accept"))
    R = pd.DataFrame(R).dropna(subset=["s"]); out = ["# E22 fix: stricter Accept for vesicles, chosen inside volume folds (own model masks, truth = vote)", ""]
    for ds in ["vesicle", "placenta"]:
        Gq = Q[(Q.dataset == ds) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])]; line = E.fair_line(ds)   # audit fix: leave-one-out line
        for sit in ["1-2", "3+"]:
            D = R[(R.ds == ds) & (R.sit == sit)].copy(); D["bad"] = D.q < line
            vols = np.array(sorted(D.case.unique())); fold = dict(zip(vols, np.random.default_rng(0).permutation(len(vols)) % 5)); D["fold"] = D.case.map(fold)
            out += [f"## {ds}, {sit} masks: {D.case.nunique()} volumes, {len(D)} draws; bad = vote Dice below {line:.3f}", "",
                    f"Shipped (balanced): accepts {D.shipped.mean():.0%}, bad among accepted {D.bad[D.shipped].mean():.0%}.", "",
                    "| mode (target) | cuts chosen in folds | held-out accepted | held-out bad among accepted | one cut on all volumes | given masks still accepted at that cut |", "|---|---|---|---|---|---|"]
            for m, t in MODES.items():
                cuts, held = [], []
                def pick(tr):
                    for c in np.sort(tr.s.unique()):
                        a = tr[tr.s >= c]
                        if len(a) >= 5 and a.bad.mean() <= t: return float(c)
                    return np.inf
                for f in range(5):
                    c = pick(D[D.fold != f]); cuts.append(c); te = D[D.fold == f]; held.append(te.assign(acc=te.s >= c))
                H = pd.concat(held); call = pick(D)
                if sit == "1-2": gv = np.array([max(v["order"][i] for i in [k]) for v in G.values() if v["ds"] == ds and "order" in v for k in range(len(v["order"]))])
                else: gv = np.array([max(v["agree"]) for v in G.values() if v["ds"] == ds])
                gship = np.array([x for v in G.values() if v["ds"] == ds and "ref" in v for x in v["ref"]]) if sit == "1-2" else gv   # audit fix: the shipped cut is on plain Dice
                cost = f"{(gv >= call).mean():.0%} (shipped cut: {(gship >= (CUT1[ds][m] if sit == '1-2' else FLOOR[ds])).mean():.0%})"
                out.append(f"| {m} ({t:.0%}) | {', '.join(f'{c:.3f}' for c in cuts)} | {H.acc.mean():.0%} | {H.bad[H.acc].mean() if H.acc.any() else float('nan'):.0%} | {call:.3f} | {cost} |")
            out.append("")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e22_fix.md"), "w").write(txt); print(txt)


CAL = json.load(open(os.path.join(HERE, "../reference/calibration_loop.json")))
CUT1 = {k: v["dice_cuts"] for k, v in CAL.items()}; FLOOR = {k: v["several"]["accept_floor"] for k, v in CAL.items()}
if __name__ == "__main__":
    given() if sys.argv[1] == "given" else report()
