# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""The opening: the four of us say our names, each in their own card (Will, 17 Dec).

usage, from the top folder of the repo: uv run shared/video/scenes/names.py WORK OUT [GIORGIA=file FRED=file WILL=file YOEL=file]
  WORK  the working files of the scenes (README.md here)      OUT  a folder for the result, OUT/s1a-names.mp4
It takes each name out of that person's recording (NAMES below: the file, when the name starts and ends, the last moment before they say
something else, and the part of the picture around the head), draws scene s1a to the four voices with the faces in the cards, and puts the
voices under it. The faces go to WORK/assets/names/ as pictures, one for each frame; without them the scene shows the first letters.
Every head takes up about half the height of its picture. Needs ffmpeg, node 22 and agent-browser."""
import sys,json,shutil,wave,subprocess as sp,pathlib,numpy as np
HERE=pathlib.Path(__file__).resolve().parent;REPO=HERE.parents[2];run=lambda *a:sp.run([str(x) for x in a],check=True)
NAMES=[  # who, the recording, the name from..to (seconds), the last moment that can be shown, crop as width:height:left:top (5:3.125, as the cards)
 ('GIORGIA','workspaces/giorgia/recording/giorgia.mov',80.58,81.60,81.90,'1080:676:0:0'),
 ('FRED','workspaces/fred/recording/fred-short.mp4',2.12,2.56,4.80,'908:568:246:106'),
 ('WILL','workspaces/will/recording/will.mp4',94.13,94.70,95.25,'830:518:205:169'),
 ('YOEL','workspaces/yoel/recording/yoel-raw.mp4',5.73,6.22,8.40,'1364:852:238:179')]
GAP,FIRST,AFTER,W,H=.45,.3,.8,600,375  # the pause between two names, before the first and after the last; the picture in a card
def voice(src,a,b):
    """the name, evened out: 48 kHz, its loud half at -18 dB, never over -1.5 dB"""
    x=np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',f'{a-.06:.3f}','-t',f'{b-a+.18:.3f}','-i',src,'-vn','-ac','1','-ar','48000','-af','highpass=f=75','-f','f32le','-'],check=True,capture_output=True).stdout,np.float32).copy()
    n=len(x)//480;r=np.sqrt((x[:n*480].reshape(n,480)**2).mean(1));g=10**(-18/20)/max(1e-6,np.sqrt((np.sort(r)[n//2:]**2).mean()));g=min(g,10**(-1.5/20)/max(1e-6,abs(x).max()));f=int(.02*48000);x*=g;x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);return x
if __name__=='__main__':
    if len(sys.argv)<3:sys.exit(__doc__)
    work,out=pathlib.Path(sys.argv[1]).resolve(),pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True);tmp=pathlib.Path('/tmp/names');tmp.mkdir(exist_ok=True);given=dict(a.split('=',1) for a in sys.argv[3:] if '=' in a)
    t=FIRST;say=[]
    for _,_,a,b,_,_ in NAMES:say.append([round(t,3),round(t+b-a,3)]);t+=b-a+GAP
    end=round(say[-1][1]+AFTER,2);frames=round(end*30);sound=np.zeros(int(end*48000)+48000,np.float32)
    for i,(who,src,a,b,last,crop) in enumerate(NAMES):
        src=given.get(who,str(REPO/src));lo=max(0,a-say[i][0]);d=tmp/str(i);shutil.rmtree(d,ignore_errors=True);d.mkdir();to=work/'assets'/'names'/str(i);shutil.rmtree(to,ignore_errors=True);to.mkdir(parents=True)
        run('ffmpeg','-v','error','-y','-ss',f'{lo:.3f}','-t',f'{last-lo+.1:.3f}','-i',src,'-vf',f'fps=30,crop={crop},scale={W}:{H}:flags=lanczos','-q:v','2',d/'%04d.jpg');got=len(list(d.glob('*.jpg')))
        for k in range(frames):  # the frame of the film -> the moment of the recording; after `last` the picture holds
            x=min(a+k/30-say[i][0],last);shutil.copy(d/f'{min(got,max(1,round((x-lo)*30)+1)):04d}.jpg',to/f'{k}.jpg')
        v=voice(src,a,b);p=int((say[i][0]-.06)*48000);sound[p:p+len(v)]+=v
    with wave.open(str(tmp/'names.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(sound[:int(end*48000)],-1,1)*32767).astype(np.int16).tobytes())
    (tmp/'cues.json').write_text(json.dumps({'s1a':{'seconds':end,'say':say}}));r=HERE/'.names-render.mjs';r.write_text((HERE/'render.mjs').read_text().replace("join(HERE,'../../../workspaces/fred/video/cues.json')",json.dumps(str(tmp/'cues.json'))).replace("join(HERE,'clips',id+'.mp4')",json.dumps(str(tmp/'s1a.mp4'))))
    try:run('node',r,work,'s1a')
    finally:r.unlink()
    run('ffmpeg','-v','error','-y','-i',tmp/'s1a.mp4','-i',tmp/'names.wav','-map','0:v','-map','1:a','-t',end,'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart',out/'s1a-names.mp4');print(out/'s1a-names.mp4',end,'s',say)
