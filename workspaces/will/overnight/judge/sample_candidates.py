# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "scikit-image", "tifffile", "imagecodecs"]
# ///
"""For Yoel's tour: run the judge on the 132 lamella dev images with the 3 given model masks (as the app would) and list its verdicts,
with the true pixel accuracy of the best and of the picked mask. Writes judge/sample_candidates.csv. Dev images only."""
import csv, json, os, sys
import numpy as np, pandas as pd, tifffile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, HERE); from overnight_judge import overnight_judge  # noqa
D = os.path.join(REPO, "data/fibsem"); dev = sorted(json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json")))["dev"])
data = {r["image_id"]: r for r in csv.DictReader(open(f"{D}/data.csv"))}; key = {r["image_id"]: r for r in csv.DictReader(open(f"{D}/key.csv"))}
rows = []
for i in dev:
    r = data[i]; img = tifffile.imread(f"{D}/{r['image']}"); img = img[..., 0] if img.ndim == 3 else img
    sl = [s for s in "ABCD" if key[i][s] != "proofread" and (not os.environ.get("ONE") or key[i][s] == os.environ["ONE"])]; pr = [s for s in "ABCD" if key[i][s] == "proofread"][0]
    rd = lambda s: (lambda m: m[..., 0] if m.ndim == 3 else m)(tifffile.imread(f"{D}/{r['label_' + s]}"))
    ms = [rd(s) for s in sl]; t = rd(pr)
    j = overnight_judge(img, ms, "lamella"); acc = [float((m == t).mean()) for m in ms]
    k = int(np.argmax([x["rank_score"] for x in j["masks"]])); n = len(ms)
    rows.append(dict(image_id=i, **{f"verdict_{m}": v for m, v in j["verdict"].items()}, best_quality=max(j["masks"][x]["quality"] for x in range(n)),
                     picked=key[i][sl[k]], picked_acc=acc[k], best_acc=max(acc), worst_acc=min(acc)))
d = pd.DataFrame(rows); d.to_csv(os.path.join(HERE, "sample_candidates" + ("_" + os.environ["ONE"] if os.environ.get("ONE") else "") + ".csv"), index=False)
print(d.verdict_balanced.value_counts().to_dict(), d.verdict_cautious.value_counts().to_dict())
print(d[d.verdict_balanced != "accept"].sort_values("best_quality").head(12).round(4).to_string(index=False))
