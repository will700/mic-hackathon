# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib", "pandas", "scipy", "scikit-image", "tifffile"]
# ///
"""Visual round 4 (diagnosis only, after the final look; nothing is chosen from it): why does one placenta mask fail against the
real label? For WL011 and WL019: image, real label, the vote of the given candidates, and the best and worst of our models by the
real label, on the slice where they differ most. Also prints Dice of the vote and of each model against the real label."""
import os, sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.environ["FINAL"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import build_tables as B  # noqa
fig, ax = plt.subplots(2, 5, figsize=(20, 8))
for r, c in enumerate(("WL011", "WL019")):
    img, masks, truth, *_ = B.vol_case(c)
    z_ = np.load(f"{B.W}/t1/cache/{c}.npz"); sh = tuple(z_["shape"]); vote = np.unpackbits(z_["vote"], axis=-1)[..., : sh[-1]].astype(bool)
    d = lambda a, b: 2 * (a & b).sum() / (a.sum() + b.sum() + 1e-9)
    q = {m["recipe"]: d(m["m"] > 0, truth > 0) for m in masks}
    print(c, "vote vs label", round(d(vote, truth > 0), 3), {k: round(v, 3) for k, v in sorted(q.items(), key=lambda x: x[1])})
    best = max(q, key=q.get); worst = min(q, key=q.get)
    mb = next(m["m"] for m in masks if m["recipe"] == best) > 0; mw = next(m["m"] for m in masks if m["recipe"] == worst) > 0
    z = int(np.argmax((mb != mw).reshape(mb.shape[0], -1).sum(1)))
    for k, (a, t) in enumerate([(img[z], "image"), (truth[z] > 0, "real label"), (vote[z], f"vote of given ({d(vote, truth > 0):.2f})"),
                                (mb[z], f"best: {best} ({q[best]:.2f})"), (mw[z], f"worst: {worst} ({q[worst]:.2f})")]):
        ax[r, k].imshow(a, cmap="gray"); ax[r, k].set_title(f"{c} z{z}: {t}"); ax[r, k].axis("off")
plt.tight_layout(); out = os.path.join(HERE, "round4_placenta_labelled.png"); plt.savefig(out, dpi=45); print(out)
