# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E6: where to look, with ONE given 3D mask. The map is where the mask and our reference model (u2d_s0, trained on the other half) differ.

usage: uv run maps.py WORKERS vesicle|placenta     -> data/_work/dayrun/e6/{case}.json ;  uv run maps.py report   -> e6/report_e6.md
As overnight track 6: the volume is cut into blocks (vesicles 5x64x64, placenta 32^3); blocks that hold a border of the mask or of the
reference are candidates; they are reviewed in order of the map and the reviewer fixes them. Measure: share of the mask's wrong voxels
(against the vote of the given masks: loop and sealed volumes) inside the blocks reviewed when 5, 10 and 20% of the volume has been looked at.
Orders: reference (share of the block where mask and reference differ), several masks (share where the mask differs from the vote of the
OTHER given masks: the bar with all masks), random among candidate blocks.
"""
import glob, json, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../e1"))
from sam_checks import volume, cases, REPO, W  # noqa: E402

OWN = os.environ.get("OWN") == "1"   # E6b: our own model masks (real model mistakes); reference u2d_s0 (u2d_s1 for the u2d_s0 mask itself)
OUT = os.path.join(REPO, "data/_work/dayrun/e6own" if OWN else "data/_work/dayrun/e6"); BLOCK = {"vesicle": (5, 64, 64), "placenta": (32, 32, 32), "synapse": (16, 64, 64)}
T1 = json.load(open(f"{W}/t1/split.json")); K = {"vesicle": 4, "placenta": 3, "synapse": None}


def border(m):
    b = np.zeros(m.shape, bool)
    for ax in range(3):
        d = np.diff(m, axis=ax) != 0; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3
        s0[ax] = slice(0, -1); s1[ax] = slice(1, None); b[tuple(s0)] |= d; b[tuple(s1)] |= d
    return b


def blocks(a, bs):
    z, y, x = (s - s % b for s, b in zip(a.shape, bs))
    a = a[:z, :y, :x]
    return a.reshape(z // bs[0], bs[0], y // bs[1], bs[1], x // bs[2], bs[2]).sum(axis=(1, 3, 5)).ravel()


def run(args):
    ds, c = args
    out = f"{OUT}/{c}.json"
    if os.path.exists(out): return c, "cached"
    info = T1[c]
    if info["part"] not in ("loop", "sealed"): return c, "skipped"
    t0 = time.time(); img, masks = volume(c, ds); del img
    z = np.load(f"{W}/t1/cache/{c}.npz"); sh = tuple(z["shape"]); vote = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]] > 0
    ref0 = masks[f"{c}/u2d_s0"][1] > 0; ref1 = masks[f"{c}/u2d_s1"][1] > 0
    G = {k: m > 0 for k, (s, m) in masks.items() if s == ("track1" if OWN else "given")}; bs = BLOCK[ds]; n_vol = np.prod([s - s % b for s, b in zip(vote.shape, bs)])
    bvox = np.prod(bs); rng = np.random.default_rng(0); res = {}
    for k, m in G.items():
        ref = ref1 if k.endswith("/u2d_s0") else ref0
        others = np.sum([o for kk, o in G.items() if kk != k], 0) >= (K[ds] or (len(G) - 1) / 2)
        wrong = blocks(m != vote, bs); tot = wrong.sum()
        if tot == 0: continue
        cand = blocks(border(m) | border(ref), bs) > 0
        orders = {"reference": blocks(m != ref, bs), "several_masks": blocks(m != others, bs), "random": rng.random(len(wrong))}
        r = {}
        for n, sc in orders.items():
            idx = np.flatnonzero(cand); idx = idx[np.argsort(-sc[idx], kind="stable")]
            cum = np.cumsum(wrong[idx]) / tot; area = np.arange(1, len(idx) + 1) * bvox / n_vol
            for f in (0.05, 0.10, 0.20):
                j = np.searchsorted(area, f, side="right") - 1
                r[f"{n}_{int(f * 100)}"] = float(cum[j]) if j >= 0 else 0.0
        res[k] = r
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, dataset=ds, masks=res), open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    return c, f"{time.time() - t0:.0f}s"


def report():
    import pandas as pd
    rows = [dict(case=d["case"], dataset=d["dataset"], mask=k, **v) for f in glob.glob(f"{OUT}/*.json") for d in [json.load(open(f))] for k, v in d["masks"].items()]
    D = pd.DataFrame(rows); out = ["# E6" + ("b (OUR model masks; SynapseNet truth = real label)" if OWN else "") + ": where to look with one given 3D mask (share of its wrong voxels found; truth = vote; volumes count once, 95% intervals)", ""]
    for ds, g in D.groupby("dataset"):
        V = g.drop(columns=["mask", "dataset"]).groupby("case").mean(); rng = np.random.default_rng(0)
        out += [f"## {ds} ({len(V)} volumes)", "", "| order | 5% | 10% | 20% |", "|---|---|---|---|"]
        for n in ["reference", "several_masks", "random"]:
            cells = []
            for f in (5, 10, 20):
                v = V[f"{n}_{f}"].to_numpy(); b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(1000)]
                cells.append(f"{v.mean():.0%} ({np.quantile(b, .025):.0%} to {np.quantile(b, .975):.0%})")
            out.append(f"| {n} | " + " | ".join(cells) + " |")
        out.append("")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e6own.md" if OWN else "report_e6.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "report": report(); sys.exit()
    n, ds = int(sys.argv[1]), sys.argv[2]
    with Pool(n) as p:
        for c, s in p.imap_unordered(run, [(ds, c) for c in cases(ds)]):
            print(c, s, flush=True)
