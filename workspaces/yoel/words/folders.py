import sys, pathlib, numpy as np, tifffile
to = pathlib.Path(sys.argv[1])
def save(p, a): p.parent.mkdir(parents=True, exist_ok=True); tifffile.imwrite(p, a, compression="zlib")
def pic(seed, shape=(240, 320)):
    r = np.random.default_rng(seed); m = np.zeros(shape, np.uint8); m[60:180, 80:240] = 2; m[60:76, 80:240] = 1
    return (r.normal(90, 8, shape) + m * 40).clip(0, 255).astype(np.uint8), m
for i in range(3):   # one mask, one damaged image
    im, m = pic(i); m[100:130, 100:100 + 20 * i + 10] = 0; save(to / f"one/images/a{i}.tif", im); save(to / f"one/masks/model_1/a{i}.tif", m)
(to / "one/images/broken.tif").write_bytes(b"hello"); (to / "one/masks/model_1/broken.tif").write_bytes(b"hello"); (to / "one/images/notes.docx").write_bytes(b"x")
for i in range(3):   # another object, with numbers 10 and 20
    im, m = pic(i)
    for k in range(3): n = m.copy(); n[100:130, 100:100 + 20 * k] = 0; save(to / f"other/images/n{i}.tif", im); save(to / f"other/masks/model_{k+1}/n{i}.tif", n * 10)
far = np.sqrt(sum(np.square(a - n / 2) for a, n in zip(np.ogrid[:24, :96, :96], (24, 96, 96))))
im = (np.random.default_rng(0).normal(90, 10, far.shape) + 60 * (far < 10)).astype(np.uint8)
for i, rs in enumerate(((9, 10, 11), (5, 10, 16))):  # volumes: one that agrees, one that does not
    for k, r in enumerate(rs): save(to / f"deep/masks/model_{k+1}/v{i}.tif", (far < r).astype(np.uint8))
    save(to / f"deep/images/v{i}.tif", im)
