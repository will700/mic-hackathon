// Task tab: the challenge in pictures. What we are asked, what we are given, what we make, what we hand in.
// Data: data/_web/fibsem (prep/fibsem.py) and data/_web/task (prep/task.py).
import { h, data, CANDIDATE, TRUTH, LAMELLA_CLASSES } from '../lib.js';

const CSS = `
.tk .prog { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; margin: 4px 0 10px; }
.tk .prog a { display: block; text-decoration: none; padding: 10px 12px 12px; border-radius: var(--radius); background: var(--surface); border: 1px solid var(--line); border-top: 4px solid var(--line); }
.tk .prog a.done { border-top-color: var(--good); }
.tk .prog a.now { border-top-color: #c9a227; }
.tk .prog .st { font-size: 11px; font-weight: 600; letter-spacing: .02em; color: var(--muted); }
.tk .prog .done .st { color: var(--good); }
.tk .prog .now .st { color: #9a7a10; }
.tk .prog b { display: block; font-size: 15px; margin: 2px 0 4px; }
.tk .prog span.d { display: block; font-size: 12px; line-height: 1.35; color: var(--muted); }
.tk .badge { font-size: 12px; font-weight: 600; padding: 2px 8px; border-radius: 99px; align-self: center; }
.tk .badge.done { background: color-mix(in srgb, var(--good) 14%, transparent); color: var(--good); }
.tk .badge.now { background: color-mix(in srgb, #c9a227 18%, transparent); color: #9a7a10; }
.tk .badge.todo { background: var(--bg); color: var(--muted); box-shadow: inset 0 0 0 1px var(--line); }
.tk .did { font-size: 14px; margin: -6px 0 18px; color: var(--muted); max-width: 80ch; }
.tk .did b { color: var(--ink); }
@media (max-width: 760px) {
  .tk .prog { grid-template-columns: 1fr; }
  .tk .prog a { display: grid; grid-template-columns: 6.5em minmax(0, 1fr); gap: 0 10px; border-top-width: 1px; border-left: 4px solid var(--line); }
  .tk .prog a.done { border-left-color: var(--good); border-top-color: var(--line); }
  .tk .prog a.now { border-left-color: #c9a227; border-top-color: var(--line); }
  .tk .prog .st { grid-row: 1 / 3; align-self: center; }
  .tk .prog b { margin: 0; }
}
.tk { max-width: 1080px; }
.tk section { padding: 40px 0; border-top: 1px solid var(--line); }
.tk section:first-of-type { border-top: 0; padding-top: 8px; }
.tk .step { display: flex; align-items: baseline; gap: 12px; margin-bottom: 18px; }
.tk .step b { font-size: 13px; color: var(--muted); font-weight: 500; font-variant-numeric: tabular-nums; }
.tk .step h2 { font-size: 24px; margin: 0; }
.tk .big { font-size: 20px; line-height: 1.4; max-width: 30ch; margin: 0 0 14px; }
.tk .hero { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); gap: 32px; align-items: center; }
.tk .well { cursor: pointer; }
.tk .well canvas { width: 100%; height: auto; }
.tk .chip { position: absolute; left: 10px; top: 10px; padding: 2px 9px; border-radius: 3px; font-size: 13px; font-weight: 500; color: #fff; background: rgba(0,0,0,.55); }
.tk .chip i { display: inline-block; width: 9px; height: 9px; border-radius: 2px; margin-right: 6px; font-style: normal; }
.tk .q { position: absolute; right: 12px; bottom: 6px; font-size: 44px; font-weight: 600; color: #fff; opacity: .9; animation: tkq 1.6s ease-in-out infinite; }
@keyframes tkq { 50% { opacity: .35; } }
.tk .sets { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; }
.tk .sets h3 { font-size: 17px; margin: 12px 0 0; }
.tk .sets .well { aspect-ratio: 1; }
.tk .sets .well canvas { height: 100%; object-fit: cover; }
.tk .kind { color: var(--muted); font-size: 14px; margin: 0 0 10px; }
.tk .stat { display: flex; gap: 18px; margin-bottom: 10px; }
.tk .stat div { font-size: 26px; font-weight: 600; line-height: 1; font-variant-numeric: tabular-nums; }
.tk .stat small { display: block; font-size: 12px; font-weight: 400; color: var(--muted); margin-top: 4px; }
.tk .dots { display: flex; flex-wrap: wrap; gap: 3px; margin: 6px 0 2px; }
.tk .dots i { width: 7px; height: 7px; border-radius: 50%; background: #c9ccc8; }
.tk .dots i.t { background: var(--truth); }
.tk .dots i.x { background: none; box-shadow: inset 0 0 0 1.2px #a3a7a2; }
.tk .key { display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 13px; color: var(--muted); margin-top: 18px; }
.tk .key span { display: inline-flex; align-items: center; gap: 6px; }
.tk .key .dots { margin: 0; }
.tk .flow { display: grid; grid-template-columns: minmax(0,1fr) 56px minmax(0,1.1fr) 56px minmax(0,1fr); align-items: center; }
.tk .fan { position: relative; aspect-ratio: 3 / 2.3; }
.tk .fan canvas { position: absolute; width: 74%; border-radius: 4px; box-shadow: 0 1px 4px rgba(0,0,0,.25); transition: transform .5s; }
.tk .box { border: 1.5px solid var(--ink); border-radius: var(--radius); padding: 16px 18px; background: var(--surface); }
.tk .box h3 { margin-bottom: 10px; }
.tk .box li { list-style: none; margin: 0 0 8px; display: flex; gap: 8px; align-items: baseline; opacity: .25; transition: opacity .4s; }
.tk .box li.on { opacity: 1; }
.tk .box ul { margin: 0; padding: 0; }
.tk .box li span { font-size: 12px; color: var(--muted); }
.tk .arrow { position: relative; height: 2px; background: var(--line); margin: 0 8px; }
.tk .arrow::after { content: ""; position: absolute; right: -2px; top: -5px; border: 6px solid transparent; border-left: 8px solid var(--line); border-right: 0; }
.tk .arrow i { position: absolute; top: -3px; width: 8px; height: 8px; border-radius: 50%; background: var(--ink); animation: tkgo 1.6s linear infinite; }
@keyframes tkgo { from { left: 0; } to { left: calc(100% - 8px); } }
.tk .bars { display: grid; gap: 8px; position: relative; }
.tk .sbar { display: grid; grid-template-columns: 22px minmax(0,1fr) 44px; gap: 8px; align-items: center; font-size: 14px; transition: transform .6s; }
.tk .sbar u { display: block; height: 14px; border-radius: 2px; width: 0; transition: width 1s; text-decoration: none; }
.tk .sbar span { font-variant-numeric: tabular-nums; color: var(--muted); text-align: right; }
.tk .outs { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; }
.tk .outs h3 { font-size: 17px; margin: 14px 0 2px; }
.tk .outs p { color: var(--muted); font-size: 14px; margin: 0; }
.tk .tile { aspect-ratio: 4 / 3; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); padding: 16px; display: flex; flex-direction: column; justify-content: center; overflow: hidden; }
.tk .tile.well { padding: 0; border: 0; background: var(--well); }
.tk .rank { counter-reset: r; }
.tk .queue { display: grid; gap: 6px; }
.tk .qrow { display: grid; grid-template-columns: 40px minmax(0,1fr) auto; gap: 10px; align-items: center; font-size: 14px; opacity: 0; transform: translateX(16px); transition: opacity .4s, transform .4s; }
.tk .qrow.on { opacity: 1; transform: none; }
.tk .qrow img { width: 40px; height: 28px; object-fit: cover; border-radius: 3px; background: var(--well); }
.tk .qrow .tag.bad { background: var(--bad); color: #fff; box-shadow: none; }
.tk .qrow .tag.mid { background: #f1c84b; box-shadow: none; }
.tk .qrow .tag.ok { background: var(--good); color: #fff; box-shadow: none; }
.tk .hand { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)) minmax(0, 1.3fr); gap: 24px; align-items: end; }
.tk .hand div b { display: block; font-size: 28px; line-height: 1.1; font-weight: 600; }
.tk .hand div span { color: var(--muted); font-size: 14px; }
.tk .clock { font-variant-numeric: tabular-nums; }
.tk .rule { margin-top: 22px; font-size: 14px; color: var(--muted); }
.tk .rule b { color: var(--bad); font-weight: 500; }
@media (max-width: 760px) {
  .tk section { padding: 28px 0; }
  .tk .hero, .tk .sets, .tk .outs { grid-template-columns: 1fr; gap: 20px; }
  .tk .sets .well { aspect-ratio: 3 / 2; }
  .tk .flow { grid-template-columns: 1fr; gap: 0; }
  .tk .arrow { width: 2px; height: 36px; margin: 8px auto; }
  .tk .arrow::after { right: auto; left: -5px; top: auto; bottom: -2px; border: 6px solid transparent; border-top: 8px solid var(--line); border-bottom: 0; }
  .tk .arrow i { left: -3px; animation-name: tkdown; }
  @keyframes tkdown { from { top: 0; } to { top: calc(100% - 8px); } }
  .tk .fan { max-width: 320px; margin: 0 auto; width: 100%; }
  .tk .hand { grid-template-columns: 1fr 1fr; }
  .tk .big { font-size: 18px; }
}
`;

const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const load = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(src)); i.src = src; });
const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const pixels = (img, sy = 0, hgt = img.naturalHeight) => {
  const c = document.createElement('canvas'); c.width = img.naturalWidth; c.height = hgt;
  const x = c.getContext('2d'); x.drawImage(img, 0, sy, c.width, hgt, 0, 0, c.width, hgt);
  return x.getImageData(0, 0, c.width, hgt).data;
};

// A canvas that shows the image, optionally with one overlay on top.
function frame(img, W, H) {
  const c = h('canvas', { width: W, height: H });
  const x = c.getContext('2d');
  return { c, draw(over) { x.drawImage(img, 0, 0, W, H); if (over) x.drawImage(over, 0, 0, W, H); } };
}

// Overlay from a class map: every non-background pixel in its colour. colorOf(v) -> [r,g,b] or null.
function overlay(map, W, H, colorOf, alpha = 120) {
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const x = c.getContext('2d'); const d = x.createImageData(W, H);
  for (let i = 0; i < W * H; i++) {
    const col = colorOf(map[i]); if (!col) continue;
    d.data.set([col[0], col[1], col[2], alpha], i * 4);
  }
  x.putImageData(d, 0, 0); return c;
}

export async function mount(root) {
  const timers = [];
  const every = (ms, f) => { f(); if (!still()) timers.push(setInterval(f, ms)); };
  const fib = await data('fibsem/index.json');
  const meta = {};
  for (const s of ['cryoet', 'placenta']) meta[s] = await data(`task/${s}/meta.json`);

  // Lamella: the picture whose four candidates disagree most, so the differences can be seen.
  const LC = LAMELLA_CLASSES.map((c) => (c.color ? hex(c.color) : null));
  let lam = null;
  if (fib) {
    const mean = (c) => Object.values(c.slots).reduce((a, s) => a + s.agree, 0) / 4;
    const c = fib.cases.reduce((a, b) => (mean(b) < mean(a) ? b : a));
    const [img, stack] = await Promise.all([load(`data/fibsem/${c.image}`), load(`data/fibsem/${c.labels}`)]);
    const [W, H] = fib.size;
    const maps = fib.slots.map((_, s) => {
      const px = pixels(stack, s * H, H); const m = new Uint8Array(W * H);
      for (let i = 0; i < m.length; i++) m[i] = Math.round(px[i * 4] / fib.label_scale);
      return m;
    });
    const over = maps.map((m) => overlay(m, W, H, (v) => LC[v], 115));
    // Where the four do not all agree, thickened so thin slivers show at thumbnail size.
    const dis = new Uint8Array(W * H);
    for (let i = 0; i < dis.length; i++) if (maps.some((m) => m[i] !== maps[0][i])) {
      const y = (i / W) | 0, x = i % W;
      for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) {
        const yy = y + dy, xx = x + dx; if (yy >= 0 && yy < H && xx >= 0 && xx < W) dis[yy * W + xx] = 1;
      }
    }
    lam = { c, img, W, H, over, heat: overlay(dis, W, H, (v) => (v ? [201, 55, 44] : null), 210) };
  }

  // 3D sets: one slice with every candidate mask.
  const slices = {};
  for (const s of ['cryoet', 'placenta']) {
    const m = meta[s]; if (!m) continue;
    const img = await load(`data/task/${s}/image.webp`);
    const masks = await Promise.all(m.preds.map((_, i) => load(`data/task/${s}/pred_${i}.png`)));
    const [H, W] = m.size;
    const over = masks.map((mk, i) => {
      const px = pixels(mk); const a = new Uint8Array(W * H);
      for (let j = 0; j < a.length; j++) a[j] = px[j * 4] > 127;
      return overlay(a, W, H, (v) => (v ? hex(CANDIDATE[i % CANDIDATE.length]) : null), 130);
    });
    slices[s] = { img, W, H, over, m };
  }

  // A well that steps through candidates by itself, and on a tap.
  function cycler(src, labels, { showQ = false, ms = 1100 } = {}) {
    const f = frame(src.img, src.W, src.H);
    const chip = h('span', { class: 'chip' });
    let k = 0;
    const show = () => {
      f.draw(src.over[k]);
      chip.replaceChildren(h('i', { style: { background: labels[k].color } }), labels[k].name);
    };
    const well = h('div', { class: 'well', title: 'Tap to step through the candidates' }, f.c, chip, showQ ? h('span', { class: 'q' }, '?') : null);
    well.addEventListener('click', () => { k = (k + 1) % src.over.length; show(); });
    every(ms, () => { show(); k = (k + 1) % src.over.length; });
    return well;
  }

  const slotLabels = ['A', 'B', 'C', 'D'].map((s, i) => ({ name: `Candidate ${s}`, color: CANDIDATE[i] }));
  const dots = (n, truth, cls = '') => h('div', { class: 'dots' }, Array.from({ length: n }, (_, i) => h('i', { class: cls || (i < truth ? 't' : null) })));

  // Progress: what the team has actually done on each step. Update as work lands.
  const STATUS = [
    ['done', 'Done', 'The question', 'Challenge 1.8 chosen (15 Dec).',
      'Picked by all four on 15 Dec.'],
    ['done', 'Done', 'What we are given', 'All 3 datasets downloaded, checked and explored.',
      ['All 236 cases downloaded and checked complete. Each dataset has its own explorer tab. Lamella split into 132 dev and 37 locked holdout images.']],
    ['now', 'In progress', 'What we build', 'Three pillars agreed. About 70 checks tested.',
      ['Design agreed on 15 Dec: image fit, physics and disagreement. About 70 checks tested on all three datasets (', h('a', { href: '#/results' }, 'see Results'), '). Overnight experiments next; the team picks what goes in each pillar at 09:00 on 16 Dec.']],
    ['now', 'Starting', 'What comes out', 'Yoel: mock-up of the review page next.',
      'Nothing built yet. Yoel is making a mock-up of the review page with made-up scores, then the real page and a command-line tool.'],
    ['todo', 'To do', 'What we hand in', 'Due 17 Dec.',
      'Video, summary and code not started.'],
  ];
  const badge = (i) => h('span', { class: `badge ${STATUS[i][0]}` }, STATUS[i][1]);
  const did = (i) => h('p', { class: 'did' }, h('b', {}, 'So far: '), STATUS[i][4]);
  const s0 = h('section', {},
    h('div', { class: 'step' }, h('h2', {}, 'Where we are')),
    h('nav', { class: 'prog', 'aria-label': 'Progress' }, STATUS.map(([cls, st, name, line], i) =>
      h('a', { class: cls, href: '#/task', onclick: (e) => { e.preventDefault(); root.querySelectorAll('.tk > section')[i + 1].scrollIntoView({ block: 'start' }); } },
        h('span', { class: 'st' }, `${i + 1} · ${st}`), h('b', {}, name), h('span', { class: 'd' }, line)))));

  // 1. Asked
  const s1 = h('section', {},
    h('div', { class: 'step' }, h('b', {}, '1'), h('h2', {}, 'The question'), badge(0)),
    did(0),
    h('div', { class: 'hero' },
      lam ? cycler(lam, slotLabels, { showQ: true, ms: 900 }) : h('div', { class: 'note' }, 'Lamella not prepared yet.'),
      h('div', {},
        h('p', { class: 'big' }, 'Programs have coloured in each image several different ways.'),
        h('p', { class: 'big' }, h('b', {}, 'Which one can we trust, without the right answer?')),
        h('p', { class: 'muted' }, 'Set by the Rosalind Franklin Institute, challenge 1.8.'))));

  // 2. Given
  const SETS = [
    { id: 'fibsem', name: 'Lamella', kind: '2D electron microscope images', cases: 169, cands: 4, truth: 169, hidden: 169 },
    { id: 'cryoet', name: 'Vesicles', kind: '3D cryo-electron tomograms, mouse brain', cases: 47, cands: 8, truth: 5 },
    { id: 'placenta', name: 'Placenta', kind: '3D X-ray CT, human placenta', cases: 20, cands: 10, truth: 2 },
  ];
  const s2 = h('section', {},
    h('div', { class: 'step' }, h('b', {}, '2'), h('h2', {}, 'What we are given'), badge(1)),
    did(1),
    h('div', { class: 'sets' }, SETS.map((s) => {
      const src = s.id === 'fibsem' ? lam : slices[s.id];
      const labels = s.id === 'fibsem' ? slotLabels : (src?.m.preds || []).map((_, i, a) => ({ name: `Candidate ${i + 1} of ${a.length}`, color: CANDIDATE[i % CANDIDATE.length] }));
      return h('article', {},
        src ? cycler(src, labels, { ms: 800 }) : h('div', { class: 'well' }),
        h('h3', {}, s.name),
        h('p', { class: 'kind' }, s.kind),
        h('div', { class: 'stat' },
          h('div', {}, s.cases, h('small', {}, s.id === 'fibsem' ? 'images' : 'volumes')),
          h('div', {}, s.cands, h('small', {}, s.id === 'fibsem' ? 'candidates each' : 'candidates each, up to'))),
        dots(s.cases, s.truth),
        s.hidden ? [dots(s.hidden, 0, 'x'), h('small', { class: 'muted' }, `+ ${s.hidden} more we never see: the real test`)] : null);
    })),
    h('div', { class: 'key' },
      h('span', {}, h('span', { class: 'dots' }, h('i', { class: 't' })), 'we have the right answer'),
      h('span', {}, h('span', { class: 'dots' }, h('i', {})), 'no answer'),
      h('span', {}, h('span', { class: 'dots' }, h('i', { class: 'x' })), 'hidden test set')));

  // 3. Make
  const fan = h('div', { class: 'fan' });
  if (lam) lam.over.forEach((o, i) => {
    const f = frame(lam.img, 384, 256); f.draw(o);
    f.c.style.left = `${i * 8}%`; f.c.style.top = `${i * 10}%`;
    fan.append(f.c);
  });
  const checks = [
    ['Image fit', 'does the mask match the picture? Best on lamella'],
    ['Physics', 'does it look like the real object? Works from one mask'],
    ['Disagreement', 'do the other masks say the same? Best on 3D'],
  ].map(([a, b]) => h('li', {}, h('div', {}, a, h('br'), h('span', {}, b))));
  const box = h('div', { class: 'box' }, h('h3', {}, 'Three pillars'), h('ul', {}, checks));
  const scores = lam ? fib.slots.map((s, i) => ({ s, i, v: lam.c.slots[s].agree })) : [];
  const barRows = scores.map(({ s, i }) => h('div', { class: 'sbar' }, h('b', {}, s), h('u', { style: { background: CANDIDATE[i] } }), h('span', {})));
  const bars = h('div', { class: 'bars' }, barRows);
  let ci = 0;
  every(900, () => {
    checks.forEach((c, j) => c.classList.toggle('on', j <= ci % 4)); // light the checks one by one, then score
    const on = ci % 4 === 3 || still();
    const lo = Math.min(...scores.map((x) => x.v)), hi = Math.max(...scores.map((x) => x.v));
    scores.forEach(({ v }, j) => {
      const w = on ? 25 + 75 * (v - lo) / (hi - lo || 1) : 0;
      barRows[j].querySelector('u').style.width = `${w}%`;
      barRows[j].querySelector('span').textContent = on ? (0.5 + 0.5 * (v - lo) / (hi - lo || 1)).toFixed(2) : '';
    });
    ci++;
  });
  if (still()) checks.forEach((c) => c.classList.add('on'));
  const s3 = h('section', {},
    h('div', { class: 'step' }, h('b', {}, '3'), h('h2', {}, 'What we build'), badge(2)),
    did(2),
    h('div', { class: 'flow' },
      h('div', {}, fan, h('p', { class: 'muted', style: { textAlign: 'center', margin: '8px 0 0' } }, 'Image and its candidates')),
      h('div', { class: 'arrow' }, h('i')),
      box,
      h('div', { class: 'arrow' }, h('i')),
      h('div', {}, bars, h('p', { class: 'muted', style: { margin: '10px 0 0', fontSize: '13px' } }, 'A quality score for every candidate. Numbers here are a sketch.'))));

  // 4. Outputs
  // Ranking: bars that sort themselves.
  const rk = lam ? fib.slots.map((s, i) => ({ s, i, v: lam.c.slots[s].agree })) : [];
  const rkRows = rk.map(({ s, i, v }) => h('div', { class: 'sbar' }, h('b', {}, s), h('u', { style: { background: CANDIDATE[i], width: '0%' } }), h('span', {})));
  const rankBox = h('div', { class: 'bars rank' }, rkRows);
  let sorted = false;
  every(1800, () => {
    const rowH = rkRows.length > 1 ? rkRows[1].offsetTop - rkRows[0].offsetTop : 0; // measured, so it holds at any font size
    const lo = Math.min(...rk.map((x) => x.v)), hi = Math.max(...rk.map((x) => x.v));
    const order = [...rk.keys()].sort((a, b) => (sorted ? rk[b].v - rk[a].v : a - b));
    order.forEach((j, pos) => {
      const r = rkRows[j]; const v = rk[j].v;
      r.style.transform = rowH ? `translateY(${(pos - j) * rowH}px)` : '';
      r.querySelector('u').style.width = `${25 + 75 * (v - lo) / (hi - lo || 1)}%`;
      r.querySelector('span').textContent = sorted ? `#${pos + 1}` : '';
    });
    sorted = !sorted || still();
  });
  // Error map: pulse the places where candidates disagree.
  const em = lam ? frame(lam.img, lam.W, lam.H) : null;
  let on = true;
  if (em) every(700, () => { em.draw(on ? lam.heat : null); on = !on || still(); });
  // Review queue: images sorted by how worried we are.
  const q = fib ? [...fib.cases].sort((a, b) => Object.values(a.slots).reduce((s, x) => s + x.agree, 0) - Object.values(b.slots).reduce((s, x) => s + x.agree, 0)) : [];
  const pick = q.length ? [q[0], q[1], q[Math.floor(q.length / 2)], q[q.length - 2], q[q.length - 1]] : [];
  const verdict = [['Redo', 'bad'], ['Expert checks', 'mid'], ['Expert checks', 'mid'], ['Accept', 'ok'], ['Accept', 'ok']];
  const qRows = pick.map((c, i) => h('div', { class: 'qrow' }, h('img', { src: `data/fibsem/${c.thumb}`, alt: '' }), h('span', { class: 'num' }, c.id.replace('img_', 'image ')), h('span', { class: `tag ${verdict[i][1]}` }, verdict[i][0])));
  let qi = 0;
  every(600, () => { const n = qi % (qRows.length + 4); qRows.forEach((r, j) => r.classList.toggle('on', still() || j < n)); qi++; });

  const s4 = h('section', {},
    h('div', { class: 'step' }, h('b', {}, '4'), h('h2', {}, 'What comes out'), badge(3)),
    did(3),
    h('div', { class: 'outs' },
      h('article', {}, h('div', { class: 'tile' }, rankBox), h('h3', {}, 'Score and rank'), h('p', {}, 'Every candidate scored, best first.')),
      h('article', {}, h('div', { class: 'tile well' }, em ? em.c : null), h('h3', {}, 'Map of likely errors'), h('p', {}, 'Where in the image it is probably wrong.')),
      h('article', {}, h('div', { class: 'tile' }, h('div', { class: 'queue' }, qRows)), h('h3', {}, 'Review queue'), h('p', {}, 'What an expert should check first.'))));

  // 5. Hand in
  const DUE = Date.UTC(2026, 11, 18, 4, 59); // 17 Dec, 11:59 PM US Eastern
  const clock = h('b', { class: 'clock' });
  const tick = () => {
    const s = Math.max(0, (DUE - Date.now()) / 1000);
    const d = Math.floor(s / 86400), hh = Math.floor(s / 3600) % 24, mm = Math.floor(s / 60) % 60;
    clock.textContent = s ? `${d ? `${d}d ` : ''}${hh}h ${String(mm).padStart(2, '0')}m` : 'Closed';
  };
  tick(); timers.push(setInterval(tick, 30000));
  const s5 = h('section', {},
    h('div', { class: 'step' }, h('b', {}, '5'), h('h2', {}, 'What we hand in'), badge(4)),
    did(4),
    h('div', { class: 'hand' },
      h('div', {}, h('b', {}, '2 min'), h('span', {}, 'video')),
      h('div', {}, h('b', {}, '1 to 2 pages'), h('span', {}, 'summary')),
      h('div', {}, h('b', {}, 'Code'), h('span', {}, 'open source, on GitHub')),
      h('div', {}, clock, h('span', {}, 'left. Due Thu 17 Dec, 11:59 PM US Eastern (04:59 UK)'))),
    h('p', { class: 'rule' }, h('b', {}, 'Not allowed: '), 'looking up the lamella answers in the public dataset they came from.'));

  root.append(h('style', {}, CSS), h('div', { class: 'page tk' }, s0, s1, s2, s3, s4, s5));
  return { unmount() { timers.forEach(clearInterval); } };
}
