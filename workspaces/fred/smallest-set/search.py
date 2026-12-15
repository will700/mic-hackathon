"""Smallest set: which 1 to 3 checks together best pick the proofread lamella mask?

Run:  python search.py        (about a minute; needs numpy, pandas, scipy, matplotlib)
      python search.py --z    (the same, but adds z-scores instead of ranks; prints only, saves nothing)

Each lamella image has 4 masks: one corrected by a person ("proofread") and three made by models.
Will scored every mask with 38 checks (workspaces/will/sweep-lamella/scores.json). Guessing picks the
proofread mask 25% of the time. We want the fewest checks that do clearly better than that.

Only the 132 "dev" images are used. The 37 holdout images are never read.
Builds on Yoel's first search: docs/notes/2026-12-15-lamella-signal-sweep.md, "Checks before the overnight run".
"""
import csv
import itertools
import json
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                       # save the figure, don't open a window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
N_RESHUFFLES = 100                          # how many other ways of making the 5 groups we try
rng = np.random.default_rng(0)


# ---------- 1. Load the scores and line them up with the answers ----------
def data_folder():
    """data/ is not in git. In a worktree it lives in the main checkout, so look there too."""
    if (ROOT / "data/fibsem/key.csv").exists():
        return ROOT / "data/fibsem"
    git = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    return Path(git).parent / "data/fibsem"


def shuffled_order(image_id):
    """Will shuffled the 4 masks of each image. This repeats his shuffle (_perm in sweep-lamella/harness.py)."""
    return np.random.default_rng(int(image_id[4:]) * 7919 + 13).permutation(4)


saved = json.load(open(ROOT / "workspaces/will/sweep-lamella/scores.json"))
will = json.load(open(ROOT / "workspaces/will/sweep-lamella/results.json"))
split = json.load(open(ROOT / "shared/splits/lamella_split.json"))
IMAGES = sorted(split["dev"])
CHECKS = list(saved)
key = {r["image_id"]: r for r in csv.DictReader(open(data_folder() / "key.csv")) if r["image_id"] in set(IMAGES)}

# who[i, m] = who made mask m of image i; truth[i, m] = 1 for the proofread one
who = np.array([np.array([key[i][slot] for slot in "ABCD"])[shuffled_order(i)] for i in IMAGES])
truth = (who == "proofread").astype(float)
# raw[c, i, m] = score of check c, image i, mask m. Higher is meant to be better for every check
raw = np.array([[saved[c][i] for i in IMAGES] for c in CHECKS], float)

# Images from one milling sequence look almost the same, so they must stay together when we test fairly
fold = np.array([next(int(f[-1]) for f, ids in split["dev_folds"].items() if i in ids) for i in IMAGES])
sequence = np.array([next(c["cluster_id"] for c in split["clusters"] if i in c["ids"]) for i in IMAGES])
SEQS = np.unique(sequence)
per_seq = np.array([1 / (sequence == s).sum() for s in sequence])    # makes every sequence count once

# ---------- 2. Turn scores into ranks within each image: 1 = worst mask, 4 = best ----------
# Ranks remove the huge outliers in the image-fit scores. Tied masks share the average rank.
ranks = rankdata(raw, axis=2)

# What we add up when checks are combined. Ranks forget HOW MUCH better a mask is; z-scores keep that.
# Will and Yoel used z-scores, so --z lets us see whether the choice matters.
USE_Z = "--z" in sys.argv
spread = raw.std(2, keepdims=True)
z = np.divide(raw - raw.mean(2, keepdims=True), spread, out=np.zeros_like(raw), where=spread > 0)
parts = z if USE_Z else ranks


def hits(score):
    """Did the top mask turn out to be the proofread one? If k masks tie for top, a correct one earns 1/k."""
    top = np.isclose(score, score.max(-1, keepdims=True))
    return (top * truth).sum(-1) / top.sum(-1)


def wilson(p, n=len(IMAGES)):
    """95% interval for a share, treating the images as independent (they aren't quite, so it is optimistic)."""
    z = 1.96
    mid, half = (p + z * z / (2 * n)) / (1 + z * z / n), z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return mid - half, mid + half


# Redraw whole sequences 4,000 times. This gives wider, more honest intervals than counting images
draws = rng.multinomial(len(SEQS), np.ones(len(SEQS)) / len(SEQS), size=4000)
in_seq = np.array([sequence == s for s in SEQS], float)


def seq_interval(values):
    """95% interval for the mean of `values` (one per image), redrawing whole milling sequences."""
    means = (draws @ (in_seq @ values)) / (draws @ in_seq.sum(1))
    return np.percentile(means, [2.5, 97.5])


single = np.array([hits(ranks[c]).mean() for c in range(len(CHECKS))])
print("=" * 100, "\n1. SANITY CHECK: our hit rate against the one Will saved (he breaks ties at random, we share them)")
gap = single - np.array([will[c]["top1"] for c in CHECKS])
for c in ["energy_l1", "fit_intensity3", "neg_vacuum_area", "boundary_smooth", "neg_specks", "agree_pixels"]:
    print(f"   {c:18s} ours {single[CHECKS.index(c)]:.1%}   Will {will[c]['top1']:.1%}")
tied = np.array([(np.isclose(r, r.max(-1, keepdims=True)).sum(-1) > 1).any() for r in ranks])
print(f"   biggest gap: {np.abs(gap[~tied]).max():.1%} for checks with no ties, {np.abs(gap[tied]).max():.1%} for checks with ties")

print("\n   Two example images (raw scores)")
show = ["energy_l1", "fit_intensity3", "neg_vacuum_area", "boundary_smooth", "neg_specks", "agree_pixels"]
for i in (0, 1):
    t = pd.DataFrame({c: raw[CHECKS.index(c), i] for c in show}, index=[f"mask {m + 1}" for m in range(4)])
    t["made by"] = [w + (" <--" if w == "proofread" else "") for w in who[i]]
    print(f"\n   {IMAGES[i]}\n{t.to_string(float_format=lambda v: f'{v:.5g}')}")


# ---------- 3. Which checks are near copies of each other? (this step never looks at the answers) ----------
PILLAR = {}
for c in CHECKS:
    fam = will[c]["family"]
    PILLAR[c] = ("disagreement" if fam == "agreement" else "physics" if fam in ("tidiness", "layout") else "image fit")

centred = ranks - 2.5
norm = np.sqrt((centred ** 2).sum((1, 2)))
rho = np.einsum("aim,bim->ab", centred, centred) / np.outer(norm, norm)
tops = np.isclose(ranks, ranks.max(-1, keepdims=True))
share = tops / tops.sum(-1, keepdims=True)
same_pick = np.einsum("aim,bim->ab", share, share) / len(IMAGES)     # how often two checks choose the same mask
copies = (np.abs(rho) > 0.9) | (same_pick > 0.9)

groups, left = [], set(range(len(CHECKS)))
while left:                                  # gather everything linked to a check, directly or through another one
    group, todo = set(), [min(left)]
    while todo:
        c = todo.pop()
        if c not in group:
            group.add(c)
            todo += [d for d in left if copies[c, d]]
    left -= group
    groups.append(sorted(group, key=lambda c: -single[c]))
groups.sort(key=lambda g: -single[g[0]])
pruned = [g[0] for g in groups]
print("\n" + "=" * 100, f"\n3. NEAR COPIES: {len(CHECKS)} checks fall into {len(groups)} groups. The first name is kept")
for g in groups:
    links = [f"{CHECKS[a]}~{CHECKS[b]} rho {rho[a, b]:+.2f}, same pick {same_pick[a, b]:.0%}"
             for a, b in itertools.combinations(g, 2) if copies[a, b]]
    print(f"   [{PILLAR[CHECKS[g[0]]]}] " + ", ".join(CHECKS[c] for c in g) + ("   (" + "; ".join(links[:4]) + ")" if links else ""))

# ---------- 4. Each kept check on its own ----------
rows = []
for c in pruned:
    h = hits(ranks[c])
    lo, hi = wilson(h.mean())
    slo, shi = seq_interval(h)
    rows.append(dict(check=CHECKS[c], pillar=PILLAR[CHECKS[c]], hit=h.mean(), low=lo, high=hi, low_by_sequence=slo,
                     high_by_sequence=shi, hit_each_sequence_once=np.average(h, weights=per_seq)))
singles = pd.DataFrame(rows)
if not USE_Z:
    singles.to_csv(HERE / "singles.csv", index=False, float_format="%.4f")
print("\n" + "=" * 100, "\n4. SINGLES (chance 25%)")
print(singles.to_string(index=False, float_format=lambda v: f"{v:.1%}"))

# ---------- 5. Sets of 1 to 3 checks ----------
# A set's score for a mask is the sum of its ranks, so every check gets an equal say. Work all sets out once
ALL_SETS = [s for k in (1, 2, 3) for s in itertools.combinations(range(len(CHECKS)), k)]
SET_HITS = np.array([hits(parts[list(s)].sum(0)) for s in ALL_SETS])
WHERE = {s: n for n, s in enumerate(ALL_SETS)}
BASE = hits(ranks[CHECKS.index("energy_l1")])


def fair_test(groups_of_images, pool=None, sizes=(1, 2, 3), weight=None, drop_last=False):
    """Choose the best set on 4 groups of images, then score it on the 5th. Repeat so every image is tested once.

    The check kept from each group of near copies is also chosen on the 4 groups only, so nothing leaks.
    pool = the groups of near copies allowed in. Returns one hit per image and the set chosen each time."""
    pool = groups if pool is None else pool
    weight = np.ones(len(IMAGES)) if weight is None else weight
    out, chosen = np.zeros(len(IMAGES)), []
    for f in np.unique(groups_of_images):
        train, test = groups_of_images != f, groups_of_images == f
        w = weight[train] / weight[train].sum()
        one = SET_HITS[:len(CHECKS)][:, train] @ w
        keep = sorted(max(g, key=lambda c: one[c]) for g in pool)
        sets = np.array([WHERE[s] for k in sizes for s in itertools.combinations(keep, k)])
        train_hit = SET_HITS[np.ix_(sets, train)] @ w
        best = sets[int(np.argmax(np.round(train_hit, 9)))]          # ties go to the smaller set, listed first
        out[test] = SET_HITS[best, test]
        chosen.append(("+".join(CHECKS[c] for c in ALL_SETS[best]), float(train_hit.max()), float(out[test].mean())))
    return out, chosen


def random_groups():
    """Another way of making 5 similar-sized groups that never splits a milling sequence."""
    g, size = {}, np.zeros(5)
    for s in sorted(rng.permutation(SEQS), key=lambda s: -(sequence == s).sum()):
        f = int(np.argmin(size + rng.uniform(0, 4, 5)))
        g[s] = f
        size[f] += (sequence == s).sum()
    return np.array([g[s] for s in sequence])


RESHUFFLES = [random_groups() for _ in range(N_RESHUFFLES)]
table = []


def report(name, h, chosen=None, other=None):
    """Print one result, with its difference from always using energy_l1, and remember it for the CSV."""
    lo, hi = seq_interval(h)
    dlo, dhi = seq_interval(h - BASE)
    row = dict(method=name, hit=h.mean(), low=lo, high=hi, each_sequence_once=np.average(h, weights=per_seq),
               vs_energy_l1=h.mean() - BASE.mean(), diff_low=dlo, diff_high=dhi)
    line = (f"   {name:52s} {h.mean():.1%} [{lo:.0%} to {hi:.0%}]  each sequence once {row['each_sequence_once']:.1%}"
            f"  vs energy_l1 {h.mean() - BASE.mean():+.1%} [{dlo:+.0%} to {dhi:+.0%}]")
    if other is not None:
        row.update(other_groupings_mean=np.mean(other), other_low=np.percentile(other, 5), other_high=np.percentile(other, 95))
        line += f"  other groupings {np.mean(other):.1%} ({np.percentile(other, 5):.0%} to {np.percentile(other, 95):.0%})"
    print(line)
    if chosen:
        row["sets_chosen"] = " | ".join(c for c, _, _ in chosen)
        print("        chosen: " + " | ".join(f"{c} (train {a:.0%}, test {b:.0%})" for c, a, b in chosen))
    table.append(row)
    return h


def run(name, **options):
    h, chosen = fair_test(fold, **options)
    other = [fair_test(g, **options)[0].mean() for g in RESHUFFLES]
    return report(name, h, chosen, other), np.array(other)


print("\n" + "=" * 100, "\n5. SETS OF 1 TO 3, TESTED FAIRLY (the set is chosen on 4 groups and scored on the 5th)")
report("always energy_l1 (no choosing)", BASE)
full, full_other = run("sets of 1 to 3")
run("sets of 1 to 3, choosing by sequence", weight=per_seq)
run("singles only", sizes=(1,))
run("sets of 1 or 2", sizes=(1, 2))
run("exactly 2", sizes=(2,))
run("exactly 3", sizes=(3,))
run("sets of 1 to 3 from all 38 (no pruning)", pool=[[c] for c in range(len(CHECKS))])

allowed = set(pruned)
kept_sets = [n for n, s in enumerate(ALL_SETS) if set(s) <= allowed]
best = sorted(kept_sets, key=lambda n: -SET_HITS[n].mean())
print(f"\n   For contrast, the best of {len(kept_sets)} sets WITHOUT a fair test (these numbers flatter themselves):")
for n in best[:5]:
    print(f"        {'+'.join(CHECKS[c] for c in ALL_SETS[n]):60s} {SET_HITS[n].mean():.1%}")
not_fair = pd.DataFrame([dict(set="+".join(CHECKS[c] for c in ALL_SETS[n]), size=len(ALL_SETS[n]), hit_not_fairly_tested=SET_HITS[n].mean(),
                              each_sequence_once=np.average(SET_HITS[n], weights=per_seq)) for n in best])

# ---------- 6. Variants ----------
print("\n" + "=" * 100, "\n6a. WITHOUT neg_vacuum_area (it was first noticed by looking at the answers)")
vac = CHECKS.index("neg_vacuum_area")
no_vac = [[c for c in g if c != vac] for g in groups if g != [vac]]
run("sets of 1 to 3, no neg_vacuum_area", pool=no_vac)
run("sets of 1 to 3, no neg_vacuum_area, by sequence", pool=no_vac, weight=per_seq)

print("\n6b. DISAGREEMENT: add it to the sum, or use it only to rule a mask out? (fixed rules, nothing is chosen)")
R = {c: parts[CHECKS.index(c)] for c in CHECKS}
odd_one_out = ranks[CHECKS.index("agree_pixels")] <= 1.0      # the mask that agrees least with the other three
print(f"   the ruled-out mask is the proofread one in {(odd_one_out * truth).sum():.0f} of {len(IMAGES)} images")
for label, s in {"energy_l1": R["energy_l1"], "energy_l1 + boundary_smooth": R["energy_l1"] + R["boundary_smooth"],
                 "energy_l5 + boundary_smooth (Will's pair)": R["energy_l5"] + R["boundary_smooth"],
                 "boundary_smooth": R["boundary_smooth"]}.items():
    report(f"{label}", hits(s))
    report(f"{label}, agreement added", hits(s + R["agree_pixels"]))
    report(f"{label}, odd one out removed first", hits(np.where(odd_one_out, -99, s)))

# ---------- 7. Take away one pillar at a time ----------
print("\n" + "=" * 100, "\n7. ONE PILLAR REMOVED (same fair test, sets of 1 to 3)")
NAMES = ["image fit", "physics", "disagreement"]
of = lambda g: PILLAR[CHECKS[g[0]]]
mixed = [g for g in groups if len({PILLAR[CHECKS[c]] for c in g}) > 1]
print("   groups that mix pillars:", [[CHECKS[c] for c in g] for g in mixed] or "none")
ablation = {}
for p in NAMES:
    h, other = run(f"without {p}", pool=[g for g in groups if of(g) != p])
    ablation[p] = (h, other)
for p in NAMES:
    run(f"only {p}", pool=[g for g in groups if of(g) == p])
print("\n   cost of removing each pillar (full search minus search without it)")
for p, (h, other) in ablation.items():
    lo, hi = seq_interval(full - h)
    print(f"   {p:14s} {(full - h).mean():+.1%} [{lo:+.0%} to {hi:+.0%}]; over the other groupings {np.mean(full_other - other):+.1%}"
          f" ({np.percentile(full_other - other, 5):+.0%} to {np.percentile(full_other - other, 95):+.0%})")

# ---------- 8. Checks that look for edges in the picture ----------
print("\n" + "=" * 100, "\n8. EDGE CHECKS")
for c in [c for c in CHECKS if "edge" in c]:
    r = ranks[CHECKS.index(c)]
    lo, hi = seq_interval(hits(r))
    print(f"   {c:26s} {hits(r).mean():.1%} [{lo:.0%} to {hi:.0%}]; proofread comes last in {hits(-r).mean():.1%} (the flipped check)")

# ---------- 9. Filter, then pick (Fred's idea) ----------
# Step 1: one physics or disagreement check throws out the worst 1 (or 2) masks.
# Step 2: energy_l1 (image fit) picks the best of the masks that are left.
print("\n" + "=" * 100, "\n9. FILTER THEN PICK")
FILTERS = [g[0] for g in groups if of(g) != "image fit"]


def thrown_out(check, worst):
    """True for the masks this check throws out. If masks tie across the cut-off, none of the tied ones goes."""
    return rankdata(raw[check], axis=1, method="max") <= worst


def filter_then_pick(check, worst):
    return hits(np.where(thrown_out(check, worst), -99, ranks[CHECKS.index("energy_l1")]))


rows9 = []
for worst in (1, 2):
    H = np.array([filter_then_pick(c, worst) for c in FILTERS])
    print(f"\n   Throw out the worst {worst}. Each filter on all 132 images")
    for c, h in sorted(zip(FILTERS, H), key=lambda ch: -ch[1].mean()):
        out = thrown_out(c, worst)
        lo, hi = seq_interval(h - BASE)
        row = dict(test=f"worst {worst}: {CHECKS[c]}", hit=h.mean(), vs_energy_l1=(h - BASE).mean(), diff_low=lo, diff_high=hi,
                   images_fixed=int((h > BASE).sum()), images_broken=int((h < BASE).sum()),
                   proofread_thrown_out=(out * truth).sum() / len(IMAGES), masks_thrown_out_per_image=out.sum(1).mean(),
                   proofread_lost_by_luck=out.sum(1).mean() / 4)    # a filter that threw out as many masks at random
        rows9.append(row)
        print(f"      {CHECKS[c]:20s} {h.mean():.1%}  vs energy_l1 {row['vs_energy_l1']:+.1%} [{lo:+.0%} to {hi:+.0%}]  fixed {row['images_fixed']:2d}, broken"
              f" {row['images_broken']:2d}  proofread lost {row['proofread_thrown_out']:.0%}, by luck {row['proofread_lost_by_luck']:.0%}  (throws out {row['masks_thrown_out_per_image']:.2f} per image)")

    def fair_filter(g, options):
        """Choose the filter on 4 groups, score it on the 5th."""
        h, names, lost = np.zeros(len(IMAGES)), [], np.zeros(len(IMAGES))
        for f in np.unique(g):
            n = int(np.argmax(np.round(options[:, g != f].mean(1), 9)))
            h[g == f] = options[n, g == f]
            names.append("no filter" if n == len(FILTERS) else CHECKS[FILTERS[n]])
            if n < len(FILTERS):
                lost[g == f] = (thrown_out(FILTERS[n], worst) * truth).sum(1)[g == f]
        return h, names, lost

    for label, options in (("must filter", H), ("may also choose no filter", np.vstack([H, BASE]))):
        h, names, lost = fair_filter(fold, options)
        other = [fair_filter(g, options)[0].mean() for g in RESHUFFLES]
        lo, hi = seq_interval(h - BASE)
        rows9.append(dict(test=f"worst {worst}: FAIR TEST, {label}", hit=h.mean(), vs_energy_l1=(h - BASE).mean(), diff_low=lo, diff_high=hi,
                          images_fixed=int((h > BASE).sum()), images_broken=int((h < BASE).sum()), proofread_thrown_out=lost.mean(),
                          other_groupings_mean=np.mean(other), other_low=np.percentile(other, 5), other_high=np.percentile(other, 95),
                          filter_chosen=" | ".join(names)))
        print(f"   FAIR TEST ({label}): {h.mean():.1%}  vs energy_l1 {(h - BASE).mean():+.1%} [{lo:+.0%} to {hi:+.0%}]  proofread lost {lost.mean():.0%}"
              f"  other groupings {np.mean(other):.1%} ({np.percentile(other, 5):.0%} to {np.percentile(other, 95):.0%})\n        chosen: {' | '.join(names)}"
              f"\n        hit rate per group: {' '.join(f'{h[fold == f].mean():.0%}' for f in range(5))}   energy_l1: {' '.join(f'{BASE[fold == f].mean():.0%}' for f in range(5))}")

if USE_Z:
    sys.exit("\n--z run: nothing saved")
not_fair.to_csv(HERE / "all_sets_not_fairly_tested.csv", index=False, float_format="%.4f")
pd.DataFrame(rows9).to_csv(HERE / "filter_then_pick.csv", index=False, float_format="%.4f")
pd.DataFrame(table).to_csv(HERE / "results.csv", index=False, float_format="%.4f")

# ---------- Figure ----------
COLOUR = {"image fit": "tab:blue", "physics": "tab:orange", "disagreement": "tab:green"}
fig, (left_ax, right_ax) = plt.subplots(1, 2, figsize=(15, 6.5))
s = singles.sort_values("hit")
left_ax.barh(s["check"], s["hit"], color=[COLOUR[p] for p in s["pillar"]],
             xerr=[s["hit"] - s["low_by_sequence"].clip(upper=s["hit"]), s["high_by_sequence"].clip(lower=s["hit"]) - s["hit"]],
             ecolor="grey")
for p, colour in COLOUR.items():
    left_ax.barh([s["check"].iloc[0]], [0], color=colour, label=p)
left_ax.set_title("One check at a time")
wanted = ["always energy_l1 (no choosing)", "singles only", "sets of 1 or 2", "sets of 1 to 3", "sets of 1 to 3, choosing by sequence",
          "sets of 1 to 3, no neg_vacuum_area", "without image fit", "without physics", "without disagreement"]
by_name = {r["method"]: r for r in table}
t = pd.DataFrame([by_name[w] for w in wanted])[::-1]
right_ax.barh(t["method"], t["hit"], color="tab:purple",
              xerr=[t["hit"] - t["low"], t["high"] - t["hit"]], ecolor="grey")
has = t["other_groupings_mean"].notna()
right_ax.plot(t.loc[has, "other_groupings_mean"], t.loc[has, "method"], "kD", label=f"average over {N_RESHUFFLES} other groupings")
right_ax.set_title("Sets, tested on images they were not chosen on")
for ax in (left_ax, right_ax):
    ax.axvline(0.25, color="red", linestyle="--", label="chance")
    ax.set(xlim=(0, 0.9), xlabel="how often it picks the proofread mask")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncols=4)   # below the plot, so it hides nothing
fig.suptitle("Finding the proofread lamella mask: 132 dev images, bars show 95% intervals by milling sequence")
fig.tight_layout()
fig.savefig(HERE / "summary.png", dpi=150)
print("\nSaved singles.csv, results.csv, filter_then_pick.csv, all_sets_not_fairly_tested.csv and summary.png")
