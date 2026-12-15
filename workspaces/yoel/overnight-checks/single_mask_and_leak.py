# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","scipy","tifffile","imagecodecs"]
# ///
"""Single-mask image fit at five settings, and agreement / disputed pixels with the proofread label removed (dev only).
Run from the repo root: uv run workspaces/yoel/overnight-checks/single_mask_and_leak.py ."""

from saved_signals import *
from scipy.ndimage import distance_transform_edt as edt
V=[(2,2),(4,4),(8,4),(8,8),(15,8)]
def fitc(F,tr,g):
    rng=np.random.default_rng(0);ll=np.full((len(F),5),-1e9)
    for k in range(5):
        p=np.flatnonzero(tr&(g.ravel()==k))
        if len(p)<20:p=np.flatnonzero(g.ravel()==k)
        if len(p)<20:continue
        Z=F[rng.choice(p,min(4000,len(p)),replace=False)];C=np.cov(Z.T)+1e-3*np.eye(3);d=F-Z.mean(0)
        ll[:,k]=-.5*(np.einsum('ij,jk,ik->i',d,np.linalg.inv(C),d)+np.linalg.slogdet(C)[1])
    return ll-np.logaddexp.reduce(ll,axis=1,keepdims=True)
def one2(i):
    r=rows[i];a=tifffile.imread(LAM/r['image']);a=a[...,0] if a.ndim==3 else a
    L=np.stack([tifffile.imread(LAM/r['label_'+s])[::2,::2] for s in 'ABCD'])
    ro=np.array([key[i][s] for s in 'ABCD']);o=[int(np.flatnonzero(ro==n)[0]) for n in ('proofread','model_1','model_2','model_3')];L=L[o]
    F=feats(a);out=np.zeros((4,len(V),2))
    for c in range(4):
        g=L[c];b=np.zeros(g.shape,bool);b[:,1:]|=g[:,1:]!=g[:,:-1];b[1:]|=g[1:]!=g[:-1];d=edt(~b)
        for v,(e,w) in enumerate(V):
            lp=fitc(F,(d>e).ravel(),g);s=np.maximum(lp[np.arange(len(F)),g.ravel()],-20);m=(d<=w).ravel()
            top=np.partition(lp,-2,axis=1)
            out[c,v]=s[m].mean(),(lp.argmax(1)==g.ravel())[m].mean()
    T=L[0];M=L[1:];dis=~((M[0]==M[1])&(M[1]==M[2]));err=M!=T
    ag=[np.mean([(M[c]==M[k]).mean() for k in range(3) if k!=c]) for c in range(3)]
    dist=[]
    for c in range(3):
        oth=[k for k in range(3) if k!=c];dc=sum((M[c]!=M[k]).astype(int) for k in oth)
        dist.append([(err[c]&(dc==q)).sum() for q in (0,1,2)]+[err[c].sum(),(dc==2).sum(),(dc>0).sum()])
    return out,err.mean((1,2)),ag,dist,dis.mean(),(err.all(0)&~dis).sum()
if __name__=='__main__':
    with ProcessPoolExecutor() as ex:R_=list(ex.map(one2,DEV))
    O=np.array([r[0] for r in R_]);acc=1-np.array([r[1] for r in R_]);ag=np.array([r[2] for r in R_]);D=np.array([r[3] for r in R_],float)
    print('single-mask image fit: (erosion,band): top1 | pooled rho with acc, models only  [logprob ; hard accuracy]')
    for v,x in enumerate(V):
        t=[]
        for m in (0,1):
            s=O[:,:,v,m];t.append(f'{(s.argmax(1)==0).mean():.1%} {spearmanr(s[:,1:].ravel(),acc.ravel()).statistic:+.2f}')
        print(x,' ; '.join(t))
    print('agreement among the 3 models only, proofread removed: pooled rho',round(spearmanr(ag.ravel(),acc.ravel()).statistic,2),'within',round(np.nanmean([spearmanr(ag[q],acc[q]).statistic for q in range(len(ag))]),2),'picks best model',np.mean(ag.argmax(1)==acc.argmax(1)).round(3),'always model_1',np.mean(acc.argmax(1)==0).round(3))
    y=(acc<np.quantile(acc,.25)).ravel();s=-ag.ravel();r=rankdata(s);n=y.sum();print('AUROC worst quarter',round((r[y].sum()-n*(n+1)/2)/(n*(len(y)-n)),2))
    print('share of each model error px where 0 / 1 / 2 of the other two models differ (pooled px)');print((D[:,:,:3].sum(0)/D[:,:,3].sum(0)[:,None]).round(3))
    print('same, median over images: blind share',np.nanmedian(D[:,:,0]/np.maximum(D[:,:,3],1),axis=0).round(3))
    print('disputed among 3 models, mean share of px',np.mean([r[4] for r in R_]).round(4),'errors in flagged px precision',(D[:,:,1:3].sum((0,2))/D[:,:,5].sum(0)).round(3))
