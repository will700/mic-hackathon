# General judge, unchanged on outside data: does one function with no object settings rank and spot bad masks?

- **Added:** 2026-12-16, Yoel
- **Why it matters:** If it holds, the write-up can say the tool works on objects we never designed for, with a number, and the app can offer 'Something else'. If it fails, we say it is for three kinds of object and needs tuning for a new one.
- **How:** One judge function for an unknown object: agreement for 3 or more masks, loose pieces + borders on real edges for 1 or 2, always Review, with a map. No numbers fitted per object. Run it as it is on SynapseNet (37 volumes) and MitoEM (21 volumes), real labels, and on our three sets as if unknown. Report spot and order per dataset with intervals by volume, beside the object's own recipe. Check it with check-judge once the interface takes a fourth object.
- **Time:** 1 to 2 hours
- **Needs:** the workstation (the outside masks are there)
- **Owner:** nobody yet
- **Source:** docs/notes/2026-12-16-judge-for-any-object.md
- **Result:** 2026-12-16. One function (workspaces/will/dayrun/reference/judge_general.py, passes check-judge): spots the worst quarter of real model masks from one mask at 0.91 SynapseNet, 0.75 mitochondria (all masks 0.97, 0.83); on our three as unknown 0.88-0.91 (0.84-0.98 with all). On the given 3D masks one at a time it is at luck (0.49 vesicles, 0.65 placenta); given lamella 0.84. Details: `workspaces/will/dayrun/e27/report_e27.md`
