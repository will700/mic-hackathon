sh=lambda r:str(r).replace(str(w),"~")[:400]
img=w/"small.dmg"; mnt=w/"usb"; mnt.mkdir()
subprocess.run(["hdiutil","create","-size","20m","-fs","HFS+","-volname","MONKEY",str(img)],check=True,capture_output=True)
subprocess.run(["hdiutil","attach","-nobrowse","-mountpoint",str(mnt),str(img)],check=True,capture_output=True)
try:
    r=mnt/"res"; print(open_(None,r),wait(),shutil.disk_usage(mnt).free//1024,"KB free")
    print(accept("img_0022"))
    def fill():
        fd=os.open(mnt/"fill",os.O_WRONLY|os.O_CREAT|os.O_APPEND)
        for n in(1<<20,1<<12,1<<9,1):
            try:
                while os.write(fd,b"0"*n)==n: pass
            except OSError: pass
        try: os.close(fd)
        except OSError: pass
    fill(); size=lambda:(r/"answers.jsonl").stat().st_size
    for id in ("img_0054","img_0067"):
        a=size(); x=accept(id); b=size(); y=reject(id); c_=size(); print(id,"accept ->",sh(x)[:90],"file grew",b-a,"| then Retake ->",sh(y)[:60],"file grew",c_-b,"| page:",case(id)["said"],"| csv:",row(id,r)["decided_by"])
    (mnt/"fill").unlink(); print(ask("say",{"lines":[{"kind":"mode","mode":"balanced"}]}))
    for id in ("img_0054","img_0067"): print("room again:",id,row(id,r)["outcome"],"by",row(id,r)["decided_by"], "its last click was Retake, and both were refused")
finally: subprocess.run(["hdiutil","detach","-force",str(mnt)],capture_output=True)
