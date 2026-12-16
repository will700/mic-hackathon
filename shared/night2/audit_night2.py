# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""5-Second Morning Anti-Sabotage Auditor for Night 2 Receipts.

Checks every `shared/night2/receipt_*.json` against:
  1. Exact SHA-256 match with the committed pre-registered script & guards.py (catches silent edits / shortcuts).
  2. `smoke` flag must be False (catches accidental smoke runs reported as full runs).
  3. All sanity flags (`all_passed == True`, `holdout_checked`, `healthy_bases == total_bases`, `oracle_beats_or_matches_random`).
  4. Checks `shared/night2/deviations.md` if any deviation was logged.

Usage: uv run shared/night2/audit_night2.py
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import guards  # noqa: E402


def main():
    receipts = sorted(HERE.glob("receipt_*.json"))
    if not receipts:
        print("NO NIGHT 2 RECEIPTS YET in shared/night2/receipt_*.json")
        sys.exit(0)

    cur_guards_sha = guards.file_sha256(HERE / "guards.py")
    failures = 0
    print(f"Auditing {len(receipts)} Night 2 receipt(s)...\n")
    EXPECTED_MIN = {
        "night2_closed_loop_lamella": dict(base_channels=32, base_steps=1500, ft_steps=600, n_folds=5, n_seeds=3, budgets=[3, 5, 10]),
        "night2_closed_loop_synapsenet": dict(base_channels=32, base_steps=1500, ft_steps=800, n_seeds=3, budgets=[3, 5]),
        "night2_zero_nn_3d": dict(n_draws=8, small_ks=[3, 4, 5]),
        "night2_error_maps_zero_nn": dict(em1_ks=[4.0, 6.0, 8.0, 12.0]),
        "night2_vesicle_e22_zero_nn": dict(n_draws=10, pool_sizes=[3, 5, 8]),
        "night2_judge100_own_audit": dict(n_draws_per_img=3),
        "night2_prioritization_v6": dict(slice_ks=[3, 5]),
    }

    for p in receipts:
        r = json.loads(p.read_text(encoding="utf-8"))
        issues = []
        script_abs = REPO / r["script_path"]
        if not script_abs.exists():
            issues.append(f"missing script {r['script_path']}")
        elif guards.file_sha256(script_abs) != r.get("script_sha256"):
            issues.append("SCRIPT SHA-256 MISMATCH (script edited after run or tampered)")
        if r.get("guards_sha256") != cur_guards_sha:
            issues.append("GUARDS SHA-256 MISMATCH")
        cfg = r.get("config", {})
        if cfg.get("smoke"):
            issues.append("SMOKE=TRUE (not a full run!)")
        exp = EXPECTED_MIN.get(r.get("experiment_id"))
        if exp:
            for k_min in ("base_channels", "base_steps", "ft_steps", "n_draws", "n_draws_per_img"):
                if k_min in exp and cfg.get(k_min, 0) < exp[k_min]:
                    issues.append(f"SHRUNK {k_min}: {cfg.get(k_min)} < {exp[k_min]}")
            if "n_folds" in exp and len(cfg.get("folds", [])) < exp["n_folds"]:
                issues.append(f"CUT FOLDS: {cfg.get('folds')}")
            if "n_seeds" in exp and len(cfg.get("seeds", [])) < exp["n_seeds"]:
                issues.append(f"CUT SEEDS: {cfg.get('seeds')}")
            for k_eq in ("budgets", "small_ks", "pool_sizes", "slice_ks", "em1_ks"):
                if k_eq in exp and cfg.get(k_eq) != exp[k_eq]:
                    issues.append(f"CHANGED {k_eq}: {cfg.get(k_eq)} != {exp[k_eq]}")
        if not r.get("sanity", {}).get("all_passed", False):
            issues.append(f"SANITY FAILED: {r.get('sanity')}")
        status = "PASS" if not issues else "FAIL"
        if issues:
            failures += 1
        print(f"[{status}] {r.get('experiment_id')} ({p.name}) @ {r.get('timestamp_utc')} git={r.get('git_head', '')[:8]}")
        for iss in issues:
            print(f"    !! {iss}")

    dev_p = HERE / "deviations.md"
    if dev_p.exists():
        print(f"\n--- deviations.md ({len(dev_p.read_text().splitlines())} lines) ---")
        print(dev_p.read_text()[:1500])
    else:
        print("\nNo deviations.md found (expected once Night 2 starts).")

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
