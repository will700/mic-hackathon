# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas"]
# ///
"""Is the data for the judge design decision complete? What it is for: docs/notes/2026-12-15-judge-design-decision.md
    uv run shared/overnight/check_design_data.py FOLDER [--final]     lists every problem, exit 1 if there is one
    uv run shared/overnight/check_design_data.py --test               checks this script on made-up data
--final: the one look at the sealed and labelled cases has happened, so their true quality must be there.

Extra columns are welcome. These must exist:"""
import sys, tempfile, json
from pathlib import Path
import pandas as pd

COLS = {
    "cases.csv.gz": "case dataset group fold part img_noise img_contrast img_sharpness img_stripes img_brightness img_dark_share",
    "masks.csv.gz": "mask_id case source recipe seed truth_kind true_quality err_missing err_extra err_thick err_thin err_merged err_split err_class",
    "techniques.csv": "technique pillar needs_image needs_others needs_ranges sentence",
    "scores.csv.gz": "mask_id technique n_others value seconds status",
    "regions.csv.gz": "mask_id region pixels wrong_share kind brightness contrast border_distance",   # plus one column per technique, t_<name>
    "designs.csv.gz": "design job n_others mask_id fold score reason_kind",
}
KEYS = {"cases.csv.gz": ["case"], "masks.csv.gz": ["mask_id"], "techniques.csv": ["technique"], "scores.csv.gz": ["mask_id", "technique", "n_others"],
        "regions.csv.gz": ["mask_id", "region"], "designs.csv.gz": ["design", "job", "n_others", "mask_id"]}
# part: loop, sealed, labelled.  job: pick (best mask of a case, needs others), spot (a bad mask): score is the design's own, higher = better mask.
# job where: score is the share of the mask's wrong pixels found in the first 10% of the area this design sends a person to. Loop masks only.
DESIGNS = "one_check flat by_need pillars by_job by_mistake by_region situation data_groups learned random_groups random_score image_average".split()
DATASETS = {"lamella", "vesicle", "placenta"}; PARTS = {"loop", "sealed", "labelled"}; JOBS = {"pick", "spot", "where"}; MAX_MB = 25
LABELLED = {"CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042", "WL011", "WL019"}
HOLDOUT = set(json.loads((Path(__file__).resolve().parents[1] / "splits/lamella_split.json").read_text())["holdout"])
__doc__ += "".join(f"\n  {f}: {c}" for f, c in COLS.items()) + f"\n  designs: {' '.join(DESIGNS)}"


def problems(folder, final=False):
    folder = Path(folder); T, P = {}, []
    some = lambda x: f"{len(x)}, e.g. {', '.join(map(str, sorted(x, key=str)[:3]))}"
    for f, cols in COLS.items():
        if not (folder / f).exists(): P.append(f"{f} is missing"); continue
        T[f] = t = pd.read_csv(folder / f)
        if gone := [c for c in cols.split() if c not in t]: P.append(f"{f} has no column {', '.join(gone)}")
        elif t.empty: P.append(f"{f} has no rows")
        elif t.duplicated(KEYS[f]).any(): P.append(f"{f} repeats {t.duplicated(KEYS[f]).sum()} rows with the same {' + '.join(KEYS[f])}")
    if P: return P
    C, M, K, S, G, D = (T[f] for f in COLS)
    mb = sum((folder / f).stat().st_size for f in COLS) / 1e6
    if mb > MAX_MB: P.append(f"the tables take {mb:.0f} MB, the limit is {MAX_MB}")
    # lines nobody may cross
    if bad := HOLDOUT & set(C.case): P.append(f"lamella holdout images are in the data: {some(bad)}")
    if bad := set(C[C.case.isin(LABELLED) & (C.part != "labelled")].case): P.append(f"labelled volumes not marked as labelled: {some(bad)}")
    if bad := set(C.part) - PARTS: P.append(f"unknown part: {some(bad)}")
    n = C.groupby(["dataset", "group"]).fold.nunique()
    if (n > 1).any(): P.append(f"groups split over several folds: {some(set(n[n > 1].index))}")
    m = M.merge(C, on="case", how="left"); part = m.set_index("mask_id").part; blank = m.true_quality.isna()
    if (blank & (m.part == "loop")).any(): P.append(f"{(blank & (m.part == 'loop')).sum()} loop masks have no true quality")
    if not final and (~blank & (m.part != "loop")).any(): P.append("true quality of sealed or labelled masks is filled in before the final look")
    told = m[[c for c in M if c.startswith("err_")]].notna().any(axis=1) & (m.part != "loop")
    seen = G[G.wrong_share.notna() & G.mask_id.isin(part[part != "loop"].index)]
    if not final and (told.any() or len(seen)): P.append(f"mistakes of sealed or labelled masks are filled in before the final look: {told.sum()} masks, {len(seen)} regions")
    if final and (blank & (m.part != "loop")).any(): P.append("final, but sealed or labelled masks still have no true quality")
    # nothing points at something that is not there
    if bad := set(M.case) - set(C.case): P.append(f"masks of unknown cases: {some(bad)}")
    for f, t in (("scores", S), ("regions", G), ("designs", D)):
        if bad := set(t.mask_id) - set(M.mask_id): P.append(f"{f} has unknown masks: {some(bad)}")
    if bad := set(S.technique) ^ set(K.technique): P.append(f"techniques in only one of scores and techniques: {some(bad)}")
    if bad := DATASETS - set(m[m.part == "loop"].dataset): P.append(f"no loop masks for: {some(bad)}")
    # every technique on every mask, with one mask and with several
    for which, want in (("0 other masks", S.n_others == 0), ("several other masks", S.n_others > 0)):
        got = S[want].drop_duplicates(["mask_id", "technique"]); short = len(M) * len(K) - len(got)
        if short: P.append(f"scores, {which}: {short} of {len(M) * len(K)} mask x technique pairs have no row. Add one with a status")
    if bad := set(S.status) - {"ok", "not_applicable", "failed"}: P.append(f"unknown status: {some(bad)}")
    if (S.value.isna() & (S.status == "ok")).any(): P.append(f"{(S.value.isna() & (S.status == 'ok')).sum()} scores say ok but have no value")
    ok = S[S.status == "ok"].technique.unique()
    if dead := set(K.technique) - set(ok): P.append(f"techniques that never gave a value: {some(dead)}")
    if lost := {t for t in ok if f"t_{t}" not in G}: P.append(f"regions has no t_ column for: {some(lost)}. Leave it empty if the technique gives no map")
    # designs: all there, and compared on the same masks
    if bad := set(DESIGNS) - set(D.design): P.append(f"designs not scored: {some(bad)}")
    if bad := set(D.job) - JOBS: P.append(f"unknown job: {some(bad)}")
    if D.score.isna().any(): P.append(f"{D.score.isna().sum()} design scores are empty")
    loop = set(part[part == "loop"].index)
    for job, several in (("pick", True), ("spot", False), ("spot", True), ("where", False), ("where", True)):
        d = D[(D.job == job) & ((D.n_others > 0) == several)]; label = f"job {job}, {'several masks' if several else 'one mask'}"
        for x in sorted(set(DESIGNS) & set(D.design)):
            miss = loop - set(d[d.design == x].mask_id)
            if miss: P.append(f"{label}: {x} skips {len(miss)} of {len(loop)} loop masks, so it cannot be compared fairly")
    return P


def fake(folder):
    import itertools
    cs = [(f"{d}{i}", d, f"g{i // 2}", i // 2, "sealed" if i == 5 else "loop") for d in sorted(DATASETS) for i in range(6)] + [("WL011", "placenta", "WL011", 0, "labelled")]
    C = pd.DataFrame(cs, columns="case dataset group fold part".split())
    M = pd.DataFrame([(f"{c}/m{j}", c, f"m{j}", "2d", 0, "vote", 0.9 if p == "loop" else None) for c, *_, p in cs for j in range(3)], columns=COLS["masks.csv.gz"].split()[:7])
    K = pd.DataFrame([("fit", "image_fit", 1, 0, 0, "x"), ("agree", "disagreement", 0, 1, 0, "x")], columns=COLS["techniques.csv"].split())
    S = pd.DataFrame([(m, t, n, None if t == "agree" and n == 0 else .5, .1, "not_applicable" if t == "agree" and n == 0 else "ok") for m in M.mask_id for t in K.technique for n in (0, 2)], columns=COLS["scores.csv.gz"].split())
    G = pd.DataFrame({"mask_id": M.mask_id, "region": 0, "t_fit": .5, "t_agree": .5})
    D = pd.DataFrame([(d, j, n, m, 0, .5, "missing") for d, j, n, m in itertools.product(DESIGNS, JOBS, (0, 2), M.mask_id) if not (j == "pick" and n == 0)], columns=COLS["designs.csv.gz"].split())
    T = dict(zip(COLS, (C, M, K, S, G, D)))
    for f, t in T.items():
        for c in COLS[f].split():
            if c not in t: t[c] = 0.0
    shut = M.case.isin(C[C.part != "loop"].case)
    M.loc[shut, [c for c in M if c.startswith("err_")]] = None; G.loc[shut, "wrong_share"] = None
    return T


def test():
    q = "true_quality"
    breaks = {  # what we break -> words the complaint must contain
        "holdout images": lambda T: T["cases.csv.gz"].replace({"lamella0": sorted(HOLDOUT)[0]}, inplace=True),
        "not marked as labelled": lambda T: T["cases.csv.gz"].replace({"labelled": "loop"}, inplace=True),
        "several folds": lambda T: T["cases.csv.gz"].__setitem__("fold", range(len(T["cases.csv.gz"]))),
        "before the final look": lambda T: T["masks.csv.gz"].__setitem__(q, .9),
        "masks, 0 regions": lambda T: T["masks.csv.gz"].__setitem__("err_thin", .1),
        "0 masks, 12 regions": lambda T: T["regions.csv.gz"].__setitem__("wrong_share", .1),
        "have no row": lambda T: T.update({"scores.csv.gz": T["scores.csv.gz"].drop(index=3)}),
        "0 other masks": lambda T: T.update({"scores.csv.gz": T["scores.csv.gz"].drop(index=T["scores.csv.gz"].query("n_others == 0").index)}),
        "say ok but": lambda T: T["scores.csv.gz"].__setitem__("value", None),
        "designs not scored": lambda T: T.update({"designs.csv.gz": T["designs.csv.gz"].drop(index=T["designs.csv.gz"].query("design == 'by_mistake'").index)}),
        "cannot be compared fairly": lambda T: T.update({"designs.csv.gz": T["designs.csv.gz"].drop(index=0)}),
        "no column reason_kind": lambda T: T.update({"designs.csv.gz": T["designs.csv.gz"].drop(columns="reason_kind")}),
        "no t_ column": lambda T: T.update({"regions.csv.gz": T["regions.csv.gz"].drop(columns="t_fit")}),
        "repeats": lambda T: T["masks.csv.gz"].__setitem__("mask_id", "same"),
        "is missing": lambda T: T.pop("regions.csv.gz"),
    }
    def run(change=None, final=False):
        with tempfile.TemporaryDirectory() as d:
            T = fake(d)
            if change: change(T)
            for f, t in T.items(): t.to_csv(Path(d) / f, index=False)
            return problems(d, final)
    assert run() == [], run()
    assert any("still have no true quality" in p for p in run(final=True))
    assert run(lambda T: T["masks.csv.gz"].__setitem__(q, .9), final=True) == []
    for words, change in breaks.items():
        assert any(words in p for p in run(change)), f"did not notice: {words}. Got {run(change)}"
    print(f"ok: complete data passes, and all {len(breaks) + 1} kinds of damage are noticed")


if __name__ == "__main__":
    if "--test" in sys.argv: test(); sys.exit()
    where = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(where) != 1: sys.exit(__doc__)
    found = problems(where[0], "--final" in sys.argv)
    print("\n".join(f"- {p}" for p in found) or "Complete: the design decision can be made from these tables.")
    sys.exit(bool(found))
