# /// script
# dependencies=["numpy","scipy","tifffile","imagecodecs"]
# ///
"""Two questions from the 16 Dec team call, on the 132 lamella dev images, 4 given masks each. Nothing tuned.
1. Is image fit (energy_l1) weak on dark images, or only on 16-bit ones?
2. Does 'image fit picks the first, agreement orders the rest' give a better full order than either alone?
Run from the repo root: uv run workspaces/yoel/given-masks/call_questions.py"""
import csv, json, numpy as np, tifffile
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import spearmanr
D = 'data/fibsem/'; sp = json.load(open('shared/splits/lamella_split.json')); DEV = sorted(sp['dev'])
CL = {i: c for c in sp['clusters'] for i in c['ids']}
rows = {r['image_id']: r for r in csv.DictReader(open(D + 'data.csv'))}; key = {r['image_id']: r for r in csv.DictReader(open(D + 'key.csv'))}
S = json.load(open('workspaces/will/sweep-lamella/scores.json'))

def one(i):
    sl = np.array(list('ABCD'))[np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)]  # same shuffle as the saved scores
    L = [tifffile.imread(D + rows[i]['label_' + s]) for s in sl]; p = [key[i][s] for s in sl].index('proofread')
    img = tifffile.imread(D + rows[i][IMG]).astype(float); lo, hi = np.percentile(img, [1, 99])
    g = np.clip((img - lo) / (hi - lo), 0, 1)
    agree = [np.mean([(L[a] == L[b]).mean() for b in range(4) if b != a]) for a in range(4)]
    return i, p, [(l == L[p]).mean() for l in L], agree, float(np.median(g))

IMG = next(c for c in next(iter(rows.values())) if c in ('image', 'image_path', 'image_file', 'img'))
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: Z = list(ex.map(one, DEV))
    cl = np.array([CL[z[0]]['cluster_id'] for z in Z]); w = np.array([1 / (cl == c).sum() for c in cl])
    hit = np.array([np.argmax(S['energy_l1'][z[0]]) == z[1] for z in Z]); bits = np.array([int(str(CL[z[0]]['bits']).strip('uint')) for z in Z]); br = np.array([z[4] for z in Z])
    say = lambda n, m: print(f'{n:34s} images {m.sum():3d}, sequences {len(set(cl[m])):2d}, hit {hit[m].mean():.0%}, per sequence {np.average(hit[m], weights=w[m]):.0%}, brightness {np.median(br[m]):.2f}')
    print('1. energy_l1 hit rate'); say('all', bits > 0)
    for b in (8, 16): say(f'{b}-bit', bits == b)
    q = np.quantile(br[bits == 8], [1 / 3, 2 / 3])
    for n, m in (('dark', br <= q[0]), ('middle', (br > q[0]) & (br <= q[1])), ('bright', br > q[1])): say(f'8-bit, {n} third', (bits == 8) & m)
    d = np.median(br[bits == 16]); say('8-bit, as dark as the median 16-bit', (bits == 8) & (br <= d))
    print('   brightness against a hit, 8-bit only (Spearman):', round(spearmanr(br[bits == 8], hit[bits == 8])[0], 2))
    R = {}
    for i, p, acc, ag, _ in Z:
        e = np.array(S['energy_l1'][i], float); a = np.array(ag); mix = a.copy(); mix[e.argmax()] = 2
        for n, s in (('image fit', e), ('agreement', a), ('image fit first, then agreement', mix)): R.setdefault(n, []).append((spearmanr(s, acc)[0], np.argmax(s) == p))
    print('2. full order of the 4 masks (Spearman with pixel accuracy; 0 is luck), and corrected mask first')
    v = {n: np.array(x, float) for n, x in R.items()}
    for n, x in v.items(): print(f'{n:34s} order {x[:, 0].mean():.2f}, per sequence {np.average(x[:, 0], weights=w):.2f}; first {x[:, 1].mean():.0%}')
    u = np.unique(cl); rng = np.random.default_rng(0); P = [rng.choice(u, len(u)) for _ in range(2000)]
    for n in ('image fit', 'agreement'):
        g = {c: (v['image fit first, then agreement'][cl == c, 0] - v[n][cl == c, 0]).mean() for c in u}
        b = [np.mean([g[c] for c in s]) for s in P]; print(f'   mixed minus {n}, per sequence: {np.mean(list(g.values())):+.2f} ({np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f})')
