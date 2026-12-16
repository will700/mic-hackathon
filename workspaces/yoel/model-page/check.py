# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow", "scipy", "scikit-image"]
# ///
"""Does the page "Where your models go wrong" tell the truth? It is made without labels. This opens the corrected masks of the 132 lamella dev
images (the app never does) and compares. Writes results.md.

uv run workspaces/yoel/model-page/check.py data/_work/f-lamella       a finished run of the app on data/fibsem
"""
import collections, csv, json, pathlib, shutil, sys, tempfile
import numpy as np, tifffile
from scipy import ndimage as ndi

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "shared/app"))
from mask_inbox import correct, judging, models
from mask_inbox.results import Store

DATA, SPLIT = REPO / "data/fibsem", json.loads((REPO / "shared/splits/lamella_split.json").read_text())
DEV = set(SPLIT["dev"])
SEQ = {i: c["cluster_id"] for c in SPLIT["clusters"] for i in c["ids"]}
key, files = ({r["image_id"]: r for r in csv.DictReader(open(DATA / f))} for f in ("key.csv", "data.csv"))
rng = np.random.default_rng(0)
NAMES = ("model_1", "model_2", "model_3")


def true_mask(id):
    assert id in DEV, "never a holdout image"
    return next(tifffile.imread(DATA / files[id][f"label_{s}"]) for s in "ABCD" if key[id][s] == "proofread")


def truth(store):
    """Per image and model: the share of pixels that is wrong at full size, and the kinds of mistake on the page's small copy."""
    out = {}
    for c in store.cases.values():
        full, (f, _) = true_mask(c["id"]), c["step"]
        right, masks = judging.shrink(full[None], 1, f, "most")[0], correct.small(store, c) & 15
        for j, m in enumerate(c["masks"]):
            slot = next(s for s in "ABCD" if key[c["id"]][s] == m["source"])
            wrong = ndi.binary_opening(masks[j] != right, np.ones((3, 3)))
            n = np.bincount(right[wrong].astype(int) * 16 + masks[j][wrong], minlength=256)
            seen = store.looked[c["id"]][1][1][m["source"]]
            out[c["id"], m["source"]] = {"share": float((tifffile.imread(DATA / files[c["id"]][f"label_{slot}"]) != full).mean()),
                                         "true": {divmod(int(p), 16): int(n[p]) for p in np.flatnonzero(n)}, "page": {k: v[0] for k, v in seen.items()}}
    return out


def most(T, ids, name, what):
    n = collections.Counter()
    for i in ids:
        n.update(T[i, name][what])
    return n


def say(kind, names):
    return f"{names[kind[1]]} on {names[kind[0]]}"


def lists(T, ids, rep, lines):
    """Are the images it names really among that model's worst?"""
    lines += ["| Model | Named | Their rank in true error, of 132 | In its worst fifth (26) | Error of these against its average image | The best possible list | Five scenes by luck | The five scenes the inbox doubts most |", "|---|---|---|---|---|---|---|---|"]
    hits = 0
    for m in rep["models"]:
        e = {i: T[i, m["model"]]["share"] for i in ids}
        rank = {i: n for n, i in enumerate(sorted(ids, key=lambda i: -e[i]), 1)}
        named, avg = [x["case"] for x in m["first"]], np.mean(list(e.values()))
        times = lambda l: np.mean([e[i] for i in l]) / avg
        def scenes(order):
            out = []
            for i in order:
                if SEQ[i] not in {SEQ[x] for x in out}:
                    out.append(i)
            return out[:5]
        hits += sum(rank[i] <= 26 for i in named)
        luck = np.mean([times(scenes(rng.permutation(ids))) for _ in range(500)])
        lines.append(f"| {m['model']} | {', '.join(i[4:] for i in named)} | {', '.join(str(rank[i]) for i in named)} | {sum(rank[i] <= 26 for i in named)} of {len(named)} | {times(named):.1f} x | {times(scenes(sorted(ids, key=lambda i: -e[i]))):.1f} x | {luck:.1f} x | {times(scenes(DOUBT)):.1f} x |")
    return hits


def answers_from_truth(store, rep_before, how_many):
    """A perfect expert answers every place of the best mask, in the images the inbox puts first. In a copy of the results."""
    tmp = pathlib.Path(tempfile.mkdtemp()) / "results"
    shutil.copytree(store.path, tmp)
    s, n = Store(tmp), 0
    for id in DOUBT[:how_many]:
        c = s.cases[id]
        right, j = judging.shrink(true_mask(id)[None], 1, c["step"][0], "most")[0], c["order"][0]
        place = (correct.small(s, c)[j] >> 4) & 63
        lines = [{"kind": "answer", "case": id, "files": c["files"], "judge": c["judge"], "mask": j + 1, "place": p + 1, "says": int(np.bincount(right[place == p + 1]).argmax())} for p in range(len(c["masks"][j]["flags"]))]
        if lines:
            s.say(lines); n += len(lines)
    rep = models.report(s)
    shutil.rmtree(tmp.parent)
    return rep, n


store = Store(sys.argv[1])
rep = models.report(store)
ids = [c["id"] for c in store.cases.values()]
assert len(ids) == 132 and set(ids) == DEV
names = store.cases[ids[0]]["classes"]
doubt = lambda c: -sum(f["size"] for f in c["masks"][c["order"][0]]["flags"]) / (c["size"][0] * c["size"][1])
DOUBT = sorted(ids, key=lambda i: doubt(store.cases[i]))  # the order of the inbox: most to check first
T = truth(store)
seqs = sorted({SEQ[i] for i in ids})
by_seq = {s: [i for i in ids if SEQ[i] == s] for s in seqs}
draws = [[i for s in rng.choice(seqs, len(seqs)) for i in by_seq[s]] for _ in range(1000)]
L = ["# Is the page about the models right? Checked against the corrected masks", "", "_Made by `check.py` on the 132 lamella dev images. What it means: `README.md`._", "", "## What the page says", ""]
for m in rep["models"]:
    L.append(f"- **{m['model']}:** {m['says']} {m['more']}")

L += ["", "## The main mistake of each model", "", "\"Vacuum on Lamella\": it marks Vacuum where Lamella is right. Share of that model's wrong pixels, thin slivers along borders left out. The last two columns draw the milling sequences again, 1000 times.", "",
      "| Model | Page, biggest | Truth, biggest | Share of it on the page | In truth | Page names the truth's biggest | Truth's biggest stays the same |", "|---|---|---|---|---|---|---|"]
for n in NAMES:
    p, t = most(T, ids, n, "page"), most(T, ids, n, "true")
    top, real = p.most_common(1)[0][0], t.most_common(1)[0][0]
    L.append(f"| {n} | {say(top, names)} | {', '.join(f'{say(k, names)} {v / t.total():.0%}' for k, v in t.most_common(3))} | {p[top] / p.total():.0%} | {t[top] / t.total():.0%} | "
             f"{np.mean([most(T, d, n, 'page').most_common(1)[0][0] == real for d in draws]):.0%} | {np.mean([most(T, d, n, 'true').most_common(1)[0][0] == real for d in draws]):.0%} |")

err = lambda l, n: np.mean([T[i, n]["share"] for i in l])
worst = [m["model"] for m in rep["models"]]
true_order = sorted(NAMES, key=lambda n: -err(ids, n))
L += ["", "## Which model has the most mistakes", "", f"Page: {', '.join(worst)}. Truth: {', '.join(f'{n} ({err(ids, n):.2%} of pixels)' for n in true_order)}. In {np.mean([max(NAMES, key=lambda n: err(d, n)) == worst[0] for d in draws]):.0%} of the draws "
      f"{worst[0]} is truly the worst, in {np.mean([min(NAMES, key=lambda n: err(d, n)) == worst[-1] for d in draws]):.0%} {worst[-1]} is truly the best."]

L += ["", "## The images to correct first", ""]
hits = lists(T, ids, rep, L)
L += ["", f"{hits} of 15 are in that model's true worst fifth. By luck it would be 3."]

L += ["", "## The reason it gives for each image", "", "| Model | Image | Page | The truth's biggest there | Place of the page's reason in the truth |", "|---|---|---|---|---|"]
right = 0
for m in rep["models"]:
    for x in m["first"]:
        t, p = collections.Counter(T[x["case"], m["model"]]["true"]), collections.Counter(T[x["case"], m["model"]]["page"]).most_common(1)[0][0]
        at = [k for k, _ in t.most_common()].index(p) + 1 if p in t else "not there"
        right += at == 1
        L.append(f"| {m['model']} | {x['case'][4:]} | {say(p, names)} | {say(t.most_common(1)[0][0], names)} | {at} |")
L += ["", f"{right} of 15 name the truth's biggest mistake in that image."]

L += ["", "## \"Mostly in dark parts\"", "", "Where model_3 truly marks Vacuum on Background: the share of it in the darkest fifth of the true Background of that image. By luck 20%.", ""]
found = []
for i in ids:
    c = store.cases[i]
    real, j = judging.shrink(true_mask(i)[None], 1, c["step"][0], "most")[0], next(j for j, m in enumerate(c["masks"]) if m["source"] == "model_3")
    soft = np.asarray(models.Image.open(store.path / "cases" / f"{c['file']}.webp").convert("L").filter(models.ImageFilter.GaussianBlur(2)))
    wrong = ndi.binary_opening(real != (mine := correct.small(store, c)[j] & 15), np.ones((3, 3))) & (real == 0) & (mine == 4)
    if wrong.sum() >= judging.LEAST:
        found.append((SEQ[i], int(wrong.sum()), int((soft[wrong] <= models.ends(soft[real == 0])[0]).sum())))
per = [sum(d for s, _, d in found if s == q) / sum(n for s, n, _ in found if s == q) for q in {f[0] for f in found}]
L.append(f"{sum(f[2] for f in found) / sum(f[1] for f in found):.0%} of all pixels, {np.mean(per):.0%} if each of the {len(per)} milling sequences counts the same ({len(found)} images).")

first = [(store.cases[i]["masks"][store.cases[i]["order"][0]]["source"], min(NAMES, key=lambda n: T[i, n]["share"])) for i in ids]
fewest = [min(NAMES, key=lambda n: sum(T[i, n]["page"].values())) for i in ids]
L += ["", "## Left out: how often each model had the best mask", "",
      f"The judge puts first: {dict(collections.Counter(a for a, _ in first).most_common())}. Truly best of the three: {dict(collections.Counter(b for _, b in first).most_common())}. The same one in {sum(a == b for a, b in first)} of 132 images, and luck gives 44. "
      f"Taking the model with the fewest mistakes on this page instead: {sum(a == b for a, (_, b) in zip(fewest, first))} of 132."]

L += ["", "### Which mask to put first, with only the three model masks", "", "| Rule | Truly best of the three first | Truly worst first | Wrong pixels in the mask put first |", "|---|---|---|---|"]
for rule, pick in (("The judge", [a for a, _ in first]), ("The one that differs least from the other two", fewest), ("Always model_1", ["model_1"] * 132)):
    L.append(f"| {rule} | {sum(p == min(NAMES, key=lambda n: T[i, n]['share']) for i, p in zip(ids, pick))} of 132 | {sum(p == max(NAMES, key=lambda n: T[i, n]['share']) for i, p in zip(ids, pick))} | {np.mean([T[i, p]['share'] for i, p in zip(ids, pick)]):.2%} |")
gap = {i: T[i, a]["share"] - T[i, b]["share"] for i, (a, _), b in zip(ids, first, fewest)}
low, high = np.percentile([np.mean([gap[i] for i in d]) for d in draws], (2.5, 97.5))
L += ["", f"By luck: 44, 44 and {np.mean([T[k]['share'] for k in T]):.2%}. The judge against the second rule, milling sequences drawn again: {np.mean(list(gap.values())):+.2%} wrong pixels ({low:+.2%} to {high:+.2%})."]

shares = {n: (sum(sum(T[i, n]["page"].values()) for i in ids), sum(sum(T[i, n]["true"].values()) for i in ids)) for n in NAMES}
L += ["", "## What comparing cannot see", "", "Pixels the page finds wrong against pixels that are wrong: " + ", ".join(f"{n} {a / b:.0%}" for n, (a, b) in shares.items()) + ". Some of what it finds is not really wrong, so it sees less than this."]

L += ["", "## With answers", "", "A perfect expert answers every place of the best mask, in the images the inbox puts first.", "", "| Images answered | Places | Main mistake named as before | Listed images in the true worst fifth |", "|---|---|---|---|"]
for n in (10, 30, 60):
    r, places = answers_from_truth(store, rep, n)
    same = sum(a["says"].replace("you", "the others") == next(b for b in rep["models"] if b["model"] == a["model"])["says"] for a in r["models"])
    L.append(f"| {n} | {places} | {same} of 3 | {lists(T, ids, r, [])} of 15 |")
(pathlib.Path(__file__).parent / "results.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
