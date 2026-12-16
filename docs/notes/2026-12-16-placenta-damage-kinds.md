# Placenta: naming the kind of damage in a mask from the other masks

_2026-12-16, Will with Claude. Source: `workspaces/will/damage-kinds/` (`damage_kinds.py`, `check.py`, `report.md`), run on WL014 (no
label) and on WL011 and WL019 (real labels). Status: tested; a proposal for the app, not in the team's judge._

With three or more placenta masks, the difference between one mask and the vote of the others can be split into six named kinds of damage,
and on the two labelled volumes the main kind named this way is the one the real label gives for 19 of 20 masks.

## Why

Will picked the best WL014 candidate by eye on the explorer and asked whether the way of looking could go into the tool. It has two parts:

- **Ordering the masks: already in the judge.** Judge version 5 (`workspaces/will/overnight/judge/`) orders WL014 with file 160 first and 049
  second (site: Candidates 9 and 2), the same as the pick by eye. Nothing to add.
- **Saying what is wrong with each mask: not in the judge.** Its placenta reason is one number ("Overlap 0.84 with an image-weighted vote of
  the other 9 masks"). The day run's four kinds (`workspaces/will/dayrun/e10/`) say "too thin" for every given placenta mask, which is true
  and tells the reviewer nothing. By eye the given masks fall into clear groups: shrunk all round, square and round bites, extra bits.

## The six kinds

Against the vote "at least 3 of the other masks" (the given masks mostly leave tissue out, so a plain majority is too thin), on the half-size
volume the judge uses:

| Kind | Rule |
|---|---|
| thinner at the edges | missing, in an even shell under the tissue surface |
| small holes | missing, deeper than the shell, thin |
| chunks missing | missing, deeper than the shell, thick: the square and round bites |
| wider at the edges | extra, in an even band outside the surface, or thin |
| blobs added | extra, beyond the band, thick |
| loose specks | extra, in pieces that do not touch the voted tissue |

The shell's depth is measured for each mask, not set: the median distance from the vote's surface to the mask. It is 0 when most of the
surface is covered, however much is bitten out elsewhere. "Thick" means it survives an opening with a ball of radius 2 voxels.

## What was found

- **WL014, by eye (slice 212):** the named kinds match what a person sees. Files 063, 068, 071 and 134 are thinner at the edges, 086 and 197
  have chunks missing, 007 and 139 are wider at the edges with small holes, and 160 and 049 differ from the others only by a thin band
  (4% and 6% of the tissue). Picture: `workspaces/will/damage-kinds/wl014_kinds.png`.
- **WL011 and WL019, real labels:** main kind named right for **19 of 20** masks. Always naming the commonest kind (chunks missing) would
  be right for 16 of 20. The amount of each kind is recovered too: rank correlation over the 20 masks between the share from the other
  masks and the share from the real label is 0.98 for chunks missing, 0.92 for thinner at the edges and 0.82 for small holes.
- **The three "extra" kinds are barely tested:** the given masks in the labelled volumes add almost nothing (0.6 to 0.7% of the tissue on
  average), and the correlations there are 0.58 to 0.68.
- **"Wider at the edges" is relative, not a fault.** The vote is itself a little thin, so the fullest clean mask reads as wider than the
  others. On WL014 the two best masks carry this sentence. The wording says "against the vote of the other masks" for that reason.

## How sure

- 20 masks in 2 volumes, and candidates come in near-duplicate pairs, so 19 of 20 is a small number of independent cases.
- The shell rule was changed once. The first rule (a fixed thickness) called deep even shrinkage "chunks missing" on WL014 and was replaced
  after looking at WL014 only. Both rules were then scored on the labelled volumes, so those two volumes were scored twice for this check;
  no number was chosen on them.
- These volumes have been scored several times by other checks (see the judge's README).
- Placenta only. For vesicles the day run's kinds already work (92% on real labels).

## In the app's format

`workspaces/will/damage-kinds/judge_with_kinds.py:judge_with_kinds` is judge version 5 unchanged (same order, scores, map and verdict)
with the sentence added to each mask's disagreement reason for placenta with three or more masks, for example:
"Overlap 0.85 with an image-weighted vote of the other 9 masks. Against the vote of the other 9 masks: chunks missing (17% of the tissue)."
It passes `check-judge`. **Cost:** a full placenta volume with 10 masks takes 84 s on the workstation instead of 16 s (about 7 s a mask,
three distance maps each). `damage_kinds()` also returns a label map of the six kinds, which the judge's interface has no place for yet.
