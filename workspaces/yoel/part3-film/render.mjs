// node render.mjs FOLDER OUT.mp4 [--new=[0,4,...]] [--words] [--big]: draws film.html frame by frame, 30 a second. FOLDER has cap/ (from capture.mjs) and assets/.
import {execFileSync,spawn} from 'node:child_process'; import {readFileSync,readdirSync,copyFileSync} from 'node:fs'; import {dirname,join,resolve} from 'node:path'; import {fileURLToPath} from 'node:url';
const [F,OUT]=process.argv.slice(2).map(x=>resolve(x)), big=process.argv.includes('--big')?2:1, still=process.argv.find(x=>x.startsWith('--at='))?.slice(5).split(',').map(Number);
copyFileSync(join(dirname(fileURLToPath(import.meta.url)),'film.html'),join(F,'film.html'));
const ab=(...a)=>execFileSync('agent-browser',a,{encoding:'utf8'}).trim(); ab('open','about:blank');
const tabs=await (await fetch(`http://127.0.0.1:${new URL(ab('get','cdp-url')).port}/json`)).json(), ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let n=0;
const ask=(method,params={})=>new Promise(ok=>{const id=++n,on=m=>{const r=JSON.parse(m.data);if(r.id===id){ws.removeEventListener('message',on);ok(r.result)}};ws.addEventListener('message',on);ws.send(JSON.stringify({id,method,params}))});
const ev=async e=>{const r=await ask('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw new Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value};
const log=readFileSync(join(F,'cap/log.txt'),'utf8').trim().split('\n'), J=readdirSync(join(F,'cap')).filter(x=>/^j\d/.test(x)).length;
await ask('Page.enable'); await ask('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:big,mobile:false});
await ask('Page.addScriptToEvaluateOnNewDocument',{source:`window.FRAMES=${J};window.SECS=${log.at(-1).split('\t')[1]/1000};${process.argv.find(x=>x.startsWith('--new='))?`window.NEW=${process.argv.find(x=>x.startsWith('--new=')).slice(6)};`:''}window.DONE=${JSON.stringify(log.map(l=>/Judging image (\d+) of/.exec(l)).map((m,i)=>m?m[1]-1:i<5?0:132))};window.RECTS=${readFileSync(join(F,'parts/rects.json'),'utf8')};window.WALL=${readFileSync(join(F,'assets/wall.json'),'utf8')};window.STROKES=${readdirSync(join(F,'parts')).filter(x=>/^d\d/.test(x)).length}`});
await ask('Page.navigate',{url:'file://'+join(F,'film.html')+(process.argv.includes('--words')?'?words':'')}); await new Promise(r=>setTimeout(r,1500)); await ev('Promise.all([...document.images].filter(i=>i.getAttribute("src")).map(i=>i.decode())).then(()=>document.fonts.ready).then(()=>1)');
const shot=async()=>Buffer.from((await ask('Page.captureScreenshot',{format:'jpeg',quality:94})).data,'base64'), end=await ev('END');
if(still){const {writeFileSync}=await import('node:fs');for(const t of still){await ev(`frame(${t}).then(()=>1)`);writeFileSync(`${OUT}-${String(t).padStart(5,'0')}.jpg`,await shot())}}
else{const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',OUT],{stdio:['pipe','inherit','inherit']});
for(let k=0;k<end*30;k++){await ev(`frame(${k/30}).then(()=>1)`);if(!ff.stdin.write(await shot()))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.once('exit',r))}
ws.close(); ab('close');
