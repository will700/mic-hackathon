# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Phase 1 Tests 1-3: Blocking-outlier re-check, guarded scene canary, and online drift promotion.
Plan fixed in PLAN.md. Run from repo root: uv run workspaces/yoel/adaptive-triage/test_streaming.py
"""
import sys, time
import numpy as np
import pandas as pd

sys.path.insert(0, "workspaces/yoel/lab-learns")
from learns import load, cut_of

TARGET = 0.10


def fast_cut(s, bad):
    """Vectorized equivalent of learns.cut_of(s, bad, careful=True): O(n log n) instead of O(n^2)."""
    if len(s) == 0:
        return np.inf
    o = np.argsort(s)
    s2 = s[o]
    b2 = bad[o]
    n_suf = np.arange(len(s2), 0, -1, dtype=np.float64)
    b_suf = np.cumsum(b2[::-1], dtype=np.float64)[::-1]
    ok = (b_suf + 0.5) / (n_suf + 1.0) <= TARGET + 1e-9
    idx = int(np.argmax(ok))
    return float(s2[idx]) if ok[idx] else np.inf


def ci95(arr):
    return f"{np.nanquantile(arr, 0.025):+.1%} to {np.nanquantile(arr, 0.975):+.1%}"


def ci95_num(arr):
    return f"{np.nanquantile(arr, 0.025):+.1f} to {np.nanquantile(arr, 0.975):+.1f}"


# =============================================================================
# TEST 1: Blocking-Outlier Re-check (Independent streams)
# =============================================================================
def stream_recheck(s, bad, mode, every, err_rate, persistent_frac, rng):
    """
    mode:
      'worst'        : plain worst-first baseline
      'recheck_m3'   : if flipping 1 suspicious high-score BAD clears >=3 waiting, re-check it once
      'recheck_m5'   : same, M=5
      'recheck_m3_strict': same M=3, and require >=3 confirmed good below it (stricter outlier)
    """
    N = len(s)
    # Persistent errors: image is genuinely confusing so human repeats the mistake on re-check
    is_persistent = rng.random(N) < (err_rate * persistent_frac)
    transient_rate = err_rate * (1.0 - persistent_frac) / max(1.0 - err_rate * persistent_frac, 1e-9)

    def ask_human(idx):
        if is_persistent[idx]:
            return bool(not bad[idx])
        return bool(bad[idx] ^ (rng.random() < transient_rate))

    asked = []
    said_map = {}      # idx -> current human verdict (True=bad, False=good)
    rechecked = set()  # indices already re-checked once
    cut = np.inf
    queue = []
    seen = {}
    rechecks_done = 0
    total_clicks = 0
    t = 0

    def recompute_cut():
        if not asked:
            return np.inf
        sa = np.array([s[i] for i in asked])
        ba = np.array([said_map[i] for i in asked], dtype=bool)
        return fast_cut(sa, ba)

    while True:
        if t < N:
            t += 1
        else:
            t += every
        here = min(t, N)
        left = [i for i in range(here) if i not in seen]
        wait = [i for i in left if s[i] < cut]
        if t <= N:
            queue.append(len(wait))

        if (t % every == 0 or t > N) and wait:
            w = np.array(wait)
            did_recheck = False

            if mode.startswith("recheck"):
                min_clear = 5 if "m5" in mode else 3
                min_good_below = 3 if "strict" in mode else 2
                # Find any previously-marked BAD item that:
                # 1) has not been rechecked yet
                # 2) has >= min_good_below confirmed GOOD items with score < its score (it's a high-score surprise!)
                # 3) flipping it to GOOD would lower `cut` and immediately clear >= min_clear waiting items
                good_scores = [s[i] for i in asked if not said_map[i]]
                if len(good_scores) >= min_good_below:
                    good_scores_arr = np.array(good_scores)
                    sa = np.array([s[i] for i in asked])
                    ba = np.array([said_map[i] for i in asked], dtype=bool)
                    best_k, best_cleared = None, 0
                    for pos, idx in enumerate(asked):
                        if not ba[pos] or idx in rechecked:
                            continue
                        if np.sum(good_scores_arr < sa[pos]) < min_good_below:
                            continue
                        ba_flip = ba.copy()
                        ba_flip[pos] = False
                        c_new = fast_cut(sa, ba_flip)
                        if c_new < cut:
                            cleared = int(np.sum((s[w] >= c_new) & (s[w] < cut)))
                            if cleared >= min_clear and cleared > best_cleared:
                                best_cleared, best_k = cleared, idx
                    if best_k is not None:
                        rechecked.add(best_k)
                        rechecks_done += 1
                        total_clicks += 1
                        said_map[best_k] = ask_human(best_k)
                        cut = recompute_cut()
                        did_recheck = True

            if not did_recheck:
                i = int(w[s[w].argmin()])
                asked.append(i)
                seen[i] = t
                said_map[i] = ask_human(i)
                total_clicks += 1
                cut = recompute_cut()
        elif t > N:
            break

    acc = [i for i in range(N) if i not in seen]
    late = [seen[i] - i - 1 for i in seen if bad[i]]
    return (
        np.mean(queue) / N,
        total_clicks / N,
        len(acc),
        int(bad[acc].sum()),
        np.mean(late) / N if late else np.nan,
        rechecks_done / N,
    )


def run_test1(draws=120):
    print("\n" + "=" * 90)
    print("TEST 1: BLOCKING-OUTLIER RE-CHECK (1 answer / 4 arrivals)")
    print("=" * 90)
    modes = ("worst", "recheck_m3", "recheck_m5", "recheck_m3_strict")
    for err_rate, pfrac in ((0.10, 0.0), (0.10, 0.5), (0.20, 0.0), (0.20, 0.5)):
        print(f"\n--- Human error = {err_rate:.0%}, persistent fraction = {pfrac:.0%} ---")
        print(f"{'set':10s} {'mode':18s} {'avg_q':>7s} {'clicks':>7s} {'d_clicks (95% CI)':>22s} {'bad_acc':>8s} {'d_bad':>7s} {'bad_wait':>9s} {'rechk':>6s}")
        for d, k in (("design_outside", "synapse"), ("design_mito", "mito"), ("design", "vesicle"), ("design", "placenta")):
            g = load(d)
            g = g[(g.dataset == k) & (g.source == "track1")]
            g = g[g.part.isin(["loop", "sealed"])] if d == "design" else g
            line = {"vesicle": 0.797, "placenta": 0.835}.get(k, g.true_quality.quantile(0.25))
            S = g.pivot(index="case", columns="recipe", values="one")
            B = g.pivot(index="case", columns="recipe", values="true_quality")
            Q = B < line
            n = len(S)
            T = np.zeros((draws, len(modes), 6))
            for t in range(draws):
                rng = np.random.default_rng(t)
                ix = rng.choice(n, n)
                jit = 1e-7 * rng.random(n)
                for j, mode in enumerate(modes):
                    X = []
                    for r in S:
                        s, b = S[r].values[ix] + jit, Q[r].values[ix]
                        X.append(stream_recheck(s, b, mode, 4, err_rate, pfrac, np.random.default_rng(t * 97 + 13)))
                    X = np.array(X, float)
                    T[t, j] = [
                        X[:, 0].mean(),
                        X[:, 1].mean(),
                        X[:, 3].sum() / max(X[:, 2].sum(), 1),
                        np.nanmean(X[:, 4]),
                        X[:, 5].mean(),
                        X[:, 2].sum(),
                    ]
            for j, mode in enumerate(modes):
                m = np.nanmean(T[:, j], axis=0)
                dc = ci95(T[:, j, 1] - T[:, 0, 1]) if j else "baseline"
                db = f"{(m[2] - np.nanmean(T[:, 0, 2])):+.1%}" if j else "-"
                print(f"{k:10s} {mode:18s} {m[0]:7.1%} {m[1]:7.1%} {dc:>22s} {m[2]:8.1%} {db:>7s} {m[3]:9.1%} {m[4]:6.1%}", flush=True)


# =============================================================================
# TEST 2: Guarded Scene Canary (Lamella 132 dev images, 42 scenes)
# =============================================================================
def stream_scene_canary(s, bad, grp, rule, every, err_rate, rng):
    """
    Rules:
      arrival            : FIFO, threshold only
      worst              : worst score first, threshold only
      canary_1           : worst waiting frame of largest waiting scene (>=2); 1 good clears scene
      canary_1_floor     : same, but only clears scene if canary score >= 25th pct of seen scores
      canary_1_scoregate : same, and only clears frames in that scene with score >= canary score
      canary_2           : for scenes with >=3 waiting (or future frames), require 2 good frames before clearing
      canary_2_scoregate : require 2 good frames (worst + 2nd-worst), clear frames >= 2nd-worst (or min of 2)
    """
    N = len(s)
    said = bad ^ (rng.random(N) < err_rate)
    asked, cut = [], np.inf
    seen = {}
    # scene_good[g] = list of scores of confirmed-good frames in scene g
    scene_good = {}
    scene_bad = set()
    queue = []
    t = 0

    def is_scene_cleared(idx):
        if rule in ("arrival", "worst"):
            return False
        g = grp[idx]
        if g in scene_bad:
            return False
        gs = scene_good.get(g, [])
        if not gs:
            return False
        if rule == "canary_1":
            return len(gs) >= 1
        if rule == "canary_1_floor":
            return len(gs) >= 1  # floor checked when adding to scene_good
        if rule == "canary_1_scoregate":
            return len(gs) >= 1 and s[idx] >= min(gs)
        if rule == "canary_2":
            return len(gs) >= 2
        if rule == "canary_2_scoregate":
            return len(gs) >= 2 and s[idx] >= min(gs)
        return False

    while True:
        if t < N:
            t += 1
        else:
            t += every
        here = min(t, N)
        wait = [i for i in range(here) if i not in seen and s[i] < cut and not is_scene_cleared(i)]
        if t <= N:
            queue.append(len(wait))

        if (t % every == 0 or t > N) and wait:
            w = np.array(wait)
            if rule == "arrival":
                i = wait[0]
            elif rule == "worst":
                i = int(w[s[w].argmin()])
            else:
                # Find largest waiting scene with >= 2 waiting frames (or >= 1 if canary_2 already has 1 good & >= 2 wait)
                grps_w = grp[w]
                uniq, cnts = np.unique(grps_w, return_counts=True)
                # Filter out scenes already marked bad (don't prioritize them as canaries; worst-first will handle bad frames)
                cand_mask = np.array([(cnts[k] >= 2) and (uniq[k] not in scene_bad) for k in range(len(uniq))])
                if cand_mask.any():
                    best_pos = np.argmax(cnts * cand_mask)
                    top_g = uniq[best_pos]
                    cand = w[grps_w == top_g]
                    i = int(cand[s[cand].argmin()])  # conservative canary: worst-scoring waiting frame in that scene
                else:
                    i = int(w[s[w].argmin()])

            asked.append(i)
            seen[i] = t
            if said[i]:
                scene_bad.add(grp[i])
            else:
                # Check floor if canary_1_floor
                if rule == "canary_1_floor":
                    if s[i] >= np.quantile(s[:here], 0.25):
                        scene_good.setdefault(grp[i], []).append(s[i])
                else:
                    scene_good.setdefault(grp[i], []).append(s[i])
            cut = fast_cut(s[asked], said[asked])
        elif t > N:
            break

    acc = [i for i in range(N) if i not in seen]
    late = [seen[i] - i - 1 for i in seen if bad[i]]
    return np.mean(queue) / N, len(asked) / N, len(acc), int(bad[acc].sum()), np.mean(late) / N if late else np.nan


def run_test2(draws=100):
    print("\n" + "=" * 90)
    print("TEST 2: GUARDED SCENE CANARY ON LAMELLA (132 dev images, 42 scenes, 1 ans / 4 arr, 10% err)")
    print("=" * 90)
    m_all = load("design")
    m_all = m_all[m_all.dataset == "lamella"].copy()
    rules = ("arrival", "worst", "canary_1", "canary_1_floor", "canary_1_scoregate", "canary_2", "canary_2_scoregate")

    for label, sub in (("3 given models alone", m_all[m_all.source != "track1"]), ("8 own models alone", m_all[m_all.source == "track1"])):
        sub = sub.copy()
        sub["bad"] = sub.true_quality < sub.true_quality.quantile(0.25)
        sub["who"] = sub.source + ":" + sub.recipe
        for arr in ("random", "series_burst"):
            print(f"\n--- {label} | arrival = {arr} ---")
            print(f"{'rule':20s} {'avg_q':>7s} {'d_q vs worst (95% CI)':>23s} {'answers':>8s} {'bad_acc':>8s} {'d_bad':>7s} {'bad_wait':>9s}")
            T = np.zeros((draws, len(rules), 4))
            whos = {w: x.reset_index(drop=True) for w, x in sub.groupby("who")}
            for t in range(draws):
                rng = np.random.default_rng(t)
                for j, rule in enumerate(rules):
                    X = []
                    for w_name, g in whos.items():
                        # Bootstrap scenes with replacement? Or permute arrival order on all 42 scenes (let's bootstrap scenes for CI!)
                        u_grps = g.group.unique()
                        sampled_grps = rng.choice(u_grps, len(u_grps))
                        # Build sampled stream with unique group IDs per draw so repeated sampled scenes don't collide
                        parts = []
                        new_grps = []
                        for gid, gr in enumerate(sampled_grps):
                            rows_g = g[g.group == gr]
                            parts.append(rows_g)
                            new_grps.extend([gid] * len(rows_g))
                        df = pd.concat(parts, ignore_index=True)
                        df["gid"] = new_grps
                        if arr == "random":
                            o = rng.permutation(len(df))
                        else:
                            # sequence-by-sequence (already grouped by gid in random order)
                            o = np.arange(len(df))
                        s = df.one.values[o] + 1e-7 * rng.random(len(df))
                        b = df.bad.values[o]
                        gr = df.gid.values[o]
                        X.append(stream_scene_canary(s, b, gr, rule, 4, 0.10, np.random.default_rng(t * 31 + 7)))
                    X = np.array(X, float)
                    T[t, j] = [
                        X[:, 0].mean(),
                        X[:, 1].mean(),
                        X[:, 3].sum() / max(X[:, 2].sum(), 1),
                        np.nanmean(X[:, 4]),
                    ]
            for j, rule in enumerate(rules):
                m = np.nanmean(T[:, j], axis=0)
                dq = ci95(T[:, j, 0] - T[:, 1, 0]) if j != 1 else "baseline (worst)"
                db = f"{(m[2] - np.nanmean(T[:, 1, 2])):+.1%}" if j != 1 else "-"
                print(f"{rule:20s} {m[0]:7.1%} {dq:>23s} {m[1]:8.1%} {m[2]:8.1%} {db:>7s} {m[3]:9.1%}", flush=True)


# =============================================================================
# TEST 3: Online Drift / Change-Point Promotion
# =============================================================================
def stream_drift(s, bad, drift_start, rule, every, err_rate, rng):
    """
    rule:
      arrival     : FIFO
      worst       : lowest score waiting
      cusum_drift : online drop detector on last 4 arrivals vs running median/IQR;
                    when triggered, promotes worst frame from the last 4 arrivals immediately.
                    Otherwise worst-first.
    Returns: (arrivals_to_first_post_drift_bad, mean_bad_wait, triggered_before_drift, triggered_after_drift)
    """
    N = len(s)
    said = bad ^ (rng.random(N) < err_rate)
    asked, cut = [], np.inf
    seen = {}
    first_post_drift_catch = np.nan
    trig_before = False
    trig_after = False
    t = 0

    while True:
        if t < N:
            t += 1
        else:
            t += every
        here = min(t, N)
        wait = [i for i in range(here) if i not in seen and s[i] < cut]

        # Check drift detector on newly arrived scores (only while stream is arriving, once >= 12 frames seen)
        drift_alert = False
        if here >= 12 and t <= N:
            hist = s[: here - 4]
            recent = s[here - 4 : here]
            med = np.median(hist)
            iqr = max(np.quantile(hist, 0.75) - np.quantile(hist, 0.25), 1e-6)
            # Standardize recent window mean drop below historical median
            z_drop = (med - np.mean(recent)) / (iqr / 1.349 / 2.0)  # /sqrt(4)=2
            if z_drop > 2.2:
                drift_alert = True
                if drift_start is None or here <= drift_start:
                    trig_before = True
                else:
                    trig_after = True

        if (t % every == 0 or t > N) and wait:
            w = np.array(wait)
            if rule == "arrival":
                i = wait[0]
            elif rule == "worst":
                i = int(w[s[w].argmin()])
            elif rule == "cusum_drift":
                # If drift alert fired, immediately pick the worst waiting frame from the recent burst!
                recent_w = [idx for idx in wait if idx >= here - 6]
                if drift_alert and recent_w:
                    rw = np.array(recent_w)
                    i = int(rw[s[rw].argmin()])
                else:
                    i = int(w[s[w].argmin()])
            elif rule == "cusum_over_arrival":
                # Same drift alert on top of FIFO (shows pure value of drift interrupt when queue is FIFO/older)
                recent_w = [idx for idx in wait if idx >= here - 6]
                if drift_alert and recent_w:
                    rw = np.array(recent_w)
                    i = int(rw[s[rw].argmin()])
                else:
                    i = wait[0]

            asked.append(i)
            seen[i] = t
            if drift_start is not None and i >= drift_start and bad[i] and np.isnan(first_post_drift_catch):
                first_post_drift_catch = t - drift_start
            cut = fast_cut(s[asked], said[asked])
        elif t > N:
            break

    late = [seen[i] - i - 1 for i in seen if bad[i]]
    return first_post_drift_catch, np.mean(late) if late else np.nan, float(trig_before), float(trig_after)


def run_test3(draws=100):
    print("\n" + "=" * 90)
    print("TEST 3: ONLINE DRIFT / CHANGE-POINT PROMOTION (1 ans / 4 arr, 10% error)")
    print("=" * 90)
    rules = ("arrival", "worst", "cusum_over_arrival", "cusum_drift")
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

        for scenario in ("stationary", "step_shift_60pct", "mid_burst_8bad"):
            print(f"\n--- {k} | scenario = {scenario} ---")
            print(f"{'rule':20s} {'catch_arrivals':>15s} {'mean_bad_wait':>14s} {'false_alarm':>12s} {'true_detect':>12s}")
            for rule in rules:
                catches, waits, fa, td = [], [], [], []
                for t in range(draws):
                    rng = np.random.default_rng(t)
                    for w_name, (s0, b0) in labs.items():
                        N = len(s0)
                        good_ix = np.flatnonzero(~b0)
                        bad_ix = np.flatnonzero(b0)
                        if len(good_ix) < 6 or len(bad_ix) < 4:
                            continue
                        if scenario == "stationary":
                            o = rng.permutation(N)
                            s, b, dstart = s0[o] + 1e-7 * rng.random(N), b0[o], None
                        elif scenario == "step_shift_60pct":
                            # First 60% mostly good (90% good), last 40% mostly bad (75% bad)
                            n1 = int(0.6 * N)
                            n2 = N - n1
                            ix1 = np.where(rng.random(n1) < 0.90, rng.choice(good_ix, n1), rng.choice(bad_ix, n1))
                            ix2 = np.where(rng.random(n2) < 0.75, rng.choice(bad_ix, n2), rng.choice(good_ix, n2))
                            ix = np.concatenate([ix1, ix2])
                            s, b, dstart = s0[ix] + 1e-7 * rng.random(N), b0[ix], n1
                        else:
                            # Mid-stream 8-frame bad burst at 50%
                            n1 = N // 2
                            nb = min(8, N - n1)
                            n3 = N - n1 - nb
                            ix1 = rng.choice(good_ix, n1)
                            ixb = rng.choice(bad_ix, nb)
                            ix3 = rng.choice(np.arange(N), n3)
                            ix = np.concatenate([ix1, ixb, ix3])
                            s, b, dstart = s0[ix] + 1e-7 * rng.random(N), b0[ix], n1
                        c, wt, fb, ta = stream_drift(s, b, dstart, rule, 4, 0.10, np.random.default_rng(t * 17 + 3))
                        catches.append(c)
                        waits.append(wt)
                        fa.append(fb)
                        td.append(ta)
                c_str = f"{np.nanmean(catches):15.1f}" if scenario != "stationary" else f"{'n/a':>15s}"
                td_str = f"{np.mean(td):12.1%}" if scenario != "stationary" else f"{'n/a':>12s}"
                print(f"{rule:20s} {c_str} {np.nanmean(waits):14.1f} {np.mean(fa):12.1%} {td_str}", flush=True)


if __name__ == "__main__":
    t0 = time.time()
    run_test1(draws=100)
    run_test2(draws=100)
    run_test3(draws=80)
    print(f"\nAll streaming tests done in {time.time() - t0:.1f}s")
