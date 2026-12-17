# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-learn", "scikit-image", "tifffile", "imagecodecs"]
# ///
"""Checks for the judge v7 candidate (`judge_v7_zero_nn.py`), on 6 lamella `look` images and the 2 labelled placenta volumes.

1. Its copies of the EM-3, EM-4 and 5C functions give exactly the answers of the originals in error_maps_zero_nn.py / prioritization_v6.py.
2. Its ranks, qualities and reasons equal judge v6 (no model files) for lamella with 1, 2, 3 and 4 masks; only the maps differ, and only for 1 or 3.
3. On the labelled placenta volumes passed as `object="other"`, it gives v6's placenta ranks (the 5C guard fires).
Never opens the lamella holdout. Usage: uv run shared/night2/test_judge_v7.py
"""
from __future__ import annotations

import csv
import pathlib
import sys

import numpy as np
import tifffile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import guards  # noqa: E402
import error_maps_zero_nn as EM  # noqa: E402
import prioritization_v6 as PR  # noqa: E402
import judge_v7_zero_nn as V7  # noqa: E402
j6 = V7.j6


def main():
    split = guards.load_lamella_split()
    seq_of = guards.lamella_seq_map()
    half_of = {r["sequence"]: r["half"] for r in csv.DictReader(open(REPO / "workspaces/fred/failures/split.csv"))}
    ids = sorted(i for i in split["dev"] if half_of[seq_of[i]] == "look")[::11][:6]
    guards.assert_no_holdout(ids, "test_judge_v7")
    rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    keys = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}
    n_ok = 0
    for iid in ids:
        r, k = rows[iid], keys[iid]
        raw = tifffile.imread(REPO / "data/fibsem" / r["image"])
        inv = {k[c]: f"label_{c}" for c in ("A", "B", "C", "D")}
        ms = [tifffile.imread(REPO / "data/fibsem" / r[inv[n]]).astype(np.uint8) for n in ("model_1", "model_2", "model_3", "proofread")]
        img_n, ms_h, _, _ = j6._prepare(raw, ms[:3], down=2, binary=False, iqr_norm=False)
        img_q, _, _, _ = j6._prepare(raw, ms[:3], down=2, binary=False, iqr_norm=True)
        a = V7.lamella_em3_tiered_map(img_n, ms_h[0], **V7.EM3)
        b = EM.lamella_em3_tiered_map(img_n, ms_h[0], **V7.EM3)
        assert np.array_equal(a, b), "EM-3 copy differs"
        for x, y in zip(V7.lamella_em4_shared_map(img_q, ms_h, V7.EM4_W), EM.lamella_em4_shared_map(img_q, ms_h, V7.EM4_W)):
            assert np.array_equal(x, y), "EM-4 copy differs"
        for n in (1, 2, 3, 4):
            o6 = j6.judge_v6_no_models(raw, ms[:n], object="lamella")
            o7 = V7.judge_v7_zero_nn(raw, ms[:n], object="lamella")
            assert o6["why"] == o7["why"]
            for m6, m7 in zip(o6["masks"], o7["masks"]):
                assert m6["rank_score"] == m7["rank_score"] and m6["quality"] == m7["quality"] and m6["pillars"] == m7["pillars"]
                same_map = np.array_equal(np.asarray(m6["map"]), np.asarray(m7["map"]))
                assert same_map == (n in (2, 4)), f"map change for n={n}: {not same_map}"
                assert np.asarray(m7["map"]).shape == ms[0].shape
        # a copy among 3 masks: 2 distinct -> v6 maps kept
        o7c = V7.judge_v7_zero_nn(raw, [ms[0], ms[1], ms[0]], object="lamella")
        assert np.array_equal(np.asarray(o7c["masks"][0]["map"]), np.asarray(o7c["masks"][2]["map"]))
        n_ok += 1
    print(f"lamella: {n_ok}/{len(ids)} images: copies identical, ranks/qualities/reasons equal v6, maps changed only for 1 and 3 masks")

    from zero_nn_3d import load_3d_cases, read_vol_norm, read_mask_bool
    for c in load_3d_cases("placenta", "labelled", smoke=False):
        img = read_vol_norm(c["image"], down=2)
        mb = [read_mask_bool(p, down=2, shape=img.shape) for p in c["cands"]]
        f7, _ = V7.is_one_sided_subset_pool(mb, V7._PRIO_CFG)
        fo, _ = PR.is_one_sided_subset_pool(mb, PR.LOCKED_CONFIG)
        assert f7 == fo
        o7 = V7.judge_v7_zero_nn(img, mb, object="other")
        op = j6.judge_v6_no_models(img, mb, object="placenta")
        assert [m["rank_score"] for m in o7["masks"]] == [m["rank_score"] for m in op["masks"]]
        print(f"placenta {pathlib.Path(c['gt']).name}: guard fired={f7}; v7(other) ranks == v6(placenta) ranks")
    print("ALL PASS")


if __name__ == "__main__":
    main()
