"""Writes docs/methods-reviewed.md from shared/explorer/web/techniques.json, the one home of the 40 methods we reviewed.
The video points to that page ("it's on our GitHub"). Change a method in techniques.json, then run: python3 workspaces/will/video/methods_doc.py"""
import json, pathlib, collections
REPO = pathlib.Path(__file__).resolve().parents[3]; D = json.load(open(REPO / "shared/explorer/web/techniques.json")); T = D["techniques"]
FIT = {"good": "fits", "partial": "partly", "poor": "poor fit"}; cell = lambda x: str(x).replace("|", "/").replace("\n", " ")
out = ["# The 40 methods we reviewed, and where each fits", "",
       "_Made by `workspaces/will/video/methods_doc.py` from `shared/explorer/web/techniques.json`: change a method there, not here. The review was written on 15 Dec 2026, before our experiments (sources opened that day, mostly abstracts); which methods went into the judge was decided by testing, not by the papers._", "",
       "Forty published ways to score a segmentation without the true answer, in eight families. For each: the paper, how well it fits our three datasets (lamella, 2D FIB-SEM; vesicles, 3D cryo-ET; placenta, 3D X-ray), and the assumption that can break it. What the judge in Grounded uses, and the paper behind each part: section 7 of [`notes/2026-12-15-targeted-literature.md`](notes/2026-12-15-targeted-literature.md). Our own results: [`notes/2026-12-16-best-results-by-deliverable.md`](notes/2026-12-16-best-results-by-deliverable.md).", ""]
fam = collections.OrderedDict()
for t in T: fam.setdefault(t["family"], []).append(t)
for f, ts in fam.items():
    out += [f"## {f}", "", cell(D["family_notes"].get(f, "")) if isinstance(D["family_notes"].get(f, ""), str) else "", "", "| Method | Paper | Lamella | Vesicles | Placenta | What can break it |", "|---|---|---|---|---|---|"]
    for t in ts:
        papers = "; ".join(f"[{cell(s['cite'].split('. ')[0])}]({s['url']})" if s.get("url") else cell(s["cite"].split(". ")[0]) for s in t["sources"])
        fit = t["fit"]; out.append(f"| **{cell(t['name'])}.** {cell(t['short'])} | {papers} | {FIT.get(fit.get('fibsem'), fit.get('fibsem'))} | {FIT.get(fit.get('cryoet'), fit.get('cryoet'))} | {FIT.get(fit.get('placenta'), fit.get('placenta'))} | {cell(t['assumption_that_can_break'])} |")
    out.append("")
(REPO / "docs/methods-reviewed.md").write_text("\n".join(out)); print(len(T), "methods,", len(fam), "families")
