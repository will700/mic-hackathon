# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "joblib"]
# ///
"""Retrain advice: for each mask source (model), where does it go wrong, in which image conditions, and what to do.

For the person who builds the models ("which images does my model get wrong, so I know what to correct and retrain
on?", docs/notes/2026-12-15-product-system-design.md). Works on 2D or 3D, any number of classes, two or more sources.

Two modes:
  label-free   a source is 'outvoted' where all the other sources agree with each other and it differs. Needs >= 3
               sources. Pixels where the others disagree are left out.
  corrections  a source is wrong where it differs from an expert-corrected mask (e.g. what the review queue returns).
Conditions are read from the image only, inside each material (material = plurality label of all sources):
  dark / bright        lowest / highest fifth of local brightness (sigma 4) within that material in that case
  flat / busy          lowest / highest fifth of local contrast (local std, sigma 4): washed out / textured, curtaining
  border               within 3 px of a material border
  frame                within 20 px of the image or volume side
API:
  c = profile_case(image, {"model_1": m1, ...}, truth=None)   -> counts for one case
  rep = report([c1, c2, ...], case_ids, class_names)          -> dict, plus rep["text"]: advice in plain words
Validation on the lamella dev images: `uv run model_report.py -j 32` compares label-free advice with the advice from the
proofread masks (the truth), writes results_model_report.md.
"""
import csv, json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

CONDS = ("dark", "bright", "flat", "busy", "border", "frame")
ADVICE = {
    "dark": "add shadowed / dim examples to training and use brightness and gamma augmentation",
    "bright": "add examples with bright glow or charging at edges, and brightness augmentation",
    "flat": "add low-contrast examples; consider local contrast normalisation before the model",
    "busy": "add textured examples (curtaining, stripes, debris)",
    "border": "borders are placed differently from the reference: check the labelling convention, or weight borders in the loss",
    "frame": "errors at the image side: check padding and tiling at inference",
}


def _quint(v, mat, nmat):
    q = np.full(v.shape, 2, np.int8)
    for c in range(nmat):
        s = mat == c
        if s.sum() < 50: continue
        e = np.quantile(v[s], [0.2, 0.8])
        q[s & (v <= e[0])] = 0; q[s & (v >= e[1])] = 4
    return q


def profile_case(image, masks, truth=None, nclass=None):
    names = list(masks)
    M = np.stack([np.asarray(masks[n]).astype(np.int64) for n in names])
    nclass = nclass or int(max(M.max(), 0 if truth is None else int(np.max(truth))) + 1)
    img = np.asarray(image, np.float32)
    lo, hi = np.percentile(img, [1, 99]); img = np.clip((img - lo) / (hi - lo + 1e-9), 0, 1)
    # plurality label (ties -> first source)
    votes = np.stack([(M == c).sum(0) for c in range(nclass)])
    mat = votes.argmax(0)
    first = M[0]; tie = (votes.max(0) == np.take_along_axis(votes, first[None], 0)[0])
    mat = np.where(tie, first, mat)
    mu = ndi.gaussian_filter(img, 4); sd = np.sqrt(np.maximum(ndi.gaussian_filter(img ** 2, 4) - mu ** 2, 0))
    bq, cq = _quint(mu, mat, nclass), _quint(sd, mat, nclass)
    b = np.zeros(mat.shape, bool)
    for ax in range(mat.ndim):
        sl0 = [slice(None)] * mat.ndim; sl1 = list(sl0); sl0[ax] = slice(None, -1); sl1[ax] = slice(1, None)
        d = mat[tuple(sl0)] != mat[tuple(sl1)]
        b[tuple(sl0)] |= d; b[tuple(sl1)] |= d
    near = ndi.distance_transform_edt(~b) <= 3
    fr = np.zeros(mat.shape, bool)
    for ax in range(mat.ndim):
        n = mat.shape[ax]; k = min(20, n // 4)
        idx = np.arange(n); m = (idx < k) | (idx >= n - k)
        shape = [1] * mat.ndim; shape[ax] = n
        fr |= m.reshape(shape)
    cond = {"dark": bq == 0, "bright": bq == 4, "flat": cq == 0, "busy": cq == 4, "border": near, "frame": fr}
    out = {"names": names, "nclass": nclass, "n_mat": np.bincount(mat.ravel(), minlength=nclass).tolist(), "src": {}}
    for k, n in enumerate(names):
        if truth is not None:
            ref = np.asarray(truth).astype(np.int64); valid = np.ones(mat.shape, bool)
        else:
            if len(names) < 3: raise ValueError("label-free mode needs 3 or more sources")
            others = np.delete(M, k, 0)
            valid = (others == others[0]).all(0); ref = others[0]
        wrong = valid & (M[k] != ref)
        # counts[material, condition(+all), called-as]: wrong pixels; tot[material, condition(+all)]: valid pixels
        W = np.zeros((nclass, len(CONDS) + 1, nclass), np.int64); T = np.zeros((nclass, len(CONDS) + 1), np.int64)
        for j, cn in enumerate(list(CONDS) + ["all"]):
            sel = valid if cn == "all" else valid & cond[cn]
            T[:, j] = np.bincount(ref[sel], minlength=nclass)[:nclass]
            w = wrong & (True if cn == "all" else cond[cn])
            W[:, j] = np.bincount(ref[w] * nclass + M[k][w], minlength=nclass * nclass)[:nclass * nclass].reshape(nclass, nclass)
        out["src"][n] = {"W": W, "T": T}
    return out


def report(cases, case_ids, class_names, min_lift=2.0, min_cases=0.5, top=3):
    names = cases[0]["names"]; nc = cases[0]["nclass"]; J = len(CONDS)
    rep = {"sources": {}}
    lines = []
    for n in names:
        W = np.stack([c["src"][n]["W"] for c in cases]); T = np.stack([c["src"][n]["T"] for c in cases])
        Ws, Ts = W.sum(3), T  # wrong pixels [case, material, cond]
        base = Ws[:, :, J].sum(0) / np.maximum(Ts[:, :, J].sum(0), 1)          # per material
        found = []
        for m in range(nc):
            if Ts[:, m, J].sum() == 0: continue
            for j, cn in enumerate(CONDS):
                tot, wr = Ts[:, m, j].sum(), Ws[:, m, j].sum()
                if tot < 1000 or wr < 100: continue
                rate = wr / tot; lift = rate / max(base[m], 1e-9)
                # rest of the material, outside this condition
                rest = (Ws[:, m, J].sum() - wr) / max(Ts[:, m, J].sum() - tot, 1)
                lift = rate / max(rest, 1e-9)
                act = (Ws[:, m, J] > 0) & (Ts[:, m, j] > 0)
                cr = Ws[:, m, j] / np.maximum(Ts[:, m, j], 1)
                crest = (Ws[:, m, J] - Ws[:, m, j]) / np.maximum(Ts[:, m, J] - Ts[:, m, j], 1)
                consist = float((cr > crest)[act].mean()) if act.sum() else 0.0
                excess = wr - rest * tot
                called = W[:, m, j].sum(0); called[m] = 0
                worst = np.argsort(-(Ws[:, m, j]))[:5]
                found.append(dict(material=class_names[m], condition=cn, rate=float(rate), lift=float(lift),
                                  cases=consist, n_cases=int(act.sum()), excess=float(excess),
                                  called=class_names[int(called.argmax())],
                                  worst_cases=[case_ids[i] for i in worst if Ws[i, m, j] > 0]))
        found.sort(key=lambda f: -f["excess"])
        flagged = [f for f in found if f["lift"] >= min_lift and f["cases"] >= min_cases]
        rep["sources"][n] = {"all": found, "advice": flagged[:top]}
        lines.append(f"**{n}**")
        if not flagged:
            lines.append("- no condition stands out")
        for f in flagged[:top]:
            lines.append(f"- {f['condition']} {f['material']}: calls it {f['called']}, {f['lift']:.1f}x its rate elsewhere in "
                         f"{f['material']}, in {100 * f['cases']:.0f}% of {f['n_cases']} cases. {ADVICE[f['condition']].capitalize()}. "
                         f"Correct first: {', '.join(f['worst_cases'][:3])}")
    rep["text"] = "\n".join(lines)
    return rep


# ---------------------------------------------------------------- lamella validation
def _lamella_case(i):
    from per_lam import LAM, ROWS, KEY
    import tifffile
    slot = {v: s for s, v in KEY[i].items() if s in "ABCD"}
    a = tifffile.imread(LAM / ROWS[i]["image"]); a = a[..., 0] if a.ndim == 3 else a
    ms = {m: tifffile.imread(LAM / ROWS[i][f"label_{slot[m]}"]) for m in ("model_1", "model_2", "model_3")}
    P = tifffile.imread(LAM / ROWS[i][f"label_{slot['proofread']}"])
    return profile_case(a, ms, None, 5), profile_case(a, ms, P, 5)


if __name__ == "__main__":
    from joblib import Parallel, delayed
    from scipy.stats import spearmanr
    sys.path.insert(0, str(Path(__file__).parent))
    from per_lam import DEV
    j = int(sys.argv[sys.argv.index("-j") + 1]) if "-j" in sys.argv else 16
    res = Parallel(n_jobs=j, verbose=2)(delayed(_lamella_case)(i) for i in DEV)
    names = ["background", "Pt", "lamella", "cracks", "vacuum"]
    lf = report([r[0] for r in res], DEV, names); tr = report([r[1] for r in res], DEV, names)
    L = ["# Retrain advice: label-free against the truth (lamella, 132 dev images)", "",
         "Generated by `model_report.py`. Label-free: a model is 'wrong' where the other two agree and it differs.",
         "Truth: wrong where it differs from proofread. Advice = material x condition cells with lift >= 2 that hold in",
         "at least half the cases where the model errs in that material, top 3 by excess wrong pixels.", "",
         "## Advice from the truth", "", tr["text"], "", "## Advice without the truth", "", lf["text"], "",
         "## Agreement between the two", "", "| Model | Spearman of lifts over all cells | Top-3 truth cells found by label-free (top 3 / top 6) |",
         "|---|---|---|"]
    for n in ("model_1", "model_2", "model_3"):
        a = {(f["material"], f["condition"]): f for f in lf["sources"][n]["all"]}
        b = {(f["material"], f["condition"]): f for f in tr["sources"][n]["all"]}
        common = sorted(set(a) & set(b))
        rho = spearmanr([a[k]["lift"] for k in common], [b[k]["lift"] for k in common])[0] if len(common) > 3 else float("nan")
        ttop = [(f["material"], f["condition"]) for f in tr["sources"][n]["advice"]]
        l3 = [(f["material"], f["condition"]) for f in lf["sources"][n]["advice"]]
        l6 = [(f["material"], f["condition"]) for f in lf["sources"][n]["all"] if f["lift"] >= 2 and f["cases"] >= .5][:6]
        L.append(f"| {n} | {rho:+.2f} over {len(common)} cells | {sum(k in l3 for k in ttop)}/{len(ttop)} and {sum(k in l6 for k in ttop)}/{len(ttop)} |")
    (Path(__file__).parent / "results_model_report.md").write_text("\n".join(L) + "\n")
    json.dump({"label_free": {k: v["all"] for k, v in lf["sources"].items()},
               "truth": {k: v["all"] for k, v in tr["sources"].items()}},
              open(Path(__file__).resolve().parents[3] / "data/_work/conditions/model_report.json", "w"))
    print("\n".join(L))
