# /// script
# dependencies = ["numpy", "tifffile", "torch"]
# ///
"""GPU pre-compute per tomogram (unlabelled cases only): locally normalised intensity and a dark-sheet (membrane)
Hessian detector. Saved as float16 in cache/<case>_maps.npz.

Assumes z spacing = 2 x xy spacing (vesicles ~26 px across in-plane, ~13 slices in z)."""
import os, sys
import numpy as np, torch
import torch.nn.functional as F
from common import cases, load_image, CACHE

dev = "cuda"
ZS = 2.0  # z voxel spacing in xy-pixel units


def gk(sigma):
    r = max(1, int(np.ceil(3 * sigma)))
    x = torch.arange(-r, r + 1, dtype=torch.float32, device=dev)
    k = torch.exp(-x ** 2 / (2 * sigma ** 2))
    return k / k.sum()


def blur(v, sxy, sz):
    # v: (1,1,Z,Y,X)
    kx = gk(sxy)
    v = F.conv3d(F.pad(v, (len(kx) // 2,) * 2 + (0,) * 4, mode="replicate"), kx.view(1, 1, 1, 1, -1))
    v = F.conv3d(F.pad(v, (0, 0) + (len(kx) // 2,) * 2 + (0, 0), mode="replicate"), kx.view(1, 1, 1, -1, 1))
    if sz > 0.2:
        kz = gk(sz)
        v = F.conv3d(F.pad(v, (0,) * 4 + (len(kz) // 2,) * 2, mode="replicate"), kz.view(1, 1, -1, 1, 1))
    return v


def d(v, axis, h=1.0):
    return (torch.roll(v, -1, axis) - torch.roll(v, 1, axis)) / (2 * h)


def sheetness(I, s):
    v = blur(I, s, s / ZS)[0, 0]
    gz, gy, gx = d(v, 0, ZS), d(v, 1), d(v, 2)
    H = torch.stack([torch.stack([d(gz, 0, ZS), d(gz, 1), d(gz, 2)], -1),
                     torch.stack([d(gy, 0, ZS), d(gy, 1), d(gy, 2)], -1),
                     torch.stack([d(gx, 0, ZS), d(gx, 1), d(gx, 2)], -1)], -2)
    H = 0.5 * (H + H.transpose(-1, -2)) * s ** 2  # scale-normalised
    out = torch.empty(v.shape, device=dev)
    Hf = H.reshape(-1, 3, 3)
    of = out.view(-1)
    for i in range(0, Hf.shape[0], 4_000_000):
        ev = torch.linalg.eigvalsh(Hf[i:i + 4_000_000])  # ascending
        l1, l2, l3 = ev[:, 0], ev[:, 1], ev[:, 2]
        # dark sheet: strong positive curvature across the sheet, small curvature along it
        of[i:i + 4_000_000] = torch.clamp(l3 - l2.abs() - l1.abs(), min=0)
    return out


def main(case):
    out = f"{CACHE}/{case}_maps.npz"
    if os.path.exists(out):
        return
    I = torch.from_numpy(load_image(case)).to(dev)[None, None]
    I = (I - I.mean()) / I.std()
    mu = blur(I, 10, 5)
    sd = torch.sqrt(torch.clamp(blur((I - mu) ** 2, 10, 5), min=1e-6))
    In = ((blur(I, 1.0, 0.5) - mu) / sd)[0, 0]
    S = torch.maximum(sheetness(I, 1.0), sheetness(I, 1.5))
    np.savez(out, In=In.cpu().numpy().astype(np.float16), S=S.cpu().numpy().astype(np.float16))
    print(case, "done", float(S.mean()), flush=True)


if __name__ == "__main__":
    for c in (sys.argv[1:] or cases()):
        main(c)
