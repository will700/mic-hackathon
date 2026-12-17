# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""A rough cut of Yoel's part of the video (part 3 of docs/notes/2026-12-17-video-script.md), 21 seconds, with a grey circle where his head goes.
uv run workspaces/yoel/clip-fix/cut_part3.py  ->  data/_work/yoel-part3-rough.mp4. Needs the two films in data/_work, ffmpeg and a Mac (its font).
When the films are recorded again, with the name Grounded, check the times in S: they are seconds in those films."""
import subprocess,os,pathlib,tempfile
W=str(pathlib.Path(__file__).resolve().parents[3]/'data/_work')+'/'; L=W+'loop-short-v3.mp4'; F=W+'clip-fix-captions.mp4'
from PIL import Image,ImageDraw,ImageFont
font=lambda s:ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',s)
# file, in, out, seconds on screen, crop w h x y, line
S=[(L,.35,2.75,4.4,(1500,844,0,180),"So this is the actual tool. Images come in from the microscope."),
(L,2.75,4.9,2.6,(1500,844,0,180),"If they're bad, they get sent back."),
(L,5.25,7.95,2.6,(1500,844,420,180),"If it's sure, they go straight through."),
(L,8.1,12.9,3.0,(1200,675,560,60),"Everything in between comes to you, worst first."),
(F,2.75,5.45,2.9,(1920,1020,0,60),"It asks, which one's better, A or B?"),
(F,9.55,11.5,2.9,(1280,720,330,200),"You click one, the mask gets fixed,"),
(F,13.0,15.0,2.5,(1500,844,420,180),"and it goes back to the lab.")]
os.chdir(tempfile.mkdtemp()); lst=''
for i,(f,a,b,d,(w,h,x,y),t) in enumerate(S):
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); g=ImageDraw.Draw(im)
    tw=g.textlength(t,font=font(40)); g.rounded_rectangle((960-tw/2-28,975,960+tw/2+28,1045),16,fill=(15,15,15,225)); g.text((960-tw/2,988),t,font=font(40),fill='white')
    big=Image.new('RGBA',(1040,1040),(0,0,0,0)); q=ImageDraw.Draw(big); q.ellipse((8,8,1032,1032),fill=(70,76,88,255),outline='white',width=28); q.ellipse((390,210,650,510),fill=(205,208,214,255)); q.pieslice((250,560,790,1240),180,360,fill=(205,208,214,255))
    m=Image.new('L',(1040,1040),0); ImageDraw.Draw(m).ellipse((8,8,1032,1032),fill=255); big.putalpha(m); big=big.resize((260,260),Image.LANCZOS); im.alpha_composite(big,(50,770))
    im.save(f'o{i}.png')
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(b-a),'-i',f,'-i',f'o{i}.png','-filter_complex',f'[0]crop={w}:{h}:{x}:{y},scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1080:0:(oh-ih)/2:white,setsar=1,setpts=(PTS-STARTPTS)*{d/(b-a):.4f},fps=30,tpad=stop_mode=clone:stop_duration=1[v];[v][1]overlay=0:0,trim=duration={d},setpts=PTS-STARTPTS','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',f's{i}.mp4'],check=True)
    lst+=f"file 's{i}.mp4'\n"
open('l.txt','w').write(lst)
subprocess.run('ffmpeg -v error -y -f concat -safe 0 -i l.txt -c copy -movflags +faststart '+W+'yoel-part3-rough.mp4',shell=True,check=True)
