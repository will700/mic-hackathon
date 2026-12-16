"""Builds web/, the failure viewer as a web page. Run again after adding a version or scores:  python build_web.py

Holds ONLY the look half of split.csv. The last step stops the build if any hidden or locked image or sequence is in the folder.
  images/<id>.jpg   grey picture, 1152 x 768, brightness stretched
  masks/<id>.png    four masks stacked top to bottom (proofread, model_1, model_2, model_3), each 1536 x 1024, grey value = class x 50
  data.json         versions, measures, one record per image, help text
  index.html        the page (copied from web_page.html)

Two splits, do not mix them up (SPLIT below is the text in the page's Help, README.md has the table):
  the team's (Yoel, 15 Dec)  132 dev images against 37 locked ones, shared/splits/lamella_split.json
  Fred's (16 Dec)            the 132 dev images by sequence: look half 65 images, 21 sequences; check half 67 images, 21 sequences, split.csv
Every score on the page is for the look half, so it is not comparable with team numbers on all 132 dev images or the 37 locked ones.
"""
import json
import re
import shutil

import numpy as np
from PIL import Image

import viewer as v

OUT, SCALE = v.HERE / "web", 50
PICTURE = (1152, 768)                    # at 768 wide the thin border mistakes are hard to see
look = [i for n, i in enumerate(v.DEV) if v.IS_LOOK[n]]
split_file = json.loads((v.ROOT / "shared/splits/lamella_split.json").read_text(encoding="utf-8"))

SPLIT = (
    "There are two splits. The team's split (made by Yoel, agreed on 15 December) keeps 132 dev images to work on and 37 locked images for a final check. "
    "Fred's split (16 December) divides only the 132 dev images, by whole sequence so lookalike pictures stay together: the look half has 65 images from 21 "
    "sequences, and the check half has 67 images from 21 sequences. Fewer images mean more uncertainty, so scores here can differ from the team's by chance "
    "alone. The halves were drawn to have the same number of version 5 failures, so version 5 scoring alike on both proves nothing. The check half is only "
    "a clean test for ideas found after 16 December, because earlier work, version 5 included, used all 132 dev images."
)


def number(x):
    return None if not np.isfinite(x) or x <= -1e299 else float(f"{x:.7g}")


def ranks(s):
    return v.rankdata(-s, method="min").astype(int).tolist()


def record(i, outs):
    n, (img, m) = v.DEV.index(i), v.load(i)
    Image.fromarray(img).resize(PICTURE, Image.LANCZOS).save(OUT / f"images/{i}.jpg", quality=80, optimize=True)
    Image.fromarray(np.concatenate([m[k] * SCALE for k in v.MAKERS])).save(OUT / f"masks/{i}.png", optimize=True)
    family = [j for j in v.DEV if v.SEQ[j] == v.SEQ[i]]
    models = []
    for who in v.MODELS:
        d = v.DIFF.loc[(i, who)]
        dice = {}
        for k in range(1, 5):
            a, b = m[who] == k, m["proofread"] == k
            dice[v.NAMES[k]] = round(float(2 * (a & b).sum() / (a.sum() + b.sum())), 4) if a.any() or b.any() else None
        models.append(dict(wrong=int(d.wrong), deep=int(d.deep), biggest=d.biggest, material=d.material, dice=dice,
                           places=[dict(label=t, box=[int(q) for q in box]) for t, box in v.places(i, who)]))      # box: y0, y1, x0, x1
    picks = []
    for name, (credit, pick, tot) in outs.items():
        failed = bool(credit[n] < 1)
        other = int(pick[n]) if failed else 1 + int(np.argmax(tot[n, 1:]))                                      # the wrong mask to compare with
        picks.append(dict(failed=failed, tied=bool(0 < credit[n] < 1), compared=other, ranks=ranks(tot[n])))
    return dict(id=i, sequence=v.SEQ[i], n=family.index(i) + 1, of=len(family), bits=int(v.BITS[v.SEQ[i]]), pixels=int(img.size), models=models, picks=picks,
                scores=[[number(x) for x in s[n]] for s in v.MEASURES.values()])


def help_for_web(fails):
    """The Jupyter Help, with the parts that differ on this page replaced, and totals for this half only."""
    f16 = [r for r in fails if r["bits"] == 16]
    n16 = sum(v.BITS[v.SEQ[i]] == 16 for i in look)
    rep = {
        "Failure": f"An image where the judge's top mask is not the proofread one. Version 5 fails on {len(fails)} of the {len(look)} images here.",
        "8 and 16 bit": f"How many brightness levels the file can store: 256 or 65,536. Our 16 bit images are usually darker, and version 5 fails on {len(f16)} of the {n16} here, but we do not know why yet.",
        "Split": SPLIT,
        "How much is enough?": "Look at the score where each sequence counts equally. With 21 sequences, a single sequence going from all wrong to all right lifts it from 48% to 53%, which is a 10% gain. A smaller gain could come from one sequence, so treat it as luck. A bigger gain is worth testing on the check half, but is not proof yet. A gain here is always relative to the old score: going from 48% to 53% is 5 more out of every 100, and 5 is about 10% of 48.",
        "Images right and fairer score": "Per image is the share of images the judge got right. The fairer score works out that share within each milling sequence, then averages the sequences, so a long run of lookalike pictures cannot dominate.",
        "Look half (your half)": "The images on this page. They are the only ones it holds.",
        "Check half": "Hidden images. They are only scored, on your laptop, to test whether a fix works on images you have not studied.",
        "One piece, then version 5": "Masks with a broken lamella go last, then version 5 ranks the rest.",
    }
    words = [(re.sub("c08 and c20", "c02 and c20", a), rep.get(a, b)) for a, b in v.HELP[0][1]]
    names = {"Per image and per sequence": "Images right and fairer score"}
    methods = [(names.get(a, a), rep.get(names.get(a, a), b)) for a, b in v.HELP[2][1]]
    buttons = [
        ("Version", "Chooses which recipe's failures you see."),
        ("List and filters", "Lists the images, with each sequence's failures. Narrow it by sequence, bit depth, the material that differs most, or the commonest mistake."),
        ("Previous and Next", "Move through the list. The left and right arrow keys do the same."),
        ("Four views", "Image, the model mask, the proofread mask, and where they differ. Keys 1 to 4 switch between them, and All four shows them together."),
        ("Difference", "Red is only in the model mask and blue is only in the proofread mask, for the materials you tick. Amber means both of the materials there are ticked."),
        ("Thicken thin differences", "Makes thin lines easier to spot by widening them. Turn it off to judge their real size."),
        ("Zoom to", "Jumps to one of the biggest places where the two masks differ. You can also use the + and - buttons, double click, and drag."),
        ("Mask opacity and Brighten", "These change only the picture, never the scores."),
        ("Cause and note", "Tick every reason that fits. It saves by itself, once per image, whichever version is chosen."),
        ("How each measure ranked the masks", "Rank 1 is best, with the score below it. Green means that measure put the proofread mask first on this image."),
        ("Compare versions", "Lists the images here that one version fixed or broke compared with another."),
        ("Note for Will", "Turns your tags into text you can paste to Will."),
        ("New versions", "Scoring runs on a computer, not here. When Will sends scores, ask Claude to rebuild this page with them."),
    ]
    return [dict(title=t, items=[list(x) for x in items]) for t, items in (("Main words", words), ("Buttons and boxes", buttons), ("Scores and methods", methods))]


def check():
    """Nothing hidden or locked may be in the folder: not as a file, not as a name in any text."""
    allowed, seqs = set(look), {v.SEQ[i] for i in look}
    assert seqs == v.LOOK_SEQ and len(look) == 65 and len(seqs) == 21
    locked = set(re.findall(r"img_\d+", json.dumps(split_file["holdout"])))
    assert len(locked) == 37 and not locked & allowed and not allowed & {i for n, i in enumerate(v.DEV) if not v.IS_LOOK[n]}
    files = [p for p in OUT.rglob("*") if p.is_file()]
    assert {p.relative_to(OUT).as_posix() for p in files} == {"index.html", "data.json"} | {f"images/{i}.jpg" for i in look} | {f"masks/{i}.png" for i in look}
    for p in (OUT / "index.html", OUT / "data.json"):
        text = p.read_text(encoding="utf-8")
        assert set(re.findall(r"img_\d{4}", text)) <= allowed, p
        assert set(re.findall(r"\bc\d\d\b", text)) <= seqs, (p, set(re.findall(r"\bc\d\d\b", text)) - seqs)
    size = lambda q: sum(p.stat().st_size for p in files if q in p.relative_to(OUT).as_posix()) / 1e6
    print(f"{len(files)} files, {size(''):.1f} MB: images {size('images/'):.1f}, masks {size('masks/'):.1f}, data.json {size('data.json'):.2f}, index.html {size('index.html'):.3f}")
    print("Checked: 65 images and 21 sequences of the look half. No hidden or locked image or sequence.")


if __name__ == "__main__":
    for d in ("images", "masks"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    outs = {k: (*v.outcome(q), v.total(q["measures"], q["one_piece"])) for k, q in v.VERSIONS.items()}
    images = [record(i, outs) for i in sorted(look, key=lambda i: (v.SEQ[i], i))]
    versions = []
    for name, (credit, _, _) in outs.items():
        a, b = v.rate(credit, v.IS_LOOK)
        versions.append(dict(name=name, measures=v.VERSIONS[name]["measures"], one_piece=v.VERSIONS[name]["one_piece"], per_image=round(a, 4), per_sequence=round(b, 4)))
    data = dict(made=f"{v.datetime.now():%d %b %Y, %H:%M}", masks=v.MAKERS, classes=[v.NAMES[k] for k in range(5)], scale=SCALE, causes=v.CAUSES[1:],
                versions=versions, measures=list(v.MEASURES), images=images, help=help_for_web([r for r in images if r["picks"][0]["failed"]]))
    (OUT / "data.json").write_text(json.dumps(data, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    shutil.copy(v.HERE / "web_page.html", OUT / "index.html")
    check()
