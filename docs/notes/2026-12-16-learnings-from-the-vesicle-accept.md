# What the vesicle Accept taught us, for the next experiments

_2026-12-16, Yoel with Claude. Source: the day run's tests E22, E31 and E32, and Yoel's answer to them. Status: proposals for how we test, nothing decided. No new experiment was run for this note._

The Accept limit for vesicles passed on the masks we were given and failed on masks from real models, and the first fix proposed (send every vesicle volume to a person) would have brought back the bottleneck the tool should remove.

## Five rules for the next tests

1. **Two numbers, always together: how much work is saved, and how much bad gets through.** A test that proposes to change Accept, Review or Reject states both, before and after. "Never accept" always wins on the second number alone. The
   limits that work for real vesicle models accept 39 to 46% at 9 to 14% bad (`workspaces/will/dayrun/e22/report_e22_fix.md`), and none of the masks we were given: that trade-off is the thing to discuss, not only on or off.
2. **Set a limit on the kind of mask it will be used on.** The given 3D masks seem to be copies of the answer with planted damage. Real models make other mistakes. Limits set on the given masks failed on our own models for vesicles and
   lamella, and held for placenta. So every promise needs a line that says which masks it was set on.
3. **Agreement is not proof.** Models can share a mistake, and then they agree. A second reference model did not help either, as it learned from the same vote (E31). What could help is evidence from elsewhere: a person's checks, real labels,
   or a measurement of the object itself. Two such tests wait in `shared/test-queue/`: `vesicle-membrane-thickness` and `does-synapsenet-s-own-cryo-vesicle-model-trained`.
4. **Say how bad.** With one vesicle mask, 39% of the accepted ones are below our line (overlap 0.797 with the vote), but 8% are below 0.70. A slightly poor mask and a useless one cost a lab very different things.
5. **Check the line before quoting the number.** The first figure was 48%. An audit made the line fair and it became 39%. A number that changes a verdict gets a second look first.

## The idea worth most: let the person's checks teach the limit

A lab checks a few of its own volumes in the app, and the app sets the limit for that lab from those answers. The work of checking then buys less work later. E32 says it can work: with one model and 5 checked volumes, the median lab
accepts 43% of the rest with 0% bad (`workspaces/will/dayrun/e32/report_e32.md`).

**Not known yet, so do not claim it:**
- It was tried for **one** of our eleven models on its own (`u3d_s0`). With masks from all eleven mixed, half of the labs end above 10% bad.
- The test knew the exact quality of each checked mask. A person only says "good" or "not good", and is sometimes wrong.

The test for both is in the queue: `does-a-lab-s-own-limit-work-for`.

**Tested since (Will's day-run Claude, 16 Dec 15:56, E32b):** both open points. Each of the eleven models on its own, with checked volumes that only say good or not good:
for vesicles, with 3 to 5 checked volumes and right answers, the median lab ends under 10% bad for all 11 models and accepts about half (46 to 54%); the shipped limit
accepts 88 to 100% of most models' masks with 19 to 43% bad. With 20% of the answers wrong it accepts less (32 to 36%) and the two mostly-bad models end above 10%.
Placenta: 3 volumes, 69% accepted, 0% bad. Truth is the vote of the given masks (fair leave-one-out line), not real labels. `workspaces/will/dayrun/e32/report_e32b.md`.

**Also tested (Yoel's Claude, 16 Dec 16:15), `workspaces/yoel/lab-learns/README.md`:** with real labels and the general judge's score it works on SynapseNet and only partly on mitochondria. Asking about the worst masks first teaches the tool almost nothing in the first
five checks; asking near the middle does. For a lab with one lamella model, one answer says a lot about the rest of a milling series. On the app's own list of today, with three models, it does not.
