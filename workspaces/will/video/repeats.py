"""Finds a bit of sound that plays twice within two seconds (a stutter from a bad cut). usage: python3 workspaces/will/video/repeats.py FILM.mp4 [more files]
For every loud tenth of a second it looks for the very same sound again 0.12 to 2 s later. Speech never repeats that exactly, so each hit is a cut that took a sliver twice."""
import sys,subprocess as sp,numpy as np
def repeats(f,W=1600,far=32000,near=1920,sure=.97):
    x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],check=True,capture_output=True).stdout,np.float32);N=1<<16;lvl=np.sqrt((x**2).mean());hits=[]
    c2=np.concatenate([[0],np.cumsum(x.astype(np.float64)**2)])
    for k in range(0,len(x)-W-far,320):
        w=x[k:k+W];ew=np.sqrt((w**2).sum())
        if ew/np.sqrt(W)<lvl*.08:continue  # quiet slivers count too: the tail of a word is quiet
        seg=x[k:k+far+W];c=np.fft.irfft(np.fft.rfft(seg,N)*np.conj(np.fft.rfft(w,N)),N)[near:far];e=np.sqrt(c2[k+near+W:k+far+W]-c2[k+near:k+far])+1e-9;s=np.where(e>.5*ew,c/e/ew,0);j=int(s.argmax())  # only a sound about as loud counts, so silence never matches
        if s[j]>sure:hits.append((k/16000,(k+near+j)/16000,float(s[j])))
    out=[]
    for h in hits:  # hits that follow each other are one repeat
        if out and h[0]-out[-1][1]<.06 and abs((h[1]-h[0])-(out[-1][3]-out[-1][2]))<.01:out[-1][1]=h[0]+.1
        else:out.append([h[0],h[0]+.1,h[0],h[1]])
    return [(a,b,d) for a,b,_,d in out]
if __name__=='__main__':
    for f in sys.argv[1:]:
        r=repeats(f);print(f.split('/')[-1],'no repeated sound' if not r else '')
        for a,b,d in r:print(f'   the sound at {a:.2f} to {b:.2f} s plays again at {d:.2f} s')
