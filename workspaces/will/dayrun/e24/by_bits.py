import json, glob, numpy as np, pandas as pd
SP=json.load(open('shared/splits/lamella_split.json')); SEQ={i:c['cluster_id'] for c in SP['clusters'] for i in c['ids']}; BITS={i:int(str(c['bits']).strip('uint')) for c in SP['clusters'] for i in c['ids']}
R=[json.load(open(f)) for f in glob.glob('data/_work/dayrun/e24/*.json')]
def hit(e,p,proof,lim):
    e=np.array(e,float); br=np.array(p)>lim
    if br.all(): br[:]=False
    e[br]=-np.inf; t=e==e.max(); return t[proof]/t.sum()
for b in (8,16):
    rr=[r for r in R if BITS[r['image']]==b]; seq=np.array([SEQ[r['image']] for r in rr])
    for lim,n in ((np.inf,'energy_l1'),(0.001,'one piece then energy_l1')):
        H=np.array([[hit(r['energy'][s],r['piece'],r['proof'],lim) for r in rr] for s in range(20)])
        ps=[pd.Series(h).groupby(seq).mean().mean() for h in H]
        print(f'{b}-bit ({len(rr)} images, {len(set(seq))} seq) {n}: per image {H.mean():.1%}, per sequence {np.mean(ps):.1%}')
