# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pyvista", "pillow"]
# ///
"""3D pictures of every candidate mask of one volume, all from the same camera, on the video's cream page, for the data clips (clips.py).

usage: uv run cand3d.py [vesicles|placenta ...]
  vesicles : CryoET020, its 8 masks and the label: each vesicle as a small closed surface over a faint slice of the tomogram
  placenta : WL011, its 10 masks and the label, in a 200-voxel corner block: the tissue as one surface
Output: data/_work/video/cand3d/<case>_<name>.png (720 x 540). Pictures only; nothing here feeds the judge.
"""
import glob, os, sys
import numpy as np, tifffile, scipy.ndimage as ndi, pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = f"{REPO}/data/_work/video/cand3d"; os.makedirs(OUT, exist_ok=True)
VES = f"{REPO}/data/cryoet/CryoET_Synaptic_Vesicle"; PLA = f"{REPO}/data/placenta/Hackathon"
TEAL = (40 / 255, 184 / 255, 176 / 255); SIZE = (720, 540)


def surface(vol, sigma, origin=(0, 0, 0), step=1):
    f = ndi.gaussian_filter(np.pad(vol.astype(np.float32), 2), sigma)[::step, ::step, ::step]
    g = pv.ImageData(dimensions=f.shape[::-1], spacing=(step,) * 3, origin=(origin[2] - 2, origin[1] - 2, origin[0] - 2))
    g.point_data["v"] = f.ravel(); m = g.contour([0.5], scalars="v")
    return m.smooth_taubin(n_iter=30, pass_band=0.05).compute_normals(auto_orient_normals=True) if m.n_points else None


def shot(meshes, slab, path, focus, dist, elev, az, colour=TEAL):
    p = pv.Plotter(off_screen=True, window_size=SIZE, lighting="none"); p.set_background("#f7f5ef")  # the video page, shared/video/frame.md
    if slab is not None:
        q, tex = slab; p.add_mesh(q, texture=tex, ambient=0.9, diffuse=0.2, specular=0)
    for m in meshes:
        if m is not None: p.add_mesh(m, color=colour, smooth_shading=True, ambient=0.25, diffuse=0.75, specular=0.25, specular_power=20)
    for pos, i in (((1.5, -1.2, 2.4), 1.0), ((-1.2, -0.4, 1.2), 0.35), ((0.3, 1.8, 0.8), 0.45)):
        p.add_light(pv.Light(position=tuple(focus + dist * np.array(pos)), focal_point=tuple(focus), intensity=i))
    a, e = np.radians(az), np.radians(elev)
    p.camera.position = tuple(focus + dist * np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)]))
    p.camera.focal_point, p.camera.up, p.camera.view_angle = tuple(focus), (0, 0, 1), 26
    p.enable_anti_aliasing("ssaa"); p.screenshot(path); p.close(); print(path)


def vesicles(case="CryoET020"):
    img = tifffile.imread(f"{VES}/image/{case}.tiff").astype(np.float32); gt = tifffile.imread(f"{VES}/sample_groundtruth/{case}_gt.tiff") > 0
    Z, H, W = gt.shape; ys, xs = np.nonzero(gt.any(0)); cy, cx = int(np.median(ys)), int(np.median(xs)); r = 150
    y0, y1, x0, x1 = max(cy - r, 0), min(cy + r, H), max(cx - r, 0), min(cx + r, W)
    z0 = Z // 2; sl = ndi.gaussian_filter(img[z0 - 4:z0 + 5, y0:y1, x0:x1].mean(0), 1.4); lo, hi = np.percentile(sl, [1, 99.8])
    g = 0.55 + 0.4 * np.clip((sl - lo) / (hi - lo), 0, 1)
    rgba = np.stack([g, g, g, np.ones_like(g)], -1)
    pts = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0]], float)
    q = pv.PolyData(pts, faces=[4, 0, 1, 2, 3]); q.active_texture_coordinates = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    slab = (q, pv.Texture(np.ascontiguousarray((rgba[::-1] * 255).astype(np.uint8))))
    focus = np.array([(x0 + x1) / 2, (y0 + y1) / 2, z0 + 6]); files = [("label", f"{VES}/sample_groundtruth/{case}_gt.tiff")] + \
        [(os.path.basename(f)[:-4].split("_pred_")[1], f) for f in sorted(glob.glob(f"{VES}/segmentations/{case}_pred_*.tif"))]
    for name, f in files:
        m = tifffile.imread(f)[:, y0:y1, x0:x1] > 0
        lab, n = ndi.label(m); meshes = []
        for i, s in enumerate(ndi.find_objects(lab)):
            if s is None: continue
            s = tuple(slice(max(a.start - 3, 0), a.stop + 3) for a in s); o = lab[s] == i + 1
            if o.sum() < 40: continue
            filled = ndi.binary_fill_holes(np.stack([ndi.binary_fill_holes(k) for k in o]))
            meshes.append(surface(filled, 1.5, origin=(s[0].start, s[1].start + y0, s[2].start + x0)))
        shot(meshes, slab, f"{OUT}/{case}_{name}.png", focus, 2.2 * (x1 - x0), 38, -70)


def placenta(case="WL011", c=200):
    files = [("label", f"{PLA}/sample_groundtruth/{case}_gt.tif")] + \
        [(os.path.basename(f)[:-4].split("_pred_")[1], f) for f in sorted(glob.glob(f"{PLA}/segmentations/{case}_pred_*.tif"))]
    for name, f in files:
        m = tifffile.imread(f)[-c:, :c, -c:] > 0  # the top corner block
        Z, H, W = tifffile.imread(f).shape
        mesh = surface(np.pad(m, 0), 1.0, origin=(Z - c, 0, W - c), step=1)
        focus = np.array([W - c / 2, c / 2, Z - c / 2])
        shot([mesh], None, f"{OUT}/{case}_{name}.png", focus, 3.0 * c, 28, -55)


if __name__ == "__main__":
    for s in sys.argv[1:] or ["vesicles", "placenta"]:
        {"vesicles": vesicles, "placenta": placenta}[s]()
