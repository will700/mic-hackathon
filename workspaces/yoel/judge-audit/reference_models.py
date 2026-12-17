"""NOT IN THE APP since 17 Dec (docs/decisions.md): the app runs no neural network and fetches no file. Kept here, as it was in the app, for the comparisons with and without
models: judge_v6.py uses it, and so does shared/night2.

The reference models: for an image with one or two masks, and for three or four of placenta, a small network we trained draws a mask of its own to compare with. The
work of Will's day-run Claude: workspaces/will/dayrun/reference/reference_check.py. The maths is theirs, unchanged.

They are optional. A model needs the package onnxruntime (in the normal install, but it does not exist for every computer, such as Macs with an Intel chip) and a file of about 30 MB, which is fetched once. Without
them the judge still works, and leaves images with one or two masks to a person."""
import functools, hashlib, http.client, importlib.util, os, pathlib, socket, sys, tempfile, urllib.error, urllib.parse, urllib.request
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "shared/app"))
from mask_inbox import OBJECTS, REPOSITORY  # noqa: E402

# The one address of the files, and for each kind of object the file and its SHA-256 (gh release view judge-weights --json assets)
HOME = f"{REPOSITORY}/releases/download/judge-weights/"
FILES = {"vesicle": ("ves_loop_u2d_s0.onnx", "541ded0a867f28648846cebcc9175d42167910cb1b116242c9a0e74aed9e0db3"),
         "placenta": ("pla_loop_u2d_s0.onnx", "648118d7052e82f802c3330743cbe449ddd870e546f4b5090c1b40e7510ec3c8"),
         "lamella": ("lam_l_s0.onnx", "de0da2de12b1a0793eb7bcab2429f55a52f607cd8d3ae53a3acd8fbfeebdb15f")}
off = False  # while the sample is judged: as if there were no model files
FOLDER = "MASKCHECK_MODELS"  # the environment variable with a folder that holds the files. They are then used as they are


def cache():
    home = pathlib.Path.home()
    base = os.environ.get("LOCALAPPDATA") or home / "AppData/Local" if os.name == "nt" else home / "Library/Caches" if sys.platform == "darwin" else os.environ.get("XDG_CACHE_HOME") or home / ".cache"
    return pathlib.Path(base) / "maskcheck"  # its name when the app fetched them


@functools.lru_cache(None)
def digest(path, size, date):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def file(object):
    """(path, digest) of the model for this kind of object, or None if it cannot be used here."""
    if off or object not in FILES:
        return None
    name, wanted = FILES[object]
    path = pathlib.Path(os.environ.get(FOLDER) or cache()) / name
    try:
        if not importlib.util.find_spec("onnxruntime"):
            return None
        s = path.stat(); is_ = digest(str(path), s.st_size, s.st_mtime_ns)
    except OSError:
        return None
    return (path, is_) if os.environ.get(FOLDER) or is_ == wanted else None


def fetch(object):
    """Get the file once. Whatever goes wrong, the judge does without it. It prints nothing: the run says that the file is missing, if it has an image that needs it (alone_note() in results.py)."""
    if object not in FILES:
        return
    name, wanted = FILES[object]
    if os.environ.get(FOLDER) or not importlib.util.find_spec("onnxruntime") or file(object):
        return
    try:
        if not urllib.request.getproxies():  # no internet: say so in seconds, and do not wait two minutes for the long limit below
            socket.create_connection((urllib.parse.urlsplit(HOME).hostname, urllib.parse.urlsplit(HOME).port or 443), 5).close()
        cache().mkdir(parents=True, exist_ok=True)
        for again in (True, False):  # 30 MB on a slow line: a minute without a word is allowed, and one more try
            try:
                with urllib.request.urlopen(HOME + name, timeout=60) as r:
                    data = r.read(100_000_001)
                if hashlib.sha256(data).hexdigest() != wanted:  # also when the line broke in the middle: Python does not say so
                    raise OSError("it is not the file we expect")
                break
            except (OSError, http.client.HTTPException) as e:
                if not again or isinstance(e, urllib.error.HTTPError):  # an answer, such as 404, is the same the next time
                    raise
        with tempfile.NamedTemporaryFile(dir=cache(), delete=False) as f:
            f.write(data)
        os.replace(f.name, cache() / name)
    except (OSError, ValueError, http.client.HTTPException):
        pass


@functools.lru_cache(None)
def _net(path):
    import onnxruntime as ort
    s = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    return lambda x: s.run(None, {"x": x})[0]


def _pad_to(a, mult):
    """Pad the last two axes up to a multiple of 16, as in training."""
    sh = a.shape[-2:]; pw = [(0, 0)] * (a.ndim - 2) + [(0, (-n) % m) for n, m in zip(sh, mult)]
    return (np.pad(a, pw, mode="reflect") if any(p[1] for p in pw) else a), sh


def reference(image, object):
    """The mask the model draws, with the shape of the image. Lamella: class numbers. Otherwise: yes or no."""
    run, img = _net(file(object)[0]), np.asarray(image, np.float32)
    full = img.shape
    if object == "lamella":
        lo, hi = np.percentile(img, [1, 99]); a = np.clip((img - lo) / (hi - lo + 1e-9), 0, 1)
        h, w = full[0] - full[0] % 2, full[1] - full[1] % 2; a = a[:h, :w].reshape(h // 2, 2, w // 2, 2).mean((1, 3))
        vp, sh = _pad_to(a[None], (16, 16)); m = run(np.ascontiguousarray(vp[:, None]).astype(np.float32))[0, :, :sh[0], :sh[1]].argmax(0).astype(np.uint8)
        m = m.repeat(2, 0).repeat(2, 1)
    else:
        if object == "placenta":
            z, y, x = (s - s % 2 for s in full)
            img = img[:z, :y, :x].reshape(z // 2, 2, y // 2, 2, x // 2, 2).mean(axis=(1, 3, 5))
        lo, hi = np.percentile(img, [1, 99]); img = np.clip((img - lo) / (hi - lo + 1e-8), 0, 1).astype(np.float16).astype(np.float32)
        vp, sh = _pad_to(img, (16, 16))
        m = np.concatenate([run(np.ascontiguousarray(vp[i:i + 8])[:, None])[:, 0, :sh[0], :sh[1]] >= 0 for i in range(0, len(vp), 8)])
        if object == "placenta":
            m = m.repeat(2, 0).repeat(2, 1).repeat(2, 2)
    return np.pad(m, [(0, f - s) for f, s in zip(full, m.shape)], mode="edge")


THICK = {"vesicle": 0.05}  # the model is too kind to masks that mark too much, so these lose a little in the order
KINDS = ["this mask leaves things out", "this mask has things that are not there", "this mask is too thick", "this mask is too thin"]


def compare(mask, ref, object):
    """How well a mask matches the model's (value, and order to rank by), where not, and the main kind of difference."""
    names = OBJECTS[object]["classes"]
    if len(names) > 2:
        diff = mask != ref; same = float((mask == ref).mean())
        most = np.bincount(mask[diff].astype(int) * 5 + ref[diff], minlength=25)
        a, b = (names[k].lower() for k in divmod(int(most.argmax()), 5))
        return {"value": same, "map": diff, "reason": f"A model we trained drew its own mask of this image. {100 * same:.1f}% of the pixels are the same."
                + (f" The main difference: {a} here, {b} there." if diff.any() else "")}
    import scipy.ndimage as ndi
    m = mask > 0; s = m.sum() + ref.sum(); d = float(2 * (m & ref).sum() / s) if s else 1.0
    lo, _ = ndi.label(ref); missed = (lo > 0) & ~np.isin(lo, np.unique(lo[m & (lo > 0)]))
    lm, _ = ndi.label(m); extra = (lm > 0) & ~np.isin(lm, np.unique(lm[ref & (lm > 0)]))
    kinds = [int(missed.sum()), int(extra.sum()), int((m & ~ref & ~extra).sum()), int((ref & ~m & ~missed).sum())]
    more, less = kinds[1] + kinds[2], kinds[0] + kinds[3]
    return {"value": d, "order": d - THICK.get(object, 0) * max(0, (more - less) / max(more + less, 1)), "map": m ^ ref, "reason": f"A model we trained drew its own mask of this volume. The two overlap by {d:.2f}, where 1 is a perfect match."
            + (f" The main difference: {KINDS[int(np.argmax(kinds))]}." if any(kinds) else "")}
