# Lamella with only a lab's own model masks: does agreement pick the best mask better than image fit?

- **Added:** 2026-12-16, Will (day run)
- **Why it matters:** E33: image fit (the shipped lamella order) barely beats random on pools of our own models' masks. If agreement does better there, the judge could order model-only pools by agreement.
- **How:** Our 8 lamella models' masks per dev image (cross-fitted), all 8 and 3 random: first mask by agreement, by agreement after the one-piece rule, against image fit (E23b) and random; pixels lost against the best, per sequence.
- **Time:** 20 min
- **Needs:** nothing
- **Owner:** Will (day run), since 2026-12-16
- **Source:** workspaces/will/dayrun/e33/report_e33.md
