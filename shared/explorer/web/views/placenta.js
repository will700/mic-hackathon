// Placenta tab: 20 X-ray micro-CT volumes of human placenta, 10 candidate masks of the villous tree each, the truth
// for 2. Files per volume (see prep/placenta.py): img.webp (all display slices as tiles of one sheet), mask.u16.gz
// (two bytes per voxel, bit i = candidate i), truth.u8.gz (fetched only on "Show answer"). The 3D surfaces are built
// here from the mask volume, the same way the Vesicles tab does, so nothing else is downloaded for them.
import { h, data, raw, notBuilt, pct, fix, panZoom, isPhone, icon, CANDIDATE, TRUTH } from '../lib.js';

const DS = 'placenta';
const HEAT = ['#5c1010', '#8f1d14', '#bd3215', '#e05214', '#f47a12', '#fba420', '#fdd04a', '#ffffff'];

const CSS = `
.plc [hidden] { display: none !important; }
.plc.all { grid-template-columns: minmax(0, 1fr); }
.plc figure { margin: 0; min-width: 0; }
.plc figcaption { display: flex; flex-wrap: wrap; gap: 4px 8px; align-items: center; padding: 6px 2px 4px; font-size: 13px; min-height: 32px; }
.plc figcaption b { font-weight: 600; font-size: 14px; }
.plc .well canvas { cursor: grab; }
.plc input[type="range"] { accent-color: var(--ink); }
.plc .head { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: center; margin: 12px 0 4px; }
.plc .head h2 { margin: 0; }
.plc .grow { flex: 1; }
.plc .group { display: inline-flex; flex-wrap: wrap; gap: 4px; }
.plc .small { font-size: 13px; }
.plc p.small { max-width: 84ch; }
.plc .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--truth); flex: none; }
.plc .rail button > span { display: inline-flex; align-items: center; gap: 6px; }
.plc .look { display: flex; flex-direction: column; }
.plc .key { min-height: 20px; margin: -4px 0 8px; }
.plc .heat i { display: inline-block; width: 8px; height: 10px; }
.plc h3 { margin-top: 28px; }
.plc .well3d { height: min(60vh, 520px); max-width: 900px; }
.plc .well3d canvas { width: 100%; height: 100%; touch-action: none; }
.plc table { font-size: 13px; max-width: 900px; }
.plc th, .plc td { padding: 6px 12px 6px 0; white-space: nowrap; }
.plc tbody th { color: var(--ink); font-weight: 500; }
.plc th.t, .plc td.t { color: var(--truth); }
.plc .grid { width: auto; }
.plc .grid th, .plc .grid td { text-align: center; padding: 6px 8px; }
.plc details { margin: 8px 0; font-size: 13px; max-width: 84ch; }
.plc summary { cursor: pointer; padding: 6px 0; }
.plc details p { margin: 0 0 4px; }
.plc .tools .num { color: var(--ink); min-width: 11ch; }
.plc select { min-width: 0; max-width: 100%; }
.plc dl { margin: 8px 0; font-size: 13px; max-width: 900px; display: grid; grid-template-columns: max-content 1fr; gap: 2px 16px; }
.plc dt { font-weight: 500; }
.plc dd { margin: 0; color: var(--muted); }
.plc .plot { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); max-width: 900px; }
.plc .plot svg { display: block; width: 100%; height: auto; }
.plc .plot.wide svg { min-width: 860px; }
.plc svg text { font: 11px var(--font); fill: var(--muted); }
.plc svg .hit { fill: transparent; cursor: pointer; }
.plc .picked { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; min-height: 44px; margin: 4px 0; }
.plc tr.pick { cursor: pointer; }
@media (max-width: 760px) {
  .plc .head .grow { display: none; }
  .plc .head .group { margin-left: auto; }
  .plc .head .meta { order: 3; flex-basis: 100%; }
  .plc dl { grid-template-columns: 1fr; gap: 0; }
  .plc dd { margin-bottom: 6px; }
  .plc .look .lineup { order: -2; }
  .plc .look .key { order: -1; margin: 4px 0 0; min-height: 0; }
  .plc .look .hint { order: -1; margin: 4px 0 0; }
  .plc .tools { margin: 8px 0; }
  .plc .tools label { width: 100%; }
  .plc .tools label input, .plc .tools label select { flex: 1; }
  .plc .choice .btn { padding: 8px 10px; }
}
`;

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
// '#rrggbb' -> the 32 bit value canvas pixel buffers hold (alpha, blue, green, red)
const rgba32 = (hex) => { const n = parseInt(hex.slice(1), 16); return (0xff000000 | ((n & 0xff) << 16) | (n & 0xff00) | (n >> 16)) >>> 0; };
const COL32 = CANDIDATE.map(rgba32), HEAT32 = HEAT.map(rgba32), TRUTH32 = rgba32(TRUTH), WHITE32 = 0xffffffff;
const POP = new Uint8Array(256); // how many bits are set in a byte
for (let i = 1; i < 256; i++) POP[i] = POP[i >> 1] + (i & 1);
const votesOf = (v) => POP[v & 255] + POP[v >> 8]; // how many candidates mark a voxel
const heatIndex = (votes, n) => (n < 2 ? HEAT.length - 1 : Math.round(((votes - 1) / (n - 1)) * (HEAT.length - 1)));
const press = (btn, on) => btn.setAttribute('aria-pressed', String(!!on));
const swatch = (color) => h('span', { class: 'swatch', style: { background: color } });
const whole = (x) => (x == null ? 'n/a' : Number(x).toLocaleString('en-GB'));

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
// quads across every marked/unmarked pair of neighbours. occ is sx * sy * sz voxels.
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
  if (!ix) { root.append(notBuilt('Placenta', 'placenta.py')); return; }
  const W = ix.w, H = ix.h, WH = W * H, COLS = ix.cols; // one display slice is W x H pixels
  const cases = ix.cases;
  const byId = new Map(cases.map((c, i) => [c.id, i]));
  const withTruth = cases.filter((c) => c.has_truth);
  const maxCand = Math.max(...cases.map((c) => c.preds.length));
  const cleanup = [];
  let dead = false;

  const st = { index: -1, z: 0, opacity: 0.55, outline: false, diff: false, shown: false, all: false, on3d: new Set([0]), cut: true };
  const view = { k: 1, x: 0, y: 0 };
  let cur = null;      // { c, img, vol, truth } of the volume on screen
  let loadToken = 0;
  const open = (id) => { location.hash = `#/${DS}/${id}`; };

  // ---------- rail ----------
  const railButtons = cases.map((c) => h('button', { onclick: () => open(c.id), title: c.has_truth ? 'The answer is known for this one' : null },
    h('img', { src: `data/${DS}/${c.thumb}`, alt: '', loading: 'lazy' }),
    h('span', {}, c.id, c.has_truth && h('span', { class: 'dot' }))));
  const rail = h('nav', { class: 'rail', 'aria-label': 'Volumes' }, railButtons);

  // ---------- line-up ----------
  const kinds = [{ kind: 'img' }, ...Array.from({ length: maxCand }, (_, i) => ({ kind: 'cand', i })), { kind: 'votes' }, { kind: 'truth' }];
  const panes = kinds.map((p) => {
    const canvas = h('canvas', { width: 2 * W, height: 2 * H }); // drawn at twice the tile so it stays smooth in a wide pane
    const cap = h('figcaption');
    const fig = h('figure', {}, h('div', { class: 'well' }, canvas), cap);
    cleanup.push(panZoom(canvas, view, { W, H, onChange: draw }));
    return { ...p, canvas, ctx: canvas.getContext('2d'), cap, fig, over: Object.assign(document.createElement('canvas'), { width: W, height: H }) };
  });
  const lineup = h('div', { class: 'lineup' }, panes.map((p) => p.fig));

  function draw() {
    for (const p of panes) {
      if (p.fig.hidden) continue;
      const g = p.ctx;
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.clearRect(0, 0, 2 * W, 2 * H);
      if (!cur) continue;
      const s = 2 * view.k;
      g.setTransform(s, 0, 0, s, -view.x * s, -view.y * s);
      g.imageSmoothingEnabled = true;
      g.drawImage(cur.img, (st.z % COLS) * W, Math.floor(st.z / COLS) * H, W, H, 0, 0, W, H);
      if (p.kind === 'img') continue;
      g.imageSmoothingEnabled = false; // marks stay crisp
      g.globalAlpha = st.outline && !st.diff ? Math.min(1, st.opacity + 0.4) : st.opacity; // a thin line needs more ink
      g.drawImage(p.over, 0, 0);
      g.globalAlpha = 1;
    }
  }

  // Is this marked pixel of a slice on the rim of its region? The edge of the picture does not count as a rim.
  const rim = (a, bit, i) => {
    const x = i % W;
    return (x > 0 && !(a[i - 1] & bit)) || (x < W - 1 && !(a[i + 1] & bit)) || (i >= W && !(a[i - W] & bit)) || (i < WH - W && !(a[i + W] & bit));
  };

  // Colour the marks of the current slice into each pane's overlay.
  function paint() {
    if (!cur) return;
    const n = cur.c.preds.length, every = (1 << n) - 1;
    const m = cur.vol.subarray(st.z * WH, (st.z + 1) * WH);
    const t = st.shown && cur.truth ? cur.truth.subarray(st.z * WH, (st.z + 1) * WH) : null;
    for (const p of panes) {
      if (p.kind === 'img' || p.fig.hidden) continue;
      const buf = new Uint32Array(WH);
      if (p.kind === 'cand') {
        const bit = 1 << p.i, col = COL32[p.i];
        for (let i = 0; i < WH; i++) {
          const on = m[i] & bit;
          if (st.diff && t) { // against the truth: colour = marked but not tree, blue = tree but not marked
            if (on) { if (!t[i]) buf[i] = col; } else if (t[i]) buf[i] = TRUTH32;
          } else if (st.diff) { // against the other candidates: white = at least half mark it, this one does not
            if (on) { if (m[i] !== every) buf[i] = col; } else if (votesOf(m[i]) * 2 >= n) buf[i] = WHITE32;
          } else {
            if (on && (!st.outline || rim(m, bit, i))) buf[i] = col;
            if (t && t[i] && rim(t, 1, i)) buf[i] = TRUTH32; // the outline of the truth on top
          }
        }
      } else if (p.kind === 'votes') {
        for (let i = 0; i < WH; i++) { const v = votesOf(m[i]); if (v && !(st.diff && v === n)) buf[i] = HEAT32[heatIndex(v, n)]; }
      } else if (t) {
        for (let i = 0; i < WH; i++) if (t[i] && (!st.outline || rim(t, 1, i))) buf[i] = TRUTH32;
      }
      p.over.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(buf.buffer), W, H), 0, 0);
    }
    draw();
  }

  // ---------- controls ----------
  const slider = h('input', { type: 'range', min: 0, max: 0, step: 1, value: 0, 'aria-label': 'Slice', oninput: (e) => setSlice(+e.target.value) });
  const sliceNote = h('span', { class: 'num' });
  const opacity = h('input', { type: 'range', min: 0, max: 1, step: 0.05, value: st.opacity, oninput: (e) => { st.opacity = +e.target.value; draw(); } });
  const setOutline = (on) => { st.outline = on; press(fillBtn, !on); press(lineBtn, on); paint(); };
  const fillBtn = h('button', { class: 'btn', onclick: () => setOutline(false) }, 'Filled');
  const lineBtn = h('button', { class: 'btn', onclick: () => setOutline(true) }, 'Outline');
  const diffBtn = h('button', { class: 'btn', onclick: () => { st.diff = !st.diff; syncAnswer(); paint(); } }, 'Differences');
  const showBtn = h('button', { class: 'btn', onclick: toggleAnswer }, 'Show answer');
  const prevBtn = h('button', { class: 'btn', onclick: () => open(cases[clamp(st.index - 1, 0, cases.length - 1)].id) }, icon('prev'), 'Previous');
  const nextBtn = h('button', { class: 'btn', onclick: () => open(cases[clamp(st.index + 1, 0, cases.length - 1)].id) }, 'Next', icon('next'));
  const key = h('p', { class: 'muted small key' });
  const title = h('h2');
  const meta = h('span', { class: 'muted small meta' });
  press(fillBtn, true); press(lineBtn, false);

  function setSlice(z) {
    if (!cur) return;
    st.z = clamp(z, 0, cur.c.slices - 1);
    slider.value = slider3.value = st.z;
    const c = cur.c, first = st.z * c.zf + 1, last = Math.min(c.raw[0], first + c.zf - 1);
    sliceNote.textContent = `${c.zf > 1 ? `${first} to ${last}` : first} of ${c.raw[0]}`;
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

  async function toggleAnswer() {
    if (!cur || !cur.c.has_truth) return;
    st.shown = !st.shown;
    if (st.shown && !cur.truth) {
      const c = cur.c, token = loadToken;
      const truth = await gunzip(`${c.id}/truth.u8.gz`, c.slices * WH);
      if (token !== loadToken || dead) return;
      cur.truth = truth;
    }
    syncAnswer();
    paint();
    sync3d();
  }

  // Everything that depends on which volume is open and whether its answer is shown.
  function syncAnswer() {
    if (!cur) return;
    const c = cur.c, n = c.preds.length, shown = st.shown && !!cur.truth;
    press(diffBtn, st.diff);
    press(showBtn, shown);
    showBtn.hidden = !c.has_truth;
    showBtn.textContent = shown ? 'Hide answer' : 'Show answer';
    fillBtn.disabled = lineBtn.disabled = st.diff;
    key.textContent = st.diff
      ? (shown ? 'Colour: marked but not true. Blue: true but not marked.' : 'Colour: this candidate marks it, not all do. White: most mark it, this one does not.')
      : shown ? 'Blue line: the outline of the truth.' : '';
    for (const p of panes) {
      p.fig.hidden = (p.kind === 'cand' && p.i >= n) || (p.kind === 'truth' && !shown);
      if (p.kind === 'img') p.cap.replaceChildren(h('b', {}, 'Picture'), h('span', { class: 'muted' }, 'one slice of the scan'));
      if (p.kind === 'truth') p.cap.replaceChildren(swatch(TRUTH), h('b', {}, 'Truth'), h('span', { class: 'muted' }, 'the known answer'));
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
    ['Agreement', (k) => fix(k.agree, 3), 'Average overlap (Dice, 0 to 1) with the other candidates. Higher is better.'],
    ['Volume', (k) => pct(k.frac, 1), 'Share of the block marked. Far from the others is suspect.'],
    ['Pieces', (k) => whole(k.cc), 'Separate pieces the marks fall into. A tree is one piece, so fewer is better.'],
    ['Largest piece', (k) => pct(k.big, 2), 'Share of the marks in the biggest piece. Near 100% is good.'],
    ['Specks', (k) => whole(k.specks), `Pieces under ${ix.thresholds.speck} voxels (3D pixels). Fewer is better.`],
    ['Holes', (k) => whole(k.holes), 'Closed pockets of unmarked space inside the marks. Fewer is better. [?]'],
    ['Surface', (k) => fix(k.sv, 3), 'Surface area divided by volume. Higher means a more ragged mask.'],
    ['Near joins', (k) => whole(k.joins), 'Pieces that fuse when the marks grow by one voxel. Fewer is better.'],
    ['Contrast', (k) => fix(k.contrast, 2), 'Picture brightness inside the marks against outside. Zero means no difference.'],
    ['Edge', (k) => fix(k.edge, 2), 'How fast the picture changes along the outline. 1 is the same as anywhere.'],
  ];
  const TRUE_COLUMNS = [
    ['True Dice', (t) => fix(t.dice, 3), 'Overlap with the truth, 0 to 1. The score we want to predict.'],
    ['Right', (t) => pct(t.prec, 1), 'Share of the candidate\'s marks that are true.'],
    ['Found', (t) => pct(t.rec, 1), 'Share of the truth the candidate marks.'],
  ];
  const numbers = h('div');
  function renderNumbers() {
    const c = cur.c, shown = st.shown && !!cur.truth;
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
    // candidates that are the same, or that lie fully inside another one
    const same = [], within = [];
    c.inside.forEach((row, i) => row.forEach((v, j) => {
      if (i === j || v !== 1) return;
      if (c.inside[j][i] === 1) { if (i < j) same.push(`${i + 1} and ${j + 1}`); } else within.push(`${i + 1} in ${j + 1}`);
    }));
    const nested = [same.length && `Identical: ${same.join(', ')}.`, within.length && `Fully inside another: ${within.join(', ')}.`].filter(Boolean).join(' ');
    numbers.replaceChildren(
      h('h3', {}, 'Numbers that need no answer'),
      h('p', { class: 'muted small' }, 'Shape numbers are measured on the volume at half size.'),
      h('div', { class: 'scroll-x' }, table),
      h('dl', {}, [...COLUMNS, ...(shown ? TRUE_COLUMNS : [])].flatMap(([label, , text]) => [h('dt', {}, label), h('dd', {}, text)])),
      h('h3', {}, 'How much each pair of candidates overlaps'),
      h('p', { class: 'muted small' }, 'Dice between every two candidates. Darker means more alike.'),
      h('div', { class: 'scroll-x' }, grid),
      nested && h('p', { class: 'small', style: { marginTop: '8px' } }, nested));
  }

  // ---------- 3D ----------
  let g3 = null; // { THREE, renderer, scene, camera, controls, tile, tex, plane, clip, box, surfaces: Map, observer }
  let frame = 0;
  const well3d = h('div', { class: 'well well3d' });
  const show3dBtn = h('button', { class: 'btn', onclick: open3d }, icon('cube'), 'Show 3D');
  const slider3 = h('input', { type: 'range', min: 0, max: 0, step: 1, value: 0, oninput: (e) => setSlice(+e.target.value) });
  const toggles = Array.from({ length: maxCand }, (_, i) => h('button', { class: 'btn', 'aria-label': `Candidate ${i + 1}`, onclick: () => { st.on3d.has(i) ? st.on3d.delete(i) : st.on3d.add(i); sync3d(); } }, swatch(CANDIDATE[i]), `${i + 1}`));
  const cutBtn = h('button', { class: 'btn', onclick: () => { st.cut = !st.cut; updatePlane(); } }, 'Cut at the slice');
  const truthNote = h('span', { class: 'small', hidden: true }, swatch(TRUTH), 'Truth');
  const tools3d = h('div', { class: 'tools', hidden: true }, h('span', { class: 'group' }, toggles), truthNote, cutBtn, h('label', {}, 'Slice', slider3));
  const section3d = h('section', {},
    h('h3', {}, 'In 3D'),
    h('p', { class: 'muted small' }, 'The walls between marked and unmarked space, on a coarser grid. Drag to turn, pinch or scroll to zoom.'),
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
    renderer.localClippingEnabled = true;
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0a0b0c);
    const camera = new THREE.PerspectiveCamera(35, 1, 10, 12000);
    camera.add(new THREE.DirectionalLight(0xffffff, 2.4)); // the light travels with the viewer
    scene.add(camera, new THREE.HemisphereLight(0xffffff, 0x30343a, 1.4));
    const controls = new OrbitControls(camera, canvas);
    controls.addEventListener('change', render3d);
    const tile = Object.assign(document.createElement('canvas'), { width: 2 * W, height: 2 * H });
    const marks = Object.assign(document.createElement('canvas'), { width: W, height: H });
    const tex = new THREE.CanvasTexture(tile);
    tex.colorSpace = THREE.SRGBColorSpace;
    const plane = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }));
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
    // surfaces are kept where normal . p + constant >= 0: with the cut on, that is everything above the sheet
    const clip = new THREE.Plane(new THREE.Vector3(0, 0, 1), 0);
    g3 = { THREE, renderer, scene, camera, controls, tile, marks, tex, plane, clip, box: null, surfaces: new Map(), observer };
    newCase3d();
  }

  const drop = (mesh) => { g3.scene.remove(mesh); mesh.geometry.dispose(); mesh.material.dispose(); };

  // A new volume: new outline box, camera back to the start, old surfaces gone. Scene units are voxels of the scan.
  function newCase3d() {
    if (!g3 || !cur) return;
    const { THREE } = g3;
    for (const mesh of g3.surfaces.values()) drop(mesh);
    g3.surfaces.clear();
    if (g3.box) drop(g3.box);
    const [Z, Y, X] = cur.c.raw;
    const edges = new THREE.BoxGeometry(X, Y, Z);
    g3.box = new THREE.LineSegments(new THREE.EdgesGeometry(edges), new THREE.LineBasicMaterial({ color: 0x5a6066 }));
    edges.dispose();
    g3.scene.add(g3.box);
    g3.plane.scale.set(X, Y, 1);
    const reach = Math.hypot(X, Y, Z) / 2 / Math.sin((35 * Math.PI) / 360);
    const aspect = well3d.clientWidth / (well3d.clientHeight || 1) || 1;   // a tall pane needs more distance
    g3.camera.position.set(0.3, -0.62, 0.72).normalize().multiplyScalar((reach * 0.85) / Math.min(1, aspect)); // from the front, tilted, as the slices are seen
    g3.controls.target.set(0, 0, 0);
    g3.controls.update();
    sync3d();
  }

  // Scene position of a slice number of the scan. The picture's y runs down, the scene's up.
  const sceneZ = (rawZ) => rawZ - (cur.c.raw[0] - 1) / 2;

  // The grey sheet: the current slice, with the outline of every surface that is switched on drawn on it, so the
  // eye can check that a surface meets the sheet where the slice says it should.
  function updatePlane() {
    press(cutBtn, st.cut);
    if (!g3 || !cur) return;
    const c = cur.c, g = g3.tile.getContext('2d');
    const m = cur.vol.subarray(st.z * WH, (st.z + 1) * WH);
    const t = st.shown && cur.truth ? cur.truth.subarray(st.z * WH, (st.z + 1) * WH) : null;
    const buf = new Uint32Array(WH);
    for (const i of st.on3d) {
      if (i >= c.preds.length) continue;
      for (let q = 0, bit = 1 << i; q < WH; q++) if ((m[q] & bit) && rim(m, bit, q)) buf[q] = COL32[i];
    }
    if (t) for (let q = 0; q < WH; q++) if (t[q] && rim(t, 1, q)) buf[q] = TRUTH32;
    g3.marks.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(buf.buffer), W, H), 0, 0);
    g.imageSmoothingEnabled = true;
    g.drawImage(cur.img, (st.z % COLS) * W, Math.floor(st.z / COLS) * H, W, H, 0, 0, 2 * W, 2 * H);
    g.imageSmoothingEnabled = false;
    g.drawImage(g3.marks, 0, 0, 2 * W, 2 * H);
    g3.tex.needsUpdate = true;
    g3.plane.position.z = sceneZ(st.z * c.zf + (c.zf - 1) / 2);
    g3.clip.constant = st.cut ? -g3.plane.position.z : 1e9;
    render3d();
  }

  // The surface of one bit of a volume: the wall between marked and unmarked space. Two by two display pixels become
  // one cell, marked when at least two of the four are. The marks fill most of the block, so the wall is not closed
  // off at the faces of the block: a closed one would be a plain box hiding everything inside.
  function surface(vol, bit, color) {
    const { THREE } = g3, c = cur.c, [, Y, X] = c.raw;
    const nx = Math.ceil(W / 2), ny = Math.ceil(H / 2), nz = c.slices, nxy = nx * ny;
    const occ = new Uint8Array(nxy * nz);
    for (let z = 0, i = 0; z < nz; z++) {
      for (let y = 0; y < H; y++) {
        const oy = z * nxy + (y >> 1) * nx;
        for (let x = 0; x < W; x++, i++) if (vol[i] & bit) occ[oy + (x >> 1)]++;
      }
    }
    for (let i = 0; i < occ.length; i++) occ[i] = occ[i] >= 2 ? 1 : 0;
    const { pos, idx } = surfaceNets(occ, nx, ny, nz);
    const out = new Float32Array(pos.length);
    const cell = 2 * c.xyf;
    for (let i = 0; i < pos.length; i += 3) { // centre of a cell -> voxels of the scan -> scene
      out[i] = (pos[i] + 0.5) * cell - 0.5 - (X - 1) / 2;
      out[i + 1] = (Y - 1) / 2 - ((pos[i + 1] + 0.5) * cell - 0.5);
      out[i + 2] = sceneZ((pos[i + 2] + 0.5) * c.zf - 0.5);
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(out, 3));
    geometry.setIndex(new THREE.BufferAttribute(new Uint32Array(idx), 1));
    geometry.computeVertexNormals();
    return new THREE.Mesh(geometry, new THREE.MeshLambertMaterial({ color, side: THREE.DoubleSide, clippingPlanes: [g3.clip] }));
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
    updatePlane();
  }

  // ---------- one volume ----------
  const caseView = h('div', {},
    h('div', { class: 'head' }, title, meta, h('span', { class: 'grow' }), h('span', { class: 'group' }, prevBtn, nextBtn)),
    h('details', { open: !isPhone() }, h('summary', {}, 'What you are looking at'),
      h('p', { class: 'muted' }, 'An X-ray scan of a small block of human placenta, one slice at a time.'),
      h('dl', {},
        h('dt', {}, 'Colour'), h('dd', {}, 'What a candidate marks as villous tree, the tissue that carries the baby\'s blood vessels.'),
        h('dt', {}, 'Good candidate'), h('dd', {}, 'Smooth, in one piece, no stray bits.'),
        h('dt', {}, 'Bad candidate'), h('dd', {}, 'Square or round bites missing, loose specks, ragged edges.')),
      h('p', {}, h('a', { href: '#/learn' }, 'New here? Start with Learn'))),
    h('div', { class: 'look' },
      h('div', { class: 'tools' }, h('label', {}, 'Slice', slider, sliceNote)),
      h('div', { class: 'tools' }, h('label', {}, 'Label opacity', opacity), h('span', { class: 'choice' }, fillBtn, lineBtn), diffBtn, showBtn),
      key, lineup,
      h('p', { class: 'muted small hint' }, isPhone() ? 'Pinch or double tap to zoom. Once zoomed in, one finger pans.' : 'Double click to zoom, drag to pan. Arrow keys change slice.')),
    section3d, numbers);

  async function load(c) {
    const token = ++loadToken;
    cur = null;
    st.shown = false;
    title.textContent = `Volume ${c.id}`;
    const [Z, Y, X] = c.raw;
    meta.textContent = `${Z} slices of ${X} x ${Y} voxels, shown shrunk ${c.xyf} times, ${c.zf} slices at a time`
      + (c.has_truth ? '. The answer is known for this one.' : '.');
    prevBtn.disabled = st.index === 0; nextBtn.disabled = st.index === cases.length - 1;
    draw();
    const [img, bytes] = await Promise.all([loadImage(`${c.id}/img.webp`), gunzip(`${c.id}/mask.u16.gz`, 2 * c.slices * WH)]);
    if (token !== loadToken || dead) return;
    cur = { c, img, vol: new Uint16Array(bytes.buffer, bytes.byteOffset, c.slices * WH), truth: null };
    slider.max = slider3.max = c.slices - 1;
    view.k = 1; view.x = view.y = 0;
    syncAnswer();
    setSlice(c.z0);
    applyView();
    newCase3d();
    if (!g3 && !isPhone()) open3d();
  }

  // ---------- across all volumes ----------
  const allView = h('div', { hidden: true });
  let allBuilt = false;
  function buildAll() {
    if (allBuilt) return;
    allBuilt = true;
    const points = withTruth.flatMap((c, t) => c.cand.map((k, i) => ({ c, t, i, k })));
    const picked = h('div', { class: 'picked small' });
    // what was tapped, in words, with a way to open it; shown right under the plot that was tapped
    const pick = (c, text, plotEl) => {
      picked.replaceChildren(h('span', {}, text), h('button', { class: 'btn', onclick: () => open(c.id) }, `Open volume ${c.id}`));
      plotEl.after(picked);
    };

    // 1. does a number that needs no answer predict the true score?
    const signals = ix.signals;
    const select = h('select', { onchange: () => plot() }, signals.map((s) => h('option', { value: s.key }, s.name)));
    const plotBox = h('div', { class: 'plot' });
    const verdict = h('p', { class: 'small' });
    const SHAPES = [ // one marker shape per volume
      (x, y, r) => svg('circle', { cx: x, cy: y, r }),
      (x, y, r) => svg('rect', { x: x - r, y: y - r, width: 2 * r, height: 2 * r }),
      (x, y, r) => svg('path', { d: `M${x},${y - 1.3 * r}L${x + 1.2 * r},${y + r}L${x - 1.2 * r},${y + r}Z` }),
    ];
    function plot() {
      const s = signals.find((q) => q.key === select.value);
      const pts = points.filter((p) => p.k[s.key] != null);
      const PW = isPhone() ? 358 : 640, PH = isPhone() ? 320 : 380, L = 44, R = 12, Tp = 14, B = 44; // drawn at the size it is shown, so the labels stay readable
      const xs = pts.map((p) => p.k[s.key]), ys = pts.map((p) => p.k.t.dice);
      const pad = (lo, hi) => { const d = (hi - lo || 1) * 0.08; return [lo - d, hi + d]; };
      const [x0, x1] = pad(Math.min(...xs), Math.max(...xs)), [y0, y1] = pad(Math.min(...ys), Math.max(...ys));
      const X = (v) => L + ((v - x0) / (x1 - x0)) * (PW - L - R), Y = (v) => PH - B - ((v - y0) / (y1 - y0)) * (PH - B - Tp);
      const g = svg('svg', { viewBox: `0 0 ${PW} ${PH}`, role: 'img', 'aria-label': `${s.name} against true Dice` });
      for (const v of ticks(x0, x1)) g.append(svg('line', { x1: X(v), x2: X(v), y1: Tp, y2: PH - B, stroke: '#eceeeb' }), svg('text', { x: X(v), y: PH - B + 16, 'text-anchor': 'middle' }, v));
      for (const v of ticks(y0, y1)) g.append(svg('line', { x1: L, x2: PW - R, y1: Y(v), y2: Y(v), stroke: '#eceeeb' }), svg('text', { x: L - 8, y: Y(v) + 4, 'text-anchor': 'end' }, fix(v, 2)));
      g.append(svg('text', { x: (L + PW - R) / 2, y: PH - 8, 'text-anchor': 'middle' }, s.name),
        svg('text', { x: 14, y: (Tp + PH - B) / 2, 'text-anchor': 'middle', transform: `rotate(-90 14 ${(Tp + PH - B) / 2})` }, 'True Dice'));
      for (const p of pts) {
        const x = X(p.k[s.key]), y = Y(p.k.t.dice);
        const mark = SHAPES[p.t % SHAPES.length](x, y, 5);
        mark.setAttribute('fill', CANDIDATE[p.i]);
        const say = () => pick(p.c, `Volume ${p.c.id}, candidate ${p.i + 1}: ${s.name.toLowerCase()} ${fix(p.k[s.key], 3)}, true Dice ${fix(p.k.t.dice, 3)}.`, plotBox);
        g.append(mark, svg('circle', { class: 'hit', cx: x, cy: y, r: 14, onclick: say, onpointerenter: (e) => { if (e.pointerType === 'mouse') say(); } }));
      }
      withTruth.forEach((c, t) => { // which shape is which volume
        const x = L + 12 + t * 64, mark = SHAPES[t % SHAPES.length](x, Tp + 10, 4);
        mark.setAttribute('fill', '#6b7075');
        g.append(mark, svg('text', { x: x + 9, y: Tp + 14 }, c.id));
      });
      plotBox.replaceChildren(g);
      verdict.textContent = `Rank correlation with the true Dice: ${fix(s.rho_within, 2)} inside a volume (${s.rho_each.map((v) => fix(v, 2)).join(', ')}), ${fix(s.rho_pooled, 2)} pooled. It picks the best candidate in ${s.top1} of ${s.of} volumes.`;
    }

    const ranked = [...signals].sort((a, b) => Math.abs(b.rho_within) - Math.abs(a.rho_within));
    const signalTable = h('table', {},
      h('thead', {}, h('tr', {}, h('th', {}, 'Number'), h('th', { class: 'num' }, 'Inside a volume'), h('th', { class: 'num' }, 'All together'), h('th', { class: 'num' }, 'Finds the best'))),
      h('tbody', {}, ranked.map((s) => h('tr', { class: 'pick', onclick: () => { select.value = s.key; plot(); plotBox.scrollIntoView({ block: 'nearest' }); } },
        h('th', {}, s.name), h('td', { class: 'num' }, fix(s.rho_within, 2)), h('td', { class: 'num' }, fix(s.rho_pooled, 2)), h('td', { class: 'num' }, `${s.top1} of ${s.of}`)))));

    // what the candidates turn out to be: the truth with one kind of damage each
    const onlyCut = withTruth.map((c) => c.cand.filter((k) => k.t.prec === 1).length);
    const twins = cases.reduce((sum, c) => sum + c.inside.reduce((s2, row, i) => s2 + row.filter((v, j) => j > i && v === 1 && c.inside[j][i] === 1).length, 0), 0);
    const dices = points.map((p) => p.k.t.dice);
    const finding = h('p', { class: 'note small' },
      `True Dice runs from ${fix(Math.min(...dices), 2)} to ${fix(Math.max(...dices), 2)}. ${[...new Set(onlyCut)].join(' or ')} of 10 candidates per volume mark nothing wrong and only leave parts out. `
      + `${twins} pairs of candidates across the ${cases.length} volumes are identical.`);

    // 2. the cheap tree numbers for every candidate of every volume
    const STRIPS = [
      ['cc', 'Pieces', 'A tree is one piece. Scale in powers of ten.', true],
      ['big', 'Largest piece, share of the marks', 'Near 1 means nearly everything hangs together.', false],
      ['sv', 'Surface divided by volume', 'A dot above its column is a ragged candidate.', false],
    ];
    const strips = STRIPS.map(([keyName, label, how, log]) => {
      const colW = 40, L = 48, Tp = 10, B = 44, PH = 180, PW = L + cases.length * colW + 8;
      const f = log ? (v) => Math.log10(Math.max(v, 1)) : (v) => v;
      const vals = cases.flatMap((c) => [...c.cand.map((k) => k[keyName]), c.truth && c.truth[keyName]]).filter((v) => v != null).map(f);
      const lo = Math.min(...vals), hi = Math.max(...vals), d = (hi - lo || 1) * 0.06;
      const Y = (v) => PH - B - ((f(v) - (lo - d)) / (hi - lo + 2 * d)) * (PH - B - Tp);
      const g = svg('svg', { viewBox: `0 0 ${PW} ${PH}`, role: 'img', 'aria-label': label });
      const wrap = h('div', { class: 'scroll-x' }, h('div', { class: 'plot wide' }, g));
      const marks = log ? Array.from({ length: Math.floor(hi) - Math.ceil(lo) + 1 }, (_, i) => 10 ** (Math.ceil(lo) + i)) : ticks(lo, hi, 4);
      for (const v of marks) g.append(svg('line', { x1: L, x2: PW - 8, y1: Y(v), y2: Y(v), stroke: '#eceeeb' }), svg('text', { x: L - 6, y: Y(v) + 4, 'text-anchor': 'end' }, whole(v)));
      cases.forEach((c, j) => {
        const x = L + j * colW + colW / 2;
        c.cand.forEach((k, i) => { if (k[keyName] != null) g.append(svg('circle', { cx: x + (i - (c.cand.length - 1) / 2) * 2.6, cy: Y(k[keyName]), r: 3.2, fill: CANDIDATE[i], 'fill-opacity': 0.85 })); });
        if (c.truth && c.truth[keyName] != null) g.append(svg('line', { x1: x - 16, x2: x + 16, y1: Y(c.truth[keyName]), y2: Y(c.truth[keyName]), stroke: TRUTH, 'stroke-width': 2.5 }));
        const text = svg('text', { x, y: PH - B + 8, 'text-anchor': 'end', transform: `rotate(-90 ${x} ${PH - B + 8})`, dy: 4 }, c.id);
        if (c.has_truth) text.setAttribute('style', `fill: ${TRUTH}; font-weight: 600`);
        const list = c.cand.map((k, i) => `${i + 1}: ${k[keyName] == null ? 'n/a' : keyName === 'cc' ? whole(k[keyName]) : fix(k[keyName], 3)}`).join(', ');
        g.append(text, svg('rect', { class: 'hit', x: x - colW / 2, y: 0, width: colW, height: PH, onclick: () => pick(c, `Volume ${c.id}, ${label.toLowerCase()}. ${list}.`, wrap) }));
      });
      return [h('h3', {}, label), h('p', { class: 'muted small' }, how), wrap];
    });

    allView.append(
      h('h2', { style: { marginTop: '12px' } }, 'Across all volumes'),
      h('p', { class: 'muted small' }, `One point per candidate of the ${withTruth.length} volumes with an answer. The shape says which volume. Tap a point to open it.`),
      h('div', { class: 'tools' }, h('label', {}, 'Across', select)),
      plotBox, picked, verdict,
      finding,
      h('h3', {}, 'Which numbers follow the true score'),
      h('p', { class: 'muted small' }, `Rank correlation with the true Dice: 1 same order, 0 no link, -1 reverse. Only ${points.length} candidates, so a hint. Tap a row to plot it.`),
      h('div', { class: 'scroll-x' }, signalTable),
      h('h2', { style: { marginTop: '32px' } }, `The tree numbers for all ${cases.length} volumes`),
      h('p', { class: 'muted small' }, 'One column per volume, one dot per candidate, a blue line for the truth. Tap a column for the values.'),
      ...strips.flat());
    plot();
  }

  // ---------- frame ----------
  const oneBtn = h('button', { class: 'btn', onclick: () => open(cases[Math.max(st.index, 0)].id) }, 'One volume');
  const allBtn = h('button', { class: 'btn', onclick: () => open('all') }, 'Across all volumes');
  const stage = h('div', { class: 'stage' }, h('div', { class: 'choice' }, oneBtn, allBtn), caseView, allView);
  const split = h('div', { class: 'split plc' }, rail, stage);
  root.append(h('style', {}, CSS), split);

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
    rail.hidden = st.all; split.classList.toggle('all', st.all);
    if (st.all) { buildAll(); stage.scrollTop = root.scrollTop = 0; return; }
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
