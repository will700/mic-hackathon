"""A one-mask check for 3D masks: agreement with our own trained reference model (day run E3, 16 Dec).

    from reference_check import ref_agree
    r = ref_agree(image, mask, ctx, object="vesicle")   # or "placenta";  -> dict(value, map, reason), like workspaces/will/overnight/techniques.py
value  : Dice of the mask with the reference model's mask (higher = better)
map    : 1 where the mask and the reference disagree (where to look), else 0
reason : one sentence naming the main kind of difference (also as 'kind': missed objects, extra objects, too thick, too thin)
The reference is computed once per image and kept in ctx["ref_<object>"], so many masks of one image share it.

Weights: data/_work/dayrun/reference/{ves|pla}_u2d_s0.pt (train_reference.py; 2D U-Net slice by slice, trained on the vote of the given masks
of every non-labelled volume). Image preprocessing as in training: placenta is averaged 2x2x2 first and the answer brought back to full size;
both are scaled by their 1st and 99th percentiles. Needs torch; uses the GPU if there is one (a vesicle volume: about a second; CPU: slower).
Evidence (given masks, one at a time; real labels on the 7 labelled volumes): order inside a volume 0.66 vesicles, 0.95 and 0.96 placenta (this deployed model; 0.82 for the half-trained one at half size), against -0.09 and 0.38
for the overnight one-mask checks. Two masks: picks the better one (Dice lost 0.004 vesicles, 0.002 placenta; random 0.020, 0.031).
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
WEIGHTS = os.environ.get("REF_WEIGHTS", os.path.join(REPO, "data/_work/dayrun/reference"))
CODE = {"vesicle": "ves", "placenta": "pla"}
_NETS = {}


def _net(obj):
    import torch
    if obj not in _NETS:
        sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/track1"))
        import train3d as T
        ck = torch.load(os.path.join(WEIGHTS, f"{CODE[obj]}_u2d_s0.pt"), map_location="cpu", weights_only=False)
        net = T.UNet(2, ck["R"]["base"], [2, 2, 2, 2]); net.load_state_dict(ck["state"])
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        _NETS[obj] = (net.to(dev).eval(), dev, T.pad_to)
    return _NETS[obj]


def reference(image, obj):
    """the reference model's mask for this image (same shape), bool"""
    import torch
    net, dev, pad_to = _net(obj)
    img = np.asarray(image, np.float32); full = img.shape
    if obj == "placenta":
        z, y, x = (s - s % 2 for s in full)
        img = img[:z, :y, :x].reshape(z // 2, 2, y // 2, 2, x // 2, 2).mean(axis=(1, 3, 5))
    lo, hi = np.percentile(img, [1, 99]); img = np.clip((img - lo) / (hi - lo + 1e-8), 0, 1).astype(np.float16).astype(np.float32)
    vp, sh = pad_to(img, (16, 16)); out = []
    with torch.no_grad():
        for i in range(0, len(vp), 32):
            xb = torch.from_numpy(np.ascontiguousarray(vp[i:i + 32]))[:, None].to(dev)
            with torch.autocast(dev, torch.bfloat16, enabled=dev == "cuda"):
                out.append((torch.sigmoid(net(xb).float())[:, 0, : sh[0], : sh[1]] >= 0.5).cpu().numpy())
    m = np.concatenate(out)
    if obj == "placenta":
        m = m.repeat(2, 0).repeat(2, 1).repeat(2, 2)
        m = np.pad(m, [(0, f - s) for f, s in zip(full, m.shape)], mode="edge")
    return m


def ref_agree(image, mask, ctx=None, object="vesicle", **k):
    ctx = {} if ctx is None else ctx
    key = f"ref_{object}"
    if key not in ctx: ctx[key] = reference(image, object)
    ref = ctx[key]; m = np.asarray(mask) > 0
    s = m.sum() + ref.sum(); d = float(2 * (m & ref).sum() / s) if s else 1.0
    diff = m ^ ref; k = kinds(m, ref); main = int(np.argmax(k))
    reason = (f"Overlap {d:.2f} with our trained reference model. Main difference: {KINDS[main]} "
              f"({100 * k[main] / max(sum(k), 1):.0f}% of the differing voxels; {100 * diff.sum() / max(ref.sum(), 1):.0f}% of the reference's size differs).")
    return dict(value=d, map=diff.astype(np.float32), reason=reason, kind=KINDS[main])


KINDS = ["missed objects", "extra objects", "too thick", "too thin"]


def kinds(m, o):
    """voxel counts of the four kinds of difference of mask m against o (day run E10: the main kind is right for 88 to 91% of given vesicle masks;
    for placenta no better than always saying 'too thin')"""
    import scipy.ndimage as ndi
    lo, _ = ndi.label(o); missed = (lo > 0) & ~np.isin(lo, np.unique(lo[m & (lo > 0)]))
    lm, _ = ndi.label(m); extra = (lm > 0) & ~np.isin(lm, np.unique(lm[o & (lm > 0)]))
    return [int(missed.sum()), int(extra.sum()), int((m & ~o & ~extra).sum()), int((o & ~m & ~missed).sum())]
