# /// script
# requires-python = ">=3.11"
# ///
"""Every label-free test from Will's three sweeps, with a plain explanation and its results, for the explorer's
Results tab. Reads the sweep outputs in workspaces/will/sweep-*/ and writes shared/explorer/web/results/tests.json.
Run from the repo root: uv run workspaces/will/results-figs/make_tests.py"""
import csv, json
from pathlib import Path

R = Path.cwd(); W = R / "workspaces/will"; OUT = R / "shared/explorer/web/results/tests.json"

# name, pillar, what it asks (plain), how it is computed (technical)
IF, PH, DG, LN = "Image fit", "Physics", "Disagreement", "Learned or combined"
LAM = {
    "energy_l1": ("Image fit + short boundary", IF, "Does the mask match the picture, without wiggly borders?", "Image fit (below) minus a small penalty (λ = 1) on total boundary length."),
    "energy_l2": ("Image fit + short boundary (λ 2)", IF, "Same, with a stronger border penalty.", "Image fit minus λ = 2 × boundary length."),
    "energy_l5": ("Image fit + short boundary (λ 5)", IF, "Same, stronger penalty.", "Image fit minus λ = 5 × boundary length."),
    "energy_l10": ("Image fit + short boundary (λ 10)", IF, "Same, stronger penalty.", "Image fit minus λ = 10 × boundary length."),
    "energy_l20": ("Image fit + short boundary (λ 20)", IF, "Same, strongest penalty.", "Image fit minus λ = 20 × boundary length."),
    "fit_intensity3": ("Image fit: brightness and contrast", IF, "Is each disputed pixel labelled as the class it looks like?", "Learn each class's local brightness (σ 3 and 8 px) and contrast (σ 3 px) from the pixels all 4 candidates agree on, in this image only (a Gaussian per class). Score = mean log-likelihood of the candidate's labels on the disputed pixels."),
    "fit_multiscale_gauss": ("Image fit: 11 features", IF, "Same question, with more ways to describe a pixel.", "As above with 11 multiscale brightness, contrast and gradient features."),
    "fit_mean_s3": ("Image fit: brightness only", IF, "Same, using only smoothed brightness.", "One feature: local mean at σ 3 px."),
    "fit_raw_pixel": ("Image fit: raw pixel value", IF, "Same, using the raw grey value.", "One feature: the unsmoothed pixel value."),
    "fit_band30": ("Image fit near the disputes (30 px)", IF, "Same, learning classes only near where masks differ.", "Class models fitted on agreed pixels within 30 px of a dispute."),
    "fit_band10": ("Image fit near the disputes (10 px)", IF, "Same, within 10 px.", "Class models fitted on agreed pixels within 10 px of a dispute."),
    "fit_local_patches": ("Image fit per patch", IF, "Same, a separate model for each disputed patch.", "One class model per disputed patch, fitted in a 48 px box around it."),
    "fit_rf_all": ("Random forest pixel classifier (all features)", IF, "Train a classifier on agreed pixels; do its predictions match the mask?", "Random forest on all features, trained on agreed pixels, scored on disputed pixels."),
    "fit_rf_multiscale": ("Random forest pixel classifier", IF, "Same, fewer features.", "Random forest on the 11 multiscale features."),
    "fit_logreg_multiscale": ("Logistic pixel classifier", IF, "Same, with a linear classifier.", "Logistic regression on the 11 multiscale features."),
    "fit_knn_intensity": ("Nearest-neighbour pixel classifier", IF, "Same, with nearest neighbours.", "k-nearest neighbours on brightness and contrast."),
    "even_grey": ("Even grey inside each class", IF, "Is each labelled region a uniform shade?", "Low within-class variance of grey level, summed over classes."),
    "otsu_like": ("Classes differ in brightness", IF, "Are the labelled classes clearly different shades?", "Between-class variance of mean grey, weighted by area (Otsu's criterion)."),
    "edge_on_boundary": ("Borders on strong edges", IF, "Do the mask's borders sit on sharp edges in the image?", "Mean gradient magnitude along the candidate's class boundaries."),
    "edge_on_disputed_boundary": ("Disputed borders on strong edges", IF, "Same, only where masks differ.", "Mean gradient magnitude along boundaries inside disputed regions."),
    "fit_dino4": ("DINOv2 features (4 dims)", IF, "Image fit using a big pretrained vision model's view of each pixel.", "DINOv2 ViT-B/14 patch features, PCA to 4 dimensions within each image, then the Gaussian image fit."),
    "fit_dino8": ("DINOv2 features (8 dims)", IF, "Same, 8 dimensions.", "As above, PCA to 8."),
    "fit_dino16": ("DINOv2 features (16 dims)", IF, "Same, 16 dimensions.", "As above, PCA to 16."),
    "fit_dino4+int": ("DINOv2 + brightness (4 dims)", IF, "DINOv2 features added to brightness and contrast.", "DINOv2 (PCA 4) plus the 3 brightness and contrast features."),
    "fit_dino8+int": ("DINOv2 + brightness (8 dims)", IF, "Same, 8 dimensions.", "DINOv2 (PCA 8) plus brightness and contrast."),
    "fit_dino16+int": ("DINOv2 + brightness (16 dims)", IF, "Same, 16 dimensions.", "DINOv2 (PCA 16) plus brightness and contrast."),
    "boundary_smooth": ("Smooth lamella boundary", PH, "Is the lamella edge straight, as a milled slab should be?", "Fewer direction changes per boundary pixel."),
    "neg_vacuum_area": ("Least vacuum", PH, "Does the mask label as little as possible as vacuum?", "Minus the vacuum area. Chosen after looking at the answers on all images, kept here as a check."),
    "neg_components": ("Fewest pieces", PH, "Is each class one solid region, not fragments?", "Minus the number of connected regions over all classes."),
    "neg_lamella_pieces": ("Fewest lamella pieces", PH, "Is the lamella one slab?", "Minus the number of connected lamella regions."),
    "neg_specks": ("Fewest specks", PH, "Are there stray tiny blobs?", "Minus the number of regions under 64 pixels."),
    "neg_perimeter": ("Shortest total boundary", PH, "Are the borders as short and simple as possible?", "Minus total boundary length."),
    "layout_loglik": ("Usual class layout", PH, "Do classes sit next to each other the way they usually do (platinum above lamella, and so on)?", "Log-likelihood of the candidate's class-to-class transitions under a model built from other folds' candidates."),
    "layout_rare": ("No rare class neighbours", PH, "Does the mask avoid unusual class neighbours?", "Minus the count of transitions rarer than 1% in the pooled model."),
    "agree_pixels": ("Agrees most with the others", DG, "Does this mask match the other three?", "Mean share of matching pixels with each other candidate."),
    "plurality_support": ("Most votes per pixel", DG, "How often does this mask side with the majority?", "Mean number of other candidates that agree, per pixel."),
    "agree_iou": ("Agrees most (per class)", DG, "Same, class by class.", "Mean IoU with each other candidate, averaged over classes."),
    "disagree_most": ("Agrees least with the others", DG, "Is the odd one out the corrected one?", "Minus agreement: the most unusual candidate scores highest."),
}
VES = {
    "agree_median_dice": ("Median overlap with the others", DG, "Does this mask overlap the other 7?", None),
    "agree_mean_dice": ("Mean overlap with the others", DG, "Same, the average.", None),
    "agree_soft_dice_vote": ("Overlap with the vote map", DG, "Does it match where most candidates draw membrane?", None),
    "agree_bounds": ("Within the candidates' bounds", DG, "Does it stay between the thinnest and thickest candidates?", None),
    "agree_vote_recall": ("Covers what others mark", DG, "Does it include what most others include?", None),
    "agree_vote_precision": ("Only marks what others mark", DG, "Does it avoid what others leave out?", None),
    "agree_max_dice": ("Closest twin", DG, "Does it have a near-copy among the others?", None),
    "shape_thickness_cv": ("Even membrane thickness", PH, "Is the membrane the same thickness everywhere?", None),
    "shape_thickness_dev": ("Typical membrane thickness", PH, "Is the membrane as thick as usual for this tomogram?", None),
    "shape_size_cv": ("Similar vesicle sizes", PH, "Are the vesicles of similar size?", None),
    "shape_speck_frac": ("Few specks", PH, "Are there stray tiny blobs?", None),
    "shape_ncomp_dev": ("Typical number of pieces", PH, "Does it have the usual number of objects?", None),
    "shape_size_outlier": ("No odd-sized objects", PH, "Are there objects far too big or small?", None),
    "shape_radius_spread": ("Round outlines", PH, "Are the vesicles round?", None),
    "shape_sphericity": ("Spherical objects", PH, "Are the vesicles ball-shaped in 3D?", None),
    "shape_ring_closure": ("Closed rings", PH, "In each slice, is each ring closed?", None),
    "shape_lumen_frac": ("Hollow middles", PH, "Does each vesicle have an empty middle?", None),
    "shape_euler_shell": ("Closed shells", PH, "Is each vesicle a closed shell in 3D?", None),
    "z_slice_dice": ("Smooth from slice to slice", PH, "Does the mask change gradually between slices?", None),
    "z_area_smooth": ("Steady area from slice to slice", PH, "Does the area change gradually?", None),
    "z_end_taper": ("Shells close at the ends", PH, "Do vesicles taper off at top and bottom?", None),
    "img_sheet_dice": ("Overlap with a membrane detector", IF, "Does it match where the image has thin dark sheets?", None),
    "img_sheet_recall": ("Covers the dark sheets", IF, "Does it include the strongest dark sheets?", None),
    "img_contrast_band": ("Darker than its surroundings", IF, "Is the mask darker than a thin ring around it?", None),
    "img_auc_band": ("Separates dark from surroundings", IF, "Same, as a ranking measure.", None),
    "img_edge": ("Borders on strong edges", IF, "Do its borders sit on edges in the image?", None),
    "img_logreg_ll": ("Simple image model fits", IF, "Can a 3-feature image model explain the mask?", None),
    "img_dark": ("Sits on dark voxels", IF, "Membranes are dark: is the mask dark?", None),
    "img_lumen_contrast": ("Bright inside, dark membrane", IF, "Is the inside of each vesicle brighter than its membrane?", None),
    "img_sheet_mean": ("Strong sheet response", IF, "How sheet-like is the image under the mask?", None),
    "combo_all": ("Mix of all signals", LN, "Weighted sum of every signal.", "Ridge regression on all signals, trained on damaged masks of the 42 unlabelled tomograms."),
    "combo_image_only": ("Mix of image signals", LN, "Weighted sum of image signals only.", "Ridge regression on the image signals."),
    "combo_no_agree": ("Mix without agreement", LN, "Weighted sum of everything except agreement.", "Ridge regression on shape, image and slice signals."),
    "cnn_dice_hat": ("CNN error predictor", LN, "A neural network looks at image and mask and predicts the mistakes.", "3D CNN trained to predict false-positive and false-negative maps on damaged masks, cross-validated by tomogram."),
}
PLA = {
    "dice_loo_vote3": ("Overlap with a loose vote (3 or more of 9)", DG, "Does it match what at least 3 others mark?", "Dice with the map of voxels marked by 3 or more of the other 9 candidates."),
    "mean_dice": ("Mean overlap with the others", DG, "Does it overlap the other 9?", "Mean Dice with each other candidate."),
    "mean_dice_excl_nn": ("Mean overlap, twins removed", DG, "Same, ignoring its near-copy.", "Mean Dice with the others, excluding its most similar candidate."),
    "median_dice": ("Median overlap with the others", DG, "Same, the median.", "Median Dice with the others."),
    "coverage": ("Covers what others mark", DG, "Does it include what the others include?", "Share of the others' majority covered by the mask."),
    "dice_loo_union": ("Overlap with everything others mark", DG, "Does it match the union of the others?", "Dice with the union of the other 9."),
    "dice_loo_majority": ("Overlap with the majority vote", DG, "Does it match what most others mark?", "Dice with the majority (5 or more of 9) of the others."),
    "containment": ("Inside the others' masks", DG, "Does it stay inside what others mark?", "Share of the mask inside the others' union."),
    "dice_loo_staple": ("Overlap with STAPLE", DG, "Does it match a statistically weighted consensus?", "Dice with the STAPLE (Warfield 2004) estimate from the other 9."),
    "staple_sens_spec": ("STAPLE's quality estimate", DG, "STAPLE's own estimate of this mask's accuracy.", "Sensitivity plus specificity from STAPLE."),
    "support": ("Votes behind each voxel", DG, "How many others back up each marked voxel?", "Mean number of other candidates marking the mask's voxels."),
    "vol": ("Biggest mask", PH, "Is more tissue better?", "Share of the volume marked."),
    "fisher_int": ("Tissue and background differ in brightness", IF, "Are marked and unmarked voxels clearly different shades?", "Fisher ratio of smoothed brightness inside and outside the mask."),
    "otsu_int": ("Brightness split (Otsu)", IF, "Same, Otsu's measure.", "Between-class variance of brightness over total variance."),
    "bhatt_int": ("Brightness histograms differ", IF, "Do inside and outside have different brightness histograms?", "Bhattacharyya distance between the two histograms."),
    "fisher_tex": ("Tissue and background differ in texture", IF, "Are inside and outside clearly different textures?", "Fisher ratio of local standard deviation (3 voxels)."),
    "otsu_tex": ("Texture split (Otsu)", IF, "Same, Otsu's measure on texture.", "Between-class variance of local standard deviation (7 voxels)."),
    "edge_grad": ("Borders on strong edges", IF, "Do its borders sit on edges in the image?", "Mean gradient magnitude on the mask's inner border."),
    "edge_step": ("Brightness step at the border", IF, "Is there a clear brightness jump across the border?", "Brightness difference between the voxels just inside and just outside."),
    "cnn_softdice": ("Per-volume CNN", LN, "A small network learns this volume's tissue, then judges each mask.", "CNN trained on each volume to map the image to a random candidate; score = soft Dice with its prediction."),
    "cnn_disputed": ("Per-volume CNN, disputed voxels", LN, "Same, judged only where masks disagree.", "As above, agreement on the disputed voxels only."),
    "clf_maj_softdice": ("Voxel classifier (majority)", LN, "A classifier learns tissue from the majority vote, then judges each mask.", "Gradient-boosted voxel classifier trained on majority-labelled voxels; soft Dice with its map."),
    "clf_maj_disputed": ("Voxel classifier (majority), disputed", LN, "Same, judged where masks disagree.", "As above, on disputed voxels."),
    "clf_unan_softdice": ("Voxel classifier (unanimous)", LN, "A classifier learns from voxels all agree on.", "Classifier trained on unanimous voxels; soft Dice with its map."),
    "clf_unan_disputed": ("Voxel classifier (unanimous), disputed", LN, "Same, judged where masks disagree.", "As above, on disputed voxels."),
    "composite": ("Mix chosen on fake damage", LN, "The best few signals from the rehearsal, added up.", "Sum of within-volume ranks of STAPLE, majority, the classifier, the CNN and Otsu brightness."),
    "surf_vol": ("Compact shape", PH, "Is the tissue compact rather than frayed?", "Surface area over volume (lower is better)."),
    "mean_depth": ("Thick tissue", PH, "How far is the average tissue voxel from the border?", "Mean distance transform inside the mask."),
    "geom_outlier": ("Typical geometry", PH, "Does its shape look like the other candidates' shapes?", "Robust distance of its geometry numbers from the others'."),
    "flat_face": ("No flat faces", PH, "Are there unnatural flat, boxy borders?", "Share of border on flat 5 × 5 patches (lower is better)."),
    "sphere_cap": ("No pasted balls", PH, "Are there unnatural ball-shaped bits?", "Share of border with constant sphere-like curvature (lower is better)."),
    "skel_end": ("Few loose ends", PH, "Does the villous tree have few dangling ends?", "Share of skeleton points that are end points (lower is better)."),
    "skel_branch": ("Few branch points", PH, "Is the tree simple?", "Share of skeleton points that are branch points (lower is better)."),
    "curv_std": ("Even curvature", PH, "Is the surface smoothly curved?", "Spread of mean curvature on the border (lower is better)."),
    "largest_frac": ("One main piece", PH, "Is the tissue mostly one connected tree?", "Share of the mask in its largest connected piece."),
    "log_comps": ("Few pieces", PH, "Is it in few pieces?", "Log number of connected pieces (lower is better)."),
    "log_holes": ("Few holes", PH, "Does it have few enclosed holes?", "Log number of enclosed holes (lower is better)."),
    "flicker": ("No flicker", PH, "Do single voxels flip on and off?", "Share of voxels that differ from both neighbours along an axis (lower is better)."),
}

def verdict(v, lo, hi): return None if v is None else ("works" if v >= hi else "weak" if v >= lo else "fails")
def f(x):
    try: return round(float(x), 3)
    except (TypeError, ValueError): return None

tests = []
# lamella
res = json.load(open(W / "sweep-lamella/results.json"))
for k, (name, pillar, what, how) in LAM.items():
    r = res[k]; t1 = round(r["top1"] * 100, 1)
    tests.append(dict(ds="fibsem", id=k, name=name, pillar=pillar, what=what, how=how, score=t1, unit="%",
        verdict=verdict(t1, 33, 45),
        detail=[["Finds the corrected mask", f"{t1}% of 132 images (chance 25%)"],
                ["Mean rank of the corrected mask", f"{r['mean_rank']:.2f} of 4 (chance 2.50)"],
                ["Orders all 4 by accuracy", f"rank correlation {r['rho']:+.2f}"],
                ["8-bit / 16-bit images", f"{r['top1_8bit']*100:.0f}% / {r['top1_16bit']*100:.0f}%" if 'top1_8bit' in r else "n/a"],
                ["Per fold (5 groups of milling sequences)", " ".join(f"{x*100:.0f}" for x in r.get('folds', [])) or "n/a"]],
        code=f"workspaces/will/sweep-lamella/signals.py ({k})"))
# vesicles
rat = {}
src = (W / "sweep-vesicles/features.py").read_text()
import re
for m in re.finditer(r'"(\w+)": \("(\w+)", "([^"]*)"\)', src): rat[m.group(1)] = m.group(3)
gt = {r["signal"]: r for r in csv.DictReader(open(W / "sweep-vesicles/results/gt_eval_bounds.csv"))}
syn = {r["signal"]: r for r in csv.DictReader(open(W / "sweep-vesicles/results/eval_bounds_synthetic.csv"))}
for k, (name, pillar, what, how) in VES.items():
    g, s = gt.get(k), syn.get(k)
    if not g: continue
    v = f(g["gt_rho_mean"])
    tests.append(dict(ds="cryoet", id=k, name=name, pillar=pillar, what=what, how=how or rat.get(k, ""), score=v, unit="rho",
        verdict=verdict(v, 0.4, 0.7), fake=f(s["rho_dice_mixed"]) if s else None,
        detail=[["Ranks the 8 real candidates", f"rank correlation {v:+.2f} on average over 5 tomograms (worst {f(g['gt_rho_min']):+.2f})"],
                ["Picks the truly best", f"{g['gt_top1']} of 5 tomograms"],
                ["On our fake damage", f"{f(s['rho_dice_mixed']):+.2f} (realistic damage only {f(s['rho_dice_realistic']):+.2f})" if s else "n/a"]]
               + ([["Catches", s["catches"] or "none"], ["Fooled by", s["wrong_way"] or "none"]] if s and "catches" in s else []),
        code=f"workspaces/will/sweep-vesicles/features.py ({k})"))
# placenta
gtp = {r[""]: r for r in csv.DictReader(open(W / "sweep-placenta/out/gt_check.csv"))}
synp = {r[""]: r for r in csv.DictReader(open(W / "sweep-placenta/out/eval_signals.csv"))}
for k, (name, pillar, what, how) in PLA.items():
    g, s = gtp.get(k), synp.get(k)
    if not g: continue
    a, b = f(g["rho_WL011"]), f(g["rho_WL019"]); v = round((a + b) / 2, 3)
    tests.append(dict(ds="placenta", id=k, name=name, pillar=pillar, what=what, how=how, score=v, unit="rho",
        verdict=verdict(v, 0.4, 0.7), fake=f(s["rho_indep"]) if s else None,
        detail=[["Ranks the 10 real candidates", f"WL011 {a:+.2f}, WL019 {b:+.2f}"],
                ["Picks the truly best", f"WL011: {g['top_WL011']}; WL019: {g['top_WL019']}"],
                ["On our fake damage", f"{f(s['rho_indep']):+.2f}" if s else "n/a"]]
               + ([["Catches", s["caught (rho>=0.6)"] or "none"], ["Misses or reversed", s["missed/reversed (rho<=0.2)"] or "none"]] if s else []),
        code=f"workspaces/will/sweep-placenta/signals.py ({k})"))

# lamella, one material at a time (Fred's question): does a grade of one mask flag the worst of the 3 model masks?
MAT = {
    **{f"edges_w{w}_{lv}": (f"Borders on strong edges, {w} px" + ("" if lv == "none" else ", flat field" if lv == "flat" else ", plane levelled"), IF,
        "Does this material's border sit on a sharp edge in the image?",
        f"Mean gradient magnitude (Gaussian σ 1, Sobel) on a {w} px band along the material's border, in this mask only."
        + {"none": "", "flat": " Image first divided by a heavy blur (σ = width / 8).", "plane": " A first-order plane fitted to that material's pixels first subtracted."}[lv])
       for w in (1, 3, 7) for lv in ("none", "flat", "plane")},
    **{f"fit_{lv}": ("Self-learned image fit" + ("" if lv == "none" else ", flat field" if lv == "flat" else ", plane levelled"), IF,
        "Does this material look like itself, judged from this mask's own labels?",
        "A Gaussian per class on brightness, local mean (σ 3, 8) and contrast, learned from this mask's labels; mean log posterior of the material's own pixels.")
       for lv in ("none", "flat", "plane")},
    "phys": ("Material physics", PH, "Is the material shaped as it should be?",
             "Lamella: share in its largest piece. Pt: all on one side of the lamella. Vacuum: none inside the slab. Cracks: inside the lamella and thin."),
    "dimlam": ("Vacuum that looks like lamella", IF, "Is some of the vacuum as bright as the lamella (model_3's typical mistake)?",
               "Share of the mask's vacuum pixels whose grey is nearer the mask's lamella median than its vacuum median."),
    "dimlam_flat": ("Vacuum that looks like lamella, flat field", IF, "Same, after flat-fielding.", "As above on the flat-fielded image."),
}
S = json.load(open(W / "per-class/summary.json")); MATS = ("Pt", "lamella", "vacuum")
pc = lambda x: f"{x*100:.0f}%"
for k, (name, pillar, what, how) in MAT.items():
    ms = [m for m in MATS if k in S[m]["grades"]]
    hits = [S[m]["grades"][k]["hit"] for m in ms]; v = round(sum(h[0] for h in hits) / len(ms) * 100, 1)
    det = [[f"Flags the worst mask: {m}", f"{pc(h[0])} ({pc(h[1])}–{pc(h[2])}) of {S[m]['n']} images; always blaming the usual worst model {pc(S[m]['baseline'][0])}"]
           for m, h in zip(ms, hits)]
    if k in S["cracks"]["grades"]:
        h = S["cracks"]["grades"][k]["hit"]; det.append(["Cracks (few images)", f"{pc(h[0])} ({pc(h[1])}–{pc(h[2])}) of {S['cracks']['n']} images"])
    m13 = [f"{m} {pc(S[m]['grades'][k]['m1m3'][0])}" for m in ms if S[m]["grades"][k]["m1m3"]]
    if m13: det.append(["Orders model_1 and model_3 right (chance 50%)", ", ".join(m13)])
    tests.append(dict(ds="fibsem_mat", id=k, name=name, pillar=pillar, what=what, how=how, score=v, unit="%", chance=33.3,
        verdict=verdict(v, 50, 70), detail=det, code=f"workspaces/will/per-class/per_class.py ({k})"))

# overnight (16 Dec): every check on masks from real models, all three datasets (workspaces/will/overnight/design/out/per_tech.json)
PT = W / "overnight/design/out/per_tech.json"
if PT.exists():
    import csv as _csv
    J = json.load(open(PT)); KT = {r["technique"]: r for r in _csv.DictReader(open(W / "overnight/design/techniques.csv"))}
    PN = {"image_fit": IF, "physics": PH, "disagreement": DG}
    for k, per in J.items():
        kt = KT.get(k);
        if not kt: continue
        one = kt["needs_others"] == "0"; st = "zero" if one else "many"
        vals = {d: per.get(f"{d}|{st}", {}).get("spot") for d in ("lamella", "vesicle", "placenta")}
        got = [v for v in vals.values() if v is not None]
        if not got: continue
        v = round(sum(got) / len(got), 3)
        NM = {"fit_self": "Self-learned image fit", "fit_edge": "Borders on real edges", "fit_fisher": "Classes differ in brightness", "cond_dark": "Borders in dark image",
              "fit_tex": "Classes differ in texture", "shape_frag": "Few loose pieces", "shape_layer": "Pt layer spans the lamella", "shape_rough": "Normal border length",
              "shape_area": "Normal size", "shape_thick": "Normal thickness", "shape_zjump": "Smooth between slices", "shape_frame": "No band along the frame",
              "agree_median": "Median overlap with the others", "agree_vote": "Overlap with the vote", "agree_fitw": "Overlap with an image-weighted vote",
              "agree_ds": "Reliability from the agreement table (Dawid-Skene)", "agree_size": "Size against the vote"}
        tests.append(dict(ds="overnight", id=k, name=NM.get(k, k.replace("_", " ")), pillar=PN.get(kt["pillar"], LN), what=kt["sentence"],
            how=("Needs one mask only." if one else "Needs the other masks of the image.") + " Spots the worst quarter of masks (AUROC; 0.5 = coin flip).",
            score=v, unit="auc", verdict=verdict(v, 0.75, 0.88),
            detail=[[f"Spot bad masks, {d}", "n/a" if x is None else f"AUROC {x:.2f}"] for d, x in vals.items()]
                   + [[f"Pick the best mask, {d}", f"quality lost {per.get(f'{d}|many', {}).get('pick', float('nan')):.3f}"] for d in ("lamella", "vesicle", "placenta") if f"{d}|many" in per],
            code=f"workspaces/will/overnight/techniques.py ({k})"))
# day run (16 Dec): ML checks on ONE GIVEN mask at a time (workspaces/will/dayrun/make_tests_dayrun.py writes this file)
DR = W / "dayrun/tests_dayrun.json"
if DR.exists(): tests += json.load(open(DR))
OUT.write_text(json.dumps({"tests": tests}, indent=0))
print(len(tests), "tests;", {d: sum(t["ds"] == d for t in tests) for d in ("fibsem", "fibsem_mat", "cryoet", "placenta")}, OUT.stat().st_size // 1024, "kB")
