# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "tifffile", "imagecodecs"]
# ///
"""Does Will's overnight judge also spot bad masks among the 3 lamella models we were GIVEN, not only in the pool of 11 (3 given + 8 of ours)?
Reads the overnight design tables. Agreement is recomputed among the 3 given models, as a user with those masks would have it.
Bad = worst quarter of the 396 given masks. AUROC, 95% intervals from redrawing milling sequences.
Run from the repo root: uv run workspaces/yoel/pillar-combos/given_models_check.py"""
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from combos import DEV, MODELS, R, auroc, load
D = R / "workspaces/will/overnight/design"

if __name__ == "__main__":
    C, M, S, P = (pd.read_csv(D / f"{f}.csv.gz") for f in ("cases", "masks", "scores", "designs"))
    L = M.merge(C[["case", "dataset", "group"]], on="case").query("dataset == 'lamella' and source in @MODELS").set_index(["case", "source"])
    L = L.loc[[(i, m) for i in DEV for m in MODELS]]; y = L.true_quality.to_numpy(); bad = y < np.quantile(y, .25); g = L.group.to_numpy()
    with ProcessPoolExecutor() as ex: Z = list(ex.map(load, DEV))
    acc = np.array([z[0] for z in Z]).ravel(); print("their true quality against our pixel accuracy, largest gap:", np.abs(acc - y).max().round(5))
    tech = lambda t: S[(S.technique == t) & (S.n_others == 0)].set_index("mask_id").value.reindex(L.mask_id).to_numpy()
    des = lambda d: P[(P.design == d) & (P.job == "spot") & (P.n_others == 0)].set_index("mask_id").score.reindex(L.mask_id).to_numpy()
    X = {"recommended, one mask (average of all checks)": des("flat"), "recommended, several masks (loose pieces)": tech("shape_frag"),
         "agreement among the 3 given models": np.array([z[1] for z in Z]).ravel(), "by_job, one mask": des("by_job"), "image average (control)": des("image_average")}
    assert all(np.isfinite(v).all() for v in X.values())
    u = np.unique(g); rng = np.random.default_rng(0); ix = {k: np.flatnonzero(g == k) for k in u}
    B = [b for b in (np.concatenate([ix[k] for k in rng.choice(u, len(u))]) for _ in range(2000)) if 0 < bad[b].sum() < len(b)]
    boot = {n: np.array([auroc(v[b], bad[b]) for b in B]) for n, v in X.items()}; q = lambda v: "[{:+.2f}, {:+.2f}]".format(*np.quantile(v, [.025, .975]))
    print(len(y), "masks,", len(u), "sequences, bad below", round(float(np.quantile(y, .25)), 4))
    for n, v in X.items(): print(f"  {n:48s} {auroc(v, bad):.2f} {q(boot[n])}")
    for a, b in (("agreement among the 3 given models", "recommended, several masks (loose pieces)"), ("recommended, several masks (loose pieces)", "recommended, one mask (average of all checks)"),
                 ("recommended, one mask (average of all checks)", "image average (control)")):
        print(f"  {a} minus {b}: {auroc(X[a], bad) - auroc(X[b], bad):+.2f} {q(boot[a] - boot[b])}")
