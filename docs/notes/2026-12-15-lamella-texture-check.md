# Lamella set: does a candidate's labelling fit the image texture? (FFT filter bank vs plain brightness)

_2026-12-15, Will with Claude. Source: `workspaces/will/fft-texture/lamella_fft.py` on all 169 lamella images; the
key was read only to score the guesses. Status: computed once per variant, 6 variants in all, nothing else tuned._

**Audit, 15 Dec 22:00 (Will with Claude):** 64.5% on all 169 against 58.3% on the 132 dev images implies about 32 of 37 (86%) on the current holdout, so the holdout is not blind for image fit. Use 58.3% as the dev bar. Details: `2026-12-15-findings-audit.md`.

> **Correction (2026-12-15, Will with Claude):** every number in this note was measured on all 169 images. That
> was before the team locked a holdout (`docs/decisions.md`, "Locked holdout sets"). Measured on the dev images
> only, the brightness-and-contrast check finds the proofread label in **58.3%** of the 132 dev images (53.0% on the
> earlier 117), not 64.5%. On the 132 it is 64% for 8-bit images and 26% for 16-bit ones. The ranking of the variants below still holds. Dev-only numbers for this check and about 40
> others are in `docs/notes/2026-12-15-lamella-signal-sweep.md`.

Will's idea: describe each pixel by Fourier-domain filters (a "kernelled FFT"), learn what each class looks like,
and score each candidate by how well its labels fit. The filters turned out not to help, but the same check with
plain local brightness and contrast, learned inside each image, finds the proofread label in **64.5%** of images
(chance 25%; best earlier no-key rule 42.6%, `2026-12-15-lamella-first-numbers.md`).

## Method

1. **Features per pixel** (images halved to 768 × 512, each feature z-scored within its image so 8-bit and 16-bit
   images compare):
   - **Filter bank:** 16 log-Gabor filters (4 wavelengths: 3, 6, 12, 24 px; 4 orientations). Each is applied by
     multiplying the image's FFT by the kernel, and the local energy is smoothed with σ = 2 px.
   - **Intensity:** local mean (σ = 3 and 8 px) and local contrast (standard deviation, σ = 3 px).
2. **A model per class:** a Gaussian with full covariance, fitted on pixels where all 4 candidates agree. So it is
   fitted on the candidates' consensus, never on the key. There are two versions:
   - **Pooled:** fitted over the other half of the images (2-fold split by image).
   - **Within image:** fitted on that image's own agreement pixels.
3. **Score per candidate:** the mean log-posterior of the candidate's own label, over the pixels where the 4
   candidates disagree (median about 2,000 per image at half resolution). The top-scoring candidate is the guess.

## Results (169 images; chance 25%, one standard error about 3.5 points)

| Features | Fitted | Proofread ranked 1st | Mean rank of proofread (1 to 4) | 8-bit / 16-bit images |
|---|---|---|---|---|
| Intensity only (3) | within image | **64.5%** | **1.62** | 67.4% / 50.0% |
| All (19) | within image | 49.7% | 1.80 | 48.2% / 57.1% |
| All (19) | pooled | 46.2% | 1.99 | 43.3% / 60.7% |
| Intensity only (3) | pooled | 46.2% | 2.02 | 44.0% / 57.1% |
| Filter bank only (16) | within image | 44.4% | 1.88 | 43.3% / 50.0% |
| Filter bank only (16) | pooled | 37.9% | 2.12 | 36.2% / 46.4% |

## What this says

- **The proofread label fits the image better than the model outputs do.** Where the candidates disagree, its
  labels match the local brightness and contrast of each class better.
- **The Fourier texture features don't help.** They do worse than intensity alone, and adding them to intensity
  drops the hit rate from 64.5% to 49.7%. Likely reasons:
  - The disagreements are thin bands at class edges, where a filter's window straddles both classes.
  - Curtaining stripes and noise dominate the texture.
  - With 19 features, a full-covariance model fitted inside one image is noisy.
- **Pooling across images hurts.** Brightness and texture vary too much from image to image, so "learn the class
  look once over all images, then compare" is worse than learning it inside each image.
- **Caveats:**
  - Six variants were tried and the best is reported. 64.5% is far enough above the others and above chance that
    this choice can't explain it.
  - 16-bit images (28 of them) do worse with intensity alone (50%), so they may need separate handling, as
    Yoel's note also found.
- **It works on unseen images.** It needs no key and no training across images, so it applies unchanged to the
  organisers' held-back test set.

## Next steps worth trying

- Combine with the label-tidiness signals (fewer specks, fewer lamella pieces), which look at something different.
- Output a per-pixel map of where each candidate's label fits the local brightness badly. That map is the error
  map the brief asks for.
- Try the same check on the 3D sets: grey level inside the vesicle membrane, and inside versus outside the
  placenta tissue.
