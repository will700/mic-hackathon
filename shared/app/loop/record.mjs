// Films the loop, with one check played by the pointer: node shared/app/loop/record.mjs OUT.mp4 [seconds] [how many times slower, 8]
// Needs uv, ffmpeg, agent-browser and Node 22. The page plays 8 times slower, and for each 1/60 s of the film we take the picture
// that was on the screen then. So the film is smooth also on a slow computer. 60 seconds take about 8 minutes.
import { spawn, execFileSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const [, , out, seconds = '60', slow = '8'] = process.argv, SLOW = Number(slow), PORT = 8339, [WIDE, HIGH] = [1440, 810];
if (!out) { console.error('Say where the film goes: node record.mjs OUT.mp4 [seconds] [slower]'); process.exit(2); }
const browser = (...a) => execFileSync('agent-browser', a, { encoding: 'utf8' }).trim(), wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const loop = spawn('uv', ['run', join(dirname(fileURLToPath(import.meta.url)), 'run.py'), '--no-browser', '--port', PORT, '--slow', SLOW], { stdio: ['ignore', 'pipe', 'inherit'] });
try {
  await new Promise((ok, no) => { loop.stdout.once('data', ok); loop.once('exit', () => no(new Error('The loop did not start.'))); });
  browser('open', 'about:blank');
  const tabs = await (await fetch(`http://127.0.0.1:${new URL(browser('get', 'cdp-url')).port}/json`)).json();
  const ws = new WebSocket(tabs.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((ok) => { ws.onopen = ok; });
  const film = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '60', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  let n = 0, began, last, done = 0;
  const send = (method, params = {}) => ws.send(JSON.stringify({ id: n += 1, method, params }));
  const until = (t) => { while (last && done < seconds * 60 && done / 60 * SLOW < t) { film.stdin.write(last); done += 1; } };  // the picture before t stays until t
  ws.onmessage = (m) => {
    const { method, params } = JSON.parse(m.data);
    if (method !== 'Page.screencastFrame') return;
    send('Page.screencastFrameAck', { sessionId: params.sessionId });
    began ??= params.metadata.timestamp;
    until(params.metadata.timestamp - began);
    last = Buffer.from(params.data, 'base64');
  };
  send('Page.enable');
  send('Emulation.setDeviceMetricsOverride', { width: WIDE, height: HIGH, deviceScaleFactor: 1, mobile: false });
  send('Page.navigate', { url: `http://127.0.0.1:${PORT}/loop/#show` });
  await wait(1500);
  send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: WIDE, maxHeight: HIGH });
  await wait(seconds * SLOW * 1000);
  ws.close();
  until(Infinity);
  film.stdin.end();
  await new Promise((ok) => { film.once('exit', ok); });
  console.log(`${done / 60} seconds in ${out}`);
} finally {
  loop.kill();
  browser('close');
}
