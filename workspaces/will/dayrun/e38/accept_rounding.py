import json, numpy as np, pandas as pd, csv
PL=json.load(open('workspaces/will/overnight/judge/params_lamella.json'))
SPLIT=json.load(open('shared/splits/lamella_split.json')); CL={i:c['cluster_id'] for c in SPLIT['clusters'] for i in c['ids']}
key={r['image_id']:r for r in csv.DictReader(open('data/fibsem/key.csv'))}; rows=[]
for i in sorted(SPLIT['dev']):
    z=np.load(f'data/_work/sweep_lamella/{i}.npz'); L=z['L']; roles=np.array([key[i][s] for s in 'ABCD'])[np.random.default_rng(int(i[4:])*7919+13).permutation(4)]
    p=int(np.flatnonzero(roles=='proofread')[0]); g=[k for k in range(4) if k!=p]
    for k in g: rows.append(dict(seq=CL[i],agree=np.mean([(L[:,k]==L[:,o]).mean() for o in g if o!=k]),acc=(L[:,k]==L[:,p]).mean()))
d=pd.DataFrame(rows); cut=d.acc.quantile(.25); d['bad']=d.acc<cut; d['q']=np.interp(d.agree,PL['iso_x'],PL['iso_y'])
for m,t in PL['accept_from'].items():
    now=d.q>=t; full=d.q>=t-5e-5
    print(m,t,'accepted now',now.sum(),'bad',round(d.bad[now].mean(),3),'| at full precision',full.sum(),'bad',round(d.bad[full].mean(),3),'| step added',(full&~now).sum(),'bad there',round(d.bad[full&~now].mean(),3) if (full&~now).any() else '-')
