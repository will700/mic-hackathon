# How far apart do two careful people draw the same lamella border?

- **Added:** 2026-12-16, Will
- **Why it matters:** The lamella masks match on 99.7% of pixels. If most of the difference between candidates is smaller than the distance between two people's outlines, 'find the corrected mask' is partly unwinnable, and we can say so with a number instead of an argument. No published electron microscopy study gives this distance.
- **How:** Two of us redraw the same 5 lamella dev images (and a few vesicle slices if time), separately. Take the 95th percentile of the distance between the two outlines as the tolerance. Report the share of candidate disagreement that sits inside it, and surface Dice at that tolerance.
- **Time:** 1 to 2 hours
- **Needs:** two people drawing
- **Owner:** nobody yet
- **Source:** `docs/notes/2026-12-15-targeted-literature.md`, section 4; idea E2 in `docs/notes/2026-12-15-ambitious-ideas.md`
