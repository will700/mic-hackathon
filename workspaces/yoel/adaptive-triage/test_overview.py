# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas"]
# ///
"""Phase 1 Test 5: Scene Overview After Accept (worst-first order + human-checked same-scene overview).
Plan fixed in PLAN.md before running. Run from repo root:
  uv run workspaces/yoel/adaptive-triage/test_overview.py
"""
import sys, time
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


def ci95(arr):
    return f"{np.nanquantile(arr, 0.025):+.1%} to {np.nanquantile(arr, 0.975):+.1%}"


def ci95_abs(arr):
    return f"{np.nanquantile(arr, 0.025):.1%} to {np.nanquantile(arr, 0.975):.1%}"


def sim_stream(s, bad, grp, mode, every, err_rate, rng):
    """
    mode:
      'worst'          : plain worst-first + learned cut_of
      'canary_1_floor' : worst frame of largest waiting scene, blind auto-accept if good & score >= 25th pct
      'ov_50' / 'ov_70' / 'ov_90' : worst-first order; after each Accept, offer overview of other waiting
                         images in the same scene (all pre-ticked). Person catches bad with p_catch,
                         unticks good with 0.05. Ticked -> accepted (not fed into cut_of);
                         unticked -> stays in queue for full review and not offered in overview again.
    Returns: (avg_q/N, full_reviews/N, overviews/N, n_accepted_total, n_bad_in_accepted, mean_bad_wait/N)
    Note on accepted: includes BOTH auto-accepted (above cut / scene canary) AND overview-accepted,
    PLUS full-review-accepted? Wait: in Tests 1-2, `acc = [i for i in range(N) if i not in seen]` measured
    only images accepted WITHOUT a full review (so `bad_acc` = share of bad among images accepted without full review).
    Here, for overview, we measure BOTH:
      - `bad_unfull`: bad share among all images accepted without a full review (threshold-auto + overview-ticked)
      - `bad_all_acc`: bad share among ALL accepted images (full-review accepted + threshold-auto + overview-ticked)
    Let's return `n_no_full_acc, n_bad_no_full_acc` to be 100% apples-to-apples with `worst` and `canary_1_floor`!
    """
    N = len(s)
    said = bad ^ (rng.random(N) < err_rate)
    p_catch = {"ov_50": 0.50, "ov_70": 0.70, "ov_90": 0.90}.get(mode)
    p_false_untick = 0.05

    asked = []
    cut = np.inf
    seen_full = {}     # idx -> t of full review
    accepted_ov = set()  # accepted via overview
    held_ov = set()      # unticked in overview -> must get full review, never pre-ticked again
    scene_good = {}
    scene_bad = set()
    overviews = 0
    queue = []
    t = 0

    def is_canary_cleared(idx):
        if mode != "canary_1_floor":
            return False
        g = grp[idx]
        if g in scene_bad:
            return False
        return len(scene_good.get(g, [])) >= 1

    while True:
        if t < N:
            t += 1
        else:
            t += every
        here = min(t, N)
        wait = [
            i for i in range(here)
            if i not in seen_full
            and i not in accepted_ov
            and (i in held_ov or (s[i] < cut and not is_canary_cleared(i)))
        ]
        if t <= N:
            queue.append(len(wait))

        if (t % every == 0 or t > N) and wait:
            w = np.array(wait)
            if mode == "canary_1_floor":
                grps_w = grp[w]
                uniq, cnts = np.unique(grps_w, return_counts=True)
                cand_mask = np.array([(cnts[k] >= 2) and (uniq[k] not in scene_bad) for k in range(len(uniq))])
                if cand_mask.any():
                    top_g = uniq[int(np.argmax(cnts * cand_mask))]
                    cand = w[grps_w == top_g]
                    i = int(cand[s[cand].argmin()])
                else:
                    i = int(w[s[w].argmin()])
            else:
                i = int(w[s[w].argmin()])

            asked.append(i)
            seen_full[i] = t

            if mode == "canary_1_floor":
                if said[i]:
                    scene_bad.add(grp[i])
                elif s[i] >= np.quantile(s[:here], 0.25):
                    scene_good.setdefault(grp[i], []).append(s[i])

            # Update cut_of from full reviews
            cut = fast_cut(s[asked], said[asked])

            # Offer Scene Overview if mode is ov_* and person ACCEPTED image i
            if p_catch is not None and not said[i]:
                # Waiting images in the same scene (not yet full-reviewed, not yet ov-accepted, not already unticked, and still below new cut)
                same_scene = [
                    j for j in wait
                    if j != i and grp[j] == grp[i] and j not in held_ov and s[j] < cut
                ]
                if same_scene:
                    overviews += 1
                    for j in same_scene:
                        if bad[j]:
                            if rng.random() < p_catch:
                                held_ov.add(j)      # spotted & unticked -> stays for full review
                            else:
                                accepted_ov.add(j)  # missed -> accepted
                        else:
                            if rng.random() < p_false_untick:
                                held_ov.add(j)      # accidentally unticked -> stays for full review
                            else:
                                accepted_ov.add(j)  # kept ticked -> accepted
        elif t > N:
            break

    # Accepted without full review (threshold auto-accept + canary auto-accept + overview-ticked accept)
    acc_no_full = [i for i in range(N) if i not in seen_full]
    # Also track ALL accepted (including those accepted in full review)
    acc_all = [i for i in range(N) if (i not in seen_full) or (not said[i])]
    late = [seen_full[i] - i - 1 for i in seen_full if bad[i]]
    return (
        np.mean(queue) / N,
        len(seen_full) / N,
        overviews / N,
        len(acc_no_full),
        int(bad[acc_no_full].sum()),
        len(acc_all),
        int(bad[acc_all].sum()),
        np.mean(late) / N if late else np.nan,
        len(accepted_ov) / N,
    )


if __name__ == "__main__":
    t0 = time.time()
    m_all = load("design")
    m_all = m_all[m_all.dataset == "lamella"].copy()
    modes = ("worst", "canary_1_floor", "ov_50", "ov_70", "ov_90")
    draws = 100

    for label, sub in (
        ("3 given models alone", m_all[m_all.source != "track1"]),
        ("8 own models alone", m_all[m_all.source == "track1"]),
    ):
        sub = sub.copy()
        sub["bad"] = sub.true_quality < sub.true_quality.quantile(0.25)
        sub["who"] = sub.source + ":" + sub.recipe
        whos = {w: x.reset_index(drop=True) for w, x in sub.groupby("who")}

        for arr in ("random", "series_burst"):
            print(f"\n=== {label} | arrival = {arr} (1 full review / 4 arrivals, 10% full-review error) ===", flush=True)
            print(
                f"{'mode':15s} {'avg_q':>7s} {'d_q vs worst (95% CI)':>23s} {'full_rev':>8s} {'d_rev (95% CI)':>20s} "
                f"{'overvw':>7s} {'ov_acc':>7s} {'bad_acc':>8s} {'bad_acc (95% CI)':>19s} {'bad_wait':>9s}",
                flush=True,
            )
            # Pre-generate bootstrapped streams ONCE per draw across all modes (paired comparison + 5x faster!)
            T = np.zeros((draws, len(modes), 7))
            for t in range(draws):
                rng = np.random.default_rng(t)
                streams = []
                for w_name, g in whos.items():
                    u_grps = g.group.unique()
                    sampled_grps = rng.choice(u_grps, len(u_grps))
                    parts, new_grps = [], []
                    for gid, gr in enumerate(sampled_grps):
                        rows_g = g[g.group == gr]
                        parts.append(rows_g)
                        new_grps.extend([gid] * len(rows_g))
                    df = pd.concat(parts, ignore_index=True)
                    o = rng.permutation(len(df)) if arr == "random" else np.arange(len(df))
                    s = df.one.values[o] + 1e-7 * rng.random(len(df))
                    b = df.bad.values[o]
                    gr = np.array(new_grps)[o]
                    streams.append((s, b, gr))

                for j, mode in enumerate(modes):
                    X = [sim_stream(s, b, gr, mode, 4, 0.10, np.random.default_rng(t * 43 + k)) for k, (s, b, gr) in enumerate(streams)]
                    X = np.array(X, float)
                    T[t, j] = [
                        X[:, 0].mean(),
                        X[:, 1].mean(),
                        X[:, 2].mean(),
                        X[:, 4].sum() / max(X[:, 3].sum(), 1),  # bad among accepted without full review
                        X[:, 6].sum() / max(X[:, 5].sum(), 1),  # bad among ALL accepted
                        np.nanmean(X[:, 7]),
                        X[:, 8].mean(),
                    ]

            for j, mode in enumerate(modes):
                m = np.nanmean(T[:, j], axis=0)
                dq = ci95(T[:, j, 0] - T[:, 0, 0]) if j else "baseline"
                dr = ci95(T[:, j, 1] - T[:, 0, 1]) if j else "baseline"
                ba_ci = ci95_abs(T[:, j, 3])
                print(
                    f"{mode:15s} {m[0]:7.1%} {dq:>23s} {m[1]:8.1%} {dr:>20s} "
                    f"{m[2]:7.1%} {m[6]:7.1%} {m[3]:8.1%} {ba_ci:>19s} {m[5]:9.1%}",
                    flush=True,
                )

    # Part B: NO blind threshold auto-accept (cut = inf; every accepted image was seen by a person!)
    print("\n" + "=" * 100)
    print("PART B: ZERO UNSEEN ACCEPTS (no learned blind threshold; worst-first + Scene Overview only)")
    print("=" * 100)
    nb_modes = ("worst_only", "ov_50", "ov_70", "ov_90")
    for label, sub in (
        ("3 given models alone", m_all[m_all.source != "track1"]),
        ("8 own models alone", m_all[m_all.source == "track1"]),
    ):
        sub = sub.copy()
        sub["bad"] = sub.true_quality < sub.true_quality.quantile(0.25)
        sub["who"] = sub.source + ":" + sub.recipe
        whos = {w: x.reset_index(drop=True) for w, x in sub.groupby("who")}
        for arr in ("random", "series_burst"):
            print(f"\n=== NO BLIND ACCEPT | {label} | arrival = {arr} ===", flush=True)
            print(
                f"{'mode':12s} {'avg_q':>7s} {'d_q (95% CI)':>19s} {'full_rev':>8s} {'d_rev (95% CI)':>19s} "
                f"{'overvw':>7s} {'ov_acc':>7s} {'bad_ov':>7s} {'bad_all':>8s} {'bad_all (95% CI)':>18s} {'bad_wait':>9s}",
                flush=True,
            )
            T = np.zeros((draws, len(nb_modes), 7))
            for t in range(draws):
                rng = np.random.default_rng(t)
                streams = []
                for w_name, g in whos.items():
                    u_grps = g.group.unique()
                    sampled_grps = rng.choice(u_grps, len(u_grps))
                    parts, new_grps = [], []
                    for gid, gr in enumerate(sampled_grps):
                        rows_g = g[g.group == gr]
                        parts.append(rows_g)
                        new_grps.extend([gid] * len(rows_g))
                    df = pd.concat(parts, ignore_index=True)
                    o = rng.permutation(len(df)) if arr == "random" else np.arange(len(df))
                    s = df.one.values[o] + 1e-7 * rng.random(len(df))
                    streams.append((s, df.bad.values[o], np.array(new_grps)[o]))
                for j, mode in enumerate(nb_modes):
                    pc = {"ov_50": 0.50, "ov_70": 0.70, "ov_90": 0.90}.get(mode)
                    X = []
                    for k, (s, b, gr) in enumerate(streams):
                        r_loc = np.random.default_rng(t * 43 + k)
                        N = len(s)
                        said = b ^ (r_loc.random(N) < 0.10)
                        seen_full, acc_ov, held_ov, ovs, q = {}, set(), set(), 0, []
                        tt = 0
                        while True:
                            tt = tt + 1 if tt < N else tt + 4
                            here = min(tt, N)
                            wait = [idx for idx in range(here) if idx not in seen_full and idx not in acc_ov]
                            if tt <= N:
                                q.append(len(wait))
                            if (tt % 4 == 0 or tt > N) and wait:
                                w_arr = np.array(wait)
                                idx = int(w_arr[s[w_arr].argmin()])
                                seen_full[idx] = tt
                                if pc is not None and not said[idx]:
                                    same = [jj for jj in wait if jj != idx and gr[jj] == gr[idx] and jj not in held_ov]
                                    if same:
                                        ovs += 1
                                        for jj in same:
                                            if b[jj]:
                                                (held_ov if r_loc.random() < pc else acc_ov).add(jj)
                                            else:
                                                (held_ov if r_loc.random() < 0.05 else acc_ov).add(jj)
                            elif tt > N:
                                break
                        ov_list = list(acc_ov)
                        all_acc = [idx for idx in range(N) if (idx in acc_ov) or (idx in seen_full and not said[idx])]
                        late = [seen_full[idx] - idx - 1 for idx in seen_full if b[idx]]
                        X.append((
                            np.mean(q) / N, len(seen_full) / N, ovs / N,
                            len(ov_list), int(b[ov_list].sum()) if ov_list else 0,
                            len(all_acc), int(b[all_acc].sum()) if all_acc else 0,
                            np.mean(late) / N if late else np.nan,
                        ))
                    X = np.array(X, float)
                    T[t, j] = [
                        X[:, 0].mean(),
                        X[:, 1].mean(),
                        X[:, 2].mean(),
                        X[:, 4].sum() / max(X[:, 3].sum(), 1) if pc else 0.0,
                        X[:, 6].sum() / max(X[:, 5].sum(), 1),
                        np.nanmean(X[:, 7]),
                        1.0 - X[:, 1].mean(),
                    ]
            for j, mode in enumerate(nb_modes):
                m = np.nanmean(T[:, j], axis=0)
                dq = ci95(T[:, j, 0] - T[:, 0, 0]) if j else "baseline"
                dr = ci95(T[:, j, 1] - T[:, 0, 1]) if j else "baseline"
                ba_ci = ci95_abs(T[:, j, 4])
                print(
                    f"{mode:12s} {m[0]:7.1%} {dq:>19s} {m[1]:8.1%} {dr:>19s} "
                    f"{m[2]:7.1%} {m[6]:7.1%} {m[3]:7.1%} {m[4]:8.1%} {ba_ci:>18s} {m[5]:9.1%}",
                    flush=True,
                )
    print(f"\nTest 5 done in {time.time() - t0:.1f}s")
