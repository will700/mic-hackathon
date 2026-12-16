# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas"]
# ///
"""Tables from the files of measure.py: uv run workspaces/yoel/one-mask/report.py      (markdown, for README.md)
Every mask counts once for each image, and each milling sequence (lamella) or volume counts the same. Intervals: 95%, by drawing sequences or volumes again."""
import json, pathlib
import numpy as np, pandas as pd
R = pathlib.Path(__file__).resolve().parents[3]; C = R / "data/_work/one-mask/csv"
seq = {i: c["cluster_id"] for c in json.loads((R / "shared/splits/lamella_split.json").read_text())["clusters"] for i in c["ids"]}
REAL = .5  # a place is a real mistake when at least half of its pixels are wrong
def load(f):
    d = pd.read_csv(f); d["unit"] = d.image.map(seq).fillna(d.image); p = d[[f"place{k}" for k in (1, 2, 3)]]
    d["first3"] = (p >= REAL).sum(axis=1) / p.notna().sum(axis=1).clip(lower=1); d["any3"] = (p >= REAL).any(axis=1); d["touch3"] = (p >= .1).sum(axis=1) / p.notna().sum(axis=1).clip(lower=1); d["empty"] = d.places == 0
    d["lift"] = d.right_red / d.wrong  # how much better than pointing anywhere
    return d
def cell(d, k, pct=True):
    u = d.groupby("unit")[k].mean().dropna(); rng = np.random.default_rng(0); b = [u.sample(len(u), replace=True, random_state=rng).mean() for _ in range(1000)]
    s = 100 if pct else 1; f = "{:.1f}" if s * u.mean() < 10 else "{:.0f}"
    return f.format(s * u.mean()) + ("%" if pct else "") + (f" ({f.format(s * np.quantile(b, .025))} to {f.format(s * np.quantile(b, .975))})" if len(u) > 5 else "")
print("| Object, files, judge | Masks | Red, of the image | Red, of what the mask marks | Wrong, of the image | Really wrong, of the red | Red, of what is wrong | Real mistakes among the first 3 places | Masks with one among them | Places |\n|" + "---|" * 10)
for f in sorted(C.glob("*.csv")):
    d = load(f)
    print(f"| {f.stem} | {len(d)} | {cell(d, 'red')} | {cell(d, 'red_of_thing')} | {cell(d, 'wrong')} | {cell(d, 'right_red')} | {cell(d, 'found')} | {cell(d, 'first3')} | {cell(d, 'any3')} | {cell(d, 'places', False)} |")
print("\nBy how much of the thing is red: masks, really wrong of the red, real mistakes among the first 3\n")
for f in sorted(C.glob("*.csv")):
    d = load(f); d["band"] = pd.cut(d.red_of_thing, [-1, .02, .05, .1, .2, .3, .5, 1.01], labels=["to 2%", "2 to 5", "5 to 10", "10 to 20", "20 to 30", "30 to 50", "over 50"])
    print(f.stem, "; ".join(f"{b}: {len(g)}, {100 * g.right_red.mean():.0f}%, {100 * g.first3.mean():.0f}%" for b, g in d.groupby("band", observed=True)))
