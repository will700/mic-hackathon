# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pyvista", "pillow", "matplotlib"]
# ///
"""Second, better-looking 3D shots for the video (the first drafts are render3d.py).

usage: uv run beauty.py SCENE [--frames N] [--arc DEG] [--size WxH] [--bg dark|page|white]
  vesicles : the labelled vesicles of CryoET020, each its own warm colour, casting shadows on a denoised slice of the tomogram
  placenta : WL011 as an image block with one corner cut away; in the corner, the spaces between the tissue as the label draws them
Output: data/_work/video/beauty_<scene>[_page|_white].png or .mp4 (not in git). --frames > 1 sweeps the camera over --arc degrees.
--bg page: the video's cream page (#f7f5ef, shared/video/frame.md) instead of the tool's near-black stage, with no dark vignette. --bg white: the old white page.
Pictures of the organisers' labels; nothing here feeds the judge.
"""
import os, sys, subprocess
import numpy as np, tifffile, scipy.ndimage as ndi, pyvista as pv, matplotlib
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = f"{REPO}/data/_work/video"; os.makedirs(OUT, exist_ok=True)
VES = f"{REPO}/data/cryoet/CryoET_Synaptic_Vesicle"; PLA = f"{REPO}/data/placenta/Hackathon"
BG = sys.argv[sys.argv.index("--bg") + 1] if "--bg" in sys.argv else "dark"
WHITE = BG in ("white", "page")  # a light page: no dark vignette
BG_BOT = {"white": "#ffffff", "page": "#f7f5ef"}.get(BG, "#0b0b0c")  # a light page, or the tool's near-black stage (shared/app/mask_inbox/web/style.css)
BG_RGB = np.array([int(BG_BOT[i:i + 2], 16) for i in (1, 3, 5)]) / 255
SUFFIX = {"white": "_white", "page": "_page"}.get(BG, "")


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def surface(vol, sigma=1.2, origin=(0, 0, 0)):
    f = ndi.gaussian_filter(np.pad(vol.astype(np.float32), 2), sigma)
    g = pv.ImageData(dimensions=f.shape[::-1], origin=(origin[2] - 2, origin[1] - 2, origin[0] - 2))
    g.point_data["v"] = f.ravel()
    m = g.contour([0.5], scalars="v")
    return m.smooth_taubin(n_iter=40, pass_band=0.05).compute_normals(auto_orient_normals=True) if m.n_points else None


def grey(img, lo, hi, gamma=1.0):
    return np.clip((img - lo) / (hi - lo), 0, 1) ** gamma


def quad(o, u, v, rgba):
    """A textured rectangle: corner o, image columns along u, image rows along v (all in world x, y, z)."""
    o, u, v = map(np.asarray, (o, u, v))
    pts = np.array([o, o + u, o + u + v, o + v], float)
    q = pv.PolyData(pts, faces=[4, 0, 1, 2, 3])
    q.active_texture_coordinates = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    return q, pv.Texture(np.ascontiguousarray((rgba[::-1] * 255).astype(np.uint8)))


def to_rgba(g, alpha=None, tint=(1, 1, 1)):
    a = np.ones_like(g) if alpha is None else alpha
    return np.stack([g * tint[0], g * tint[1], g * tint[2], a], -1)


def plotter(size):
    p = pv.Plotter(off_screen=True, window_size=size, lighting="none")
    p.set_background(BG_BOT)
    return p


def post(p, path, focus_px=None, strength=4.0):
    """Screenshot with a lens look: blur grows with distance from the focus depth, then a vignette and a soft S-curve."""
    rgb = p.screenshot(return_img=True).astype(np.float32) / 255
    d = p.get_image_depth(fill_value=np.nan); d = -d
    H, W = d.shape; cy, cx = focus_px or (H // 2, W // 2)
    win = d[cy - 40:cy + 40, cx - 40:cx + 40]; f = np.nanmedian(win) if np.isfinite(win).any() else np.nanmedian(d)
    rng = np.nanpercentile(d, 95) - np.nanpercentile(d, 5) + 1e-6
    w = np.clip(np.abs(np.nan_to_num(d, nan=f) - f) / (0.8 * rng), 0, 1) ** 1.8
    soft = np.stack([ndi.gaussian_filter(rgb[..., c], strength) for c in range(3)], -1)
    out = rgb * (1 - w[..., None]) + soft * w[..., None]
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((yy - H / 2) / (H / 2), (xx - W / 2) / (W / 2))
    if not WHITE: out *= (1 - 0.32 * np.clip(r - 0.35, 0, None) ** 1.6)[..., None]  # a dark vignette would grey a white page
    out = out + 0.08 * (out - out ** 2) * (2 * out - 1) * -1  # soft S
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(path)


def sweep(p, name, frames, focus, dist, elev, az0, arc, view_angle=22):
    def cam(a):
        a, e = np.radians(a), np.radians(elev)
        p.camera.position = focus + dist * np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
        p.camera.focal_point, p.camera.up, p.camera.view_angle = focus, (0, 0, 1), view_angle
        p.camera.clipping_range = (dist * 0.1, dist * 3)
    if frames == 1:
        cam(az0); post(p, f"{OUT}/beauty_{name}{SUFFIX}.png"); print(f"{OUT}/beauty_{name}{SUFFIX}.png"); return
    d = f"{OUT}/beauty_{name}{SUFFIX}_frames"; os.makedirs(d, exist_ok=True)
    for k in range(frames):
        t = k / (frames - 1); cam(az0 - arc / 2 + arc * (0.5 - 0.5 * np.cos(np.pi * t)))  # ease in and out
        post(p, f"{d}/{k:04d}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{d}/%04d.png", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "14", "-preset", "slow", f"{OUT}/beauty_{name}{SUFFIX}.mp4"], check=True)
    subprocess.run(["rm", "-rf", d]); print(f"{OUT}/beauty_{name}{SUFFIX}.mp4")


def vesicles(frames, size, arc, case="CryoET020"):
    img = tifffile.imread(f"{VES}/image/{case}.tiff").astype(np.float32)
    gt = tifffile.imread(f"{VES}/sample_groundtruth/{case}_gt.tiff") > 0
    Z, H, W = gt.shape
    # the slice: 9 slices averaged, then smoothed, so the membranes read and the speckle goes
    z0 = Z // 2; sl = ndi.gaussian_filter(img[z0 - 4:z0 + 5].mean(0), 1.4)
    lo, hi = np.percentile(sl, [1, 99.8]); g = grey(sl, lo, hi, 0.8)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((yy - H / 2) / (H / 2), (xx - W / 2) / (W / 2))
    a = np.clip((1.25 - r) / 0.35, 0, 1)  # round soft vignette, no hard square edge
    p = plotter(size)
    bg = BG_RGB; v = (0.1 + g * 0.62)[..., None] * np.array([0.9, 0.95, 1.0]) * a[..., None] + bg * (1 - a[..., None])
    q, tex = quad((0, 0, z0), (W, 0, 0), (0, H, 0), np.concatenate([v, np.ones_like(a)[..., None]], -1))
    p.add_mesh(q, texture=tex, ambient=0.85, diffuse=0.3, specular=0)
    # vesicles: each labelled object closed slice by slice (the label is the membrane ring), then one smooth surface each
    lab, n = ndi.label(gt); objs = ndi.find_objects(lab); rng = np.random.default_rng(3)
    cmap = matplotlib.colormaps["YlOrBr"]; count = 0
    for i, s in enumerate(objs):
        if s is None: continue
        s = tuple(slice(max(x.start - 3, 0), x.stop + 3) for x in s); o = lab[s] == i + 1
        if o.sum() < 60: continue
        filled = np.stack([ndi.binary_fill_holes(k) for k in o]); filled = ndi.binary_fill_holes(filled)
        m = surface(filled, 1.7, origin=(s[0].start, s[1].start, s[2].start))
        if m is None: continue
        c = cmap(rng.uniform(0.36, 0.52))[:3]
        p.add_mesh(m, color=c, pbr=True, metallic=0.1, roughness=0.3, smooth_shading=True); count += 1
    print(case, count, "vesicles")
    key = pv.Light(position=(W * 0.2, -H * 0.6, Z * 9), focal_point=(W / 2, H / 2, 0), intensity=1.1)
    fill = pv.Light(position=(W * 1.6, H * 1.2, Z * 3), focal_point=(W / 2, H / 2, 0), intensity=0.35)
    rim = pv.Light(position=(W * 0.3, H * 3.0, Z * 1.2), focal_point=(W / 2, H / 2, z0), intensity=0.9)
    for L in (key, fill, rim): p.add_light(L)
    p.enable_ssao(radius=10, bias=0.4, kernel_size=128, blur=True); p.enable_anti_aliasing("ssaa")
    cx, cy = np.argwhere(gt.any(0)).mean(0)[::-1]  # aim at the cluster, not the slice centre
    sweep(p, "vesicles", frames, np.array([0.6 * cx + 0.4 * W / 2, 0.6 * cy + 0.4 * H / 2, z0 + 8]), 1.55 * W, 30, -70, arc, 24)


def placenta(frames, size, arc, case="WL011"):
    """The whole volume as an image block at full resolution, one corner cut away; in the corner, the spaces between the tissue."""
    img = tifffile.imread(f"{PLA}/image/{case}.tif").astype(np.float32)
    gt = tifffile.imread(f"{PLA}/sample_groundtruth/{case}_gt.tif") > 0
    Z, H, W = gt.shape; z2, y2, x2 = Z // 2, H // 2, W // 2
    lo, hi = np.percentile(img[::4, ::4, ::4], [1.5, 99.5])
    G = lambda a: to_rgba(0.06 + 0.8 * grey(ndi.gaussian_filter(a, 0.8), lo, hi, 1.3), None, (1.0, 0.97, 0.94))
    X, Y, Zv = np.eye(3)
    faces = [  # outer faces, each split so the cut corner (x > W/2, y < H/2, z > Z/2) is left open; all opaque
        quad((0, y2, Z), X * W, Y * (H - y2), G(img[Z - 1, y2:, :])), quad((0, 0, Z), X * x2, Y * y2, G(img[Z - 1, :y2, :x2])),
        quad((0, 0, 0), X * W, Zv * z2, G(img[:z2, 0, :])), quad((0, 0, z2), X * x2, Zv * (Z - z2), G(img[z2:, 0, :x2])),
        quad((W, 0, 0), Y * H, Zv * z2, G(img[:z2, :, W - 1])), quad((W, y2, z2), Y * (H - y2), Zv * (Z - z2), G(img[z2:, y2:, W - 1])),
        # the three inner faces of the cut
        quad((x2, 0, z2), X * (W - x2), Y * y2, G(img[z2, :y2, x2:])),
        quad((x2, 0, z2), Y * y2, Zv * (Z - z2), G(img[z2:, :y2, x2])),
        quad((x2, y2, z2), X * (W - x2), Zv * (Z - z2), G(img[z2:, y2, x2:]))]
    p = plotter(size)
    for q, tex in faces: p.add_mesh(q, texture=tex, ambient=0.6, diffuse=0.45, specular=0)
    sp = ~gt[z2 + 2:, :y2 - 2, x2 + 2:]; sp = ndi.binary_opening(sp, iterations=2)
    lab, k = ndi.label(sp); sizes = ndi.sum(sp, lab, range(1, k + 1)); sp = np.isin(lab, 1 + np.flatnonzero(sizes >= 400))
    print(case, "spaces in the corner %.2f" % sp.mean())
    p.add_mesh(surface(sp, 2.0, origin=(z2 + 2, 0, x2 + 2)), color="#e0503f", pbr=True, metallic=0.0, roughness=0.3, smooth_shading=True)
    for pos, inten in (((W * 2.2, -H * 1.6, Z * 2.6), 1.1), ((-W, -H * 0.5, Z * 1.5), 0.3), ((W * 0.5, H * 2.5, Z * 0.8), 0.5)):
        p.add_light(pv.Light(position=pos, focal_point=(W / 2, H / 2, Z / 2), intensity=inten))
    p.enable_ssao(radius=12, bias=0.5, kernel_size=128, blur=True); p.enable_anti_aliasing("ssaa")
    sweep(p, "placenta", frames, np.array([W * 0.55, H * 0.4, Z * 0.5]), 3.3 * W, 26, -55, arc, 24)


if __name__ == "__main__":
    scene = sys.argv[1]; frames = int(arg("--frames", 1)); arc = float(arg("--arc", 70))
    size = tuple(int(v) for v in arg("--size", "1920x1080").split("x"))
    {"vesicles": vesicles, "placenta": placenta}[scene](frames, size, arc)
