# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow", "scipy", "scikit-image"]
# ///
"""Someone who always answers with the truth works through images in the app and then does what the blue button says. What do they accept?
Asked A or B, they take the one that has more of the place right, or name the material if it is neither. Else they name it, or say "a mix" where none covers 70%.
The app never sees the corrected mask: this script turns it into a list of answers, walk.js clicks them in the page, and this script scores what was accepted.
    uv run workspaces/yoel/one-answer/walk.py answers RESULTS > answers.json     (then walk.js in the open page, see README.md)
    uv run workspaces/yoel/one-answer/walk.py score RESULTS"""
import csv, json, sys
from pathlib import Path
import numpy as np, tifffile
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "shared/app"))
from mask_inbox import correct, judging
from mask_inbox.results import Store

d = next(p.parent for p in (R / "data/fibsem").resolve().rglob("key.csv") if "__MACOSX" not in p.parts)
who = {r["image_id"]: r for r in csv.DictReader(open(d / "key.csv"))}; rows = {r["image_id"]: r for r in csv.DictReader(open(d / "data.csv"))}
dev = set(json.loads((R / "shared/splits/lamella_split.json").read_text())["dev"])
mask = lambda id, source: tifffile.imread(d / rows[id][f"label_{next(s for s in 'ABCD' if who[id][s] == source)}"])
s = Store(sys.argv[2])
if sys.argv[1] == "answers":
    out = {}
    for id, c in s.cases.items():
        assert id in dev
        t = judging.shrink(mask(id, "proofread")[None], 1, c["step"][0], "most")[0]; page = correct.small(s, c)
        for j, m in enumerate(c["masks"]):
            for i, f in enumerate(m["flags"]):
                n = np.bincount(t[(page[j] >> 4 & 63) == i + 1], minlength=5)
                clear = int(n.argmax()) if n.max() >= .7 * n.sum() else "else"
                if f["sure"] and f["others"] is not None and clear not in set(range(5)) - {f["says"], f["others"]}:  # asked as A or B: the one that has more of the place right
                    clear = "unsure" if n[f["says"]] == n[f["others"]] else "mask" if n[f["says"]] > n[f["others"]] else "others"
                out[f"{id}|{f['path']}"] = clear
    print(json.dumps(out))
else:
    cut = json.loads((R / "workspaces/will/overnight/judge/params_lamella.json").read_text())["bad_below_accuracy"]
    print(f"| Image | Answers | What they did | Right before | Right after | The three masks | Fine from {100 * cut:.1f}% |\n|---|---|---|---|---|---|---|")
    ends = []
    for id, c in s.cases.items():
        said = s.said(id).get(id, {}); t = mask(id, "proofread"); acc = lambda a: 100 * (a == t).mean(); each = [acc(mask(id, m["source"])) for m in c["masks"]]; top = c["order"][0]
        if said.get("outcome") != "accept":
            print(f"| {id} | {len(said.get('flags', {}))} | nothing yet | {each[top]:.2f}% | | {', '.join(f'{x:.2f}%' for x in each)} | |"); continue
        m = said["mask"]; file = said.get("corrected", {}).get("file"); now = acc(tifffile.imread(s.path / file)) if file else each[m]
        ends.append((each[top] >= 100 * cut, now >= 100 * cut, m == int(np.argmin(each)), top == int(np.argmin(each)), len(said["flags"])))
        print(f"| {id} | {len(said['flags'])} | accepted mask {m + 1}{', corrected' if file else ''} | {each[m]:.2f}% | {now:.2f}% | {', '.join(f'{x:.2f}%' for x in each)} | {'yes' if now >= 100 * cut else 'no'} |")
    a = np.array(ends); print(f"\n{len(a)} images accepted with {a[:, 4].sum()} answers. Fine: {a[:, 1].sum()}; {a[:, 0].sum()} with the tool's first mask and nobody asked. The worst of the masks: {a[:, 2].sum()}; {a[:, 3].sum()} with nobody asked.")
