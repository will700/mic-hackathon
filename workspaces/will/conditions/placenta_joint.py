# /// script
# dependencies = ["numpy","scipy","tifffile","imagecodecs"]
# ///
"""Placenta, labelled volumes: is 'dark tissue is missed' just 'tissue near the surface is missed'? Miss rate by
brightness decile inside fixed depth bands, plus mean grey and miss rate by z (is the mid-stack miss a dark band?)."""
import glob; from pathlib import Path; import numpy as np, tifffile; from scipy import ndimage as ndi
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
B=ROOT/"data/placenta/Hackathon"
for case in ("WL011","WL019"):
    I=tifffile.imread(B/f"image/{case}.tif").astype(np.float32); G=tifffile.imread(B/f"sample_groundtruth/{case}_gt.tif").astype(bool)
    C=[tifffile.imread(f).astype(bool) for f in sorted(glob.glob(str(B/f"segmentations/{case}_pred_*.tif")))]
    miss=np.zeros(I.shape,np.int8)
    for c in C: miss+= (G&~c)
    mu=ndi.gaussian_filter(I,2); depth=ndi.distance_transform_edt(G)
    print(case)
    for lo,hi in ((0,3),(3,10),(10,30),(30,1e9)):
        sel=G&(depth>lo)&(depth<=hi); v=mu[sel]; m=miss[sel]/len(C)
        e=np.quantile(v,np.linspace(0,1,6)); b=np.clip(np.searchsorted(e,v,side="right")-1,0,4)
        r=[m[b==k].mean() for k in range(5)]
        print(f"  depth {lo}-{hi}: n={sel.sum()} miss% by grey quintile (dark->bright): "+" ".join(f"{100*x:.1f}" for x in r))
    zb=np.array_split(np.arange(I.shape[0]),10)
    print("  z bins: grey "+" ".join(f"{mu[z][G[z]].mean():.3f}" for z in zb))
    print("  z bins: miss%"+" ".join(f"{100*(miss[z][G[z]].mean()/len(C)):.1f}" for z in zb))
    # in-plane radial: distance from the volume centre axis
    H,W=I.shape[1:]; yy,xx=np.mgrid[:H,:W]; rr=np.hypot(yy-H/2,xx-W/2)/(H/2)
    rb=np.digitize(rr,[.2,.4,.6,.8,1.0])
    print("  radius bins grey "+" ".join(f"{mu[:, rb==k][G[:, rb==k]].mean():.3f}" for k in range(6)))
    print("  radius bins miss%"+" ".join(f"{100*miss[:, rb==k][G[:, rb==k]].mean()/len(C):.1f}" for k in range(6)))
