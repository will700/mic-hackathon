// captures the real app: the folder being judged, the list, one image. 1600x900 at 2x
import {execFileSync,spawn} from 'node:child_process'; import {writeFileSync} from 'node:fs';
const [,,FOLDER,RES,OUT,CFG]=process.argv, P=8452, ab=(...a)=>execFileSync('agent-browser',a,{encoding:'utf8'}).trim(), wait=ms=>new Promise(r=>setTimeout(r,ms));
ab('open','about:blank');
const tabs=await (await fetch(`http://127.0.0.1:${new URL(ab('get','cdp-url')).port}/json`)).json();
const ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let n=0;
const ask=(method,params={})=>new Promise(ok=>{const id=++n; const on=m=>{const r=JSON.parse(m.data); if(r.id===id){ws.removeEventListener('message',on); ok(r.result)}}; ws.addEventListener('message',on); ws.send(JSON.stringify({id,method,params}))});
const ev=async e=>(await ask('Runtime.evaluate',{expression:e,awaitPromise:true})).result?.value;
const shot=async f=>{const {data}=await ask('Page.captureScreenshot',{format:'jpeg',quality:95}); writeFileSync(`${OUT}/${f}.jpg`,Buffer.from(data,'base64'))};
await ask('Page.enable'); await ask('Emulation.setDeviceMetricsOverride',{width:1600,height:900,deviceScaleFactor:2,mobile:false});
const app=spawn('uv',['run','shared/app/run.py',FOLDER,'--object','lamella','--results',RES,'--no-browser','--port',String(P)],{env:{...process.env,XDG_CONFIG_HOME:CFG},detached:true,stdio:'ignore'}); app.unref();
const U=`http://127.0.0.1:${P}/`; for(;;){try{await fetch(U);break}catch{await wait(60)}}
await ask('Page.navigate',{url:U}); await wait(500);
const t0=Date.now(); let i=0, log=[];
for(;;){ const s=await ev(`document.body.innerText.slice(0,400)`); await shot('j'+String(i).padStart(3,'0')); log.push([i,Date.now()-t0,(s||'').replace(/\n+/g,' | ').slice(0,170)]); i++; if(!/Judging|Looking|Reading/.test(s||'')&&i>6) break; if(Date.now()-t0>120000) break; }
writeFileSync(OUT+'/log.txt',log.map(x=>x.join('\t')).join('\n'));
await wait(1500); await ev(`[...document.querySelectorAll('button')].find(b=>b.textContent.includes('Update the list'))?.click()`); await wait(900); await shot('list');
const rect=async q=>JSON.parse(await ev(`JSON.stringify((r=>r&&{x:r.x,y:r.y,w:r.width,h:r.height})(${q}?.getBoundingClientRect()))`)||'null'); const R={};
R.row=await rect(`document.querySelector('#list li')`); R.first=await ev(`document.querySelector('#list li').dataset.id`);
R.tabs=JSON.parse(await ev(`JSON.stringify([...document.querySelectorAll('[role=tab]')].map(e=>{const r=e.getBoundingClientRect();return{t:e.innerText.replace(/\\n/g,' '),x:r.x,y:r.y,w:r.width,h:r.height}}))`));
const C='img_0130';
await ask('Page.navigate',{url:U+'#/case/'+C}); await wait(1800); await shot('err'); await ev(`document.querySelector('[data-look="mask"]').click()`); await wait(500); await shot('mask_before');
R.rank=JSON.parse(await ev(`JSON.stringify([...document.querySelectorAll('aside button, .side button, button')].filter(b=>/^Mask \\d/.test(b.innerText)).map(e=>{const r=e.getBoundingClientRect();return{t:e.innerText.replace(/\\n/g,' '),x:r.x,y:r.y,w:r.width,h:r.height}}))`));
await ask('Page.navigate',{url:U+'#/case/'+C+'/check'}); await wait(1800); await shot('q1'); R.a=await rect(`document.querySelector('[data-ab="A"]')`); R.labels=[];
for(let k=0;k<4;k++){ const l=JSON.parse(await ev(`JSON.stringify([...document.querySelectorAll('.pair canvas')].map(x=>x.getAttribute('aria-label')))`)); R.labels.push(l); const s=l.findIndex(x=>/: background inside/.test(x)); await ev(`document.querySelector('[data-ab="${'AB'[s]}"]').click()`); await wait(1300); if(k===0) await shot('q2'); }
await shot('done'); R.accept=await rect(`[...document.querySelectorAll('button')].find(b=>/^Accept mask/.test(b.innerText.trim()))`);
writeFileSync(OUT+'/rects.json',JSON.stringify(R,null,1)); ws.close();
