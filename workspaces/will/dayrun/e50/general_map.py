# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E50: where to look with ONE mask of an object the app has no settings for. judge_v6 -> _judge_general maps 'weak image edges on the mask's border'
(1 - gradient / its 90th percentile, on border voxels). E42 found on lamella that a plain border band with no image does as well as such a map.
Here in 3D with real labels: SynapseNet (55 volumes) and MitoEM mitochondria (21), each of our own models' masks alone (real model mistakes).
Maps: general (judge_v6(image, [mask], 'other') unchanged, its returned map), band (number of the mask's border voxels in the block: no image),
random. Scoring as E48 / E6: blocks (16x64x64) holding a border of the mask are reviewed in map order; share of the mask's wrong voxels (against the
real label) inside the blocks reviewed at 5, 10, 20% of the volume.
usage (repo root): uv run workspaces/will/dayrun/e50/general_map.py run synapse|mito K/N ; ... report"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(HERE, "../e48")); sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))
OUT = os.path.join(REPO, "data/_work/dayrun/e50"); W = os.path.join(REPO, "data/_work/overnight"); BS = (16, 64, 64)


def run_case(c, ds):
    out = f"{OUT}/{ds}_{c}.json"
    if os.path.exists(out): return
    from sam_checks import volume
    from staple_map import border, blocks
    from judge_v6 import judge_v6
    img, masks = volume(c, ds)
    img = np.asarray(img, np.float32)
    while img.ndim > 3: img = img[0]
    z = np.load(f"{W}/t1/cache/{c}.npz"); sh = tuple(z["shape"]); lab = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]] > 0
    G = {k: m > 0 for k, (s, m) in masks.items() if s == "track1"}
    n_vol = np.prod([s - s % b for s, b in zip(lab.shape, BS)]); bvox = np.prod(BS); rng = np.random.default_rng(0); res = {}
    for k, m in sorted(G.items()):
        assert m.shape == lab.shape == img.shape, (m.shape, lab.shape, img.shape)
        wrong = blocks(m != lab, BS); tot = wrong.sum()
        if tot == 0: continue
        b = border(m); cand = blocks(b, BS) > 0
        o = judge_v6(img, [m.astype(np.uint8)], "other"); mp = np.asarray(o["masks"][0]["map"], np.float32)
        if mp.shape != m.shape: mp = np.pad(mp, [(0, max(0, a - b_)) for a, b_ in zip(m.shape, mp.shape)])[tuple(slice(0, s) for s in m.shape)]
        orders = {"general": blocks(mp, BS), "band": blocks(b, BS).astype(np.float32), "random": rng.random(len(wrong))}
        r = {}
        for name, sc in orders.items():
            idx = np.flatnonzero(cand); idx = idx[np.argsort(-sc[idx], kind="stable")]
            cum = np.cumsum(wrong[idx]) / tot; area = np.arange(1, len(idx) + 1) * bvox / n_vol
            for f in (0.05, 0.10, 0.20):
                j = np.searchsorted(area, f, side="right") - 1
                r[f"{name}_{int(f * 100)}"] = float(cum[j]) if j >= 0 else 0.0
        res[k] = r
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, ds=ds, masks=res), open(out, "w")); print(c, len(res), flush=True)


def report():
    R = []
    for f in glob.glob(f"{OUT}/*.json"):
        d = json.load(open(f))
        for k, r in d["masks"].items(): R.append(dict(ds=d["ds"], case=d["case"], **r))
    R = pd.DataFrame(R); rng = np.random.default_rng(0)
    out = ["# E50 tables: one mask, judge_general's map vs a plain border band (real labels, our own models' masks)", ""]
    for ds, D in R.groupby("ds"):
        v = D.groupby("case").mean(numeric_only=True)
        out += [f"## {ds}: {len(v)} volumes, {len(D)} masks", "", "| map | 5% | 10% | 20% |", "|---|---|---|---|"]
        for name in ("general", "band", "random"):
            out.append(f"| {name} | " + " | ".join(f"{v[f'{name}_{p}'].mean():.0%}" for p in (5, 10, 20)) + " |")
        d = (v["band_10"] - v["general_10"]).values; bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
        out += ["", f"band minus general at 10%: {d.mean():+.3f} ({np.percentile(bs, 2.5):+.3f} to {np.percentile(bs, 97.5):+.3f})", ""]
    txt = "\n".join(out); open(os.path.join(HERE, "report_e50_tables.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        ds = sys.argv[2]
        if ds == "mito":
            T1 = json.load(open(f"{W}/t1/split.json")); cs = sorted(c for c, v in T1.items() if v["dataset"] == "mito")
        else:
            from sam_checks import cases
            cs = cases(ds)
        k, n = map(int, sys.argv[3].split("/"))
        for c in cs[k::n]: run_case(c, ds)
    else: report()
