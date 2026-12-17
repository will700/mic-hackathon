# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "tifffile", "scikit-learn"]
# ///
"""Calibrate EM-3's Red>=0.5 overlay threshold strictly on lamella `look`, single-shot check on locked `check`.

Motivation: EM-3 (`tiered_phys_strict`) passed all ranking gates (`Top-3 9.5% -> 47.1%`, `AP 0.077 -> 0.154`,
`R@10% 85.4% -> 94.8%`), but its `Red >= 0.5` area shrank to 0.2% of pixels (6.9% recall vs 84.3% baseline).
A strictly increasing power remap `emap ** gamma` (gamma in (0, 1]) preserves pixel ranking (AP/AUROC/R@K)
while calibrating where the 0.5 red-overlay threshold sits.

Strict discipline:
  - Screen gamma ONLY on Fred's `look` half (zero holdout, zero `check`).
  - Pick the single `look` winner (best Red F1 with Red Area <= 4.5%).
  - Evaluate that ONE winner once on locked `check`.
"""
from __future__ import annotations

import csv
import pathlib
import sys
import time

import numpy as np
import tifffile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
for p in (HERE, REPO / "workspaces/yoel/judge-audit"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import eval_errormaps as EEM  # noqa: E402
import guards  # noqa: E402
import judge_v6 as j6  # noqa: E402
from judge_v7_zero_nn import EM3, lamella_em3_tiered_map  # noqa: E402

GAMMAS = [1.00, 0.85, 0.75, 0.65, 0.60, 0.55, 0.50, 0.45, 0.40, 0.35]
OUT_MD = HERE / "out_em3_red_calibration.md"


def _eval_split(ids: list[str], gammas: list[float], data_rows: dict, key_rows: dict, seq_of: dict, fast_red_only: bool = False) -> dict[float, dict]:
    by_g = {g: [] for g in gammas}
    for iid in ids:
        r, k = data_rows[iid], key_rows[iid]
        raw = tifffile.imread(REPO / "data/fibsem" / r["image"])
        inv = {k[c]: f"label_{c}" for c in ("A", "B", "C", "D")}
        ms3 = [tifffile.imread(REPO / "data/fibsem" / r[inv[nm]]).astype(np.uint8) for nm in ("model_1", "model_2", "model_3")]
        truth = tifffile.imread(REPO / "data/fibsem" / r[inv["proofread"]]).astype(np.uint8)
        img_n, ms_h, _, full_sh = j6._prepare(raw, ms3, down=2, binary=False, iqr_norm=False)
        sq = seq_of[iid]
        for m_h, m_full in zip(ms_h, ms3):
            wr = m_full != truth
            n_wr = int(wr.sum())
            base_map = j6._back(lamella_em3_tiered_map(img_n, m_h, **EM3), 2, full_sh).astype(np.float32)
            sc0 = EEM.score_error_map(base_map, wr)
            for g in gammas:
                em = base_map if g == 1.0 else np.power(np.clip(base_map, 0.0, 1.0), g).astype(np.float32)
                if fast_red_only and g != 1.0:
                    sc = dict(sc0)
                    red = em >= 0.5
                    n_red = int(red.sum())
                    tp = int((red & wr).sum())
                    sc["red_area"] = float(n_red / em.size)
                    sc["red_prec"] = float(tp / n_red) if n_red else 0.0
                    sc["red_rec"] = float(tp / n_wr) if n_wr else 0.0
                    sc["red_f1"] = (2 * sc["red_prec"] * sc["red_rec"] / (sc["red_prec"] + sc["red_rec"])) if (sc["red_prec"] + sc["red_rec"]) > 0 else 0.0
                else:
                    sc = sc0 if g == 1.0 else EEM.score_error_map(em, wr)
                sc["top3_hit"] = EEM.region_top3_hit(em, wr)
                sc["sec"] = 0.0
                sc["group"] = sq
                by_g[g].append(sc)
    return {g: EEM.summarize(v) for g, v in by_g.items()}


def main():
    t0 = time.time()
    split = guards.load_lamella_split()
    seq_of = guards.lamella_seq_map()
    half_of = {r["sequence"]: r["half"] for r in csv.DictReader(open(REPO / "workspaces/fred/failures/split.csv"))}
    data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}

    look_ids = sorted([i for i in split["dev"] if half_of[seq_of[i]] == "look"])
    check_ids = sorted([i for i in split["dev"] if half_of[seq_of[i]] == "check"])
    guards.assert_no_holdout(look_ids + check_ids, "EM3_RED_CAL")

    print(f"Screening {len(GAMMAS)} gammas on look ({len(look_ids)} images)...", flush=True)
    look_res = _eval_split(look_ids, GAMMAS, data_rows, key_rows, seq_of, fast_red_only=True)

    # Pick best Red F1 on look with Red Area <= 4.5% (baseline 5-px band is 3.1%)
    eligible = [g for g in GAMMAS if look_res[g]["red_area"] <= 0.045]
    best_g = max(eligible, key=lambda g: look_res[g]["red_f1"])

    print(f"Look winner: gamma={best_g:.2f} (Red F1={look_res[best_g]['red_f1']:.3f}, Area={100*look_res[best_g]['red_area']:.2f}%). Checking ONCE on locked check ({len(check_ids)} images)...", flush=True)
    check_res = _eval_split(check_ids, [1.00, best_g], data_rows, key_rows, seq_of, fast_red_only=False)

    lines = [
        "# EM-3 Red-Overlay Calibration (Monotone Power Remap `emap ** gamma`)",
        "",
        f"Runtime: `{time.time() - t0:.1f}s` | Screened strictly on `look` ({len(look_ids)} imgs), single-shot checked on locked `check` ({len(check_ids)} imgs). Zero holdout.",
        "",
        "## `look` Screening Table",
        "| gamma | AP | AUROC | R@10% | Red>=0.5 Area | Red Prec | Red Rec | Red F1 | Top-3 Hit |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for g in GAMMAS:
        m = look_res[g]
        star = " **<-- look winner**" if g == best_g else ""
        lines.append(
            f"| {g:.2f}{star} | {m['ap']:.3f} | {m['auroc']:.3f} | {100*m['r10']:.1f}% | "
            f"{100*m['red_area']:.2f}% | {100*m['red_prec']:.1f}% | {100*m['red_rec']:.1f}% | {m['red_f1']:.3f} | {100*m['top3_hit']:.1f}% |"
        )

    lines += [
        "",
        f"## Locked `check` Single-Shot Verification (winner `gamma={best_g:.2f}` vs uncalibrated `gamma=1.00`)",
        "| Variant | AP | AUROC | R@10% | Red>=0.5 Area | Red Prec | Red Rec | Red F1 | Top-3 Hit |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for g, name in [(1.00, "EM-3 uncalibrated (`gamma=1.00`)"), (best_g, f"EM-3 calibrated (`gamma={best_g:.2f}`)")]:
        m = check_res[g]
        lines.append(
            f"| {name} | {m['ap']:.3f} | {m['auroc']:.3f} | {100*m['r10']:.1f}% | "
            f"{100*m['red_area']:.2f}% | {100*m['red_prec']:.1f}% | {100*m['red_rec']:.1f}% | {m['red_f1']:.3f} | {100*m['top3_hit']:.1f}% |"
        )

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    main()
