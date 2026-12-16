# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "tifffile", "imagecodecs", "pillow", "scipy", "scikit-image", "mrcfile", "websocket-client"]
# ///
"""Sessions by hand, without a browser: one quiet server on a copy of the sample, and web calls. uv run by_hand.py people/FILE.py"""
import sys, pathlib, time, json, shutil, os, tempfile, urllib.request, urllib.error, subprocess, csv
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import monkey as M, numpy as np, tifffile
w=pathlib.Path(tempfile.mkdtemp(prefix="clever-")).resolve()
t=M.Tool(w,8367,"folder",pathlib.Path(os.environ["BASE"]) if "BASE" in os.environ else None)
def ask(what,body=None,where=""):
    try: return t.ask(what,body,where)
    except urllib.error.HTTPError as e: return {"HTTP":e.code,**json.load(e)}
def st(): return t.state()
def case(id): return next((c for c in st()["cases"] if c["id"]==id),pathlib.Path(os.environ["BASE"]) if "BASE" in os.environ else None)
def wait(n=60):
    for _ in range(n*5):
        s=st()
        if s["open"] and s["run"]["status"] not in("running",): return s["run"]["status"],s["run"]["error"]
        time.sleep(.2)
    return "STILL RUNNING"
def about(c): return {"case":c["id"],"files":c["files"],"judge":c["judge"]}
def accept(id,m=1,**k): c=case(id); return ask("say",{"lines":[{"kind":"decision",**about(c),"outcome":"accept","mask":m,"next_step":"",**k}]})
def reject(id,step="image again"): c=case(id); return ask("say",{"lines":[{"kind":"decision",**about(c),"outcome":"reject","mask":None,"next_step":step}]})
def row(id,p=None):
    f=(p or w/"data/results")/"decisions.csv"
    return next(({k:r[k] for k in("outcome","decided_by","mask","next_step","tool_said","corrected")} for r in csv.DictReader(open(f,encoding="utf-8")) if r["case"].lstrip("'")==id),pathlib.Path(os.environ["BASE"]) if "BASE" in os.environ else None)
def open_(folder=None,results=None,obj="lamella"): return ask("open",{"folder":str(folder or w/"data"),"object":obj,**({"results":str(results)} if results else {})})
def counts(): 
    s=st(); return s["run"]["status"],s["run"]["done"],s["run"]["total"],s["run"]["notes"]
def text():
    x=t.new_text(); x="\n".join(l for l in x.splitlines() if l.strip() and not l.startswith(("The inbox","Leave this","Stopped")))
    if x: print("  SERVER:",x[-900:])
try:
    t.start(); exec(compile(open(sys.argv[1]).read(),sys.argv[1],"exec")); text()
finally:
    if t.p: t.p.kill(); t.p.wait()
    subprocess.run(["chmod","-R","u+rwX",str(w)],capture_output=True); shutil.rmtree(w,ignore_errors=True)
