# Fred's additions to the overnight plan

2026-12-15, 22:20 UK, Fred with Claude. Status: requested by Fred, for Will to accept when he starts the run. These add to
`docs/notes/2026-12-15-overnight-plan.md`; they replace nothing in it, and its rules win wherever the two differ.

In short: every round, look at the real images one material at a time, say what is physically wrong, and only then choose the next experiment.

## 1. The visual loop (Fred's top request, all night, beside the 3D work)

Each round, on lamella dev images:

1. **Find** the worst images for one material: which model, which region. Start with lamella against background, then Pt.
2. **Look** at the actual image crops with the mask drawn on them, not only the numbers. Describe the failing region physically: shading,
   charging or glow, curtaining, redeposited material, thin features, weak edges.
3. **Say how that feature should look** and how its edges and brightness should change naturally. Turn that into one check.
4. **Test it** on images the loop did not look at: choose crops from four dev folds, score on the fifth, then rotate. Report per milling
   sequence as well as per image.
5. **Log it** in `workspaces/will/overnight/visual-log.md`: the physical fault, one example crop, the check, the result, keep or drop, and the
   number of tries so far. Then go to the material that still fails most.

- Judge **correctness** only. Do not build checks that detect a human's editing style.
- Drop an idea after two tries, as the plan says. The plan's share of time for 3D still holds.
- On 3D, do the same with the new model masks from track 1, not with the 7 labelled volumes.

## 2. Where to look first

Measured on all 132 dev images (`docs/notes/2026-12-15-fred-smallest-set-and-standalone.md`, "Where the models go wrong"). "Deep" means over
5 px from any proofread border.

| Priority | Mistake | Share of deep wrong pixels | Milling sequences | What is missing |
|---|---|---|---|---|
| 1 | Lamella against background, either way | 38% | 29 | Fewer false alarms: 42% of the edge map's lamella marks are right |
| 2 | Pt against anything | 27% | 14 | A better border check: 30% of marks are right, and edges name the worst model no better than always blaming `model_2` |
| 3 | Dark lamella called vacuum | 24% | 6, but 84% is c18 | Little: the edge map already touches the big ones. Good for a demo |
| Later | Cracks | 1% | few | Nothing tonight |

Five of the 42 sequences hold 68% of the deep wrong pixels. Worst images first:

| Sequence | Share | Start with |
|---|---|---|
| c18 | 34% | `img_0034`, `img_0023`, `img_0090`, `img_0155` |
| c02 | 13% | `img_0039`, `img_0022`, `img_0061`, `img_0003` |
| c31 | 9% | `img_0053`, `img_0084`, `img_0162`, `img_0056` |
| c17 | 7% | `img_0019`, `img_0020`, `img_0149`, `img_0115` |
| c24 | 5% | `img_0097`, `img_0095`, `img_0032`, `img_0092` |

Use these to find ideas. Judge an idea on all sequences, each counted once, or it will only fit these five.

## 3. Darkness maps on all three datasets

Track 6 adds a darkness map on lamella. Please run it on vesicles and placenta too, and ask two things: does "darker than its surroundings"
show where a mask is wrong, and does it work as a grade for one mask alone? Then try darkness together with edges, against each on its own.
On 3D use the track 1 masks. The labelled volumes stay a single check at the end.

## 4. Error bars

Already a rule in the plan. Please apply it to "lamella in one piece, then `energy_l1`" as well as `energy_l1` alone: at least 20 seeds, and
re-draw whole milling sequences.

## 5. Answer to the plan's question: does Fred's literature review cover the physics facts (track 7)?

**For lamella, yes. For vesicles and placenta, no:** use the ranges in `docs/notes/2026-12-15-targeted-literature.md`. The review is a Claude Doc,
https://claude.ai/artifact/THbZ3Z8M7dUen7G3SFcV1K (ask Fred if it does not open). Its lamella rules, with what our own data says:

| Rule | Literature | On our dev images |
|---|---|---|
| Lamella is one piece, counting cracks as part of it | Supported: stress breaks lamellae ([Wolff 2019](https://pubmed.ncbi.nlm.nih.gov/31536774/), [Gorelick 2025](https://pubmed.ncbi.nlm.nih.gov/40983114/)) | Most promising, if specks under 0.1% are ignored. Counting cracks made no difference |
| No vacuum enclosed by the lamella | Supported as a forbidden contact ([Gupta 2022](https://arxiv.org/abs/2207.09654)) | Almost no effect alone |
| Cracks touch the lamella | Supported: they start at corners and edges (Gorelick 2025) | Almost no effect alone |
| Pt is a band touching the lamella's front edge | Allow thin parts and gaps, because Pt erodes ([Boltje 2025](https://pubmed.ncbi.nlm.nih.gov/40132541/)) | Not tested. **Fits priority 2** |
| Borders sit on real edges | Sound, but charging makes false bright edges ([Velazco 2025](https://pubmed.ncbi.nlm.nih.gov/40467589/)), so trust bright streaky areas less | Works as a "look here" map. **Not yet tested with charging down-weighted; fits priority 1** |
| Long lamella edges are straight and parallel, corners may be round | Milled with rectangular patterns (Gorelick 2025) | Not tested. Fits priority 1 |
| Lamella brightness follows a smooth ramp | Thickness varies across a lamella (Boltje 2025), so fit a slope, not a constant | Removing a slope across the whole image gave no clear gain. A slope fitted inside the lamella is not tested |
| Vacuum is dark and flat | Weak: charging and redeposited material brighten it | Not tested |
| Cracks are thin and long | Partly wrong: the class also covers round holes | Do not use |

Check every rule against the proofread masks before using it.
