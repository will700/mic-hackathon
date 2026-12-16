# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "scikit-image", "scikit-learn"]
# ///
"""Score the blind 'Claude looks' rankings (answers.json) against the real labels and against label-free baselines.

usage: uv run score.py baselines   -> data/_work/claude-look/baselines.json  (true Dice where a label exists; judge v5, median overlap, vote-3 overlap, size)
       uv run score.py             -> report.md
"""
import glob, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../..")); R = f"{REPO}/data/placenta/Hackathon"
OUT = f"{REPO}/data/_work/claude-look"; VOLS = ["WL011", "WL019", "WL006", "WL007"]


def baselines():
    import tifffile
    sys.path.insert(0, os.path.join(HERE, "../overnight/judge")); import overnight_judge as O
    res = {}
    for c in VOLS:
        f = sorted(glob.glob(f"{R}/segmentations/{c}_pred_*.tif")); ids = [re.search(r"_pred_(\d+)", x)[1] for x in f]
        M = [tifffile.imread(x) for x in f]; B = np.stack([m > 0 for m in M]); n = len(ids); img = tifffile.imread(f"{R}/image/{c}.tif")
        dice = lambda a, b: float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))
        D = np.array([[dice(B[i], B[j]) if i != j else np.nan for j in range(n)] for i in range(n)]); vote = B.sum(0, dtype=np.uint8)
        j = O.overnight_judge(img, M, "placenta")
        r = dict(ids=ids, judge=[m["rank_score"] for m in j["masks"]], median=[float(np.nanmedian(D[i])) for i in range(n)],
                 vote3=[dice(B[i], (vote - B[i]) >= 3) for i in range(n)], size=[float(B[i].mean()) for i in range(n)])
        g = f"{R}/sample_groundtruth/{c}_gt.tif"
        if os.path.exists(g):
            gt = tifffile.imread(g) > 0; r["true"] = [dice(B[i], gt) for i in range(n)]; r["true_share"] = float(gt.mean())
        res[c] = r; print(c, "done", flush=True)
    json.dump(res, open(f"{OUT}/baselines.json", "w"), indent=1)


def rank(v):  # average ranks, ties share
    v = np.asarray(v, float); o = np.argsort(v); r = np.empty(len(v)); r[o] = np.arange(len(v))
    for x in np.unique(v): r[v == x] = r[v == x].mean()
    return r


def spear(a, b): return float(np.corrcoef(rank(a), rank(b))[0, 1])


def parse(s):  # "C>A=F>B" -> score per letter, higher = better
    groups = [g.split("=") for g in s.replace(" ", "").split(">")]; sc = {}
    for k, g in enumerate(groups):
        for x in g: sc[x] = -float(k)
    assert sorted(sc) == list("ABCDEFGHIJ"), s
    return sc, groups[0]


def report():
    B = json.load(open(f"{OUT}/baselines.json")); A = json.load(open(f"{HERE}/answers.json")); out = ["# Blind test: Claude ranks placenta masks by looking (`render.py`, `score.py`)", ""]
    rows = {}
    for call, a in sorted(A.items()):
        key = json.load(open(f"{OUT}/keys/{call}.json")); c = key["volume"]; b = B[c]; sc, top = parse(a["rank"])
        s = np.array([sc[next(l for l, i in key["slots"].items() if i == fid)] for fid in b["ids"]]); picks = [key["slots"][l] for l in top]
        rows[call] = dict(vol=c, sset=key["slice_set"], numbers=key["numbers"], s=s, picks=picks, conf=a.get("confidence", ""))
    out += ["## WL011 and WL019: against the real labels", "", "Order = rank correlation with the true Dice inside the volume. Lost = true Dice of the best mask minus true Dice of the pick (mean over a tied pick).", "",
            "| Who ranks | Volume | Slices | Order | Picks the best mask | Lost |", "|---|---|---|---|---|---|"]
    agg = {}
    def line(name, c, sl, s):
        t = np.array(B[c]["true"]); s = np.asarray(s, float); top = np.flatnonzero(s == s.max()); lost = float(t.max() - t[top].mean()); best = bool(np.isclose(t[top], t.max()).all())
        agg.setdefault(name, []).append((spear(s, t), best, lost))
        return f"| {name} | {c} | {sl} | {spear(s, t):.2f} | {'yes' if best else 'no'} | {lost:.3f} |"
    for call, r in rows.items():
        if "true" in B[r["vol"]]: out.append(line("Claude, pictures and numbers" if r["numbers"] else "Claude, pictures only", r["vol"], f"set {r['sset']}", r["s"]))
    for c in ("WL011", "WL019"):
        for name, k in [("Judge version 5", "judge"), ("Median overlap with the others", "median"), ("Overlap with 'at least 3 of the others'", "vote3"), ("Bigger mask is better", "size")]:
            out.append(line(name, c, "whole volume", B[c][k]))
    out += ["", "| Who ranks | Rankings | Mean order | Picks the best | Mean lost |", "|---|---|---|---|---|"]
    for name, v in agg.items():
        out.append(f"| {name} | {len(v)} | {np.mean([x[0] for x in v]):.2f} | {sum(x[1] for x in v)} of {len(v)} | {np.mean([x[2] for x in v]):.3f} |")
    for c in ("WL011", "WL019"):   # do the Claude rankings agree with each other?
        ss = [r["s"] for r in rows.values() if r["vol"] == c]
        out.append(f"\n- {c}: the {len(ss)} Claude rankings agree with each other at {np.mean([spear(ss[i], ss[j]) for i in range(len(ss)) for j in range(i)]):.2f} (mean pairwise rank correlation).")
    out += ["", "## WL006 and WL007: no label; eight masks mark 1 to 5% of the block and two mark 67 to 89%", "",
            "| Volume | Claude's top pick (share of block it marks) | Judge version 5's top pick (share) | Claude's rank of the judge's pick | Judge's rank of Claude's pick | Claude's confidence |", "|---|---|---|---|---|---|"]
    for call, r in rows.items():
        c = r["vol"]
        if "true" in B[c]: continue
        b = B[c]; ids = b["ids"]; j = np.array(b["judge"]); jt = int(j.argmax()); ct = [ids.index(p) for p in r["picks"]]
        cr = int((r["s"] > r["s"][jt]).sum()) + 1; jr = int((j > j[ct[0]]).sum()) + 1
        out.append(f"| {c} | {', '.join(f'{ids[i]} ({100 * b['size'][i]:.0f}%)' for i in ct)} | {ids[jt]} ({100 * b['size'][jt]:.0f}%) | {cr} of 10 | {jr} of 10 | {r['conf']} |")
    open(f"{HERE}/report.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))


if __name__ == "__main__":
    baselines() if sys.argv[1:] == ["baselines"] else report()
