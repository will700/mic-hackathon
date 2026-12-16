# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Export real deterministic stream replays (from real score tables) for workspaces/yoel/adaptive-triage/arena.html.
Run from repo root: uv run workspaces/yoel/adaptive-triage/export_arena_data.py
"""
import json, pathlib, sys
import numpy as np
import pandas as pd

sys.path.insert(0, "workspaces/yoel/lab-learns")
from learns import load

TARGET = 0.10


def fast_cut(s, bad):
    if len(s) == 0:
        return np.inf
    o = np.argsort(s)
    s2, b2 = s[o], bad[o]
    n_suf = np.arange(len(s2), 0, -1, dtype=np.float64)
    b_suf = np.cumsum(b2[::-1], dtype=np.float64)[::-1]
    ok = (b_suf + 0.5) / (n_suf + 1.0) <= TARGET + 1e-9
    idx = int(np.argmax(ok))
    return float(s2[idx]) if ok[idx] else np.inf


def run_trace(cases, s, bad, grp, mode, every=4, err_rate=0.10, seed=7):
    """Simulate one stream step-by-step and emit compact per-tick trace for arena.html."""
    rng = np.random.default_rng(seed)
    N = len(s)
    said = bad ^ (rng.random(N) < err_rate)

    asked = []
    cut = np.inf
    seen_full = {}
    acc_ov = set()
    held_ov = set()
    overviews = 0
    cusum = 0.0
    drift_at = None

    use_cut = mode in ("arrival", "worst", "naive_voi", "worst_ov_cut")
    use_ov = mode in ("worst_ov_noblind", "worst_ov_cut")

    steps = []
    t = 0
    while True:
        t = t + 1 if t < N else t + every
        here = min(t, N)

        # Rank-CUSUM drift check on newly arrived frame (when t <= N and t >= 11)
        if t <= N and t >= 11:
            hist = s[: t - 1]
            cur = s[t - 1]
            p = float((np.sum(hist < cur) + 0.5 * np.sum(hist == cur)) / (t - 1))
            cusum = max(0.0, cusum + (0.5 - p) - 0.15)
            if cusum >= 1.5 and drift_at is None:
                drift_at = t

        wait = [
            i for i in range(here)
            if i not in seen_full
            and i not in acc_ov
            and (i in held_ov or (not use_cut) or s[i] < cut)
        ]

        reviewed = None
        ov_cleared = []
        ov_held = []

        if (t % every == 0 or t > N) and wait:
            w = np.array(wait)
            if mode == "arrival":
                i = wait[0]
            elif mode == "naive_voi":
                # Pick 75th pct until cut exists, else worst
                if not np.isfinite(cut):
                    target = np.quantile(s[w], 0.75)
                    i = int(w[np.abs(s[w] - target).argmin()])
                else:
                    i = int(w[s[w].argmin()])
            else:
                i = int(w[s[w].argmin()])

            asked.append(i)
            seen_full[i] = t
            reviewed = i

            if use_cut:
                cut = fast_cut(s[asked], said[asked])

            if use_ov and not said[i]:
                same = [
                    j for j in wait
                    if j != i and grp[j] == grp[i] and j not in held_ov and ((not use_cut) or s[j] < cut)
                ]
                if same:
                    overviews += 1
                    for j in same:
                        if bad[j]:
                            if rng.random() < 0.70:
                                held_ov.add(j)
                                ov_held.append(j)
                            else:
                                acc_ov.add(j)
                                ov_cleared.append(j)
                        else:
                            if rng.random() < 0.05:
                                held_ov.add(j)
                                ov_held.append(j)
                            else:
                                acc_ov.add(j)
                                ov_cleared.append(j)
        elif t > N:
            break

        # Compact status array for all arrived frames 0..here-1:
        # 0=wait_good, 1=wait_bad, 2=full_good_ok, 3=full_bad_caught, 4=full_bad_missed,
        # 5=auto_good, 6=auto_bad, 7=ov_good, 8=ov_bad, 9=full_good_false_rej
        st = []
        bad_caught = 0
        bad_wait_sum = 0
        bad_wait_n = 0
        acc_tot = 0
        acc_bad = 0
        q_now = 0
        for i in range(here):
            if i in seen_full:
                if bad[i]:
                    bad_wait_sum += seen_full[i] - i - 1
                    bad_wait_n += 1
                    if said[i]:
                        st.append(3)  # bad caught!
                        bad_caught += 1
                    else:
                        st.append(4)  # bad missed in full review
                        acc_tot += 1
                        acc_bad += 1
                else:
                    if not said[i]:
                        st.append(2)
                        acc_tot += 1
                    else:
                        st.append(9)
            elif i in acc_ov:
                acc_tot += 1
                if bad[i]:
                    st.append(8)
                    acc_bad += 1
                else:
                    st.append(7)
            elif use_cut and (i not in held_ov) and s[i] >= cut:
                acc_tot += 1
                if bad[i]:
                    st.append(6)
                    acc_bad += 1
                else:
                    st.append(5)
            else:
                q_now += 1
                st.append(1 if bad[i] else 0)

        steps.append({
            "t": t,
            "here": here,
            "q": q_now,
            "rev": reviewed,
            "ov_c": ov_cleared,
            "ov_h": ov_held,
            "full": len(seen_full),
            "ovs": overviews,
            "bc": bad_caught,
            "bw": round(bad_wait_sum / max(bad_wait_n, 1), 1) if bad_wait_n else None,
            "acc": acc_tot,
            "ab": acc_bad,
            "drift": drift_at is not None and t >= drift_at,
            "st": st,
        })

    return {
        "mode": mode,
        "drift_at": drift_at,
        "steps": steps,
    }


def build_scenarios():
    scenarios = []

    # 1. Lamella milling sequences (realistic burst, 3 given models -> pick model_2, typical ~25% bad, 132 images, 42 scenes)
    m_lam = load("design")
    m_lam = m_lam[(m_lam.dataset == "lamella") & (m_lam.source != "track1")].copy()
    lam_line = m_lam.true_quality.quantile(0.25)
    g = m_lam[m_lam.source == "model_2"].reset_index(drop=True)
    g["bad"] = g.true_quality < lam_line
    rng = np.random.default_rng(12)
    u_grps = rng.permutation(g.group.unique())
    order = np.concatenate([g.index[g.group == gr].values for gr in u_grps])
    cases = g.case.values[order].tolist()
    s = g.one.values[order] + 1e-7 * rng.random(len(g))
    b = g.bad.values[order]
    grp = g.group.values[order]
    scenarios.append({
        "id": "lamella_burst",
        "title": "Lamella milling sequences (model_2, 132 images)",
        "subtitle": "Images arrive scene by scene (42 milling sequences). One review every 4 arrivals; 10% human slip rate.",
        "n": len(cases),
        "n_bad": int(b.sum()),
        "drift_start": None,
        "cases": cases,
        "scores": [round(float(x), 3) for x in s],
        "bad": [bool(x) for x in b],
        "lanes": [
            {"label": "Arrival order", "rule": "First in, first out + learned limit", "trace": run_trace(cases, s, b, grp, "arrival", 4, 0.10, 7)},
            {"label": "Worst first", "rule": "Lowest score next + learned limit", "trace": run_trace(cases, s, b, grp, "worst", 4, 0.10, 7)},
            {"label": "Worst first + Scene overview", "rule": "Zero unseen accepts: after Accept, check same-scene thumbnails in one press", "trace": run_trace(cases, s, b, grp, "worst_ov_noblind", 4, 0.10, 7)},
        ],
    })

    # 2. SynapseNet mid-run microscope drift (real labels, step-shift at frame 35 of 60)
    m_syn = load("design_outside")
    m_syn = m_syn[(m_syn.dataset == "synapse") & (m_syn.source == "track1")].copy()
    syn_line = m_syn.true_quality.quantile(0.25)
    rec_rates = m_syn.groupby("recipe").apply(lambda x: (x.true_quality < syn_line).mean(), include_groups=False)
    rec = (rec_rates - 0.25).abs().idxmin()
    gs = m_syn[m_syn.recipe == rec].reset_index(drop=True)
    gs["bad"] = gs.true_quality < syn_line

    rng2 = np.random.default_rng(104)
    good_ix = np.flatnonzero(~gs.bad.values)
    bad_ix = np.flatnonzero(gs.bad.values)
    N2, n1 = 64, 38
    ix1 = np.where(rng2.random(n1) < 0.92, rng2.choice(good_ix, n1), rng2.choice(bad_ix, n1))
    ix2 = np.where(rng2.random(N2 - n1) < 0.80, rng2.choice(bad_ix, N2 - n1), rng2.choice(good_ix, N2 - n1))
    ix = np.concatenate([ix1, ix2])
    cases2 = [f"{c}_{k+1}" for k, c in enumerate(gs.case.values[ix])]
    s2 = gs.one.values[ix] + 1e-7 * rng2.random(N2)
    b2 = gs.bad.values[ix]
    grp2 = np.arange(N2)
    scenarios.append({
        "id": "synapse_drift",
        "title": "Mid-run microscope drift (SynapseNet, shift at frame 38)",
        "subtitle": "Real labels. First 38 volumes are mostly good; at frame 38 quality drops sharply. Worst-first catches post-drift failures immediately while Rank-CUSUM fires an alert.",
        "n": N2,
        "n_bad": int(b2.sum()),
        "drift_start": n1,
        "cases": cases2,
        "scores": [round(float(x), 3) for x in s2],
        "bad": [bool(x) for x in b2],
        "lanes": [
            {"label": "Arrival order", "rule": "First in, first out (drift waits behind backlog)", "trace": run_trace(cases2, s2, b2, grp2, "arrival", 4, 0.10, 11)},
            {"label": "Worst first + Drift alert", "rule": "Lowest score next + Rank-CUSUM (h = 1.5)", "trace": run_trace(cases2, s2, b2, grp2, "worst", 4, 0.10, 11)},
            {"label": "Naive threshold-probing VoI", "rule": "Probes 75th percentile first to open a limit (dropped)", "trace": run_trace(cases2, s2, b2, grp2, "naive_voi", 4, 0.10, 11)},
        ],
    })

    # 3. SynapseNet (outside microscope, real labels, 55 volumes, random arrival)
    rng3 = np.random.default_rng(33)
    o3 = rng3.permutation(len(gs))
    cases3 = gs.case.values[o3].tolist()
    s3 = gs.one.values[o3] + 1e-7 * rng3.random(len(gs))
    b3 = gs.bad.values[o3]
    grp3 = np.arange(len(gs))
    scenarios.append({
        "id": "synapse_indep",
        "title": "SynapseNet tomograms (another microscope, real labels, 55 volumes)",
        "subtitle": "Independent 3D volumes with no shared scenes. Worst-first catches bad masks faster and beats naive threshold-probing VoI.",
        "n": len(cases3),
        "n_bad": int(b3.sum()),
        "drift_start": None,
        "cases": cases3,
        "scores": [round(float(x), 3) for x in s3],
        "bad": [bool(x) for x in b3],
        "lanes": [
            {"label": "Arrival order", "rule": "First in, first out + learned limit", "trace": run_trace(cases3, s3, b3, grp3, "arrival", 4, 0.10, 19)},
            {"label": "Worst first", "rule": "Lowest score next + learned limit", "trace": run_trace(cases3, s3, b3, grp3, "worst", 4, 0.10, 19)},
            {"label": "Naive threshold-probing VoI", "rule": "Probes 75th percentile first (slower & riskier on noisy scores)", "trace": run_trace(cases3, s3, b3, grp3, "naive_voi", 4, 0.10, 19)},
        ],
    })

    return scenarios


if __name__ == "__main__":
    out = pathlib.Path("workspaces/yoel/adaptive-triage/arena_data.json")
    data = build_scenarios()
    out.write_text(json.dumps(data, separators=(",", ":")))
    print(f"Wrote {out} ({out.stat().st_size / 1024:.1f} KB, {len(data)} scenarios)")
    for sc in data:
        print(f"  - {sc['id']}: N={sc['n']}, bad={sc['n_bad']}")
        for ln in sc["lanes"]:
            last = ln["trace"]["steps"][-1]
            print(f"      {ln['label']:30s} full={last['full']:3d} ovs={last['ovs']:2d} bad_caught={last['bc']:2d} avg_bad_wait={last['bw']} acc_bad={last['ab']}/{last['acc']} drift_at={ln['trace']['drift_at']}")
