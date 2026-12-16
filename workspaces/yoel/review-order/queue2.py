# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas", "scikit-learn"]
# ///
"""Round 2 of the review strategy as one queue, see PLAN-2.md. Needs clean.csv (clean.py), gains_app.csv (gains.py --app) and picks.json.
uv run workspaces/yoel/review-order/queue2.py"""
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
R = Path(__file__).resolve().parents[3]; O = R / "data/_work/review_order"; K = json.loads((O / "picks.json").read_text())
CUT = json.loads((R / "workspaces/will/overnight/judge/params_lamella.json").read_text())["bad_below_accuracy"]
F = ["two", "ls", "thick", "thin", "near", "image", "q"]

def load():
    d = pd.read_csv(O / "clean.csv"); d = d[d["size"] >= 240].reset_index(drop=True); d["real"] = d.gain > 0; d["two"] = (d.votes == 2).astype(float); d["ls"] = np.log(d["size"]); d["thin"] = d.thick / np.sqrt(d["size"])
    d["q"] = [K[c]["quality"][m] if K[c]["quality"][m] is not None else .5 for c, m in zip(d.case, d["mask"])]; d["best"] = [K[c]["best"] == m for c, m in zip(d.case, d["mask"])]; d["verdict"] = d.case.map(lambda c: K[c]["verdict"])
    w = 1 / d.groupby("seq")["size"].transform("count"); d["p"] = 0.; d["up"] = 0.; d["dn"] = 0.; near = links(d)
    for s in d.seq.unique():
        te = (d.seq == s).values; m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500)).fit(d.loc[~te, F], d.real[~te], logisticregression__sample_weight=w[~te]); d.loc[te, "p"] = m.predict_proba(d.loc[te, F])[:, 1]
        # what one answer says about its look-alikes, learned on the other sequences: log odds to add after "wrong" and after "right"
        n = np.ones((2, 2))
        for q, g in near.items():
            if q[0] != s:
                v = np.zeros((2, 2))
                for a, b in g: v[int(d.real[a]), int(d.real[b])] += 1; v[int(d.real[b]), int(d.real[a])] += 1
                n += v / v.sum()
        r = n / n.sum(0, keepdims=True); d.loc[te, "up"], d.loc[te, "dn"] = np.log(r[1, 1] / r[1, 0]), np.log(r[0, 1] / r[0, 0])
    return d, near

def links(d):
    """Pairs of places: another image of the same series, same dispute, boxes overlap. Kept apart by series and by mask slot rule (the mask under review comes from any model)."""
    out = {}
    for s, g in d.groupby("seq"):
        B = g[["y0", "y1", "x0", "x1"]].values.astype(float); h = np.minimum(B[:, None, 1], B[None, :, 1]) - np.maximum(B[:, None, 0], B[None, :, 0]); v = np.minimum(B[:, None, 3], B[None, :, 3]) - np.maximum(B[:, None, 2], B[None, :, 2])
        i = np.clip(h, 0, None) * np.clip(v, 0, None); a = (B[:, 1] - B[:, 0]) * (B[:, 3] - B[:, 2]); u = i / (a[:, None] + a[None] - i); same = lambda c: np.equal.outer(*[pd.factorize(g[c])[0]] * 2)
        ok = np.triu((u >= .3) & same("x") & same("y") & ~same("case"), 1); ix = g.index.values; p = [(ix[a_], ix[b_]) for a_, b_ in zip(*np.nonzero(ok))]
        if p: out[(s,)] = p
    return out

def outcome(fix, one):
    g = fix.reindex(one.index).fillna(0); bad = (1 - one.wrong / one.pixels) < CUT; fine = (1 - (one.wrong - g) / one.pixels) >= CUT
    return int((fine & bad).sum() - (~fine & ~bad).sum()), g.sum() / one.wrong.sum()

def curve(log, one):
    """log: for each question the list of (image, pixels fixed) it caused. Result after every question."""
    g = dict.fromkeys(one.index, 0.); wrong, px = one.wrong.to_dict(), one.pixels.to_dict(); fine = lambda c: (1 - (wrong[c] - g[c]) / px[c]) >= CUT; start = {c: fine(c) for c in g}; n = 0; tot = 0.; W = one.wrong.sum(); out = [(0, 0.)]
    for step in log:
        for c, v in step: a = fine(c); g[c] += v; n += int(fine(c)) - int(a); tot += v
        out.append((n, tot / W))
    return np.array(out, float)

def wrong_on(d, e, shared, rng, near):
    """Which places this expert gets wrong. shared: the same mistake on every look-alike."""
    r = rng.random(len(d))
    if shared:
        root = np.arange(len(d))
        def top(a):
            while root[a] != a: root[a] = root[root[a]]; a = root[a]
            return a
        pos = {i: k for k, i in enumerate(d.index)}
        for g in near.values():
            for a, b in g:
                if a in pos and b in pos: root[top(pos[a])] = top(pos[b])
        r = r[[top(a) for a in range(len(d))]]
    return r < e

def decided(v, bad_answer, sure_only=True):
    """The strategy of 16 Dec on the app's own places: images by sure area, sure places first by size, then stop. Or the app before: biggest first, every place, at most 6."""
    v = v.assign(err=bad_answer, s=v.sure > .75); ans = np.where(v.err, np.where(v.true == v.says, np.where(v.others >= 0, v.others, 2 * (v.says != 2)), v.says), v.true)
    v["fix"] = np.where(ans == v.says, 0, v[[f"g{i}" for i in range(5)]].values[np.arange(len(v)), ans])
    if sure_only: v = v[v.s]
    v = v.sort_values("size", ascending=False); v = v[v.groupby("case").cumcount() < (99 if sure_only else 6)]; area = v.groupby("case")["size"].sum(); v = v.assign(a=v.case.map(area)).sort_values(["a", "case", "size"], ascending=[False, True, False])
    return [[(c, f)] for c, f in zip(v.case, v.fix)]

def clean(v, bad_answer, near, order, reuse, most=400):
    """Clean questions in the given order; with reuse, an answer also moves the chance of its look-alikes."""
    idx = v.index.values; pos = {i: k for k, i in enumerate(idx)}; real = v.real.values; says = np.where(bad_answer, ~real, real); gain = v.gain.values.astype(float); case = v.case.values; size = v["size"].values.astype(float)
    lo = np.log(v.p / (1 - v.p)).values.copy(); up, dn = v.up.values, v.dn.values; done = np.zeros(len(v), bool); log = []; nb = [[] for _ in idx]
    for g in near.values():
        for a, b in g:
            if a in pos and b in pos: nb[pos[a]].append(pos[b]); nb[pos[b]].append(pos[a])
    if order == "sure, then big": stat = v.two.values * 1e9 + size; area = v[v.two == 1].groupby("case")["size"].sum(); rank = -v.case.map(area).fillna(0).values * 1e9 - stat; todo = [k for k in np.argsort(rank) if v.two.values[k]]
    heard = np.zeros(len(v))
    while len(log) < most:
        if order == "sure, then big":
            while todo and done[todo[0]]: todo.pop(0)
            if not todo: break
            k = todo[0]
        else:
            p = 1 / (1 + np.exp(-lo)); worth = np.where(done, 0, p * size)
            if reuse: worth = np.array([0 if done[k] else worth[k] + .5 * sum(worth[j] for j in nb[k]) for k in range(len(v))])
            k = int(worth.argmax())
            if worth[k] <= 0: break
        done[k] = True; step = [(case[k], gain[k])] if says[k] else []
        if reuse:
            for j in nb[k]:
                if done[j]: continue
                heard[j] += 1; lo[j] += (up[j] if says[k] else dn[j]) / heard[j]; q = 1 / (1 + np.exp(-lo[j]))   # look-alikes of look-alikes say the same thing again, so each further answer counts less
                if q >= .85: done[j] = True; step.append((case[j], gain[j]))
                elif q < .10: done[j] = True
        log.append(step)
    return log

def first(c, n): i = np.flatnonzero(c[:, 0] >= n); return int(i[0]) if len(i) else None
if __name__ == "__main__":
    d, near = load(); A = pd.read_csv(O / "gains_app.csv"); A["seq"] = A.case.map(d.groupby("case").seq.first()); V = d[d.best & (d.verdict == "review")]; W = A[A.best & (A.verdict == "review")]
    one = d[d.best].groupby("case").first()[["wrong", "pixels", "seq"]]; one = one[one.index.isin(W.case.unique())]; print("(a) Review today:", len(one), "images,", one.seq.nunique(), "sequences,", ((1 - one.wrong / one.pixels) < CUT).sum(), "bad\n")
    S = {"app before (biggest first, all)": lambda e1, e2: decided(W, e1, False), "decided (sure, then stop)": lambda e1, e2: decided(W, e1), "+ clean questions": lambda e1, e2: clean(V, e2, near, "sure, then big", False), "+ ask where it pays": lambda e1, e2: clean(V, e2, near, "pays", False), "+ reuse answers": lambda e1, e2: clean(V, e2, near, "pays", True)}
    show = (5, 10, 20, 40, 60, 100, 150)
    for e, shared in ((0, False), (.1, False), (.1, True), (.25, False), (.25, True)):
        print(f"expert wrong on {e:.0%}" + (", same mistake on look-alikes" if shared else ""))
        for n, f in S.items():
            runs = []
            for seed in range(1 if e == 0 else 60): rng = np.random.default_rng(seed); runs.append(curve(f(rng.random(len(W)) < e, wrong_on(V, e, shared, rng, near)), one))
            at = lambda k: np.mean([r[min(k, len(r) - 1)] for r in runs], 0); print(f"  {n:34s} asked {np.mean([len(r) - 1 for r in runs]):4.0f} | net made fine, pixels after " + ", ".join(f"{k}: {at(k)[0]:.1f} {at(k)[1]:.0%}" for k in show))

# ---- Queue (b): every dev image, each of the 3 models in turn as the mask under review (PLAN-2.md) ----
def value(v, bad_answer, near=None, e0=.2, bundle=False):
    """Change 4 (and 5): the highest size times (chance wrong - e0) first, stop at 0. near: an answer "the mask is right" also drops its look-alikes. Nothing is ever changed without being asked."""
    v = v.assign(err=bad_answer, w=v.p * v["size"]); key = ["case", "x", "y", "votes"] if bundle else ["case", "x", "y", "votes", "k", "x0"]
    g = v.groupby(key, sort=False).agg(size=("size", "sum"), w=("w", "sum"), gain=("gain", "sum"), err=("err", "first"), ids=("gain", lambda q: list(q.index))).reset_index(); g["worth"] = g.w - e0 * g["size"]
    g = g[g.worth > 0].sort_values("worth", ascending=False); skip, log = set(), []; twin = {}
    for q in (near or {}).values():
        for a, b in q: twin.setdefault(a, []).append(b); twin.setdefault(b, []).append(a)
    for r in g.itertuples():
        if near is not None and all(i in skip for i in r.ids): continue
        yes = (r.gain > 0) != r.err; log.append([(r.case, r.gain)] if yes else [])
        if not yes: skip.update(j for i in r.ids for j in twin.get(i, []))
    return log

def queue_b(d, near, A, seeds=20, draws=1000):
    src = {c: list(np.load(O / "cache" / f"{c}.npz")["src"]) for c in d.case.unique()}; d["source"] = [src[c][m] for c, m in zip(d.case, d["mask"])]; mask = d.groupby(["source", "case"]).first()[["wrong", "pixels", "seq"]]
    w = A.groupby(["source", "case"]).first()[["wrong", "pixels"]]; w["seq"] = w.index.get_level_values(1).map(d.groupby("case").seq.first()); mask = pd.concat([mask, w[~w.index.isin(mask.index)]]); bad = (1 - mask.wrong / mask.pixels) < CUT
    print(f"\n(b) {len(mask)} masks, {mask.seq.nunique()} sequences, {bad.sum()} bad\n")
    S = {"app before (6 biggest)": lambda D, W, e, f: decided(W, f, False), "decided (sure, then stop)": lambda D, W, e, f: decided(W, f), "4 ask where mask is likelier wrong than expert": lambda D, W, e, f: value(D, e),
         "4+5 one question per dispute": lambda D, W, e, f: value(D, e, bundle=True), "4+5, a 'mask is right' also skips look-alikes": lambda D, W, e, f: value(D, e, near, bundle=True)}
    rng0 = np.random.default_rng(0); seqs = mask.seq.unique(); boot = [np.bincount(rng0.integers(len(seqs), size=len(seqs)), minlength=len(seqs)) for _ in range(draws)]; si = {s: i for i, s in enumerate(seqs)}; sm = np.array([si[s] for s in mask.seq]); fine0 = ~bad.values
    for err in (0, .1, .2, .3):
        print(f"expert wrong on {err:.0%}"); R_ = {}
        for n, f in S.items():
            per = np.zeros((len(mask), 4))   # questions, made fine, spoiled, pixels fixed, for each mask
            for seed in range(1 if err == 0 else seeds):
                for so in ("model_1", "model_2", "model_3"):
                    D, W = d[d.source == so], A[A.source == so]; rng = np.random.default_rng([seed, int(so[-1])]); log = f(D, W, rng.random(len(D)) < err, rng.random(len(W)) < err); fix, ask = {}, {}
                    for st in log:
                        for c, v in st: fix[c] = fix.get(c, 0) + v
                    i = mask.index.get_level_values(0) == so; g = np.array([fix.get(c, 0) for c in mask.index[i].get_level_values(1)]); fine = (1 - (mask.wrong[i].values - g) / mask.pixels[i].values) >= CUT
                    per[i, 1] += fine & ~fine0[i]; per[i, 2] += ~fine & fine0[i]; per[i, 3] += g; per[i, 0] += len(log) / i.sum()
            per /= 1 if err == 0 else seeds; R_[n] = per; t = per.sum(0); print(f"  {n:46s} {t[0]:4.0f} questions | {t[1]:5.1f} of {bad.sum()} made fine, {t[2]:4.1f} spoiled | {t[3] / mask.wrong.sum():4.0%} of wrong pixels | {t[0] / max(t[1] - t[2], .1):5.1f} questions per mask gained")
        base = R_["decided (sure, then stop)"]
        for n, per in R_.items():
            if per is base: continue
            z = per - base; by = np.zeros((len(seqs), 2)); np.add.at(by, sm, np.c_[z[:, 1] - z[:, 2], z[:, 3] / mask.wrong.sum()]); q = np.quantile([b @ by for b in boot], [.025, .975], axis=0)
            print(f"     {n:43s} minus decided: masks {by[:, 0].sum():+.1f} ({q[0, 0]:+.1f} to {q[1, 0]:+.1f}), pixels {100 * by[:, 1].sum():+.0f} points ({100 * q[0, 1]:+.0f} to {100 * q[1, 1]:+.0f})")
if __name__ == "__main__": queue_b(d, near, A)

# ---- Change 6: the plain rule, image by image ----
def disputes(v, bad_answer=None, least=0):
    v = v[v.votes == 2] if bad_answer is None else v.assign(err=bad_answer)[lambda q: q.votes == 2]; v = v if "err" in v else v.assign(err=False)
    g = v.groupby(["case", "x", "y"], sort=False).agg(size=("size", "sum"), gain=("gain", "sum"), err=("err", "first"), patches=("gain", "size")).reset_index(); g["area"] = g.groupby("case")["size"].transform("sum"); return g[g["size"] >= least].sort_values(["area", "case", "size"], ascending=[False, True, False])
def plain(v, bad_answer, least=0): g = disputes(v, bad_answer, least); return [[(r.case, r.gain)] if (r.gain > 0) != r.err else [] for r in g.itertuples()]

def last(d, A, draws=1000, seeds=20):
    b = [(d[d.source == s], A[A.source == s]) for s in ("model_1", "model_2", "model_3")]; a = [(d[d.best & (d.verdict == "review")], A[A.best & (A.verdict == "review")])]; sq = d.groupby("case").seq.first()
    for name, parts in (("(b) 396 masks", b), ("(a) Review today", a)):
        M = [pd.concat([D[["case", "wrong", "pixels"]], W[["case", "wrong", "pixels"]]]).groupby("case").first() for D, W in parts]; seqs = sorted({sq.get(c, c) for o in M for c in o.index}); W_ = sum(o.wrong.sum() for o in M); print(f"\n{name}, finished image by image; bad masks: {sum(int(((1 - o.wrong / o.pixels) < CUT).sum()) for o in M)}")
        ks = (10, 20, 40, 80, 9999)
        for err in (0, .1, .2, .3):
            res = {}
            for n, f in (("decided", lambda D, W, e, g: decided(W, g)), ("one question per dispute", lambda D, W, e, g: plain(D, e))):
                per = {k: {s: np.zeros(2) for s in seqs} for k in ks}; asks = 0
                for (D, W), o in zip(parts, M):
                    for seed in range(1 if err == 0 else seeds):
                        rng = np.random.default_rng(seed); log = f(D, W, rng.random(len(D)) < err, rng.random(len(W)) < err); asks += len(log); fine0 = (1 - o.wrong / o.pixels) >= CUT
                        for k in ks:
                            g = pd.Series(0., o.index)
                            for st in log[:k]:
                                for c, v in st: g[c] += v
                            z = ((1 - (o.wrong - g) / o.pixels) >= CUT).astype(int) - fine0.astype(int)
                            for c in g.index[(g != 0)]: per[k][sq.get(c, c)] += (z[c], g[c] / W_)
                m = 1 if err == 0 else seeds; res[n] = {k: np.array([per[k][s] for s in seqs]) / m for k in ks}; print(f"  wrong on {err:.0%}: {n:26s} {asks / m:4.0f} questions | net masks made fine, pixels after " + ", ".join(f"{k if k < 9999 else 'all'}: {res[n][k][:, 0].sum():.1f} {res[n][k][:, 1].sum():.0%}" for k in ks))
            rng = np.random.default_rng(0); ix = [rng.integers(len(seqs), size=len(seqs)) for _ in range(draws)]
            for k in ks: z = res["one question per dispute"][k] - res["decided"][k]; q = np.quantile([z[i].sum(0) for i in ix], [.025, .975], axis=0); print(f"       difference after {k if k < 9999 else 'all'}: masks {z[:, 0].sum():+.1f} ({q[0, 0]:+.1f} to {q[1, 0]:+.1f}), pixels {100 * z[:, 1].sum():+.0f} ({100 * q[0, 1]:+.0f} to {100 * q[1, 1]:+.0f})")
if __name__ == "__main__": last(d, A)

# ---- Does a person still add anything? Today's queue, places filled with what the other masks say, nobody asked ----
def nobody(A):
    W = A[A.best & (A.verdict == "review")]; one = W.groupby("case").first(); g = W[[f"g{i}" for i in range(5)]].values[np.arange(len(W)), W.others.clip(lower=0)]; bad = (1 - one.wrong / one.pixels) < CUT
    say = lambda n, f: print(f"  {n:44s} {((fine := (1 - (one.wrong - f.reindex(one.index).fillna(0)) / one.pixels) >= CUT) & bad).sum()} of {bad.sum()} made fine, {(~fine & ~bad).sum()} of {(~bad).sum()} spoiled, {f.sum() / one.wrong.sum():.0%} of wrong pixels")
    s = (W.sure > .75) & (W.others >= 0); print(f"\nToday's queue, {len(one)} images, {(W.sure > .75).sum()} sure places ({W.real[W.sure > .75].mean():.0%} real), {(W.sure <= .75).sum()} others ({W.real[W.sure <= .75].mean():.0%} real)")
    say("nobody, sure places copied from the others", pd.Series(np.where(s, g, 0), W.case).groupby(level=0).sum()); say("perfect person, sure places", pd.Series(np.where(W.sure > .75, np.where(W.true == W.says, 0, W[[f"g{i}" for i in range(5)]].values[np.arange(len(W)), W.true]), 0), W.case).groupby(level=0).sum())
if __name__ == "__main__": nobody(A)
