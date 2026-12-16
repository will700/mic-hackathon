# Does border roughness alone find 3D masks with fuzzy areas?

- **Added:** 2026-12-16, Will
- **Why it matters:** Giorgia recalled 'no random fuzzy areas' as a sign of a good 3D mask. `shape_rough` is in the one-mask average but was never scored alone against fuzzy damage. If it works, we can name that mistake in words.
- **How:** Add fuzzy patches to good masks (as the sweeps added other damage), score `shape_rough` alone, then check it on the given placenta and vesicle masks against the vote.
- **Time:** 1 hour
- **Needs:** nothing
- **Owner:** Will (day run), since 2026-12-16
- **Source:** `docs/notes/2026-12-16-team-call-roles-and-next-steps.md`, the table of odd shapes
