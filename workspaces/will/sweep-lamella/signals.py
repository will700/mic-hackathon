"""Label-free signals for the lamella sweep. Each takes d = harness.load(id) and returns 4 scores (higher = better).
None of them reads the key. Families: agreement, image fit, edges, tidiness, layout, energy."""
import numpy as np
from scipy import ndimage as ndi
H, W, K = 512, 768, 5


def _dis(L):
    return ~(L == L[:, :1]).all(1)


# ---------------- agreement ----------------
def agree_pixels(d):
    L = d["L"]; return [np.mean([(L[:, a] == L[:, b]).mean() for b in range(4) if b != a]) for a in range(4)]

def agree_iou(d):
    L = d["L"]
    def miou(a, b):
        v = [((a == k) & (b == k)).sum() / max(1, ((a == k) | (b == k)).sum()) for k in range(K) if (a == k).any() or (b == k).any()]
        return np.mean(v)
    return [np.mean([miou(L[:, a], L[:, b]) for b in range(4) if b != a]) for a in range(4)]

def plurality_support(d):
    L = d["L"][_dis(d["L"])]
    if not len(L): return [0] * 4
    votes = np.stack([(L == k).sum(1) for k in range(K)], 1)
    return [votes[np.arange(len(L)), L[:, a]].mean() for a in range(4)]

def disagree_most(d):
    return [-s for s in agree_pixels(d)]


# ---------------- image fit: class models fitted on this image's agreement pixels ----------------
def _gauss_fit(F, L, agree, per=4000, rng=np.random.default_rng(0), reg=1e-3):
    models = {}
    for k in range(K):
        p = np.flatnonzero(agree & (L[:, 0] == k))
        if len(p) < 20: continue
        Z = F[rng.choice(p, min(per, len(p)), replace=False)]
        mu = Z.mean(0); C = np.atleast_2d(np.cov(Z.T)) + reg * np.eye(F.shape[1])
        models[k] = (mu, np.linalg.inv(C), np.linalg.slogdet(C)[1])
    return models

def _gauss_lp(models, F):
    ll = np.full((len(F), K), -1e9)
    for k, (mu, Ci, ld) in models.items():
        dd = F - mu; ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", dd, Ci, dd) + ld)
    return ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)

def _fit_score(F, L):
    dis = _dis(L); agree = ~dis
    m = _gauss_fit(F, L, agree)
    if not dis.any(): return [0] * 4
    lp = _gauss_lp(m, F[dis]); Ld = L[dis]
    return [lp[np.arange(len(Ld)), Ld[:, a]].mean() for a in range(4)]

def fit_intensity3(d):            # reference: the texture-note winner
    return _fit_score(d["X"][:, 16:19], d["L"])

def fit_mean_s3(d):
    return _fit_score(d["X"][:, 16:17], d["L"])

def fit_raw_pixel(d):
    return _fit_score(d["img"].reshape(-1, 1), d["L"])

def _multiscale(img):
    f = [img]
    for s in (1, 2, 4, 8):
        m = ndi.gaussian_filter(img, s); f.append(m)
        f.append(np.log(np.sqrt(np.maximum(ndi.gaussian_filter(img * img, s) - m * m, 0)) + 1e-3))
    f.append(np.log(ndi.gaussian_gradient_magnitude(img, 1.5) + 1e-3))
    F = np.stack(f, -1).reshape(-1, len(f)); return (F - F.mean(0)) / (F.std(0) + 1e-6)

def fit_multiscale_gauss(d):
    return _fit_score(_multiscale(d["img"]), d["L"])

def _clf_score(F, L, make, per=3000, seed=0):
    rng = np.random.default_rng(seed); dis = _dis(L); agree = ~dis
    if not dis.any(): return [0] * 4
    idx = np.concatenate([rng.choice(p, min(per, len(p)), replace=False) for k in range(K)
                          for p in [np.flatnonzero(agree & (L[:, 0] == k))] if len(p) >= 5])
    clf = make().fit(F[idx], L[idx, 0])
    P = np.full((dis.sum(), K), 1e-6); P[:, clf.classes_] = np.clip(clf.predict_proba(F[dis]), 1e-6, 1)
    lp = np.log(P); Ld = L[dis]
    return [lp[np.arange(len(Ld)), Ld[:, a]].mean() for a in range(4)]

def fit_rf_multiscale(d):
    from sklearn.ensemble import RandomForestClassifier
    return _clf_score(_multiscale(d["img"]), d["L"], lambda: RandomForestClassifier(100, min_samples_leaf=5, n_jobs=1, random_state=0))

def fit_rf_all(d):
    from sklearn.ensemble import RandomForestClassifier
    F = np.concatenate([_multiscale(d["img"]), d["X"]], 1)
    return _clf_score(F, d["L"], lambda: RandomForestClassifier(100, min_samples_leaf=5, n_jobs=1, random_state=0))

def fit_logreg_multiscale(d):
    from sklearn.linear_model import LogisticRegression
    return _clf_score(_multiscale(d["img"]), d["L"], lambda: LogisticRegression(max_iter=500))

def fit_knn_intensity(d):
    from sklearn.neighbors import KNeighborsClassifier
    return _clf_score(d["X"][:, 16:19], d["L"], lambda: KNeighborsClassifier(25), per=1500)

def even_grey(d):                 # Yoel's "grey level most even inside each class": low within-class variance
    img = d["img"].ravel(); L = d["L"]
    return [-sum(img[L[:, a] == k].var() * (L[:, a] == k).sum() for k in range(K) if (L[:, a] == k).any()) for a in range(4)]

def otsu_like(d):                 # between-class separation of mean grey, weighted by area
    img = d["img"].ravel(); L = d["L"]; mu = img.mean()
    return [sum((L[:, a] == k).sum() * (img[L[:, a] == k].mean() - mu) ** 2 for k in range(K) if (L[:, a] == k).any()) for a in range(4)]


# ---------------- edges ----------------
def _boundary(lab):
    return (lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1))

def edge_on_boundary(d):          # mean gradient magnitude on the candidate's class boundaries
    g = ndi.gaussian_gradient_magnitude(d["img"], 1.0)
    return [g[_boundary(d["L"][:, a].reshape(H, W))].mean() for a in range(4)]

def edge_on_disputed_boundary(d):
    g = ndi.gaussian_gradient_magnitude(d["img"], 1.0); dis = ndi.binary_dilation(_dis(d["L"]).reshape(H, W), iterations=2)
    out = []
    for a in range(4):
        b = _boundary(d["L"][:, a].reshape(H, W)) & dis
        out.append(g[b].mean() if b.any() else g.mean())
    return out


# ---------------- tidiness ----------------
def _comps(lab, k):
    return ndi.label(lab == k)

def neg_specks(d):
    out = []
    for a in range(4):
        lab = d["L"][:, a].reshape(H, W); n = 0
        for k in range(1, K):
            c, m = _comps(lab, k)
            if m: n += (np.bincount(c.ravel())[1:] < 16).sum()
        out.append(-n)
    return out

def neg_components(d):
    return [-sum(_comps(d["L"][:, a].reshape(H, W), k)[1] for k in range(K)) for a in range(4)]

def neg_lamella_pieces(d):
    return [-_comps(d["L"][:, a].reshape(H, W), 2)[1] for a in range(4)]

def neg_perimeter(d):
    return [-_boundary(d["L"][:, a].reshape(H, W)).sum() for a in range(4)]

def neg_vacuum_area(d):           # Yoel's "least vacuum" (chosen after seeing the key there; here as a check)
    return [-(d["L"][:, a] == 4).sum() for a in range(4)]

def boundary_smooth(d):           # straighter boundaries: fewer direction changes per boundary pixel
    out = []
    for a in range(4):
        lab = d["L"][:, a].reshape(H, W).astype(float); b = _boundary(lab.astype(int))
        lap = np.abs(ndi.laplace(ndi.gaussian_filter((lab == 2).astype(float), 1.5)))
        out.append(-lap[b].mean() if b.any() else 0)
    return out


# ---------------- layout: class-transition model pooled over the OTHER folds' candidates (no key) ----------------
_TRANS = {}
def set_transition_model(T):
    _TRANS.update(T)

def transitions(lab):
    v = np.stack([lab[:-1].ravel(), lab[1:].ravel()], 1); h = np.stack([lab[:, :-1].ravel(), lab[:, 1:].ravel()], 1)
    return v[v[:, 0] != v[:, 1]], h[h[:, 0] != h[:, 1]]

def layout_loglik(d):
    T = _TRANS[d["fold"]]; out = []
    for a in range(4):
        v, h = transitions(d["L"][:, a].reshape(H, W))
        out.append((T["v"][v[:, 0], v[:, 1]].sum() + T["h"][h[:, 0], h[:, 1]].sum()) / 1000)
    return out

def layout_rare(d):               # count of transitions that are rare (<1%) in the pooled model
    T = _TRANS[d["fold"]]; out = []
    for a in range(4):
        v, h = transitions(d["L"][:, a].reshape(H, W))
        out.append(-((T["v"][v[:, 0], v[:, 1]] < np.log(0.01)).sum() + (T["h"][h[:, 0], h[:, 1]] < np.log(0.01)).sum()))
    return out


# ---------------- energy: unary fit + boundary length ----------------
def _energy(d, lam):
    F = d["X"][:, 16:19]; L = d["L"]; m = _gauss_fit(F, L, ~_dis(L)); lp = _gauss_lp(m, F)
    return [lp[np.arange(len(L)), L[:, a]].sum() - lam * _boundary(L[:, a].reshape(H, W)).sum() for a in range(4)]

def energy_l1(d): return _energy(d, 1.0)
def energy_l5(d): return _energy(d, 5.0)
def energy_l20(d): return _energy(d, 20.0)
def energy_l2(d): return _energy(d, 2.0)
def energy_l10(d): return _energy(d, 10.0)

SIGNALS = {k: v for k, v in globals().items() if callable(v) and not k.startswith("_") and k not in ("set_transition_model", "transitions")}
FAMILY = {k: ("agreement" if k.startswith(("agree", "plural", "disagree")) else "image fit" if k.startswith(("fit", "even", "otsu"))
              else "edges" if k.startswith("edge") else "layout" if k.startswith("layout") else "energy" if k.startswith("energy")
              else "tidiness") for k in SIGNALS}


# ---------------- image fit learned near the disputes (round 3) ----------------
def _band_score(F, L, radius):
    dis = _dis(L)
    if not dis.any(): return [0] * 4
    near = ndi.binary_dilation(dis.reshape(H, W), iterations=radius).ravel() & ~dis
    m = _gauss_fit(F, L, near)
    if len(m) < 2: m = _gauss_fit(F, L, ~dis)
    lp = _gauss_lp(m, F[dis]); Ld = L[dis]
    return [lp[np.arange(len(Ld)), Ld[:, a]].mean() for a in range(4)]

def fit_band10(d): return _band_score(d["X"][:, 16:19], d["L"], 10)
def fit_band30(d): return _band_score(d["X"][:, 16:19], d["L"], 30)

def fit_local_patches(d):         # one model per disputed patch, fitted in a 48 px box around it
    F = d["X"][:, 16:19]; L = d["L"]; dis = _dis(L).reshape(H, W)
    lab, n = ndi.label(ndi.binary_dilation(dis, iterations=3))
    tot = np.zeros(4); cnt = 0
    for sl in ndi.find_objects(lab):
        y0, y1 = max(0, sl[0].start - 48), min(H, sl[0].stop + 48); x0, x1 = max(0, sl[1].start - 48), min(W, sl[1].stop + 48)
        box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True; box = box.ravel()
        dloc = dis.ravel() & box
        if not dloc.any(): continue
        m = _gauss_fit(F, L, box & ~dis.ravel(), per=1500)
        if len(m) < 2: continue
        lp = _gauss_lp(m, F[dloc]); Ld = L[dloc]
        tot += [lp[np.arange(len(Ld)), Ld[:, a]].sum() for a in range(4)]; cnt += dloc.sum()
    return (tot / max(cnt, 1)).tolist()

SIGNALS.update(fit_band10=fit_band10, fit_band30=fit_band30, fit_local_patches=fit_local_patches)
FAMILY.update(fit_band10="image fit", fit_band30="image fit", fit_local_patches="image fit")
