"""From a folder to cases, and from TIFF files to arrays. The true masks and the corrected lamella mask are never opened.

A case is {"id", "image": path, "masks": [(source, path), ...]}. The source is the folder name the mask came from. It is shown
to the person and never reaches the judge.
"""
import csv, functools, hashlib, json, logging, os, pathlib, re, threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import tifffile
from . import SHARED, Problem


def scan(folder, empty=False):
    """What is in this folder: {"cases", "sources", "guess": the likely kind of object or None, "notes": [sentences], "ours": true for the sets our judge was tested on}.
    empty: a folder without images is fine, as they are still to come."""
    folder = pathlib.Path(folder).expanduser()
    if not folder.is_dir():
        raise Problem(f"There is no folder at {folder}.")
    if not is_text(str(folder)):
        raise Problem("The path of this folder has letters in it that are not UTF-8 text. Rename it.")
    try:
        kinds = ((("images", "masks"), plain), (("data.csv", "key.csv"), lamella_set), (("image", "segmentations"), volume_set))
        match = lambda d: next((read for names, read in kinds if all((d / n).exists() for n in names)), None)
        here = [folder] if match(folder) else [d for d in folder.iterdir() if d.is_dir() and match(d)]  # a download often adds one folder around the data
        if len(here) > 1:
            raise Problem(f"There are several sets of images in this folder. Open one of them: {', '.join(sorted(d.name for d in here)[:4])}.")
        if here:
            found = match(here[0])(here[0])
            if not found["cases"] and not empty:
                raise Problem(f"There are no TIFF images to check in {here[0]}.")
            found["sources"] = sorted({s for c in found["cases"] for s, _ in c["masks"]}, key=natural)
            return found
    except OSError as e:
        raise Problem(f"The folder {folder} could not be read: {e.strerror or e}.")
    raise Problem("This folder needs two folders inside it: images, and masks with one folder for each model.")


def natural(name):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", name)]


def is_text(name):
    """Linux takes any bytes as a name, for example from a disk that an old Windows wrote. Those cannot be saved in a result."""
    try:
        return bool(name.encode())
    except UnicodeEncodeError:
        return False


def tiffs(folder):
    return sorted((f for f in folder.iterdir() if is_text(f.name) and f.suffix.lower() in (".tif", ".tiff") and not f.name.startswith(".") and f.is_file()), key=lambda f: natural(f.name))


def plain(folder):
    images = tiffs(folder / "images")
    stems = [f.stem for f in images]
    sources = {d.name: {f.name: f for f in tiffs(d)} for d in sorted((folder / "masks").iterdir(), key=lambda d: natural(d.name)) if d.is_dir() and not d.name.startswith(".") and is_text(d.name)}
    notes, used = [], set()
    if not sources and images:
        notes.append("There are no folders inside masks. Put each model's masks in a folder of its own." if tiffs(folder / "masks") else "The masks folder is empty.")
    cases = []
    for at, f in enumerate(images):
        alone, masks = stems.index(f.stem) == at, []  # with a.tif and a.tiff the first one keeps the name, so the case does not change when the second comes
        for source, files in sources.items():
            hit = files.get(f.name) or (next((m for m in files.values() if m.stem == f.stem), None) if alone else None)  # a.tif and a.tiff
            if hit:
                masks.append((source, hit)); used.add(hit)
        cases.append({"id": f.stem if alone else f.name, "image": f, "masks": masks})
    lost = [f"{s}/{f.name}" for s, files in sources.items() for f in files.values() if f not in used]
    if lost:
        notes.append(f"{len(lost)} mask{'s have' if len(lost) > 1 else ' has'} no image with the same name, so {'they were' if len(lost) > 1 else 'it was'} left out: {', '.join(lost[:3])}{' and more' if len(lost) > 3 else ''}.")
    places = folder / "images", *(folder / "masks" / s for s in sources)
    unnamed = [f"{d.name}/{f.name.encode(errors='replace').decode()}" for d in (*places, folder / "masks") for f in d.iterdir() if not is_text(f.name)]
    if unnamed:
        notes.append(f"{len(unnamed)} name{'s are' if len(unnamed) > 1 else ' is'} not UTF-8 text, so left out. Rename {'them' if len(unnamed) > 1 else 'it'}: {', '.join(sorted(unnamed)[:3])}{' and more' if len(unnamed) > 3 else ''}.")
    other = [f"{d.name}/{f.name}" for d in places for f in d.iterdir()
             if is_text(f.name) and not f.name.startswith(".") and not (f.is_file() and f.suffix.lower() in (".tif", ".tiff"))]
    if other:
        notes.append(f"{len(other)} other thing{'s are' if len(other) > 1 else ' is'} in these folders and not a TIFF file, so left out: {', '.join(sorted(other)[:3])}{' and more' if len(other) > 3 else ''}.")
    return {"cases": cases, "guess": None, "notes": notes}


def lamella_set(folder):
    """The organisers' lamella set. Only our dev images. The mask a person corrected is left out, as a real user has none, and
    nothing here or later says which slot it was in: errors name the model, not the file."""
    split = SHARED / "splits/lamella_split.json"
    if not split.exists():
        raise Problem("The lamella set can only be opened inside our repository: shared/splits says which images are kept for the final check.")
    split = json.loads(split.read_text(encoding="utf-8"))
    dev, held = set(split["dev"]), set(split["holdout"])
    assert not dev & held
    with open(folder / "key.csv", newline="", encoding="utf-8-sig") as f:
        who = {r["image_id"]: r for r in csv.DictReader(f)}

    def inside(name):  # a path from the table, which may not lead out of the folder
        p = pathlib.PurePosixPath(name)
        if p.is_absolute() or ".." in p.parts:
            raise Problem("data.csv names a file outside this folder.")
        return folder / p

    cases, left = [], 0
    with open(folder / "data.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["image_id"] not in dev:
                left += 1
                continue
            masks = [(who[r["image_id"]][s], inside(r[f"label_{s}"])) for s in "ABCD" if who[r["image_id"]][s] != "proofread"]
            cases.append({"id": r["image_id"], "image": inside(r["image"]), "masks": masks})
    return {"cases": cases, "guess": "lamella", "ours": True, "notes": [f"{left} images are kept for the team's final check and were left out."] if left else []}


def volume_set(folder):
    """The organisers' vesicle and placenta sets: image/<id>.tif and segmentations/<id>_pred_<number>.tif."""
    masks = {}
    for f in tiffs(folder / "segmentations"):
        m = re.fullmatch(r"(.+)_pred_(\w+)", f.stem)
        if m:
            masks.setdefault(m[1], []).append((f"pred_{m[2]}", f))
    cases = [{"id": f.stem, "image": f, "masks": masks.get(f.stem, [])} for f in tiffs(folder / "image")]
    first = cases[0]["id"] if cases else ""
    ours = bool(cases) and all(re.fullmatch(r"CryoET\d{3}|WL\d{3}", c["id"]) for c in cases)  # a lab may use the same folders
    return {"cases": cases, "ours": ours, "guess": "vesicle" if first.startswith("CryoET") else "placenta" if first.startswith("WL") else None, "notes": []}


_stamps, _reading = {}, threading.Lock()  # tifffile reports damage to a log that all threads share, so one at a time


def identity(f):
    """Changes when a file is replaced or written to, even if it holds the same again."""
    try:
        s = os.stat(f)
        return short(str(f), 16), s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, *([changed(f)] if os.name == "nt" else [])
    except OSError:
        return None


def changed(f):
    """What st_ctime is elsewhere. On Windows that is only when the file was made, and a copy that keeps its own date can land on an old
    file of the same size. Asks about the file without opening it, so it is in nobody's way."""
    import ctypes
    windows, info = ctypes.WinDLL("kernel32"), (ctypes.c_longlong * 5)()
    windows.CreateFileW.restype = ctypes.c_void_p
    file = ctypes.c_void_p(windows.CreateFileW(str(f), 0x80, 7, None, 3, 0x02000000, None))
    if file.value == ctypes.c_void_p(-1).value:
        raise FileNotFoundError(f)
    windows.GetFileInformationByHandleEx(file, 0, info, 40)  # when it was made, read, written and changed, in 100 ns since 1601
    windows.CloseHandle(file)
    return info[3] * 100 - 11_644_473_600 * 10 ** 9


def digest(a):
    """What is in a picture, as a short word. The same pixels give the same word, also in another file, with other compression, or as
    another type of number."""
    out = hashlib.sha1(repr([n for n in a.shape if n > 1]).encode())
    for p in [a] if a.ndim < 3 else a:
        if p.dtype != np.uint8:
            with np.errstate(invalid="ignore"):
                small = p.astype(np.uint8) if p.dtype.kind in "uifb" else None
            p = small if small is not None and (small == p).all() else p
        out.update(np.ascontiguousarray(p))
    return out.hexdigest()[:12]


def as_file(path, bytes):
    """Is this too much to unpack only to know what it is? Then the file itself is compared, not its pixels. A small file can claim an enormous size."""
    return bytes > 4e9 or bytes > 256e6 and bytes > 1000 * os.path.getsize(path)


def stamp(f):
    """The digest of a file, worked out once. For a file that is not read, or cannot be, it starts with "big" or "bad"."""
    key = identity(f)
    if key in _stamps:
        return _stamps[key]
    with _reading:
        try:
            how = "big" if as_file(f, np.prod(voxels(f), dtype=float)) else "bad"
            if how == "bad":
                try:
                    _stamps[key] = digest(_read(f, "It")[0])
                    return _stamps[key]
                except Problem:
                    pass
            with open(f, "rb") as h:
                _stamps[key] = how + hashlib.file_digest(h, "sha1").hexdigest()[:9]
        except OSError:
            return "badbadbadbad"
    return _stamps[key]


def load_stamps(f):
    """What was worked out when this folder was open before, so that it opens at once."""
    try:
        _stamps.update((tuple(k), v) for k, v in json.loads(f.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        pass


def save_stamps(files):
    return json.dumps([(k, _stamps[k]) for f in files if (k := identity(f)) in _stamps]).encode()


def known(f):
    return identity(f) in _stamps


def warm(files):
    """Work out many at once, as reading takes most of the time. Not the big ones, for the memory, and not those with a problem: here
    it is not clear which of them has it. stamp() does these later."""
    def one(f):
        key = identity(f)
        try:
            if key and key not in _stamps and key[2] < 64e6 and not as_file(f, np.prod(voxels(f), dtype=float)):
                _stamps[key] = digest(_read(f, "It")[0])
        except (Problem, OSError):
            pass
    with _reading, ThreadPoolExecutor(4) as pool:
        list(pool.map(one, files))


def files_of(case):
    return [case["image"], *(f for _, f in case["masks"])]


def short(x, n):
    return hashlib.sha1(json.dumps(x).encode()).hexdigest()[:n]


def fingerprint(case, object, seen=None):
    """What a result or a decision is about: "p", image, masks, object. Each mask has a part of its own, the content and then the source,
    so it can be told later whether a mask is one that a person has already turned down. seen: the digests of what was really read."""
    word = lambda f: (seen or {}).get(str(f)) or stamp(f)
    return f"p{word(case['image'])}-{'.'.join(word(f) + short(source, 6) for source, f in case['masks'])}-{short(object, 4)}"


@functools.lru_cache(100_000)
def parts(files):
    """A fingerprint taken apart: (image, {source: content}). (None, {}) for one that an older version of this tool made."""
    if not re.fullmatch(r"p[0-9a-z]{12}-([0-9a-z]{18}(\.|(?=-)))*-[0-9a-f]{4}", files or ""):
        return None, {}
    image, masks, _ = files[1:].split("-")
    return image, {m[12:]: m[:12] for m in masks.split(".") if m}


def content(files, source):
    return parts(files)[1].get(short(source, 6))


_tiff = logging.getLogger("tifffile")  # it talks to us, not to the person's terminal
_tiff.propagate = False
_tiff.addHandler(logging.NullHandler())


class _Log(logging.Handler):
    """tifffile fills a damaged part with zeros and only logs it. For us a damaged file must never look like a good one."""
    def __init__(self):
        super().__init__(logging.ERROR)
        self.said = []

    def emit(self, record):
        self.said.append(record.getMessage())


def _read(path, what, like=None, seen=None):
    """seen: a place to note what was read. like: the shape it must have. Checked first, as a small file can claim an enormous size."""
    log = _Log()
    _tiff.addHandler(log)
    try:
        with tifffile.TiffFile(path) as t:
            s = t.series[0]
            if any(a in s.axes and n > 1 for a, n in zip(s.axes, s.shape) if a in "SC"):
                raise Problem(f"{what} is in colour or has several channels. The tool needs one grey image.")
            shape, about = [n for n, a in zip(s.shape, s.axes) if a not in "SC"], t.pages[0].description
            if like and [n for n in shape if n > 1] != [n for n in like if n > 1]:
                raise Problem(f"{what} is {size(shape)} and the image is {size(like)}.")
            # A big volume is mapped, not loaded, so the system can drop what is not in use. "c" protects the file itself.
            a = tifffile.memmap(path, mode="c") if s.dataoffset and s.nbytes > 64e6 else s.asarray()
        if log.said:
            raise ValueError(log.said[0])
    except Problem:
        raise
    except MemoryError:
        raise Problem(f"{what} is too big for the memory of this computer.")
    except FileNotFoundError:
        raise Problem(f"{what} is missing.")
    except Exception as e:
        raise Problem(f"{what} could not be read. It may be damaged, or not a TIFF file.") from e
    finally:
        _tiff.removeHandler(log)
    a = np.asarray(a).reshape(shape)  # a mapped file knows its own name, and the judge must not
    if a.ndim > 3 or a.ndim == 3 and a.shape[0] == 1:
        a = a.reshape([n for n in a.shape if n > 1])
    if a.ndim not in (2, 3) or 0 in a.shape:
        raise Problem(f"{what} has the shape {size(a.shape)}. The tool needs a flat image or one volume.")
    if seen is not None:
        seen[str(path)] = stamp(path) if as_file(path, a.nbytes) else digest(a)
    return a, about


def size(shape):
    return " x ".join(map(str, reversed(shape)))  # width first, as people say it


def voxels(path):
    """Number of pixels and bytes for each, without reading them. (0, 0) if the file cannot be opened: reading it says why."""
    try:
        with tifffile.TiffFile(path) as t:
            return int(np.prod(t.series[0].shape)), t.series[0].dtype.itemsize
    except Exception:
        return 0, 0


def memory():
    try:
        if os.name == "nt":
            import ctypes
            about = (ctypes.c_ulonglong * 8)(64)  # its own size first, then all the memory there is
            return about[1] if ctypes.windll.kernel32.GlobalMemoryStatusEx(about) else None
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    except (AttributeError, ValueError, OSError):
        return None


def image(path, seen=None):
    """(array, pixel size in nm for each axis or None)."""
    a, about = _read(path, "The image", None, seen)
    if a.dtype.kind not in "uif":
        raise Problem(f"The image holds {a.dtype} values. The tool needs plain numbers.")
    parts = [a] if a.ndim == 2 else a
    if a.dtype.kind == "f" and not all(np.isfinite(p).all() for p in parts):
        raise Problem("The image has missing values in it.")
    lo, hi = min(p.min() for p in parts), max(p.max() for p in parts)
    if lo == hi:
        raise Problem("The image is blank. Every pixel has the same value.")
    try:  # the lamella set writes its pixel size in the description, in metres
        px = json.loads(about)["pixel_size"]
        return a, (px["y"] * 1e9, px["x"] * 1e9) if a.ndim == 2 else None
    except Exception:
        return a, None


def mask(path, source, shape, classes, seen=None):
    """Class numbers as uint8. With one class, any number above 0 means that class: many tools write 255, or number the objects."""
    what = f"The mask from {source}"
    a, _ = _read(path, what, shape, seen)
    if a.shape != shape:
        raise Problem(f"{what} is {size(a.shape)} and the image is {size(shape)}.")
    if a.dtype.kind not in "uib" and not (a.dtype.kind == "f" and all(np.isfinite(p).all() and (p == np.floor(p)).all() for p in ([a] if a.ndim == 2 else a))):
        raise Problem(f"{what} does not hold whole class numbers. If it holds probabilities, turn them into classes first.")
    if a.min() < 0 or len(classes) > 2 and a.max() >= len(classes):
        raise Problem(f"{what} uses class number {int(a.min() if a.min() < 0 else a.max())}. This kind of object has classes 0 to {len(classes) - 1}.")
    if len(classes) == 2:
        a = (a > 0).astype(np.uint8)
    else:
        a = a.astype(np.uint8)
    if not a.any():
        raise Problem(f"{what} is empty. Nothing is marked in it.")
    return a
