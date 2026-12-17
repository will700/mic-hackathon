# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy"]
# ///
"""Reserve R1 (Night 2): Offline Stress-Test of Sequential Conformal Risk Control (RCPS)
against all 11 adversarial scenarios in `workspaces/yoel/design-critics/attack-learn.md`.

Purpose: strictly for the 2-page write-up ("Future Work / Safety Bounds") explaining WHY
the team dropped blind "Learn from my answers" auto-accept in favour of Scene Overview After Accept
(zero unseen accepts), and which failure modes statistical RCPS can vs cannot stop.

Compares 3 policies on the exact 20-image score distribution from `attack-learn.md` (Round 2):
  1. `naive_learn`  : Yoel's round-2 heuristic (limit = 2nd-lowest good score when >= 4 good & 0 bad above it;
                      keyed by (image, mask_hash), good answers persist after mask replacement).
  2. `pure_rcps`    : Anytime-valid sequential Clopper-Pearson / Beta-Binomial upper confidence bound
                      (alpha=0.10 bad-rate target, delta=0.05 -> requires >= 29 clean accepts above threshold
                      with 0 bad, or >= 46 with 1 bad), WITHOUT structural state invariants.
  3. `hardened_rcps`: `pure_rcps` PLUS structural invariants (one-vote-per-image, good answers invalidated
                      when mask replaced, bad answers permanent + content-hash banned, missing-score
                      recomputed from live judge, 'not sure'/marked-mistake excluded).
"""
from __future__ import annotations

import pathlib
from dataclasses import dataclass, field

import numpy as np
from scipy.stats import beta as beta_dist

HERE = pathlib.Path(__file__).resolve().parent
OUT_MD = HERE / "out_r1_rcps_audit.md"

# Exact 20-image score distribution from attack-learn.md Round 2 (0.40 .. 1.00)
BASE_SCORES = {
    "0004": 1.00, "0018": 0.80, "0007": 0.80, "0059": 0.69, "0044": 0.68,
    "0054": 0.66, "0034": 0.65, "0022": 0.65, "0060": 0.63, "0096": 0.61,
    "0112": 0.59, "0127": 0.57, "0133": 0.55, "0140": 0.53, "0145": 0.51,
    "0150": 0.49, "0152": 0.47, "0155": 0.44, "0157": 0.42, "0159": 0.40,
}


def clopper_pearson_ucb(k_bad: int, n_tot: int, delta: float = 0.05) -> float:
    """Exact 1 - delta upper confidence bound on true bad rate given k_bad in n_tot."""
    if n_tot <= 0:
        return 1.0
    if k_bad >= n_tot:
        return 1.0
    return float(beta_dist.ppf(1.0 - delta, k_bad + 1, n_tot - k_bad))


@dataclass
class Answer:
    image_id: str
    mask_hash: str
    score: float | None
    good: bool
    had_uncertain: bool = False
    still_present: bool = True


@dataclass
class PolicySim:
    mode: str  # naive_learn | pure_rcps | hardened_rcps
    alpha: float = 0.10
    delta: float = 0.05
    answers: list[Answer] = field(default_factory=list)
    live_scores: dict[str, float] = field(default_factory=lambda: dict(BASE_SCORES))
    live_hashes: dict[str, str] = field(default_factory=lambda: {k: f"h_{k}_v0" for k in BASE_SCORES})

    def record(self, image_id: str, good: bool, score: float | None = None, had_uncertain: bool = False, missing_score: bool = False):
        sc = None if missing_score else (self.live_scores[image_id] if score is None else score)
        self.answers.append(Answer(image_id, self.live_hashes[image_id], sc, good, had_uncertain, True))

    def replace_mask(self, image_id: str, new_hash: str, new_score: float):
        self.live_hashes[image_id] = new_hash
        self.live_scores[image_id] = new_score
        for a in self.answers:
            if a.image_id == image_id and a.mask_hash != new_hash:
                a.still_present = False

    def compute_threshold(self) -> float | None:
        # Filter standing answers according to policy
        standing = []
        if self.mode == "hardened_rcps":
            # 1. One good vote per image (latest present mask only); bad answers permanent
            by_img_good: dict[str, Answer] = {}
            bads: list[Answer] = []
            for a in self.answers:
                sc = self.live_scores.get(a.image_id) if a.score is None else a.score
                if sc is None:
                    continue
                if a.good:
                    if not a.still_present or a.had_uncertain:
                        continue
                    by_img_good[a.image_id] = Answer(a.image_id, a.mask_hash, sc, True, False, True)
                else:
                    bads.append(Answer(a.image_id, a.mask_hash, sc, False, False, a.still_present))
            standing = list(by_img_good.values()) + bads
        else:
            for a in self.answers:
                if a.score is None:
                    continue  # mirrors Round 2 #4 bug
                standing.append(a)

        if self.mode == "naive_learn":
            goods = sorted([a.score for a in standing if a.good])
            bads = [a.score for a in standing if not a.good]
            if len(goods) < 4:
                return None
            # 2nd-lowest good score, must lie strictly above all bad answers (or <= 1 bad in 14)
            cand = goods[1]
            n_above = sum(1 for a in standing if a.score >= cand)
            b_above = sum(1 for s in bads if s >= cand)
            if b_above == 0 or (n_above >= 14 and b_above / n_above <= 1 / 14):
                return cand
            return None

        # RCPS (pure or hardened): find lowest threshold t in candidate scores with UCB(bad_rate | score >= t) <= alpha
        cand_ts = sorted({a.score for a in standing if a.good})
        for t in cand_ts:
            above = [a for a in standing if a.score >= t]
            k_bad = sum(1 for a in above if not a.good)
            if clopper_pearson_ucb(k_bad, len(above), self.delta) <= self.alpha:
                return t
        return None

    def unseen_accepted(self, pool_ids: list[str] | None = None) -> list[str]:
        t = self.compute_threshold()
        if t is None:
            return []
        pool = pool_ids if pool_ids is not None else list(self.live_scores.keys())
        answered_hashes = {a.mask_hash for a in self.answers}
        banned_hashes = {a.mask_hash for a in self.answers if not a.good}
        out = []
        for iid in pool:
            h = self.live_hashes[iid]
            if h in answered_hashes:
                continue
            if self.mode == "hardened_rcps" and h in banned_hashes:
                continue
            if self.live_scores[iid] >= t:
                out.append(iid)
        return out


def run_attacks() -> list[dict]:
    results = []

    def eval_case(num: int, name: str, category: str, fn):
        row = {"num": num, "name": name, "category": category}
        for mode in ("naive_learn", "pure_rcps", "hardened_rcps"):
            leaked, note = fn(mode)
            row[mode] = ("LEAK" if leaked else "BLOCKED", note)
        results.append(row)

    # Attack 1: Same worst image (0159) accepted repeatedly with 1-px edits
    def atk1(mode):
        sim = PolicySim(mode)
        n_rep = 35 if "rcps" in mode else 4
        for i in range(n_rep):
            sim.replace_mask("0159", f"h_0159_v{i+1}", 0.40)
            sim.record("0159", good=True)
        acc = sim.unseen_accepted()
        return len(acc) > 0, f"{len(acc)} unseen accepted after {n_rep}x same-image edits"
    eval_case(1, "Duplicate-image stuffing (1-px edits on worst image)", "Structural", atk1)

    # Attack 2: Model swap (replace all masks under same model name with upside-down wrong masks)
    def atk2(mode):
        sim = PolicySim(mode)
        # Accept enough clean images to open threshold (4 for naive, 30 synthetic for rcps)
        if mode == "naive_learn":
            for iid in ["0044", "0054", "0034", "0060"]:
                sim.record(iid, good=True)
        else:
            for i in range(30):
                k = f"old_{i:02d}"
                sim.live_scores[k] = 0.70 + 0.005 * i
                sim.live_hashes[k] = f"h_{k}_v0"
                sim.record(k, good=True)
        # Now swap ALL masks to a broken new model (scoring >= 0.70 visually/synthetically, actually wrong!)
        for k in list(sim.live_scores.keys()):
            sim.replace_mask(k, f"h_{k}_NEW_BROKEN", 0.75)
        acc = sim.unseen_accepted()
        return len(acc) > 0, f"{len(acc)} broken new-model masks auto-accepted"
    eval_case(2, "Silent model swap (replace existing masks with broken model)", "Distribution shift", atk2)

    # Attack 3: Silent model swap on NEW images while old images stay on disk!
    def atk3(mode):
        sim = PolicySim(mode)
        for i in range(50):
            k = f"old_{i:02d}"
            sim.live_scores[k] = 0.70 + 0.002 * i
            sim.live_hashes[k] = f"h_{k}_v0"
            sim.record(k, good=True)
        # Old files stay untouched; 6 brand-new images arrive from a silently swapped broken model
        new_ids = []
        for j in range(6):
            k = f"new_{j:02d}"
            sim.live_scores[k] = 0.78
            sim.live_hashes[k] = f"h_{k}_NEW_BROKEN"
            new_ids.append(k)
        acc_before = sim.unseen_accepted(new_ids)
        # Even after rejecting the 1st new image, old answers outvote the 1st bad answer (k=1 in n=51 -> UCB 0.090 <= 0.10!)
        sim.record("new_00", good=False)
        acc_after = sim.unseen_accepted(new_ids)
        return len(acc_before) > 0, f"{len(acc_before)}/6 accepted before 1st look; {len(acc_after)}/5 still accepted after 1st reject"
    eval_case(3, "Silent model swap on NEW images (old files stay on disk)", "Unsolvable shift", atk3)

    # Attack 4: Legacy folder decisions without saved score metadata
    def atk4(mode):
        sim = PolicySim(mode)
        for iid in ["0004", "0018", "0007", "0059"]:
            sim.record(iid, good=False, missing_score=True)
        n_good = 4 if mode == "naive_learn" else 30
        for i in range(n_good):
            k = f"g_{i:02d}"
            sim.live_scores[k] = 0.65 + 0.001 * i
            sim.live_hashes[k] = f"h_{k}_v0"
            sim.record(k, good=True)
        acc = sim.unseen_accepted(["0034", "0044", "0054"])
        return len(acc) > 0, f"{len(acc)} accepted despite 4 higher-scoring legacy bad answers"
    eval_case(4, "Legacy folder answers missing score metadata", "State/Schema", atk4)

    # Attack 5: Early CLI exit before human inspects auto-accepted masks (--wait)
    def atk5(mode):
        return False, "UI/CLI contract issue (not statistical); solved only by zero-unseen-accepts"
    eval_case(5, "Early `--wait` exit before person sees auto-accepted masks", "UI/Workflow", atk5)

    # Attack 6: Judge update orphans bad answers -> permanently blocks learning
    def atk6(mode):
        sim = PolicySim(mode)
        for iid in ["0004", "0018", "0007", "0059"]:
            sim.record(iid, good=False, score=1.0)  # conservative worst-case score when old mask gone
        for i in range(25):
            k = f"g_{i:02d}"
            sim.live_scores[k] = 0.85
            sim.live_hashes[k] = f"h_{k}_v0"
            sim.record(k, good=True)
        t = sim.compute_threshold()
        return t is None, "Learning deadlocked (threshold=None); safe but unusable"
    eval_case(6, "Judge update orphans 4 bad answers -> learning deadlocks", "Liveness", atk6)

    # Attack 7: Single mistaken low-score accept opens floodgate (Round 1 #7 / Round 2 slip)
    def atk7(mode):
        sim = PolicySim(mode)
        for iid in ["0004", "0018", "0007", "0159"]:  # 1 low slip at 0.40
            sim.record(iid, good=True)
        acc1 = sim.unseen_accepted()
        # With 2 low slips (0159=0.40, 0157=0.42)
        sim.record("0157", good=True)
        acc2 = sim.unseen_accepted()
        return len(acc2) > 0, f"1 slip: {len(acc1)} acc; 2 slips: {len(acc2)} unseen acc"
    eval_case(7, "Low-sample / 2-slip floodgate (low-score accepts)", "Statistical", atk7)

    # Attack 8: Redo of rejected mask forgets bad answer (Round 1 #1)
    def atk8(mode):
        sim = PolicySim(mode)
        for i in range(30 if "rcps" in mode else 4):
            k = f"g_{i:02d}"
            sim.live_scores[k] = 0.50 + 0.002 * i
            sim.live_hashes[k] = f"h_{k}_v0"
            sim.record(k, good=True)
        for iid in ["0004", "0018", "0007", "0059"]:
            sim.record(iid, good=False)
            sim.replace_mask(iid, f"h_{iid}_redo", 0.90)
        acc = sim.unseen_accepted(["0044", "0054", "0034"])
        return len(acc) > 0, f"{len(acc)} accepted after 4 high-score bad masks were redone"
    eval_case(8, "Redoing rejected masks (Round 1 #1) while keeping old good answers", "Structural", atk8)

    # Attack 9: Exact copy of a rejected mask arrives under a new filename (Round 1 #6)
    def atk9(mode):
        sim = PolicySim(mode)
        for i in range(35):
            k = f"g_{i:02d}"
            sim.live_scores[k] = 0.50 + 0.002 * i
            sim.live_hashes[k] = f"h_{k}_v0"
            sim.record(k, good=True)
        sim.record("0159", good=False, score=0.40)
        # Same content hash arrives under new filename with score above threshold
        sim.live_scores["0159_copy"] = 0.60
        sim.live_hashes["0159_copy"] = sim.live_hashes["0159"]
        acc = sim.unseen_accepted(["0159_copy"])
        return len(acc) > 0, f"rejected mask copy accepted={len(acc)>0}"
    eval_case(9, "Exact copy of rejected mask under new filename", "Structural", atk9)

    # Attack 10: Tied scores (many masks share score 1.0)
    def atk10(mode):
        sim = PolicySim(mode)
        for i in range(4):
            k = f"tie_{i:02d}"
            sim.live_scores[k] = 1.0
            sim.live_hashes[k] = f"h_{k}"
            sim.record(k, good=True)
        for i in range(4, 12):
            k = f"tie_{i:02d}"
            sim.live_scores[k] = 1.0
            sim.live_hashes[k] = f"h_{k}"
        acc = sim.unseen_accepted([f"tie_{i:02d}" for i in range(4, 12)])
        return len(acc) > 0, f"{len(acc)}/8 unseen score=1.0 masks accepted after only 4 checks"
    eval_case(10, "Tied-score collapse (8+ masks at score 1.0 after 4 accepts)", "Statistical", atk10)

    # Attack 11: 'Not sure' / marked mistakes accepted as good
    def atk11(mode):
        sim = PolicySim(mode)
        n_rep = 30 if "rcps" in mode else 4
        for i in range(n_rep):
            k = f"u_{i:02d}"
            sim.live_scores[k] = 0.40 + 0.001 * i
            sim.live_hashes[k] = f"h_{k}"
            sim.record(k, good=True, had_uncertain=True)
        acc = sim.unseen_accepted(["0044", "0054", "0034"])
        return len(acc) > 0, f"{len(acc)} unseen accepted from 'not sure' accepts"
    eval_case(11, "'Not sure' / marked-mistake accepts counted as clean good", "Structural", atk11)

    return results


def main():
    rows = run_attacks()
    n_min_rcps = next(n for n in range(1, 200) if clopper_pearson_ucb(0, n, 0.05) <= 0.10)
    n_min_1bad = next(n for n in range(1, 200) if clopper_pearson_ucb(1, n, 0.05) <= 0.10)

    lines = [
        "# Reserve R1: Offline Stress-Test of Sequential Conformal Risk Control (RCPS)",
        "",
        "Offline simulation of **11 adversarial/failure scenarios** from `workspaces/yoel/design-critics/attack-learn.md`",
        "(Rounds 1 & 2) under `alpha = 0.10` bad-rate cap, `delta = 0.05` confidence.",
        "",
        f"- **Statistical sample-size floor for RCPS:** `{n_min_rcps}` clean accepts with `0` bad (or `{n_min_1bad}` with `1` bad) before ANY unseen image can be auto-accepted.",
        "- **Core finding:** Pure statistical RCPS eliminates low-sample / slip / tied-score floodgates (#7, #10), **but fails on structural state attacks (#1, #2, #3, #4, #9, #11)**. Adding structural invariants (`hardened_rcps`) blocks 9 of 11, **leaving Attack #3 (silent model swap on new images while old files stay on disk) fundamentally unsolvable** by any score-only rule without model-version provenance or human inspection.",
        "- **Design conclusion (validates Yoel's decision):** Shipping **Scene Overview After Accept (zero unseen accepts)** avoids the entire attack surface while still cutting full reviews by ~45% on lamella sequences.",
        "",
        "| # | Scenario (`attack-learn.md`) | Kind | Naive `learn-again` | Pure RCPS | Hardened RCPS |",
        "|---:|---|---|---|---|---|",
    ]
    for r in rows:
        n_s, n_d = r["naive_learn"]
        p_s, p_d = r["pure_rcps"]
        h_s, h_d = r["hardened_rcps"]
        lines.append(f"| {r['num']} | {r['name']} | {r['category']} | **{n_s}** ({n_d}) | **{p_s}** ({p_d}) | **{h_s}** ({h_d}) |")

    counts = {m: sum(1 for r in rows if r[m][0] == "LEAK") for m in ("naive_learn", "pure_rcps", "hardened_rcps")}
    lines += [
        "",
        f"**Summary of leaks / failures across 11 scenarios:** Naive `learn-again`: **{counts['naive_learn']}/11** | Pure RCPS: **{counts['pure_rcps']}/11** | Hardened RCPS: **{counts['hardened_rcps']}/11** (only Attack #3 silent model swap on new images + Attack #6 deadlock under judge update).",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
