#!/bin/bash
# Reserve list 1: repeat the design comparison with new random folds (groups kept together). SEED=1..n. Off git (design_reseed*/).
set -eu
cd "$(dirname "$0")"; S=${SEED:-1}; O=design_reseed$S; mkdir -p $O
uv run --with pandas --with numpy python - <<PY
import pandas as pd, numpy as np, shutil
C = pd.read_csv("design/cases.csv.gz"); rng = np.random.default_rng($S)
loop = C.part == "loop"
for ds in C.dataset.unique():
    g = C.loc[loop & (C.dataset == ds), "group"].unique(); f = dict(zip(rng.permutation(g), np.arange(len(g)) % 5))
    C.loc[loop & (C.dataset == ds), "fold"] = C.loc[loop & (C.dataset == ds), "group"].map(f)
C.to_csv("$O/cases.csv.gz", index=False)
for t in ("masks.csv.gz", "scores.csv.gz", "regions.csv.gz", "techniques.csv"): shutil.copy("design/" + t, "$O/" + t)
PY
N_RANDOM=20 DESIGN_DIR=$O uv run designs.py > $O/designs.log 2>&1
cd design && DESIGN_DIR=../$O uv run compare.py > ../$O/compare.md 2>/dev/null
echo done $O
