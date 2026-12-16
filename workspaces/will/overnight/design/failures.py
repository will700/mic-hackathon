# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "tabulate"]
# ///
"""Reserve list item 4: the 50 masks where the recommended judge is most wrong, sorted by cause. Loop masks, out-of-fold scores.
Recommended judge = `flat` with one mask, `one_check` with all other masks (spot job). 'Most wrong' = the largest gap between the
score's rank and the true quality's rank within the dataset (missed bad masks: judged good, truly bad; false alarms: the reverse).
Causes tabulated: dataset, which model made the mask, its main mistake (object-aware kinds), and the image conditions (quartile)."""
import numpy as np, pandas as pd
import compare as K

C, M, Dd = K.load("loop")
Ci = C.set_index("case")
out = []
for setting, design in (("zero", "flat"), ("many", "one_check")):
    d = Dd[(Dd.job == "spot") & (Dd.setting == setting) & (Dd.design == design)].copy()
    d["rs"] = d.groupby("dataset").score.rank(pct=True); d["rq"] = d.groupby("dataset").true_quality.rank(pct=True)
    d["gap"] = d.rs - d.rq
    d = d.merge(M[["mask_id", "recipe", "source"] + [f"err_{k}" for k in K.PIXEL_KINDS]], on="mask_id")
    d["main_mistake"] = d[[f"err_{k}" for k in K.PIXEL_KINDS]].fillna(0).idxmax(axis=1).str[4:]
    for c in ("img_noise", "img_dark_share", "img_contrast"):
        q = Ci[c].groupby(Ci.dataset).rank(pct=True)
        d[c[4:] + "_q"] = d.case.map(q).apply(lambda x: "high" if x > .75 else "low" if x < .25 else "mid")
    worst = pd.concat([d.nlargest(25, "gap").assign(kind="missed bad (judged good)"), d.nsmallest(25, "gap").assign(kind="false alarm (judged bad)")])
    worst["setting"] = setting; out.append(worst)
w = pd.concat(out)
pd.set_option("display.width", 200)
for setting, g in w.groupby("setting"):
    print(f"\n### {setting} other masks ({'flat' if setting == 'zero' else 'one agreement check'}): 50 most wrong masks\n")
    for col in ("dataset", "recipe", "main_mistake", "noise_q", "dark_share_q"):
        print(f"**by {col}:**\n"); print(pd.crosstab(g[col], g.kind).to_markdown()); print()
    print(g.sort_values("gap", key=abs, ascending=False).head(12)[["kind", "dataset", "case", "recipe", "true_quality", "rs", "rq", "main_mistake"]].round(3).to_markdown(index=False))
