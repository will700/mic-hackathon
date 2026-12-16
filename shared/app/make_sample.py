# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["numpy", "tifffile", "imagecodecs", "mrcfile>=1.5", "pillow", "scipy", "scikit-image", "onnxruntime; sys_platform != 'darwin' or (platform_machine == 'arm64' and platform_release >= '23')"]
# ///
"""Makes mask_inbox/sample from the lamella set in data/fibsem: uv run shared/app/make_sample.py

The images were chosen by eye, so that they do not look alike: most are accepted, some need a person, and two are really bad. How the judge sees
them is in README.md, "The sample and the tour". The reader gives dev images only and never the mask a person corrected. Nothing is changed but the size."""
import json, pathlib, shutil
import tifffile
from mask_inbox import HERE, readers

ACCEPTED = "0004 0007 0018 0044 0054 0060 0067 0102 0127 0129 0157 0159"
ASKS = "0022 0059 0096 0112 0147 0169"
BAD = "0034 0084"
IDS = [f"img_{n}" for n in f"{ACCEPTED} {ASKS} {BAD}".split()]

cases = {c["id"]: c for c in readers.scan(HERE.parents[2] / "data/fibsem")["cases"]}
for part in ("images", "masks"):
    shutil.rmtree(HERE / "sample" / part, ignore_errors=True)
for id in IDS:
    image, (y, x) = readers.image(cases[id]["image"])
    h, w = (n // 2 for n in image.shape)
    small = image[:2 * h, :2 * w].reshape(h, 2, w, 2).mean((1, 3)).round().astype(image.dtype)  # the mean of each 2 x 2 pixels
    size = json.dumps({"pixel_size": {"x": 2 * x / 1e9, "y": 2 * y / 1e9}})
    for path, a in [(f"images/{id}.tif", small)] + [(f"masks/{source}/{id}.tif", tifffile.imread(f)[1::2, 1::2]) for source, f in cases[id]["masks"]]:
        path = HERE / "sample" / path
        path.parent.mkdir(parents=True, exist_ok=True)
        tifffile.imwrite(path, a, compression="zlib", compressionargs={"level": 9}, predictor=True, description=size, software="", metadata=None)
