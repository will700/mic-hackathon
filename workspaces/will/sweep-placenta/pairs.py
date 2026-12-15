# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch"]
# ///
"""Pairwise Dice between real candidates per case (GPU), to see if candidates come in related pairs."""
import sys

import numpy as np
import torch

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import CASES, load

np.set_printoptions(precision=2, linewidth=200)
for case in CASES:
    img, M = load(case)
    Xf = torch.from_numpy(M.reshape(len(M), -1)).cuda().float()
    I = (Xf @ Xf.T).cpu().numpy()
    s = np.diag(I)
    D = 2 * I / (s[:, None] + s[None, :])
    np.fill_diagonal(D, 0)
    best = D.argmax(1)
    mutual = [(i, int(best[i])) for i in range(len(M)) if best[best[i]] == i and i < best[i]]
    print(case, "mutual nearest pairs", mutual, "pair dice", [round(float(D[i, j]), 3) for i, j in mutual],
          "median off-diag", round(float(np.median(D[D > 0])), 3))
    if case in ("WL001", "WL016"):
        print(D)
