# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Export real stream replays for workspaces/yoel/adaptive-triage/arena.html.
Selection rule (fixed beforehand, no cherry-picking):
  For each scenario, run 40 deterministic draws (seeds 0..39) and pick the single draw
  whose final summary metrics lie closest (normalised L2 distance) to the 40-draw median.
Run from repo root: uv run workspaces/yoel/adaptive-triage/export_arena_data.py
"""
import json, pathlib, sys
import numpy as np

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
    """Simulate one stream step-by-step and emit compact per-tick trace for arena.html.
    Modes:
      arrival_noblind  : arrival order, zero unseen accepts
      worst_noblind    : worst first, zero unseen accepts
      worst_ov_noblind : worst first + scene overview after Accept, zero unseen accepts
      arrival_cut      : arrival order + learned limit
      worst_cut        : worst first + learned limit
      high_first_cut   : probe 75th percentile first + learned limit (dropped baseline)
    """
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

    use_cut = mode.endswith("_cut")
    use_ov = mode == "worst_ov_noblind"

    steps = []
    t = 0
    while True:
        t = t + 1 if t < N else t + every
        here = min(t, N)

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
            if mode.startswith("arrival"):
                i = wait[0]
            elif mode == "high_first_cut":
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
                    if j != i and grp[j] == grp[i] and j not in held_ov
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

        # Status codes:
        # 0=wait_good, 1=wait_bad, 2=accepted_good (full/auto/ov), 3=found_bad, 4=wrongly_accepted, 5=false_reject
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
                        st.append(3)
                        bad_caught += 1
                    else:
                        st.append(4)
                        acc_tot += 1
                        acc_bad += 1
                else:
                    if not said[i]:
                        st.append(2)
                        acc_tot += 1
                    else:
                        st.append(5)
            elif i in acc_ov:
                acc_tot += 1
                if bad[i]:
                    st.append(4)
                    acc_bad += 1
                else:
                    st.append(2)
            elif use_cut and (i not in held_ov) and s[i] >= cut:
                acc_tot += 1
                if bad[i]:
                    st.append(4)
                    acc_bad += 1
                else:
                    st.append(2)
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

    return {"mode": mode, "drift_at": drift_at, "steps": steps}


def pick_median_seed(make_lanes_fn, n_draws=40):
    """Fixed pre-registered rule: run seeds 0..n_draws-1 and pick the one closest to the median across lanes."""
    vecs = []
    runs = []
    for seed in range(n_draws):
        sc = make_lanes_fn(seed)
        v = []
        for ln in sc["lanes"]:
            last = ln["trace"]["steps"][-1]
            mid = ln["trace"]["steps"][min(sc["n"] - 1, len(ln["trace"]["steps"]) - 1)]
            v.extend([
                last["full"] / sc["n"],
                (last["bw"] or 0.0) / sc["n"],
                last["ab"] / max(last["acc"], 1),
                mid["bc"] / max(sc["n_bad"], 1),
                mid["q"] / sc["n"],
            ])
        vecs.append(v)
        runs.append((seed, sc))
    M = np.array(vecs, float)
    med = np.median(M, axis=0)
    iqr = np.maximum(np.quantile(M, 0.75, axis=0) - np.quantile(M, 0.25, axis=0), 1e-4)
    dists = np.linalg.norm((M - med) / iqr, axis=1)
    best_idx = int(np.argmin(dists))
    return runs[best_idx]


def build_scenarios():
    scenarios = []

    # 1. Lamella milling sequences — ALL THREE lanes with ZERO unseen accepts (what we ship on lamella!)
    m_lam = load("design")
    m_lam = m_lam[(m_lam.dataset == "lamella") & (m_lam.source != "track1")].copy()
    lam_line = m_lam.true_quality.quantile(0.25)
    g = m_lam[m_lam.source == "model_2"].reset_index(drop=True)
    g["bad"] = g.true_quality < lam_line

    def make_lamella(seed):
        rng = np.random.default_rng(seed)
        u_grps = rng.permutation(g.group.unique())
        order = np.concatenate([g.index[g.group == gr].values for gr in u_grps])
        cases = g.case.values[order].tolist()
        s = g.one.values[order] + 1e-7 * rng.random(len(g))
        b = g.bad.values[order]
        grp = g.group.values[order]
        return {
            "id": "lamella_burst",
            "title": "Lamella milling sequences (132 images, 42 scenes)",
            "subtitle": "Nothing is accepted unseen. One example stream from model_2, chosen as the draw nearest to the 40-stream average.",
            "n": len(cases),
            "n_bad": int(b.sum()),
            "drift_start": None,
            "show_drift": False,
            "cases": cases,
            "scores": [round(float(x), 3) for x in s],
            "bad": [bool(x) for x in b],
            "lanes": [
                {"label": "In arrival order", "rule": "Checks images in the order they arrive", "trace": run_trace(cases, s, b, grp, "arrival_noblind", 4, 0.10, seed + 100)},
                {"label": "Worst looking first", "rule": "Picks the lowest-scoring waiting image next", "trace": run_trace(cases, s, b, grp, "worst_noblind", 4, 0.10, seed + 100)},
                {"label": "Worst first + scene overview", "rule": "After accepting one, check matching frames together", "trace": run_trace(cases, s, b, grp, "worst_ov_noblind", 4, 0.10, seed + 100)},
            ],
        }

    s1, sc1 = pick_median_seed(make_lamella, 40)
    sc1["chosen_seed"] = s1
    scenarios.append(sc1)

    # 2. SynapseNet mid-run quality drop (real labels, step shift at frame 38 of 64)
    m_syn = load("design_outside")
    m_syn = m_syn[(m_syn.dataset == "synapse") & (m_syn.source == "track1")].copy()
    syn_line = m_syn.true_quality.quantile(0.25)
    rec_rates = m_syn.groupby("recipe").apply(lambda x: (x.true_quality < syn_line).mean(), include_groups=False)
    rec = (rec_rates - 0.25).abs().idxmin()
    gs = m_syn[m_syn.recipe == rec].reset_index(drop=True)
    gs["bad"] = gs.true_quality < syn_line
    good_ix = np.flatnonzero(~gs.bad.values)
    bad_ix = np.flatnonzero(gs.bad.values)

    def make_drift(seed):
        rng = np.random.default_rng(seed + 200)
        N2, n1 = 64, 38
        ix1 = np.where(rng.random(n1) < 0.92, rng.choice(good_ix, n1), rng.choice(bad_ix, n1))
        ix2 = np.where(rng.random(N2 - n1) < 0.80, rng.choice(bad_ix, N2 - n1), rng.choice(good_ix, N2 - n1))
        ix = np.concatenate([ix1, ix2])
        cases2 = [f"{c}_{k+1}" for k, c in enumerate(gs.case.values[ix])]
        s2 = gs.one.values[ix] + 1e-7 * rng.random(N2)
        b2 = gs.bad.values[ix]
        grp2 = np.arange(N2)
        return {
            "id": "synapse_drift",
            "title": "Sudden quality drop mid-run (64 volumes, real labels)",
            "subtitle": "Imaging degrades at image 38. One example stream (SynapseNet), chosen as the draw nearest to the 40-stream average.",
            "n": N2,
            "n_bad": int(b2.sum()),
            "drift_start": n1,
            "show_drift": True,
            "cases": cases2,
            "scores": [round(float(x), 3) for x in s2],
            "bad": [bool(x) for x in b2],
            "lanes": [
                {"label": "In arrival order", "rule": "New bad images wait behind the backlog", "trace": run_trace(cases2, s2, b2, grp2, "arrival_cut", 4, 0.10, seed + 300)},
                {"label": "Worst first + drop alert", "rule": "Surfaces bad images at once and warns when quality drops", "trace": run_trace(cases2, s2, b2, grp2, "worst_cut", 4, 0.10, seed + 300)},
                {"label": "Check high scores first (dropped)", "rule": "Tries to set an early limit; catches bad images later", "trace": run_trace(cases2, s2, b2, grp2, "high_first_cut", 4, 0.10, seed + 300)},
            ],
        }

    s2, sc2 = pick_median_seed(make_drift, 40)
    sc2["chosen_seed"] = s2
    scenarios.append(sc2)

    # 3. SynapseNet independent volumes (55 volumes, real labels)
    def make_synapse(seed):
        rng = np.random.default_rng(seed + 400)
        o3 = rng.permutation(len(gs))
        cases3 = gs.case.values[o3].tolist()
        s3 = gs.one.values[o3] + 1e-7 * rng.random(len(gs))
        b3 = gs.bad.values[o3]
        grp3 = np.arange(len(gs))
        return {
            "id": "synapse_indep",
            "title": "Independent 3D volumes (SynapseNet, 55 volumes, real labels)",
            "subtitle": "No repeated scenes; each volume is separate. One example stream, chosen as the draw nearest to the 40-stream average.",
            "n": len(cases3),
            "n_bad": int(b3.sum()),
            "drift_start": None,
            "show_drift": False,
            "cases": cases3,
            "scores": [round(float(x), 3) for x in s3],
            "bad": [bool(x) for x in b3],
            "lanes": [
                {"label": "In arrival order", "rule": "Checks volumes in the order they arrive", "trace": run_trace(cases3, s3, b3, grp3, "arrival_cut", 4, 0.10, seed + 500)},
                {"label": "Worst looking first", "rule": "Picks the lowest-scoring waiting volume next", "trace": run_trace(cases3, s3, b3, grp3, "worst_cut", 4, 0.10, seed + 500)},
                {"label": "Check high scores first (dropped)", "rule": "Tries to set an early limit; needs more checks on average", "trace": run_trace(cases3, s3, b3, grp3, "high_first_cut", 4, 0.10, seed + 500)},
            ],
        }

    s3, sc3 = pick_median_seed(make_synapse, 40)
    sc3["chosen_seed"] = s3
    scenarios.append(sc3)

    return scenarios


if __name__ == "__main__":
    out = pathlib.Path("workspaces/yoel/adaptive-triage/arena_data.json")
    data = build_scenarios()
    out.write_text(json.dumps(data, separators=(",", ":")))
    print(f"Wrote {out} ({out.stat().st_size / 1024:.1f} KB, {len(data)} scenarios)")
    for sc in data:
        print(f"  - {sc['id']} (median-nearest seed={sc['chosen_seed']}): N={sc['n']}, bad={sc['n_bad']}")
        for ln in sc["lanes"]:
            mid = ln["trace"]["steps"][min(sc["n"] - 1, len(ln["trace"]["steps"]) - 1)]
            last = ln["trace"]["steps"][-1]
            print(f"      {ln['label']:34s} @end_arr: found={mid['bc']:2d}/{sc['n_bad']} q={mid['q']:3d} | final: opened={last['full']:3d} ovs={last['ovs']:2d} found={last['bc']:2d} bad_acc={last['ab']}/{last['acc']} wait={last['bw']} drift={ln['trace']['drift_at']}")
