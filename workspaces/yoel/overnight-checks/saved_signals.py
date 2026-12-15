# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","scipy","tifffile","imagecodecs"]
# ///
"""Checks on the 38 saved lamella signals (dev only): single-mask image fit, pooled ranking across images, nested
search of all 1-3 signal sets. Run from the repo root: uv run workspaces/yoel/overnight-checks/saved_signals.py .
Results: docs/notes/2026-12-15-lamella-signal-sweep.md, "Checks before the overnight run"."""
import json,csv,itertools,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np,tifffile
from scipy import ndimage as ndi
from scipy.stats import spearmanr,rankdata
R=Path(sys.argv[1]);LAM=R/'data/fibsem';sp=json.load(open(R/'shared/splits/lamella_split.json'))
DEV=sorted(sp['dev']);FOLD={i:int(f.split('_')[1]) for f,v in sp['dev_folds'].items() for i in v}
rows={r['image_id']:r for r in csv.DictReader(open(LAM/'data.csv'))};key={r['image_id']:r for r in csv.DictReader(open(LAM/'key.csv'))}
perm=lambda i:np.random.default_rng(int(i[4:])*7919+13).permutation(4)
def feats(a):
    a=a.astype(np.float32);lo,hi=np.percentile(a,[1,99]);a=np.clip((a-lo)/(hi-lo+1e-9),0,1).reshape(512,2,768,2).mean((1,3))
    m=ndi.gaussian_filter(a,3);sd=np.sqrt(np.maximum(ndi.gaussian_filter(a*a,3)-m*m,0))
    F=np.stack([m,ndi.gaussian_filter(a,8),np.log(sd+1e-3)],-1).reshape(-1,3);return (F-F.mean(0))/(F.std(0)+1e-6)
def single(F,g,er=4,band=4):
    rng=np.random.default_rng(0);ll=np.full((len(F),5),-1e9)
    b=(g!=np.roll(g,1,0))|(g!=np.roll(g,1,1));b[0]=b[:,0]=False
    for k in range(5):
        p=np.flatnonzero(ndi.binary_erosion(g==k,iterations=er,border_value=1))
        if len(p)<20:p=np.flatnonzero(g==k)
        if len(p)<20:continue
        Z=F[rng.choice(p,min(4000,len(p)),replace=False)];C=np.cov(Z.T)+1e-3*np.eye(3);d=F-Z.mean(0)
        ll[:,k]=-.5*(np.einsum('ij,jk,ik->i',d,np.linalg.inv(C),d)+np.linalg.slogdet(C)[1])
    lp=ll-np.logaddexp.reduce(ll,axis=1,keepdims=True);v=np.maximum(lp[np.arange(len(F)),g.ravel()],-20)
    nb=ndi.binary_dilation(b,iterations=band).ravel()
    return v[nb].mean(),v.mean(),v.sum()-b.sum()
def one(i):
    r=rows[i];a=tifffile.imread(LAM/r['image']);a=a[...,0] if a.ndim==3 else a
    L=np.stack([tifffile.imread(LAM/r['label_'+s])[::2,::2] for s in 'ABCD'])[perm(i)]
    roles=np.array([key[i][s] for s in 'ABCD'])[perm(i)];p=int(np.flatnonzero(roles=='proofread')[0])
    def iou(x,y):
        return np.mean([((x==k)&(y==k)).sum()/((x==k)|(y==k)).sum() for k in range(5) if ((x==k)|(y==k)).any()])
    lam=lambda x,y:((x==2)&(y==2)).sum()/max(1,((x==2)|(y==2)).sum())
    F=feats(a)
    return i,p,[float((L[c]==L[p]).mean()) for c in range(4)],[float(iou(L[c],L[p])) for c in range(4)],[float(lam(L[c],L[p])) for c in range(4)],np.array([single(F,L[c]) for c in range(4)]),a.dtype.itemsize*8
def z(v):
    v=np.asarray(v,float);s=v.std();return (v-v.mean())/s if s>0 else v*0
if __name__=='__main__':
    with ProcessPoolExecutor() as ex:D={r[0]:r for r in ex.map(one,DEV)}
    P=np.array([D[i][1] for i in DEV]);acc=np.array([D[i][2] for i in DEV]);iou=np.array([D[i][3] for i in DEV]);lam=np.array([D[i][4] for i in DEV]);fold=np.array([FOLD[i] for i in DEV])
    cl=sp.get('clusters') or {};cid={}
    for v in cl:
        for i in v['ids']:cid[i]=v['cluster_id']
    cid=np.array([cid.get(i,i) for i in DEV]);U=np.unique(cid);print('clusters',len(U))
    rng=np.random.default_rng(0)
    def hit(s):return (s+rng.uniform(0,1e-9,s.shape)).argmax(1)==P
    def rep(n,h):print(f'{n:44s} top1 {h.mean():.1%} by-cluster {np.mean([h[cid==c].mean() for c in U]):.1%} folds',[f'{h[fold==f].mean():.0%}' for f in range(5)])
    model=np.ones((132,4),bool);model[np.arange(132),P]=False
    print('model acc quantiles 5/25/50/75/95',np.quantile(acc[model],[.05,.25,.5,.75,.95]).round(4));print('model mIoU',np.quantile(iou[model],[.05,.25,.5,.75,.95]).round(3));print('lamella IoU',np.quantile(lam[model],[.05,.25,.5,.75,.95]).round(3))
    Sc=json.load(open(R/'workspaces/will/sweep-lamella/scores.json'));names=[n for n in Sc if all(Sc[n].get(i) is not None for i in DEV)]
    print('signals',len(names));X=np.array([[Sc[n][i] for n in names] for i in DEV],float).transpose(0,2,1)
    S1=np.array([D[i][5] for i in DEV]);sig={n:X[:,:,k] for k,n in enumerate(names)}
    for j,n in enumerate(['SINGLE band fit','SINGLE all-pixel fit','SINGLE energy']):sig[n]=S1[:,:,j];rep(n,hit(S1[:,:,j]))
    for n in ['fit_intensity3','energy_l1','boundary_smooth']:rep(n,hit(sig[n]))
    print('\npooled across images, MODELS ONLY / all 4 (rho with pixel acc, mIoU); AUROC worst quarter by acc; within-image rho models only')
    def auc(s,y):
        r=rankdata(s);n=y.sum();return (r[y].sum()-n*(n+1)/2)/(n*(len(y)-n))
    out=[]
    for n,s in sig.items():
        a=acc[model];t=s[model];w=np.nanmean([spearmanr(s[q][model[q]],acc[q][model[q]]).statistic for q in range(132)])
        out.append((spearmanr(t,a).statistic,n,spearmanr(s.ravel(),acc.ravel()).statistic,spearmanr(t,iou[model]).statistic,auc(-t,a<np.quantile(a,.25)),w))
    for o in sorted(out,reverse=True):print(f'{o[1]:28s} models {o[0]:+.2f} all4 {o[2]:+.2f} mIoU {o[3]:+.2f} AUROC {o[4]:.2f} within {o[5]:+.2f}')
    # nested subsets
    Z=np.stack([[z(X[q,:,k]) for k in range(len(names))] for q in range(132)]);combos=[c for m in (1,2,3) for c in itertools.combinations(range(len(names)),m)]
    H=np.zeros((len(combos),132),bool);J=rng.uniform(0,1e-9,(132,4))
    for j,c in enumerate(combos):H[j]=(Z[:,list(c)].sum(1)+J).argmax(1)==P
    print('\ncombos',len(combos))
    cw=np.array([1/(cid==c).sum() for c in cid])
    for lab,w in (('select by image',np.ones(132)),('select by cluster',cw)):
        h=np.zeros(132,bool)
        for f in range(5):
            tr=fold!=f;b=((H[:,tr]*w[tr]).sum(1)/w[tr].sum()).argmax();h[~tr]=H[b,~tr];print(f,[names[k] for k in combos[b]],f'train {H[b,tr].mean():.1%} test {H[b,~tr].mean():.1%}')
        rep('NESTED '+lab,h)
    b=H.mean(1).argmax();rep('best-of-all, not nested: '+'+'.join(names[k] for k in combos[b]),H[b])
