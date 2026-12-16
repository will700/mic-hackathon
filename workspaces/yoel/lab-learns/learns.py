# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Can a person's first checks save later ones? Plan: PLAN.md. Only reads score tables. Run from the repo root: uv run workspaces/yoel/lab-learns/learns.py"""
import pathlib
import numpy as np, pandas as pd
O = pathlib.Path("workspaces/will/overnight"); DRAWS = 300; TARGET = .10

def load(d):
    m = pd.read_csv(O / d / "masks.csv.gz").merge(pd.read_csv(O / d / "cases.csv.gz")[["case", "dataset", "group", "part"]], on="case")
    s = pd.read_csv(O / d / "scores.csv.gz"); s = s[s.status == "ok"]
    one = s[s.n_others == 0].pivot_table(index="mask_id", columns="technique", values="value")
    m["one"] = m.mask_id.map((np.exp(one.shape_frag) + one.fit_edge.clip(0, 1)) / 2)
    many = s[(s.technique == "agree_median")]; m["agree"] = m.mask_id.map(many.sort_values("n_others").groupby("mask_id").value.last())
    return m

def cut_of(s, bad, careful):
    """The lowest limit the checks allow. inf: none."""
    best = np.inf
    for v in np.unique(s):
        on = s >= v; b, n = bad[on].sum(), on.sum()
        if ((b + .5) / (n + 1) if careful else b / n) <= TARGET + 1e-9: return v
    return best

def play(s, bad, n, order, e, careful, rng):
    """Check n masks in this order, then accept what is above the limit. Returns (share of the list accepted unseen, share of bad in it)."""
    N = len(s); said = bad ^ (rng.random(N) < e)
    if order == "worst first": ix = np.argsort(s + 1e-9 * rng.random(N))[:n]
    elif order == "middle":
        ix = []
        for _ in range(n):
            g, b = [s[i] for i in ix if not said[i]], [s[i] for i in ix if said[i]]
            at = (np.mean(g) + np.mean(b)) / 2 if g and b else np.median(s) if not ix else (min(g) if g else max(b))
            left = np.setdiff1d(np.arange(N), ix); d = np.abs(s[left] - at) + 1e-9 * rng.random(len(left)); ix.append(left[d.argmin()])
    else: ix = rng.permutation(N)[:n]
    ix = np.array(ix); rest = np.ones(N, bool); rest[ix] = False
    if order == "no score": on = rest if ((said[ix].sum() + .5) / (n + 1) if careful else said[ix].mean()) <= TARGET + 1e-9 else rest & False
    else: on = rest & (s >= cut_of(s[ix], said[ix], careful))
    return on.sum() / N, on.sum(), bad[on].sum()

def auc(s, b):
    r = pd.Series(s).rank().values; n1, n0 = (~b).sum(), b.sum()
    return (r[~b].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else np.nan

if __name__ == "__main__":
    P = print; sets = {}
    for d in ("design_outside", "design_mito", "design"):
        m = load(d)
        for k, g in m.groupby("dataset"): sets[k] = g[(g.source == "track1")].copy()
    P(f"Sets and labs. 'Finds bad' is how often the score puts a good mask above a bad one, inside one lab (0.5 is luck).\n")
    labs = {}
    for k, g in sets.items():
        if k == "lamella": continue
        g = g[g.part.isin(["loop", "sealed"])] if k in ("vesicle", "placenta") else g
        line = {"vesicle": .797, "placenta": .835}.get(k, g.true_quality.quantile(.25)); g = g.assign(bad=g.true_quality < line)
        one = {r: (x.one.values, x.bad.values) for r, x in g.dropna(subset=["one"]).groupby("recipe")}
        top = g.dropna(subset=["agree"]); top = top.loc[top.groupby("case").agree.idxmax()]
        labs[k] = {"one": one, "several": {"first of all": (top.agree.values, top.bad.values)}}
        P(f"- {k}: {g.case.nunique()} volumes, truth {g.truth_kind.unique()}, bad below {line:.3f}. " + ", ".join(f"{r} {b.mean():.0%} bad, finds {auc(s, b):.2f}" for r, (s, b) in one.items()) + f". Several masks, the first: {top.bad.mean():.0%} bad, finds {auc(top.agree.values, top.bad.values):.2f}")
    rows = []
    for k, w in labs.items():
        for how, L in w.items():
            for lab, (s, b) in L.items():
                for n in (5, 10, 15):
                    if n > .75 * len(s): continue
                    for order in ("worst first", "random", "middle", "no score"):
                        for e in (0, .1, .2):
                            for careful in (True, False):
                                rng = np.random.default_rng(0); r = np.array([play(s, b, n, order, e, careful, rng) for _ in range(DRAWS)], float)
                                rows.append(dict(set=k, how=how, lab=lab, n=n, order=order, e=e, careful=careful, acc=r[:, 0].mean(), on=r[:, 1].sum(), bad=r[:, 2].sum()))
    R = pd.DataFrame(rows); out = pathlib.Path("data/_work/lab_learns"); out.mkdir(parents=True, exist_ok=True); R.to_csv(out / "rows.csv", index=False)
    for careful in (True, False):
        P(f"\n## {'Careful' if careful else 'Simple (E32)'} limit. Each cell: share of the list accepted unseen / bad among those / labs above 10% bad")
        for (k, how), g in R[R.careful == careful].groupby(["set", "how"], sort=False):
            P(f"\n**{k}, {how}** ({g.lab.nunique()} lab(s))\n\n| checks | person wrong | " + " | ".join(("worst first", "random", "middle", "no score")) + " |\n|---|---|---|---|---|---|")
            for (n, e), x in g.groupby(["n", "e"]):
                c = []
                for o in ("worst first", "random", "middle", "no score"):
                    y = x[x.order == o]; sh = y.bad / y.on.where(y.on > 0); c.append(f"{y.acc.mean():.0%} / {y.bad.sum() / max(y.on.sum(), 1):.0%} / {(sh > .10).sum()}")
                P(f"| {n} | {e:.0%} | " + " | ".join(c) + " |")
