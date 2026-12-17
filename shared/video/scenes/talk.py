# /// script
# requires-python = ">=3.11"
# dependencies = ["faster-whisper", "numpy", "pillow"]
# ///
"""One recording of a person in, their parts of the film out: cut tight, pictures drawn to the voice, the head in a circle in the corner.

usage, from the top folder of the repo: uv run shared/video/scenes/talk.py RECORDING YOEL WORK OUT [--crop LEFT,TOP,SIDE] [--flip] [--only s3,s5b] [--natural] [--tail 1.4]
  WORK  the working files of the scenes (README.md here)      OUT  a folder for the results
  --crop  the square around the head, in pixels of the recording      --flip  if writing in the picture is backwards
  --natural  a square picture, no zoom at cuts, the take as it was spoken (only long gaps shortened, and the picture melts over each cut). Fred, 17 Dec: use it for every part
  --tail SECONDS  the part goes on this much longer after the last word (the end card stays up), with the speaker still in the picture
For each section that person speaks: OUT/<section>-face.mp4 (cut, square, with the voice) and OUT/<section>-preview.mp4 (as it would look in the film).
It changes nothing in the film itself. How the cutting works: "Cut it tight" in ../recording.md. Needs ffmpeg, node 22 and agent-browser."""
import sys,json,subprocess as sp,pathlib,numpy as np
from voice import REPO,lines,takes,words
HERE=pathlib.Path(__file__).resolve().parent;arg=lambda k,d=None:sys.argv[sys.argv.index(k)+1] if k in sys.argv else d;run=lambda *a:sp.run([str(x) for x in a],check=True)
INSIDE,BETWEEN,LEAD,TAIL=.20,.30,.07,.12  # seconds: the longest pause left inside a sentence, the pause between two, and what stays before the first sound and after the last
ZOOM=1.035                               # every second piece is this much closer, just enough that a cut looks meant
OVER=INSIDE+.12                          # a pause longer than this is shortened
NAT='--natural' in sys.argv              # Fred's steers of 17 Dec: a square picture, no zoom at cuts, and the take as it was spoken, with only gaps of nearly a second shortened
if NAT:INSIDE,OVER,ZOOM,LEAD,TAIL=.5,.9,1,.2,.3
SOFT=.2 if NAT else 0                    # at a cut the two pictures melt into each other for this long, so the head does not jump (Will, 17 Dec)
SIDE,PX,PY=250,44,786                    # the speaker's picture: its side and where it sits. The square covers the round one exactly, so a finished part can be changed over
def loud(pcm,sr=16000,hop=160):
    """for each 10 ms: is somebody speaking? Louder than the quiet of the room by a quarter of the way to the voice"""
    n=len(pcm)//hop;db=20*np.log10(np.sqrt((pcm[:n*hop].reshape(n,hop)**2).mean(1))+1e-6);db=np.convolve(db,np.ones(3)/3,'same');lo,hi=np.percentile(db,15),np.percentile(db,90);return db>lo+.28*(hi-lo)
def pieces(v,a,b):
    """the parts of a..b (seconds) that are kept: from the first sound to the last, with long pauses shortened"""
    i,j=int(a*100),min(int(b*100),len(v));on=[k for k in range(i,j) if v[k]];s=on[0];e=on[0];o=[]
    for k in on[1:]:
        if (k-e)/100>OVER:o.append([max(a,s/100-(LEAD if not o else INSIDE/2)),e/100+INSIDE/2]);s=k
        e=k
    o.append([max(a,s/100-(LEAD if not o else INSIDE/2)),min(b,e/100+TAIL)]);return o
def quiet(v,x0,x1):
    """the longest silence between x0 and x1 (seconds): where it starts and where it ends"""
    i,j=max(0,int(x0*100)),min(int(x1*100),len(v));best=(i,i);s=None
    for k in range(i,j+1):
        if k<j and not v[k]:s=k if s is None else s
        elif s is not None:best=max(best,(s,k),key=lambda q:q[1]-q[0]);s=None
    return best[0]/100,best[1]/100
def edge(v,H,a,b):
    """words a..b of what was heard -> the stretch of the recording to take them from. It ends and starts in the middle of the silence before
    and after, so two sentences that follow each other never share a sliver of sound (Will, 17 Dec: the tail of a word played twice, because
    the times of the words are a few tenths of a second off)"""
    lo,hi=max(0,H[a][1]-.5),H[b][2]+.5
    if a:q0,q1=quiet(v,H[a-1][1],H[a][2]);lo=max((q0+q1)/2,q1-.5) if q1-q0>.04 else max(lo,H[a-1][2]-.02)
    if b+1<len(H):q0,q1=quiet(v,H[b][1],H[b+1][2]);hi=min((q0+q1)/2,q0+.5) if q1-q0>.04 else min(hi,H[b+1][1]+.02)
    return lo,hi
def plan(sentences):
    """sentences: their pieces. -> all pieces in order, and where each sentence starts and ends in the finished part"""
    t=.25;cut=[];say=[]
    for p in sentences:
        n=sum(b-a for a,b in p);say.append([round(t+LEAD,3),round(t+n-TAIL,3)]);cut+=[(a,b,t+sum(y-x for x,y in p[:k])) for k,(a,b) in enumerate(p)];t+=n+BETWEEN-LEAD-TAIL if len(say)<len(sentences) else n
    return cut,say,round(t+.45,2)
def where(cut,x):
    """a moment of the recording, in the finished part"""
    for a,b,t in cut:
        if x<b:return round(t+max(0,x-a),3)
    return cut[-1][2]+cut[-1][1]-cut[-1][0]
def face(src,cut,end,crop,flip,out,free=9):
    """free: how long the speaker stays silent after the last piece. The picture runs on only that long and then holds, so nobody is seen
    starting their next sentence without a sound (Will, 17 Dec)"""
    x,y,s=crop;f=[]
    for i,(a,b,t) in enumerate(cut):
        z=s/(ZOOM if i%2 else 1);nxt=cut[i+1][2] if i+1<len(cut) else end;hold=max(0,nxt-t-(b-a));k=f"trim={a}:{b+(hold+SOFT if i+1<len(cut) else min(hold,free))},setpts=PTS-STARTPTS"
        f.append(f"[0:v]{k},{'hflip,' if flip else ''}crop={z:.0f}:{z:.0f}:{x+(s-z)/2:.0f}:{y+(s-z)*.45:.0f},scale=600:600,setsar=1,fps=30,format=yuv420p,settb=AVTB[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-.02:.3f}:d=0.02{f',apad=pad_dur={hold:.3f}' if hold>.001 else ''}[a{i}]")
    n=len(cut);first=cut[0][2];lead=f"tpad=start_duration={first}:start_mode=clone:stop_duration={end:.2f}:stop_mode=clone"
    if SOFT:join=''.join(f"[{'v0' if i==1 else f'x{i-1}'}][v{i}]xfade=transition=fade:duration={SOFT}:offset={cut[i][2]-first:.3f}[{'v' if i==n-1 else f'x{i}'}];" for i in range(1,n))+('[v0]null[v];' if n==1 else '')+''.join(f'[a{i}]' for i in range(n))+f'concat=n={n}:v=0:a=1[a]'  # the old piece runs on a moment under the new one
    else:join=''.join(f'[v{i}][a{i}]' for i in range(n))+f'concat=n={n}:v=1:a=1[v][a]'
    run('ffmpeg','-v','error','-y','-i',src,'-filter_complex',';'.join(f)+';'+join+f';[v]{lead}[w];[a]adelay={int(first*1000)}:all=1,highpass=f=75,afftdn=nf=-28,loudnorm=I=-16:TP=-1.5:LRA=8[b]','-map','[w]','-map','[b]','-ar','48000','-t',end,'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out)
def circle(tmp):
    from PIL import Image,ImageDraw
    s,k=SIDE,4;m=Image.new('L',(s*k,s*k),0);r=Image.new('RGBA',(s*k,s*k),(255,255,255,0))
    if NAT:ImageDraw.Draw(m).rounded_rectangle((5*k,5*k,(s-5)*k,(s-5)*k),radius=24*k,fill=255);ImageDraw.Draw(r).rounded_rectangle((2*k,2*k,(s-2)*k,(s-2)*k),radius=27*k,outline=(255,255,255,255),width=6*k)
    else:ImageDraw.Draw(m).ellipse((6*k,6*k,(s-6)*k,(s-6)*k),fill=255);ImageDraw.Draw(r).ellipse((2*k,2*k,(s-2)*k,(s-2)*k),outline=(255,255,255,255),width=7*k)
    m.resize((s,s),Image.LANCZOS).save(tmp/'mask.png');r.resize((s,s),Image.LANCZOS).save(tmp/'ring.png')
def together(scene,head,end,tmp,out):
    run('ffmpeg','-v','error','-y','-i',scene,'-i',head,'-loop','1','-i',tmp/'mask.png','-loop','1','-i',tmp/'ring.png','-filter_complex',f"[1:v]scale={SIDE}:{SIDE}:flags=lanczos,tpad=stop_mode=clone:stop_duration=2[f];[2:v]format=gray[m];[f][m]alphamerge[h];[0:v]fps=30,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,tpad=stop_mode=clone:stop_duration=2[s];[s][h]overlay={PX}:{PY}[x];[x][3:v]overlay={PX}:{PY}[v];[1:a]apad[a]",'-map','[v]','-map','[a]','-t',end,'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','192k','-movflags','+faststart',out)
def check():
    v=np.zeros(1000,bool);v[100:200]=v[300:400]=True;p=pieces(v,0,10);assert len(p)==2 and abs(p[0][1]-p[0][0]-(.99+LEAD+INSIDE/2))<.02,p
    H=[('a',1.0,2.2),('b',2.7,4.0)];assert edge(v,H,0,0)[1]==edge(v,H,1,1)[0]==2.5,edge(v,H,0,0)
    c,say,end=plan([p,[[6,7]]]);assert abs(say[1][0]-say[0][1]-BETWEEN)<.02 and end>say[1][1],say;assert where(c,6)==round(c[2][2],3)
if __name__=='__main__':
    check()
    if len(sys.argv)<5:sys.exit(__doc__)
    src,who,work,out=sys.argv[1],sys.argv[2].upper(),pathlib.Path(sys.argv[3]).resolve(),pathlib.Path(sys.argv[4]);out.mkdir(parents=True,exist_ok=True);tmp=pathlib.Path('/tmp/talk');tmp.mkdir(exist_ok=True);circle(tmp)
    w,h=map(int,sp.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().strip(',').split(',')[:2]);crop=[int(x) for x in arg('--crop').split(',')] if arg('--crop') else [(w-int(h*.62))//2,int(h*.12),int(h*.62)]
    pcm=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',src,'-vn','-ac','1','-ar','16000','-f','f32le','-'],check=True,capture_output=True).stdout,np.float32);v=loud(pcm)
    model=__import__('os').environ.get('WHISPER','small.en');kept=tmp/f"heard-{__import__('hashlib').md5((str(pathlib.Path(src).resolve())+model+str(len(pcm))).encode()).hexdigest()[:12]}.json"  # what was heard is kept, so a second run on the same recording does not listen again
    if kept.exists():H=[tuple(q) for q in json.loads(kept.read_text())]
    else:
        from faster_whisper import WhisperModel
        seg,_=WhisperModel(model,device=__import__('os').environ.get('WHISPER_DEVICE','auto'),compute_type='int8').transcribe(pcm,word_timestamps=True,condition_on_previous_text=False);H=[(k,x.start,x.end) for s in seg for x in s.words for k in words(x.word)];kept.write_text(json.dumps(H))
    heard=[q[0] for q in H]
    only=arg('--only');secs={}
    for sec,n,p,text in lines():
        if p==who and (not only or sec in only.split(',')):secs.setdefault(sec,[]).append(text)
    for sec,texts in secs.items():
        S=[];ranges=[]
        for text in texts:
            t=takes(words(text),heard)
            if not t:print(f'MISSING {sec}: {text}');break
            _,a,b=t[-1];S.append(pieces(v,*edge(v,H,a,b)));ranges.append((a,b))
        if len(S)<len(texts):continue
        cut,say,end=plan(S)
        if NAT and all(ranges[i][0]>ranges[i-1][1] for i in range(1,len(ranges))):  # one take, in order: keep it whole, shorten only the long gaps
            P=pieces(v,*edge(v,H,ranges[0][0],ranges[-1][1]));t=.25;cut=[]
            for a,b in P:cut.append((a,b,t));t+=b-a
            end=round(t+.45,2);say=[[where(cut,H[a][1]),where(cut,H[b][2])] for a,b in ranges]
        end=round(end+float(arg('--tail',0)),2);raw=H[ranges[-1][1]][2]-H[ranges[0][0]][1];print(f'{sec}: {raw:.1f} s of talking cut to {end} s, from {cut[0][0]:.2f} to {cut[-1][1]:.2f} s of the recording, {len(cut)} pieces'+(', cuts at '+', '.join(f'{c[2]:.1f}' for c in cut[1:]) if len(cut)>1 else ''));k=int(cut[-1][1]*100);free=max(0,next((j for j in range(k,len(v)) if v[j]),len(v))/100-cut[-1][1]-.12);face(src,cut,end,crop,'--flip' in sys.argv,out/f'{sec}-face.mp4',free)
        if sec=='s3':
            a,b=ranges[4];half=next((H[i][1] for i in range(a+3,b) if heard[i]=='or' and heard[i+1]!='b'),(H[a][1]+H[b][2])/2)
            new=[0,say[2][0]-.12,say[3][0]-.12,say[4][0]-.15,where(cut,half)-.1,say[5][0]-.05,end];run('node',REPO/'workspaces/yoel/part3-film/render.mjs',work/'part3-source',tmp/'s3.mp4','--new='+json.dumps([round(x,2) for x in new]))
        else:
            (tmp/'cues.json').write_text(json.dumps({sec:{'seconds':end,'say':say}}));r=HERE/'.talk-render.mjs';r.write_text((HERE/'render.mjs').read_text().replace("join(HERE,'../../../workspaces/fred/video/cues.json')",json.dumps(str(tmp/'cues.json'))).replace("join(HERE,'clips',id+'.mp4')",json.dumps(str(tmp/f'{sec}.mp4'))))
            try:run('node',r,work,sec)
            finally:r.unlink()
        together(tmp/f'{sec}.mp4',out/f'{sec}-face.mp4',end,tmp,out/f'{sec}-preview.mp4');print('  ',out/f'{sec}-preview.mp4')
