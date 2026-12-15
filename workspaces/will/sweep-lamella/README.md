# Lamella signal sweep

32 label-free signals and cross-validated combinations on the 132 dev images; results in
`docs/notes/2026-12-15-lamella-signal-sweep.md`.

- `harness.py`: loads dev images only (half resolution, candidates shuffled per image), `evaluate()` scores them.
- `signals.py`: the signals, one function each, returning 4 scores (higher = better).
- `run_sweep.py`, `meta.py`, `dino.py`: run all signals; combinations with 5-fold group CV; DINOv2 judge (GPU).
- `bench_image_fit.py`, `bench_image_fit_plain.py`: the best signal as `shared/bench/` experiments.
Needs the feature cache from `../fft-texture/lamella_fft.py` (data/_work/fft_lamella).
