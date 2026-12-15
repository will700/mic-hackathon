"""Synthetic damage applied to a pseudo-truth mask PT (bool, Z,Y,X). Severity 1..4.

Every function is (PT, sev, rng, ctx) -> new bool mask. ctx carries case info (component labels, sheetness map,
union of candidates, typical vesicle radius). z spacing is taken as 2 x xy.
"""
import numpy as np
import scipy.ndimage as ndi

S26 = np.ones((3, 3, 3), bool)
S6 = ndi.generate_binary_structure(3, 1)
X2D = np.zeros((3, 3, 3), bool)
X2D[1] = ndi.generate_binary_structure(2, 1)  # in-plane cross

FRAC = {1: 0.05, 2: 0.10, 3: 0.20, 4: 0.40}


def smooth_region(shape, frac, rng, sigma=4.0):
    """A spatially correlated random region covering ~frac of the volume."""
    f = ndi.gaussian_filter(rng.standard_normal(shape).astype(np.float32), (sigma / 2, sigma, sigma))
    return f > np.quantile(f[::2, ::4, ::4], 1 - frac)


def thin(PT, sev, rng, ctx):
    """Remove the surface layer of the shell in correlated patches (thinning, not whole removal)."""
    p = {1: 0.25, 2: 0.5, 3: 0.75, 4: 1.0}[sev]
    edge = PT & ~ndi.binary_erosion(PT, X2D)  # voxels with an in-plane background neighbour
    region = smooth_region(PT.shape, p, rng) if p < 1 else np.ones_like(PT)
    # remove outer-side edge voxels only: those adjacent to the outside (not lumen)
    lumen = ndi.binary_fill_holes(PT, X2D) & ~PT
    outer = edge & ~ndi.binary_dilation(lumen, X2D)
    rm = outer & region
    # never remove a voxel that would leave no in-plane neighbour behind (keeps the ring, makes it thinner)
    rm &= ndi.binary_dilation(PT & ~rm, X2D)
    return PT & ~rm


def thicken(PT, sev, rng, ctx):
    """Add an in-plane layer around the shell in correlated patches; sev 4 = two full layers."""
    if sev == 4:
        return ndi.binary_dilation(PT, X2D, iterations=2)
    p = {1: 0.25, 2: 0.5, 3: 1.0}[sev]
    ring = ndi.binary_dilation(PT, X2D) & ~PT
    region = smooth_region(PT.shape, p, rng) if p < 1 else np.ones_like(PT)
    return PT | (ring & region)


def speckle(PT, sev, rng, ctx):
    """Salt-and-pepper at the mask boundary (like the real speckled candidates) plus a few lone voxels anywhere."""
    r = {1: 0.05, 2: 0.10, 3: 0.20, 4: 0.40}[sev]
    out_ring = ndi.binary_dilation(PT, S6) & ~PT
    in_edge = PT & ~ndi.binary_erosion(PT, S6)
    M = PT.copy()
    M[out_ring & (rng.random(PT.shape) < r)] = True
    M[in_edge & (rng.random(PT.shape) < r)] = False
    n_lone = int(0.02 * r * PT.sum())
    idx = rng.integers(0, PT.size, n_lone)
    M.ravel()[idx] = True
    return M


def delete_vesicles(PT, sev, rng, ctx):
    lab, n = ctx["lab"], ctx["n"]
    k = max(1, int(round(FRAC[sev] * n)))
    kill = rng.choice(np.arange(1, n + 1), k, replace=False)
    return PT & ~np.isin(lab, kill)


def _ball(r):
    rz = max(1, int(round(r / 2)))
    z, y, x = np.mgrid[-rz:rz + 1, -r:r + 1, -r:r + 1]
    return (2 * z) ** 2 + y ** 2 + x ** 2 <= r * r


def punch_holes(PT, sev, rng, ctx):
    """Remove balls (r=5 px in-plane) centred on the mask: partial shells, like most real subset damage."""
    target = FRAC[sev] * PT.sum()
    coords = np.argwhere(PT)
    seeds = np.zeros_like(PT)
    M = PT.copy()
    ball = _ball(5)
    batch = max(1, int(target / 150))
    while PT.sum() - M.sum() < target:
        c = coords[rng.integers(0, len(coords), batch)]
        seeds[:] = False
        seeds[c[:, 0], c[:, 1], c[:, 2]] = True
        M &= ~ndi.binary_dilation(seeds, ball)
        batch = max(1, batch // 2)
    return M


def _far_points(ctx, k, rng, min_d=15):
    far = ctx["dist_from_cands"] > min_d
    pts = np.argwhere(far[:, ::2, ::2]) * np.array([1, 2, 2])
    if len(pts) == 0:
        pts = np.argwhere(np.ones_like(far[:, ::4, ::4])) * np.array([1, 4, 4])
    return pts[rng.choice(len(pts), min(k, len(pts)), replace=False)]


def false_rings(PT, sev, rng, ctx):
    """Add hollow ellipsoidal shells of typical vesicle size, away from all candidate labels."""
    k = max(1, int(round(FRAC[sev] * ctx["n"])))
    M = PT.copy()
    R = ctx["r_typ"]
    for (z, y, x) in _far_points(ctx, k, rng):
        r = R * rng.uniform(0.8, 1.2)
        rr = int(np.ceil(r)) + 2
        zz, yy, xx = np.mgrid[-rr // 2 - 1:rr // 2 + 2, -rr:rr + 1, -rr:rr + 1]
        d = np.sqrt((2 * zz) ** 2 + yy ** 2 + xx ** 2)
        shell = (d <= r) & (d > r - ctx["t_typ"])
        _paste(M, shell, z, y, x)
    return M


def false_blobs(PT, sev, rng, ctx):
    """Add irregular solid blobs (r 4-9 px) away from all candidate labels."""
    k = max(1, int(round(FRAC[sev] * ctx["n"])))
    M = PT.copy()
    for (z, y, x) in _far_points(ctx, k, rng):
        r = rng.uniform(4, 9)
        rr = int(np.ceil(r)) + 3
        zz, yy, xx = np.mgrid[-rr // 2 - 1:rr // 2 + 2, -rr:rr + 1, -rr:rr + 1]
        d = np.sqrt((2 * zz) ** 2 + yy ** 2 + xx ** 2)
        noise = ndi.gaussian_filter(rng.standard_normal(d.shape), 1.5)
        blob = d + 6 * noise / (noise.std() + 1e-9) <= r
        _paste(M, blob, z, y, x)
    return M


def false_membrane(PT, sev, rng, ctx):
    """Add real dark-sheet detections (Hessian sheetness) that lie away from all candidate labels: false positives
    that DO look like membrane in the image (e.g. other organelles). Added volume = FRAC * |PT|."""
    cand = ctx["false_mem_lab"]
    sizes = ctx["false_mem_sizes"]
    target = FRAC[sev] * PT.sum()
    order = rng.permutation(np.arange(1, len(sizes)))
    take, tot = [], 0
    for i in order:
        take.append(i)
        tot += sizes[i]
        if tot >= target:
            break
    return PT | np.isin(cand, take)


def merge(PT, sev, rng, ctx):
    """Bridge a fraction of vesicles to their nearest neighbour with a 3-px-wide solid bridge."""
    frac = {1: 0.1, 2: 0.2, 3: 0.4, 4: 0.8}[sev]
    lab, n = ctx["lab"], ctx["n"]
    M = PT.copy()
    objs = ndi.find_objects(lab)
    chosen = rng.choice(np.arange(1, n + 1), max(1, int(round(frac * n))), replace=False)
    pad = (12, 30, 30)
    for c in chosen:
        sl0 = objs[c - 1]
        if sl0 is None:
            continue
        sl = tuple(slice(max(0, s.start - p), min(N, s.stop + p)) for s, p, N in zip(sl0, pad, PT.shape))
        L = lab[sl]
        others = (L > 0) & (L != c)
        if not others.any():
            continue
        dist, ind = ndi.distance_transform_edt(~others, sampling=[2, 1, 1], return_indices=True)
        mine = L == c
        dm = np.where(mine, dist, np.inf)
        a = np.unravel_index(np.argmin(dm), dm.shape)
        if dm[a] > 30:
            continue
        b = ind[:, a[0], a[1], a[2]]
        p0, p1 = np.array(a), np.array(b)
        k = int(np.ceil(np.abs(p1 - p0).max())) * 2 + 2
        line = np.round(np.linspace(p0, p1, k)).astype(int)
        seed = np.zeros(L.shape, bool)
        seed[line[:, 0], line[:, 1], line[:, 2]] = True
        # a solid ~5 px wide fused bridge, 3 slices deep
        bridge = ndi.binary_dilation(ndi.binary_dilation(seed, X2D, iterations=2), S6)
        M[sl] |= bridge
    return M


def box_cutout(PT, sev, rng, ctx):
    """Zero out 40x40 px boxes (z depth 1/3 of the stack) centred on the mask until FRAC of it is gone."""
    target = FRAC[sev] * PT.sum()
    coords = np.argwhere(PT)
    M = PT.copy()
    Z = PT.shape[0]
    dz = max(2, Z // 6)
    while PT.sum() - M.sum() < target:
        z, y, x = coords[rng.integers(0, len(coords))]
        M[max(0, z - dz):z + dz, max(0, y - 20):y + 20, max(0, x - 20):x + 20] = False
    return M


def shift(PT, sev, rng, ctx):
    s = {1: 1, 2: 2, 3: 3, 4: 5}[sev]
    a = rng.uniform(0, 2 * np.pi)
    dy, dx = int(round(s * np.sin(a))), int(round(s * np.cos(a)))
    if dy == 0 and dx == 0:
        dx = s
    return np.roll(PT, (dy, dx), axis=(1, 2))


def _paste(M, obj, z, y, x):
    hz, hy, hx = obj.shape[0] // 2, obj.shape[1] // 2, obj.shape[2] // 2
    z0, y0, x0 = z - hz, y - hy, x - hx
    sl_m, sl_o = [], []
    for c0, n, N in ((z0, obj.shape[0], M.shape[0]), (y0, obj.shape[1], M.shape[1]), (x0, obj.shape[2], M.shape[2])):
        a, b = max(0, c0), min(N, c0 + n)
        if b <= a:
            return
        sl_m.append(slice(a, b))
        sl_o.append(slice(a - c0, b - c0))
    M[tuple(sl_m)] |= obj[tuple(sl_o)]


DAMAGES = dict(thin=thin, thicken=thicken, speckle=speckle, delete_vesicles=delete_vesicles,
               punch_holes=punch_holes, false_rings=false_rings, false_blobs=false_blobs,
               false_membrane=false_membrane, merge=merge, box_cutout=box_cutout, shift=shift)


def build_ctx(PT, cands, S):
    lab, n = ndi.label(PT, S26)
    sizes = np.bincount(lab.ravel())
    # typical vesicle radius / thickness from the pseudo-truth's components
    radii = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        if sizes[i] < 100:
            continue
        p = np.argwhere(lab[sl] == i).astype(float)
        p[:, 0] *= 2
        radii.append(np.linalg.norm(p - p.mean(0), axis=1).mean())
    r_typ = float(np.median(radii)) if radii else 12.0
    edt = ndi.distance_transform_edt(PT, sampling=[1e3, 1, 1])
    t_typ = float(max(2.0, 2 * edt[PT].mean()))
    union = np.any(cands, 0)
    dist_from_cands = ndi.distance_transform_edt(~union, sampling=[2, 1, 1])
    # false-membrane pool: top sheetness voxels far (>8 px) from any candidate, components >= 30 voxels
    far = dist_from_cands > 8
    Sf = S.astype(np.float32)
    thr = np.quantile(Sf[far], 0.97) if far.any() else np.inf
    fm = (Sf > thr) & far
    fm_lab, fm_n = ndi.label(fm, S26)
    fm_sizes = np.bincount(fm_lab.ravel())
    small = np.where(fm_sizes < 30)[0]
    fm_lab[np.isin(fm_lab, small)] = 0
    fm_sizes[small] = 0
    return dict(lab=lab, n=n, r_typ=r_typ, t_typ=t_typ, dist_from_cands=dist_from_cands,
                false_mem_lab=fm_lab, false_mem_sizes=fm_sizes)
