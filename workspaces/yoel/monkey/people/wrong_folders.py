p=w/"odd"; p.mkdir()
def jpg(d,n):
    d.mkdir(parents=True)
    for i in range(n): (d/f"IMG_{i:04}.JPG").write_bytes(b"\xff\xd8\xff\xe0 holiday")
jpg(p/"photos",3000); jpg(p/"photos_in/images",3000); (p/"photos_in/masks").mkdir()
(p/"empty").mkdir(); (p/"half/images").mkdir(parents=True); (p/"half/masks").mkdir()
shutil.copytree(w/"data",p/"flatmasks",ignore=shutil.ignore_patterns("results"))
for f in list((p/"flatmasks/masks/model_1").iterdir()): shutil.move(f,p/"flatmasks/masks"/f.name)
for d in("model_1","model_2","model_3"): shutil.rmtree(p/"flatmasks/masks"/d)
shutil.copytree(w/"data",p/"locked",ignore=shutil.ignore_patterns("results")); os.chmod(p/"locked/images",0)
shutil.copytree(w/"data",p/"locked_all",ignore=shutil.ignore_patterns("results")); os.chmod(p/"locked_all",0)
shutil.copytree(w/"data",p/"readonly",ignore=shutil.ignore_patterns("results")); os.chmod(p/"readonly",0o555)
(p/"colour/images").mkdir(parents=True); (p/"colour/masks/m").mkdir(parents=True)
for i in range(4): tifffile.imwrite(p/f"colour/images/holiday {i}.tif",np.random.default_rng(i).integers(0,255,(60,80,3),np.uint8)); tifffile.imwrite(p/f"colour/masks/m/holiday {i}.tif",np.ones((60,80),np.uint8))
(p/"loop").symlink_to(p/"loop"); (p/"IMAGES_UP/Images").mkdir(parents=True)
for name in ("photos","photos_in","empty","half","flatmasks","locked","locked_all","readonly","colour","loop","nowhere","../data/masks","../data/images","../data/results","../data/masks/model_1","../data/images/img_0004.tif",".."):
    b=time.time(); r=ask("look",{"folder":str(p/name)}); print(f"{name:24}{time.time()-b:5.1f}s",json.dumps(r,ensure_ascii=False).replace(str(w),"~")[:420])
for bad in ("","   ","a/b","~","\0x","file:///tmp","x"*5000): print(repr(bad[:12]),json.dumps(ask("look",{"folder":bad}))[:200]) if bad!="~" else None
for name in("half","flatmasks","readonly","colour","locked"):
    r=open_(p/name); print("OPEN",name,str(r)[:260].replace(str(w),"~")); 
    if r.get("ok"): print("   ",wait(),str(counts())[:330].replace(str(w),"~"),[ (c["id"],c.get("why")) for c in st()["cases"] if c["status"]=="failed"][:2])
print("readonly, results elsewhere",open_(p/"readonly",p/"res1"))
print("results = images folder",str(open_(None,w/"data/images")).replace(str(w),"~"))
print("after that",str(open_()).replace(str(w),"~"),wait(),counts()[:3])
print("results = a file",str(open_(None,w/"data/images/img_0004.tif")).replace(str(w),"~"), "still open:",counts())
