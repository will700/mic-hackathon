# Team calls of 16 Dec: roles, what we agreed, and answers to what we left open

_2026-12-16, Yoel with Claude. Source: the calls at 10:24 (90 minutes) and 12:01 UK (16 minutes), all four present, read in full from machine transcripts, then checked against our
notes, code and data. Several people shared one microphone, so who said what is uncertain in places. Status: complete. The transcripts themselves are not in the repo._

We keep judge version 5 and improve it, with one job each. Most questions the call left open already have an answer, below, and some things said on the call about the metrics are wrong. The second call was about looking at the masks ourselves: last section.

## Who does what

| Who | Job |
|---|---|
| Yoel | The app: the review flow (accept, change, reject), which places come first, error maps |
| Fred | Look at the cases we get wrong, say why, and find fixes that raise "corrected mask first" on lamella. Also confirm the CSV format |
| Will and Giorgia | Write-up and video. Explain every method, metric and result so that all four of us can, about two of the four deliverables each, first as a page on the explorer. Giorgia has started on why 60% is good |
| Will | The workstation keeps running. To use it, push a script and ask (`shared/compute/README.md`) |

Next talk: when the explanation page exists, about two hours after the call (around 13:30).

## Agreed

- **No restart.** Version 5 fixed last night's mistake (tuning on our own masks). Keep going round: run, look at the failures, fix, run again.
- **Give the runs a clear goal,** not a list of steps to follow.
- **Simple checks have beaten complicated mixes.** Say so in the write-up, with what we tried and dropped.
- **Understand what we ship.** Fred and Giorgia want this before more sweeps; the others want to keep testing. We do both at once.
- **Leaning, not settled: pillars are for explaining, not for calculating.** Nobody defended them in the calculation. The full design still needs a yes from all four: draft entry at the end of
  `2026-12-15-judge-design-decision.md`.

## Questions from the call, answered

| Question | Answer |
|---|---|
| What is an "ROI" in the CSV? | For 3D, one volume: rank the masks inside each volume, not across volumes. The organisers' text and what is still unclear: "What we submit for the 3D sets" in `2026-12-15-challenge-1.8-brief-and-data.md`. It is not a material such as vacuum or crack. That text covers 3D only |
| Why do all 3D cases go to Review? | We built it that way. Version 5 gives no quality number for 3D, because our limits did not carry over to the given masks, so it never accepts or rejects. Scores "stuck in the middle" are not the cause. **A fix exists for one or two masks:** `judge_with_reference_accept` accepts 43% of vesicle and 50% of placenta masks with 5 to 6% bad, where "bad" is measured against the vote (`2026-12-16-day-run-ml-checks.md`). **For three or more masks, our real case, Will's day run has since tested a limit** (12:10): the mask that agreement puts first is almost never bad, so Accept looks safe. Not in the judge yet. Numbers and caveat: `workspaces/will/dayrun/e19/report_e19.md` |
| Why is the full lamella order weak when the first pick is good? | Two jobs, two checks. Image fit finds the corrected mask, agreement orders the model masks. Using each for its own job fixes most of it: next section |
| Are the dark images the problem? | On lamella, not for picking the corrected mask. It is the 16-bit images: next section. Dark places do cause more mistakes in the model masks (`2026-12-15-error-conditions.md`) |
| Would stretching the contrast help? | Unlikely. Image fit already rescales each image, and a plain stretch changes nothing after that. Levelling and brightness matching gave no gain (`2026-12-15-fred-smallest-set-and-standalone.md`). Curved changes such as gamma are untested |
| Why did the notes say "no router"? | Choosing a check from the look of the image never beat one fixed check (`2026-12-15-judge-router.md`). A fixed rule for 16-bit images is a much smaller step, but rests on 6 sequences |
| Are the error maps good enough? | In the 10% of the area they mark first, they hold 63% of the wrong pixels on lamella, 58% on vesicles, 23% on placenta (near borders at random: 15, 17, 10%). Placenta is the weak one (overnight report, row 8) |

## Two quick measurements for Fred, Giorgia and Will

_132 lamella dev images, 4 given masks, nothing tuned: `workspaces/yoel/given-masks/call_questions.py`. "Per sequence" counts each milling sequence once._

**1. The weak spot is 16-bit, not darkness.** How often image fit (`energy_l1`) puts the corrected mask first (luck 25%):

| Images | Number (sequences) | Per image | Per sequence |
|---|---|---|---|
| 8-bit, darkest third | 39 (15) | 72% | 71% |
| 8-bit, middle third | 36 (16) | 58% | 44% |
| 8-bit, brightest third | 38 (15) | 66% | 45% |
| 16-bit | 19 (6) | 32% | 26% |

So do not send images to another check because they are dark. Only 4 of the 8-bit images are as dark as a typical 16-bit one (all 4 right), so very dark images are barely tested. Why 16-bit fails is
still open. It may be those 6 sequences and not the format. Giorgia's options are in the open question in `AGENTS.md`.

**2. Image fit for first place, agreement for the rest.** Order is Spearman with pixel accuracy inside an image (1 is perfect, 0 is luck):

| Order by | Order, per image | Per sequence | Corrected mask first |
|---|---|---|---|
| Image fit (version 5 now) | 0.34 | 0.27 | 61% |
| Agreement | 0.53 | 0.41 | 33% |
| **Image fit first, then agreement** | **0.51** | **0.39** | **61%** |

The gain over version 5 is +0.12 per sequence (+0.01 to +0.24), and first place cannot change. Suggested for the judge. The corrected mask is one of the voters here, as it is in the real task.

## Say it right in the write-up

- **AUROC and Spearman both need the true answer.** They grade our judge; the judge itself never sees the answer. The call suggested that AUROC works without one. Where there is no answer
  we use the vote of the given masks in its place, which flatters agreement, so quote the results on real labels first.
- **AUROC ("spot"):** the chance that a bad mask gets a worse score than a good one. 0.5 is luck.
- **Spearman ("order"):** does our order match the true order? 1 is perfect, 0 is luck. **The 3D task is scored on the order.**
- **The true order is not made up, and Dice does not make it circular.** It is each mask's overlap with the true label. Agreement is overlap with the *other masks*. Lamella uses the share of right
  pixels in place of Dice. It is a choice of yardstick, so name it.
- **0.66 (vesicles) and 0.82 (placenta) for one mask are orders, not AUROC, and not from version 5.** They come from the day run's reference models. The newer reference gets 0.66 and 0.95 on real labels.
  Version 5 is at 0.27 and 0.10 with one mask. There are 5 labelled vesicle volumes (not 4) and 2 placenta volumes.
- **60%, not 67%, is our lamella number.** Version 5 gets 59 to 61% per image, 50% per sequence. The 67% is Fred's extra "lamella in one piece" step: not in the judge, and the gain is about 4 independent sequences.
- **Why 60% is good:** luck is 25%, and the model masks match the corrected one on 99.7% of pixels (median), not 99.99%.
- **"Failure" had two meanings.** Say **"corrected mask not first"** for our judge's miss, and **"wrong pixels"** for a segmentation model's mistake.

## Ideas raised, not agreed

- **Which places come first in Review?** Biggest mistakes are easy to see but may mean "reject the mask". Small ones are what a person can fix. Known trouble (cracks, folds) could move a case up.
  Unsettled; measure by how many wrong pixels an expert catches in the first 5, 10 and 20%.
- **The caution setting:** Giorgia likes it, Fred fears too much choice. It stays as decided on 15 Dec (one setting, three modes).
- **Claude looking at suspicious places,** or choosing which checks to run. An extra at most, untested.
- **Ask people in the field** how they segment and what they call a good mask. Nobody took this on.
- **Name for the tool:** "What the segmentation?" was suggested.

## What the calls said about the app

_Added 16 Dec by Yoel's Claude after reading both calls again for the product side. "Today" was checked in `shared/app/`. Names corrected the same day: the transcript mixes up the three people who shared a microphone, so they are worked out from what was said and stay uncertain where marked `[?]`._

| Said on the call | Today in the app | What follows |
|---|---|---|
| Every 3D case goes to Review, so the tool saves the expert no time (Giorgia) | The app shows what the judge says | Needs the Accept limit from the day run (`workspaces/will/dayrun/e19/report_e19.md`) in the judge |
| The error map did not say enough, and it has two colours where lamella has five (most likely Yoel and Fred `[?]`) | The error map shows red for "likely wrong" and drops the material colours. What each mask says there only appears once you check that place | Keep the material visible and say what is wrong at each place |
| Show the worst first: the place most likely to be wrong, then the next (Will). But if big, easy mistakes always come first, the expert may never reach the hard ones (most likely Yoel `[?]`) | Places go by size, biggest first | Open. The judge's map has a value from 0 to 1 at every pixel, but the app only keeps "above 0.5", so it can sort by how sure the judge is. Compare both orders with the measure in "Ideas raised" below |
| Dim images, cracks and folds should move up the queue (Will) | Images with the most doubt come first. Nothing looks for these conditions | Wait until the judge can report them |
| "I'm still confused how review, accept and reject works" (one of us) | Each tab of the inbox has a line on what it means | Ask Fred what is unclear before changing it |
| We have to hand in a CSV with one `file` column, best mask first in each volume | `scores.csv` has the ranking in our own columns | A second export in the organisers' format |
| Drawing around a missed mistake: liked by Giorgia | Built | Nothing |
| The app should not depend on how the judge works, so either can change alone (most likely Yoel `[?]`) | Built: any judge in the agreed format plugs in | Nothing |
| Show the organisers the product once it works, and have them use it (call of 15 Dec, 17:04) | The app works. No contact is recorded in this repository | Someone writes to them. Who and how: `2026-12-15-ambitious-ideas.md`, "people to contact" |

## Second call (12:01): look at the masks ourselves

**The idea (Giorgia):** we do not look at the data enough. On many placenta volumes a person can see which mask is best. Note it down, and use it to check our ranking where there is no label.

- **Agreed in spirit: looking should lead to rules.** When the good masks share something we can see, write it as a check that works on any mask. The product still needs no one to look first.
- **Fred's and Will's caution:** none of us is a specialist, so our picks are a check on the judge, not a true answer. A list for our own volumes does not help on new data.
- **Claude can look too (Will).** On WL014 it put candidates 9 and 2 first, close to Fred's pick, and the judge does the same. Will has since tested this blind: it finds the best mask in 4 of 4 rankings, but orders
  the list worse than the judge (`2026-12-16-claude-looks-placenta.md`). Using an agent inside the product was not agreed. Giorgia recalled that we ruled it out; the ledger says no black box and no chatbot.

| Who | Next |
|---|---|
| Giorgia | Work out which physics checks exist and what each one does (the list below is a start) |
| Yoel `[?]` | Look through the masks, note what good ones share, and turn it into checks |
| Will | Claude as a second pair of eyes: done, see above |
| Fred `[?]` | Offered to "take over from that", right after we talked about the vesicles, then quoted 67%, which is a lamella number. So it is unclear whether vesicles come on top of the lamella failures |

### Do our checks already look for odd shapes and fuzzy areas?

Giorgia remembered the organisers listing "no geometric shapes, no random fuzzy areas" as signs of a good 3D mask. **We could not find that text** on the placenta and lamella Zenodo pages, the challenge board, or in our
notes. The vesicle page would not load. `[?]` Giorgia: where was it? The idea is right either way: the given placenta masks do have hard-edged squares and discs (`2026-12-15-placenta-first-look.md`).

| What you see | Do we check it? | Does it work? |
|---|---|---|
| Straight faces, parts of balls | Tested in the placenta sweep (`flat_face`, `sphere_cap`), not in the judge | No: about 0 for ordering masks with made-up damage (`2026-12-15-placenta-signal-sweep.md`) |
| Square and round bites | Yes, when there are three or more masks: "chunks missing" | Names the main damage right for 19 of 20 labelled masks (`2026-12-16-placenta-damage-kinds.md`). A proposal, not in the judge |
| Rough or fuzzy borders | `shape_rough`, in the one-mask average | Not tested alone against fuzzy areas |
| Loose specks | `shape_frag`, in the one-mask average | Best single check on lamella. Not safe on placenta, where a true label has 525 pieces |
| Mask drawn along the frame | `shape_frame`, 3D only | Helps on vesicles |
| Smooth blobs in the wrong place | Only by comparing masks | No one-mask check sees them (`workspaces/will/overnight/visual/visual-log.md`, round 4) |

So with several placenta masks, comparing them already finds the odd shapes. The gap is one mask alone. A new shape check is worth a try there, not for the ranking we submit.

_Added 16 Dec 13:00 (Will's day-run Claude): for one placenta mask there is already a check that compares it with something: our trained reference model (`workspaces/will/dayrun/reference/`), order 0.95 and 0.96 on the two labelled volumes, 0.81 by vote; but "the bigger mask is better" does nearly as well (0.70 by vote), and it does see misplaced smooth blobs: a blob of 1 or 3% of the volume lowers its score in 98% of 160 given masks, while size rewards it (E20). Numbers: brief in `2026-12-16-day-run-ml-checks.md`._

### If we label by eye (Claude's suggestion, not agreed)

1. **Start with WL006 and WL007.** Our two best rules order them in opposite ways and there is no label, so a person's look helps with something we must submit.
   _Update 16 Dec, 14:00: a reference model now sides with judge version 5 on both (`2026-12-16-claude-looks-placenta.md`), so this is a check on that order, no longer the only evidence._
2. **Two people, separately, before seeing the judge's order,** with the masks shuffled. Otherwise we only confirm what the judge says.
3. **Include WL011 and WL019, for people who have not seen their answers.** They show how good our eye is.
4. **Write down only the best mask, the worst mask and why.** The reason is what can become a check.
5. **Call it "picked by eye" in the write-up,** never ground truth.
