# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy"]
# ///
"""Per-case pickles (build_tables.py) -> the design tables in workspaces/will/overnight/design/.
Sealed and labelled masks keep true quality and mistakes empty unless FINAL=1 (the one final look).
"""
import glob, os, pickle, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import techniques as T  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "../../.."))
TAB = os.path.join(REPO, "data/_work/overnight/tab")
_O = os.environ.get("OUTSIDE", "")
OUT = os.path.join(HERE, {"1": "design_outside", "mito": "design_mito"}.get(_O, "design")); os.makedirs(OUT, exist_ok=True)
FINAL = os.environ.get("FINAL") == "1"


def main():
    C, M, S, G = [], [], [], []
    for f in sorted(glob.glob(f"{TAB}/*.pkl")):
        o = pickle.load(open(f, "rb"))
        C.append(o["case"]); M += o["masks"]; S += o["scores"]; G += o["regions"]
    C, M, S, G = pd.DataFrame(C), pd.DataFrame(M), pd.DataFrame(S), pd.DataFrame(G)
    # outside data (SynapseNet) goes to its own folder: it is the test of a dataset the judge never saw (question 10)
    OUTS = _O in ("1", "mito"); outside_ds = {"1": ["synapse"], "mito": ["mito"]}.get(_O, [])
    keep = C.dataset.isin(outside_ds) if OUTS else ~C.dataset.isin(["synapse", "mito"])
    C = C[keep]; M = M[M.case.isin(C.case)]; S = S[S.mask_id.isin(M.mask_id)]; G = G[G.mask_id.isin(M.mask_id)]
    part = C.set_index("case").part
    shut = M.case.map(part) != "loop"
    truthcols = ["true_quality", "n_wrong"] + [c for c in M if c.startswith("err_")]
    for c in truthcols:
        if c not in M: M[c] = None
    sealed_truth = M.loc[shut, ["mask_id"] + truthcols].copy()
    sealed_truth.to_csv(os.path.join(REPO, "data/_work/overnight/sealed_truth" + ("_outside" if OUTS else "") + ".csv.gz"), index=False)  # stays off git
    if not FINAL:
        M.loc[shut, truthcols] = None
        gs = G.mask_id.map(M.set_index("mask_id").case).map(part) != "loop"
        for c in ("wrong_share", "kind"):
            if c not in G: G[c] = None
            G.loc[gs, c] = None
    META = dict(T.META)
    if (S.technique == "shape_frame").any():  # added by post.py (visual round 3), kept out of techniques.py so the caches stay valid
        META["shape_frame"] = ("physics", "mask", 0, 0, 0, "extra", "3D only: how much of the mask sits in the outer frame of each slice, where models draw artefacts.")
    K = pd.DataFrame([dict(technique=k, pillar=v[0], by_need=v[1], needs_image=v[2], needs_others=v[3], needs_ranges=v[4], kind=v[5], sentence=v[6])
                      for k, v in META.items()])
    S = S.drop(columns=["reason"])
    # every technique gets a row for every mask and n_others: a missing one (e.g. the 3D-only frame check on lamella) is not applicable
    full = S[["mask_id", "n_others"]].drop_duplicates().merge(pd.DataFrame({"technique": S.technique.unique()}), how="cross")
    S = full.merge(S, on=["mask_id", "n_others", "technique"], how="left")
    S["status"] = S.status.fillna("not_applicable"); S["seconds"] = S.seconds.fillna(0.0)
    for c in [c for c in S if c == "value"]:
        S[c] = S[c].astype(float).round(6)
    S["seconds"] = S.seconds.round(4)
    for t in META:
        if f"t_{t}" not in G: G[f"t_{t}"] = float("nan")  # technique gives no map
    for c in G.select_dtypes("float").columns:
        G[c] = G[c].round(5)
    G.to_csv(os.path.join(REPO, "data/_work/overnight", "regions_full" + ({"1": "_outside", "mito": "_mito"}.get(_O, "")) + ".csv.gz"), index=False)  # full, off git
    # the git copy keeps every lamella region and a fixed 25% sample of 3D regions (size limit 25 MB); 'where' scores use the full table
    ds_of = G.mask_id.map(M.set_index("mask_id").case).map(C.set_index("case").dataset)
    keep = (ds_of == "lamella") | ((pd.util.hash_pandas_object(G.mask_id + "/" + G.region.astype(str), index=False) % 4) == 0)
    G = G[keep.values]
    C.to_csv(f"{OUT}/cases.csv.gz", index=False); M.to_csv(f"{OUT}/masks.csv.gz", index=False)
    K.to_csv(f"{OUT}/techniques.csv", index=False); S.to_csv(f"{OUT}/scores.csv.gz", index=False); G.to_csv(f"{OUT}/regions.csv.gz", index=False)
    print(C.groupby(["dataset", "part"]).size().to_string()); print(len(M), "masks", len(S), "scores", len(G), "regions")


if __name__ == "__main__":
    main()
