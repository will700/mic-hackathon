// Films one image that a person corrects, about 12 seconds: node workspaces/yoel/clip-fix/clip.mjs OUT.mp4 [--captions] [--slow 8]
// The real tool and the real loop. The pictures are taken as in shared/app/loop/record.mjs. Needs data/fibsem, uv, ffmpeg, agent-browser and Node 22.
import { spawn, execFileSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2), out = args[0], words = args.includes('--captions'), SLOW = Number(args[args.indexOf('--slow') + 1] || 8) || 8, PORT = 8339;
const browser = (...a) => execFileSync('agent-browser', a, { encoding: 'utf8' }).trim(), rest = (ms) => new Promise((ok) => setTimeout(ok, ms));

// Runs in the page of the loop, with its own pointer and camera
async function play(words) {
  const id = 'img_0146', right = ['background', 'platinum', 'lamella', 'platinum'];  // what the corrected mask has in the four places
  const tell = (t, el) => { if (words) say(t, el && (typeof el === 'function' ? el : () => el.isConnected && el.getClientRects().length)); else say(''); };
  const soon = async (el, secs) => { const from = at, to = spot(el); await run(secs, (p) => put({ x: from.x + (to.x - from.x) * p, y: from.y + (to.y - from.y) * p }), () => false); };
  const camera = fly; fly = (to, secs) => camera(to, 1.2);  // eslint-disable-line no-global-assign
  const click = async (el, secs) => { await soon(el, secs); press(el); await wait(200); el.click(); }, slow = words ? 1.5 : 1;
  const it = document.querySelector(`#tray [data-case="${id}"]`);
  tell('The tool is not sure about these. A person opens one.', it);
  await wait(words ? 1500 : 100); await soon(it, .45); await press(); tell('');
  const there = enter();  // the page of this image is open already
  const pick = () => { const l = [...page().querySelectorAll('.pair canvas')].map((x) => x.getAttribute('aria-label').toLowerCase()), n = +page().querySelector('[data-pick][aria-current="true"]').dataset.pick;
    const side = l.findIndex((x) => x.includes(`: ${right[n]} inside`)); if (side < 0) throw new Error(`No answer for ${l}`); return page().querySelector(`[data-ab="${'AB'[side]}"]`); };
  await there;
  for (let n = 0; n < 4; n += 1) {  // the first answer changes the mask. The other three say that it is right there
    const el = pick();
    if (!n) { tell('It opens at the place. Which one fits the image better?', el); await wait(words ? 1200 : 200); await soon(el, .85); await wait(250); tell(''); }
    if (n === 1) tell('Three more places. Here the mask is right.', () => page().querySelector('[data-ab]'));
    await click(el, .2);
    for (let i = 0; i < 400 && el.isConnected; i += 1) await rest_(10);
    await wait(n < 3 ? 90 * (words ? 3 : 1) : 0);
  }
  tell('');
  const yes = await seen_(doc('[data-do="corrected"]'));
  await wait(300);
  const where = [...page().querySelectorAll('.zoom svg .outline')].map((x) => x.getBoundingClientRect()).sort((x, y) => y.height - x.height)[0], from = at, to = { x: where.left + where.width / 2, y: where.top + where.height / 2 + 56 };
  await run(.45, (p) => put({ x: from.x + (to.x - from.x) * p, y: from.y + (to.y - from.y) * p }), () => false);
  let gone = 0;  // they scroll there, to see it closer
  await run(.6, (p) => { const now = p * 600; page().querySelector('.view').dispatchEvent(new (frame.contentWindow.WheelEvent)('wheel', { deltaY: gone - now, clientX: to.x, clientY: to.y - 56, bubbles: true, cancelable: true })); gone = now; }, () => false);
  tell('Before', yes); await click(page().querySelector('[data-look="before"]'), .45); await wait(450 * slow);
  tell('Corrected', yes); await click(page().querySelector('[data-look="mask"]'), .2); await wait(320 * slow);
  await soon(yes, .6); press(yes); await wait(250); tell('');
  await blend(() => yes.click());
  await wait(400);
  hand.style.opacity = 0;
  await leave();
  for (let i = 0; i < 200 && $('#accept .big').textContent !== '2'; i += 1) await wait(20);
  await wait(400);
  document.body.dataset.shown = faults.size ? [...faults].join('; ') : 'yes';
}

const loop = spawn('uv', ['run', join(dirname(fileURLToPath(import.meta.url)), 'clip.py'), PORT, SLOW], { stdio: ['ignore', 'pipe', 'inherit'] });
try {
  await new Promise((ok, no) => { loop.stdout.once('data', ok); loop.once('exit', () => no(new Error('The loop did not start.'))); });
  browser('open', 'about:blank');
  const tabs = await (await fetch(`http://127.0.0.1:${new URL(browser('get', 'cdp-url')).port}/json`)).json();
  const ws = new WebSocket(tabs.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((ok) => { ws.onopen = ok; });
  let n = 0, film, began, last, done = 0; const asked = new Map();
  const send = (method, params = {}) => new Promise((ok) => { asked.set(n += 1, ok); ws.send(JSON.stringify({ id: n, method, params })); });
  const js = async (expression) => { const r = await send('Runtime.evaluate', { expression }); if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails)); return r.result.value; };
  const until = (t) => { while (last && done / 60 * SLOW < t) { film.stdin.write(last); done += 1; } };
  ws.onmessage = (m) => {
    const { id, method, params, result } = JSON.parse(m.data);
    if (id) { asked.get(id)?.(result); asked.delete(id); }
    if (method !== 'Page.screencastFrame') return;
    send('Page.screencastFrameAck', { sessionId: params.sessionId });
    began ??= params.metadata.timestamp;
    until(params.metadata.timestamp - began);
    last = Buffer.from(params.data, 'base64');
  };
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: `http://127.0.0.1:${PORT}/loop/#short` });
  const settled = async (what, secs) => { for (let i = 0; i < secs * 4; i += 1) { if (await js(what)) return; await rest(250); } throw new Error(`Never: ${what}`); };
  await settled(`typeof place === 'object' && state.left === 0 && place.size === 6 && [...place.values()].filter((p) => p.to === 'review').length === 5 && !document.querySelector('.trip')`, 40 * SLOW);
  console.log('the tool would ask about', await js(`JSON.stringify([...page().querySelectorAll('#list li')].map((x) => x.dataset.id))`));
  await js(`window.rest_ = (ms) => new Promise((ok) => setTimeout(ok, ms)); acting = true; post('pause'); put({ x: 1180, y: 520 }); hand.hidden = false; buttons(); frame.contentWindow.location.hash = '#/case/img_0146/check'; 1`);
  await rest(4000);
  film = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '60', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  await send('Page.startScreencast', { format: 'jpeg', quality: 94, maxWidth: 1920, maxHeight: 1080 });
  const start = Date.now();
  await js(`(${play})(${words}).catch((e) => { document.body.dataset.shown = e.message; }); 1`);
  let shown; while (!(shown = await js('document.body.dataset.shown')) && Date.now() - start < 40000 * SLOW) await rest(200);
  until((Date.now() - start) / 1000);
  film.stdin.end();
  await new Promise((ok) => { film.once('exit', ok); });
  ws.close();
  console.log(`${(done / 60).toFixed(1)} seconds in ${out}: ${shown}`);
  if (shown !== 'yes') process.exitCode = 1;
} finally {
  loop.kill();
  browser('close');
}
