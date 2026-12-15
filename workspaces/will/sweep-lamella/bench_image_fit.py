"""Bench experiment (shared/bench API): image fit + boundary penalty, the best single signal in Will's lamella sweep.
Per image, at half resolution: features = local mean (sigma 3 and 8 px) and log local contrast (sigma 3), z-scored
within the image. One Gaussian per class, fitted on pixels where all 4 candidates agree. Score = sum over all
pixels of log P(candidate's class | features) minus LAMBDA x number of class-boundary pixels.
LAMBDA = 0 gives the plain image-fit check (scored on disputed pixels only, as in the texture note).
Details: docs/notes/2026-12-15-lamella-signal-sweep.md"""
import numpy as np
from scipy import ndimage as ndi

LAMBDA = 1.0
K = 5


def _features(image):
    a = image.astype(np.float32)
    lo, hi = np.percentile(a, [1, 99]); a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    H, W = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
    a = a[:H, :W].reshape(H // 2, 2, W // 2, 2).mean((1, 3))
    m3 = ndi.gaussian_filter(a, 3)
    sd = np.sqrt(np.maximum(ndi.gaussian_filter(a * a, 3) - m3 * m3, 0))
    F = np.stack([m3, ndi.gaussian_filter(a, 8), np.log(sd + 1e-3)], -1).reshape(-1, 3)
    return (F - F.mean(0)) / (F.std(0) + 1e-6)


def score(image, labels, lam=None):
    lam = LAMBDA if lam is None else lam
    F = _features(image)
    H, W = labels.shape[1] // 2, labels.shape[2] // 2
    L = labels[:, :2 * H:2, :2 * W:2].reshape(4, -1).T
    agree = (L == L[:, :1]).all(1); rng = np.random.default_rng(0)
    ll = np.full((len(F), K), -1e9)
    for k in range(K):
        p = np.flatnonzero(agree & (L[:, 0] == k))
        if len(p) < 20: continue
        Z = F[rng.choice(p, min(4000, len(p)), replace=False)]
        mu = Z.mean(0); C = np.cov(Z.T) + 1e-3 * np.eye(3); Ci = np.linalg.inv(C)
        d = F - mu; ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", d, Ci, d) + np.linalg.slogdet(C)[1])
    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    out = []
    for c in range(4):
        lab = L[:, c]
        if lam == 0:
            dis = ~agree
            out.append(lp[dis, lab[dis]].mean() if dis.any() else 0.0)
        else:
            g = lab.reshape(H, W)
            boundary = ((g != np.roll(g, 1, 0)) | (g != np.roll(g, 1, 1))).sum()
            out.append(lp[np.arange(len(lab)), lab].sum() - lam * boundary)
    return out
