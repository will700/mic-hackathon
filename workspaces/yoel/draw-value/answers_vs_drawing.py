# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","pillow","scipy","scikit-image"]
# ///
# How many wrong pixels would be fixed if an expert answered every marked place correctly, with no drawing?
import sys, json; sys.path.insert(0, 'workspaces/yoel/mockup')
import numpy as np, make_results as m
from PIL import Image
from scipy import ndimage as ndi
ix=json.loads((m.WEB/"fibsem/index.json").read_text()); sp=json.loads((m.ROOT/"shared/splits/lamella_split.json").read_text())
dev=set(sp["dev"]); cl={i:c["cluster_id"] for c in sp["clusters"] for i in c["ids"]}
R=[]
for c in ix["cases"]:
    if c["id"] not in dev: continue
    lab=np.round(np.asarray(Image.open(m.WEB/"fibsem"/c["labels"])).astype(float)/ix["label_scale"]).astype(np.uint8).reshape(4,512,768)
    sl="ABCD"; T=lab[[i for i,s in enumerate(sl) if c["slots"][s]["who"]=="proofread"][0]]
    M=lab[[i for i,s in enumerate(sl) if c["slots"][s]["who"]!="proofread"]]
    sus=m.suspects(M[:,None]); allwrong=((M!=T).all(0)).sum()
    for k in range(3):
        wrong=M[k]!=T; out={}
        for name,limit,small in (("app",6,60),("all",10**6,1)):
            L,n=ndi.label(sus[k][0][0],np.ones((3,3))); fixed=M[k].copy(); asked=0
            size=np.bincount(L.ravel())[1:] if n else []
            for j in np.argsort(-np.asarray(size))[:limit]:
                if size[j]<small: break
                g=L==j+1; fixed[g]=np.bincount(T[g]).argmax(); asked+=1
            out[name]=(int((fixed!=T).sum()),asked)
        # missed errors big enough for a person to see: wrong blobs of 60 px or more left after answering
        left=ndi.binary_opening(np.where(True,fixed!=T,0),np.ones((3,3))); L2,n2=ndi.label(left,np.ones((3,3)))
        big=[s for s in np.bincount(L2.ravel())[1:] if s>=60]
        R.append((cl[c["id"]],int(wrong.sum()),*out["app"],*out["all"],len(big),int(sum(big)),int(allwrong)))
A=np.array([r[1:] for r in R],float); C=np.array([r[0] for r in R])
def by(f): return float(np.mean([f(A[C==x]) for x in np.unique(C)]))
print("masks",len(A),"sequences",len(np.unique(C)))
print("wrong px per mask, median",np.median(A[:,0]),"mean",A[:,0].mean().round())
print("fixed by answering the places the app shows: pooled %.0f%%, per sequence %.0f%%"%(100*(1-A[:,1].sum()/A[:,0].sum()),100*by(lambda a:1-a[:,1].sum()/max(1,a[:,0].sum()))),"questions mean",A[:,2].mean().round(1))
print("fixed by answering every place, however small: pooled %.0f%%"%(100*(1-A[:,3].sum()/A[:,0].sum())),"questions",A[:,4].mean().round(1))
print("masks with a visible error left (60+ px): %.0f%%, per sequence %.0f%%"%(100*(A[:,5]>0).mean(),100*by(lambda a:(a[:,5]>0).mean())),"share of all wrong px in them: %.0f%%"%(100*A[:,6].sum()/A[:,0].sum()))
print("made worse:",int((A[:,1]>A[:,0]).sum()))
