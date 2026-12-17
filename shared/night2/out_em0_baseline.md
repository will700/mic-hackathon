# EM-0: error-map baseline before Night 2 (judge_v6_no_models, eval_errormaps.py)

_17 Dec 00:08 UK, Night 2 runner. Command: plan's n2-em0 with `--3d-split unlabelled` (see deviations.md). 3D truth = vote of left-out given masks on 5 unlabelled volumes each._

```

=== LAMELLA ERROR MAPS (look: 65 imgs, 21 seqs; holdout LOCKED) ===
  3-mask model-only        | AP=0.306 ( 80.2x) | AUC=0.785 | R@1/2/5/10=51.5/57.4/59.3/61.5% (OR10=61.5%) | Red>=0.5: A= 0.6% P=40.3% R=48.5% F1=0.413 | Top3=74.6% | 0.06s
  1-mask weightless        | AP=0.088 ( 25.6x) | AUC=0.917 | R@1/2/5/10=28.1/56.2/86.5/87.2% (OR10=87.2%) | Red>=0.5: A= 3.1% P=10.6% R=86.3% F1=0.181 | Top3= 8.5% | 0.13s
  baseline: 5px band       | AP=0.088 ( 25.6x) | AUC=0.917 | R@1/2/5/10=28.1/56.2/86.5/87.2% (OR10=87.2%) | Red>=0.5: A= 3.1% P=10.6% R=86.3% F1=0.181 | Top3= 8.5% | 0.01s

=== VESICLE 3D ERROR MAPS (unlabelled: 5 vols) ===
  all-mask (8m)            | AP=0.978 (176.6x) | AUC=0.995 | R@1/2/5/10=95.2/98.9/99.1/99.2% (OR10=99.2%) | Red>=0.5: A= 0.7% P=90.7% R=90.7% F1=0.903 | Top3=100.0% | 0.12s
  1-mask (@loop ONNX)      | AP=0.015 (  2.3x) | AUC=0.665 | R@1/2/5/10= 3.4/ 5.7/10.9/17.7% (OR10=17.7%) | Red>=0.5: A=32.5% P= 1.1% R=48.9% F1=0.021 | Top3= 6.7% | 6.13s
  baseline: 3D 2vx band    | AP=0.054 (  7.1x) | AUC=0.796 | R@1/2/5/10= 9.2/18.5/44.1/63.4% (OR10=63.4%) | Red>=0.5: A= 7.9% P= 6.4% R=66.5% F1=0.117 | Top3= 6.7% | 0.20s

=== PLACENTA 3D ERROR MAPS (unlabelled: 5 vols) ===
  all-mask (10m)           | AP=0.772 (  9.4x) | AUC=0.954 | R@1/2/5/10=10.8/21.5/46.4/72.5% (OR10=86.4%) | Red>=0.5: A=11.4% P=72.5% R=76.4% F1=0.736 | Top3=100.0% | 2.34s
  1-mask (@loop ONNX)      | AP=0.322 (  3.4x) | AUC=0.836 | R@1/2/5/10= 3.4/ 6.8/17.0/33.2% (OR10=40.4%) | Red>=0.5: A=14.7% P=30.5% R=41.5% F1=0.348 | Top3=51.1% | 7.83s
  baseline: 3D 2vx band    | AP=0.249 (  3.1x) | AUC=0.791 | R@1/2/5/10= 3.4/ 6.7/16.8/33.6% (OR10=39.0%) | Red>=0.5: A=28.9% P=27.5% R=81.7% F1=0.399 | Top3=68.9% | 0.20s
```
