"""List every dev image where the judge does not put the proofread lamella mask first, and measure how its pick differs.

Run:  python failures.py      (about a minute; needs seeds_scores.npz from seeds.py and split.csv from prepare.py)

Judge = version 5 as it is (image fit, seed 0, half resolution). Differences are counted at full resolution, pick against proofread.
  deep        wrong pixels over 5 px from any proofread border
  zone        for pixels involving the lamella: top = top tenth of the proofread lamella's height or above it, bottom = the same below, else middle/sides
  lost by     the judge's score is image fit minus border length. Which part preferred the pick over the proofread mask?
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "standalone"))
from per_class import NAMES, SEQ, key, read, rows

Z = np.load(HERE / "seeds_scores.npz")
IDS, MADE, BITS = Z["ids"], Z["made"], Z["bits"]
SCORE = Z["fit"] - Z["border"][:, None]
PICK = SCORE[:, 0].argmax(1)


def mask(i, who):
    return read(rows[i]["label_" + next(s for s in "ABCD" if key[i][s] == who)]).astype(int)


def one(n):
    i = str(IDS[n])
    who = MADE[n, PICK[n]]
    t, p = mask(i, "proofread"), mask(i, who)
    edge = np.zeros(t.shape, bool)
    edge[1:] |= t[1:] != t[:-1]
    edge[:-1] |= t[1:] != t[:-1]
    edge[:, 1:] |= t[:, 1:] != t[:, :-1]
    edge[:, :-1] |= t[:, 1:] != t[:, :-1]
    deep = ndi.distance_transform_edt(~edge) > 5
    w = t != p
    ys = np.flatnonzero((t == 2).sum(1) > 20)
    lo, hi = ys[0] + .1 * np.ptp(ys), ys[-1] - .1 * np.ptp(ys)
    lam = w & ((t == 2) | (p == 2))
    y = np.arange(len(t))[:, None]
    q = int(np.flatnonzero(MADE[n] == "proofread")[0])
    r = dict(image=i, sequence=SEQ[i], bits=int(BITS[n]), pick=who, wrong=int(w.sum()), deep=int((w & deep).sum()), lam=int(lam.sum()),
             lam_top=int((lam & (y < lo)).sum()), lam_bottom=int((lam & (y > hi)).sum()),
             fit_gap=Z["fit"][n, 0, PICK[n]] - Z["fit"][n, 0, q], border_gap=Z["border"][n, q] - Z["border"][n, PICK[n]],
             proofread_place=int((SCORE[n, 0] > SCORE[n, 0, q]).sum()) + 1, seeds_wrong=int((MADE[n][SCORE[n, :20].argmax(1)] != "proofread").sum()), rule_drops_pick=bool(Z["bad"][n, PICK[n]]))
    for a in range(5):
        for b in range(5):
            if a != b:
                r[f"{NAMES[a]}>{NAMES[b]}"] = int((w & (t == a) & (p == b)).sum())
    return r


if __name__ == "__main__":
    miss = np.flatnonzero(MADE[np.arange(len(IDS)), PICK] != "proofread")
    with ProcessPoolExecutor(3) as pool:
        t = pd.DataFrame(pool.map(one, miss.tolist()))
    half = pd.read_csv(HERE / "split.csv").set_index("sequence").half
    t[t.sequence.map(half) == "look"].to_csv(HERE / "failures.csv", index=False, float_format="%.1f")      # the check half stays hidden
    pairs = [c for c in t if ">" in c]
    seq = pd.Series(SEQ).loc[IDS]
    size, bits = seq.value_counts(), pd.Series(BITS, seq.values).groupby(level=0).first()
    print(f"{len(t)} of {len(IDS)} images wrong; wrong at every seed {(t.seeds_wrong == 20).sum()}; right at seed 0 but wrong at some other seed: {sum((MADE[n][SCORE[n, :20].argmax(1)] != 'proofread').any() for n in range(len(IDS)) if n not in miss)}")
    print(t.groupby("bits").agg(failed=("image", "size"), sequences=("sequence", "nunique")).to_string(), "of", pd.Series(BITS).value_counts().to_dict())
    g = t.groupby("sequence").agg(failed=("image", "size"), bits=("bits", "first"), wrong=("wrong", "median"), deep=("deep", "median"), picks=("pick", lambda v: v.value_counts().to_dict()),
                                  fit_gap=("fit_gap", "median"), border_gap=("border_gap", "median"), place=("proofread_place", "median"), drops=("rule_drops_pick", "sum"))
    g.insert(1, "of", size[g.index])
    g["main"] = [", ".join(f"{k} {v / t[t.sequence == s].wrong.sum():.0%}" for k, v in t[t.sequence == s][pairs].sum().nlargest(3).items()) for s in g.index]
    g["top/bot/mid"] = [" ".join(f"{v:.0%}" for v in (x.lam_top.sum() / x.lam.sum(), x.lam_bottom.sum() / x.lam.sum(), 1 - (x.lam_top + x.lam_bottom).sum() / x.lam.sum())) for x in (t[t.sequence == s] for s in g.index)]
    pd.set_option("display.width", 320, "display.max_colwidth", 120)
    print(g.sort_values(["bits", "failed"], ascending=False).round(0).to_string())
    always = g[g.failed == g.of]
    print(f"always wrong: {len(always)} sequences ({always.failed.sum()} images): {list(always.index)}")
    for name, x in (("all", t), ("8-bit", t[t.bits == 8]), ("16-bit", t[t.bits == 16])):
        tot = x.wrong.sum()
        big = x[pairs].idxmax(axis=1).value_counts().to_dict()
        print(f"\n{name}: median {x.wrong.median():.0f} px wrong ({x.wrong.median() / 1572864:.2%}), over 1%: {(x.wrong > 15728).sum()}; deep share {x.deep.sum() / tot:.0%} pooled, median image {(x.deep / x.wrong).median():.0%}")
        print("  pairs pooled", (x[pairs].sum() / tot).nlargest(6).round(2).to_dict()); print("  biggest pair per image", big)
        inv = {k: round(sum(x[c].sum() for c in pairs if k in c.split(">")) / tot, 2) for k in NAMES.values()}
        print("  involves", inv, "| lamella zone pooled top/bottom/middle", [round(v, 2) for v in (x.lam_top.sum() / x.lam.sum(), x.lam_bottom.sum() / x.lam.sum(), 1 - (x.lam_top + x.lam_bottom).sum() / x.lam.sum())])
        print("  median image top share", round((x.lam_top / x.lam).median(), 2), "| picks", x.pick.value_counts().to_dict(), "| proofread second", (x.proofread_place == 2).sum())
        print(f"  fit preferred the pick in {(x.fit_gap > 0).sum()}, border length preferred it in {(x.border_gap > 0).sum()}; lost only on fit {((x.fit_gap > 0) & (x.border_gap <= 0)).sum()}, only on border {((x.fit_gap <= 0) & (x.border_gap > 0)).sum()}, both {((x.fit_gap > 0) & (x.border_gap > 0)).sum()}")
        print(f"  one-piece rule drops the pick in {x.rule_drops_pick.sum()}")
