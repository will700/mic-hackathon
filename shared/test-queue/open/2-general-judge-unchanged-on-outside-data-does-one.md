# General judge, unchanged on outside data: does one function with no object settings rank and spot bad masks?

- **Added:** 2026-12-16, Yoel
- **Why it matters:** If it holds, the write-up can say the tool works on objects we never designed for, with a number, and the app can offer 'Something else'. If it fails, we say it is for three kinds of object and needs tuning for a new one.
- **How:** One judge function for an unknown object: agreement for 3 or more masks, loose pieces + borders on real edges for 1 or 2, always Review, with a map. No numbers fitted per object. Run it as it is on SynapseNet (37 volumes) and MitoEM (21 volumes), real labels, and on our three sets as if unknown. Report spot and order per dataset with intervals by volume, beside the object's own recipe. Check it with check-judge once the interface takes a fourth object.
- **Time:** 1 to 2 hours
- **Needs:** the workstation (the outside masks are there)
- **Owner:** nobody yet
- **Source:** docs/notes/2026-12-16-judge-for-any-object.md
