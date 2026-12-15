# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "scikit-image", "scikit-learn"]
# ///
"""Smoke test: run_group on 4 real WL001 masks plus 2 extra masks."""
import sys, time
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import load
from signals import image_ctx, run_group

img, R = load("WL001")
ctx = image_ctx(img)
t = time.time()
rows, xrows, _ = run_group(R[:4], ctx, np.random.default_rng(0), extra=R[4:6])
print(time.time() - t)
print(rows[0]); print(xrows[1])
