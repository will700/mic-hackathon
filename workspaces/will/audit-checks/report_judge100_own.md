# Test #1: Does `judge100` generalize beyond `model_1–3` to our own 8 trained lamella models?

## Mode `img` (1 seed x 5 folds, 727s)
- **Given 4 masks (repro sanity):** 56.1% per image / 55.2% per sequence
- **Proofread vs 3 random OWN models (unseen architectures, chance 25%):** **19.5%** per image / **21.6%** per sequence
- **Proofread vs ALL 8 OWN models (9 masks, chance 11.1%):** **7.6%** per image / **12.8%** per sequence
- **OWN 8 models ONLY (NO proofread! 1,056 masks):** Fair OOF Spot AUROC = **0.470** | 2-mask Pairwise Acc = **49.6%** | Within-img Spearman = **-0.020**

## Mode `set` (1 seed x 5 folds, 885s)
- **Given 4 masks (repro sanity):** 68.2% per image / 62.2% per sequence
- **Proofread vs 3 random OWN models (unseen architectures, chance 25%):** **48.6%** per image / **46.0%** per sequence
- **Proofread vs ALL 8 OWN models (9 masks, chance 11.1%):** **31.1%** per image / **28.8%** per sequence
- **OWN 8 models ONLY (NO proofread! 1,056 masks):** Fair OOF Spot AUROC = **0.589** | 2-mask Pairwise Acc = **72.5%** | Within-img Spearman = **0.556**

