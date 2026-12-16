# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "sam2", "opencv-python-headless", "tifffile", "imagecodecs", "pandas"]
# ///
"""E11 (one try): the organisers' lamella question, corrected mask first among the 4 given. energy_l1 (61% per image, 50% per sequence) with SAM2's fine
encoder features added to its per-pixel description. DINOv2 failed at this on 15 Dec (14 px patches too coarse for the thin disputed bands); SAM2's
first level is stride 4 at 1024 px, about 2 to 3 px here.

usage: uv run energy_sam.py        -> e11/report_e11.md
Exactly the energy_l1 of the judge (workspaces/will/overnight/judge/overnight_judge.py _energy_l1: a Gaussian per class learned where all 4 masks agree,
log posterior of each mask's labels minus its border length), with the description: base (3 brightness and contrast features, as the judge),
sam (SAM2 features, 8 PCA dims within the image), base+sam (11). Variants fixed before looking. 132 dev images, slots shuffled as everywhere.
"""
import csv, json, os, sys
import numpy as np, scipy.ndimage as ndi, torch, torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../e1"))
from sam_checks import lamella, rgb, MOD  # noqa: E402

SP = json.load(open(f"{REPO}/shared/splits/lamella_split.json")); DEV = sorted(SP["dev"]); CL = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}


def energy(Fe, ms):
    Fe = (Fe - Fe.mean(0)) / (Fe.std(0) + 1e-6); d = Fe.shape[1]
    L = np.stack([m.ravel() for m in ms], 1).astype(int); agree = (L == L[:, :1]).all(1); rng = np.random.default_rng(0); ll = np.full((len(Fe), 5), -1e9)
    for k in range(5):
        p = np.flatnonzero(agree & (L[:, 0] == k))
        if len(p) < 20: continue
        Z = Fe[rng.choice(p, min(4000, len(p)), replace=False)]; mu = Z.mean(0); C = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(d)
        Ci = np.linalg.inv(C); dd = Fe - mu; ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", dd, Ci, dd) + np.linalg.slogdet(C)[1])
    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    bd = lambda lab: ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1))).sum()
    return [float(lp[np.arange(len(L)), L[:, a]].sum() - bd(ms[a])) for a in range(len(ms))]


if __name__ == "__main__":
    from sam2.build_sam import build_sam2
    from sam2.sam2_image_predictor import SAM2ImagePredictor
    pred = SAM2ImagePredictor(build_sam2("configs/sam2.1/sam2.1_hiera_b+.yaml", f"{MOD}/sam2/sam2.1_hiera_base_plus.pt", device="cuda"))
    rows = []
    for i in DEV:
        img, masks = lamella(i); img = img[0]
        given = [(s, m[0]) for k, (s, m) in masks.items() if s != "track1"]
        a = img.astype(np.float32); lo, hi = np.percentile(a, [1, 99]); a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
        m3 = ndi.gaussian_filter(a, 3); sd = np.sqrt(np.maximum(ndi.gaussian_filter(a * a, 3) - m3 * m3, 0))
        base = np.stack([m3, ndi.gaussian_filter(a, 8), np.log(sd + 1e-3)], -1).reshape(-1, 3)
        with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
            pred.set_image(rgb(img))
        f = pred._features; lv = [f["high_res_feats"][0], f["high_res_feats"][1], f["image_embed"]]
        with torch.inference_mode():
            s2 = torch.cat([F.interpolate(x.float(), size=(256, 256), mode="bilinear") for x in lv], 1)[0]
            X = s2.reshape(s2.shape[0], -1).T; X = (X - X.mean(0)) / (X.std(0) + 1e-6); _, _, V = torch.pca_lowrank(X, q=8, center=False)
            P = (X @ V[:, :8]).T.reshape(8, 256, 256)[None]
            P = F.interpolate(P, size=img.shape, mode="bilinear")[0].permute(1, 2, 0).reshape(-1, 8).cpu().numpy()
        ms = [m for s, m in given]; who = [s for s, m in given]
        for name, Fe in (("base", base), ("sam", P), ("base+sam", np.concatenate([base, P], 1))):
            e = energy(Fe, ms); rows.append(dict(image=i, seq=CL[i], variant=name, hit=float(who[int(np.argmax(e))] == "proofread")))
        print(i, flush=True)
    import pandas as pd
    D = pd.DataFrame(rows); out = ["# E11: energy_l1 with SAM2 features, corrected mask first among the 4 given (132 dev images; luck 25%)", ""]
    for v, g in D.groupby("variant", sort=False):
        per = g.groupby("seq").hit.mean().to_numpy(); rng = np.random.default_rng(0); b = [per[rng.integers(0, len(per), len(per))].mean() for _ in range(1000)]
        out.append(f"- {v}: {g.hit.mean():.1%} per image, {per.mean():.1%} per sequence ({np.quantile(b, .025):.0%} to {np.quantile(b, .975):.0%})")
    W = D.pivot(index="image", columns="variant", values="hit"); W["seq"] = [CL[i] for i in W.index]
    for v in ("sam", "base+sam"):
        d = (W[v] - W["base"]).groupby(W.seq).mean().to_numpy(); rng = np.random.default_rng(1); b = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(1000)]
        out.append(f"- {v} minus base, per sequence: {d.mean():+.1%} ({np.quantile(b, .025):+.1%} to {np.quantile(b, .975):+.1%})")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e11.md"), "w").write(txt); print(txt)
