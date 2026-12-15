# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","tifffile","imagecodecs"]
# ///
"""Do the 3D candidates share mistakes, as real models do? For each candidate's wrong voxels: the share of the OTHER candidates wrong at the
same place, against what independent mistakes would give. Run from the repo root: uv run workspaces/yoel/overnight-checks/shared_errors.py"""
import glob, numpy as np, tifffile, csv, json
def rep(n, E):
    k=len(E); e=np.stack([x.ravel() for x in E]); r=e.mean(1); s=e.sum(0)
    maj=(s>k/2).mean(); one=np.mean([((s-1)[e[i]]/(k-1)).mean() for i in range(k)])
    band=s>0; ind=np.mean([e[j][band].mean() for j in range(k)])
    print(f"{n:10s} candidates {k:2d}  mean error {r.mean():.4f}  majority vote error {maj:.4f}  = {maj/r.mean():.0%} of a typical mask's error;  best single {r.min():.4f}; others also wrong where one is wrong {one:.0%}")
    return maj/r.mean()
for c in ("008","020","024","030","042"):
    G=tifffile.imread(glob.glob(f"data/cryoet/*/sample_groundtruth/CryoET{c}_gt.tif*")[0])>0
    rep("ves "+c,[(tifffile.imread(f)>0)!=G for f in sorted(glob.glob(f"data/cryoet/*/segmentations/CryoET{c}_pred_*"))])
for c in ("WL011","WL019"):
    G=tifffile.imread(glob.glob(f"data/placenta/*/sample_groundtruth/{c}_gt.tif*")[0])[::2,::2,::2]>0
    rep("pla "+c,[(tifffile.imread(f)[::2,::2,::2]>0)!=G for f in sorted(glob.glob(f"data/placenta/*/segmentations/{c}_pred_*"))])
dev=set(json.load(open("shared/splits/lamella_split.json"))["dev"]); key={r["image_id"]:r for r in csv.DictReader(open("data/fibsem/key.csv"))}
tot=[0,0,0]; one=[]
for r in csv.DictReader(open("data/fibsem/data.csv")):
    i=r["image_id"]
    if i not in dev: continue
    L={key[i][s]:tifffile.imread("data/fibsem/"+r["label_"+s])[::2,::2] for s in "ABCD"}; P=L["proofread"]; M=[L[f"model_{q}"] for q in (1,2,3)]
    v=np.where(M[1]==M[2],M[1],M[0]); tot[0]+=np.mean([(m!=P).mean() for m in M]); tot[1]+=(v!=P).mean(); tot[2]+=min((m!=P).mean() for m in M)
print(f"lamella, 3 models, {len(dev)} images: mean error {tot[0]/len(dev):.4f}  majority vote error {tot[1]/len(dev):.4f} = {tot[1]/tot[0]:.0%} of a typical mask's error; best single {tot[2]/len(dev):.4f}")
