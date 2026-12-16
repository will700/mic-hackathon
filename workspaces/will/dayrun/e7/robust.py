# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E7: is the reference check (E3, one given 3D mask) stable over training seeds, and on worse images?

usage: uv run robust.py ves|pla      -> data/_work/dayrun/e7/{ds}.csv ;   uv run robust.py report  -> e7/report_e7.md
For each half h of the loop volumes and seeds 0, 1, 2: train the reference recipe (u2d_s0, only the seed changes) on half h, predict the loop volumes
of the other half, from the clean image and from damaged copies (noise, blur, low contrast, dark), and score every given mask by its Dice with that
reference. Truth: the vote of the given masks (data/_work/dayrun/truth.csv). Damage is applied only to the image the reference sees.
"""
import json, os, sys, time
import numpy as np, pandas as pd, scipy.ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/track1")); sys.path.insert(0, os.path.join(HERE, "../e1"))
OUT = os.path.join(REPO, "data/_work/dayrun/e7"); DW = os.path.join(REPO, "data/_work/dayrun")
PERT = {
    "clean": lambda a, r: a,
    "noise": lambda a, r: np.clip(a + r.normal(0, 0.15, a.shape).astype(np.float32), 0, 1),
    "blur": lambda a, r: ndi.gaussian_filter(a, (0, 2, 2)),
    "low_contrast": lambda a, r: 0.35 + 0.3 * a,
    "dark": lambda a, r: a ** 2,
}


def main(ds):
    import torch
    import train3d as T
    from sam_checks import volume
    name = {"ves": "vesicle", "pla": "placenta"}[ds]
    split = json.load(open(f"{T.T1}/split.json")); loop = {c: v["half"] for c, v in split.items() if v["dataset"] == ds and v["part"] == "loop"}
    data = {c: T.load(c) for c in loop}
    given = {c: {k: m > 0 for k, (s, m) in volume(c, name)[1].items() if s == "given"} for c in loop}
    rows = []; os.makedirs(OUT, exist_ok=True)
    for h in (0, 1):
        tr = sorted(c for c, hh in loop.items() if hh == h); te = sorted(c for c, hh in loop.items() if hh != h)
        for seed in (0, 1, 2):
            R = dict(T.RECIPES["u2d_s0"], seed=seed); t0 = time.time()
            net = T.train(ds, R, [data[c] for c in tr])
            for c in te:
                rng = np.random.default_rng(seed)
                for pn, pf in PERT.items():
                    p = T.predict(net, R, ds, np.ascontiguousarray(pf(data[c][0], rng))) >= 0.5
                    for k, m in given[c].items():
                        rows.append(dict(ds=name, case=c, mask_id=k, seed=seed, pert=pn, ref_dice=2 * (m & p).sum() / max(m.sum() + p.sum(), 1)))
            print(ds, "h", h, "seed", seed, f"{time.time() - t0:.0f}s", flush=True)
            del net; torch.cuda.empty_cache()
            pd.DataFrame(rows).to_csv(f"{OUT}/{ds}.csv", index=False)


def report():
    Q = pd.read_csv(f"{DW}/truth.csv").set_index("mask_id").quality
    D = pd.concat([pd.read_csv(f"{OUT}/{d}.csv") for d in ("ves", "pla") if os.path.exists(f"{OUT}/{d}.csv")]); D["q"] = D.mask_id.map(Q)
    out = ["# E7: the reference check over training seeds and on damaged images (given 3D masks, one at a time; truth = vote; loop volumes, held-out half)", "",
           "Order = Spearman inside a volume with true quality, averaged over volumes (95% interval over volumes). Seeds: mean, and the range of the three seeds.", ""]
    for ds, g in D.groupby("ds"):
        out += [f"## {ds} ({g.case.nunique()} volumes)", "", "| image | order, mean of seeds (95%) | seeds 0 / 1 / 2 |", "|---|---|---|"]
        for pn in PERT:
            x = g[g.pert == pn]
            if x.empty: continue
            per = x.groupby(["seed", "case"]).apply(lambda d: d.ref_dice.rank().corr(d.q.rank()), include_groups=False).unstack(0)
            m = per.mean(1).to_numpy(); rng = np.random.default_rng(0); b = [m[rng.integers(0, len(m), len(m))].mean() for _ in range(1000)]
            out.append(f"| {pn} | {np.nanmean(m):.2f} ({np.nanquantile(b, .025):.2f} to {np.nanquantile(b, .975):.2f}) | {' / '.join(f'{per[s].mean():.2f}' for s in per.columns)} |")
        out.append("")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e7.md"), "w").write(txt); print(txt)


if __name__ == "__main__":
    report() if sys.argv[1] == "report" else main(sys.argv[1])
