# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "torch"]
# ///
"""Test the draft 3D ranking CSVs, reading the FILES as a scorer would.   usage: uv run test_csv.py reference ; uv run test_csv.py  -> test_report.md

1. Format: header `file`; every given mask file exactly once; each volume's rows together; byte-identical masks next to each other.
2. Real labels (2 placenta, 5 vesicle volumes): order of the rows against the true Dice; also the same file turned upside down, as a control.
3. No label (all volumes): does the CSV's order agree with two other label-free orders? Volumes where it does not are listed for a look.
   - overlap with "at least 3 of the other masks" (counts heads; cached by make_csv.py)
   - placenta only: overlap with the day run's loop reference model (`test_csv.py reference`; it never saw 9 of the 20 volumes)
"""
import csv, glob, hashlib, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../..")); WK = f"{REPO}/data/_work/submission-3d"
sys.path.insert(0, HERE); from make_csv import DS, volumes, files, W as SCORES_DIR


def rank(v):
    v = np.asarray(v, float); o = np.argsort(v); r = np.empty(len(v)); r[o] = np.arange(len(v))
    for x in np.unique(v): r[v == x] = r[v == x].mean()
    return r


def spear(a, b): return float(np.corrcoef(rank(a), rank(b))[0, 1]) if np.std(a) > 0 and np.std(b) > 0 else float("nan")


def reference():
    import tifffile
    sys.path.insert(0, f"{REPO}/workspaces/will/dayrun/reference"); from reference_check import reference as ref_model
    out = {}
    for c in volumes("placenta"):
        ref = ref_model(tifffile.imread(f"{DS['placenta'][0]}/image/{c}.tif"), "placenta@loop") > 0; d = {}
        for f in files("placenta", c):
            m = tifffile.imread(f) > 0; d[os.path.basename(f)] = float(2 * (m & ref).sum() / max(m.sum() + ref.sum(), 1))
        out[c] = dict(share=float(ref.mean()), dice=d); print(c, flush=True)
    json.dump(out, open(f"{WK}/reference.json", "w"))


def main():
    import tifffile
    out = ["# Test of the draft 3D ranking CSVs (`test_csv.py`)", ""]; ok = True
    loop = set(json.load(open(f"{REPO}/workspaces/will/dayrun/reference/calibration_loop.json"))["placenta"]["trained_on"])
    REF = json.load(open(f"{WK}/reference.json")) if os.path.exists(f"{WK}/reference.json") else {}
    for ds in DS:
        path = f"{HERE}/{ds}_ranking_draft.csv"; raw = open(path, "rb").read(); rows = list(csv.reader(open(path))); names = [r[0] for r in rows[1:]]
        root, pre = DS[ds]; given = {os.path.basename(f) for c in volumes(ds) for f in files(ds, c)}
        vol = lambda n: n.split("_pred_")[0]; seq = [vol(n) for n in names]; blocks = [v for i, v in enumerate(seq) if i == 0 or seq[i - 1] != v]
        md5 = {n: hashlib.md5(open(f"{root}/segmentations/{n}", "rb").read()).hexdigest() for n in given}
        pos = {n: i for i, n in enumerate(names)}; dup = {}
        for n, h in md5.items(): dup.setdefault(h, []).append(n)
        dups = [sorted(v, key=pos.get) for v in dup.values() if len(v) > 1]; apart = [v for v in dups if pos[v[-1]] - pos[v[0]] != len(v) - 1]
        checks = [("header is exactly `file`, one column", rows[0] == ["file"] and all(len(r) == 1 for r in rows)),
                  ("Unix LF line endings (no CRLF)", b"\r" not in raw),
                  (f"every given mask file exactly once ({len(given)} files)", sorted(names) == sorted(given)),
                  (f"each volume's rows are together ({len(set(seq))} volumes)", len(blocks) == len(set(seq))),
                  (f"byte-identical masks sit next to each other ({len(dups)} pairs)", not apart)]
        out += [f"## {ds}: `{os.path.basename(path)}`", "", "### 1. Format", ""] + [f"- {'PASS' if v else 'FAIL'}: {t}" for t, v in checks]; ok &= all(v for _, v in checks)
        # 2. real labels
        out += ["", "### 2. Against the real labels", "", "| Volume | Order of the CSV rows | First row is the truly best mask | True Dice lost by the first row | Same file upside down |", "|---|---|---|---|---|"]; S = []
        for g in sorted(glob.glob(f"{root}/sample_groundtruth/*_gt.tif*")):
            c = os.path.basename(g).split("_gt")[0]; gt = tifffile.imread(g) > 0; mine = [n for n in names if vol(n) == c]
            t = np.array([2 * ((m := tifffile.imread(f"{root}/segmentations/{n}") > 0) & gt).sum() / (m.sum() + gt.sum()) for n in mine]); score = -np.arange(len(mine))
            S.append(spear(score, t)); out.append(f"| {c} | {S[-1]:.2f} | {'yes' if np.isclose(t[0], t.max()) else 'no'} | {t.max() - t[0]:.3f} | {spear(-score, t):.2f} |")
        out += ["", f"- Mean order over the {len(S)} labelled volumes: **{np.mean(S):.2f}**."]
        # 3. no label
        out += ["", "### 3. Without labels: agreement of the CSV's order with other label-free orders", ""]; A, Rf, flags = [], [], []
        for c in volumes(ds):
            r = json.load(open(f"{SCORES_DIR}/{c}.json")); mine = [n for n in names if vol(n) == c]; score = {n: -i for i, n in enumerate(mine)}
            a = spear([score[n] for n in r["files"]], r["vote3"]); A.append(a); line = f"{c}: with the vote rule {a:.2f}"
            if c in REF:
                b = spear([score[n] for n in r["files"]], [REF[c]["dice"][n] for n in r["files"]]); v3 = spear(r["vote3"], [REF[c]["dice"][n] for n in r["files"]])
                Rf.append((c, b, v3)); line += f"; with the reference model {b:.2f} (the vote rule with the reference model {v3:.2f}; the model {'was trained on' if c in loop else 'never saw'} this volume)"
            if a < 0.5 or (c in REF and b < 0.5): flags.append(line)
        out.append(f"- CSV order against the vote rule: median {np.median(A):.2f}, lowest {min(A):.2f}; below 0.5 in {sum(x < 0.5 for x in A)} of {len(A)} volumes.")
        if Rf:
            un = [(b, v) for c, b, v in Rf if c not in loop]
            out.append(f"- Placenta, the {len(un)} volumes the reference model never saw: CSV order agrees with it at a mean of {np.mean([b for b, _ in un]):.2f}; the vote rule agrees with it at {np.mean([v for _, v in un]):.2f}.")
        out += ["- Volumes to look at (any agreement below 0.5):" if flags else "- No volume below 0.5."] + [f"  - {x}" for x in flags] + [""]
    out.insert(2, f"**Format checks: {'all pass' if ok else 'FAILURES, see below'}.**\n")
    open(f"{HERE}/test_report.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))


if __name__ == "__main__":
    reference() if sys.argv[1:] == ["reference"] else main()
