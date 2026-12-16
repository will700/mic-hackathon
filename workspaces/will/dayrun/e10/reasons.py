# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E10: with one given 3D mask, is the reason read from the reference right?

usage: uv run reasons.py WORKERS vesicle|placenta     -> data/_work/dayrun/e10/{case}.json ;   uv run reasons.py report  -> e10/report_e10.md
The difference between a mask and another mask is split into four kinds, by voxels: missed objects (pieces of the other with no overlap), extra objects
(pieces of the mask with no overlap), too thick (other extra voxels), too thin (other missing voxels). The reason = the kind with most voxels.
Reference = our model u2d_s0 trained on the other half (loop) or half 0 (sealed, labelled): the same reference as E3. Truth: the vote of the given masks (loop, sealed)
or the real label (labelled volumes; looked at once). Also the reason from the vote of the OTHER given masks (the overnight way, needs several masks).
"""
import glob, json, os, sys, time
from multiprocessing import Pool
import numpy as np, scipy.ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../e1"))
OUT = os.path.join(REPO, "data/_work/dayrun/e10"); KINDS = ["missed objects", "extra objects", "too thick", "too thin"]
K = {"vesicle": 4, "placenta": 3}


def kinds(m, o):
    """voxel counts of the four kinds of difference of mask m against o"""
    lo, n = ndi.label(o); hit = np.unique(lo[m & (lo > 0)]); missed_obj = (lo > 0) & ~np.isin(lo, hit)
    lm, n2 = ndi.label(m); hit2 = np.unique(lm[o & (lm > 0)]); extra_obj = (lm > 0) & ~np.isin(lm, hit2)
    return [int(missed_obj.sum()), int(extra_obj.sum()), int((m & ~o & ~extra_obj).sum()), int((o & ~m & ~missed_obj).sum())]


def run(args):
    ds, c = args
    out = f"{OUT}/{c}.json"
    if os.path.exists(out): return c, "cached"
    from sam_checks import volume, W, REPO as R
    T1 = json.load(open(f"{W}/t1/split.json")); info = T1[c]
    t0 = time.time(); img, masks = volume(c, ds); del img
    z = np.load(f"{W}/t1/cache/{c}.npz"); sh = tuple(z["shape"]); truth = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]] > 0
    if info["part"] == "labelled":
        import tifffile
        if ds == "vesicle": truth = tifffile.imread(f"{R}/data/cryoet/CryoET_Synaptic_Vesicle/sample_groundtruth/{c}_gt.tiff") > 0
        else: truth = tifffile.imread(f"{R}/data/placenta/Hackathon/sample_groundtruth/{c}_gt.tif").reshape(256, 2, 256, 2, 256, 2).mean((1, 3, 5)) >= 0.5
    ref = masks[f"{c}/u2d_s0"][1] > 0
    G = {k: m > 0 for k, (s, m) in masks.items() if s == "given"}; res = {}
    for k, m in G.items():
        oth = np.sum([o for kk, o in G.items() if kk != k], 0) >= K[ds]
        res[k] = dict(truth=kinds(m, truth), ref=kinds(m, ref), others=kinds(m, oth))
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, dataset=ds, part=info["part"], masks=res), open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    return c, f"{time.time() - t0:.0f}s"


def report():
    import pandas as pd
    rows = []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f))
        for k, v in d["masks"].items():
            t = np.array(v["truth"]); rows.append(dict(case=d["case"], ds=d["dataset"], part=d["part"], true=int(t.argmax()), share=t.max() / max(t.sum(), 1),
                                                     ref=int(np.argmax(v["ref"])), others=int(np.argmax(v["others"]))))
    D = pd.DataFrame(rows); out = ["# E10: is the reason right with one mask? (share of given masks whose main kind of mistake is named right; volumes count once)", ""]
    for (ds, lab), g in D.groupby(["ds", D.part == "labelled"]):
        V = g.assign(r=g.ref == g.true, o=g.others == g.true).groupby("case")[["r", "o"]].mean(); rng = np.random.default_rng(0)
        ci = lambda v: np.quantile([v[rng.integers(0, len(v), len(v))].mean() for _ in range(1000)], [.025, .975])
        dist = ", ".join(f"{KINDS[i]} {n}" for i, n in g.true.value_counts().sort_index().items())
        r, o = V.r.to_numpy(), V.o.to_numpy()
        out += [f"## {ds}, {'real labels (labelled volumes)' if lab else 'truth = vote (loop, sealed)'}: {len(V)} volumes, {len(g)} masks", "",
                f"- true main kinds: {dist}; base rate of the commonest kind {g.true.value_counts(normalize=True).max():.0%}",
                f"- reason from the reference (one mask): {r.mean():.0%} ({ci(r)[0]:.0%} to {ci(r)[1]:.0%})",
                f"- reason from the vote of the other given masks (several masks): {o.mean():.0%} ({ci(o)[0]:.0%} to {ci(o)[1]:.0%})", ""]
    txt = "\n".join(out); open(os.path.join(HERE, "report_e10.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "report": report(); sys.exit()
    from sam_checks import cases
    n, ds = int(sys.argv[1]), sys.argv[2]
    with Pool(n) as p:
        for c, s in p.imap_unordered(run, [(ds, c) for c in cases(ds)]):
            print(c, s, flush=True)
