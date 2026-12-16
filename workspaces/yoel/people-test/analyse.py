# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow"]
# ///
"""The table of PLAN.md from the files in results/: uv run workspaces/yoel/people-test/analyse.py
Needs data/fibsem for the corrected masks. Refuses until all four are done, so that nobody sees a score before. --anyway is only for trying it out."""
import gzip, json, pathlib, sys
import numpy as np
from scipy.stats import beta
import make

HERE = pathlib.Path(__file__).parent
PEOPLE, SEEN = 4, .01   # SEEN: more than 1% of the pixels wrong
OURS = 19 / 70          # real mistakes among such places in the images that wait for a person in the app (33 of 132 dev images, 16 Dec)
KEY = json.loads((HERE / "set/questions.json").read_text(encoding="utf-8"))


def layer(part, name):
    c = next(c for c in json.loads((HERE / "set" / part / "run.json").read_text(encoding="utf-8"))["cases"] if c["id"] == name)
    return c, np.frombuffer(gzip.decompress((HERE / "set" / part / "cases" / f"{name}.masks.gz").read_bytes()), "<u2").reshape(-1, c["size"][1], c["size"][0])[0]


def right():
    """{question: (the right material, is the mask under review wrong, what it says, what the others say)} and {mask in a series: share of its pixels that are wrong}."""
    places, masks = {}, {}
    for q in KEY["ab"]:
        c, v = layer("ab", q["name"]); f = c["masks"][0]["flags"][0]; k = int(np.bincount(make.truth(q["case"])[v >> 4 == 1]).argmax())
        places[q["name"]] = k, k != f["says"], f["says"], f["others"]
    for s in KEY["series"]:
        for name, (case, _) in zip(s["names"], s["cases"]):
            masks[name] = float(((layer("series", name)[1] & 15) != make.truth(case)).mean())
    return places, masks


def exact(k, n):
    return (beta.ppf(.025, k, n - k + 1) if k else 0, beta.ppf(.975, k + 1, n - k) if k < n else 1)


def together(table, series=None):
    """table: people x questions, 1 right, 0 not, nan where it does not count. The mean of the people, and an interval from drawing people and questions again.
    series: which one each column belongs to. Those go together, as one question is a whole series."""
    rng, t = np.random.default_rng(0), np.array(table, float); n = len(t); sets = [np.flatnonzero(np.array(series) == s) for s in dict.fromkeys(series)] if series else [[k] for k in range(t.shape[1])]
    draws = []
    for _ in range(10000):
        some = t[rng.integers(0, n, n)][:, np.concatenate([sets[k] for k in rng.integers(0, len(sets), len(sets))])]
        if not np.isnan(some).all():
            draws.append(np.nanmean(some))
    return np.nanmean(t), *np.quantile(draws, (.025, .975))


pc = lambda x: "-" if x is None or np.isnan(x) else f"{100 * x:.0f}%"
span = lambda a, b: f"{pc(a)} to {pc(b)}"


def main(folder=HERE / "results", anyway=False):
    found = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(pathlib.Path(folder).glob("*.json"))]
    done, half = [d for d in found if d["done"]], [d["letter"] for d in found if not d["done"]]
    if len(done) < PEOPLE and not anyway:
        raise SystemExit(f"{len(done)} of {PEOPLE} are done{f', and {len(half)} stopped halfway' if half else ''}. Nobody sees a score before all are.")
    if not done:
        raise SystemExit("No results yet.")
    places, masks = right(); ab = [q["name"] for q in KEY["ab"] if not q["practice"]]; series = [s for s in KEY["series"] if not s["practice"]]; others = [(s["names"][0], n) for s in series for n in s["names"][1:]]
    said = lambda d, q: (lambda v, p: p[2] if v == "mask" else p[3] if v == "others" else v)(d["answers"][q]["says"], places[q])
    score = np.array([[float(said(d, q) == places[q][0]) for q in ab] for d in done]); wrong = np.array([places[q][1] for q in ab])
    out = np.array([[float(n in d["answers"][s]["unticked"]) for s, n in others] for d in done]); bad = np.array([masks[n] > 1 - make.LINE for _, n in others]); clear = np.array([masks[n] > SEEN for _, n in others])
    sec = lambda d, qs: np.median([d["answers"][q]["seconds"] for q in qs]); pick = lambda t, on: np.where(on, t, np.nan)
    print(f"{len(done)} people, none of them a specialist. {len(ab)} places ({wrong.sum()} real mistakes), {len(series)} series with {len(others)} masks to look at ({bad.sum()} bad, {clear.sum()} of them with more than 1% wrong).{f' Stopped halfway and not counted: {len(half)}.' if half else ''}\n")
    print("| | A or B right (95%) | Real mistakes caught | False alarms recognised | Not sure | Seconds each | Bad masks found (95%) | With more than 1% wrong | Good masks unticked | Seconds each series |\n|---|---|---|---|---|---|---|---|---|---|")
    for d, s, o in zip(done, score, out):
        print(f"| {d['letter']}{' (knows the images)' if d['knows_the_images'] else ''} | {pc(s.mean())} ({span(*exact(int(s.sum()), len(s)))}) | {pc(s[wrong].mean())} | {pc(s[~wrong].mean())} | {sum(d['answers'][q]['says'] == 'unsure' for q in ab)} | {sec(d, ab):.0f} | {int(o[bad].sum())} of {bad.sum()} ({span(*exact(int(o[bad].sum()), int(bad.sum())))}) | {int(o[clear].sum())} of {clear.sum()} | {int(o[~bad].sum())} of {(~bad).sum()} | {sec(d, [s['names'][0] for s in series]):.0f} |")
    A, M, F, B, C, G = together(score), together(pick(score, wrong)), together(pick(score, ~wrong)), *(together(pick(out, x), [s for s, _ in others]) for x in (bad, clear, ~bad))
    print("| **Together** | " + " | ".join([f"**{pc(A[0])}** ({span(*A[1:])})", f"{pc(M[0])} ({span(*M[1:])})", f"{pc(F[0])} ({span(*F[1:])})", "", f"{np.median([sec(d, ab) for d in done]):.0f}", f"**{pc(B[0])}** ({span(*B[1:])})", f"{pc(C[0])} ({span(*C[1:])})", f"**{pc(G[0])}** ({span(*G[1:])})", f"{np.median([sec(d, [s['names'][0] for s in series]) for d in done]):.0f}"]) + " |")
    print(f"\nAt the app's own mix, where {pc(OURS)} of such places are real mistakes, the same people would be right in {pc(OURS * M[0] + (1 - OURS) * F[0])}. Our simulation had 72% (62 to 82%) at half and half, and assumed 70% found and 5% unticked by mistake.")
    print("\nWhat PLAN.md says to say:\n- Part 1: " + (f"we could not show that people without training do better than luck at these places ({pc(A[0])}, {span(*A[1:])})." if A[1] <= .5 else f"{len(done)} people who are not specialists got {pc(A[0])} of hard places right ({span(*A[1:])}). Our simulation had 72%." if A[0] >= .7 else f"better than luck, and worse than our simulation ({pc(A[0])}, {span(*A[1:])}, against 72%).")
          + "\n- Part 2: " + (f"{len(done)} people without training missed more than half of the bad masks ({pc(B[0])} found, {span(*B[1:])}). \"Half the work, about 5% bad\" goes, or stands beside this number." if B[0] < .5 else f"they found {pc(B[0])} ({span(*B[1:])}). Use the numbers of Test 5 for a person who finds half: 5.5 to 6.6% bad, up to 11%." if B[0] < .7 else f"they found {pc(B[0])} ({span(*B[1:])}), as our simulation assumed (70%).")
          + (f"\n- They unticked {pc(G[0])} of the good masks, more than the 10% we allow for: extra looks, and nothing bad gets through." if G[0] > .1 else ""))


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if not a.startswith("-")][:1] or [HERE / "results"], anyway="--anyway" in sys.argv)
