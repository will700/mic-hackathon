# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""Yoel's two finished parts with his face as a square and no jumps at his cuts (Will, 17 Dec: 'a couple of little skips').

usage, from the top folder of the repo: uv run workspaces/will/recording/yoel_soft.py
His parts (workspaces/yoel/recording/s3-preview.mp4, s5b-preview.mp4) are cut tight, with a small zoom at each cut. Their sound and pictures stay
exactly as they are. Only the face is made again from yoel-raw.mp4: for each piece between two cuts the sound tells which moment of the raw
recording it is, and at each cut the two pictures melt into each other for 0.2 s. Writes s3-square.mp4 and s5b-square.mp4 beside this file."""
import subprocess as sp,pathlib,numpy as np
from PIL import Image,ImageDraw
HERE=pathlib.Path(__file__).resolve().parent;Y=HERE.parent.parent/'yoel'/'recording';RAW=Y/'yoel-raw.mp4';SOFT,SIDE,PX,PY=.2,250,44,786
CROP={'s3':'864:864:496:95','s5b':'946:946:487:32'}  # the square around his head in the raw recording, so that his head is as big as the others'
def pcm(f):return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',str(f),'-vn','-ac','1','-ar','16000','-af','highpass=f=120','-f','f32le','-'],check=True,capture_output=True).stdout,np.float32)
def lags(c,r,win=.4,hop=.1):
    """for each loud 0.4 s of the finished part: (when, how much later the same sound is in the raw recording, how sure)"""
    W=int(win*16000);N=1<<int(np.ceil(np.log2(len(r)+W)));R=np.fft.rfft(r,N);e=np.sqrt(np.convolve(r**2,np.ones(W),'valid'))+1e-9;o=[];lvl=np.sqrt((c**2).mean())
    for k in range(0,len(c)-W,int(hop*16000)):
        w=c[k:k+W]
        if np.sqrt((w**2).mean())<lvl*.35:continue
        x=np.fft.irfft(R*np.conj(np.fft.rfft(w,N)),N)[:len(e)]/e/np.sqrt((w**2).sum());j=int(x.argmax());o.append((k/16000,j/16000-k/16000,float(x[j])))
    return [q for q in o if q[2]>.6]
def cuts(face):
    """the frames where his face jumps: the first frame of each new piece, in seconds"""
    x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',str(face),'-vf','scale=64:64,format=gray','-f','rawvideo','-'],check=True,capture_output=True).stdout,np.uint8).reshape(-1,64,64).astype(np.float32);d=np.abs(np.diff(x,axis=0)).mean((1,2));hit=[i+1 for i in np.where(d>np.median(d)*6+1)[0]]
    return [h/30 for k,h in enumerate(hit) if not k or h-hit[k-1]>6],len(x)/30
if __name__=='__main__':
    k=4;m=Image.new('L',(SIDE*k,SIDE*k),0);r=Image.new('RGBA',(SIDE*k,SIDE*k),(255,255,255,0));ImageDraw.Draw(m).rounded_rectangle((5*k,5*k,(SIDE-5)*k,(SIDE-5)*k),radius=24*k,fill=255);ImageDraw.Draw(r).rounded_rectangle((2*k,2*k,(SIDE-2)*k,(SIDE-2)*k),radius=27*k,outline=(255,255,255,255),width=6*k)
    tmp=pathlib.Path('/tmp/yoel-soft');tmp.mkdir(exist_ok=True);m.resize((SIDE,SIDE),Image.LANCZOS).save(tmp/'mask.png');r.resize((SIDE,SIDE),Image.LANCZOS).save(tmp/'ring.png');raw=pcm(RAW)
    for sec,crop in CROP.items():
        c,end=cuts(Y/f'{sec}-face.mp4');t=[0]+c+[end];L=lags(pcm(Y/f'{sec}-face.mp4'),raw);f=[];n=len(t)-1
        for i in range(n):
            mine=[l for w,l,_ in L if t[i]-.05<=w<=t[i+1]-.4] or [l for w,l,_ in L if t[i]-.2<=w<t[i+1]];lag=float(np.median(mine));assert max(mine)-min(mine)<.05,(sec,i,mine)
            a=max(0,t[i]+lag);f.append(f"[1:v]trim={a:.3f}:{t[i+1]+lag+(SOFT if i<n-1 else .5):.3f},setpts=PTS-STARTPTS,crop={crop},scale={SIDE}:{SIDE}:flags=lanczos,setsar=1,fps=30,format=yuv420p,settb=AVTB[v{i}]");print(f'{sec} piece {i}: {t[i]:.2f} to {t[i+1]:.2f} s is the raw recording from {a:.2f} s')
        f+=[f"[{'v0' if i==1 else f'x{i-1}'}][v{i}]xfade=transition=fade:duration={SOFT}:offset={t[i]:.3f}[{'f' if i==n-1 else f'x{i}'}]" for i in range(1,n)]+(['[v0]null[f]'] if n==1 else [])
        f+=["[f]tpad=stop_mode=clone:stop_duration=2[g];[2:v]format=gray[m];[g][m]alphamerge[h];[0:v][h]overlay="+f"{PX}:{PY}[x];[x][3:v]overlay={PX}:{PY}[v]"]
        sp.run(['ffmpeg','-v','error','-y','-i',str(Y/f'{sec}-preview.mp4'),'-i',str(RAW),'-loop','1','-i',str(tmp/'mask.png'),'-loop','1','-i',str(tmp/'ring.png'),'-filter_complex',';'.join(f),'-map','[v]','-map','0:a','-t',f'{end:.3f}','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','copy','-movflags','+faststart',str(HERE/f'{sec}-square.mp4')],check=True);print('  ',HERE/f'{sec}-square.mp4')
