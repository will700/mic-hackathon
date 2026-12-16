# /// script
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/home/will/code/mic-hackathon-dayrun/workspaces/will/dayrun")
import evaluate as E
Q = E.truth_table(); X = E.load_checks()
D = Q[(Q.dataset == "synapse") & (Q.part == "sealed")].merge(X[["e9_self_ref", "e9n2_self_ref_n2", "e9n5_self_ref_n5", "e8_ref_agree", "e3_ens_dice", "sam2_amg_bf", "e2_s2_probe"]], left_on="mask_id", right_index=True)
D["group"] = D.case; D["bad"] = D.quality < D.quality.quantile(.25); B = E.boot_groups(D.group.to_numpy())
print(len(D), "masks", D.case.nunique(), "volumes; quality quartiles", D.quality.quantile([.25, .5, .75]).round(3).tolist())
for c in ["e9_self_ref", "e9n2_self_ref_n2", "e9n5_self_ref_n5", "e8_ref_agree", "e3_ens_dice", "sam2_amg_bf", "e2_s2_probe"]:
    print(c, "spot", E.spot(D, c, B), "order", E.rank(D, c, D.group))
# without the broken models (true Dice < 0.3)
D2 = D[D.quality > 0.3].copy(); D2["bad"] = D2.quality < D2.quality.quantile(.25); B2 = E.boot_groups(D2.group.to_numpy())
print("without masks below Dice 0.3:", len(D2))
for c in ["e9_self_ref", "e9n2_self_ref_n2", "e9n5_self_ref_n5", "e8_ref_agree", "e3_ens_dice", "sam2_amg_bf", "e2_s2_probe"]:
    print(c, "spot", E.spot(D2, c, B2), "order", E.rank(D2, c, D2.group))
