# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs"]
# ///
"""Makes mask_inbox/sample from the lamella set in data/fibsem: uv run shared/app/make_sample.py

The images were chosen by eye. With the placeholder judge the tour runs on img_0022: three places to check, and then a mask to accept. The reader gives dev images only and never the mask a person corrected. Nothing is changed but the size."""
import json, pathlib, shutil
import tifffile
from mask_inbox import HERE, readers

IDS = ["img_0022", "img_0096", "img_0131", "img_0147", "img_0155", "img_0159"]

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
