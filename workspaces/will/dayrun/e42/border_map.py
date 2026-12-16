# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "scikit-learn", "tifffile", "imagecodecs", "onnxruntime", "torch"]
# ///
"""E42 (test queue, Fred): one lamella mask, no model weights: does Fred's border-step error map (workspaces/fred/standalone/error_maps.py, 'step',
30 px stretches; imported unchanged) catch more wrong pixels than judge v6's weightless fallback map (_few_lamella(use_models=False), the balanced self-fit map)?
Per-pixel map for Fred: each pixel near a border (5 px) takes the weakest stretch strength there (weaker = more suspect); elsewhere lowest.
Score: share of the mask's wrong pixels (against the corrected mask) inside the top 5% / 10% of the image by the map; ties broken at random.
Also a plain band around every border (no image) as the baseline Fred must beat, v6 with its model map (use_models=True; weights from REF folder), and random. 132 dev images x 3 given model masks; each milling sequence counted once.
usage (repo root): uv run workspaces/will/dayrun/e42/border_map.py [WORKERS] -> e42/report_e42.md"""
import json, os, sys, time
import numpy as np, pandas as pd
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/fred/standalone")); sys.path.insert(0, os.path.join(REPO, "workspaces/yoel/judge-audit"))
SP = json.load(open(f"{REPO}/shared/splits/lamella_split.json")); SEQ = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}


def recall(mp, wrong, rng, fr):
    m = mp.ravel().astype(np.float64) + 1e-9 * rng.random(mp.size); n = int(fr * m.size); top = np.argpartition(-m, n)[:n]
    w = wrong.ravel(); return float(w[top].sum() / max(w.sum(), 1))


def one(i):
    import error_maps as F
    import judge_v6 as V
    F.set_method("step"); img, g, masks = F.load(i); truth = masks["proofread"]; raw = F.read(F.rows[i]["image"]); rng = np.random.default_rng(int(i[4:])); out = []
    for who in F.MODELS:
        m = masks[who]; wrong = m != truth
        if not wrong.any(): continue
        st = np.full(m.shape, np.inf, np.float32)
        for k, pts, s in F.stretches(m, g, 30):
            y, x = np.round(pts).astype(int).T; y = np.clip(y, 0, m.shape[0] - 1); x = np.clip(x, 0, m.shape[1] - 1); st[y, x] = np.minimum(st[y, x], s)
        near = -ndi.maximum_filter(-st, 2 * F.NEAR + 1); fred = np.where(np.isfinite(near), -near, -1e6)
        t0 = time.time(); v6w = np.asarray(V._few_lamella(raw, [m], use_models=False)["masks"][0]["map"], np.float32); tw = time.time() - t0
        v6m = np.asarray(V._few_lamella(raw, [m], use_models=True)["masks"][0]["map"], np.float32)
        band = ndi.maximum_filter((ndi.morphological_gradient(m, size=3) > 0).astype(np.float32), 2 * F.NEAR + 1)   # any border within 5 px, no image
        for name, mp in (("border band, no image (baseline)", band), ("Fred border step", fred), ("v6 weightless (self-fit)", v6w), ("v6 with model", v6m), ("random", rng.random(m.shape))):
            out.append(dict(image=i, seq=SEQ[i], mask=who, map=name, r5=recall(mp, wrong, rng, .05), r10=recall(mp, wrong, rng, .10), sec_v6w=tw))
    return out


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 10) as p: R = pd.DataFrame([r for rr in p.map(one, sorted(SP["dev"])) for r in rr])
    out = [f"# E42: one lamella mask, error maps without model weights ({R.image.nunique()} dev images, {len(R) // R["map"].nunique()} given model masks; per sequence)", "",
           "| map | wrong pixels in the top 5% | top 10% |", "|---|---|---|"]
    for name, g in R.groupby("map"):
        v = g.groupby("seq")[["r5", "r10"]].mean(); rng = np.random.default_rng(0)
        b = [v.iloc[rng.integers(0, len(v), len(v))].r10.mean() for _ in range(1000)]
        out.append(f"| {name} | {v.r5.mean():.0%} | {v.r10.mean():.0%} ({np.quantile(b, .025):.0%} to {np.quantile(b, .975):.0%}) |")
    P = R.pivot_table(index=["image", "mask"], columns="map", values="r10"); d = (P["Fred border step"] - P["v6 weightless (self-fit)"]).groupby(P.index.get_level_values(0).map(SEQ)).mean()
    rng = np.random.default_rng(0); b = [d.iloc[rng.integers(0, len(d), len(d))].mean() for _ in range(1000)]
    d2 = (P["Fred border step"] - P["border band, no image (baseline)"]).groupby(P.index.get_level_values(0).map(SEQ)).mean(); b2 = [d2.iloc[rng.integers(0, len(d2), len(d2))].mean() for _ in range(1000)]
    out += ["", f"Fred minus the plain border band at 10%, per sequence: {d2.mean():+.1%} ({np.quantile(b2, .025):+.1%} to {np.quantile(b2, .975):+.1%})."]
    out += ["", f"Fred minus v6 weightless at 10%, per sequence: {d.mean():+.1%} ({np.quantile(b, .025):+.1%} to {np.quantile(b, .975):+.1%}). v6 weightless map time: median {R.sec_v6w.median():.1f} s per mask."]
    txt = "\n".join(out); open(os.path.join(HERE, "report_e42.md"), "w").write(txt); print(txt)
