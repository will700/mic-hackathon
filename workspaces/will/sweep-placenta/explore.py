# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Look at candidate structure per case: fractions, union/vote, containment, pairwise Dice. Saves slice pngs."""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import CASES, OUT, load


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "explore").mkdir(exist_ok=True)
    for case in CASES:
        img, M = load(case)
        n = len(M)
        vote = M.sum(0)
        fr = M.reshape(n, -1).mean(1)
        flat = M.reshape(n, -1)
        inter = (flat[:, None, :] & flat[None, :, :]).sum(-1) if False else None
        # containment: frac of i inside j
        cont = np.zeros((n, n))
        dice = np.zeros((n, n))
        s = flat.sum(1)
        for i in range(n):
            for j in range(n):
                it = np.count_nonzero(flat[i] & flat[j])
                cont[i, j] = it / max(s[i], 1)
                dice[i, j] = 2 * it / max(s[i] + s[j], 1)
        prec1 = [(cont[i] > 0.999).sum() - 1 for i in range(n)]  # how many others contain i
        print(f"{case} union {np.mean(vote>0):.3f} all {np.mean(vote==n):.3f} maj {np.mean(vote>n/2):.3f} "
              f"fr {np.round(fr,2).tolist()} contained_by {prec1} meanDice {np.round((dice.sum(1)-1)/(n-1),3).tolist()}")
        z = 128
        fig, ax = plt.subplots(2, 6, figsize=(24, 8))
        ax[0, 0].imshow(img[z], cmap="gray"); ax[0, 0].set_title(f"{case} img")
        ax[0, 1].imshow(vote[z], cmap="viridis", vmin=0, vmax=n); ax[0, 1].set_title("vote")
        for k in range(n):
            a = ax.flat[2 + k]
            a.imshow(img[z], cmap="gray"); a.imshow(M[k, z], alpha=0.35, cmap="Reds"); a.set_title(f"c{k} {fr[k]:.2f}")
        for a in ax.flat: a.axis("off")
        plt.tight_layout(); plt.savefig(OUT / "explore" / f"{case}.png", dpi=50); plt.close()
