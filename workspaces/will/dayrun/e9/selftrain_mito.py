# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas"]
# ///
"""E9c: a self-built reference on a structure we never designed for: MitoEM mitochondria (6 tissues, real labels).

usage: uv run selftrain_mito.py     -> e9/report_e9_mito.md
The overnight run's mito model masks on the half-1 volumes (9) come from models trained on half 0. Their per-voxel majority trains the reference (u2d_s0); it then
scores every model mask on the half-0 volumes (masks from half-1 models). The reference never sees a half-0 image or label (only, indirectly, label style through
the models that made its training masks, which WERE trained on the test volumes' labels: an indirect leak, so this is supporting evidence only; E9 on
SynapseNet has no such path). Truth = real label. Compared with: agreement among the other masks of the volume (several masks), and the overnight
one-mask average on the same masks (workspaces/will/overnight/design_mito, if present).
"""
import json, os, sys, time
import numpy as np, pandas as pd

CLEAN = os.environ.get("CLEAN") == "1"
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/track1")); sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(HERE, ".."))


def dice(a, b):
    s = a.sum() + b.sum(); return float(2 * (a & b).sum() / s) if s else 1.0


if __name__ == "__main__":
    import train3d as T, evaluate as E
    from sam_checks import volume, W
    split = json.load(open(f"{T.T1}/split.json"))
    tr = sorted(c for c, v in split.items() if v["dataset"] == "mito" and v["half"] == 1); te = sorted(c for c, v in split.items() if v["dataset"] == "mito" and v["half"] == 0)
    if CLEAN:   # E9d: only half-1 volumes, whose labels nobody used; train on the 'train' volumes, test on the 'test' volumes (one of each tissue)
        h1 = tr; tr = [c for c in h1 if "_train" in c]; te = [c for c in h1 if "_test" in c]
    vols = []
    for c in tr:
        img, masks = volume(c, "mito"); own = [m > 0 for k, (s, m) in masks.items() if s == "track1"]; vols.append((img, np.mean(own, 0) >= 0.5))
    R = T.RECIPES["u2d_s0"]; t0 = time.time(); net = T.train("mito", R, vols); print(f"trained on {len(tr)} volumes, {time.time() - t0:.0f}s", flush=True)
    rows = []
    for c in te:
        img, masks = volume(c, "mito"); z = np.load(f"{W}/t1/cache/{c}.npz"); sh = tuple(z["shape"]); lab = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]] > 0
        ref = T.predict(net, R, "mito", np.ascontiguousarray(img)) >= 0.5; M = {k: m > 0 for k, (s, m) in masks.items()}
        for k, m in M.items():
            rows.append(dict(case=c, group=c.split("_")[1], mask_id=k, q=dice(m, lab), self_ref=dice(m, ref), agree=float(np.median([dice(m, o) for kk, o in M.items() if kk != k]))))
        print(c, f"reference vs label {dice(ref, lab):.3f}", flush=True)
    D = pd.DataFrame(rows)
    sc = os.path.join(REPO, "workspaces/will/overnight/design_mito/scores.csv.gz")
    if os.path.exists(sc):
        S = pd.read_csv(sc).query("n_others == 0 and status == 'ok' and technique in @E.ONE_SIDED").pivot_table(index="mask_id", columns="technique", values="value")
        D = D.merge(S.rank(pct=True).mean(axis=1).rename("one_mask_average"), left_on="mask_id", right_index=True, how="left")
    D["bad"] = D.q < D.q.quantile(.25); D["quality"] = D.q; B = E.boot_groups(D.case.to_numpy())
    out = [("# E9d (clean: no label of any volume used anywhere upstream)" if CLEAN else "# E9c") + f": self-built reference on MitoEM mitochondria (trained on {len(tr)} volumes' model-mask majority; {len(te)} test volumes, {len(D)} masks, real labels)", ""]
    for c in ("self_ref", "agree", "one_mask_average"):
        if c in D and D[c].notna().mean() > .9:
            out.append(f"- {c}: spot {E.spot(D, c, B)}, order {E.rank(D, c, D.case)}")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e9d_mito_clean.md" if CLEAN else "report_e9_mito.md"), "w").write(txt); print(txt)
