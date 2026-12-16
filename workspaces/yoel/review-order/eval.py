# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas"]
# ///
"""Which order finds and fixes the most for an expert's time? Follows PLAN.md. Needs gains.csv (gains.py); the simulated experts' answers are in answers.csv beside this file.
uv run workspaces/yoel/review-order/eval.py"""
import json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).parent; R = H.parents[2]; OUT = R / "data/_work/review_order"
N = ["Background", "Platinum", "Lamella", "Crack", "Vacuum"]; G = [f"g{i}" for i in range(5)]
CUT = json.loads((R / "workspaces/will/overnight/judge/params_lamella.json").read_text())["bad_below_accuracy"]
seq = {i: c["cluster_id"] for c in json.loads((R / "shared/splits/lamella_split.json").read_text())["clusters"] for i in c["ids"]}
pct = lambda x: f"{100 * x:.0f}%"

def load():
    d = pd.read_csv(OUT / "gains.csv"); d["seq"] = d.case.map(seq).fillna(d.case)
    said = lambda k: np.where((k == d.says) | (k < 0), 0, d[G].values[np.arange(len(d)), np.maximum(k, 0)])   # same as the mask, or unsure: nothing changes
    d["perfect"] = said(d.true.values); d["found_perfect"] = d.real
    if (H / "answers.csv").exists():
        a = pd.read_csv(H / "answers.csv")
        for who, x in a.groupby("expert"):
            k = d[["case", "k"]].merge(x, on=["case", "k"], how="left").answer.map({n: i for i, n in enumerate(N)}).fillna(-1).astype(int).values
            k = np.where(d.object == "lamella", k, -1); d[who] = said(k); d["found_" + who] = d.real & (k >= 0) & (k != d.says); d["k_" + who] = k
    return d

line = lambda d: np.where(d.object == "lamella", .75, .7)
def sure_then_big(d, cut=None): return (d.sure > (line(d) if cut is None else cut)) * 1e9 + d["size"]
ORDERS = {"biggest first (app today)": lambda d: d["size"].astype(float), "sure, then big (on trial)": sure_then_big, "surest first": lambda d: d.sure + d["size"] * 1e-12,
          "sureness times size": lambda d: d.sure * d["size"], "best possible": lambda d: d.perfect + d["size"] * 1e-9}
TODAY, TRIAL = list(ORDERS)[:2]

def walk(d, score, gain, found, ns):
    """Per image: share of what can be fixed, and share of its real mistakes, after n places."""
    s = d.assign(_s=score).sort_values(["case", "_s"], ascending=[True, False]); s["n"] = s.groupby("case").cumcount() + 1
    can = d[d.perfect > 0].groupby("case").perfect.sum(); real = d.groupby("case").real.sum()
    return {n: (s[s.n <= n].groupby("case")[gain].sum().reindex(can.index) / can, (s[s.n <= n].groupby("case")[found].sum() / real.replace(0, np.nan)).dropna()) for n in ns}

def at_random(d, gain, found, ns):
    c = d.groupby("case"); can = d[d.perfect > 0].groupby("case").perfect.sum(); real = c.real.sum().replace(0, np.nan); size = c.size()
    return {n: ((np.minimum(n / size, 1) * c[gain].sum()).reindex(can.index) / can, (np.minimum(n / size, 1) * c[found].sum() / real).dropna()) for n in ns}

S = lambda v: v.groupby(v.index.map(lambda c: seq.get(c, c))).mean()
def diff(a, b, rng):
    x = S(a - b).values; q = np.quantile([rng.choice(x, len(x)).mean() for _ in range(4000)], [.025, .975]); return f"{100 * x.mean():+.0f} ({100 * q[0]:+.0f} to {100 * q[1]:+.0f})"

def table(d, who, ns=(1, 2, 3)):
    gain, found, rng = who, "found_" + who, np.random.default_rng(0)
    base = walk(d, ORDERS[TODAY](d), gain, found, ns)
    cols = [f"fixed, {n}" for n in ns] + [f"found, {n}" for n in ns]; rows = {}
    w = {k: walk(d, f(d), gain, found, ns) for k, f in ORDERS.items()} | {"random": at_random(d, gain, found, ns)}
    for k, v in w.items(): rows[k] = [pct(S(v[n][0]).mean()) for n in ns] + [pct(S(v[n][1]).mean()) for n in ns]
    for k in (TRIAL, "surest first", "sureness times size"): rows[f"{k.split(' (')[0]}, minus today"] = [diff(w[k][n][j], base[n][j], rng) for j in (0, 1) for n in ns]
    print(pd.DataFrame(rows, index=cols).T.to_markdown()); n_can, n_real = len(base[ns[0]][0]), len(base[ns[0]][1])
    print(f"({d.case.nunique()} images; {n_can} with something to fix, {n_real} with a real mistake; the intervals rest on {len(S(base[ns[0]][0]))} milling sequences or volumes for fixed and {len(S(base[ns[0]][1]))} for found, each counts once; columns: after that many places)\n")

shown = lambda d: d.sort_values("size", ascending=False).groupby("case").head(6).groupby("case")["size"].sum()   # what app.js toCheck adds up

def queue(d, who, parts=(.1, .2, .5, 1)):
    """The whole Review list: the expert works through the images, at most 6 places each, and stops after a share of all answers."""
    d = d.copy(); one = d.groupby("case").first(); cases = one.index.values; rng = np.random.default_rng(0); out = {}
    bad = (1 - one.wrong / one.pixels) < CUT
    images = {"today: most marked first": shown(d) / one.pixels, "lowest chance of being fine first": -one.quality, "nearly fine first": one.quality,
              "most surely-marked first": d[d.sure > line(d)].groupby("case")["size"].sum().reindex(cases).fillna(0)}
    for pn, pf in ((TODAY, ORDERS[TODAY]), (TRIAL, sure_then_big)):
        s = d.assign(_s=pf(d)).sort_values(["case", "_s"], ascending=[True, False]); s = s[s.groupby("case").cumcount() < 6]
        for name, v in {**images, "random": None}.items():
            runs = []
            for _ in range(200 if v is None else 1):
                rank = dict(zip(cases, rng.permutation(len(cases)) if v is None else (-v).rank(method="first")))
                t = s.assign(r=s.case.map(rank)).sort_values("r", kind="stable"); total = len(t); row = []
                for p in parts:
                    g = t.iloc[:round(p * total)].groupby("case")[who].sum().reindex(cases).fillna(0)
                    fine = (1 - (one.wrong - g) / one.pixels) >= CUT
                    row += [(fine & bad).sum() - (~fine & ~bad).sum(), g.sum() / one.wrong.sum()]
                runs.append(row)
            m = np.mean(runs, 0); out[f"{name} | {pn.split(' (')[0]}"] = [f"{m[2 * i]:.0f}, {pct(m[2 * i + 1])}" for i in range(len(parts))]
    print(pd.DataFrame(out, index=[f"after {pct(p)} of answers" for p in parts]).T.to_markdown()); print(f"(masks made fine minus fine ones spoiled, {bad.sum()} of {len(cases)} are bad at the start; then share of all wrong pixels fixed; {len(d)} places)\n")

if __name__ == "__main__":
    d = load(); L = d[d.object == "lamella"]; V = L[L.verdict == "review"]; who = [c[6:] for c in d if c.startswith("found_")]
    for w in who[1:]:
        x = V[V["k_" + w] >= 0]; right = x["k_" + w] == x.true; hi = x.sure > .75
        print(f"{w}: names the true main material in {pct(right.mean())} of {len(x)} places ({len(V) - len(x)} unsure); sure places {pct(right[hi].mean())}, others {pct(right[~hi].mean())}; real mistakes corrected {pct(V['found_' + w].sum() / V.real.sum())}; false alarms changed {pct((x['k_' + w] != x.says)[~x.real].mean())}; all answers together fix {pct(V[w].sum() / V.groupby('case').wrong.first().sum())} of wrong pixels (perfect {pct(V.perfect.sum() / V.groupby('case').wrong.first().sum())})")
    for w in who: print(f"\n### Lamella, images in Review, expert: {w}\n"); table(V, w)
    print("\n### Lamella, all 132 images, perfect expert\n"); table(L, "perfect")
    print("\n### Other lines for 'sure' (perfect expert, Review): share fixed after 1 place, minus today\n"); rng = np.random.default_rng(0); b = walk(V, ORDERS[TODAY](V), "perfect", "found_perfect", (1,))[1]
    for c in (.55, .6, .65, .7, .75, .8, .85, .9): a = walk(V, sure_then_big(V, c), "perfect", "found_perfect", (1,))[1]; print(f"- over {pct(c)} ({(V.sure > c).sum()} places): fixed {diff(a[0], b[0], rng)}, found {diff(a[1], b[1], rng)}")
    for w in who: print(f"\n### The list of images in Review, expert: {w}\n"); queue(V, w)
    for o in ("vesicle", "placenta"): print(f"\n### {o}, {d[d.object == o].case.nunique()} labelled volumes, perfect expert\n"); table(d[d.object == o], "perfect", (1, 3, 6))

    # ---- Added after seeing the results above (not in PLAN.md) ----
    print("\n\n# Added after the first results\n\n### Steadier measure: share of ALL wrong pixels of the mask fixed, every Review image, sure-then-big minus today (points)\n")
    for w in who:
        one = V.groupby("case").wrong.first(); rng = np.random.default_rng(0); row = []
        for n in (1, 2, 3):
            a, b = [V.assign(_s=f(V)).sort_values(["case", "_s"], ascending=[True, False]).groupby("case").head(n).groupby("case")[w].sum() / one for f in (sure_then_big, ORDERS[TODAY])]
            row.append(f"after {n}: {diff(a, b, rng)}; today {100 * S(b).mean():+.0f}, on trial {100 * S(a).mean():+.0f}")
        print(f"- {w}: " + " | ".join(row))
    print("\n### Stop after the sure places: is it enough?\n"); wrong = V.groupby("case").wrong.first(); one = V.groupby("case").first(); bad = (1 - one.wrong / one.pixels) < CUT
    def judged(x, w):
        g = x.groupby("case")[w].sum().reindex(one.index).fillna(0); fine = (1 - (one.wrong - g) / one.pixels) >= CUT
        return f"{len(x)} answers, {pct(g.sum() / wrong.sum())} of wrong pixels fixed, {(fine & bad).sum()} of {bad.sum()} bad masks made fine, {(~fine & ~bad).sum()} of {(~bad).sum()} fine ones spoiled, {(g < 0).sum()} masks worse", S(g / one.wrong)
    for w in who:
        (a, ga), (b, gb) = judged(V[V.sure > .75], w), judged(V, w); x = (ga - gb).values; q = np.quantile([np.random.default_rng(i).choice(x, len(x)).mean() for i in range(2000)], [.025, .975])
        print(f"- {w}\n  - sure only: {a}\n  - every place: {b}\n  - sure only minus every place, share of the mask's wrong pixels, per sequence: {100 * x.mean():+.0f} points ({100 * q[0]:+.0f} to {100 * q[1]:+.0f})")
    print("\n### The image list with intervals: masks made fine (net of spoiled), 'most surely-marked first' minus another list, 'sure, then big' inside each image\n")
    V2 = V.assign(_s=sure_then_big(V)).sort_values(["case", "_s"], ascending=[True, False]); V2 = V2[V2.groupby("case").cumcount() < 6]; by = {s: g for s, g in V2.groupby("seq")}; names = list(by)
    def net(t, key, w, p):
        c = t.groupby("id").agg(wrong=("wrong", "first"), pixels=("pixels", "first"), key=(key, "sum" if key == "surely" else "first")); sign = {"surely": -1, "marked": -1, "quality": 1}[key]
        c = c.assign(o=sign * c.key).sort_values("o", kind="stable"); t = t.assign(r=t.id.map({i: r for r, i in enumerate(c.index)})).sort_values("r", kind="stable")
        g = t.iloc[:round(p * len(t))].groupby("id")[w].sum().reindex(c.index).fillna(0); b = (1 - c.wrong / c.pixels) < CUT; f = (1 - (c.wrong - g) / c.pixels) >= CUT; return (f & b).sum() - (~f & ~b).sum()
    V2["surely"] = V2["size"] * (V2.sure > .75); V2["marked"] = V2.case.map(shown(V) / one.pixels); V2["id"] = V2.case; by = {s: g for s, g in V2.groupby("seq")}; rng = np.random.default_rng(0)
    draws = [pd.concat([by[s].assign(id=by[s].case + f"_{j}") for j, s in enumerate(rng.choice(names, len(names)))]) for _ in range(400)]
    for w in who:
        for other, n in (("marked", "today's list"), ("quality", "lowest chance of being fine first")):
            out = [f"after {pct(p)}: {net(V2, 'surely', w, p) - net(V2, other, w, p):+d} ({np.quantile(z := [net(t, 'surely', w, p) - net(t, other, w, p) for t in draws], .025):+.0f} to {np.quantile(z, .975):+.0f})" for p in (.1, .2, .5)]
            print(f"- {w}, against {n}: " + "; ".join(out))
    print("\nReview images with no sure place:", (no := ~one.index.isin(V[V.sure > .75].case)).sum(), "of", len(one), "| bad masks among them:", (bad & no).sum(), "| with a real mistake:", (V.groupby("case").real.any() & no).sum())

    # ---- Added after the independent check (EVAL.md, "The check") ----
    print("\n\n# Added after the independent check\n"); V = V.copy(); rng = np.random.default_rng(0)
    b, a = [walk(V, f(V), "perfect", "found_perfect", (1,))[1] for f in (ORDERS[TODAY], sure_then_big)]
    for j, n in enumerate(("fixed", "found")):
        x = S(a[j] - b[j]).values; flips = np.abs((rng.choice([-1, 1], (20000, len(x))) * x).mean(1)); t = np.sort(x)[::-1]
        print(f"- {n} after 1 place, perfect expert: {100 * x.mean():+.0f} over {len(x)} sequences ({(x > 0).sum()} better, {(x == 0).sum()} same, {(x < 0).sum()} worse), sign-flip p = {(flips >= abs(x.mean()) - 1e-12).mean():.2f}; without the best 1, 2, 3 sequences: {', '.join(f'{100 * t[k:].mean():+.0f}' for k in (1, 2, 3))}")
    V["nobody"] = np.where(V.others >= 0, V[G].values[np.arange(len(V)), V.others.clip(0)], 0); sure = V[V.sure > .75]
    print(f"- Nobody asked, sure places filled with what the other masks say: {judged(sure, 'nobody')[0]}; the other masks name the true main material in {pct((sure.others == sure.true).mean())} of the sure places ({', '.join(w + ' ' + pct((sure['k_' + w] == sure.true).mean()) for w in who[1:])})")
    print(f"- The other masks agree on one answer (no line needed): {judged(V[V.others >= 0], 'perfect')[0]}")
    print(f"- Two materials offered: {pct((sure.others >= 0).mean())} of sure places, {pct((V[V.sure <= .75].others >= 0).mean())} of the rest")
    V2 = V2[V2.sure > .75]; draws = [t[t.sure > .75] for t in draws]
    for w in who: print(f"- {w}, only sure places asked, 'most surely-marked first' minus today's list, masks made fine after 50% of answers: {net(V2, 'surely', w, .5)} against {net(V2, 'marked', w, .5)}, difference {np.quantile(z := [net(t, 'surely', w, .5) - net(t, 'marked', w, .5) for t in draws], .025):+.0f} to {np.quantile(z, .975):+.0f}")
    low = V[V.sure <= .75]
    for e in (0, .02, .05, .1, .2): 
        r = np.random.default_rng(1); sims = []
        for _ in range(200):
            g = low.perfect.values.copy()
            for w in [who[1:][r.integers(3)]]: m = r.random(len(low)) < e / max((low["k_" + w] != low.true).mean(), 1e-9); g = np.where(m, low[w], g)
            sims.append(g.sum())
        print(f"  an expert who is wrong on {pct(e)} of the unsure places, with the agents' mistakes: those places add {100 * np.mean(sims) / wrong.sum():+.0f} points to the share of wrong pixels fixed")
