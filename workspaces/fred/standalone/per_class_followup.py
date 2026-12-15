"""Follow-up on per_class.csv: do the edge and physics grades spot bad masks, or only recognise model_2?
Run:  python per_class_followup.py <shade.csv>     (seconds; needs per_class.py to have run)"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

t = pd.read_csv(Path(__file__).parent / "per_class.csv")
rng = np.random.default_rng(0)


def ci(v, s):
    g = pd.DataFrame(dict(v=np.asarray(v, float), s=np.asarray(s))).groupby("s")["v"].agg(["sum", "count"]).to_numpy()
    p = rng.integers(0, len(g), (4000, len(g)))
    lo, hi = np.percentile(g[p, 0].sum(1) / g[p, 1].sum(1), [2.5, 97.5])
    return f"{np.mean(v):.2f} ({lo:.2f} to {hi:.2f})"


for k in ["background", "Pt", "lamella", "vacuum"]:
    d = t[t.material == k]
    P = {c: d.pivot(index="image", columns="model", values=c) for c in ["dice", "edges", "physics", "self_fit"]}
    seq = d.groupby("image")["sequence"].first()
    worst = P["dice"].idxmin(axis=1)
    print(f"\n{k}: always blaming model_2 is right in {(worst == 'model_2').mean():.2f}")
    for grade in ["edges", "physics", "self_fit"]:
        if P[grade].isna().all().all():
            continue
        line = f"  {grade:9}" + f"blames model_2 in {(P[grade].idxmin(axis=1) == 'model_2').mean():.2f}; pair put in right order (0.5 = luck):"
        for a, b in [("model_1", "model_2"), ("model_2", "model_3"), ("model_1", "model_3")]:
            right = (np.sign(P["dice"][a] - P["dice"][b]) * np.sign(P[grade][a] - P[grade][b]) + 1) / 2
            line += f"  {a[-1]}v{b[-1]} {ci(right, seq)}"
        print(line)
    # Serious failures only: the worst mask is clearly worse than the best
    gap = P["dice"].max(axis=1) - P["dice"].min(axis=1)
    big = gap > 0.05
    if big.sum() > 4:
        for grade in ["edges", "physics", "self_fit"]:
            if not P[grade].isna().all().all():
                v = P[grade][big]
                tie = v.eq(v.min(axis=1), axis=0)
                hit = [tie.loc[i, worst[i]] / tie.loc[i].sum() for i in v.index]
                print(f"  gap over 0.05 ({big.sum()} images, {seq[big].nunique()} sequences, worst = {worst[big].value_counts().to_dict()}): {grade} finds it {ci(hit, seq[big])}")

c = t[t.material == "cracks"]
print("\ncracks: pixels in truth, images that have them:", c[c.truth_px > 0].groupby("image").truth_px.first().describe().round(0).to_dict(),
      "sequences:", c[c.truth_px > 0].sequence.nunique())
print("made-up cracks, pixels:", c[(c.truth_px == 0) & (c.model_px > 0)].groupby("model").model_px.median().to_dict())

shade = pd.read_csv(sys.argv[1])
col = [x for x in shade.columns if "vac" in x and "shade" in x][0]
idc = [x for x in shade.columns if "im" in x or x == "id"][0]
shade = shade.set_index(idc)[col]
v = t[t.material == "vacuum"].pivot(index="image", columns="model", values="dice")
s = shade.reindex(v.index)
print(f"\nIs vacuum worse where it is shaded? {s.notna().sum()} images. Spearman(shade, vacuum Dice):",
      {m: round(spearmanr(s[s.notna()], v[m][s.notna()]).statistic, 2) for m in v})
strong = s > 0.05
print("mean vacuum Dice, shade > 0.05:", v[strong].mean().round(4).to_dict(), f"({strong.sum()} images)\nothers:", v[~strong].mean().round(4).to_dict())
print(v.assign(shade=s).loc[[i for i in ["img_0155", "img_0097", "img_0079", "img_0159", "img_0107", "img_0162"]]].round(4))
print("worst vacuum masks:\n", v.assign(shade=s, low=v.min(axis=1)).nsmallest(8, "low").round(3))
