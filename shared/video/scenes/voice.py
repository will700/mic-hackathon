# /// script
# requires-python = ">=3.11"
# dependencies = ["faster-whisper", "numpy"]
# ///
"""One recording in, one .wav for each sentence out, in the place where the edit looks for them.

usage (from the top folder of the repo): uv run shared/video/scenes/voice.py RECORDING YOEL [--take last|first|1|2 ...]
It listens for that person's lines of the script, finds every take of each sentence, keeps the last one (or the one you ask for), evens out the
loudness, and writes shared/video/voice/<section>-<n>.wav. Runs on your computer. Needs ffmpeg.
Listen to what it wrote: it prints what it heard, and marks a sentence that does not match the script well."""
import sys,re,json,difflib,pathlib,subprocess
REPO=pathlib.Path(__file__).resolve().parents[3];V=REPO/'workspaces/fred/video'
def words(s):
    s=s.lower().replace('%',' percent').replace('’',"'");num={'99':'ninety nine','68':'sixty eight','25':'twenty five','5.5':'five point five','3.1':'three point one','3.8':'three point eight','2d':'two d','3d':'three d','40':'forty','200':'two hundred','10':'ten'}
    return [w for x in re.findall(r"[a-z0-9.']+",s) for w in num.get(x.strip(".'"),x.strip(".'")).split() if w]
def lines():
    """every sentence of the film: (section, number in it, who, text), as build.mjs counts them"""
    T=json.loads((V/'timeline.json').read_text());parts={};p=None
    for l in (REPO/T['script']).read_text().split('\n'):
        if m:=re.match(r'###\s+(\d+)\.',l):p=m[1];parts[p]=[];continue
        if re.match(r'##\s',l):p=None;continue
        if p and (m:=re.match(r'\*\*([A-Z][A-Za-z]*):\*\*\s*(.+)',l)):parts[p].append([m[1].upper(),m[2].strip(),False])
    for r in T['rows']:
        pool=parts[r['part']];pick=pool if r['lines']=='all' else [x for x in pool if not x[2]] if r['lines']=='rest' else [pool[i] for i in r['lines']]
        for n,x in enumerate(pick):x[2]=True;yield r['id'],n,x[0],x[1]
def takes(want,heard):
    """every place in what was heard where the sentence fits: (score, first word, last word). heard: a list of words"""
    n=len(want);o=[]
    for i in range(len(heard)):
        for k in range(max(1,int(n*.75)),int(n*1.3)+2):
            if i+k<=len(heard) and (s:=difflib.SequenceMatcher(None,want,heard[i:i+k],autojunk=False).ratio())>=.72:o.append((s,i,i+k-1))
    o.sort(key=lambda x:(-x[0],x[1]));keep=[]
    for t in o:
        if all(t[2]<q[1] or t[1]>q[2] for q in keep):keep.append(t)
    return sorted(keep,key=lambda t:t[1])
def check():
    h=words('so this is the tool sorry so this is the actual tool it checks every mask you give it');t=takes(words('So this is the actual tool.'),h);assert t[-1][1:]==(6,11),t;assert words('5.5% to 3.1.')==words('five point five percent to three point one')
    assert [x for x in lines() if x[2]=='YOEL'][-1][0]=='s5b'
if __name__=='__main__':
    check()
    if len(sys.argv)<3:sys.exit(__doc__)
    src,who=sys.argv[1],sys.argv[2].upper();take=sys.argv[sys.argv.index('--take')+1] if '--take' in sys.argv else 'last';mine=[x for x in lines() if x[2]==who]
    if not mine:sys.exit(f'{who} has no lines. Names in the script: '+', '.join(sorted({x[2] for x in lines()})))
    from faster_whisper import WhisperModel
    import numpy as np;pcm=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-vn','-ac','1','-ar','16000','-f','f32le','-'],check=True,capture_output=True).stdout,np.float32)
    seg,_=WhisperModel(__import__('os').environ.get('WHISPER','small.en'),device=__import__('os').environ.get('WHISPER_DEVICE','auto'),compute_type='int8').transcribe(pcm,word_timestamps=True,condition_on_previous_text=False,initial_prompt=' '.join(x[3] for x in mine))
    H=[(w,x.start,x.end) for s in seg for x in s.words for w in words(x.word)];heard=[h[0] for h in H];print('heard:',' '.join(heard),'\n');out=REPO/'shared/video/voice';out.mkdir(parents=True,exist_ok=True);bad=0
    for sec,n,_,text in mine:
        t=takes(words(text),heard)
        if not t:print(f'MISSING  {sec}-{n}  {text}');bad+=1;continue
        s,a,b=t[-1] if take=='last' else t[0] if take=='first' else t[min(int(take),len(t))-1]
        lo=max(H[a][1]-.12,H[a-1][2] if a else 0);hi=min(H[b][2]+.18,H[b+1][1] if b+1<len(H) else 1e9)
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{lo:.3f}','-i',src,'-t',f'{hi-lo:.3f}','-vn','-af','highpass=f=70,loudnorm=I=-17:TP=-1.5:LRA=7,afade=t=in:d=0.02','-ar','48000','-ac','1',str(out/f'{sec}-{n}.wav')],check=True)
        print(f"{'CHECK   ' if s<.9 else 'ok      '} {sec}-{n}  {hi-lo:4.1f} s  {len(t)} take{'s'*(len(t)>1)}  {text}");bad+=s<.9
    print(f'\n{len(mine)-bad} of {len(mine)} are fine. Now run shared/video/scenes/all.sh, and the pictures follow your voice.')
