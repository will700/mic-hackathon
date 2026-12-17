// node build.mjs: writes index.html, one scene per section in compositions/ and TIMINGS.md from timeline.json.
// The script's lines are spoken by an AI voice (hyperframes tts, Kokoro-82M, offline), one voice per speaker
// ("voices" in timeline.json), cached in assets/voice/; each section lasts as long as its voice + "beat".
// A row with "placeholder": false keeps its compositions/<id>.html as it is (hand-made).
// Then: hyperframes preview (to watch and edit) or hyperframes render -o out/grounded.mp4.
import { readFileSync, writeFileSync, mkdirSync, copyFileSync, existsSync, readdirSync, rmSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const READ_ALONG = process.argv.includes('--read-along');
const REPO = join(HERE, '..', '..', '..');
const T = JSON.parse(readFileSync(join(HERE, 'timeline.json'), 'utf8'));
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const mmss = s => { const r = Math.round(s); return `${Math.floor(r / 60)}:${String(r % 60).padStart(2, '0')}`; };

// Palette: workspaces/fred/branding/palette.html
const C = { ink: '#1a1a18', paper: '#f7f5ef', ochre: '#bf882c', clay: '#8a5c30', canopy: '#3b5029', grey: '#5b5b55' };

mkdirSync(join(HERE, 'compositions'), { recursive: true });
mkdirSync(join(HERE, 'assets'), { recursive: true });
copyFileSync(join(REPO, 'shared/app/mask_inbox/web/logo.svg'), join(HERE, 'assets/logo.svg'));

// The spoken lines of each part, read from the script note: "### N. ..." headings, "**NAME:** words" lines.
const parts = {};
let part = null;
for (const line of readFileSync(join(REPO, T.script), 'utf8').split(/\r?\n/)) {
  const h = line.match(/^###\s+(\d+)\./); if (h) { part = h[1]; parts[part] = []; continue; }
  if (/^##\s/.test(line)) { part = null; continue; }
  const m = part && line.match(/^\*\*([A-Z][A-Za-z]*):\*\*\s*(.+)$/);
  if (m) parts[part].push({ who: m[1][0] + m[1].slice(1).toLowerCase(), text: m[2].trim(), used: false });
}

const probe = f => { try { return Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim()); } catch { console.warn(`WARNING: ${f} is not a readable film (still being written?)`); return null; } };

// clips.json (in git, Fred): each film's and each voice take's length as last measured, so a computer without the
// films or the voice (or without ffprobe) still writes the same edit. A computer that has the file measures it again.
const LENGTHS_FILE = join(HERE, 'clips.json');
const LENGTHS = existsSync(LENGTHS_FILE) ? JSON.parse(readFileSync(LENGTHS_FILE, 'utf8')) : {};
const missing = new Set();

// The AI voice (Will, 17 Dec): each line as its own .wav, made once and kept (named by a hash of voice, speed and words).
// hyperframes tts needs Python with kokoro-onnx and soundfile: HYPERFRAMES_PYTHON, or ~/.cache/hyperframes/tts-venv.
mkdirSync(join(HERE, 'assets', 'voice'), { recursive: true });
const venv = join(homedir(), '.cache', 'hyperframes', 'tts-venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python');
const ttsEnv = { ...process.env, ...(process.env.HYPERFRAMES_PYTHON || !existsSync(venv) ? {} : { HYPERFRAMES_PYTHON: venv }) };
const LEAD = 0.3, GAP = 0.15; // silence before the first line of a section, and between two lines
let ttsBroken = false;
function speak(text, who, speed = 1) {
  const voice = (T.voices || {})[who] || 'bm_george';
  const f = join(HERE, 'assets', 'voice', createHash('sha1').update(`${voice}|${speed}|${text}`).digest('hex').slice(0, 12) + '.wav');
  if (!existsSync(f) && !ttsBroken) {
    try { execFileSync('hyperframes', ['tts', text, '--voice', voice, '--speed', String(speed), '-o', f], { env: ttsEnv, stdio: 'ignore', shell: process.platform === 'win32' }); }
    catch { ttsBroken = true; console.warn('WARNING: hyperframes tts failed, so no voice: see README.md, "The AI voice"'); }
  }
  const key = 'voice/' + f.split(/[\\/]/).pop(), file = `assets/voice/${f.split(/[\\/]/).pop()}`;
  const len = existsSync(f) ? probe(f) : null;
  if (len) LENGTHS[key] = Math.round(len * 1000) / 1000;
  const known = len ?? LENGTHS[key];
  return known ? { file, len: known } : null;
}
// A real voice wins over the AI one (Yoel, 17 Dec): shared/video/voice/<section>-<n>.wav, n = which sentence of the section, from 0. shared/video/scenes/voice.py makes them from one recording.
const ownTake = (id, i) => { const rel = `assets/voice/own/${id}-${i}.wav`, f = join(REPO, 'shared', 'video', 'voice', `${id}-${i}.wav`), len = existsSync(f) ? probe(f) : null; if (len) { mkdirSync(join(HERE, 'assets', 'voice', 'own'), { recursive: true }); copyFileSync(f, join(HERE, rel)); } return len ? { file: rel, len } : null; };
function voiceRow(picked, speed, id) {
  let at = LEAD; const takes = [];
  for (const [i, l] of picked.entries()) { const v = ownTake(id, i) || speak(l.text, l.who, speed); if (!v) return null; const take = { ...v, at }; l.take = take; takes.push(take); at += v.len + GAP; }
  return { takes, len: at - GAP };
}

let t = 0;
const SAID = new Map(); // the lines of each section, for the teleprompter page
const rows = T.rows.map(r => {
  const pool = parts[r.part] || [];
  const picked = r.lines === 'all' ? pool : r.lines === 'rest' ? pool.filter(l => !l.used) : r.lines.map(i => pool[i]).filter(Boolean);
  picked.forEach(l => (l.used = true)); SAID.set(r.id, picked);
  const voice = picked.map(l => l.text).join(' ');
  const who = [...new Set(picked.map(l => l.who))];
  const base = T.voiceSpeed || 1;
  // a finished part with the speaker's own voice (Will, 17 Dec): its sound is the voice, and the section is as long as the file
  if (r.recorded) { const f = join(REPO, r.recorded), rel = `assets/voice/own/${r.id}-recorded.wav`, len = (existsSync(f) ? probe(f) : null) ?? LENGTHS[`${r.id}-recorded`];
    if (existsSync(f)) { mkdirSync(join(HERE, 'assets', 'voice', 'own'), { recursive: true }); execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', f, '-vn', '-ac', '2', '-ar', '48000', join(HERE, rel)]); LENGTHS[`${r.id}-recorded`] = Math.round(len * 1000) / 1000; }
    const seconds = Math.ceil(len * 10) / 10, row = { ...r, voice: voice || '(no line in the script)', speaker: who.join(', ') || '—', need: len, seconds, start: t, takes: [{ file: rel, len, at: 0 }] };
    t = Math.round((t + seconds) * 10) / 10; return row; }
  let spoken = voiceRow(picked, base, r.id);
  // a section of fixed length (a film): speak a little faster if the voice would overrun it
  if (spoken && r.fixed && spoken.len > r.fixed - 0.2) spoken = voiceRow(picked, Math.min(1.25, Math.round(base * spoken.len / (r.fixed - 0.3) * 100) / 100), r.id) || spoken;
  const need = spoken ? spoken.len : voice.split(/\s+/).filter(Boolean).length / T.wordsPerSecond;
  const seconds = r.fixed ?? Math.round((need + (r.beat ?? 0.6)) * 10) / 10;
  const row = { ...r, voice: voice || '(no line in the script)', speaker: who.length > 2 ? 'All four' : who.join(', ') || '—', need, seconds, start: t, takes: spoken?.takes || [] };
  t = Math.round((t + seconds) * 10) / 10; return row;
});
const total = t;
for (const [p, lines] of Object.entries(parts)) lines.filter(l => !l.used).forEach(l => console.warn(`WARNING: part ${p}, ${l.who}: "${l.text.slice(0, 50)}..." is in no row of timeline.json`));

// A section with no film yet: the cream page, with its "images" (e.g. the name captions) in a grid if it has any.
// No words on screen: the voice carries them (Will, 17 Dec). Image i appears with the section's spoken line i (the names).
function still(r) {
  const id = r.id;
  const imgs = (r.images || []).map(n => fetchFile(n, '.png')).filter(Boolean);
  const cols = imgs.length > 1 ? 2 : 1;
  const tags = imgs.map((f, i) => `      <img id="${id}-i${i}" src="${f}" alt="">`).join('\n');
  return `<!-- made by build.mjs: a section with no film yet (cream page${imgs.length ? ' and its images' : ''}); give its row "clips" or "images" in timeline.json -->
<template>
  <style>
    #${id} { position:absolute; inset:0; background:${C.paper}; }
    #${id} .grid { position:absolute; inset:0; display:grid; grid-template-columns:repeat(${cols}, auto); place-content:center; gap:60px 80px; }
    #${id} img { display:block; max-width:800px; }
  </style>
  <div id="${id}" data-composition-id="${id}" data-width="1920" data-height="1080">
    <div class="grid">
${tags}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
${imgs.map((_, i) => i === 0 ? '' : `    tl.fromTo("#${id}-i${i}", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.inOut" }, ${(r.takes[i]?.at ?? i * 0.6).toFixed(2)});`).filter(Boolean).join('\n')}
    tl.set({}, {}, ${r.seconds});
    window.__timelines["${id}"] = tl;
  </script>
</template>
`;
}

// Real clips (Will, 17 Dec): a row with "clips": ["1c_four_masks", ...] plays those films back to back
// from assets/media/<name>.mp4, sped up (at most MAX_RATE) when together they are longer than the slot, then cut;
// the last one holds its final frame to the end of the slot. On Will's workstation the films are copied in from
// data/_work/video/for-edit/ (made by workspaces/will/video/collect.py); elsewhere put them in assets/media/ by hand.
const MAX_RATE = 1.5;
const FOR_EDIT = join(REPO, 'data', '_work', 'video', 'for-edit');
mkdirSync(join(HERE, 'assets', 'media'), { recursive: true });
// Where the films and pictures come from on Will's workstation: his for-edit folder (any depth) and Yoel's film in the repo.
// The scenes timed to the voice come first (shared/video/scenes/README.md).
const PEOPLE = JSON.parse(readFileSync(join(REPO, 'shared', 'video', 'scenes', 'people.json'), 'utf8'));
const SOURCES = [join(REPO, 'shared', 'video', 'scenes', 'clips'), FOR_EDIT, join(REPO, 'workspaces', 'yoel', 'part3-film'), ...['yoel', 'will', 'fred', 'giorgia'].map(n => join(REPO, 'workspaces', n, 'recording'))];
function find(dir, file) {
  if (!existsSync(dir)) return null;
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    if (e.isFile() && (e.name === file || e.name.replace(/^\d+_/, '') === file)) return join(dir, e.name);
    if (e.isDirectory()) { const hit = find(join(dir, e.name), file); if (hit) return hit; }
  }
  return null;
}
function fetchFile(name, ext, quiet = false) {
  const base = name.split('/').pop() + ext, rel = `assets/media/${base}`, dst = join(HERE, rel);
  for (const src of SOURCES) { const hit = find(src, base); if (hit) { copyFileSync(hit, dst); break; } }
  if (!existsSync(dst)) { if (!quiet) console.warn(`WARNING: ${base} is missing from assets/media/`); return null; }
  return rel;
}
function fetchClip(name) {
  if (!fetchFile(name, '.mp4', true)) { missing.add(name); return LENGTHS[name] ?? null; }
  const len = probe(join(HERE, 'assets', 'media', `${name}.mp4`));
  if (len) LENGTHS[name] = Math.round(len * 1000) / 1000;
  return len ?? LENGTHS[name] ?? null;
}
function media(r) {
  const id = r.id;
  // "name@a-b" plays only seconds a to b of the film (review of 17 Dec: the techniques film stops after the lamella bars)
  // a part somebody recorded: their name and what they do, under their face (Will, 17 Dec). From shared/video/scenes/people.json
  const pl = r.recorded ? PEOPLE.find(p => p[0].startsWith(r.speaker + ' ')) : null;
  const clips = r.clips.map(spec => { const [name, cut] = spec.split('@'); const full = fetchClip(name); if (!full) return null;
    const [a, b] = cut ? cut.split('-').map(Number) : [0, full]; return { name, from: a, len: Math.min(b, full) - a }; }).filter(Boolean);
  const sum = clips.reduce((a, c) => a + c.len, 0);
  const rate = Math.min(MAX_RATE, Math.max(1, sum / r.seconds));
  let at = 0;
  const tags = clips.map((c, i) => {
    const show = Math.min(c.len / rate, r.seconds - at);
    if (show <= 0.05) { console.warn(`WARNING: ${r.label}: ${c.name} does not fit in the slot`); return ''; }
    const last = i === clips.length - 1;
    const slot = last ? r.seconds - at : show; // the last film holds its final frame to the end of the slot (HyperFrames does that itself)
    const tag = `    <video id="${id}-v${i}" class="clip" src="assets/media/${c.name}.mp4" muted playsinline data-start="${at.toFixed(3)}" data-duration="${slot.toFixed(3)}" data-hf-media-start-basis="local"${c.from ? ` data-media-start="${c.from.toFixed(3)}"` : ''}${rate > 1 ? ` data-playback-rate="${rate.toFixed(3)}"` : ''} data-track-index="0" style="z-index:${i + 1}"></video>`;
    at += show; return tag;
  }).join('\n');
  r.rate = rate; r.clipSum = sum;
  return `<!-- made by build.mjs from the row's "clips" in timeline.json (films in assets/media/); change the row, not this file -->
<template>
  <style>
    #${id} { position:absolute; inset:0; background:${C.paper}; font-family:Inter, sans-serif; }
    #${id} .fallback { position:absolute; inset:0; display:flex; flex-direction:column; justify-content:center; padding:0 150px; color:${C.grey}; font-size:40px; }
    #${id} .fallback b { color:${C.ink}; font-size:64px; }
    #${id} video { position:absolute; left:0; top:0; width:1920px; height:1080px; object-fit:contain; }
    #${id} .note { position:absolute; left:80px; bottom:80px; font-size:29px; color:#525252; opacity:0; }
    #${id} .cover { position:absolute; background:${C.paper}; font-size:29px; line-height:1; color:#525252; letter-spacing:-.005em; white-space:nowrap; visibility:hidden; }
    #${id} .cover span { position:absolute; left:5px; top:9px; opacity:0; }
    #${id} .plate { position:absolute; left:40px; top:1004px; background:#fff; border-radius:12px; padding:7px 16px 9px; box-shadow:0 5px 18px rgba(0,0,0,.25); white-space:nowrap; opacity:0; }
    #${id} .plate b { display:block; font-size:26px; font-weight:600; letter-spacing:-.01em; color:${C.ink}; }
    #${id} .plate span { display:block; font-size:20px; color:#525252; margin-top:1px; }
  </style>
  <div id="${id}" data-composition-id="${id}" data-width="1920" data-height="1080">
    <div class="fallback"><b>${esc(r.label)}. ${esc(r.title)}</b><span>Film not on this computer: ${esc(r.clips.join(', '))}</span></div>
${tags}${r.note ? `\n    <div id="${id}-note" class="note" style="z-index:${clips.length + 1}">${esc(r.note.text)}</div>` : ''}${(r.cover || []).map((c, i) => `\n    <div id="${id}-cover${i}" class="cover" style="z-index:${clips.length + 2};left:${c.x}px;top:${c.y}px;width:${c.w}px;height:${c.h}px"><span>${esc(c.text)}</span></div>`).join('')}${pl ? `\n    <div id="${id}-plate" class="plate" style="z-index:${clips.length + 3}"><b>${esc(pl[0])}</b><span>${esc(pl[1])}</span></div>` : ''}
  </div>
  <script>
    // The card shows only while a film is not on this computer (films are too big for git, Fred); a film that loads hides it.
    const fb = document.querySelector("#${id} .fallback");
    document.querySelectorAll("#${id} video").forEach(v => { const hide = () => { fb.style.display = "none"; }; if (v.readyState >= 1) hide(); v.addEventListener("loadedmetadata", hide); });
    const tl = gsap.timeline({ paused: true });${r.note ? `
    tl.fromTo("#${id}-note", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.inOut" }, ${r.note.from ?? 0.3});
    tl.fromTo("#${id}-note", { opacity: 1 }, { opacity: 0, duration: 0.3, ease: "power2.inOut", immediateRender: false }, ${r.note.to ?? r.seconds - 0.4});` : ''}
${(r.cover || []).map((c, i) => `
    tl.set("#${id}-cover${i}", { visibility: "visible" }, ${c.from});
    tl.fromTo("#${id}-cover${i} span", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.inOut" }, ${c.from + 0.15});
    tl.to("#${id}-cover${i} span", { opacity: 0, duration: 0.2, ease: "power2.inOut" }, ${c.to - 0.22});
    tl.set("#${id}-cover${i}", { visibility: "hidden" }, ${c.to});`).join('')}
${pl ? `
    tl.fromTo("#${id}-plate", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.inOut" }, 0.2);` : ''}
    tl.set({}, {}, ${r.seconds});
    window.__timelines["${id}"] = tl;
  </script>
</template>
`;
}

// scene files of sections no longer in timeline.json go
for (const f of readdirSync(join(HERE, 'compositions'))) if (/\.html$/.test(f) && !rows.some(r => `${r.id}.html` === f) && !(T.guide && f === 'hud.html') && f !== 'subtitles.html') rmSync(join(HERE, 'compositions', f));
for (const r of rows) {
  const f = join(HERE, 'compositions', `${r.id}.html`);
  if (r.clips?.length) { if (r.clips.every(n => fetchClip(n.split('@')[0]))) writeFileSync(f, media(r)); else console.warn(`WARNING: ${r.label}: no length known for a clip, ${r.id}.html left as it is`); }
  else if (r.placeholder !== false || !existsSync(f)) writeFileSync(f, still(r));
}

writeFileSync(LENGTHS_FILE, JSON.stringify(Object.fromEntries(Object.entries(LENGTHS).sort()), null, 2) + '\n');
if (missing.size) console.warn(`NOTE: ${missing.size} films are not in assets/media/ on this computer (${[...missing].join(', ')}); their sections show a card in the preview. Get them from Will's for-edit folder.`);

// The guide strip (progress bar, running time) over everything: only with "guide": true in timeline.json.
if (T.guide) {
const ticks = rows.slice(1).map(r => `<div class="tick" style="left:${(r.start / total * 100).toFixed(3)}%"></div>`).join('');
writeFileSync(join(HERE, 'compositions', 'hud.html'), `<!-- made by build.mjs: the guide strip shown over the whole film -->
<template>
  <style>
    #hud { position:absolute; inset:0; pointer-events:none; font-family:Inter, sans-serif; }
    #hud .bar { position:absolute; left:150px; right:150px; bottom:56px; height:8px; background:#e4e0d4; border-radius:4px; overflow:hidden; }
    #hud-fill { position:absolute; inset:0; background:${C.ochre}; transform-origin:left center; }
    #hud .tick { position:absolute; top:0; bottom:0; width:3px; background:${C.paper}; }
    #hud-clock { position:absolute; right:150px; bottom:74px; font-size:28px; color:${C.grey}; font-variant-numeric:tabular-nums; }
    #hud .logo { position:absolute; left:150px; bottom:72px; height:30px; opacity:0.8; }
  </style>
  <div id="hud" data-composition-id="hud" data-width="1920" data-height="1080">
    <img class="logo" src="assets/logo.svg" alt="Grounded">
    <div class="bar"><div id="hud-fill"></div>${ticks}</div>
    <div id="hud-clock">0:00 / ${mmss(total)}</div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#hud-fill", { scaleX: 0 }, { scaleX: 1, duration: ${total}, ease: "none" }, 0);
    const clock = document.getElementById("hud-clock");
    tl.eventCallback("onUpdate", () => { const s = Math.floor(tl.time()); clock.textContent = Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") + " / ${mmss(total)}"; });
    window.__timelines["hud"] = tl;
  </script>
</template>
`);

}

const voices = rows.flatMap(r => r.takes.map((v, i) => `      <audio id="vo-${r.id}-${i}" class="clip" src="${v.file}" data-start="${(r.start + v.at).toFixed(3)}" data-duration="${v.len.toFixed(3)}" data-volume="1" data-track-index="2"></audio>`)).join('\n');
const hosts = rows.map(r => `      <div id="${r.id}" data-composition-id="${r.id}" data-composition-src="compositions/${r.id}.html" data-start="${r.start}" data-duration="${r.seconds}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>`).join('\n');
writeFileSync(join(HERE, 'index.html'), `<!doctype html>
<!-- made by build.mjs from timeline.json: edit timeline.json, then run node build.mjs -->
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      html, body { margin:0; width:1920px; height:1080px; overflow:hidden; background:${C.paper}; }
      #hud { z-index: 10; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${total}" data-width="1920" data-height="1080">
${hosts}
${T.guide ? `      <div id="hud" data-composition-id="hud" data-composition-src="compositions/hud.html" data-start="0" data-duration="${total}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>\n` : ''}${voices}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
`);

// node build.mjs --read-along (Will, 17 Dec): index.html becomes the same film with no voice, each line as a subtitle to
// read out while recording (one root file only: HyperFrames' check fails on two). Plain node build.mjs brings the voice back.
// Same scenes, same times: a line shows from a moment before its voice would start until it would end, with the
// speaker's name, so a recording made against it drops into the edit in place of the AI voice.
// Render: node build.mjs --read-along && hyperframes render -o out/grounded-read-along.mp4 && node build.mjs
// One row per subtitle (Will, 17 Dec): a line is cut at sentence and clause ends, then between words, into chunks of
// at most SUB_CHARS characters, shown one after another, each for its share (by length) of the line's voice.
const SUB_CHARS = 52;
function chunks(text) {
  const out = [];
  for (const piece of text.match(/[^.?!:;,]+[.?!:;,]*/g) || [text]) {
    let cur = '';
    for (const w of piece.trim().split(/\s+/)) {
      if (cur && (cur + ' ' + w).length > SUB_CHARS) { out.push(cur); cur = w; } else cur = cur ? cur + ' ' + w : w;
    }
    if (cur) out.push(cur);
  }
  // join short neighbours back together when they fit on one row
  const merged = [];
  for (const c of out) { const last = merged[merged.length - 1]; if (last && (last + ' ' + c).length <= SUB_CHARS && !/[.?!]$/.test(last)) merged[merged.length - 1] = last + ' ' + c; else merged.push(c); }
  return merged;
}
const subs = rows.flatMap(r => r.takes.flatMap((v, i) => {
  const line = (parts[r.part] || []).find(l => l.take === v);
  const cs = chunks(line?.text ?? ''), total = cs.reduce((n, c) => n + c.length, 0) || 1;
  let t0 = r.start + v.at;
  return cs.map((c, j) => {
    const len = v.len * c.length / total, sub = { id: `sub-${r.id}-${i}-${j}`, who: line?.who ?? r.speaker, text: c, start: j === 0 ? Math.max(0, t0 - 0.4) : t0, end: t0 + len + (j === cs.length - 1 ? 0.15 : 0) };
    t0 += len; return sub;
  });
}));
subs.forEach((s, i) => { if (subs[i + 1] && subs[i + 1].start < s.end) s.end = subs[i + 1].start; });
writeFileSync(join(HERE, 'compositions', 'subtitles.html'), `<!-- made by build.mjs: the spoken lines as subtitles, for read-along.html -->
<template>
  <style>
    #subtitles { position:absolute; inset:0; pointer-events:none; font-family:Inter, sans-serif; }
    #subtitles .sub { position:absolute; left:50%; bottom:110px; transform:translateX(-50%); width:max-content; white-space:nowrap; background:rgba(26,26,24,0.86); color:#f7f5ef; border-radius:22px; padding:22px 40px 26px; font-size:44px; line-height:1.3; text-align:center; }
    #subtitles .who { display:block; font-size:25px; font-weight:700; letter-spacing:0.14em; text-transform:uppercase; color:${C.ochre}; margin-bottom:6px; }
  </style>
  <div id="subtitles" data-composition-id="subtitles" data-width="1920" data-height="1080" data-layout-allow-overlap>
${subs.map(s => `    <div id="${s.id}" class="clip sub" data-start="${s.start.toFixed(3)}" data-duration="${(s.end - s.start).toFixed(3)}" data-track-index="0"><span class="who">${esc(s.who)}</span>${esc(s.text)}</div>`).join('\n')}
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.set({}, {}, ${total});
    window.__timelines["subtitles"] = tl;
  </script>
</template>
`);
if (READ_ALONG) writeFileSync(join(HERE, 'index.html'), readFileSync(join(HERE, 'index.html'), 'utf8')
  .replace('<!-- made by build.mjs from timeline.json: edit timeline.json, then run node build.mjs -->', '<!-- made by build.mjs: the read-along version (node build.mjs --read-along): no voice, the lines as subtitles to read out. Run node build.mjs to get the voiced film back -->')
  .split('\n').filter(l => !l.includes('<audio id="vo-')).join('\n')
  .replace('    </div>\n    <script>', `      <div id="subtitles" data-composition-id="subtitles" data-composition-src="compositions/subtitles.html" data-start="0" data-duration="${total}" data-track-index="3" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index:20"></div>\n    </div>\n    <script>`));

// When each sentence starts and ends inside its section: what shared/video/scenes/ draws its pictures to (Yoel, 17 Dec).
writeFileSync(join(HERE, 'cues.json'), JSON.stringify(Object.fromEntries(rows.map(r => [r.id, { seconds: r.seconds, say: r.takes.map(v => [Math.round(v.at * 1000) / 1000, Math.round((v.at + v.len) * 1000) / 1000]) }])), null, 1) + '\n');

// The same lines for shared/video/teleprompter.html, which opens from disk and so cannot read the script itself (Will, 17 Dec). Parts that are already recorded are left out.
writeFileSync(join(REPO, 'shared', 'video', 'lines.js'), '// Made by workspaces/fred/video/build.mjs from the script note. Do not edit: change the script and run build.mjs.\nwindow.LINES=' + JSON.stringify(rows.filter(r => !r.recorded).map(r => ({ id: r.id, label: r.label, title: r.title, lines: SAID.get(r.id).map(l => ({ who: l.who, text: l.text, at: l.take ? Math.round(l.take.at * 10) / 10 : null })) })), null, 1) + ';\n');

console.log(`${rows.length} sections, ${mmss(total)} in all`);
for (const r of rows) {
  console.log(`${mmss(r.start).padStart(5)}  ${r.label.padEnd(3)} ${String(r.seconds).padStart(3)} s  (voice ${r.need.toFixed(1)} s)  ${r.title}${r.need > r.seconds - 0.4 ? "  <- VOICE TOO LONG FOR SLOT" : ""}${r.rate ? `  [clips ${r.clipSum.toFixed(1)} s${r.rate > 1 ? ` at ${r.rate.toFixed(2)}x` : ''}]` : ''}`);
}

// TIMINGS.md: the current times, for teammates who don't run this.
writeFileSync(join(HERE, 'TIMINGS.md'), [
  '# Video timings (made by build.mjs; do not edit by hand)', '',
  `Words from \`${T.script}\`, spoken by the AI voice (or estimated at ${T.wordsPerSecond} words a second without it), plus a silent hold per section. Total **${mmss(total)}**.`, '',
  '| Time | Length | Section | Speaker | Voice | Picture | Note |', '|---|---|---|---|---|---|---|',
  ...rows.map(r => `| ${mmss(r.start)}–${mmss(r.start + r.seconds)} | ${r.seconds} s | ${r.label}. ${r.title} | ${r.speaker} | ${r.need.toFixed(1)} s | ${r.clips?.length ? r.clips.join(', ').replace(/@/g, ' from ') + (r.rate > 1 ? ` (${r.rate.toFixed(2)}x)` : '') : (r.images?.length ? 'still: ' + r.images.join(', ') : 'cream page')} | ${r.need > r.seconds - 0.4 ? '**voice too long for its slot**' : ''} |`), ''].join('\n'));
