# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pyvista", "pillow"]
# ///
"""3D renders of the organisers' volumes for the video (part 4, results). Stills and turntable frames.

usage: uv run render3d.py SCENE [--frames N] [--size WxH]
  SCENE: vesicle_hero | vesicle_rank | placenta_hero | placenta_rank
  --frames 1 (default) writes one still; more writes a turntable and joins it with ffmpeg.
Output: data/_work/video/<scene>.png or <scene>.mp4 (git-ignored: pictures of the organisers' data stay on the workstation
until Will says they can go out).

The rank scenes read the true label to colour what is right and wrong. They are pictures of a result, never an input to the judge.
The order comes from workspaces/will/submission-3d/*_ranking_draft.csv (judge v7, top row = best).
"""
import os, sys, glob, subprocess
os.environ.setdefault("VTK_DEFAULT_OPENGL_WINDOW", "vtkEGLRenderWindow")  # render on the GPU without touching the desktop
import numpy as np, tifffile, scipy.ndimage as ndi, pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = f"{REPO}/data/_work/video"; os.makedirs(OUT, exist_ok=True)
VES = f"{REPO}/data/cryoet/CryoET_Synaptic_Vesicle"; PLA = f"{REPO}/data/placenta/Hackathon"
BG = "#0a0c10"; TEAL = "#3fd0c0"; RED = "#ff4d5a"; BLUE = "#4d8dff"; BONE = "#e9e4d8"; GOLD = "#f0b54a"
PALETTE = ["#3fd0c0", "#f2b84b", "#ef6f6c", "#7aa6ff", "#c58bf2", "#8fd16a", "#f58fb8", "#56c6e8"]


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def order(csv, case):
    return [l.strip() for l in open(csv) if l.startswith(case)]


def surf(vol, sigma=1.0, level=0.5, spacing=(1, 1, 1)):
    """Smooth surface of a binary volume (z, y, x). Empty input gives None."""
    if not vol.any(): return None
    f = ndi.gaussian_filter(np.pad(vol.astype(np.float32), 1), sigma)
    g = pv.ImageData(dimensions=f.shape[::-1], spacing=spacing[::-1], origin=(-spacing[2], -spacing[1], -spacing[0]))
    g.point_data["v"] = f.ravel()  # C order of (z, y, x) is x fastest: what VTK wants
    m = g.contour([level], scalars="v")
    return m.smooth_taubin(n_iter=30, pass_band=0.08).compute_normals() if m.n_points else None


def plane(img2d, z, lo, hi, dim=0.75, fade=True):
    """A grey image as a textured plane at height z."""
    g = np.clip((img2d - lo) / (hi - lo), 0, 1); h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w]; r = np.maximum(abs(yy - h / 2) / (h / 2), abs(xx - w / 2) / (w / 2))
    a = np.clip((1 - r) / 0.12, 0, 1) if fade else np.ones_like(g)
    rgba = (np.stack([g * dim] * 3 + [a], -1) * 255).astype(np.uint8)
    p = pv.Plane(center=(w / 2, h / 2, z), direction=(0, 0, 1), i_size=w, j_size=h)
    p.texture_map_to_plane(origin=(0, 0, z), point_u=(w, 0, z), point_v=(0, h, z), inplace=True)
    return p, pv.Texture(rgba[::-1].copy())


def plotter(size, shape=(1, 1)):
    p = pv.Plotter(off_screen=True, window_size=size, shape=shape, border=False, lighting="none")
    for i in range(shape[0] * shape[1]):
        p.subplot(i // shape[1], i % shape[1]); p.set_background(BG)
        for pos, inten in (((1, -1, 1.4), 1.0), ((-1.2, -0.3, 0.6), 0.45), ((0.2, 1, -0.4), 0.3)):
            p.add_light(pv.Light(position=pos, intensity=inten, light_type="camera light"))
        p.enable_ssao(radius=12, bias=0.5, kernel_size=128, blur=True); p.enable_anti_aliasing("ssaa")
    return p


def mesh(p, m, color, **kw):
    if m is not None:
        p.add_mesh(m, color=color, smooth_shading=True, specular=0.35, specular_power=25, ambient=0.18, diffuse=0.85, **kw)


def shoot(p, name, frames, focus, dist, elev=28, az=-60):
    """One still, or a turntable of `frames` frames joined by ffmpeg. All subplots share the camera."""
    n = p.shape[0] * p.shape[1]
    def cam(a):
        a, e = np.radians(a), np.radians(elev)
        pos = focus + dist * np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
        for i in range(n):
            p.subplot(i // p.shape[1], i % p.shape[1])
            p.camera.position, p.camera.focal_point, p.camera.up = pos, focus, (0, 0, 1); p.camera.view_angle = 28
            p.camera.clipping_range = (dist * 0.05, dist * 4)
    if frames == 1:
        cam(az); p.screenshot(f"{OUT}/{name}.png"); print(f"{OUT}/{name}.png"); return
    d = f"{OUT}/{name}_frames"; os.makedirs(d, exist_ok=True)
    for k in range(frames):
        cam(az + 360 * k / frames); p.screenshot(f"{d}/{k:04d}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{d}/%04d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "16", f"{OUT}/{name}.mp4"], check=True)
    print(f"{OUT}/{name}.mp4")


def right_wrong(p, m, gt, sigma):
    """A mask against the label: agreed in bone, extra in red, missing in blue."""
    mesh(p, surf(m & gt, sigma), BONE); mesh(p, surf(m & ~gt, sigma), RED); mesh(p, surf(gt & ~m, sigma), BLUE)


def vesicle(scene, frames, size, case="CryoET020"):
    img = tifffile.imread(f"{VES}/image/{case}.tiff"); gt = tifffile.imread(f"{VES}/sample_groundtruth/{case}_gt.tiff") > 0
    Z, H, W = gt.shape; lo, hi = np.percentile(img, [1, 99]); focus = np.array([W / 2, H / 2, Z * 0.3])
    if scene == "vesicle_check":  # registration: the shells must cross the plane on the dark rings of the slice
        p = plotter(size); mesh(p, surf(gt, 0.8), GOLD, opacity=0.6); pl, tex = plane(img[Z // 2], Z // 2, lo, hi, 1, False)
        p.add_mesh(pl, texture=tex, lighting=False); return shoot(p, scene, 1, np.array([W / 2, H / 2, Z / 2]), 2.2 * W, elev=89.9, az=-90)
    if scene == "vesicle_hero":
        p = plotter(size); mesh(p, surf(gt, 0.8), GOLD)
        pl, tex = plane(img[Z // 2], -2, lo, hi); p.add_mesh(pl, texture=tex, lighting=False)
    else:
        files = order(f"{REPO}/workspaces/will/submission-3d/vesicle_ranking_draft.csv", case)
        p = plotter(size, (1, 2))
        for i, f in enumerate((files[0], files[-1])):
            m = tifffile.imread(f"{VES}/segmentations/{f}") > 0; p.subplot(0, i); right_wrong(p, m, gt, 0.8)
            pl, tex = plane(img[Z // 2], -2, lo, hi); p.add_mesh(pl, texture=tex, lighting=False)
            print(("first", "last")[i], f, "Dice %.3f" % (2 * (m & gt).sum() / (m.sum() + gt.sum())))
    shoot(p, scene, frames, focus, (2.3 if scene == "vesicle_hero" else 3.1) * W, elev=38)


def placenta(scene, frames, size, case="WL011", step=2):
    img = tifffile.imread(f"{PLA}/image/{case}.tif")[::step, ::step, ::step]
    gt = tifffile.imread(f"{PLA}/sample_groundtruth/{case}_gt.tif")[::step, ::step, ::step] > 0
    Z, H, W = gt.shape; focus = np.array([W / 2, H / 2, Z / 2])
    if scene == "placenta_hero":
        p = plotter(size); mesh(p, surf(~gt, 1.0), "#d9534f"); lo, hi = np.percentile(img, [1, 99])
        pl, tex = plane(img[0], -3, lo, hi, 0.7, False); p.add_mesh(pl, texture=tex, lighting=False)
        p.add_mesh(pv.Box(bounds=(0, W, 0, H, 0, Z)).extract_feature_edges(), color="#5b6270", line_width=1.5, lighting=False)
    else:
        files = order(f"{REPO}/workspaces/will/submission-3d/placenta_ranking_draft.csv", case)
        p = plotter(size, (1, 2))
        for i, f in enumerate((files[0], files[-1])):
            m = tifffile.imread(f"{PLA}/segmentations/{f}")[::step, ::step, ::step] > 0
            p.subplot(0, i); mesh(p, surf(~m & ~gt, 1.0), BONE); mesh(p, surf(~m & gt, 1.0), BLUE); mesh(p, surf(m & ~gt, 1.0), RED); print(("first", "last")[i], f, "Dice %.3f" % (2 * (m & gt).sum() / (m.sum() + gt.sum())))
    shoot(p, scene, frames, focus, (3.3 if scene == "placenta_hero" else 4.2) * W)


if __name__ == "__main__":
    scene = sys.argv[1]; frames = int(arg("--frames", 1)); size = tuple(int(v) for v in arg("--size", "1920x1080").split("x"))
    (vesicle if scene.startswith("vesicle") else placenta)(scene, frames, size)
