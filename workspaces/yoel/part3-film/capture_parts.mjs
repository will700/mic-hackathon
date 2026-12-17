// node capture_parts.mjs LAB RESULTS CONFIG LINE.json OUT: the pictures of one image from the real app: plain, mask, error map, A or B, and a person drawing.
import {execFileSync,spawn} from 'node:child_process'; import {writeFileSync,readFileSync,mkdirSync} from 'node:fs';
const [,,LAB,RES,CFG,LINE,OUT]=process.argv, P=8453, ab=(...a)=>execFileSync('agent-browser',a,{encoding:'utf8'}).trim(), wait=ms=>new Promise(r=>setTimeout(r,ms)); mkdirSync(OUT,{recursive:true});
ab('open','about:blank'); const tabs=await (await fetch(`http://127.0.0.1:${new URL(ab('get','cdp-url')).port}/json`)).json();
const ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r); let n=0;
const ask=(method,params={})=>new Promise(ok=>{const id=++n,on=m=>{const r=JSON.parse(m.data);if(r.id===id){ws.removeEventListener('message',on);ok(r.result)}};ws.addEventListener('message',on);ws.send(JSON.stringify({id,method,params}))});
const ev=async e=>{const r=await ask('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw new Error(e+' '+r.exceptionDetails.exception?.description);return r.result.value};
const box=q=>ev(`(r=>({x:r.x,y:r.y,width:r.width,height:r.height}))(document.querySelector('${q}').getBoundingClientRect())`);
const shot=async(f,clip)=>{const {data}=await ask('Page.captureScreenshot',{format:'jpeg',quality:95,...(clip?{clip:{...clip,scale:1}}:{})});writeFileSync(`${OUT}/${f}.jpg`,Buffer.from(data,'base64'))};
await ask('Page.enable'); await ask('Emulation.setDeviceMetricsOverride',{width:1600,height:900,deviceScaleFactor:2,mobile:false});
const app=spawn('uv',['run','shared/app/run.py',LAB,'--object','lamella','--results',RES,'--no-browser','--port',String(P)],{env:{...process.env,XDG_CONFIG_HOME:CFG},detached:true,stdio:'ignore'});
try{
const U=`http://127.0.0.1:${P}/`; for(;;){try{await fetch(U);break}catch{await wait(100)}}
await ask('Page.navigate',{url:U}); const t0=Date.now(); for(;;){await wait(1000); if(!/Judging|Looking|Reading/.test(await ev('document.body.innerText.slice(0,400)'))&&Date.now()-t0>5000)break; if(Date.now()-t0>150000)throw new Error('slow')}
await ev(`[...document.querySelectorAll('button')].find(b=>b.textContent.includes('Update the list'))?.click()`); await wait(900); const order=await ev(`[...document.querySelectorAll('#list li')].map(l=>l.dataset.id).filter(Boolean)`);
const go=async h=>{await ask('Page.navigate',{url:U+h});await wait(1800)}, hide=`(()=>{const s=document.createElement('style');s.textContent='.keys,.under,.map{visibility:hidden!important}';document.head.append(s)})()`;
await go('#/case/img_0130'); await ev(hide); const R={order,frame:await box('.frame')};
for(const v of ['error','mask','none']){await ev(`document.querySelector('[data-look="${v}"]').click()`);await wait(600);await shot(v,R.frame)}
await go('#/case/img_0130/check'); R.pair=await ev(`[...document.querySelectorAll('.pair canvas')].map(c=>{const r=c.getBoundingClientRect();return{x:r.x,y:r.y,width:r.width,height:r.height,label:c.getAttribute('aria-label')}})`); for(const i of [0,1]) await shot('AB'[i],R.pair[i]);
await shot('page_ab'); await ev(`document.querySelector('#own').click()`); await wait(1200); await shot('page_draw'); await ev(`(()=>{const s=document.createElement('style');s.textContent='.zoom svg .away,.zoom svg .halo:has(+ .away){display:none}';document.head.append(s)})()`);  // without the faint line around the place it asked about
 R.draw=await box('.frame'); R.zoom=await box('.zoom canvas');
const L=JSON.parse(readFileSync(LINE)), at=([x,y])=>[R.zoom.x+x/L.size[0]*R.zoom.width,R.zoom.y+y/L.size[1]*R.zoom.height], pts=L.points.map(at), mouse=(type,[x,y])=>ask('Input.dispatchMouseEvent',{type,x,y,button:'left',buttons:1,clickCount:1});
R.outside=pts.filter(([x,y])=>x<R.draw.x||y<R.draw.y||x>R.draw.x+R.draw.width||y>R.draw.y+R.draw.height).length; R.path=pts.map(([x,y])=>[x-R.draw.x,y-R.draw.y]);
await mouse('mousePressed',pts[0]); let k=0; for(const p of pts){await mouse('mouseMoved',p);await shot('d'+String(k++).padStart(3,'0'),R.draw)} await mouse('mouseReleased',pts.at(-1)); await wait(700);
await shot('page_name'); await shot('named',R.draw); R.says=await ev(`[...document.querySelectorAll('.answers button')].map(b=>b.innerText)`);
await ev(`[...document.querySelectorAll('.answers button')].find(b=>/^Background/.test(b.innerText.trim())).click()`); await wait(1800); await ev(`document.querySelector('#now')?.click()`); await wait(1800); await shot('page_after'); await ev(hide); await shot('after',await box('.frame')); R.after=await ev('document.querySelector(".panel").innerText.slice(0,300)');
writeFileSync(OUT+'/rects.json',JSON.stringify(R,null,1)); console.log(R.outside,R.says,R.after,JSON.stringify([R.frame,R.draw,R.zoom,R.pair]));
}finally{ws.close();ab('close');try{process.kill(-app.pid)}catch{}}
