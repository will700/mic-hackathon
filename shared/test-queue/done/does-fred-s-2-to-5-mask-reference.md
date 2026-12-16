# Does Fred's 2-to-5 mask reference-or-average-rank rule improve Judge v6 on small 3D mask sets?

- **Added:** 2026-12-16, Fred
- **Why it matters:** Judge v6 currently falls back to plain median Dice for 3-4 vesicle masks; if Fred's rule beats it on small given-mask draws and own-model draws without hurting large sets or Accept, adopt it in judge_v6 (otherwise keep the current fallback).
- **How:** In workspaces/yoel/judge-audit/judge_v6.py, test replacing the n=3-4 (and n=3-5) median-Dice fallback with the reference model or average rank of reference + agreement across 3-5 mask draws on the unlabelled 3D volumes (leave-out vote), the labelled volumes, and our 11 own trained models; report Spearman, best-first, Dice lost, and E22 Accept bad-rate.
- **Time:** 15 min
- **Needs:** workstation or CPU (Will day run or Yoel)
- **Owner:** Will (day run), since 2026-12-16
- **Source:** workspaces/fred/fewer-masks/fred_3d_v6_smallsets.py; workspaces/will/dayrun/e36/report_e36.md
- **Result:** 2026-12-16. Yes: Fred's average of reference and median-overlap ranks beats judge v6 for 3-5 given 3D masks (vesicles +0.09/+0.04/+0.46, placenta +0.12/+0.23/+0.13 order); v6's STAPLE at exactly 5 vesicle masks orders at 0.19 vs median 0.57 (real labels 0.46 vs 0.78); from 6 masks keep v6 Details: `workspaces/will/dayrun/e41/report_e41.md`
