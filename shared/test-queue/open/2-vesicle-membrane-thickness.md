# Vesicles, one mask: does a membrane-thickness check catch the too-thick masks the reference trusts?

- **Added:** 2026-12-16, Will
- **Why it matters:** The reference model is too kind to vesicle masks drawn too thick (11 of the 15 bad masks it trusts). The literature gives a bilayer of about 5 nm, about 3 px if the voxel size is the source paper's. If an absolute thickness check separates those masks, add it beside the reference for one or two masks. If not, say it is a known blind spot.
- **How:** Median membrane thickness per mask on the given vesicle masks, one at a time. Our files carry no voxel size, so set the expected thickness from the other volumes' masks, not from the labelled ones. Report order inside a volume with and without it, on the vote (42 volumes) and once on the 5 labelled volumes. Earlier result to beat: thickness consistency scored 0.44 or less in the vesicle sweep; this is absolute thickness.
- **Time:** 1 to 2 hours
- **Needs:** Giorgia's view (she is listing the physics checks)
- **Owner:** nobody yet
- **Source:** `docs/notes/2026-12-16-day-run-ml-checks.md` (Trust); `docs/notes/2026-12-15-targeted-literature.md`, section 1; `docs/notes/2026-12-15-vesicle-signal-sweep.md`
