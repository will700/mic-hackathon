# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-image", "tifffile", "imagecodecs", "onnxruntime", "pillow", "mrcfile"]
# ///
"""The judges of the app on few masks, against the right answer. Only the masks we were given; the model files are in use, as in the app.

    few_masks.py lamella        132 dev images, one mask at a time, also as "another object", and what each check of the judge is worth there
    few_masks.py volume ID      one labelled volume, v6 and v6.1: each mask alone, one draw of three masks, and all of them. Saved in few/ID.json
    few_masks.py report         what is saved, as a table

Two masks: the score of a mask does not depend on the other one, so a pair is right if the better mask has the higher score."""
import concurrent.futures, csv, itertools, json, os, pathlib, sys
import numpy as np, tifffile

HERE = pathlib.Path(__file__).resolve().parent; REPO, OUT = HERE.parents[2], HERE / "few"; sys.path.insert(0, str(REPO / "shared/app")); os.environ["MASKCHECK_MODELS"] = str(REPO / "data/_work/judge-weights")
from judge_numbers import VOLUMES  # noqa: E402
from mask_inbox import judge as judges  # noqa: E402

rank = lambda r: [m["rank_score"] for m in r["masks"]]
dice = lambda a, b: float(2 * (a & b).sum() / (a.sum() + b.sum()))


def flat(rows):
    row, key = rows; read = lambda f: tifffile.imread(REPO / "data/fibsem" / f); image = read(row["image"]); masks = {key[s]: read(row[f"label_{s}"]).astype(np.uint8) for s in "ABCD"}; right = masks.pop("proofread"); d = {"right": [float((m == right).mean()) for m in masks.values()]}
    for n, o in itertools.product(("v5", "v6"), ("lamella", "other")):
        r = [judges.load(n)(image, [m.copy()], o)["masks"][0] for m in masks.values()]; d[f"{n}, {o}"] = [x["rank_score"] for x in r]
        if o == "other": d.update({f"{n}, {o}, only {k}": [x["pillars"][k]["score"] for x in r] for k in ("image_fit", "physics")})
    return d


def pairs(D, k):
    """The share of pairs of one image in the right order. Equal scores are half right."""
    out = [(.5 if a == b else float((a > b) == (x > y))) for d in D for (x, a), (y, b) in itertools.combinations(zip(d["right"], d[k]), 2) if x != y]
    return f"{100 * np.mean(out):.1f}% of {len(out)}"


def lamella():
    rows = {f: {r["image_id"]: r for r in csv.DictReader(open(REPO / f"data/fibsem/{f}.csv", encoding="utf-8"))} for f in ("data", "key")}; ids = json.loads((REPO / "shared/splits/lamella_split.json").read_text())["dev"]
    with concurrent.futures.ProcessPoolExecutor(3) as pool: D = list(pool.map(flat, [(rows["data"][i], rows["key"][i]) for i in ids]))
    right = np.array([x for d in D for x in d["right"]]); bad = right < np.quantile(right, .25); out = {}
    for k in list(D[0])[1:]:
        s = np.array([x for d in D for x in d[k]]); a, b = s[bad][:, None], s[~bad]; out[k] = [round(float((a < b).mean() + .5 * (a == b).mean()), 3), pairs(D, k)]; print(k, out[k], flush=True)
    (OUT / "lamella.json").write_text(json.dumps(out, indent=1) + "\n")


def volume(id):
    object = "vesicle" if id.startswith("Cryo") else "placenta"; where = REPO / VOLUMES[object][0]; one = lambda part, name: next((where / part).glob(name))
    gt, image = tifffile.imread(one("sample_groundtruth", f"{id}_gt*")) > 0, tifffile.imread(one("image", f"{id}.*")); masks = [(tifffile.imread(m) > 0).astype(np.uint8) for m in sorted((where / "segmentations").glob(f"{id}_pred_*"))]
    d = {"object": object, "right": [dice(m > 0, gt) for m in masks], "three": [int(i) for i in sorted(np.random.default_rng(3).choice(len(masks), 3, replace=False))]}
    for n in ("v6", "v6.1"):
        judge = judges.load(n); r = [judge(image, [m.copy()], object) for m in masks]
        d[n] = {"one": [rank(x)[0] for x in r], "yes": [x["verdict"]["balanced"] == "accept" for x in r]}; del r
        for k, some in (("three", d["three"]), ("all", range(len(masks)))):
            x = judge(image, [masks[i].copy() for i in some], object); d[n][k] = rank(x); d[n][f"{k} yes"] = x["verdict"]["balanced"] == "accept"; del x
    (OUT / f"{id}.json").write_text(json.dumps(d) + "\n"); print(id, "done", flush=True)


def report():
    from scipy.stats import spearmanr
    D = [json.loads(f.read_text()) for f in sorted(OUT.glob("*.json")) if f.stem != "lamella"]; order = lambda s, r: float(np.nan_to_num(spearmanr(s, r)[0])); lost = lambda s, r: max(r) - r[int(np.argmax(s))]
    print("| | v6 | v6.1 |\n|---|---|---|")
    for o, (_, line) in VOLUMES.items():
        S = [d for d in D if d["object"] == o]; some = lambda d: [d["right"][i] for i in d["three"]]
        for name, say in (("one mask: order within a volume", lambda n: f"{np.mean([order(d[n]['one'], d['right']) for d in S]):.3f}"), ("one mask: accepted, bad among them", lambda n: f"{sum(sum(d[n]['yes']) for d in S)} of {sum(len(d['right']) for d in S)}, {sum(y and x < line for d in S for x, y in zip(d['right'], d[n]['yes']))}"),
                          ("two masks in the right order", lambda n: pairs([{"right": d["right"], "s": d[n]["one"]} for d in S], "s")), ("three masks: order", lambda n: f"{np.mean([order(d[n]['three'], some(d)) for d in S]):.3f}"),
                          ("three masks: overlap lost by the first", lambda n: f"{np.mean([lost(d[n]['three'], some(d)) for d in S]):.4f}"), ("three masks: accepted", lambda n: f"{sum(d[n]['three yes'] for d in S)} of {len(S)}"),
                          ("all masks: order", lambda n: f"{np.mean([order(d[n]['all'], d['right']) for d in S]):.3f}")):
            if S: print(f"| {o}, {len(S)} volumes, {name} | {say('v6')} | {say('v6.1')} |")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True); {"lamella": lamella, "volume": volume, "report": report}[sys.argv[1]](*sys.argv[2:])
