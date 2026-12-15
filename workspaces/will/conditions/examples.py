"""Pictures of the strongest condition effects: image, proofread, model, error (red) for the top images."""
# /// script
# dependencies = ["numpy","scipy","tifffile","imagecodecs","matplotlib"]
# ///
import json,csv,sys; from pathlib import Path; import numpy as np, tifffile
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
LAM=ROOT/"data/fibsem"; R=json.load(open(ROOT/"data/_work/conditions/lamella.json"))
ROWS={r["image_id"]:r for r in csv.DictReader(open(LAM/"data.csv"))}; KEY={r["image_id"]:r for r in csv.DictReader(open(LAM/"key.csv"))}
CASES=[("lamella","model_1","contrast",9),("background","model_2","bright",9),("background","model_3","bright",0),("Pt","model_1","curtain",9)]
cmap=np.array([[0,0,0],[255,150,0],[0,170,0],[220,0,0],[230,230,0]])/255
out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
for mat,m,f,b in CASES:
    top=sorted(R,key=lambda r:-(r["mat"].get(mat,{}).get(m,{}).get(f,{}).get("ei",[0]*10)[b]))[:3]
    fig,ax=plt.subplots(3,3,figsize=(12,9))
    for k,r in enumerate(top):
        i=r["id"]; slot={v:s for s,v in KEY[i].items() if s in "ABCD"}
        img=tifffile.imread(LAM/ROWS[i]["image"]).astype(float); img=img[...,0] if img.ndim==3 else img
        lo,hi=np.percentile(img,[1,99]); img=np.clip((img-lo)/(hi-lo),0,1)
        P=tifffile.imread(LAM/ROWS[i][f"label_{slot['proofread']}"]); M=tifffile.imread(LAM/ROWS[i][f"label_{slot[m]}"])
        ax[k,0].imshow(img,cmap="gray"); ax[k,0].set_title(f"{i} image")
        ax[k,1].imshow(0.6*np.dstack([img]*3)+0.4*cmap[P]); ax[k,1].set_title("proofread")
        e=np.dstack([img]*3)*0.7; e[M!=P]=[1,0,0]
        ax[k,2].imshow(e); ax[k,2].set_title(f"{m} errors (red) {100*(M!=P).mean():.1f}%")
        for a in ax[k]: a.axis("off")
    fig.suptitle(f"{mat} interior errors, {m}, {f} decile {b+1}"); fig.tight_layout()
    fig.savefig(out/f"{mat}_{m}_{f}{b+1}.png",dpi=70); plt.close(fig)
print("ok")
