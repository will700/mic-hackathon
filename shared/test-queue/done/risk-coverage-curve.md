# What does our Accept trade-off look like as a risk-coverage curve?

- **Added:** 2026-12-16, Will
- **Why it matters:** The figure the published work uses (Zenk 2025): share accepted against share bad among the accepted. It puts our 68% and 5.9% on a curve a judge can read at a glance, and shows the cautious and lenient modes as points. No new experiment.
- **How:** Lamella: the 396 given model masks with the judge's cross-fitted scores (the data behind the threshold demo on the Explain tab). 3D: the E19 and E12 tables. One figure for the write-up and the Results tab; count lamella per sequence as well as per mask.
- **Time:** 30 to 45 min
- **Needs:** nothing
- **Owner:** Will (day run), since 2026-12-16
- **Source:** `docs/notes/2026-12-15-targeted-literature.md`, section 6
- **Result:** 2026-12-16. Figure on the Results tab (day_risk.webp): given masks keep the promise in all three; our own models' masks: placenta 85% accepted / 0% bad, lamella 11% / 40% by the strict line (none below 99% right), vesicles 81% / 42% (the cut is wrong, the order is fine). Details: `workspaces/will/dayrun/e26/report_risk.md`
