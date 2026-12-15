# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy"]
# ///
"""Build the synthetic-damage benchmark per unlocked case.

Pseudo-truth PT = voxels marked by >= 3 of the 10 real candidates (see RESULTS.md for why).
Sets written per case to CACHE/{case}_syn.npz:
  indep  : 10 candidates, each PT + 1-3 random damage types at random severity (independent recipes)
  paired : 5 random recipes x 2 seeds (mimics the real data, where candidates come in 5 near-duplicate pairs)
  pertype: 15 damage types x 5 severities (0.2..1.0), single damage each
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import CACHE, CASES, load
from damage import DAMAGES, apply_recipe, dice, random_recipe

K_PT = 3
LEVELS = [0.2, 0.4, 0.6, 0.8, 1.0]


def build(case):
    out = CACHE / f"{case}_syn.npz"
    if out.exists():
        return case, "cached"
    _, M = load(case)
    pt = M.sum(0) >= K_PT
    rng = np.random.default_rng(int(case[2:]) * 104729 + 7)
    meta = {"pt_frac": float(pt.mean()), "indep": [], "paired": [], "pertype": []}
    indep, paired, pertype = [], [], []
    for _ in range(10):
        r = random_recipe(rng)
        m = apply_recipe(pt, r, rng)
        indep.append(m); meta["indep"].append({"recipe": r, "dice": dice(m, pt)})
    for _ in range(5):
        r = random_recipe(rng)
        for _ in range(2):
            rj = [(n, float(min(1.0, s * rng.uniform(0.9, 1.1)))) for n, s in r]
            m = apply_recipe(pt, rj, rng)
            paired.append(m); meta["paired"].append({"recipe": rj, "dice": dice(m, pt)})
    for name in DAMAGES:
        for s in LEVELS:
            m = apply_recipe(pt, [(name, s)], rng)
            pertype.append(m); meta["pertype"].append({"recipe": [(name, s)], "dice": dice(m, pt)})
    pk = lambda L: np.packbits(np.stack(L), axis=-1)
    np.savez(out, pt=np.packbits(pt, axis=-1), indep=pk(indep), paired=pk(paired), pertype=pk(pertype))
    (CACHE / f"{case}_syn.json").write_text(json.dumps(meta))
    d = {}
    for e in meta["pertype"]:
        d.setdefault(e["recipe"][0][0], []).append(round(e["dice"], 3))
    return case, f"pt {pt.mean():.3f} indep dice {sorted(round(e['dice'],2) for e in meta['indep'])} " + \
        " ".join(f"{k}:{v}" for k, v in d.items())


if __name__ == "__main__":
    cases = sys.argv[1:] or CASES
    with ProcessPoolExecutor(min(8, len(cases))) as ex:
        for case, msg in ex.map(build, cases):
            print(case, msg, flush=True)
