# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow", "scipy", "scikit-image"]
# ///
"""Make the mock-up's results folder: uv run workspaces/yoel/mockup/make_results.py   (needs data/_web, see shared/README.md)

Stands in for Load, Judge and Flag in docs/notes/2026-12-15-product-system-design.md. Images and masks are real.
THE SCORES AND CUT-OFFS ARE PLACEHOLDERS. A flag is a place where one mask differs from most of the others (or, with
one mask, a loose piece). Nothing here was tuned or checked, and the answers in the source index are never copied.

Writes app/results/index.js (all cases) and app/results/<id>.js (one case's masks), as scripts so the page opens
straight from disk. A mask is a gzipped uint8 volume (slices, h, w): low bits = class, 128 = suspect.
"""
import base64, gzip, json, pathlib, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage import measure

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WEB, OUT = ROOT / "data/_web", HERE / "app/results"
CLASSES = {"lamella": ["Background", "Platinum", "Lamella", "Crack", "Vacuum"], "vesicle": ["Background", "Vesicle"],
           "placenta": ["Background", "Tissue"]}
# Accept at or above the first number, reject below the second, otherwise ask a person. A more cautious mode is surer
# before it acts alone, so the gap between the two widens on both sides. Invented numbers.
CUTS = {"lenient": (0.84, 0.79), "balanced": (0.90, 0.78), "cautious": (0.96, 0.75)}

# Picked to fill all three routes, so the counts say nothing about how good real masks are.
LAMELLA = ["img_0034", "img_0039", "img_0090", "img_0114", "img_0121", "img_0146", "img_0023", "img_0101", "img_0155",
           "img_0025", "img_0048", "img_0071", "img_0078", "img_0091", "img_0094", "img_0112", "img_0116", "img_0131", "img_0147"]


def score(x):
    return round(float(np.clip(x, 0, 1)), 2)


def suspects(masks):
    """Per mask: where it differs from what most of the others say, with thin border differences removed."""
    out = []
    for i, m in enumerate(masks):
        others = np.stack([o for j, o in enumerate(masks) if j != i])
        votes = np.stack([(others == c).sum(0) for c in range(int(masks.max()) + 1)])
        top = votes.argmax(0).astype(np.uint8)
        bad = (top != m) & (votes.max(0) * 2 > len(others))
        bad = ndi.binary_opening(bad, np.ones((1, 3, 3)))
        out.append((bad, top))
    return out


def flags(bad, top, mask, everyone, names, min_px, limit=6, why=None):
    lab, n = ndi.label(bad, np.ones((3, 3, 3)))
    if not n:
        return []
    size = np.bincount(lab.ravel())[1:]
    found = []
    for k in np.argsort(-size)[:limit]:
        if size[k] < min_px:
            break
        region = lab == k + 1
        z = int(region.sum((1, 2)).argmax())
        zs = np.flatnonzero(region.any((1, 2)))
        ys, xs = np.nonzero(region[z])
        here = int(np.bincount(mask[region]).argmax())
        there = int(np.bincount(top[region]).argmax()) if top is not None else 0
        if why:
            text = why
        elif len(names) > 2:
            text = f"Marked {names[here].lower()} where most other masks say {names[there].lower()}."
        else:
            text = (f"Marked {names[1].lower()} where most other masks mark nothing." if here else
                    f"Left blank where most other masks mark {names[1].lower()}.")
        fat = np.pad(ndi.binary_dilation(region[z], iterations=3), 1)
        line = max(measure.find_contours(fat.astype(float), 0.5), key=len) - 1
        line = measure.approximate_polygon(line, 0.8)
        found.append({"z": z, "z0": int(zs[0]), "z1": int(zs[-1]), "box": [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                      "path": "M" + "L".join(f"{x:.0f} {y:.0f}" for y, x in line) + "Z", "size": int(size[k]), "reason": text,
                      "says": here, "others": there if top is not None else None,
                      "by": [int(np.bincount(m[region]).argmax()) for m in everyone]})  # what each mask says there
    return found


def verdicts(q):
    return {k: "accept" if q >= a else "reject" if q < r else "review" for k, (a, r) in CUTS.items()}


def write(case, masks, bads, image, thumb):
    (OUT / f"{case['id']}.webp").write_bytes(image) if isinstance(image, bytes) else image.save(OUT / f"{case['id']}.webp", quality=60)
    thumb.convert("L").resize((192, 128), Image.LANCZOS, box=None).save(OUT / f"{case['id']}_thumb.webp", quality=75)
    packed = [base64.b64encode(gzip.compress((m | (b.astype(np.uint8) << 7)).tobytes(), 9, mtime=0)).decode() for m, b in zip(masks, bads)]
    (OUT / f"{case['id']}.js").write_text(f"LOADED({json.dumps(case['id'])},{json.dumps(packed)})\n")


def finish(case, ms, n):
    """Order the masks, pick the verdicts and the one-line reason."""
    case["masks"] = ms
    case["order"] = sorted(range(len(ms)), key=lambda i: -ms[i]["rank_score"])
    best = ms[case["order"][0]]
    q = best["quality"]
    case["verdict"] = verdicts(q) if q is not None else dict.fromkeys(CUTS, "review")
    f = best["flags"][0] if best["flags"] else None
    names = [c.lower() for c in case["classes"]]
    if n == 1:
        case["why"] = "There is only one mask, and some parts of it look loose."
    elif q is not None and q < CUTS["balanced"][1]:
        case["why"] = f"None of the {n} masks scores well."
    elif f and len(names) > 2:  # asks, and does not say which mask claims what, so the person looks first
        case["why"] = "The masks disagree. Is it {} or {}?".format(*(names[k] for k in sorted((f["says"], f["others"]), key=lambda k: (k == 0, k))))
    elif f:
        case["why"] = "The masks disagree. Is it a vesicle or not?" if names[1] == "vesicle" else f"The masks disagree. Is it {names[1]} or not?"
    else:
        case["why"] = "Nothing stands out."
    if q is None:
        case["limit"] = "With one mask there is nothing to compare it with, so the tool asks you." if n == 1 else "The tool can rank these masks. It cannot yet tell how good the best one is, so it asks you."
    return case


def lamella(index, cid, only=None, new_id=None):
    src = next(c for c in index["cases"] if c["id"] == cid)
    lab = np.round(np.asarray(Image.open(WEB / "fibsem" / src["labels"])).astype(float) / index["label_scale"]).astype(np.uint8)
    masks = lab.reshape(4, 512, 768)[:, None]
    # A real user has no hand-corrected mask, so it is left out. Only the three model masks are judged.
    slots = [s for s in "ABCD" if src["slots"][s]["who"] != "proofread"]
    masks, names = masks[["ABCD".index(s) for s in slots]], CLASSES["lamella"]
    if only is not None:
        masks, slots = masks[[only]], [slots[only]]
        piece, n = ndi.label(masks[0, 0] == 2, np.ones((3, 3)))
        keep = np.bincount(piece.ravel()).argsort()[::-1]
        main = next(k for k in keep if k)
        sus = [(((piece > 0) & (piece != main))[None], None)]
    else:
        sus = suspects(masks)
    ms = []
    for i, s in enumerate(slots):
        x, (bad, top) = src["slots"][s], sus[i]
        extra = max(0, x["lamella_regions"] - 1) + x["specks"]
        diff = float(bad.mean())
        agree = None if only is not None else {"score": score(1 - diff / 0.035), "reason": f"{100 * diff:.1f}% of the image differs from most of the other masks."}
        phys = {"score": score(1 / (1 + 0.25 * extra)), "reason": "The lamella is one piece, as expected." if not extra else f"{extra} loose piece{'s' * (extra != 1)}. A lamella should be one slab."}
        fit = {"score": score(x["edge"] / 3.2), "reason": f"The image changes {x['edge']:.1f} times more at the mask's border than elsewhere."}
        parts = [(agree, .5), (phys, .25), (fit, .25)]
        q = sum(p["score"] * w for p, w in parts if p) / sum(w for p, w in parts if p)
        ms.append({"source": x["who"], "rank_score": round(q, 4), "quality": score(q) if agree else None, "pillars": {"image_fit": fit, "physics": phys, "disagreement": agree},
                   "flags": flags(bad, top, masks[i], masks, names, 60 if only is None else 4, why=None if only is None else "A loose piece of lamella, apart from the main slab.")})
    case = {"id": new_id or cid, "object": "lamella", "size": [768, 512], "slices": 1, "classes": names}
    im = Image.open(WEB / "fibsem" / src["image"])
    write(case, masks, [b for b, _ in sus], (WEB / "fibsem" / src["image"]).read_bytes(), im)
    return finish(case, ms, len(ms))


def volume(ds, obj, cid, dtype, step=1):
    index = json.loads((WEB / ds / "index.json").read_text())
    src = next(c for c in index["cases"] if c["id"] == cid)
    f = WEB / ds / cid / f"mask.{'u8' if dtype == 'u1' else 'u16'}.gz"
    bits = np.frombuffer(gzip.decompress(f.read_bytes()), "<" + dtype).reshape(-1, 256, 256)[::step]
    n, names = len(src["preds"]), CLASSES[obj]
    masks = np.stack([(bits >> i & 1).astype(np.uint8) for i in range(n)])
    sus = suspects(masks)
    ms = []
    for i, (bad, top) in enumerate(sus):
        mark = max(1, int(masks[i].sum()))
        diff = float(bad.sum() / max(mark, top.sum()))
        agree = {"score": score(1 - diff), "reason": f"{100 * diff:.0f}% of the marked volume differs from most of the other masks."}
        small = src["cand"][i].get("specks", 0)
        phys = {"score": score(1 / (1 + small / 40)), "reason": f"{small} tiny loose pieces."}
        fit = {"score": score(src["cand"][i]["contrast"] / 1.6), "reason": f"The marked parts are {'darker' if ds == 'cryoet' else 'brighter'} than the rest, by {src['cand'][i]['contrast']:.1f} times the image's usual spread of greys."}
        ms.append({"rank_score": round(.6 * agree["score"] + .2 * phys["score"] + .2 * fit["score"], 4), "quality": None,
                   "pillars": {"image_fit": fit, "physics": phys, "disagreement": agree}, "flags": flags(bad, top, masks[i], masks, names, 60),
                   "profile": [int(v) for v in bad.sum((1, 2))]})
    case = {"id": f"{obj}_{cid}" if ds == "cryoet" else cid, "object": obj, "size": [256, 256], "slices": len(bits), "classes": names}
    sheet = Image.open(WEB / ds / cid / "img.webp").convert("L")
    tiles = [sheet.crop((z % 8 * 256, z // 8 * 256, z % 8 * 256 + 256, z // 8 * 256 + 256)) for z in range(0, src["slices"], step)]
    packed = Image.new("L", (2048, 256 * -(-len(tiles) // 8)))
    for z, t in enumerate(tiles):
        packed.paste(t, (z % 8 * 256, z // 8 * 256))
    finish(case, ms, n)
    best = ms[case["order"][0]]["flags"]
    write(case, masks, [b for b, _ in sus], packed, tiles[best[0]["z"] if best else len(tiles) // 2].crop((0, 43, 256, 213)))
    return case


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    index = json.loads((WEB / "fibsem/index.json").read_text())
    dev = set(json.loads((ROOT / "shared/splits/lamella_split.json").read_text())["dev"])
    assert set(LAMELLA) <= dev, "only lamella dev images may be shown"
    cases = [lamella(index, c) for c in LAMELLA]
    cases.append(lamella(index, "img_0096", 1))  # one mask only
    cases += [volume("cryoet", "vesicle", "001", "u1"), volume("cryoet", "vesicle", "044", "u1"), volume("placenta", "placenta", "WL006", "u2", 2)]
    # The awkward case: a file that could not be read. Never an Accept.
    cases.append({"id": "img_broken", "object": "lamella", "size": [768, 512], "slices": 1, "classes": CLASSES["lamella"], "masks": [], "order": [],
                  "verdict": dict.fromkeys(CUTS, "review"), "why": "The mask file could not be read.", "error": "labels/img_broken.tif is not a valid TIFF file."})
    # The order cases arrive in: the three routes mixed evenly, as they would be in a lab.
    groups = {v: [c for c in cases if c["verdict"]["balanced"] == v] for v in ("accept", "review", "reject")}
    cases = [c for *_, c in sorted((((i + .5) / len(g), v, c) for v, g in groups.items() for i, c in enumerate(g)), key=lambda t: t[:2])]
    (OUT / "index.js").write_text("RESULTS=" + json.dumps({"judge": "placeholder", "placeholder": True, "cuts": CUTS, "cases": cases}, separators=(",", ":")) + "\n")
    text = (OUT / "index.js").read_text()
    assert not any(w in text for w in ("proofread", "vs_truth")), "the answer leaked into the results"
    asks = [sum(c["verdict"][k] == "review" for c in cases) for k in ("lenient", "balanced", "cautious")]
    assert asks == sorted(asks), f"a more cautious mode must ask more often: {asks}"
    assert all(c["verdict"][k] == "review" for c in cases if not c["masks"] for k in CUTS), "an unreadable case was settled"
    print("cases for a person, lenient to cautious:", asks)
    for c in cases:
        b = c["masks"][c["order"][0]] if c["masks"] else None
        print(c["id"], c["verdict"]["lenient"][:3], c["verdict"]["balanced"][:3], c["verdict"]["cautious"][:3], b and (b["quality"], len(b["flags"])), [m["quality"] for m in c["masks"]][:4])
