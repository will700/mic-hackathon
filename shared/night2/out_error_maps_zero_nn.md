# Track E: 100% Zero-NN Error-Map Upgrades (EM-1, EM-3, EM-4 via eval_errormaps.py)

Runtime: `894.5s` | Smoke: `False` | Zero ONNX weights, zero holdout.

## Exp EM-1: Placenta Asymmetric Bite-Aware Error Map (Zero-NN, n >= 6)

**Sealed winner:** `asym_k6_a0` (screened on 5 sealed vols; single-shot checked on 2 labelled vols).
-   sealed:baseline_sym      | AP=0.949 ( 11.2x) | AUC=0.995 | R@1/2/5/10=12.5/23.0/49.1/78.3% (OR10=98.2%) | Red>=0.5: A=11.5% P=85.5% R=85.3% F1=0.848 | Top3=100.0% | 0.06s
-   sealed:asym_k6_a0        | AP=1.000 ( 12.5x) | AUC=1.000 | R@1/2/5/10=12.5/25.0/53.3/80.0% (OR10=100.0%) | Red>=0.5: A=11.8% P=100.0% R=100.0% F1=1.000 | Top3=100.0% | 0.25s
-   labelled:baseline_sym    | AP=0.790 (  4.2x) | AUC=0.921 | R@1/2/5/10= 5.1/10.0/24.8/45.7% (OR10=86.2%) | Red>=0.5: A=20.8% P=72.1% R=75.8% F1=0.734 | Top3=95.0% | 0.06s
-   labelled:asym_k6_a0      | AP=0.938 (  5.1x) | AUC=0.980 | R@1/2/5/10= 5.4/10.9/27.2/52.9% (OR10=97.8%) | Red>=0.5: A=21.1% P=83.2% R=87.5% F1=0.848 | Top3=100.0% | 0.25s

## Exp EM-3 & EM-4: Lamella Zero-NN Error Maps (1-Mask Tiered & 3-Mask Shared-Mistake)

### EM-3 (1-Mask Weightless Lamella, look winner: `tiered_phys_strict`)
-   look:baseline_5px        | AP=0.088 ( 25.6x) | AUC=0.917 | R@1/2/5/10=28.1/56.2/86.5/87.2% (OR10=87.2%) | Red>=0.5: A= 3.1% P=10.6% R=86.3% F1=0.181 | Top3= 8.5% | 0.03s
-   look:tiered_phys_strict  | AP=0.158 ( 46.2x) | AUC=0.979 | R@1/2/5/10=47.2/77.2/92.0/97.8% (OR10=97.8%) | Red>=0.5: A= 0.2% P=17.5% R= 8.6% F1=0.103 | Top3=48.3% | 0.06s
-   check:baseline_5px       | AP=0.077 ( 24.5x) | AUC=0.907 | R@1/2/5/10=27.2/54.3/84.5/85.4% (OR10=85.4%) | Red>=0.5: A= 3.2% P= 9.9% R=84.3% F1=0.163 | Top3= 9.5% | 0.03s
-   check:tiered_phys_strict | AP=0.154 ( 54.1x) | AUC=0.965 | R@1/2/5/10=47.7/77.1/88.7/94.8% (OR10=94.8%) | Red>=0.5: A= 0.2% P=16.5% R= 6.9% F1=0.087 | Top3=47.1% | 0.06s

### EM-4 (3-Mask Lamella Shared-Mistake, look winner: `shared_w15`)
-   look:baseline_v6         | AP=0.306 ( 80.2x) | AUC=0.785 | R@1/2/5/10=51.5/57.4/59.3/61.5% (OR10=61.5%) | Red>=0.5: A= 0.6% P=40.3% R=48.5% F1=0.413 | Top3=74.6% | 0.06s
-   look:shared_w15          | AP=0.310 ( 80.9x) | AUC=0.876 | R@1/2/5/10=50.6/59.0/63.6/68.9% (OR10=68.9%) | Red>=0.5: A= 0.8% P=36.1% R=56.6% F1=0.416 | Top3=69.0% | 0.11s
-   check:baseline_v6        | AP=0.318 ( 89.7x) | AUC=0.784 | R@1/2/5/10=49.7/55.7/58.7/61.1% (OR10=61.1%) | Red>=0.5: A= 0.7% P=40.1% R=49.5% F1=0.415 | Top3=74.9% | 0.06s
-   check:shared_w15         | AP=0.325 ( 91.4x) | AUC=0.879 | R@1/2/5/10=50.6/57.8/65.0/70.3% (OR10=70.3%) | Red>=0.5: A= 0.8% P=38.5% R=56.2% F1=0.429 | Top3=73.8% | 0.10s

