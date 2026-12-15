# How other fields judge quality with no true answer, and what we can borrow for challenge 1.8

_2026-12-15, Yoel (with Claude). Source: literature survey; every paper cited was opened on 15 Dec and the claim
read, mostly from the abstract, except where marked not verified. Status: survey done, nothing built or tested
yet; fit and effort figures are our judgement, not results._

**Audit, 15 Dec 22:00 (Will with Claude):** "Disagreement predicts error" is Jiang et al. 2022, not Baek et al. 2022 (arXiv 2206.13089, "Agreement-on-the-line"). Lamella agreement is 33.3% per image but 24.3% counting each milling sequence once, so it is at chance. Details: `2026-12-15-findings-audit.md`.

Forty techniques from medical imaging, statistics, satellite science, machine learning, microscopy and text
evaluation were checked against our three datasets; the methods that compare a mask with the image, with physics
or with known answers hold up, and the methods that rely on candidates agreeing with each other do not.

The full list, with filters by dataset and by what each method needs, is the "Techniques" tab of the explorer
(`shared/explorer`, data in `web/techniques.json`). This note is the short version.

## The problem, and the result every method has to face

Challenge 1.8 gives several candidate segmentations per image (a segmentation is a map saying which pixels belong
to which structure). We must rank them and mark where each is probably wrong, without the true answer.

Our first measurement on the lamella set: the three models overlap the human-corrected ("proofread") label by
about 0.92 to 0.96, and the rule "pick the candidate that agrees most with the other three" finds the proofread
one only 29 to 34% of the time, against 25% by chance. Each model is almost as close to the proofread label as to the
other models (corrected 15 Dec, see `2026-12-15-lamella-first-numbers.md`), so the proofread label's small lead is
lost picture by picture. The models' mistakes overlap more than unrelated mistakes would, so they are shared, not
independent. Most classic "no truth" methods assume independent mistakes.

## Try these first

1. **Rebuild the image from the mask and map the mismatch.** Fit a simple look per class (typical brightness and
   texture), paint the image that the mask predicts, subtract the real image. What is left over marks where the
   mask is wrong. Needs only the raw image, works on all three sets, and gives the spatial error map the brief
   asks for. Shared model mistakes cannot fool it. About 4 hours. Borrowed from super-resolution microscopy
   ([SQUIRREL](https://doi.org/10.1038/nmeth.4605)) and from
   [synthesize then compare](https://arxiv.org/abs/2003.08440). `[?]` Will: do the five lamella classes differ
   enough in grey level for one brightness model per class?
2. **Train a predictor of the quality score on lamella.** Lamella has the key for all 169 images. Compute cheap
   scores per candidate (items 1, 3 and 5 here, plus border checks), train a small model to predict true overlap,
   test by holding out whole images. It also tells us which cheap scores carry signal before we reuse them on the
   3D sets. About 6 hours. [Kohlberger et al. 2012](https://doi.org/10.1007/978-3-642-33415-3_65) did exactly
   this to rank candidate segmentations; [Robinson et al. 2018](https://arxiv.org/abs/1806.06244) report a mean
   error of 0.03 in Dice.
3. **Physical checks per object.** For vesicles: measure every object's radius, membrane thickness, membrane
   darkness and inside brightness, and flag objects far from the cluster. The
   [CryoVesNet paper](https://doi.org/10.1083/jcb.202402169) does this with no truth and catches non-vesicles,
   wrong sizes and misplaced outlines. For placenta: count separate pieces, enclosed hollows and broken branches
   ([topology with no labels](https://arxiv.org/abs/1910.01877), [clDice](https://arxiv.org/abs/2003.07311)).
   About 3 to 5 hours each. `[?]` Will: expected vesicle size range (the paper calls 45 nm larger than typical);
   should the villous tree in one volume be a single connected piece with no hollows?
4. **Train on deliberately damaged truth (3D sets).** Five tomograms and two placenta volumes are few cases but
   thousands of objects and sub-blocks. Damage the true masks in controlled ways (drop objects, merge neighbours,
   shift borders, cut branches), record each copy's true score, train a predictor. The real candidates on those
   cases test whether our damage was realistic. About 8 hours.
   [Quality Sentinel](https://arxiv.org/abs/2406.00327) does this at scale (correlation 0.902 with true Dice).
5. **Agreement that does not count near-copies three times.** Cluster candidates by similarity, vote between
   clusters, and test independence with the spectral check below. Keep the disagreement map for review even where
   the ranking is weak. Best suited to the 8 and 10 candidates of the 3D sets. About 6 hours.
   [Jaffe et al.](https://arxiv.org/abs/1510.05830) detect dependent raters with no truth;
   [Gruber et al.](https://doi.org/10.1002/2015JD024027) estimate how correlated two sources' errors are once
   there are more than three sources.
6. **Spend a few expert labels where they tell us most.** Pixels where all candidates agree cannot change the
   ranking. Have an expert mark a few dozen small patches, mostly where candidates disagree and a few where they
   agree (to measure the shared error), and estimate each candidate's accuracy from those. This is the "strategy
   for expert review" the brief asks for. About 5 hours. [Active testing](https://arxiv.org/abs/2103.05331).
   On lamella, add [conformal ranges](https://arxiv.org/abs/2407.13307) so each score comes with "true score is
   at least x with 90% probability".

## Combinations worth building

- **Lamella: cheap scores into one trained predictor.** Image mismatch, border-on-edge check, layout rules, our
  own pixel classifier and agreement restricted to disputed pixels, all fed to the predictor of item 2, with a
  conformal range on top. Each score sees a different kind of error; the key tells us how to weigh them.
- **3D sets: physics first, agreement second, truth as the referee.** Rank by physical plausibility, use clustered
  agreement as a second opinion, keep the 5 and 2 truth cases to check the ranking and to report averages with
  honest intervals ([prediction-powered inference](https://arxiv.org/abs/2301.09633)).
- **Three kinds of evidence with unrelated errors.** Triple collocation (below) fails on our candidates because
  their errors are related. It may hold between three different kinds of score: agreement, image fit and shape
  rules, which fail for different reasons. Where two contradict the third, flag for review.
- **Review map.** Flag where candidates disagree or where the image contradicts the mask. Set how much to flag
  with [conformal risk control](https://arxiv.org/abs/2208.02814) on lamella ("the flagged area holds at least
  90% of wrong pixels on average"), then choose expert labels by active testing.
- **Outside judges as a spot check.** Run a vision language model or Segment Anything on a sample of lamella
  images and compare with the key. Cheap, and either outcome is a result for the write-up.

## The families, briefly

Verdict words: **undermined** means the lamella result breaks its core assumption; **weakened** means it partly
holds; **survives** means it does not depend on candidates agreeing.

### 1. Agreement between candidates (mostly undermined)

Treat candidates as raters and infer quality from how they agree.

- **Consensus ranking, majority vote, Williams' index.** What we already tried.
  [Bouix et al. 2007](https://doi.org/10.1016/j.neuroimage.2007.04.031) ranked 11 brain segmenters this way and
  checked against experts: good for spotting outliers, but "common agreement alone may not be sufficient".
  [Lampert et al. 2016](https://arxiv.org/abs/1307.0426): consensus voting overestimates performance.
- **STAPLE** ([Warfield et al. 2004](https://doi.org/10.1109/TMI.2004.828354)): estimates a hidden true mask and
  each rater's hit and false-alarm rates together. Assumes independent raters. Undermined, but a better baseline
  than plain voting on the 3D sets.
- **Dawid-Skene** ([1979](https://doi.org/10.2307/2346806)): the multi-class version, used in medicine to rate
  tests with no gold standard. Statisticians warn that with few raters the data cannot reveal whether raters are
  dependent, and the estimates are biased if they are
  ([Albert and Dodd 2004](https://doi.org/10.1111/j.0006-341X.2004.00187.x),
  [Pepe and Janes 2007](https://doi.org/10.1093/biostatistics/kxl038)). Note: lamella slots A to D are shuffled
  per image, so a rater's error table cannot be pooled across images.
- **Spectral meta-learner** ([Parisi et al. 2014](https://arxiv.org/abs/1303.3257)): ranks raters from the table
  of how their answers vary together. Undermined as a ranker; useful as a test of whether raters are independent.
- **Triple collocation** ([Stoffelen 1998](https://doi.org/10.1029/97JC03180),
  [McColl et al. 2014](https://doi.org/10.1002/2014GL061322)): three instruments with independent errors are
  enough to work out each one's error with no truth. Satellite scientists found the same failure we did:
  correlated errors make it underestimate the true error
  ([Yilmaz and Crow 2014](https://doi.org/10.1175/JHM-D-13-0158.1)).
- **Weakened, not undermined:** models that allow dependent raters (item 5 above), collocation with more than
  three sources, and judging raters only in the disputed band of pixels
  ([COLLATE](https://doi.org/10.1109/TMI.2011.2147795)), which matters because at 0.95 overlap nearly all pixels
  are uninformative.

### 2. Learned quality predictors (survive; need truth)

- **Quality regressor** (item 2). **Damaged-truth training** (item 4).
- **Reverse classification accuracy** ([Valindria et al. 2017](https://arxiv.org/abs/1702.03407)): treat a
  candidate as truth, train a small segmenter on it, test that on images with known truth. Validated for telling
  failed from successful masks (95% on 4,800 scans, [Robinson et al. 2019](https://arxiv.org/abs/1901.09351)),
  which is coarser than telling 0.93 from 0.96. About 8 hours on lamella; little use with 5 or 2 references.
- **Learn the space of plausible masks** ([Liu et al. 2019](https://arxiv.org/abs/1903.10645),
  [Galati and Zuluaga 2021](https://arxiv.org/abs/2104.05533)): train on true masks only; a mask the model
  rebuilds badly is suspect, and the difference is an error map. Galati and Zuluaga reproduce a segmentation
  challenge's final ranking with no truth. Ignores the image, so a plausible mask in the wrong place passes.
- **Our own pixel classifier as an extra rater** ([Lad and Mueller 2023](https://arxiv.org/abs/2307.05080)):
  score a candidate by how probable our classifier finds its labels. A rater we control and can train on
  proofread labels. About 6 hours with a random forest.
- **Out of reach without a GPU:** deep generative checks of image and mask, and the learned per-object error
  detectors from brain mapping ([Zung et al. 2017](https://arxiv.org/abs/1708.02599)). Their framing (score
  objects one by one for merge and split errors) is still worth copying for vesicles.
  _(Updated 2026-12-15, Yoel: the team now has access to a remote workstation with an **RTX PRO 6000, 96 GB VRAM**,
  so GPU-based methods — including SAM, DINO/foundation patch embeddings, neural quality predictors, and fast 3D
  processing — are back in reach where they add real value over simpler physics checks.)_

### 3. Consistency with the raw image (survive)

- **Rebuild and compare** (item 1).
- **Border-on-edge check:** do mask borders sit on brightness edges? Our own recipe, aimed at the thin band where
  near-perfect candidates differ. About 3 hours.
- **Classic uniformity and contrast scores.** Cheap, but
  [Zhang, Fritts and Goldman 2008](https://doi.org/10.1016/j.cviu.2007.08.003) tested nine of them and found
  most "particularly poor" at telling human from machine segmentations, which is the lamella task. Use as
  features, not alone.
- **Many label-free metrics combined by principal components**
  ([Chen and Murphy 2023](https://doi.org/10.1091/mbc.E22-08-0364)): ranked 14 cell segmentation methods with no
  human reference. A fallback ranking for the 3D sets; check on lamella first that the main direction is quality
  and not drawing style.

### 4. Shape and topology rules (survive; need nothing but the mask)

- **Per-vesicle outliers**, **piece and hollow counts**, **skeleton measures** (item 3).
- **Hand-written layout rules** for lamella: one slab, vacuum either side, platinum at one edge, cracks only
  inside the slab. Catches gross failures, will not separate near-perfect candidates. About 3 hours.
  `[?]` Will to confirm the rules. Background: [Painchaud et al. 2020](https://arxiv.org/abs/2006.08825),
  [Platanios et al. 2017](https://arxiv.org/abs/1705.07086).

### 5. Uncertainty and confidence (mostly blocked)

- Test-time augmentation and confidence-based accuracy prediction
  ([ATC](https://arxiv.org/abs/2201.04234)) need the original models or their per-pixel confidence. We have
  hard masks only. The ATC paper also proves that predicting accuracy with no labels is in general as hard as
  finding the best predictor, so every method rests on an assumption that should be stated.
- "Disagreement predicts error" ([Baek et al. 2022](https://arxiv.org/abs/2206.13089)) is undermined by our
  lamella numbers and by a published critique ([Kirsch and Gal 2022](https://arxiv.org/abs/2202.01851)).
- Treating the candidates as an ensemble still gives a useful map of where to look, just not a ranking.

### 6. Outside judges

- **Segment Anything** ([Kirillov et al. 2023](https://arxiv.org/abs/2304.02643)) reports its own estimate of
  mask quality and a stability score; [SQA-SAM](https://arxiv.org/abs/2312.09899) scores a candidate by how well
  it matches what Segment Anything draws from the same hints. Plausible on lamella (2D, a laptop is enough for a
  few hundred images), too slow for the 3D volumes. About 6 hours.
- **A vision language model as judge.** [Sheng et al. 2025](https://arxiv.org/abs/2506.01841) report 78%
  accuracy at classifying medical segmentation quality with no training. Likely better at "clearly broken" than
  at fine ranking. Known biases: option order and self-preference
  ([Zheng et al. 2023](https://arxiv.org/abs/2306.05685)). About 4 hours if the team's API credits arrive.
- **Ready-made segmentation judges** ([EvanySeg](https://arxiv.org/abs/2409.14874),
  [SegAE](https://arxiv.org/abs/2601.14406)) are trained on medical CT and MRI; none for microscopy was found.
  EvanySeg names our exact use: pick the best of several models' outputs per image.
- **Text analogues.** Machine translation scores output with no reference using models trained on human ratings
  ([CometKiwi](https://arxiv.org/abs/2209.06243)), which is item 2 in another field. Our "agrees most with the
  others" rule is known there as minimum Bayes risk selection
  ([Freitag et al. 2021](https://arxiv.org/abs/2111.09388)).

### 7. Guarantees and expert budget (survive; wrap any score)

- **Conformal ranges** and **conformal risk control**: honest error bars and a calibrated review map. Need
  truth for calibration (at least 9 cases for a 90% range), so lamella only.
- **Active testing** (item 6) and **prediction-powered inference**: works on all three sets.

### 8. Self-consistency in microscopy (the principle, not a tool)

- Cryo-electron microscopy measures resolution by splitting the raw data in two, processing the halves
  separately and comparing them (Fourier shell correlation). The field learned that the halves must be fully
  independent: sharing one reference between them made a 7.8 angstrom map look like 4.6
  ([Scheres and Chen 2012](https://doi.org/10.1038/nmeth.2115)). This is our lamella lesson in another field.
- We cannot rerun the segmentation models on half-data, so the real method is closed to us. `[?]` Will: do the
  tomograms come with half-sets (even and odd frames)?
- Our adaptation, untested: in a correct 3D mask neighbouring slices change smoothly, so flag slices where a
  candidate jumps. About 3 hours.

## Not verified

- **Triple collocation for categories** (McColl et al. 2016, Remote Sensing of Environment,
  https://doi.org/10.1016/j.rse.2016.01.010). The record exists but the publisher blocked access and no open copy
  was found. A search summary says it ranks three sources per category by balanced accuracy; treat as unverified.
- **Slice-to-slice consistency** and the **border-on-edge check** are our own adaptations. No paper tests them
  as described.
- **Most sources were read at abstract level only.** Full text was read for Zhang, Fritts and Goldman 2008,
  Segment Anything and CryoVesNet. Numbers quoted are the papers' own, on their data, not ours.
- **Fit and effort** for every technique are estimates made before opening the two 3D datasets.
- **Whether candidate number k is the same model in every tomogram or placenta volume** is unknown. Several
  agreement methods need this to pool across cases.
- **A dropped lead:** standard practice for sampling expert labels in land-cover mapping (Olofsson et al. 2014)
  looked relevant but could not be opened, so it is not used above.
