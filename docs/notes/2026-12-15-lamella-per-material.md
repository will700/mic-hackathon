# Lamella: which material each model gets wrong, and whether one mask alone shows it

2026-12-15, Will with Claude, for Fred's request (`workspaces/fred/request-for-will-per-class.md`). Source: full-resolution
run on the 132 dev images, code in `workspaces/will/per-class/`, all numbers in its `results.md`. Status: done, first pass.

**Audit, 15 Dec 22:00 (Will with Claude):** The hit rate ranks a single image's three masks, so it needs two or more masks; it is not one-mask. Edges blame model_2 at near its base rate; when the worst mask is not model_2, lamella hits are 57% (n = 44). On the 39 large failures, always blaming model_3 (35) beats edges (31). Vacuum is 89% in `results.md`. Details: `2026-12-15-findings-audit.md`.

Edges along a material's border, graded on one mask alone, find the worst model mask per material better than
always blaming the usually-worst model, for lamella and vacuum. This is much better than Fred's half-resolution laptop run.

## Where the models fail (Dice against proofread, 95% intervals re-drawing milling sequences)

- **Cracks are the weak material by far:** mean Dice 0.46 (model_1), 0.77 (model_2), 0.60 (model_3). Only 32 images
  have cracks in either mask, from few sequences, so intervals are wide.
- **Pt next:** model_3 mean 0.92, below 0.9 in 16% of images (7 sequences). model_1 is below 0.9 in 12%, from 4 sequences.
- **Two kinds of failure, as Fred found:** model_2 is most often the worst for Pt, lamella and vacuum (59%, 66%, 72% of
  images where the models differ), but by small amounts (vacuum mean 0.995). model_3 has the rare large failures
  (vacuum below 0.9 in 8% of images, 3 sequences). model_1 is almost never the worst outside cracks.

## One-mask grades (hit = flags the mask with the lowest Dice; luck 33%)

| Material | Always blame the usual worst | Edges, setting chosen by CV | Best fixed edges setting | Image fit, CV | Physics |
|---|---|---|---|---|---|
| Pt | 59% (42–80) | 62% (45–81) | 62%, 3 px, flat field | 41% | 33% |
| Lamella | 66% (50–82) | **78% (69–87)** | 79%, 1–3 px | 36% | 53% |
| Cracks | 25% (6–48) | 43% (23–65) | 45%, 1 px | 36% | 17% |
| Vacuum | 72% (53–90) | **90% (81–96)** | 90%, 1 px | 38% | 49% |

- **Edges with a thin border (1 to 3 px) work; 7 px is worse.** Full resolution and a thin border are what lifted them
  from about 60% on Fred's laptop.
- **Edges rank model_1 against model_3 for vacuum correctly in 89% of images** (71–100) and for cracks in 78%
  (55–100, few images). Lamella 65%, Pt about 50% (no better than luck).
- **Levelling changes nothing** (within 1 to 2 points everywhere), confirming Fred's 20-image check.
- **Self-learned image fit is at or below luck for every material**, confirming Fred's result. The check aimed at model_3's
  dim-lamella mistake (vacuum pixels whose grey is nearer the mask's lamella) is at luck too (35%), so that mistake is not
  visible as grey level in this form.
- **Physics checks** (lamella in one piece, Pt on one side, vacuum inside the slab, cracks thin and inside) are weak:
  at best 53% for lamella against a 66% baseline.

## Caveats

- The "usually worst" baseline is chosen on other folds and is strong because model_2 errs slightly but often. A
  grade that beats it is finding real border misplacement, not just learning which model is weak.
- Hits only count images where the three models' Dice differ by more than 0.001; in many vacuum images the differences
  are small. What matters for the tool is whether this catches the large model_3 failures: not yet broken out [next step].
- Settings were compared on the dev images; the CV column is the number free of that choice.
