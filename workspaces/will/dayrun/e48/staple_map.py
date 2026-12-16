# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas", "scikit-image", "scikit-learn"]
# ///
"""E48: where to look with 5+ binary 3D masks. Judge v6 maps |M_i - W_loo| (LOO-STAPLE posterior without mask i; judge_v6._staple_active_loo, unchanged);
with 3-4 masks it maps the share of other masks that differ (disagreement). Which finds a mask's wrong voxels sooner?
Scoring as E6 (workspaces/will/dayrun/e6/maps.py): blocks (SynapseNet 16x64x64, vesicles 5x64x64) holding a border of the mask or of the others' majority
are reviewed in map order; measure = share of the mask's wrong voxels (against the REAL label) inside the blocks reviewed at 5, 10, 20% of the volume.
Maps: staple (v6, 5+), disagreement (v6, 3-4), majority (mask vs strict majority of the others; E6's 'several masks'), random.
Data: SynapseNet (real labels, our 11 own models' masks, all masks at once) and the 5 labelled vesicle volumes (given masks, 8 each; looked at again).
usage (repo root): uv run workspaces/will/dayrun/e48/staple_map.py run synapse|vesicle K/N ; ... report"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(HERE, "../e6")); sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))
OUT = os.path.join(REPO, "data/_work/dayrun/e48"); BLOCK = {"vesicle": (5, 64, 64), "synapse": (16, 64, 64)}
W = os.path.join(REPO, "data/_work/overnight")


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


def run_case(c, ds):
    out = f"{OUT}/{ds}_{c}.json"
    if os.path.exists(out): return
    import tifffile
    from sam_checks import volume
    from judge_v6 import _staple_active_loo
    T1 = json.load(open(f"{W}/t1/split.json")); info = T1[c]
    if ds == "vesicle" and info["part"] != "labelled": return
    _, masks = volume(c, ds)
    if ds == "vesicle":
        G = {k: m > 0 for k, (s, m) in masks.items() if s == "given"}
        lab = tifffile.imread(f"{REPO}/data/cryoet/CryoET_Synaptic_Vesicle/sample_groundtruth/{c}_gt.tiff") > 0
    else:
        G = {k: m > 0 for k, (s, m) in masks.items() if s == "track1"}
        z = np.load(f"{W}/t1/cache/{c}.npz"); sh = tuple(z["shape"]); lab = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]] > 0
    ks = sorted(G); n = len(ks)
    if n < 5: return
    assert lab.shape == G[ks[0]].shape, (lab.shape, G[ks[0]].shape)
    _, _, err = _staple_active_loo([G[k] for k in ks]); S = np.sum([G[k] for k in ks], 0).astype(np.int16)
    bs = BLOCK[ds]; n_vol = np.prod([s - s % b for s, b in zip(lab.shape, bs)]); bvox = np.prod(bs); rng = np.random.default_rng(0); res = {}
    for i, k in enumerate(ks):
        m = G[k]; oth = S - m
        maj = oth * 2 > (n - 1)
        wrong = blocks(m != lab, bs); tot = wrong.sum()
        if tot == 0: continue
        cand = blocks(border(m) | border(maj), bs) > 0
        dis = np.where(m, (n - 1) - oth, oth).astype(np.float32) / (n - 1)
        orders = {"staple": blocks(err(i).astype(np.float32), bs), "disagreement": blocks(dis, bs), "majority": blocks(m != maj, bs), "random": rng.random(len(wrong))}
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
    out = ["# E48: v6's STAPLE error map against disagreement and the others' majority (real labels)", "",
           "Share of a mask's wrong voxels inside the blocks reviewed after 5 / 10 / 20% of the volume (mean per volume, then over volumes).", ""]
    for ds, D in R.groupby("ds"):
        v = D.groupby("case").mean(numeric_only=True)
        out += [f"## {ds}: {len(v)} volumes, {len(D)} masks", "", "| map | 5% | 10% | 20% |", "|---|---|---|---|"]
        for name in ("staple", "disagreement", "majority", "random"):
            out.append(f"| {name} | " + " | ".join(f"{v[f'{name}_{p}'].mean():.0%}" for p in (5, 10, 20)) + " |")
        for name in ("disagreement", "majority"):
            d = (v[f"{name}_10"] - v["staple_10"]).values; bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
            out.append(f"\n{name} minus staple at 10%: {d.mean():+.3f} ({np.percentile(bs, 2.5):+.3f} to {np.percentile(bs, 97.5):+.3f})")
        out.append("")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e48_tables.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        from sam_checks import cases
        ds = sys.argv[2]; cs = cases(ds); k, n = map(int, sys.argv[3].split("/"))
        for c in cs[k::n]: run_case(c, ds)
    else: report()
