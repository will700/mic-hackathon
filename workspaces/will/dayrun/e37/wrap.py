# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy"]
# ///
"""E37 (test queue, expert review P1-4): energy_l1's border count uses np.roll, so the image's top and bottom (and left and right) edges count as
borders between each other. Does counting only interior borders change how often the corrected lamella mask comes first?
Same setting as E24: 132 dev images, 4 given masks (half size, sweep cache), image fit with seeds 0..19 (same fit for both versions, only the border term
differs), alone and after Fred's one-piece rule (E24 cache). Per image and per sequence; images changed.
usage (repo root): uv run workspaces/will/dayrun/e37/wrap.py [WORKERS] -> e37/report_e37.md"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/sweep-lamella"))
import signals as S  # noqa: E402
SP = json.load(open(f"{REPO}/shared/splits/lamella_split.json")); DEV = sorted(SP["dev"]); SEQ = {i: c["cluster_id"] for c in SP["clusters"] for i in c["ids"]}


def inner(lab):
    b = np.zeros(lab.shape, bool); v = lab[1:] != lab[:-1]; h = lab[:, 1:] != lab[:, :-1]
    b[1:] |= v; b[:-1] |= v; b[:, 1:] |= h; b[:, :-1] |= h; return b


def wrapped_inner(lab):   # what S._boundary marks: a pixel differs from the one above or to the left (with wrap-around); same rule without the wrap
    b = np.zeros(lab.shape, bool); b[1:] |= lab[1:] != lab[:-1]; b[:, 1:] |= lab[:, 1:] != lab[:, :-1]; return b


def one(i):
    z = np.load(f"{REPO}/data/_work/sweep_lamella/{i}.npz"); F = z["X"][:, 16:19]; L = z["L"]; e24 = json.load(open(f"{REPO}/data/_work/dayrun/e24/{i}.json"))
    Bw = [S._boundary(L[:, a].reshape(S.H, S.W)).sum() for a in range(4)]; Bi = [wrapped_inner(L[:, a].reshape(S.H, S.W)).sum() for a in range(4)]
    out = []
    for s in range(20):
        m = S._gauss_fit(F, L, ~S._dis(L), rng=np.random.default_rng(s)); lp = S._gauss_lp(m, F); u = [float(lp[np.arange(len(L)), L[:, a]].sum()) for a in range(4)]
        out.append(([u[a] - Bw[a] for a in range(4)], [u[a] - Bi[a] for a in range(4)]))
    return dict(image=i, piece=e24["piece"], proof=e24["proof"], E=out, diff=[int(a - b) for a, b in zip(Bw, Bi)])


def hit(e, piece, proof, lim):
    e = np.array(e, float); br = np.array(piece) > lim
    if br.all(): br[:] = False
    e[br] = -np.inf; t = e == e.max(); return t[proof] / t.sum()


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 12) as p: R = p.map(one, DEV)
    seq = np.array([SEQ[r["image"]] for r in R]); us = np.unique(seq); rng = np.random.default_rng(0); B = [rng.choice(us, len(us)) for _ in range(2000)]
    out = ["# E37: energy_l1 with and without wrap-around borders (132 dev images, 20 seeds; luck 25%)", "",
           f"Wrap-around border pixels per mask: median {np.median([d for r in R for d in r['diff']]):.0f}, max {max(d for r in R for d in r['diff'])} (of about 400,000 pixels).", "",
           "| rule | per image (mean over seeds) | per sequence | images changed (per seed, mean) | fix minus shipped, per sequence |", "|---|---|---|---|---|"]
    for name, lim in (("energy_l1 alone", np.inf), ("one piece, then energy_l1 (shipped)", .001)):
        Hw = np.array([[hit(r["E"][s][0], r["piece"], r["proof"], lim) for r in R] for s in range(20)])
        Hi = np.array([[hit(r["E"][s][1], r["piece"], r["proof"], lim) for r in R] for s in range(20)])
        ps = lambda H: np.mean([pd.Series(h).groupby(seq).mean().mean() for h in H])
        d = pd.Series((Hi - Hw).mean(0)).groupby(seq).mean(); bs = [d.loc[b].mean() for b in B]
        out.append(f"| {name}, wrap (as shipped) | {Hw.mean():.1%} | {ps(Hw):.1%} | | |")
        out.append(f"| {name}, interior only | {Hi.mean():.1%} | {ps(Hi):.1%} | {np.mean([(a != b).sum() for a, b in zip(Hi, Hw)]):.1f} | {d.mean():+.1%} ({np.quantile(bs, .025):+.1%} to {np.quantile(bs, .975):+.1%}) |")
    txt = "\n".join(out); open(os.path.join(HERE, "report_e37.md"), "w").write(txt); print(txt)
