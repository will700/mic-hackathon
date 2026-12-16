# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "sam2", "segment-anything", "opencv-python-headless", "tifffile", "imagecodecs", "scikit-learn", "transformers"]
# ///
"""E2 of the day run: pretrained image features as image fit for ONE mask (fit_self on learned features).

usage: uv run feat_probe.py DATASET [CASES...]        -> data/_work/dayrun/e2/{case}.json
Per 2D image or 3D slice (the same slices as E1), two feature sets, reduced within the image to 32 PCA dims (never cached to disk):
  s2   : SAM2.1 base+ image encoder, all three levels (stride 4, 8, 16 at 1024 px) brought to the 256 x 256 grid
  dino : DINOv2-small (Apache 2.0) patch features, image resized so the short side has 74 patches, brought to the same grid
For each mask (labels taken at the grid points):
  {f}_probe  : a linear classifier (shrinkage LDA) trained on the mask's own labels in half of 16x16 blocks (checkerboard), scored on
               the other half: mean IoU of its answer with the mask over classes (higher = the mask follows what the features see)
  {f}_fisher : between-class over within-class spread of the features under the mask's labels
Truth is never read here.
"""
import json, os, sys, time
import numpy as np, torch, torch.nn.functional as F
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../e1"))
from sam_checks import lamella, volume, cases, rgb, REPO, MOD, SLICES  # noqa: E402

OUT = os.path.join(REPO, "data/_work/dayrun/e2")
G = 256


class Feats:
    def __init__(self):
        from sam2.build_sam import build_sam2
        from sam2.sam2_image_predictor import SAM2ImagePredictor
        from transformers import AutoModel
        self.sam = SAM2ImagePredictor(build_sam2("configs/sam2.1/sam2.1_hiera_b+.yaml", f"{MOD}/sam2/sam2.1_hiera_base_plus.pt", device="cuda"))
        self.dino = AutoModel.from_pretrained("facebook/dinov2-small", use_safetensors=True).cuda().eval()

    @torch.inference_mode()
    def __call__(self, im):
        with torch.autocast("cuda", dtype=torch.bfloat16):
            self.sam.set_image(im)
        f = self.sam._features
        lv = [f["high_res_feats"][0], f["high_res_feats"][1], f["image_embed"]]
        s2 = torch.cat([F.interpolate(x.float(), size=(G, G), mode="bilinear") for x in lv], 1)[0]
        H, W = im.shape[:2]; s = 74 * 14 / min(H, W); h, w = int(round(H * s / 14)) * 14, int(round(W * s / 14)) * 14
        x = torch.tensor(im, device="cuda").permute(2, 0, 1)[None].float() / 255
        x = F.interpolate(x, size=(h, w), mode="bilinear")
        x = (x - torch.tensor([.485, .456, .406], device="cuda")[:, None, None]) / torch.tensor([.229, .224, .225], device="cuda")[:, None, None]
        t = self.dino(pixel_values=x).last_hidden_state[0, 1:]
        d = t.T.reshape(-1, h // 14, w // 14)[None].float()
        d = F.interpolate(d, size=(G, G), mode="bilinear")[0]
        return {"s2": pca(s2), "dino": pca(d)}


def pca(f, k=32):
    X = f.reshape(f.shape[0], -1).T; X = X - X.mean(0); X = X / (X.std(0) + 1e-6)
    U, S, V = torch.pca_lowrank(X, q=k, center=False)
    return (X @ V[:, :k]).cpu().numpy().astype(np.float32)          # (G*G, k)


def grid_labels(m):
    H, W = m.shape
    ys = ((np.arange(G) + .5) * H / G).astype(int); xs = ((np.arange(G) + .5) * W / G).astype(int)
    return m[np.ix_(ys, xs)].ravel()


CHECK = ((np.arange(G)[:, None] // 16 + np.arange(G)[None] // 16) % 2 == 0).ravel()


def probe(X, y):
    cl, n = np.unique(y, return_counts=True)
    keep = cl[n >= 20]
    if len(keep) < 2: return np.nan, np.nan
    ok = np.isin(y, keep); tr = ok & CHECK; te = ok & ~CHECK
    if len(np.unique(y[tr])) < len(keep) or len(np.unique(y[te])) < 2: return np.nan, np.nan
    rng = np.random.default_rng(0); idx = np.flatnonzero(tr)
    if len(idx) > 20000: idx = rng.choice(idx, 20000, replace=False)
    p = LDA(solver="lsqr", shrinkage="auto").fit(X[idx], y[idx]).predict(X[te]); t = y[te]
    iou = np.mean([((p == c) & (t == c)).sum() / max(((p == c) | (t == c)).sum(), 1) for c in keep])
    mu = X[ok].mean(0); sb = sum((y[ok] == c).sum() * ((X[y == c].mean(0) - mu) ** 2).sum() for c in keep)
    sw = sum(((X[y == c] - X[y == c].mean(0)) ** 2).sum() for c in keep)
    return float(iou), float(sb / max(sw, 1e-9))


def run_case(fe, ds, c):
    out = f"{OUT}/{c}.json"
    if os.path.exists(out): return "cached"
    t0 = time.time()
    img, masks = lamella(c) if ds == "lamella" else volume(c, ds)
    zs = [0] if img.shape[0] == 1 else list(np.linspace(0, img.shape[0] - 1, SLICES + 2).round().astype(int)[1:-1])
    acc = {k: {} for k in masks}
    for z in zs:
        fs = fe(rgb(img[z]))
        for k, (s, m) in masks.items():
            y = grid_labels(m[z])
            for n, X in fs.items():
                pr, fi = probe(X, y)
                acc[k].setdefault(f"{n}_probe", []).append(pr); acc[k].setdefault(f"{n}_fisher", []).append(fi)
    res = {k: dict(source=masks[k][0], **{n: float(np.nanmean(v)) if np.isfinite(v).any() else float("nan") for n, v in d.items()}) for k, d in acc.items()}
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(case=c, dataset=ds, seconds=time.time() - t0, masks=res), open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    return f"{time.time() - t0:.1f}s {len(masks)} masks"


if __name__ == "__main__":
    ds = sys.argv[1]; todo = sys.argv[2:] or cases(ds); fe = Feats()
    for c in todo:
        print(c, run_case(fe, ds, c), flush=True)
