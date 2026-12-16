"""results/error-maps: the error map of the page as files, one TIFF for each image, in the size of the image.

    error-maps/a.tif            of the accepted mask, or of the one ranked first if none is accepted
    error-maps/MODEL/a.tif      of each mask, only when asked for all
    error-maps/error-maps.csv   which file is about which image and mask

0: no doubt. 130 to 255: the tool doubts this pixel, and 255 is the worst. Made from what the page shows (cases/*.masks.gz), so it is the same
map, only larger: the blocks of the page's small copy can be seen in it. Written when somebody asks for it, and not kept up to date."""
import csv, gzip, io, unicodedata, zipfile
import numpy as np
import tifffile
from . import Problem, correct, readers
from .judging import insist, swap_in

TABLE = "error-maps.csv"


def packed(store, c):
    """(masks, slices, height, width), as the page has them. What is in the bits: judge_arrays() in judging.py."""
    W, H = c["size"]
    try:
        return np.frombuffer(gzip.decompress((store.path / "cases" / f"{c['file']}.masks.gz").read_bytes()), "<u2").reshape(len(c["masks"]), c["slices"], H, W)
    except (OSError, ValueError, EOFError):
        raise Problem(f"The results of {c['id']} cannot be read any more. Run the tool again on this folder.")


def doubt(all_, c, said, j):
    """The error map of mask j at the size of the page: 0, or 1 to 63. A place where the person has looked is not in doubt any more, and neither is
    what their answers corrected. The same as draw() and corrected() in app.js."""
    out = all_[j] >> 10
    for key in said.get("flags", {}):
        m, i = map(int, key.split(":"))
        if m == j:
            out[(all_[j] >> 4 & 63) == i + 1] = 0
    for key, place, _ in correct.fixes(c, said, j)[0]:
        m, i = key.split(":")
        if m == "s":
            W, H = c["size"]
            out[0][correct.inside([tuple(map(float, p.split())) for p in place["path"][1:-1].split("L")], W, H)] = 0
        else:
            out[(all_[int(m)] >> 4 & 63) == int(i) + 1] = 0
    return out


def full(small, c):
    """At the size of the image, 0 to 255."""
    (X, Y, Z), (f, fz) = c["raw"], c["step"]
    grey = np.where(small, np.round(255 * (.5 + small / 126)), 0).astype(np.uint8)
    out = grey.repeat(fz, 0)[:Z].repeat(f, 1)[:, :Y].repeat(f, 2)[:, :, :X]
    return out if c["slices"] > 1 or Z > 1 else out[0]


def listed(folder):
    """The rows of the table, without the ' that keeps a spreadsheet from running a name as a formula."""
    try:
        with open(folder / TABLE, newline="", encoding="utf-8") as f:
            return [[v[1:] if v[:2] in ("'=", "'+", "'-", "'@") else v for v in r] for r in csv.reader(f)][1:]
    except OSError:
        return []


def write(store, which="best"):
    """Make them anew. Returns the folder and how many there are. Files that an earlier call made and that are not asked for now go away."""
    with store.lock:
        store.refresh()
        said, mode = store.said(), store.mode()
        cases = [(c, said.get(c["id"], {}), store.decision(c, said.get(c["id"], {}), mode)) for c in store.judged() if c.get("masks") and c["order"]]
    folder, head, rows, todo, taken = store.path / "error-maps", ["file", "case", "mask", "source", "rank"], [], [], set()
    for c, mine, (outcome, _, mask, *_) in cases:
        name = f"{c['id']}.tif"
        if (flat := unicodedata.normalize("NFC", name).casefold()) in taken:  # on most disks A and a are one file
            name = f"{c['id']}-{readers.short(c['id'], 8)}.tif"
        taken.add(flat)
        best = mask - 1 if outcome == "accept" and mask else c["order"][0]
        for file, j in [(name, best)] + ([(f"{m['source']}/{name}", j) for j, m in enumerate(c["masks"])] if which == "all" else []):
            rows.append([file, c["id"], j + 1, c["masks"][j]["source"], c["order"].index(j) + 1])
            todo.append((c, mine, j, folder / file))
    with store.approved.hold(".error-maps.lock", 600):
        before = listed(folder)
        ours, wanted = {r[0] for r in before}, {r[0] for r in rows}
        strange = [r[0] for r in rows if r[0] not in ours and (folder / r[0]).exists()]
        if strange:
            raise Problem(f"{folder} holds {strange[0]}, which did not come from this tool. Move it away, and try again.")
        folder.mkdir(exist_ok=True)
        swap_in(folder / TABLE, store.csv([head, *rows, *(r for r in before if r[0] not in wanted)]).encode())  # first, so that a file of ours is always known as ours
        for name in ours - wanted:
            insist((folder / name).unlink, True)
        last, all_, done = None, None, []
        for row, (c, mine, j, to) in zip(rows, todo):
            if last != c["id"]:
                last, all_ = c["id"], packed(store, c)
            data = io.BytesIO()
            tifffile.imwrite(data, full(doubt(all_, c, mine, j), c), compression="zlib", metadata=None)
            now = store.cases.get(c["id"], {})
            if (now.get("files"), now.get("judge"), now.get("status")) != (c["files"], c["judge"], c["status"]):  # judged again meanwhile, so this may be about other files
                insist(to.unlink, True)
                continue
            to.parent.mkdir(exist_ok=True)
            swap_in(to, data.getvalue())
            done.append(row)
        swap_in(folder / TABLE, store.csv([head, *done]).encode())
    return folder, len(done)


def pack(store, out):
    """The same as one zip file, written to something that can only be written to."""
    folder, _ = write(store)
    with zipfile.ZipFile(out, "w") as z:
        z.write(folder / TABLE, f"error-maps/{TABLE}")
        for name, *_ in listed(folder):
            z.write(folder / name, f"error-maps/{name}")
