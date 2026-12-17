# On the 37 held-back lamella images, does judge v7 beat the first-day brightness check when both are really run?

- **Added:** 2026-12-17, Will
- **Why it matters:** The holdout note estimates about 32 of 37 for the simple check from two percentages; judge v7 got 25. If a real run confirms it, we must not say v7 is better than plain image fit on new images, and the one-piece rule and the 16-bit step are suspects. If the simple check gets 25 or fewer, the caveat in the note goes. The judge stays frozen either way.
- **How:** Add the day-1 check (finding 2 of docs/notes/2026-12-15-findings-audit.md) as a second named judge to shared/night2/eval_holdout_locked.py and run it once on the same 37 images with the same shuffles. Report both counts and the images where they differ (paired). It opens the holdout a second time, for a comparison only.
- **Time:** 20 min
- **Needs:** all four's yes, as it opens the held-back images again
- **Owner:** nobody yet
- **Source:** docs/notes/2026-12-17-lamella-holdout-locked.md
