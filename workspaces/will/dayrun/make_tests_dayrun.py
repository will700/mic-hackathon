# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""The day run's checks for the explorer's Results tab test list (group 'dayrun': one GIVEN mask at a time).

usage (repo root): uv run workspaces/will/dayrun/make_tests_dayrun.py
Writes workspaces/will/dayrun/tests_dayrun.json and replaces the 'dayrun' entries of shared/explorer/web/results/tests.json
(workspaces/will/results-figs/make_tests.py appends the same file when it rebuilds the list).
Score = mean spot AUROC over lamella (the 3 given models), vesicles and placenta (given candidates; truth = vote), as evaluate.py computes it.
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import evaluate as E  # noqa: E402

CHECKS = {  # id: (name, pillar, what, code)
    "e3sub_ens1_dice": ("Overlap with our reference model", "Learned or combined", "Dice of the mask with a small 2D network we trained on the vote of the given masks of other volumes (lamella: our fold models, trained on corrected masks).", "workspaces/will/dayrun/reference/"),
    "sam2_prm_iou": ("SAM2 redraws each piece", "Image fit", "Each piece of the mask is given to SAM2 as a box and a point; how well SAM2's own outline matches it.", "workspaces/will/dayrun/e1/sam_checks.py"),
    "sam2_amg_bf": ("Borders match SAM2's segments", "Image fit", "SAM2 cuts the image into segments by itself (never sees the mask); how well the mask's borders match theirs.", "workspaces/will/dayrun/e1/sam_checks.py"),
    "sam2_amg_pur": ("SAM2's segments are not cut", "Image fit", "How much of each SAM2 segment falls in one class of the mask.", "workspaces/will/dayrun/e1/sam_checks.py"),
    "microsam_lo_amg_pur": ("micro-sam's segments are not cut", "Image fit", "As above with micro-sam's EM organelle model.", "workspaces/will/dayrun/e1/sam_checks.py"),
    "e2_s2_probe": ("SAM2 features reproduce the mask", "Image fit", "A linear classifier on SAM2's image features, trained on half of the mask, predicts the other half.", "workspaces/will/dayrun/e2/feat_probe.py"),
    "e2_dino_probe": ("DINOv2 features reproduce the mask", "Image fit", "The same with DINOv2-small features.", "workspaces/will/dayrun/e2/feat_probe.py"),
    "e4_rca_max": ("Reverse classification accuracy", "Learned or combined", "Train a classifier on this image with the mask as truth; test it on similar corrected images of other sequences (lamella only).", "workspaces/will/dayrun/e4/rca.py"),
}
REF_LAM = "e3_ens_dice"   # lamella's reference: our fold models

if __name__ == "__main__":
    Q = E.truth_table(); X = E.load_checks()
    sp = json.load(open(f"{E.REPO}/shared/splits/lamella_split.json")); CL = {i: c["cluster_id"] for c in sp["clusters"] for i in c["ids"]}
    Q["group"] = [CL.get(c, c) for c in Q.case]; Q = Q[Q.part.isin(["loop", "sealed"])]
    sets = {"lamella": Q[(Q.dataset == "lamella") & Q.source.str.startswith("model_")], "vesicle": Q[(Q.dataset == "vesicle") & (Q.source == "given")],
            "placenta": Q[(Q.dataset == "placenta") & (Q.source == "given")]}
    tests = []
    for k, (name, pillar, what, code) in CHECKS.items():
        det, vals = [], []
        for ds, D in sets.items():
            col = REF_LAM if (k == "e3sub_ens1_dice" and ds == "lamella") else k
            if col not in X.columns: det.append([f"Spot bad masks, {ds}", "n/a"]); continue
            D = D.merge(X[[col]], left_on="mask_id", right_index=True)
            if D[col].notna().mean() < .9: det.append([f"Spot bad masks, {ds}", "n/a"]); continue
            v = D[col].fillna(D[col].median()).to_numpy(); bad = (D.quality < D.quality.quantile(.25)).to_numpy(); a = E.auroc(v, bad); vals.append(a)
            det.append([f"Spot bad masks, {ds}", f"AUROC {a:.2f}"])
        if not vals: continue
        s = round(float(np.mean(vals)), 3)
        tests.append(dict(ds="dayrun", id=k, name=name, pillar=pillar, what=what,
                          how="Needs one mask only. Spots the worst quarter of the masks we were given (AUROC; 0.5 = coin flip). Truth: corrected masks (lamella), vote of the given masks (3D).",
                          score=s, unit="auc", verdict="works" if s >= 0.8 else "weak" if s >= 0.7 else "fails", detail=det, code=code))
    json.dump(tests, open(os.path.join(HERE, "tests_dayrun.json"), "w"), indent=0)
    T = os.path.join(E.REPO, "shared/explorer/web/results/tests.json"); J = json.load(open(T))
    J["tests"] = [t for t in J["tests"] if t.get("ds") != "dayrun"] + tests; open(T, "w").write(json.dumps(J, indent=0))
    for t in tests: print(t["score"], t["verdict"], t["name"], t["detail"])
