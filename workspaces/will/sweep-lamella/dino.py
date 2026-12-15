# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "torch", "transformers", "scikit-learn", "joblib"]
# ///
"""GPU judge: DINOv2 patch features as the per-pixel description, instead of brightness/contrast.
Per dev image: run DINOv2 on the image upsampled to 1526 x 1022 (14 px patches -> 109 x 73), upsample features to
the half-res grid, PCA to a few dims within the image, then the same within-image Gaussian judge as fit_intensity3
(fitted on agreement pixels, scored on disputed pixels). Adds the scores to scores.json and results.json.
Weights come from the Hugging Face hub as safetensors (no remote code).
Usage: uv run dino.py [dinov2_vitb14|dinov2_vitl14]"""
import json, sys
import numpy as np, torch, torch.nn.functional as Fn
from sklearn.decomposition import PCA
from transformers import AutoModel
import harness as h, signals as S

MODEL = sys.argv[1] if len(sys.argv) > 1 else "dinov2_vitb14"
HUB = {"dinov2_vitb14": "facebook/dinov2-base", "dinov2_vitl14": "facebook/dinov2-large"}[MODEL]
net = AutoModel.from_pretrained(HUB, use_safetensors=True).cuda().eval().half()
FEAT = h.CACHE / f"dino_{MODEL}"; FEAT.mkdir(exist_ok=True)


@torch.no_grad()
def pca16(d):
    """DINOv2 features for one image, reduced within the image to 16 PCA dims (cached)."""
    c = FEAT / f"{d['id']}_pca16.npy"
    if c.exists():
        return np.load(c)
    img = torch.tensor(d["img"]).cuda()[None, None]
    img = Fn.interpolate(img, size=(1022, 1526), mode="bilinear")
    x = ((img.repeat(1, 3, 1, 1) - 0.45) / 0.225).half()
    f = net(pixel_values=x).last_hidden_state[0, 1:]                # drop CLS token -> (73*109, C)
    f = f.T.reshape(1, -1, 73, 109).float()
    f = Fn.interpolate(f, size=(512, 768), mode="bilinear")[0].permute(1, 2, 0).reshape(512 * 768, -1).cpu().numpy()
    Z = PCA(16, random_state=0).fit(f[::13]).transform(f).astype(np.float32)
    np.save(c, Z)
    return Z


res = json.load(open("results.json")); sc = json.load(open("scores.json"))
for i in h.DEV:
    pca16(h.load(i))
print("features done", flush=True)

from joblib import Parallel, delayed
def score_one(i, dims, with_int):
    d = h.load(i); Z = np.load(FEAT / f"{i}_pca16.npy")[:, :dims]
    Z = (Z - Z.mean(0)) / (Z.std(0) + 1e-6)
    if with_int:
        Z = np.concatenate([Z, d["X"][:, 16:19]], 1)
    return i, [float(x) for x in S._fit_score(Z, d["L"])]
for dims in (4, 8, 16):
    for with_int in (False, True):
        name = f"fit_dino{dims}" + ("+int" if with_int else "") + ("" if MODEL == "dinov2_vitb14" else "_large")
        out = dict(Parallel(32)(delayed(score_one)(i, dims, with_int) for i in h.DEV))
        m = h.evaluate(out); m["family"] = "image fit (GPU)"; res[name] = m; sc[name] = out
        print(f"{name:24s} top1 {m['top1']:.1%} rank {m['mean_rank']:.2f} rho {m['rho']:+.2f} 8b {m['top1_8bit']:.0%} "
              f"16b {m['top1_16bit']:.0%} folds " + " ".join(f"{x:.0%}" for x in m["folds"]), flush=True)
json.dump(res, open("results.json", "w"), indent=1); json.dump(sc, open("scores.json", "w"))
