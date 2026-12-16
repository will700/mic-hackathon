# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-image", "tifffile", "imagecodecs", "onnxruntime", "pillow", "mrcfile"]
# ///
"""Judges v5, v6 and v6.1 of the app on few masks and on other objects, against the right answer: uv run workspaces/yoel/judge-v6/few_masks.py

One mask at a time: how well the score finds the worst quarter of the lamella masks, and how well it orders the masks of one volume. Two masks: the
score of a mask does not depend on the other one, so a pair is right if the better mask has the higher score. 132 dev images, 5 and 2 labelled
volumes, only the masks we were given. The model files are in use, as in the app. The lamella file was trained on these images, but no score here uses it."""
import concurrent.futures, csv, itertools, json, os, pathlib, sys
import numpy as np, tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(REPO / "shared/app")); os.environ["MASKCHECK_MODELS"] = str(REPO / "data/_work/judge-weights")
from judge_numbers import VOLUMES  # noqa: E402
from mask_inbox import judge as judges  # noqa: E402

NAMES = ("v5", "v6", "v6.1"); rank = lambda r: [m["rank_score"] for m in r["masks"]]
dice = lambda a, b: float(2 * (a & b).sum() / (a.sum() + b.sum()))


def flat(rows):
    row, key = rows; read = lambda f: tifffile.imread(REPO / "data/fibsem" / f); image = read(row["image"]); masks = {key[s]: read(row[f"label_{s}"]).astype(np.uint8) for s in "ABCD"}; right = masks.pop("proofread")
    return {"right": [float((m == right).mean()) for m in masks.values()], **{f"{n} {o}": [rank(judges.load(n)(image, [m.copy()], o))[0] for m in masks.values()] for n in NAMES for o in ("lamella", "other")}}


def auc(bad, s):
    a, b = np.array(s)[bad], np.array(s)[~bad]; return float(((a[:, None] < b).mean() + .5 * (a[:, None] == b).mean()))


def pairs(D, k):
    """The share of pairs of one image in the right order. Equal scores are half right."""
    out = [(.5 if a == b else float((a > b) == (x > y))) for d in D for (x, a), (y, b) in itertools.combinations(zip(d["right"], d[k]), 2) if x != y]
    return f"{100 * np.mean(out):.1f}% of {len(out)}"


def main():
    from scipy.stats import spearmanr
    rows = {f: {r["image_id"]: r for r in csv.DictReader(open(REPO / f"data/fibsem/{f}.csv", encoding="utf-8"))} for f in ("data", "key")}; ids = json.loads((REPO / "shared/splits/lamella_split.json").read_text())["dev"]
    with concurrent.futures.ProcessPoolExecutor(3) as pool: D = list(pool.map(flat, [(rows["data"][i], rows["key"][i]) for i in ids]))
    right = np.array([x for d in D for x in d["right"]]); bad = right < np.quantile(right, .25)
    for o in ("lamella", "other"):
        for n in NAMES: print(f"lamella images as {o}, {n}: one mask finds the worst quarter {auc(bad, [x for d in D for x in d[f'{n} {o}']]):.3f} (0.5 is luck), two masks in the right order {pairs(D, f'{n} {o}')}", flush=True)
    for object, (where, line) in VOLUMES.items():
        D = []
        for g in sorted((REPO / where / "sample_groundtruth").iterdir()):
            id = g.name.split("_gt")[0]; gt = tifffile.imread(g) > 0; image = tifffile.imread(next((REPO / where / "image").glob(f"{id}.*"))); masks = [(tifffile.imread(m) > 0).astype(np.uint8) for m in sorted((REPO / where / "segmentations").glob(f"{id}_pred_*"))]
            d = {"right": [dice(m > 0, gt) for m in masks]}; draws = [(k, sorted(np.random.default_rng(100 * k + j).choice(len(masks), k, replace=False))) for k in (3, 4, 5) for j in range(3)]
            for n in NAMES:
                judge = judges.load(n)
                for o in (object, "other")[:1 + (object == "vesicle")]:
                    r = [judge(image, [m.copy()], o) for m in masks]; d[f"{n} {o}"] = [rank(x)[0] for x in r]; d[f"{n} {o} yes"] = [x["verdict"]["balanced"] == "accept" for x in r]; del r
                    for k, some in draws if o == object else ():
                        s = rank(judge(image, [masks[i].copy() for i in some], o)); d.setdefault(f"{n} {o} {k}", []).append((float(np.nan_to_num(spearmanr(s, [d["right"][i] for i in some])[0])), max(d["right"][i] for i in some) - d["right"][some[int(np.argmax(s))]]))
                    d[f"{n} {o} all"] = float(spearmanr(rank(judge(image, [m.copy() for m in masks], o)), d["right"])[0])
            D.append(d); print(f"  {id} done", flush=True)
        for o in (object, "other")[:1 + (object == "vesicle")]:
            for n in NAMES:
                k = f"{n} {o}"; yes = [x for d in D for x, y in zip(d["right"], d[f"{k} yes"]) if y]
                print(f"{object} as {o}, {n}: one mask: order {np.mean([spearmanr(d[k], d['right'])[0] for d in D]):.3f}, accepted {len(yes)} of {sum(len(d[k]) for d in D)}, bad among them {sum(x < line for x in yes)}; two masks right {pairs(D, k)}; "
                      + "; ".join(f"{m} masks: order {np.mean([a for d in D for a, _ in d[f'{k} {m}']]):.3f}, overlap lost {np.mean([b for d in D for _, b in d[f'{k} {m}']]):.4f}" for m in (3, 4, 5) if f"{k} {m}" in D[0]) + f"; all masks: order {np.mean([d[f'{k} all'] for d in D]):.3f}", flush=True)


if __name__ == "__main__":
    main()
