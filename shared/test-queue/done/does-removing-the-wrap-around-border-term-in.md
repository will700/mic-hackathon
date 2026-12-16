# Does removing the wrap-around border term in energy_l1 (np.roll counts the image's opposite edges as borders) change how often the corrected lamella mask comes first?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** Expert review P1-4: the shipped lamella order uses energy_l1, whose border count wraps around the image. If the fix changes the corrected-first rate, the judge should take it; if not, say it is harmless.
- **How:** E24 cache setting: 132 dev images, 20 image-fit seeds, energy with np.roll borders vs interior-only borders, alone and after the one-piece rule; per image and per sequence with intervals; images changed.
- **Time:** 20 min
- **Needs:** the workstation
- **Owner:** Will (day run), since 2026-12-16
- **Source:** docs/notes/2026-12-16-expert-review.md (P1-4)
- **Result:** 2026-12-16. Harmless: interior-only borders change the pick in ~0.1 image per seed; corrected-first 66.3% / 55.5% (with one piece) either way. Details: `workspaces/will/dayrun/e37/report_e37.md`
