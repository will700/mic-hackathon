// node build.mjs: writes index.html and the placeholder cards in compositions/ from timeline.json.
// A row with "placeholder": false keeps its compositions/<id>.html as it is (hand-made or real media).
// Then: hyperframes preview (to watch and edit) or hyperframes render -o out/placeholder.mp4.
import { readFileSync, writeFileSync, mkdirSync, copyFileSync, existsSync, readdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO = join(HERE, '..', '..', '..');
const T = JSON.parse(readFileSync(join(HERE, 'timeline.json'), 'utf8'));
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const mmss = s => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}`;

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

let t = 0;
const rows = T.rows.map(r => {
  const pool = parts[r.part] || [];
  const picked = r.lines === 'all' ? pool : r.lines === 'rest' ? pool.filter(l => !l.used) : r.lines.map(i => pool[i]).filter(Boolean);
  picked.forEach(l => (l.used = true));
  const voice = picked.map(l => l.text).join(' ');
  const who = [...new Set(picked.map(l => l.who))];
  const need = voice.split(/\s+/).filter(Boolean).length / T.wordsPerSecond;
  const seconds = r.fixed ?? Math.ceil(need + (r.beat ?? 1));
  const row = { ...r, voice: voice || '(no line in the script)', speaker: who.length > 2 ? 'All four' : who.join(', ') || '—', need, seconds, start: t };
  t += seconds; return row;
});
const total = t;
for (const [p, lines] of Object.entries(parts)) lines.filter(l => !l.used).forEach(l => console.warn(`WARNING: part ${p}, ${l.who}: "${l.text.slice(0, 50)}..." is in no row of timeline.json`));

function cardBits(r, tagText) {
  const id = r.id;
  const words = r.voice.split(/\s+/);
  const pace = Math.min(1 / T.wordsPerSecond, (r.seconds - 0.8) / words.length); // squeeze if the line overruns its slot
  const spans = words.map((w, i) => `<span id="${id}-w${i}" class="${id}-w">${esc(w)}</span>`).join(' ');
  const over = r.need > r.seconds - 0.4;
  const tweens = words.map((_, i) => `tl.fromTo("#${id}-w${i}",{opacity:0.35},{opacity:1,duration:0.12,ease:"none"},${(0.4 + i * pace).toFixed(2)});`).join('\n    ');
  const css = `    #${id} { position:absolute; inset:0; background:${C.paper}; color:${C.ink}; font-family:Inter, sans-serif; }
    #${id} .top { position:absolute; left:150px; right:150px; top:110px; display:flex; align-items:baseline; gap:28px; }
    #${id} .chip { background:${C.ochre}; color:${C.ink}; font-weight:900; font-size:44px; padding:6px 20px; border-radius:12px; }
    #${id} .title { font-weight:700; font-size:64px; letter-spacing:-0.02em; flex:1; }
    #${id} .time { font-size:34px; color:${C.grey}; font-variant-numeric:tabular-nums; }
    #${id} .who { position:absolute; left:150px; top:230px; font-size:28px; font-weight:700; letter-spacing:0.14em; text-transform:uppercase; color:${C.clay}; }
    #${id} .voice { position:absolute; left:150px; right:150px; top:290px; font-size:50px; line-height:1.3; font-weight:400; }
    #${id} .meta { position:absolute; left:150px; right:150px; bottom:120px; display:grid; grid-template-columns:150px 1fr; row-gap:10px; font-size:28px; color:${C.grey}; }
    #${id} .meta b { color:${C.canopy}; font-weight:700; }
    #${id} .tag { position:absolute; right:150px; top:232px; font-size:28px; font-weight:700; letter-spacing:0.12em; color:${C.clay}; }`;
  const html = `    <div class="top"><span class="chip">${esc(r.label)}</span><span class="title">${esc(r.title)}</span><span class="time">${mmss(r.start)}–${mmss(r.start + r.seconds)} · ${r.seconds} s</span></div>
    <div class="who">${esc(r.speaker)}</div>
    <div class="tag">${tagText}${over ? ' · LINE TOO LONG FOR SLOT' : ''}</div>
    <div class="voice">${spans}</div>
    <div class="meta"><b>Picture</b><span>${esc(r.picture)}</span><b>From</b><span>${esc(r.source)}</span><b>Status</b><span>${esc(r.status)}</span></div>`;
  return { css, html, tweens };
}
function card(r) {
  const id = r.id, b = cardBits(r, 'PLACEHOLDER');
  return `<!-- placeholder: made by build.mjs from timeline.json; set "placeholder": false on the row before editing this file by hand -->
<template>
  <style>
${b.css}
  </style>
  <div id="${id}" data-composition-id="${id}" data-width="1920" data-height="1080">
${b.html}
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    ${b.tweens}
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
const IN_REPO = [join(REPO, 'workspaces', 'yoel', 'part3-film')];
mkdirSync(join(HERE, 'assets', 'media'), { recursive: true });
const probe = f => { try { return Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim()); } catch { console.warn(`WARNING: ${f} is not a readable film (still being written?)`); return null; } };
// clips.json (in git): each film's length as last measured, so a computer without the films (or without ffprobe)
// still writes the same edit. A computer that has a film measures it again and updates the file.
const LENGTHS_FILE = join(HERE, 'clips.json');
const LENGTHS = existsSync(LENGTHS_FILE) ? JSON.parse(readFileSync(LENGTHS_FILE, 'utf8')) : {};
const missing = new Set();
function fetchClip(name) {
  const dst = join(HERE, 'assets', 'media', `${name}.mp4`);
  const inRepo = IN_REPO.map(d => join(d, `${name}.mp4`)).find(existsSync); // small films that are in git (Yoel's part 3)
  if (inRepo) copyFileSync(inRepo, dst);
  else if (existsSync(FOR_EDIT)) {
    for (const d of readdirSync(FOR_EDIT, { withFileTypes: true }).filter(d => d.isDirectory())) {
      const hit = readdirSync(join(FOR_EDIT, d.name)).find(f => f === `${name}.mp4` || f.replace(/^\d+_/, '') === `${name}.mp4`);
      if (hit) { copyFileSync(join(FOR_EDIT, d.name, hit), dst); break; }
    }
  }
  if (!existsSync(dst)) { missing.add(name); return LENGTHS[name] ?? null; }
  const len = probe(dst);
  if (len) LENGTHS[name] = Math.round(len * 1000) / 1000;
  return len ?? LENGTHS[name] ?? null;
}
function media(r) {
  const id = r.id;
  const clips = r.clips.map(name => ({ name, len: fetchClip(name) })).filter(c => c.len);
  const sum = clips.reduce((a, c) => a + c.len, 0);
  const rate = Math.min(MAX_RATE, Math.max(1, sum / r.seconds));
  let at = 0;
  const tags = clips.map((c, i) => {
    const show = Math.min(c.len / rate, r.seconds - at);
    if (show <= 0.05) { console.warn(`WARNING: ${r.label}: ${c.name} does not fit in the slot`); return ''; }
    const last = i === clips.length - 1;
    const slot = last ? r.seconds - at : show; // the last film holds its final frame to the end of the slot (HyperFrames does that itself)
    const tag = `    <video id="${id}-v${i}" class="clip" src="assets/media/${c.name}.mp4" muted playsinline data-start="${at.toFixed(3)}" data-duration="${slot.toFixed(3)}" data-hf-media-start-basis="local"${rate > 1 ? ` data-playback-rate="${rate.toFixed(3)}"` : ''} data-track-index="0" style="z-index:${i + 1}"></video>`;
    at += show; return tag;
  }).join('\n');
  r.rate = rate; r.clipSum = sum;
  const b = cardBits(r, 'FILM NOT ON THIS COMPUTER');
  return `<!-- made by build.mjs from the row's "clips" in timeline.json (films in assets/media/); change the row, not this file -->
<template>
  <style>
${b.css}
    #${id} .fallback { position:absolute; inset:0; }
    #${id} video { position:absolute; left:0; top:0; width:1920px; height:1080px; object-fit:contain; }
  </style>
  <div id="${id}" data-composition-id="${id}" data-width="1920" data-height="1080">
    <div class="fallback">
${b.html}
    </div>
${tags}
  </div>
  <script>
    // The card shows only while a film is not on this computer (films are too big for git); a film that loads hides it.
    const fb = document.querySelector("#${id} .fallback");
    document.querySelectorAll("#${id} video").forEach(v => { const hide = () => { fb.style.display = "none"; }; if (v.readyState >= 1) hide(); v.addEventListener("loadedmetadata", hide); });
    const tl = gsap.timeline({ paused: true });
    ${b.tweens}
    tl.set({}, {}, ${r.seconds});
    window.__timelines["${id}"] = tl;
  </script>
</template>
`;
}

for (const r of rows) {
  const f = join(HERE, 'compositions', `${r.id}.html`);
  if (r.clips?.length) { if (r.clips.every(n => fetchClip(n))) writeFileSync(f, media(r)); else console.warn(`WARNING: ${r.label}: no length known for a clip, ${r.id}.html left as it is`); }
  else if (r.placeholder !== false || !existsSync(f)) writeFileSync(f, card(r));
}

writeFileSync(LENGTHS_FILE, JSON.stringify(Object.fromEntries(Object.entries(LENGTHS).sort()), null, 2) + '\n');
if (missing.size) console.warn(`NOTE: ${missing.size} films are not in assets/media/ on this computer (${[...missing].join(', ')}); their sections show a card in the preview. Get them from Will's for-edit folder.`);

// The guide strip over everything: progress bar, a tick at each section, the running time.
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
      <div id="hud" data-composition-id="hud" data-composition-src="compositions/hud.html" data-start="0" data-duration="${total}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
`);

console.log(`${rows.length} sections, ${mmss(total)} in all`);
for (const r of rows) {
  console.log(`${mmss(r.start).padStart(5)}  ${r.label.padEnd(3)} ${String(r.seconds).padStart(3)} s  (words need ${r.need.toFixed(1)} s)  ${r.title}${r.need > r.seconds - 0.4 ? "  <- LINE TOO LONG FOR SLOT" : ""}${r.rate ? `  [clips ${r.clipSum.toFixed(1)} s${r.rate > 1 ? ` at ${r.rate.toFixed(2)}x` : ''}]` : ''}`);
}

// TIMINGS.md: the current times, for teammates who don't run this.
writeFileSync(join(HERE, 'TIMINGS.md'), [
  '# Video timings (made by build.mjs; do not edit by hand)', '',
  `Words from \`${T.script}\` at ${T.wordsPerSecond} words a second, plus a silent hold per section. Total **${mmss(total)}**.`, '',
  '| Time | Length | Section | Speaker | Words need | Picture | Note |', '|---|---|---|---|---|---|---|',
  ...rows.map(r => `| ${mmss(r.start)}–${mmss(r.start + r.seconds)} | ${r.seconds} s | ${r.label}. ${r.title} | ${r.speaker} | ${r.need.toFixed(1)} s | ${r.clips?.length ? r.clips.join(', ') + (r.rate > 1 ? ` (${r.rate.toFixed(2)}x)` : '') : 'placeholder'} | ${r.need > r.seconds - 0.4 ? '**line too long for its slot**' : ''} |`), ''].join('\n'));
