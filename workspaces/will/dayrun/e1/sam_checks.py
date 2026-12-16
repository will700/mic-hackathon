# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "sam2", "segment-anything", "opencv-python-headless", "tifffile", "imagecodecs"]
# ///
"""E1 of the day run: ready-made segmenters (SAM2, micro-sam EM organelles) as a reference for one mask.

usage: uv run sam_checks.py MODEL DATASET [CASES...]      MODEL: sam2 | microsam   DATASET: lamella | vesicle | placenta | synapse
Per case it writes data/_work/dayrun/e1/{MODEL}/{case}.json: for every mask (given and our own), three label-free checks:
  prm_iou   : prompted from the mask (self-consistency). Each connected piece of each class in a 2D slice is given to the
              segmenter as a box plus one point at its centre; score = area-weighted mean IoU of the segmenter's answer with the piece.
  amg_pur   : independent. The segmenter's automatic segments (grid of points, never the mask): area-weighted share of each
              segment that falls in the mask's majority class inside it (a mask that cuts real objects scores low).
  amg_bf    : independent. Boundary F1 (2 px) between the mask's class borders and the automatic segments' borders.
The automatic segments and the image embedding are computed once per slice and shared by every mask of the case.
Truth is never read here (the collector reads it). 3D: a fixed set of slices along z (SLICES per volume).
"""
import glob, json, os, sys, time
import numpy as np, scipy.ndimage as ndi, torch, tifffile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
W = os.path.join(REPO, "data/_work/overnight")
OUT = os.path.join(REPO, "data/_work/dayrun/e1")
MOD = os.path.join(REPO, "data/outside/models")
SLICES = 6
T1RECIPES = ["u2d_s0", "u2d_s1", "u2d_short", "u2d_small", "u2d_3dir", "u3d_s0", "u3d_s1", "u3d_few", "u2d_s2", "u2d_lowres", "u3d_long"]
LRECIPES = ["l_s0", "l_s1", "l_short", "l_small", "l_lowres", "l_8bit", "l_few", "l_noaug"]


# ---------------------------------------------------------------- cases: image (2D or 3D, float) and {mask_id: (source, mask)}
def lamella(i):
    import csv
    key = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/key.csv")))}
    split = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json")))
    fold = {i: int(f.split("_")[1]) for f, ids in split["dev_folds"].items() for i in ids}
    z = np.load(os.path.join(REPO, "data/_work/sweep_lamella", f"{i}.npz"))
    perm = np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)
    roles = np.array([key[i][s] for s in "ABCD"])[perm]
    L = z["L"].reshape(512, 768, 4)
    masks = {f"{i}/{roles[k]}": (roles[k], L[..., k].copy()) for k in range(4)}   # includes the proofread label (scored as one of the 4 given)
    for r in LRECIPES:
        f = f"{W}/t1/lam/{i}__{r}.npz"
        if os.path.exists(f) and os.path.exists(f"{W}/t1/lam/_done_{r}_f{fold[i]}"):
            masks[f"{i}/{r}"] = ("track1", np.load(f)["label"])
    return z["img"].astype(np.float32)[None], {k: (s, m[None]) for k, (s, m) in masks.items()}


def ds2(a):
    z, y, x = a.shape
    return a.astype(np.float32).reshape(z // 2, 2, y // 2, 2, x // 2, 2).mean(axis=(1, 3, 5))


def volume(c, ds):
    T1 = json.load(open(f"{W}/t1/split.json")); info = T1[c]
    z = np.load(f"{W}/t1/cache/{c}.npz"); sh = tuple(z["shape"]); img = z["img"].astype(np.float32)
    masks = {}
    if ds == "vesicle":
        for f in sorted(glob.glob(f"{REPO}/data/cryoet/CryoET_Synaptic_Vesicle/segmentations/{c}_pred_*.tif")):
            masks[f"{c}/given_{f.split('_pred_')[1][:-4]}"] = ("given", (tifffile.imread(f) > 0).astype(np.uint8))
    if ds == "placenta":
        for f in sorted(glob.glob(f"{REPO}/data/placenta/Hackathon/segmentations/{c}_pred_*.tif")):
            masks[f"{c}/given_{f.split('_pred_')[1][:-4]}"] = ("given", (ds2(tifffile.imread(f) > 0) >= 0.5).astype(np.uint8))
    h = 1 - info["half"] if info["part"] == "loop" else 0
    for r in T1RECIPES:
        f = f"{W}/t1/masks/{c}__{r}__h{h}.npz"
        if os.path.exists(f):
            masks[f"{c}/{r}"] = ("track1", np.unpackbits(np.load(f)["mask"], axis=-1)[..., : sh[-1]].astype(np.uint8))
    return img, masks


def cases(ds):
    if ds == "lamella":
        return sorted(json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json")))["dev"])
    T1 = json.load(open(f"{W}/t1/split.json")); code = {"vesicle": "ves", "placenta": "pla", "synapse": "syn"}[ds]
    return sorted(c for c, v in T1.items() if v["dataset"] == code and v["part"] != "excluded")   # labelled volumes too: truth is read only by the collector


# ---------------------------------------------------------------- segmenters
class Seg:
    def __init__(self, name):
        self.name = name
        if name == "sam2":
            from sam2.build_sam import build_sam2
            from sam2.sam2_image_predictor import SAM2ImagePredictor
            from sam2.automatic_mask_generator import SAM2AutomaticMaskGenerator
            m = build_sam2("configs/sam2.1/sam2.1_hiera_b+.yaml", f"{MOD}/sam2/sam2.1_hiera_base_plus.pt", device="cuda")
            self.pred = SAM2ImagePredictor(m)
            self.amg = SAM2AutomaticMaskGenerator(m, points_per_side=32, pred_iou_thresh=0.7, stability_score_thresh=0.9, min_mask_region_area=20)
        else:
            from segment_anything import sam_model_registry, SamPredictor, SamAutomaticMaskGenerator
            m = sam_model_registry["vit_b"]()
            m.load_state_dict(torch.load(f"{MOD}/micro-sam/vit_b_em_organelles_v1.pth", map_location="cpu")); m.cuda().eval()
            self.pred = SamPredictor(m)
            # micro-sam's decoder scores its own answers low on these images: at 0.7 / 0.9 it keeps no automatic segment at all (16 Dec),
            # so the second try ('microsam_lo') uses 0.4 / 0.7, fixed before looking at any score
            lo = os.environ.get("MICROSAM_LO") == "1"; self.name = "microsam_lo" if lo else name
            self.amg = SamAutomaticMaskGenerator(m, points_per_side=32, pred_iou_thresh=0.4 if lo else 0.7, stability_score_thresh=0.7 if lo else 0.9, min_mask_region_area=20)

    @torch.inference_mode()
    def set(self, rgb):
        self.hw = rgb.shape[:2]
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=self.name == "sam2"):
            self.pred.set_image(rgb)

    @torch.inference_mode()
    def boxes(self, boxes, points):
        """boxes (N,4) xyxy, points (N,2) xy -> (N,H,W) bool"""
        out = []
        for a in range(0, len(boxes), 64):
            b, p = boxes[a:a + 64].astype(np.float32), points[a:a + 64].astype(np.float32)
            if self.name == "sam2":
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    m, _, _ = self.pred.predict(point_coords=p[:, None], point_labels=np.ones((len(p), 1)), box=b, multimask_output=False)
                m = np.asarray(m)
                m = m.reshape(len(b), -1, *self.hw)[:, 0] > 0
            else:
                tb = self.pred.transform.apply_boxes_torch(torch.tensor(b, device="cuda"), self.hw)
                tp = self.pred.transform.apply_coords_torch(torch.tensor(p[:, None], device="cuda"), self.hw)
                m, _, _ = self.pred.predict_torch(point_coords=tp, point_labels=torch.ones((len(p), 1), device="cuda"), boxes=tb, multimask_output=False)
                m = m[:, 0].cpu().numpy()
            out.append(m)
        return np.concatenate(out) if out else np.zeros((0, *self.hw), bool)

    @torch.inference_mode()
    def auto(self, rgb):
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=self.name == "sam2"):
            return [d["segmentation"] for d in self.amg.generate(rgb)]


def rgb(sl):
    lo, hi = np.percentile(sl, [1, 99]); u = np.clip((sl - lo) / (hi - lo + 1e-8), 0, 1)
    return np.repeat((u * 255).astype(np.uint8)[..., None], 3, -1)


def border(lab):
    b = np.zeros(lab.shape, bool)
    b[:-1] |= lab[:-1] != lab[1:]; b[1:] |= lab[:-1] != lab[1:]
    b[:, :-1] |= lab[:, :-1] != lab[:, 1:]; b[:, 1:] |= lab[:, :-1] != lab[:, 1:]
    return b


def pieces(m, amin):
    """connected pieces of every class whose box is not the whole slice: boxes, centre points, labels"""
    H, Wd = m.shape; B, P, PC = [], [], []
    for c in np.unique(m):
        lab, n = ndi.label(m == c)
        if n == 0: continue
        sl = ndi.find_objects(lab); area = ndi.sum_labels(np.ones_like(lab), lab, np.arange(1, n + 1))
        for k in np.argsort(-area)[:150]:
            if area[k] < amin: break
            ys, xs = sl[k]
            if (ys.stop - ys.start) > 0.9 * H and (xs.stop - xs.start) > 0.9 * Wd: continue
            piece = lab[sl[k]] == k + 1; d = ndi.distance_transform_edt(np.pad(piece, 1))[1:-1, 1:-1]
            y, x = np.unravel_index(np.argmax(d), d.shape)
            B.append([xs.start, ys.start, xs.stop - 1, ys.stop - 1]); P.append([xs.start + x, ys.start + y]); PC.append((sl[k], k + 1, lab))
    return np.array(B).reshape(-1, 4), np.array(P).reshape(-1, 2), PC


def run_case(seg, ds, c):
    out = f"{OUT}/{seg.name}/{c}.json"
    if os.path.exists(out): return "cached"
    t0 = time.time()
    img, masks = lamella(c) if ds == "lamella" else volume(c, ds)
    zs = [0] if img.shape[0] == 1 else list(np.linspace(0, img.shape[0] - 1, SLICES + 2).round().astype(int)[1:-1])
    amin = 30 if ds == "lamella" else 15
    res = {k: dict(source=s, iou_num=0.0, iou_den=0.0, pur_num=0.0, pur_den=0.0, bp=0, bpn=0, br=0, brn=0) for k, (s, m) in masks.items()}
    for z in zs:
        im = rgb(img[z]); seg.set(im); auto = seg.auto(im)
        ab = np.zeros(im.shape[:2], bool)
        for a in auto: ab |= border(a.astype(np.uint8))
        abd = ndi.binary_dilation(ab, iterations=2)
        for k, (s, m) in masks.items():
            sl = m[z]; r = res[k]
            B, P, PC = pieces(sl, amin)
            if len(B):
                S = seg.boxes(B, P)
                for j, (bb, lid, lab) in enumerate(PC):
                    piece = lab == lid; a = piece.sum(); inter = (S[j] & piece).sum(); uni = (S[j] | piece).sum()
                    r["iou_num"] += a * inter / max(uni, 1); r["iou_den"] += a
            for a in auto:
                v = sl[a]
                if v.size: r["pur_num"] += np.bincount(v).max(); r["pur_den"] += v.size
            mb = border(sl); mbd = ndi.binary_dilation(mb, iterations=2)
            r["bp"] += int((mb & abd).sum()); r["bpn"] += int(mb.sum()); r["br"] += int((ab & mbd).sum()); r["brn"] += int(ab.sum())
    final = {}
    for k, r in res.items():
        p = r["bp"] / max(r["bpn"], 1); q = r["br"] / max(r["brn"], 1)
        final[k] = dict(source=r["source"], prm_iou=r["iou_num"] / r["iou_den"] if r["iou_den"] else float("nan"),
                        amg_pur=r["pur_num"] / r["pur_den"] if r["pur_den"] else float("nan"), amg_bf=2 * p * q / (p + q) if p + q else 0.0)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(dict(case=c, dataset=ds, slices=[int(z) for z in zs], seconds=time.time() - t0, masks=final), open(out + ".tmp", "w"))
    os.replace(out + ".tmp", out)
    return f"{time.time() - t0:.1f}s {len(masks)} masks"


if __name__ == "__main__":
    name, ds = sys.argv[1], sys.argv[2]
    todo = sys.argv[3:] or cases(ds)
    seg = Seg(name)
    for c in todo:
        print(c, run_case(seg, ds, c), flush=True)
