// Films the loop, with one check played by the pointer: node shared/app/loop/record.mjs OUT.mp4 [how many times slower, 8] [--short]
// Needs uv, ffmpeg, agent-browser and Node 22. The page plays 8 times slower, and for each 1/60 s of the film we take the picture
// that was on the screen then. So the film is smooth also on a slow computer. The film ends 14 seconds after the check, at about 1:45. That takes about 15 minutes to record.
import { spawn, execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

// --short: the same loop in about 40 seconds, with one look at images that look the same and one image with questions.
// --quiet: without captions, for somebody who speaks over it. --big: twice as many pixels each way, to zoom in later.
// --check: OUT is a folder. Nothing is filmed, it plays at its own speed, saves a picture with each caption, and says if one lies on a word or a button.
const short = process.argv.includes('--short'), check = process.argv.includes('--check'), quiet = process.argv.includes('--quiet'), big = process.argv.includes('--big') ? 2 : 1, [out, slow = check ? '1' : '8'] = process.argv.slice(2).filter((x) => !x.startsWith('--')), SLOW = Number(slow) * (short ? 1.15 : 1), PORT = 8339, [WIDE, HIGH] = [1920, 1080], MOST = 180, AFTER = short ? 3 : 14;  // seconds of film
if (!out) { console.error('Say where the film goes: node record.mjs OUT.mp4 [slower]'); process.exit(2); }
const browser = (...a) => execFileSync('agent-browser', a, { encoding: 'utf8' }).trim(), wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const loop = spawn('uv', ['run', join(dirname(fileURLToPath(import.meta.url)), 'run.py'), '--no-browser', '--port', PORT, '--slow', slow, ...(short ? ['--short'] : [])], { stdio: ['ignore', 'pipe', 'inherit'] });
try {
  await new Promise((ok, no) => { loop.stdout.once('data', ok); loop.once('exit', () => no(new Error('The loop did not start.'))); });
  browser('open', 'about:blank');
  const tabs = await (await fetch(`http://127.0.0.1:${new URL(browser('get', 'cdp-url')).port}/json`)).json();
  const ws = new WebSocket(tabs.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((ok) => { ws.onopen = ok; });
  if (check) process.exitCode = await captions(ws); else {
  const film = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '60', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  let n = 0, began, last, done = 0, shown;
  const send = (method, params = {}) => ws.send(JSON.stringify({ id: n += 1, method, params }));
  const until = (t) => { while (last && done / 60 * SLOW < t) { film.stdin.write(last); done += 1; } };  // the picture before t stays until t
  ws.onmessage = (m) => {
    const { method, params, result } = JSON.parse(m.data);
    if (result?.result) shown = result.result.value;
    if (result?.data) { got(Buffer.from(result.data, 'base64')); return; }
    if (method !== 'Page.screencastFrame') return;
    send('Page.screencastFrameAck', { sessionId: params.sessionId });
    began ??= params.metadata.timestamp;
    until(params.metadata.timestamp - began);
    last = Buffer.from(params.data, 'base64');
  };
  send('Page.enable');
  send('Emulation.setDeviceMetricsOverride', { width: WIDE, height: HIGH, deviceScaleFactor: big, mobile: false });
  send('Page.navigate', { url: `http://127.0.0.1:${PORT}/loop/${quiet ? '?quiet' : ''}#${short ? 'short' : 'show'}` });
  await wait(1500);
  let got = () => {};  // with --big: one screenshot after the other, as the screencast only has the page's own size
  if (big > 1) (async () => { for (const from = Date.now(); ws.readyState === 1;) { const at = (Date.now() - from) / 1000, shot = await new Promise((ok) => { got = ok; send('Page.captureScreenshot', { format: 'jpeg', quality: 94 }); }); until(at); last = shot; } })();
  else send('Page.startScreencast', { format: 'jpeg', quality: 94, maxWidth: WIDE, maxHeight: HIGH });
  const start = Date.now(), film_ = () => (Date.now() - start) / 1000 / SLOW;
  while (!shown && film_() < MOST) { await wait(1000); send('Runtime.evaluate', { expression: 'document.body.dataset.shown' }); }
  if (shown !== 'yes') console.error(`The check did not come to its end: ${shown || 'it took too long'}`);
  await wait(AFTER * SLOW * 1000);
  ws.close();
  until(film_() * SLOW);
  film.stdin.end();
  await new Promise((ok) => { film.once('exit', ok); });
  console.log(`${Math.round(done / 60)} seconds in ${out}`);
  if (shown !== 'yes') process.exitCode = 1;
  }
} finally {
  loop.kill();
  browser('close');
}

async function captions(ws) {
  let n = 0, last = '', i = 0;
  const ask = (method, params = {}) => new Promise((ok) => { const id = n += 1; ws.addEventListener('message', function on(m) { const r = JSON.parse(m.data); if (r.id === id) { ws.removeEventListener('message', on); ok(r.result); } }); ws.send(JSON.stringify({ id, method, params })); });
  const read = async (what) => (await ask('Runtime.evaluate', { expression: what })).result.value;
  mkdirSync(out, { recursive: true });
  await ask('Emulation.setDeviceMetricsOverride', { width: WIDE, height: HIGH, deviceScaleFactor: 1, mobile: false });
  await ask('Page.navigate', { url: `http://127.0.0.1:${PORT}/loop/${quiet ? '?quiet' : ''}#${short ? 'short' : 'show'}` });
  for (const start = Date.now(); Date.now() - start < MOST * 1000; await wait(100)) {
    const text = await read(`document.querySelector('#caption')?.textContent ?? ''`), shown = await read('document.body?.dataset.shown');
    if (text && text !== last) { await wait(450); const { data } = await ask('Page.captureScreenshot', { format: 'png' }); writeFileSync(join(out, `${short ? 'short' : 'long'}-${String(i += 1).padStart(2, '0')}.png`), Buffer.from(data, 'base64')); console.log(`${i}. ${text}`); }
    last = text;
    if (shown) { console.log(shown === 'yes' ? 'ok' : shown); return shown === 'yes' ? 0 : 1; }
  }
  console.log('It did not come to its end.'); return 1;
}
