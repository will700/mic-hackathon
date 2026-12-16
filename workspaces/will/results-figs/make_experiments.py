# /// script
# requires-python = ">=3.10"
# ///
"""Every experiment the team ran, for the explorer Results tab: shared/explorer/web/results/experiments.json.

Reads, and merges in time order:
  workspaces/will/results-figs/experiments_earlier.tsv   hand-written, 15 Dec and teammates' checks
  workspaces/*/**/results.tsv                            any run log with the columns time, experiment, why, result, seconds, kept
                                                         (the overnight run, the day run, and future runs)
Rerun after any experiment finishes:  uv run workspaces/will/results-figs/make_experiments.py
"""
import csv, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "shared/explorer/web/results/experiments.json"
RUNS = {"overnight": ("Will (overnight run)", "2026-12-15", "15 Dec 22:25"),     # folder -> who, start date, label
        "dayrun": ("Will (day run)", "2026-12-16", "16 Dec 09:20"),
        "judge100": ("Will", "2026-12-16", "16 Dec 16:30")}


def dataset(text):
    t = text.lower()
    hits = [d for d, keys in [("lamella", ["lamella", "pt ", "pt borders", "milling"]), ("vesicles", ["vesicle", "membrain"]),
                              ("placenta", ["placenta", "wl0"]), ("SynapseNet", ["synapsenet"]), ("MitoEM", ["mitoem", "mitochondria"])]
            if any(k in t for k in keys)]
    return hits[0] if len(hits) == 1 else ("3D" if "3d" in t and not hits else "all")


def kept(v):
    v = (v or "").strip().lower()
    return "started" if v.startswith("run") else "kept" if v in ("yes", "y", "kept") else "dropped" if v in ("no", "n", "dropped") else "info"


rows = []
for r in csv.DictReader(open(ROOT / "workspaces/will/results-figs/experiments_earlier.tsv"), delimiter="\t"):
    rows.append(dict(date=r["date"], time=r["time"], who=r["who"], ds=r["dataset"], name=r["experiment"], why=r["why"],
                     result=r["result"], status=kept(r["kept"]), source=r["source"]))

for log in sorted(ROOT.glob("workspaces/*/**/results.tsv")):
    lines = log.read_text().splitlines()
    if not lines or not {"time", "experiment", "result"} <= set(lines[0].split("\t")):
        continue
    run = log.parent.name
    who, start, _ = RUNS.get(run, (log.parts[len(ROOT.parts) + 1].title(), None, None))
    day, last = start, None
    for r in csv.DictReader(lines, delimiter="\t"):
        t = (r.get("time") or "").strip()
        if not re.fullmatch(r"\d\d:\d\d", t):
            continue
        if start and last and t < last and t < "12:00" and last >= "12:00":    # passed midnight
            day = "2026-12-16" if day == "2026-12-15" else day
        last = t
        text = f"{r.get('experiment', '')} {r.get('why', '')} {r.get('result', '')}"
        rows.append(dict(date=day or "", time=t, who=who, ds=dataset(text), name=r.get("experiment", ""), why=r.get("why", ""),
                         result=r.get("result", ""), status=kept(r.get("kept")), source=str(log.relative_to(ROOT))))

rows.sort(key=lambda r: (r["date"], r["time"]))
OUT.write_text(json.dumps({"experiments": rows}, indent=0, ensure_ascii=False))
print(f"{len(rows)} experiments -> {OUT.relative_to(ROOT)}")
