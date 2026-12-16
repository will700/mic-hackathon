# Audit & Combination Checks (16 Dec)

_2026-12-16, Will with Gemini. Status: done; all scripts run on dev/unlabelled/own-model splits only (37 lamella holdout images untouched)._

Two self-contained audit scripts verifying Fred's independent overfitting checks (`docs/notes/2026-12-16-overfitting-audit-recent-models.md`) and testing combinations of Judge v6 and `judge100`:

1. **`audit_v6_and_combos_cpu.py`** → `report_cpu_audit.md` (+ `lamella_1m_given.csv`, `lamella_1m_own.csv`, `lamella_4m_combos.csv`, `placenta_v6_given20.csv`, `placenta_v6_own11.csv`):
   - **Judge v6 1-mask lamella 5-check physical score (strict 5-fold OOF, fair OOF bad-quarter line):** holds completely on our own 8 trained lamella models (`1,056` unseen masks, zero refitting): **0.891 AUROC / 75.0% pairwise / 0.627 Spearman** (vs `shape_frag` `0.803 / 71.3% / 0.550`); given 396 masks: **0.894 / 80.1% / 0.636**.
   - **`judge100 pick_img` on given 3-model grading (no proofread):** **0.323 AUROC / 48.2% pairwise / -0.045 Spearman**; combining `v6_phys + pick_img` hurts (`0.894 → 0.732`).
   - **Lamella 4-mask combinations (split by Fred's 65 `look` / 67 untouched `check` halves):** `pick_set + one-piece` hits **84.8% img / 84.1% seq** (`check`: **91.0% / 88.7%**); `pick_img + one-piece` hits **71.2% / 73.7%** (`check`: **74.6% / 77.0%**); untuned `z(v6) + z(pick_img) + one-piece` hits **78.0% / 70.5%** (`check`: **83.6% / 72.2%**).
   - **Judge v6 Placenta Image-Coupled Soft Dice (`0.75 cons + 0.25 p_img`):** beats shipped on real labels (given `0.927 → 0.939`, lost `0.0000`; own 11 models `0.905 → 0.941`, lost `0.0000`), stays level on 18 unlabelled given vols (`0.584` vs `0.587`) and 16 unlabelled own vols (`0.556` vs `0.565`), keeps `WL006`/`WL007` big-first.
   - **Judge v6 lamella E23 Accept:** fails safe on own 8-model pools (`3.0%` accepted balanced / `0.8%` cautious, **0.0% bad**); given 3-mask balanced `63.6%` accepted (`8.3%` < Q25, **0.0% < 99%**).
2. **`test_judge100_own_models.py`** → `report_judge100_own.md` (+ `judge100_img_own8.csv`, `judge100_set_own8.csv`):
   - **Mode `img` (1 seed × 5 folds, single mask + image):** reproduces given 4 masks (`56.1% img / 55.2% seq`), but collapses to chance when `model_1–3` are replaced by our own 8 trained models: **19.5% img / 21.6% seq** vs 3 random own models (chance 25%), **7.6% / 12.8%** vs all 8 (chance 11.1%), and **0.470 AUROC / 49.6% pairwise / -0.020 Spearman** on own 8 models alone.
   - **Mode `set` (1 seed × 5 folds, mask + image + disagreement):** reproduces given 4 masks (`68.2% img / 62.2% seq`), drops to **48.6% img / 46.0% seq** vs 3 random own models and **31.1% / 28.8%** vs all 8 (note: own masks in `t1/lam/` are half-res upsampled 2×, so smooth full-res proofread borders give `set` an upper-bound advantage here), and gets **0.589 AUROC / 72.5% pairwise / 0.556 Spearman** on own 8 models alone (well below Judge v6's weight-free **0.891 AUROC / 75.0% pairwise / 0.627 Spearman**).
