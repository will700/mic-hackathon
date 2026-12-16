# Nuclei in light microscopy: does the general judge work on images nothing like ours?

- **Added:** 2026-12-16, Yoel
- **Why it matters:** The strongest demonstration of generality, but only worth it once the general judge exists. If it fails, we name the limit.
- **How:** One small 2D set from the table in the source note, after checking its licence and that it has real labels. Candidates from 3 or more public models or thresholding. Report spot and order, per image.
- **Time:** 2 hours
- **Needs:** the general judge (the item above)
- **Owner:** Will (day run), since 2026-12-16
- **Source:** docs/notes/2026-12-15-ambitious-ideas.md, the section on other kinds of segmentation
- **Result:** 2026-12-16. Works: BBBC038 / DSB 2018 (CC0), 120 images, 10 candidates (thresholds + Cellpose): spot 0.86 from one mask, 0.88 from all; order 0.56 / 0.74. Mostly threshold candidates, so a first check, not proof. Details: `workspaces/will/dayrun/e30/report_e30.md`
