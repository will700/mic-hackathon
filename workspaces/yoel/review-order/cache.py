# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "tifffile", "imagecodecs", "pillow", "scikit-learn", "scikit-image"]
# ///
"""Keeps what the second round needs of each lamella dev image: image at half size, the 3 model masks, the label (only to score), the judge's pick.
lockf -k ~/Developer/mic-hackathon/data/_work/heavy.lock uv run workspaces/yoel/review-order/cache.py"""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import places as P
from places import readers, overnight_judge
C = P.R / "data/_work/review_order/cache"
def one(j):
    _, _, id, path, masks, truth = j; n = P.OBJECTS["lamella"]["classes"]
    img, _ = readers.image(path); ms = [readers.mask(p, s, img.shape, n) for s, p in masks]; s = overnight_judge(img, ms, "lamella")
    np.savez_compressed(C / f"{id}.npz", img=img, m=np.stack(ms), t=readers.mask(truth, "truth", img.shape, n), src=[a for a, _ in masks], best=int(np.argmax([x["rank_score"] for x in s["masks"]])),
                        verdict=s["verdict"]["balanced"], quality=[x["quality"] for x in s["masks"]])
if __name__ == "__main__":
    C.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(5) as ex: print(len(list(ex.map(one, [j for j in P.jobs() if j[1].startswith("3")]))))
