# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas", "scikit-learn", "onnx", "onnxruntime", "onnxscript"]
# ///
"""E17 (from the leak audit: Accept cut-offs came from half-trained models but were applied to the deployed one).
Train the app's reference (u2d_s0) on the LOOP volumes only, then set the Accept cut-offs and the isotonic quality on the SEALED volumes it never saw, so model and
cut-offs match. Writes data/_work/dayrun/reference/{ves,pla}_loop_u2d_s0.{pt,onnx} and reference/calibration_loop.json; report e17/report_e17.md.
usage (repo root): uv run workspaces/will/dayrun/e17/recalibrate.py
Bad = given mask's Dice with the vote below that object's 25% quantile over loop and sealed given masks (the same line as E12). Few sealed volumes (14 / 5): the cut-offs are rough.
"""
import json, os, sys
import numpy as np, pandas as pd, torch

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/track1")); sys.path.insert(0, os.path.join(HERE, "../e1")); sys.path.insert(0, os.path.join(HERE, ".."))
import train3d as T  # noqa: E402
import evaluate as E  # noqa: E402
from sam_checks import volume  # noqa: E402
W = os.path.join(REPO, "data/_work/dayrun/reference")

if __name__ == "__main__":
    split = json.load(open(f"{T.T1}/split.json")); Q = E.truth_table().set_index("mask_id"); cal, out = {}, ["# E17: reference trained on loop volumes, Accept cut-offs set on sealed volumes", ""]
    for ds, name in (("ves", "vesicle"), ("pla", "placenta")):
        loop = sorted(c for c, v in split.items() if v["dataset"] == ds and v["part"] == "loop"); sealed = sorted(c for c, v in split.items() if v["dataset"] == ds and v["part"] == "sealed")
        R = T.RECIPES["u2d_s0"]; net = T.train(ds, R, [T.load(c) for c in loop]); rows = []
        for c in sealed:
            p = T.predict(net, R, ds, np.ascontiguousarray(T.load(c)[0])) >= 0.5
            for k, (s, m) in volume(c, name)[1].items():
                if s == "given": m = m > 0; rows.append(dict(case=c, mask_id=k, ref=2 * (m & p).sum() / max(m.sum() + p.sum(), 1), q=Q.loc[k, "quality"]))
        D = pd.DataFrame(rows); allq = Q[(Q.dataset == name) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].quality; D["bad"] = D.q < allq.quantile(.25)
        s = np.sort(D.ref.unique()); cuts = {}
        for mode, a in (("cautious", .05), ("balanced", .10), ("lenient", .20)):
            cuts[mode] = next((round(float(c), 3) for c in s if (D.ref >= c).sum() >= 5 and D.bad[D.ref >= c].mean() <= a), None)
        from sklearn.isotonic import IsotonicRegression
        iso = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(D.ref, (~D.bad).astype(float))
        cal[name] = dict(x=np.round(iso.X_thresholds_, 4).tolist(), y=np.round(iso.y_thresholds_, 4).tolist(), dice_cuts=cuts, n_masks=len(D), n_volumes=len(sealed), trained_on=loop)
        per = D.groupby("case").apply(lambda d: d.ref.rank().corr(d.q.rank()), include_groups=False)
        out += [f"## {name}: trained on {len(loop)} loop volumes, calibrated on {len(sealed)} sealed volumes ({len(D)} masks, {D.bad.mean():.0%} bad)",
                f"- order inside a volume on sealed: {per.mean():.2f}; spot {E.auroc(D.ref.to_numpy(), D.bad.to_numpy()):.2f}",
                f"- accept from {cuts} (earlier, half-trained: {json.load(open(os.path.join(HERE, '../reference/calibration.json')))[name]['dice_cuts']})",
                *(f"- {m}: accepts {(D.ref >= c).mean():.0%} with {D.bad[D.ref >= c].mean():.0%} bad (in-sample on sealed)" for m, c in cuts.items() if c is not None), ""]
        net = net.float().cpu().eval()
        torch.save(dict(state=net.state_dict(), recipe="u2d_s0", R=R, dataset=ds, trained_on=loop), f"{W}/{ds}_loop_u2d_s0.pt")
        torch.onnx.export(net, torch.rand(1, 1, 256, 256), f"{W}/{ds}_loop_u2d_s0.onnx", input_names=["x"], output_names=["logit"], opset_version=17,
                          dynamic_axes={"x": {0: "n", 2: "h", 3: "w"}, "logit": {0: "n", 2: "h", 3: "w"}}, dynamo=False)
    json.dump(cal, open(os.path.join(HERE, "../reference/calibration_loop.json"), "w"), indent=1)
    txt = "\n".join(out); open(os.path.join(HERE, "report_e17.md"), "w").write(txt); print(txt)
