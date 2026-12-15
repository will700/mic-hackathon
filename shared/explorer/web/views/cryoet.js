// Vesicles tab: 47 tomograms (3D pictures) of frozen nerve endings, 8 candidate masks each, the truth for 5.
// Files per tomogram (see prep/cryoet.py): img.webp (all slices as tiles of one sheet), mask.u8.gz (one byte per
// voxel, bit i = candidate i), truth.u8.gz (fetched only on "Show answer"). The 3D surfaces are built here from
// the mask volume, so nothing else is downloaded for them.
import { h, data, raw, notBuilt, pct, fix, panZoom, isPhone, CANDIDATE, TRUTH } from '../lib.js';

const DS = 'cryoet';
const Z_STRETCH = 2; // [?] slices are drawn 2 pixels apart: vesicles span about half as many slices as pixels
const HEAT = ['#5c1010', '#8f1d14', '#bd3215', '#e05214', '#f47a12', '#fba420', '#fdd04a', '#ffffff'];

const CSS = `
.ves [hidden] { display: none !important; }
.ves figure { margin: 0; min-width: 0; }
.ves figcaption { display: flex; flex-wrap: wrap; gap: 4px 8px; align-items: center; padding: 6px 2px 4px; font-size: 13px; min-height: 32px; }
.ves figcaption b { font-weight: 600; font-size: 14px; }
.ves .well canvas { cursor: grab; }
.ves input[type="range"] { accent-color: var(--ink); }
.ves .head { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: center; margin: 12px 0 4px; }
.ves .head h2 { margin: 0; }
.ves .grow { flex: 1; }
.ves .group { display: inline-flex; flex-wrap: wrap; gap: 4px; }
.ves .small { font-size: 13px; }
.ves p.small { max-width: 84ch; }
.ves .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--truth); flex: none; }
.ves .rail button > span { display: inline-flex; align-items: center; gap: 6px; }
.ves .key { min-height: 20px; margin: -4px 0 8px; }
.ves .heat i { display: inline-block; width: 10px; height: 10px; }
.ves h3 { margin-top: 28px; }
.ves .well3d { height: min(60vh, 520px); max-width: 900px; }
.ves .well3d canvas { width: 100%; height: 100%; touch-action: none; }
.ves table { font-size: 13px; max-width: 900px; }
.ves th, .ves td { padding: 6px 12px 6px 0; white-space: nowrap; }
.ves tbody th { color: var(--ink); font-weight: 500; }
.ves th.t, .ves td.t { color: var(--truth); }
.ves .grid { width: auto; }
.ves .grid th, .ves .grid td { text-align: center; padding: 6px 8px; }
.ves details { margin: 8px 0; font-size: 13px; max-width: 84ch; }
.ves summary { cursor: pointer; padding: 6px 0; }
.ves details p { margin: 0 0 4px; }
.ves .tools .num { color: var(--ink); min-width: 9ch; }
.ves select { min-width: 0; max-width: 100%; }
.ves dl { margin: 4px 0 0; }
.ves dt { font-weight: 500; margin-top: 6px; }
.ves dd { margin: 0; color: var(--muted); }
.ves .plot { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); max-width: 900px; }
.ves .plot svg { display: block; width: 100%; height: auto; }
.ves .plot.wide svg { min-width: 860px; }
.ves svg text { font: 11px var(--font); fill: var(--muted); }
.ves svg .hit { fill: transparent; cursor: pointer; }
.ves .picked { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; min-height: 44px; margin: 4px 0; }
.ves tr.pick { cursor: pointer; }
@media (max-width: 760px) {
  .ves .head .grow { display: none; }
  .ves .head .group { margin-left: auto; }
  .ves .head .meta { order: 3; flex-basis: 100%; }
  .ves .tools { margin: 8px 0; }
  .ves .tools label { width: 100%; }
  .ves .tools label input, .ves .tools label select { flex: 1; }
}
`;

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
// '#rrggbb' -> the 32 bit value canvas pixel buffers hold (alpha, blue, green, red)
const rgba32 = (hex) => { const n = parseInt(hex.slice(1), 16); return (0xff000000 | ((n & 0xff) << 16) | (n & 0xff00) | (n >> 16)) >>> 0; };
const COL32 = CANDIDATE.map(rgba32), HEAT32 = HEAT.map(rgba32), TRUTH32 = rgba32(TRUTH), WHITE32 = 0xffffffff;
const POP = new Uint8Array(256); // how many bits are set in a byte = how many candidates mark a voxel
for (let i = 1; i < 256; i++) POP[i] = POP[i >> 1] + (i & 1);
const heatIndex = (votes, n) => (n < 2 ? HEAT.length - 1 : Math.round(((votes - 1) / (n - 1)) * (HEAT.length - 1)));
const press = (btn, on) => btn.setAttribute('aria-pressed', String(!!on));
const swatch = (color) => h('span', { class: 'swatch', style: { background: color } });

function svg(tag, attrs = {}, ...kids) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) node.addEventListener(k.slice(2), v); else node.setAttribute(k, v);
  }
  for (const c of kids.flat()) if (c != null && c !== false) node.append(c.nodeType ? c : String(c));
  return node;
}

function ticks(lo, hi, n = 5) {
  const rough = (hi - lo || 1) / n, mag = 10 ** Math.floor(Math.log10(rough));
  const step = [1, 2, 5, 10].map((m) => m * mag).find((s) => s >= rough);
  const out = [];
  for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + step * 1e-6; v += step) out.push(+v.toPrecision(10));
  return out;
}

function loadImage(path) {
  const img = new Image();
  img.src = `data/${DS}/${path}`;
  return img.decode().then(() => img);
}

// A .gz file from the cache as bytes. Some hosts unpack .gz in transit; then the bytes are already the volume.
async function gunzip(path, length) {
  let bytes = await raw(`${DS}/${path}`);
  if (bytes[0] === 0x1f && bytes[1] === 0x8b) {
    bytes = new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  }
  if (bytes.length !== length) throw new Error(`${path}: ${bytes.length} bytes, expected ${length}`);
  return bytes;
}

// Surface nets: one vertex in every 2 x 2 x 2 block of voxels that holds both marked and unmarked ones, joined into
// quads across every marked/unmarked pair of neighbours. occ is sx * sy * sz voxels with an empty layer all round.
const EDGES = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
function surfaceNets(occ, sx, sy, sz) {
  const sxy = sx * sy, step = [1, sx, sxy];
  const ids = new Int32Array(sxy * sz).fill(-1);
  const pos = [], idx = [];
  for (let z = 0; z < sz - 1; z++) {
    for (let y = 0; y < sy - 1; y++) {
      let i = z * sxy + y * sx;
      for (let x = 0; x < sx - 1; x++, i++) {
        const m = occ[i] | (occ[i + 1] << 1) | (occ[i + sx] << 2) | (occ[i + sx + 1] << 3)
          | (occ[i + sxy] << 4) | (occ[i + sxy + 1] << 5) | (occ[i + sxy + sx] << 6) | (occ[i + sxy + sx + 1] << 7);
        if (m === 0 || m === 255) continue;
        let ex = 0, ey = 0, ez = 0, k = 0; // the vertex sits at the mean of the midpoints of the crossed edges
        for (const [a, b] of EDGES) {
          if (((m >> a) ^ (m >> b)) & 1) { ex += (a & 1) + (b & 1); ey += ((a >> 1) & 1) + ((b >> 1) & 1); ez += (a >> 2) + (b >> 2); k++; }
        }
        ids[i] = pos.length / 3;
        pos.push(x + ex / (2 * k), y + ey / (2 * k), z + ez / (2 * k));
        const c = [x, y, z];
        for (let a = 0; a < 3; a++) {
          if (!((m ^ (m >> (1 << a))) & 1)) continue;
          const u = (a + 1) % 3, v = (a + 2) % 3;
          if (!c[u] || !c[v]) continue;
          const p0 = ids[i], p1 = ids[i - step[u]], p2 = ids[i - step[u] - step[v]], p3 = ids[i - step[v]];
          if (m & 1) idx.push(p0, p1, p2, p0, p2, p3); else idx.push(p0, p2, p1, p0, p3, p2);
        }
      }
    }
  }
  return { pos, idx };
}

export async function mount(root, params = []) {
  const ix = await data(`${DS}/index.json`);
  if (!ix) { root.append(notBuilt('Vesicles', 'cryoet.py')); return; }
  const T = ix.tile, TT = T * T, COLS = ix.cols;
  const CANVAS = 2 * T; // drawing size of a pane, so the picture stays smooth when the pane is wider than a tile
  const cases = ix.cases;
  const byId = new Map(cases.map((c, i) => [c.id, i]));
  const withTruth = cases.filter((c) => c.has_truth);
  const maxCand = Math.max(...cases.map((c) => c.preds.length));
  const cleanup = [];
  let dead = false;

  const st = { index: -1, z: 0, opacity: 0.6, diff: false, shown: false, all: false, on3d: new Set([0]) };
  const view = { k: 1, x: 0, y: 0 };
  let cur = null;      // { c, img, vol, truth } of the tomogram on screen
  let loadToken = 0;
  const open = (id) => { location.hash = `#/${DS}/${id}`; };

  // ---------- rail ----------
  const railButtons = cases.map((c) => h('button', { onclick: () => open(c.id), title: c.has_truth ? 'The answer is known for this one' : null },
    h('img', { src: `data/${DS}/${c.thumb}`, alt: '', loading: 'lazy' }),
    h('span', {}, c.id, c.has_truth && h('span', { class: 'dot' }))));
  const rail = h('nav', { class: 'rail', 'aria-label': 'Tomograms' }, railButtons);

  // ---------- line-up ----------
  const kinds = [{ kind: 'img' }, ...Array.from({ length: maxCand }, (_, i) => ({ kind: 'cand', i })), { kind: 'votes' }, { kind: 'truth' }];
  const panes = kinds.map((p) => {
    const canvas = h('canvas', { width: CANVAS, height: CANVAS });
    const cap = h('figcaption');
    const fig = h('figure', {}, h('div', { class: 'well' }, canvas), cap);
    cleanup.push(panZoom(canvas, view, { W: T, H: T, onChange: draw }));
    return { ...p, canvas, ctx: canvas.getContext('2d'), cap, fig, over: Object.assign(document.createElement('canvas'), { width: T, height: T }) };
  });
  const lineup = h('div', { class: 'lineup' }, panes.map((p) => p.fig));

  function draw() {
    for (const p of panes) {
      if (p.fig.hidden) continue;
      const g = p.ctx;
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.clearRect(0, 0, CANVAS, CANVAS);
      if (!cur) continue;
      const s = (CANVAS / T) * view.k;
      g.setTransform(s, 0, 0, s, -view.x * s, -view.y * s);
      g.imageSmoothingEnabled = true;
      g.drawImage(cur.img, (st.z % COLS) * T, Math.floor(st.z / COLS) * T, T, T, 0, 0, T, T);
      if (p.kind === 'img') continue;
      g.imageSmoothingEnabled = false; // marks stay crisp
      g.globalAlpha = st.opacity;
      g.drawImage(p.over, 0, 0);
      g.globalAlpha = 1;
    }
  }

  // Colour the marks of the current slice into each pane's overlay.
  function paint() {
    if (!cur) return;
    const n = cur.c.preds.length, every = (1 << n) - 1;
    const m = cur.vol.subarray(st.z * TT, (st.z + 1) * TT);
    const t = st.shown && cur.truth ? cur.truth.subarray(st.z * TT, (st.z + 1) * TT) : null;
    for (const p of panes) {
      if (p.kind === 'img' || p.fig.hidden) continue;
      const buf = new Uint32Array(TT);
      if (p.kind === 'cand') {
        const bit = 1 << p.i, col = COL32[p.i];
        for (let i = 0; i < TT; i++) {
          const on = m[i] & bit;
          if (t) { // against the truth: blue = missed; with differences on, right marks are hidden
            if (on) { if (!st.diff || !t[i]) buf[i] = col; } else if (t[i]) buf[i] = TRUTH32;
          } else if (st.diff) { // against the other candidates: white = at least half mark it, this one does not
            if (on) { if (m[i] !== every) buf[i] = col; } else if (POP[m[i]] * 2 >= n) buf[i] = WHITE32;
          } else if (on) buf[i] = col;
        }
      } else if (p.kind === 'votes') {
        for (let i = 0; i < TT; i++) { const v = POP[m[i]]; if (v && !(st.diff && v === n)) buf[i] = HEAT32[heatIndex(v, n)]; }
      } else if (t) {
        for (let i = 0; i < TT; i++) if (t[i]) buf[i] = TRUTH32;
      }
      p.over.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(buf.buffer), T, T), 0, 0);
    }
    draw();
  }

  // ---------- controls ----------
  const slider = h('input', { type: 'range', min: 0, max: 0, step: 1, value: 0, oninput: (e) => setSlice(+e.target.value) });
  const sliceNote = h('span', { class: 'num' });
  const opacity = h('input', { type: 'range', min: 0, max: 1, step: 0.05, value: st.opacity, oninput: (e) => { st.opacity = +e.target.value; draw(); } });
  const diffBtn = h('button', { class: 'btn', onclick: () => { st.diff = !st.diff; syncAnswer(); paint(); } }, 'Differences');
  const zoomBtn = h('button', { class: 'btn', onclick: zoomToMarks }, 'Zoom in');
  const showBtn = h('button', { class: 'btn', onclick: toggleAnswer }, 'Show answer');
  const prevBtn = h('button', { class: 'btn', onclick: () => open(cases[clamp(st.index - 1, 0, cases.length - 1)].id) }, 'Previous');
  const nextBtn = h('button', { class: 'btn', onclick: () => open(cases[clamp(st.index + 1, 0, cases.length - 1)].id) }, 'Next');
  const key = h('p', { class: 'muted small key' });
  const title = h('h2');
  const meta = h('span', { class: 'muted small meta' });

  function setSlice(z) {
    if (!cur) return;
    st.z = clamp(z, 0, cur.c.slices - 1);
    slider.value = slider3.value = st.z;
    const c = cur.c, first = st.z * c.stride + 1, last = Math.min(c.raw_slices, first + c.stride - 1);
    sliceNote.textContent = `${c.stride > 1 ? `${first} to ${last}` : first} of ${c.raw_slices}`;
    paint();
    updatePlane();
  }

  // panZoom has no call for a view set from code. A wheel event with no movement makes it clamp the view, switch
  // one-finger dragging between panning and page scrolling, and redraw.
  function applyView() {
    const p = panes.find((q) => q.canvas.offsetWidth);
    if (!p) { draw(); return; }
    const r = p.canvas.getBoundingClientRect();
    p.canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: 0, clientX: r.left + r.width / 2, clientY: r.top + r.height / 2, cancelable: true }));
  }
  // Three times closer, centred on the middle of what at least half of the candidates mark in this slice.
  function zoomToMarks() {
    if (!cur) return;
    const n = cur.c.preds.length, m = cur.vol.subarray(st.z * TT, (st.z + 1) * TT);
    const xs = [], ys = [];
    for (let i = 0; i < TT; i++) if (POP[m[i]] * 2 >= n) { xs.push(i % T); ys.push((i - (i % T)) / T); }
    const middle = (a) => a.sort((p, q) => p - q)[a.length >> 1];
    view.k = xs.length ? 3 : 1;
    view.x = xs.length ? middle(xs) - T / 6 : 0;
    view.y = xs.length ? middle(ys) - T / 6 : 0;
    applyView();
  }

  async function toggleAnswer() {
    if (!cur || !cur.c.has_truth) return;
    st.shown = !st.shown;
    if (st.shown && !cur.truth) {
      const c = cur.c, token = loadToken;
      const truth = await gunzip(`${c.id}/truth.u8.gz`, c.slices * TT);
      if (token !== loadToken || dead) return;
      cur.truth = truth;
    }
    syncAnswer();
    paint();
    sync3d();
  }

  // Everything that depends on which tomogram is open and whether its answer is shown.
  function syncAnswer() {
    if (!cur) return;
    const c = cur.c, n = c.preds.length, shown = st.shown && !!cur.truth;
    press(diffBtn, st.diff);
    press(showBtn, shown);
    showBtn.hidden = !c.has_truth;
    showBtn.textContent = shown ? 'Hide answer' : 'Show answer';
    key.textContent = shown
      ? `Blue: the truth marks it, the candidate does not.${st.diff ? ' Colour: the candidate marks it, the truth does not. Right marks are hidden.' : ''}`
      : st.diff ? 'Only where the candidates disagree. Colour: this candidate marks it, not all others do. White: at least half of the candidates mark it, this one does not.' : '';
    for (const p of panes) {
      p.fig.hidden = (p.kind === 'cand' && p.i >= n) || (p.kind === 'truth' && !shown);
      if (p.kind === 'img') p.cap.replaceChildren(h('b', {}, 'Picture'), h('span', { class: 'muted' }, 'dark rings are vesicles'));
      if (p.kind === 'truth') p.cap.replaceChildren(swatch(TRUTH), h('b', {}, 'Truth'), h('span', { class: 'muted' }, 'marked by a person'));
      if (p.kind === 'votes') {
        p.cap.replaceChildren(h('b', {}, 'How many mark it'), h('span', { class: 'heat muted' }, '1 ',
          Array.from({ length: n }, (_, v) => h('i', { style: { background: HEAT[heatIndex(v + 1, n)] } })), ` ${n}`));
      }
      if (p.kind === 'cand' && p.i < n) {
        p.cap.replaceChildren(swatch(CANDIDATE[p.i]), h('b', {}, `Candidate ${p.i + 1}`));
        if (shown) p.cap.append(h('span', { class: 'tag truth num' }, `Dice ${fix(c.cand[p.i].t.dice, 3)}`));
      }
    }
    truthNote.hidden = !shown;
    renderNumbers();
  }

  // ---------- numbers under the line-up ----------
  const COLUMNS = [
    ['Agreement', (k) => fix(k.agree, 3), 'Average overlap (Dice) with the other candidates. Dice runs from 0, nothing shared, to 1, identical: twice the shared volume divided by the two volumes added up.'],
    ['Volume', (k) => `${fix(k.frac, 2)}%`, 'Share of the whole tomogram the candidate marks.'],
    ['Specks', (k) => k.specks, `Loose bits smaller than ${ix.thresholds.speck} voxels (a voxel is a 3D pixel).`],
    ['Vesicles', (k) => k.ves, 'Separate blobs left once every closed ring is filled in. Vesicles that touch count as one.'],
    ['Diameter', (k) => (k.dia == null ? 'n/a' : `${fix(k.dia, 0)} px`), 'Width of the typical vesicle at its widest slice, in pixels. The files do not say how big a pixel is. If a vesicle is about 40 nm across, a pixel is about 1.5 nm. [?]'],
    ['Closed rings', (k) => pct(k.closed), 'In a slice a vesicle should be a full ring. This is the share of ring pieces that close into a loop; the rest are open arcs.'],
    ['Roundness', (k) => fix(k.round, 2), 'How close the closed rings are to a circle: 1 is a perfect circle.'],
  ];
  const TRUE_COLUMNS = [
    ['True Dice', (t) => fix(t.dice, 3), 'Overlap with the truth, the score we want to predict.'],
    ['Right', (t) => pct(t.prec), 'Share of the candidate\'s marks that the truth also marks.'],
    ['Found', (t) => pct(t.rec), 'Share of the truth that the candidate marks.'],
  ];
  const numbers = h('div');
  function renderNumbers() {
    const c = cur.c, n = c.preds.length, shown = st.shown && !!cur.truth;
    const name = (i) => h('th', {}, swatch(CANDIDATE[i]), `${i + 1}`);
    const table = h('table', {},
      h('thead', {}, h('tr', {}, h('th', {}, 'Candidate'), COLUMNS.map(([label]) => h('th', { class: 'num' }, label)),
        shown && TRUE_COLUMNS.map(([label]) => h('th', { class: 'num t' }, label)))),
      h('tbody', {},
        c.cand.map((k, i) => h('tr', {}, name(i), COLUMNS.map(([, f]) => h('td', { class: 'num' }, f(k))),
          shown && TRUE_COLUMNS.map(([, f]) => h('td', { class: 'num t' }, f(k.t))))),
        shown && h('tr', {}, h('th', { class: 't' }, swatch(TRUTH), 'Truth'),
          COLUMNS.map(([label, f]) => h('td', { class: 'num t' }, label === 'Agreement' ? '' : f(c.truth))), TRUE_COLUMNS.map(() => h('td')))));
    const flat = c.dice.flatMap((row, i) => row.filter((_, j) => j !== i));
    const lo = Math.min(...flat), hi = Math.max(...flat);
    const shade = (v) => ({ background: `rgba(22, 24, 26, ${fix(0.04 + 0.26 * ((v - lo) / (hi - lo || 1)), 3)})` });
    const grid = h('table', { class: 'grid' },
      h('thead', {}, h('tr', {}, h('th'), c.cand.map((_, j) => name(j)), shown && h('th', { class: 't' }, 'Truth'))),
      h('tbody', {}, c.cand.map((k, i) => h('tr', {}, name(i),
        c.dice[i].map((v, j) => (i === j ? h('td') : h('td', { class: 'num', style: shade(v) }, fix(v, 2)))),
        shown && h('td', { class: 'num t' }, fix(k.t.dice, 2))))));
    numbers.replaceChildren(
      h('h3', {}, 'Numbers that need no answer'),
      h('div', { class: 'scroll-x' }, table),
      h('details', {}, h('summary', {}, 'What the columns mean'),
        h('dl', {}, [...COLUMNS, ...(shown ? TRUE_COLUMNS : [])].flatMap(([label, , text]) => [h('dt', {}, label), h('dd', {}, text)]))),
      h('h3', {}, 'How much each pair of candidates overlaps'),
      h('p', { class: 'muted small' }, 'Dice between every two candidates. Darker means more alike.'),
      h('div', { class: 'scroll-x' }, grid));
  }

  // ---------- 3D ----------
  let g3 = null; // { THREE, renderer, scene, camera, controls, tile, tex, plane, box, surfaces: Map, observer }
  let frame = 0;
  const well3d = h('div', { class: 'well well3d' });
  const show3dBtn = h('button', { class: 'btn', onclick: open3d }, 'Show 3D');
  const slider3 = h('input', { type: 'range', min: 0, max: 0, step: 1, value: 0, oninput: (e) => setSlice(+e.target.value) });
  const toggles = Array.from({ length: maxCand }, (_, i) => h('button', { class: 'btn', onclick: () => { st.on3d.has(i) ? st.on3d.delete(i) : st.on3d.add(i); sync3d(); } }, swatch(CANDIDATE[i]), `${i + 1}`));
  const truthNote = h('span', { class: 'small', hidden: true }, swatch(TRUTH), 'Truth');
  const tools3d = h('div', { class: 'tools', hidden: true }, h('span', { class: 'group' }, toggles), truthNote, h('label', {}, 'Slice', slider3));
  const section3d = h('section', {},
    h('h3', {}, 'In 3D'),
    h('p', { class: 'muted small' }, 'Each candidate as a surface, with the current slice as a grey sheet. Drag to turn, scroll or pinch to zoom. Surfaces hide one another, so switch them on one or two at a time. They are built on a coarser grid, so thin shells look thicker than they are. Slices are drawn 2 pixels apart, which makes the vesicles come out round. [?]'),
    show3dBtn, tools3d, well3d);
  well3d.hidden = true;

  const render3d = () => { if (g3 && !frame) frame = requestAnimationFrame(() => { frame = 0; if (g3) g3.renderer.render(g3.scene, g3.camera); }); };

  async function open3d() {
    if (g3 || dead) return;
    show3dBtn.disabled = true;
    const [THREE, { OrbitControls }] = await Promise.all([import('three'), import('three/addons/controls/OrbitControls.js')]);
    if (dead || g3) return;
    show3dBtn.hidden = true; tools3d.hidden = false; well3d.hidden = false;
    const canvas = h('canvas');
    well3d.replaceChildren(canvas);
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0a0b0c);
    const camera = new THREE.PerspectiveCamera(35, 1, 10, 6000);
    camera.add(new THREE.DirectionalLight(0xffffff, 2.4)); // the light travels with the viewer
    scene.add(camera, new THREE.HemisphereLight(0xffffff, 0x30343a, 1.4));
    const controls = new OrbitControls(camera, canvas);
    controls.addEventListener('change', render3d);
    const tile = Object.assign(document.createElement('canvas'), { width: T, height: T });
    const tex = new THREE.CanvasTexture(tile);
    tex.colorSpace = THREE.SRGBColorSpace;
    const plane = new THREE.Mesh(new THREE.PlaneGeometry(2 * T, 2 * T), new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }));
    scene.add(plane);
    const observer = new ResizeObserver(() => {
      const w = well3d.clientWidth, hgt = well3d.clientHeight;
      if (!w || !hgt) return;
      renderer.setSize(w, hgt, false);
      camera.aspect = w / hgt;
      camera.updateProjectionMatrix();
      render3d();
    });
    observer.observe(well3d);
    g3 = { THREE, renderer, scene, camera, controls, tile, tex, plane, box: null, surfaces: new Map(), observer };
    newCase3d();
  }

  const drop = (mesh) => { g3.scene.remove(mesh); mesh.geometry.dispose(); mesh.material.dispose(); };

  // A new tomogram: new outline box, camera back to the start, old surfaces gone.
  function newCase3d() {
    if (!g3 || !cur) return;
    const { THREE } = g3;
    for (const mesh of g3.surfaces.values()) drop(mesh);
    g3.surfaces.clear();
    if (g3.box) drop(g3.box);
    const depth = cur.c.raw_slices * Z_STRETCH;
    const edges = new THREE.BoxGeometry(2 * T, 2 * T, depth);
    g3.box = new THREE.LineSegments(new THREE.EdgesGeometry(edges), new THREE.LineBasicMaterial({ color: 0x5a6066 }));
    edges.dispose();
    g3.scene.add(g3.box);
    const reach = Math.hypot(2 * T, 2 * T, depth) / 2 / Math.sin((35 * Math.PI) / 360);
    const aspect = well3d.clientWidth / (well3d.clientHeight || 1) || 1;   // a tall pane needs more distance
    g3.camera.position.set(0.3, -0.62, 0.72).normalize().multiplyScalar((reach * 0.8) / Math.min(1, aspect)); // from the front, tilted, as the slices are seen
    g3.controls.target.set(0, 0, 0);
    g3.controls.update();
    updatePlane();
    sync3d();
  }

  // Scene position of a raw slice number. The picture's y runs down, the scene's up.
  const sceneZ = (rawZ) => (rawZ - (cur.c.raw_slices - 1) / 2) * Z_STRETCH;

  function updatePlane() {
    if (!g3 || !cur) return;
    const c = cur.c;
    g3.tile.getContext('2d').drawImage(cur.img, (st.z % COLS) * T, Math.floor(st.z / COLS) * T, T, T, 0, 0, T, T);
    g3.tex.needsUpdate = true;
    g3.plane.position.z = sceneZ(st.z * c.stride + (c.stride - 1) / 2);
    render3d();
  }

  // The surface of one bit of a volume: pool to 4 x 4 pixels and about 2 raw slices a voxel, then surface nets.
  function surface(vol, bit, color) {
    const { THREE } = g3, c = cur.c;
    const zp = c.stride === 1 ? 2 : 1, nz = Math.ceil(c.slices / zp), nx = T / 2;
    const sx = nx + 2, sxy = sx * sx;
    const occ = new Uint8Array(sxy * (nz + 2));
    for (let z = 0, i = 0; z < c.slices; z++) {
      const oz = (Math.floor(z / zp) + 1) * sxy;
      for (let y = 0; y < T; y++) {
        const oy = oz + ((y >> 1) + 1) * sx + 1;
        for (let x = 0; x < T; x++, i++) if (vol[i] & bit) occ[oy + (x >> 1)] = 1;
      }
    }
    const { pos, idx } = surfaceNets(occ, sx, sx, nz + 2);
    const out = new Float32Array(pos.length);
    const perVoxel = c.stride * zp;
    for (let i = 0; i < pos.length; i += 3) { // voxel index (minus the empty layer) -> raw pixels -> scene
      out[i] = (pos[i] - 0.5) * 4 - 0.5 - (T - 0.5);
      out[i + 1] = T - 0.5 - ((pos[i + 1] - 0.5) * 4 - 0.5);
      out[i + 2] = sceneZ((pos[i + 2] - 0.5) * perVoxel - 0.5);
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(out, 3));
    geometry.setIndex(new THREE.BufferAttribute(new Uint32Array(idx), 1));
    geometry.computeVertexNormals();
    return new THREE.Mesh(geometry, new THREE.MeshLambertMaterial({ color, side: THREE.DoubleSide }));
  }

  // Build the surfaces that are switched on and not there yet, remove the ones switched off.
  function sync3d() {
    const n = cur ? cur.c.preds.length : 0;
    toggles.forEach((b, i) => { b.hidden = i >= n; press(b, st.on3d.has(i)); });
    if (!g3 || !cur) return;
    const want = new Map();
    for (const i of st.on3d) if (i < n) want.set(`c${i}`, () => surface(cur.vol, 1 << i, CANDIDATE[i]));
    if (st.shown && cur.truth) want.set('truth', () => surface(cur.truth, 1, TRUTH));
    for (const [name, mesh] of g3.surfaces) if (!want.has(name)) { drop(mesh); g3.surfaces.delete(name); }
    for (const [name, build] of want) {
      if (g3.surfaces.has(name)) continue;
      const mesh = build();
      g3.surfaces.set(name, mesh);
      g3.scene.add(mesh);
    }
    render3d();
  }

  // ---------- one tomogram ----------
  const caseView = h('div', {},
    h('div', { class: 'head' }, title, meta, h('span', { class: 'grow' }), h('span', { class: 'group' }, prevBtn, nextBtn)),
    h('details', { open: !isPhone() }, h('summary', {}, 'What am I looking at?'),
      h('p', { class: 'muted' }, 'A tomogram is a 3D picture of a frozen nerve ending, shown one slice at a time. The dark rings are synaptic vesicles, small bubbles that all have about the same size. Each candidate marks what it takes for the skin of a vesicle, so good marks are thin closed rings sitting on the dark circles. Look for gaps in rings, rings that are too thick, vesicles left out and loose specks.')),
    h('div', { class: 'tools' }, h('label', {}, 'Slice', slider, sliceNote)),
    h('div', { class: 'tools' }, h('label', {}, 'Marks', opacity), diffBtn, zoomBtn, showBtn),
    key, lineup,
    h('p', { class: 'muted small' }, 'Scroll or pinch to zoom, drag to move, double click or double tap for the whole slice. All panes move together.'),
    section3d, numbers);

  async function load(c) {
    const token = ++loadToken;
    cur = null;
    st.shown = false;
    title.textContent = `Tomogram ${c.id}`;
    meta.textContent = `${c.raw_slices} slices of 512 x 512 pixels, shown at half size`
      + (c.stride > 1 ? ` and ${c.stride} slices at a time` : '') + (c.has_truth ? '. The answer is known for this one.' : '.');
    prevBtn.disabled = st.index === 0; nextBtn.disabled = st.index === cases.length - 1;
    draw();
    const [img, vol] = await Promise.all([loadImage(`${c.id}/img.webp`), gunzip(`${c.id}/mask.u8.gz`, c.slices * TT)]);
    if (token !== loadToken || dead) return;
    cur = { c, img, vol, truth: null };
    slider.max = slider3.max = c.slices - 1;
    view.k = 1; view.x = view.y = 0;
    syncAnswer();
    setSlice(c.z0);
    if (isPhone()) applyView(); else zoomToMarks(); // on a phone a zoomed pane would catch the finger that scrolls the page
    newCase3d();
    if (!g3 && !isPhone()) open3d();
  }

  // ---------- across all tomograms ----------
  const allView = h('div', { hidden: true });
  let allBuilt = false;
  function buildAll() {
    if (allBuilt) return;
    allBuilt = true;
    const points = withTruth.flatMap((c, t) => c.cand.map((k, i) => ({ c, t, i, k })));
    const picked = h('div', { class: 'picked small' });
    // what was tapped, in words, with a way to open it; shown right under the plot that was tapped
    const pick = (c, text, plotEl) => {
      picked.replaceChildren(h('span', {}, text), h('button', { class: 'btn', onclick: () => open(c.id) }, `Open tomogram ${c.id}`));
      plotEl.after(picked);
    };

    // 1. does a truth-free number predict the true score?
    const signals = ix.signals;
    const select = h('select', { onchange: () => plot() }, signals.map((s) => h('option', { value: s.key }, s.name)));
    const plotBox = h('div', { class: 'plot' });
    const verdict = h('p', { class: 'small' });
    const SHAPES = [ // one marker shape per tomogram
      (x, y, r) => svg('circle', { cx: x, cy: y, r }),
      (x, y, r) => svg('rect', { x: x - r, y: y - r, width: 2 * r, height: 2 * r }),
      (x, y, r) => svg('path', { d: `M${x},${y - 1.3 * r}L${x + 1.2 * r},${y + r}L${x - 1.2 * r},${y + r}Z` }),
      (x, y, r) => svg('path', { d: `M${x},${y - 1.4 * r}L${x + 1.4 * r},${y}L${x},${y + 1.4 * r}L${x - 1.4 * r},${y}Z` }),
      (x, y, r) => svg('path', { d: `M${x},${y + 1.3 * r}L${x + 1.2 * r},${y - r}L${x - 1.2 * r},${y - r}Z` }),
    ];
    function plot() {
      const s = signals.find((q) => q.key === select.value);
      const pts = points.filter((p) => p.k[s.key] != null);
      const W = isPhone() ? 358 : 640, H = isPhone() ? 320 : 380, L = 44, R = 12, Tp = 14, B = 44; // drawn at the size it is shown, so the labels stay readable
      const xs = pts.map((p) => p.k[s.key]), ys = pts.map((p) => p.k.t.dice);
      const pad = (lo, hi) => { const d = (hi - lo || 1) * 0.08; return [lo - d, hi + d]; };
      const [x0, x1] = pad(Math.min(...xs), Math.max(...xs)), [y0, y1] = pad(Math.min(...ys), Math.max(...ys));
      const X = (v) => L + ((v - x0) / (x1 - x0)) * (W - L - R), Y = (v) => H - B - ((v - y0) / (y1 - y0)) * (H - B - Tp);
      const g = svg('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': `${s.name} against true Dice` });
      for (const v of ticks(x0, x1)) g.append(svg('line', { x1: X(v), x2: X(v), y1: Tp, y2: H - B, stroke: '#eceeeb' }), svg('text', { x: X(v), y: H - B + 16, 'text-anchor': 'middle' }, v));
      for (const v of ticks(y0, y1)) g.append(svg('line', { x1: L, x2: W - R, y1: Y(v), y2: Y(v), stroke: '#eceeeb' }), svg('text', { x: L - 8, y: Y(v) + 4, 'text-anchor': 'end' }, fix(v, 2)));
      g.append(svg('text', { x: (L + W - R) / 2, y: H - 8, 'text-anchor': 'middle' }, s.name),
        svg('text', { x: 14, y: (Tp + H - B) / 2, 'text-anchor': 'middle', transform: `rotate(-90 14 ${(Tp + H - B) / 2})` }, 'True Dice'));
      for (const p of pts) {
        const x = X(p.k[s.key]), y = Y(p.k.t.dice);
        const mark = SHAPES[p.t % SHAPES.length](x, y, 5);
        mark.setAttribute('fill', CANDIDATE[p.i]);
        const say = () => pick(p.c, `Tomogram ${p.c.id}, candidate ${p.i + 1}: ${s.name.toLowerCase()} ${fix(p.k[s.key], 3)}, true Dice ${fix(p.k.t.dice, 3)}.`, plotBox);
        g.append(mark, svg('circle', { class: 'hit', cx: x, cy: y, r: 14, onclick: say, onpointerenter: (e) => { if (e.pointerType === 'mouse') say(); } }));
      }
      withTruth.forEach((c, t) => { // which shape is which tomogram
        const x = L + 12 + t * 58, mark = SHAPES[t % SHAPES.length](x, Tp + 10, 4);
        mark.setAttribute('fill', '#6b7075');
        g.append(mark, svg('text', { x: x + 9, y: Tp + 14 }, c.id));
      });
      plotBox.replaceChildren(g);
      verdict.textContent = `Rank correlation with the true Dice (1 = same order, 0 = no link, -1 = reverse order): ${fix(s.rho_pooled, 2)} over all ${pts.length} candidates, and ${fix(s.rho_within, 2)} on average inside one tomogram, which is what ranking candidates needs (per tomogram: ${s.rho_each.map((v) => fix(v, 2)).join(', ')}). Taking the candidate this number likes best finds the truly best one in ${s.top1} of ${s.of} tomograms.`;
    }

    const ranked = [...signals].sort((a, b) => Math.abs(b.rho_within) - Math.abs(a.rho_within));
    const signalTable = h('table', {},
      h('thead', {}, h('tr', {}, h('th', {}, 'Number'), h('th', { class: 'num' }, 'Inside a tomogram'), h('th', { class: 'num' }, 'All together'), h('th', { class: 'num' }, 'Finds the best'))),
      h('tbody', {}, ranked.map((s) => h('tr', { class: 'pick', onclick: () => { select.value = s.key; plot(); plotBox.scrollIntoView({ block: 'nearest' }); } },
        h('th', {}, s.name), h('td', { class: 'num' }, fix(s.rho_within, 2)), h('td', { class: 'num' }, fix(s.rho_pooled, 2)), h('td', { class: 'num' }, `${s.top1} of ${s.of}`)))));

    // what the candidates with an answer turn out to be
    const kindsOf = withTruth.map((c) => [c.cand.filter((k) => k.t.prec === 1).length, c.cand.filter((k) => k.t.rec === 1).length]);
    const same = (j) => { const v = [...new Set(kindsOf.map((q) => q[j]))]; return v.length === 1 ? `${v[0]}` : kindsOf.map((q) => q[j]).join(', '); };
    const dices = points.map((p) => p.k.t.dice);
    const finding = h('p', { class: 'note small' },
      `In the ${withTruth.length} tomograms with an answer the true Dice only runs from ${fix(Math.min(...dices), 2)} to ${fix(Math.max(...dices), 2)}, so the candidates are close and ranking them is fine work. `
      + `Per tomogram, ${same(0)} candidates mark nothing wrong and only leave parts out, and ${same(1)} contain the whole truth and only add to it. The rest have specks sprinkled in. `
      + 'They look like the truth with one kind of damage each, not like eight independent models.');

    // 2. the cheap numbers for every candidate of every tomogram
    const STRIPS = [['ves', 'Vesicles counted'], ['dia', 'Median vesicle diameter, pixels'], ['round', 'Roundness of the closed rings']];
    const strips = STRIPS.map(([keyName, label]) => {
      const colW = 18, L = 44, Tp = 10, B = 34, H = 170, W = L + cases.length * colW + 8;
      const vals = cases.flatMap((c) => [...c.cand.map((k) => k[keyName]), c.truth && c.truth[keyName]]).filter((v) => v != null);
      const lo = Math.min(...vals), hi = Math.max(...vals), d = (hi - lo || 1) * 0.06;
      const Y = (v) => H - B - ((v - (lo - d)) / (hi - lo + 2 * d)) * (H - B - Tp);
      const g = svg('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': label });
      const wrap = h('div', { class: 'scroll-x' }, h('div', { class: 'plot wide' }, g));
      for (const v of ticks(lo, hi, 4)) g.append(svg('line', { x1: L, x2: W - 8, y1: Y(v), y2: Y(v), stroke: '#eceeeb' }), svg('text', { x: L - 6, y: Y(v) + 4, 'text-anchor': 'end' }, v));
      cases.forEach((c, j) => {
        const x = L + j * colW + colW / 2;
        c.cand.forEach((k, i) => { if (k[keyName] != null) g.append(svg('circle', { cx: x, cy: Y(k[keyName]), r: 3.2, fill: CANDIDATE[i], 'fill-opacity': 0.85 })); });
        if (c.truth && c.truth[keyName] != null) g.append(svg('line', { x1: x - 7, x2: x + 7, y1: Y(c.truth[keyName]), y2: Y(c.truth[keyName]), stroke: TRUTH, 'stroke-width': 2.5 }));
        const text = svg('text', { x, y: H - B + 8, 'text-anchor': 'end', transform: `rotate(-90 ${x} ${H - B + 8})`, dy: 4 }, c.id);
        if (c.has_truth) text.setAttribute('style', `fill: ${TRUTH}; font-weight: 600`);
        const list = c.cand.map((k, i) => `${i + 1}: ${k[keyName] == null ? 'n/a' : fix(k[keyName], keyName === 'ves' ? 0 : 2)}`).join(', ');
        g.append(text, svg('rect', { class: 'hit', x: x - colW / 2, y: 0, width: colW, height: H, onclick: () => pick(c, `Tomogram ${c.id}, ${label.toLowerCase()}. ${list}.`, wrap) }));
      });
      return [h('h3', {}, label), wrap];
    });

    allView.append(
      h('h2', { style: { marginTop: '12px' } }, 'Across all tomograms'),
      h('p', { class: 'muted small' }, `Can a number that needs no answer tell a good candidate from a bad one? The ${withTruth.length} tomograms with an answer let us check. Each point is one candidate; its colour is the one it has in its own tomogram and its shape says which tomogram. Dice is an overlap score from 0 to 1.`),
      h('div', { class: 'tools' }, h('label', {}, 'Across', select)),
      plotBox, picked, verdict, finding,
      h('h3', {}, 'Which numbers follow the true score'),
      h('p', { class: 'muted small' }, 'Rank correlation of each number with the true Dice. Tap a row to plot it.'),
      h('div', { class: 'scroll-x' }, signalTable),
      h('h2', { style: { marginTop: '32px' } }, `The same numbers for all ${cases.length} tomograms`),
      h('p', { class: 'muted small' }, 'One column per tomogram, one dot per candidate. A dot far from the others in its column is a candidate worth a look. A blue line is the truth, where we have it. Tap a column to read the values and open that tomogram.'),
      ...strips.flat());
    plot();
  }

  // ---------- frame ----------
  const oneBtn = h('button', { class: 'btn', onclick: () => open(cases[Math.max(st.index, 0)].id) }, 'One tomogram');
  const allBtn = h('button', { class: 'btn', onclick: () => open('all') }, 'Across all tomograms');
  const stage = h('div', { class: 'stage' }, h('div', { class: 'group' }, oneBtn, allBtn), caseView, allView);
  root.append(h('style', {}, CSS), h('div', { class: 'split ves' }, rail, stage));

  const onKey = (e) => { // a bonus next to the slider: arrow keys step through the slices
    if (st.all || !cur || e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); setSlice(st.z + (e.key === 'ArrowRight' ? 1 : -1)); }
  };
  addEventListener('keydown', onKey);
  cleanup.push(() => removeEventListener('keydown', onKey));

  function route([id] = []) {
    st.all = id === 'all';
    press(oneBtn, !st.all); press(allBtn, st.all);
    caseView.hidden = st.all; allView.hidden = !st.all;
    if (st.all) { buildAll(); railButtons.forEach((b) => b.removeAttribute('aria-current')); stage.scrollTop = root.scrollTop = 0; return; }
    const index = byId.has(id) ? byId.get(id) : st.index >= 0 ? st.index : Math.max(0, cases.findIndex((c) => c.has_truth));
    railButtons.forEach((b, i) => (i === index ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')));
    railButtons[index].scrollIntoView({ block: 'nearest', inline: 'center' });
    if (index === st.index && cur) { draw(); return; }
    st.index = index;
    load(cases[index]);
  }
  route(params);

  return {
    route,
    unmount() {
      dead = true;
      cancelAnimationFrame(frame);
      cleanup.forEach((f) => f());
      if (!g3) return;
      g3.observer.disconnect();
      for (const mesh of g3.surfaces.values()) drop(mesh);
      if (g3.box) drop(g3.box);
      drop(g3.plane);
      g3.tex.dispose();
      g3.controls.dispose();
      g3.renderer.dispose();
      g3.renderer.forceContextLoss();
      g3 = null;
    },
  };
}
