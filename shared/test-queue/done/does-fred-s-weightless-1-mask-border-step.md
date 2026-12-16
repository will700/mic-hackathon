# Does Fred's weightless 1-mask border-step error map beat Judge v6's fallback map when ONNX weights are absent?

- **Added:** 2026-12-16, Fred
- **Why it matters:** When a lab runs Judge v6 on one mask without trained ONNX reference weights (or on a new object), v6 falls back to fit_self; if Fred's border-step error map catches more wrong pixels at 10% area than v6's fit_self fallback, adopt it as the weightless fallback in judge_v6 (otherwise keep fit_self).
- **How:** Compare workspaces/fred/standalone/error_maps.py (step) against judge_v6's weightless fit_self error map on the 132 lamella dev images (396 given model masks, recall at 5% and 10% area, plus runtime).
- **Time:** 10 min
- **Needs:** CPU (Will day run or Yoel)
- **Owner:** Will (day run), since 2026-12-16
- **Source:** workspaces/fred/standalone/error_maps.py; docs/notes/2026-12-15-fred-smallest-set-and-standalone.md
- **Result:** 2026-12-16. Beats v6's weightless self-fit map by far (85% vs 23% of wrong pixels in the top 10%), but a plain border band with no image does as well (86%). Suggest the plain band as v6's weightless fallback; v6 with its model gets 95%. Details: `workspaces/will/dayrun/e42/report_e42.md`
