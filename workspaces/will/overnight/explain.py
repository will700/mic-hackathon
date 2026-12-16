# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "tifffile", "matplotlib"]
# ///
"""explanations.html: 12 loop cases (4 per dataset: a good mask, a bad one, an unclear one, a false alarm), each explained three
ways: by kind of evidence (pillar), by mistake (label-free, from the vote of the other masks), by region (the 3 most suspicious
places). The judge's score is the recommended one with all other masks (the single best check chosen on other folds; agreement on 3D). The truth is shown last, greyed: the
judge never saw it. Writes design/explanations.html."""
import base64, io, os, sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_tables as B, techniques as T  # noqa
D = os.path.join(HERE, "design")
C = pd.read_csv(f"{D}/cases.csv.gz"); M = pd.read_csv(f"{D}/masks.csv.gz").merge(C[["case", "dataset", "part"]], on="case")
S = pd.read_csv(f"{D}/scores.csv.gz"); K = pd.read_csv(f"{D}/techniques.csv").set_index("technique")
Dd = pd.read_csv(f"{D}/designs.csv.gz")
sc = Dd[(Dd.design == "one_check") & (Dd.job == "spot") & (Dd.setting == "many")].set_index("mask_id").score
M = M[(M.part == "loop") & M.mask_id.isin(sc.index)].copy(); M["score"] = M.mask_id.map(sc)
mx = S.groupby("mask_id").n_others.transform("max"); Sm = S[(S.n_others == mx) & (S.status == "ok")]
W = Sm.pivot_table(index="mask_id", columns="technique", values="value")
KINDS = {"missing": "a piece is missing", "extra": "an extra piece", "thick": "borders too far out (too thick)", "thin": "borders too far in (too thin)",
         "class": "wrong class inside a region", "merged": "objects merged", "split": "an object split"}


def pct(ds, t, v):  # percentile of this value among the dataset's masks, oriented so low = worse
    col = W.loc[W.index.isin(M[M.dataset == ds].mask_id), t].dropna()
    if K.loc[t, "needs_ranges"] == 1:
        col = -np.abs(col - col.median()); v = -abs(v - W.loc[W.index.isin(M[M.dataset == ds].mask_id), t].dropna().median())
    return float((col < v).mean() * 100)


def nth(x):
    x = int(round(x)); return f"{x}{'th' if 10 <= x % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(x % 10, 'th')}"


def png(fig):
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=60, bbox_inches="tight"); plt.close(fig)
    return base64.b64encode(b.getvalue()).decode()


picks = []
for ds in ("lamella", "vesicle", "placenta"):
    d = M[M.dataset == ds]
    lo_s, lo_q = d.score.quantile(.2), d.true_quality.quantile(.25)
    cand = {"good mask, judged good": d[(d.score > d.score.quantile(.7)) & (d.true_quality > d.true_quality.quantile(.6))],
            "bad mask, judged bad": d[(d.score < lo_s) & (d.true_quality < lo_q)],
            "unclear (middle score)": d[(d.score - d.score.median()).abs() < d.score.std() * .2],
            "false alarm (judged bad, mask fine)": d[(d.score < d.score.quantile(.3)) & (d.true_quality > d.true_quality.median())]}
    for lab, c in cand.items():
        if len(c): picks.append((ds, lab, c.sample(1, random_state=3).iloc[0]))
html = ["<!doctype html><meta charset=utf-8><title>Judge explanations</title><style>body{font:14px system-ui;max-width:1100px;margin:auto;padding:16px;color:#222;background:#fff}"
        ".case{border-top:1px solid #ccc;padding:12px 0}.g{color:#888}img{max-width:100%}td{vertical-align:top;padding:4px 10px}h3{margin:4px 0}</style>",
        "<h1>How the judge explains itself: 12 cases</h1><p>Loop cases only (lamella dev, our own 3D model masks). Score: the recommended judge with all other masks (the single best check chosen on other folds; agreement on 3D), "
        "other masks, as a percentile among the dataset's masks (low = judged bad). Each case is explained three ways. Truth at the end, greyed: the judge never saw it. "
        "For the morning call: which of the three would a microscopist act on?</p>"]
for ds, lab, r in picks:
    loader = B.lamella_case if ds == "lamella" else B.vol_case
    img, masks, truth, *_ = loader(r.case)
    m = next(x["m"] for x in masks if x["mask_id"] == r.mask_id); oth = [x["m"] for x in masks if x["mask_id"] != r.mask_id]
    dis = np.mean([o != m for o in oth], 0)
    z = slice(None) if img.ndim == 2 else int(np.argmax(dis.reshape(dis.shape[0], -1).sum(1)))
    I, Mm, Dm, Tr = (a[z] if img.ndim == 3 else a for a in (img, m, dis, truth))
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
    ax[0].imshow(I, cmap="gray"); ax[0].set_title("image" + (f" (slice {z})" if img.ndim == 3 else ""))
    ax[1].imshow(I, cmap="gray"); ax[1].imshow(np.ma.masked_equal(Mm, 0), cmap="tab10", alpha=.45, interpolation="nearest"); ax[1].set_title("the mask")
    ax[2].imshow(I, cmap="gray"); ax[2].imshow(np.ma.masked_less(Dm, .3), cmap="autumn", alpha=.8); ax[2].set_title("where the other masks disagree")
    for a in ax: a.axis("off")
    pic = png(fig)
    # by pillar
    rows = []
    for p in ("image_fit", "physics", "disagreement"):
        ts = [t for t in K.index if K.loc[t, "pillar"] == p and t in W and not np.isnan(W.loc[r.mask_id, t])]
        ps = [pct(ds, t, W.loc[r.mask_id, t]) for t in ts]
        worst = ts[int(np.argmin(ps))] if ts else None
        rows.append(f"<li><b>{p.replace('_', ' ')}</b>: {nth(np.mean(ps))} percentile" + (f"; weakest: {K.loc[worst, 'sentence']} ({nth(min(ps))})" if worst else "") + "</li>")
    # by mistake (label-free)
    est = {k: r.get(f"est_err_{k}", np.nan) for k in ("missing", "extra", "thick", "thin", "class")}
    est = {k: v for k, v in est.items() if pd.notna(v)}
    mk = max(est, key=est.get) if est else None
    by_m = f"Compared with the vote of the other masks, the largest difference is <b>{KINDS[mk]}</b>" if mk else "not available for this case yet"
    # by region: 3 most disagreed-on blocks
    bs = [b for b in B.blocks(dis.shape, B.CFG[ds]["block"])]
    top = sorted(bs, key=lambda b: -dis[b].mean())[:3]
    reg = "".join(f"<li>{'rows %d-%d, columns %d-%d' % (b[-2].start, b[-2].stop, b[-1].start, b[-1].stop)}{', slices %d-%d' % (b[0].start, b[0].stop) if img.ndim == 3 else ''}: "
                  f"{100 * dis[b].mean():.0f}% of pixels disputed</li>" for b in top)
    q_pct = (M[M.dataset == ds].score < r.score).mean() * 100
    html.append(f"<div class=case><h3>{ds}: {lab}</h3><p>Judge score: <b>{nth(q_pct)} percentile</b> of {ds} masks.</p><img src='data:image/png;base64,{pic}'>"
                f"<table><tr><td><b>By kind of evidence</b><ul>{''.join(rows)}</ul></td><td><b>By mistake</b><p>{by_m}.</p></td><td><b>By region</b><ol>{reg}</ol></td></tr></table>"
                f"<p class=g>Truth (not used): quality {r.true_quality:.3f} ({'pixel accuracy' if ds == 'lamella' else 'Dice against the vote'}); main mistake "
                f"{max(('missing', 'extra', 'thick', 'thin', 'class'), key=lambda k: r.get(f'err_{k}', 0) or 0)}. Case {r.case}, {r.recipe}.</p></div>")
open(f"{D}/explanations.html", "w").write("\n".join(html))
print(len(picks), "cases ->", f"{D}/explanations.html", os.path.getsize(f"{D}/explanations.html") // 1024, "KB")
