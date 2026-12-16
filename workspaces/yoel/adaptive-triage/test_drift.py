# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Distribution-free Rank-CUSUM drift alert check (follow-up to Test 3 after raw IQR z-score showed 72-100% false alarms).
Run from repo root: uv run workspaces/yoel/adaptive-triage/test_drift.py
"""
import sys
import numpy as np

sys.path.insert(0, "workspaces/yoel/lab-learns")
from learns import load


def eval_rank_cusum(s, drift_start, delta=0.15, h=1.5):
    C = 0.0
    trig_before, trig_after, first_after = False, False, np.nan
    for t in range(10, len(s)):
        p = (np.sum(s[:t] < s[t]) + 0.5 * np.sum(s[:t] == s[t])) / t
        C = max(0.0, C + (0.5 - p) - delta)
        if C >= h:
            if drift_start is None or t < drift_start:
                trig_before = True
            else:
                trig_after = True
                if np.isnan(first_after):
                    first_after = t - drift_start
    return trig_before, trig_after, first_after


if __name__ == "__main__":
    print(f"{'set':10s} {'h':>4s} {'stat_FA':>9s} {'shift_FA':>9s} {'shift_TD':>9s} {'shift_delay':>12s} {'burst_TD':>9s} {'burst_delay':>12s}")
    for d, k in (("design_outside", "synapse"), ("design", "vesicle"), ("design", "lamella")):
        g = load(d)
        if k == "lamella":
            g = g[(g.dataset == k) & (g.source != "track1")].copy()
            g["who"] = g.source
        else:
            g = g[(g.dataset == k) & (g.source == "track1")].copy()
            g = g[g.part.isin(["loop", "sealed"])] if d == "design" else g
            g["who"] = g.recipe
        line = {"vesicle": 0.797}.get(k, g.true_quality.quantile(0.25))
        g["bad"] = g.true_quality < line
        labs = {w: (x.one.values, x.bad.values) for w, x in g.groupby("who")}
        for h in (1.5, 1.8, 2.0):
            s_fa, sh_fa, sh_td, sh_dl, b_td, b_dl = [], [], [], [], [], []
            for t in range(100):
                rng = np.random.default_rng(t)
                for _, (s0, b0) in labs.items():
                    N = len(s0)
                    good_ix = np.flatnonzero(~b0)
                    bad_ix = np.flatnonzero(b0)
                    if len(good_ix) < 6 or len(bad_ix) < 4:
                        continue
                    o = rng.permutation(N)
                    fa, _, _ = eval_rank_cusum(s0[o], None, 0.15, h)
                    s_fa.append(fa)

                    n1 = int(0.6 * N)
                    n2 = N - n1
                    ix1 = np.where(rng.random(n1) < 0.90, rng.choice(good_ix, n1), rng.choice(bad_ix, n1))
                    ix2 = np.where(rng.random(n2) < 0.75, rng.choice(bad_ix, n2), rng.choice(good_ix, n2))
                    fa2, td2, dl2 = eval_rank_cusum(s0[np.concatenate([ix1, ix2])], n1, 0.15, h)
                    sh_fa.append(fa2)
                    sh_td.append(td2)
                    sh_dl.append(dl2)

                    n1b = N // 2
                    nb = min(8, N - n1b)
                    n3b = N - n1b - nb
                    ixb = np.concatenate([rng.choice(good_ix, n1b), rng.choice(bad_ix, nb), rng.choice(np.arange(N), n3b)])
                    _, td3, dl3 = eval_rank_cusum(s0[ixb], n1b, 0.15, h)
                    b_td.append(td3)
                    b_dl.append(dl3)
            print(f"{k:10s} {h:4.1f} {np.mean(s_fa):9.1%} {np.mean(sh_fa):9.1%} {np.mean(sh_td):9.1%} {np.nanmean(sh_dl):12.1f} {np.mean(b_td):9.1%} {np.nanmean(b_dl):12.1f}")
