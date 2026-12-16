# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow"]
# ///
"""Draws the questions of PLAN.md and writes them to set/, once: uv run workspaces/yoel/people-test/make.py RESULTS
RESULTS: a results folder of the app for the 132 dev images at half size (what the app shows on the screen) with the three given models.
Needs data/fibsem for the corrected masks. Nothing in set/ says what is right: no score, no verdict, no sentence of the judge, no name of a model."""
import csv, gzip, json, pathlib, shutil, sys
import numpy as np, tifffile
from PIL import Image

HERE, ROOT = pathlib.Path(__file__).parent, pathlib.Path(__file__).resolve().parents[3]
LINE, CLEAR, ALIKE = .9956, .80, .85
BAD = [0, 0, 1, 1, 1, 2, 2, 2, 2, 3]  # bad masks in each series

KEY = {r["image_id"]: {v: k for k, v in r.items() if k != "image_id"} for r in csv.DictReader(open(ROOT / "data/fibsem/key.csv"))}
PATH = {r["image_id"]: r for r in csv.DictReader(open(ROOT / "data/fibsem/data.csv"))}
SPLIT = json.load(open(ROOT / "shared/splits/lamella_split.json"))
SCENE = {i: c["cluster_id"] for c in SPLIT["clusters"] for i in c["ids"]}


def truth(id):
    """The corrected mask, at the size of the screen."""
    assert id in SPLIT["dev"], "never the holdout"
    return tifffile.imread(ROOT / "data/fibsem" / PATH[id]["label_" + KEY[id]["proofread"]])[1::2, 1::2]


def bits(R, c):
    return np.frombuffer(gzip.decompress((R / "cases" / f"{c['file']}.masks.gz").read_bytes()), "<u2").reshape(len(c["masks"]), c["size"][1], c["size"][0])


def side(name, source, f):
    """Is A the mask under review? As mineIsA() in app.js."""
    h = 2166136261
    for ch in f"{name}|{source}|{f['z']}|{','.join(map(str, f['box']))}":
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return (h >> 15 & 1) == 1


def entry(c, name, masks, at):
    """A result of the app, without anything that the judge thinks of it."""
    return {"id": name, "file": name, "status": "done", "object": "lamella", "files": f"p-{name}", "judge": "people", "placeholder_scores": False, "classes": c["classes"], "order": list(range(len(masks))),
            "masks": [{"source": "abc"[k], "rank_score": .5, "quality": None, "reasons": [], "flags": f} for k, f in enumerate(masks)], "slices": 1, "size": c["size"], "step": c["step"], "raw": c["raw"], "thumb": c["thumb"],
            "verdict": dict.fromkeys(("cautious", "balanced", "lenient"), "review"), "cuts": None, "why": "", "limit": "", "seconds": 0, "at": at}


def write(R, part, c, e, layers):
    to = HERE / "set" / part / "cases"; to.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(R / "cases" / f"{c['file']}.webp", to / f"{e['file']}.webp")
    (to / f"{e['file']}.masks.gz").write_bytes(gzip.compress(np.stack(layers).astype("<u2").tobytes(), 9, mtime=0))


def places(R, C):
    """Every place the app can ask about as A or B in the mask it puts first, with what is right there."""
    for c in C.values():
        m = c["order"][0]; v, t = bits(R, c), truth(c["id"])
        for i, f in enumerate(c["masks"][m]["flags"]):
            if f["sure"] and f["others"] is not None:
                n = np.bincount(t[(v[m] >> 4 & 63) - 1 == i], minlength=len(c["classes"])); k = int(n.argmax())
                if n[k] >= CLEAR * n.sum() and k in (f["says"], f["others"]):
                    yield {"case": c["id"], "mask": m, "place": i, "wrong": k != f["says"], "scene": SCENE[c["id"]]}


def tiny(path):
    s = np.asarray(Image.open(path).convert("L").resize((64, 48)), np.float32).ravel(); s -= s.mean()
    return s / max(np.linalg.norm(s), 1e-9)


def series(R, C, rng):
    """10 series and one for practice: [(the accepted one, [the others])], each (case, number of the mask)."""
    ids = list(C); T = np.stack([tiny(R / "cases" / f"{C[i]['file']}.webp") for i in ids]); same = {i: {j for j, x in zip(ids, row) if x >= ALIKE and j != i} for i, row in zip(ids, T @ T.T)}
    good = {}
    for i in ids:
        t = truth(i)
        for k, layer in enumerate(bits(R, C[i]) & 15):
            good[i, k] = (layer == t).mean() >= LINE
    for _ in range(100000):
        out, used, scenes = [], set(), set(); want = [*rng.permutation(BAD), 1]
        for bad in want:
            n = int(rng.integers(3, 6)); leads = [(i, k) for i, k in good if good[i, k] and SCENE[i] not in scenes and not used & (same[i] | {i})]; rng.shuffle(leads)
            for i, k in leads:
                i, k = str(i), int(k); near = [j for j in sorted(same[i]) if SCENE[j] == SCENE[i]]
                some = [str(j) for j in rng.permutation(near)[:n]] if len(near) >= n else []
                if not some:
                    continue
                picks = [(j, int(rng.choice([m for m in range(3) if good[j, m] == (q >= bad)]))) if any(good[j, m] == (q >= bad) for m in range(3)) else None for q, j in enumerate(some)]
                if None not in picks:
                    rng.shuffle(picks); out.append(((i, k), [(str(j), int(m)) for j, m in picks])); scenes.add(SCENE[i]); used |= {i, *some}; break
            else:
                break
        if len(out) == len(want):
            return out, scenes
    raise SystemExit("no such series")


if __name__ == "__main__":
    R = pathlib.Path(sys.argv[1]).expanduser(); C = {c["id"]: c for c in json.load(open(R / "run.json"))["cases"]}; assert set(C) == set(SPLIT["dev"]) and all(c["step"][0] == 1 for c in C.values())
    rng = np.random.default_rng(20261216); shutil.rmtree(HERE / "set", ignore_errors=True)
    S, taken = series(R, C, rng); P = list(places(R, C)); rng.shuffle(P)
    print(len(P), "places to choose from,", sum(p["wrong"] for p in P), "real mistakes,", len({p["scene"] for p in P}), "scenes")
    # one place for each image, and a new scene as long as there is one
    picked, cases, scenes = [], {i for lead, others in S for i, _ in [lead, *others]}, {s: 1 for s in taken}  # nobody meets an image twice
    for wrong in [True, False] * 10 + [True, False]:
        p = min((p for p in P if p["wrong"] == wrong and p["case"] not in cases), key=lambda p: scenes.get(p["scene"], 0)); picked.append(p); cases.add(p["case"]); scenes[p["scene"]] = scenes.get(p["scene"], 0) + 1
    key = {"ab": [], "series": []}; runs = {"ab": [], "series": []}
    for n, p in enumerate(picked):
        p["right is A"] = n // 2 % 2 == 0  # as often A as B, among the mistakes and among the rest
    for n, j in enumerate([*rng.permutation(20), *(20 + rng.permutation(2))]):  # so that the number of a question says nothing
        p = picked[j]; c, m, practice = C[p["case"]], p["mask"], n >= 20; f = {**c["masks"][m]["flags"][p["place"]]}; order = [m, *(k for k in range(3) if k != m)]; f["by"] = [f["by"][k] for k in order]
        name = next(x for x in (f"q{n + 1:02}{a}{b}" for a in "abcdefghij" for b in "abcdefghij") if side(x, "a", f) == (p["right is A"] != p["wrong"]))
        v = bits(R, c); layers = [v[k] & 15 for k in order]; layers[0] = layers[0] | (((v[m] >> 4 & 63) - 1 == p["place"]) << 4)
        e = entry(c, name, [[f], [], []], n); write(R, "ab", c, e, layers); runs["ab"].append(e); key["ab"].append({"name": name, "case": p["case"], "mask": c["masks"][m]["source"], "place": p["place"], "practice": practice})
    for n, (lead, others) in enumerate(S):
        names = [f"s{n + 1:02}{'abcdef'[k]}" for k in range(1 + len(others))]
        for name, (i, k) in zip(names, [lead, *others]):
            e = entry(C[i], name, [[]], len(runs["series"])); write(R, "series", C[i], e, [bits(R, C[i])[k] & 15]); runs["series"].append(e)
        key["series"].append({"names": names, "cases": [[i, C[i]["masks"][k]["source"]] for i, k in [lead, *others]], "practice": n == 10})
    for part, entries in runs.items():
        (HERE / "set" / part / "run.json").write_text(json.dumps({"tool": "maskcheck", "folder": "", "object": "lamella", "called": "Lamella", "classes": C[picked[0]["case"]]["classes"], "numbers": {}, "judge": {"name": "built_in_judge", "version": "people"}, "placeholder_scores": False, "notes": [], "status": "finished", "error": None, "cases": entries}, separators=(",", ":")))
    # which dev image is behind which name. The right answers are not in here: analyse.py works them out from the corrected masks
    (HERE / "set/questions.json").write_text(json.dumps(key, indent=1))
    print("scenes in part 1:", len({p["scene"] for p in picked}), "| shared with part 2:", len({p["scene"] for p in picked} & taken), "| series of", [len(o) for _, o in S], "| bad", BAD)
