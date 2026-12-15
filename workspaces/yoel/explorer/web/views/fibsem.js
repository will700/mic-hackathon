// Lamella tab: four candidate label maps per picture, one of them corrected by a person. Which one?
import { h, data, notBuilt, pct, fix, panZoom, isPhone, icon, CANDIDATE, TRUTH, LAMELLA_CLASSES } from '../lib.js';

const CSS = `
.fib [hidden] { display: none !important; }
.fib figure { margin: 0; min-width: 0; }
.fib figcaption { display: flex; flex-wrap: wrap; gap: 4px 8px; align-items: center; padding: 6px 2px 4px; font-size: 13px; min-height: 44px; }
.fib figcaption b { font-size: 15px; font-weight: 600; }
.fib .lineup { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.fib .lineup.single figure { display: flex; flex-direction: column; }
.fib .lineup.single figcaption { order: -1; padding-top: 0; }  /* caption and Pick button stay in sight above the picture */
.fib .lineup.single figure:not(.on) { display: none; }
.fib .well canvas { cursor: grab; }
.fib .pickable .well canvas { cursor: pointer; }
.fib .well.answer { outline: 3px solid var(--truth); outline-offset: -3px; }
.fib input[type="range"] { accent-color: var(--ink); }
.fib .head { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: center; margin-top: 4px; }
.fib .head h2 { margin: 0; }
.fib .grow { flex: 1; }
.fib .status { margin-top: -4px; min-height: 22px; }
.fib .status > span:empty { display: none; }
.fib .group { display: inline-flex; gap: 4px; }
.fib .seg { margin: 0 0 8px; gap: 4px; }
.fib .seg .truth { box-shadow: inset 0 -3px 0 var(--truth); }
.fib .legend { display: none; }
.fib .legend > span, .fib .key > span { white-space: nowrap; margin-right: 14px; }
.fib .about { font-size: 13px; padding: 2px 4px 0 8px; min-width: 0; }
.fib .about p, .fib .about ul { margin: 0 0 8px; max-width: 60ch; }
.fib .about ul { padding: 0; list-style: none; }
.fib .about li { margin-bottom: 4px; padding-left: 16px; text-indent: -16px; }
.fib .about .swatch.none { border: 1px solid var(--muted); }
.fib .numbers { display: flex; flex-wrap: wrap; gap: 16px 40px; align-items: flex-start; margin-top: 20px; }
.fib .numbers > div:first-child { flex: 1 1 520px; min-width: 0; }
.fib .numbers > div:last-child { flex: 0 1 380px; min-width: 0; }
.fib table { font-size: 13px; }
.fib th, .fib td { padding: 6px 10px 6px 0; }
.fib tbody th { color: var(--ink); font-weight: 500; }
.fib .what td { padding-top: 0; color: var(--muted); font-size: 12px; line-height: 1.4; text-align: left; }
.fib tr.has-what > * { border-bottom: 0; padding-bottom: 2px; }
.fib .rules small { display: block; font-weight: 400; color: var(--muted); font-size: 12px; line-height: 1.4; }
.fib td.pick { font-weight: 600; }
.fib .grid th, .fib .grid td { text-align: center; padding: 6px 4px; }
.fib .grid small { display: block; color: var(--muted); font-weight: 400; }
.fib .small { font-size: 13px; }
.fib .tag { white-space: nowrap; }
.fib .btn:disabled { opacity: 0.45; cursor: default; }
.fib p.small { max-width: 80ch; }
.fib .good { color: var(--good); } .fib .bad { color: var(--bad); }
.fib .rules td:last-child { white-space: nowrap; width: 1%; vertical-align: middle; }
.fib .meter { position: relative; display: inline-block; vertical-align: middle; width: min(180px, 24vw); height: 10px; background: var(--line); border-radius: 2px; margin-right: 10px; }
.fib .meter.keyed i { background: var(--muted); }
.fib .meter i { position: absolute; left: 0; top: 0; bottom: 0; background: var(--ink); border-radius: 2px; }
.fib .meter u { position: absolute; left: 25%; top: -3px; bottom: -3px; width: 1px; background: var(--muted); }
.fib .plot { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); max-width: 900px; }
.fib .plot canvas { display: block; width: 100%; height: auto; }
.fib .plotnote { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; min-height: 44px; margin-top: 4px; }
.fib .all h2 { margin-top: 28px; }
.fib .all table { max-width: 900px; }
.fib .all thead th { white-space: nowrap; }
@media (max-width: 1100px) { .fib .lineup { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 760px) {
  .fib .rail .batch { display: none; }
  .fib .legend { display: block; }
  .fib .lineup.single > figure { flex-basis: 100%; }
  .fib .seg .btn { flex: 1; padding: 8px 4px; justify-content: center; }
  .fib .seg .btn:first-child { flex: 1.7; }
  .fib .about { padding: 4px 0 0; }
  .fib .head h2 { flex: 1; }
  .fib .head .grow { display: none; }
  .fib .head .small { order: 3; flex-basis: 100%; }
  .fib .tools input[type="range"] { min-width: 96px; width: 96px; }
  .fib .plotnote { min-height: 100px; align-content: flex-start; }  /* room for the tapped dot's details, so the plot does not jump */
}
`;

const WHO = { proofread: 'Proofread', model_1: 'Model 1', model_2: 'Model 2', model_3: 'Model 3' };
const WHO_COLOR = { model_1: CANDIDATE[0], model_2: CANDIDATE[1], model_3: CANDIDATE[2], proofread: TRUTH };
// What each label class is, in plain words. [?] marks what Will should check.
const CLASS_MEANS = {
  0: 'everything else, left unlabelled.',
  1: 'a protective metal coat put on the sample before milling. GIS is the gas injection system that deposits it. [?]',
  2: 'the thin slice being cut, the part worth keeping.',
  3: 'damage inside the slice.',
  4: 'empty space where the beam has already removed material. [?]',
};
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const nice = (id) => id.replace('_', ' ');
// '#rrggbb' -> the 32 bit value canvas pixel buffers hold (alpha, blue, green, red)
const rgba32 = (hex) => { const n = parseInt(hex.slice(1), 16); return (0xff000000 | ((n & 0xff) << 16) | (n & 0xff00) | (n >> 16)) >>> 0; };
const CLASS32 = LAMELLA_CLASSES.map((c) => (c.color ? rgba32(c.color) : 0));
const WHITE32 = 0xffffffff;

function loadImage(path) {
  const img = new Image();
  img.src = `data/fibsem/${path}`;
  return img.decode().then(() => img);
}

export async function mount(root, params = []) {
  const ix = await data('fibsem/index.json');
  if (!ix) { root.append(notBuilt('Lamella', 'fibsem.py')); return; }
  const [W, H] = ix.size;
  const SLOTS = ix.slots;
  const cases = ix.cases;
  const n = cases.length;
  const byId = new Map(cases.map((c, i) => [c.id, i]));
  const phone = isPhone();
  const cleanup = [];

  // What the reader has set. Zoom and pan are kept from image to image on purpose: zoom in once, then flip through.
  // single (phone only): one big pane and buttons to flip between the picture and A to D in place, since five side
  // by side do not fit and the candidates differ by a fraction of a percent, which only shows when flipped in place.
  const st = { index: 0, opacity: 0.45, outline: false, diff: false, guess: false, shown: false, all: false, single: phone, one: 1 };
  const view = { k: 1, x: 0, y: 0 };
  const guesses = new Map(); // image id -> slot picked
  let cur = null;            // { c, img, labels[4], dis, share } of the image on screen
  let loadToken = 0;
  const go = (i) => { location.hash = `#/fibsem/${cases[clamp(i, 0, n - 1)].id}`; };

  // ---------- rail ----------
  const railButtons = cases.map((c) => h('button', { onclick: () => { location.hash = `#/fibsem/${c.id}`; } },
    h('img', { src: `data/fibsem/${c.thumb}`, alt: '', loading: 'lazy' }),
    h('span', {}, nice(c.id), h('span', { class: 'muted small batch' }, h('br'), nice(c.batch)))));
  const rail = h('nav', { class: 'rail', 'aria-label': 'Images' }, railButtons);

  // ---------- line-up ----------
  const overlays = SLOTS.map(() => Object.assign(document.createElement('canvas'), { width: W, height: H }));
  const pick = (slot) => { if (st.guess && cur && !revealed()) { guesses.set(cur.c.id, SLOTS[slot]); renderAnswer(); } };
  const panes = [-1, 0, 1, 2, 3].map((slot) => {
    const canvas = h('canvas', { width: W, height: H });
    const well = h('div', { class: 'well' }, canvas);
    const cap = h('figcaption');
    const fig = h('figure', {}, well, cap);
    // side by side, a tap on a candidate is the guess; one at a time it is too easy to tap by accident, so use the button
    cleanup.push(panZoom(canvas, view, { W, H, onChange: draw, onTap: () => { if (slot >= 0 && !st.single) pick(slot); } }));
    return { slot, ctx: canvas.getContext('2d'), well, cap, fig };
  });

  function draw() {
    zoomNote.textContent = view.k > 1.01 ? `Zoom ${fix(view.k, 1)}x. ` : '';
    if (!cur) return;
    for (const p of panes) {
      const g = p.ctx;
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.clearRect(0, 0, W, H);
      g.setTransform(view.k, 0, 0, view.k, -view.x * view.k, -view.y * view.k);
      g.imageSmoothingEnabled = true;
      g.drawImage(cur.img, 0, 0, W, H);
      if (p.slot < 0) continue;
      g.imageSmoothingEnabled = view.k < 2; // label pixels stay crisp when zoomed in
      g.globalAlpha = st.outline || st.diff ? Math.min(1, st.opacity * 2.2) : st.opacity; // thin lines and slivers need more ink than fills
      g.drawImage(overlays[p.slot], 0, 0);
      g.globalAlpha = 1;
    }
  }

  // Colour each candidate's label map into its overlay canvas, honouring the outline and differences switches.
  function paint() {
    if (!cur) return;
    SLOTS.forEach((_, s) => {
      const lab = cur.labels[s];
      const buf = new Uint32Array(W * H);
      for (let y = 0, i = 0; y < H; y++) {
        for (let x = 0; x < W; x++, i++) {
          if (st.diff && !cur.dis[i]) continue;
          const c = lab[i];
          if (st.outline) {
            // a 2 pixel line just inside each labelled region
            if (!c) continue;
            const edge = (x > 0 && lab[i - 1] !== c) || (x < W - 1 && lab[i + 1] !== c) || (y > 0 && lab[i - W] !== c) || (y < H - 1 && lab[i + W] !== c)
              || (x > 1 && lab[i - 2] !== c) || (x < W - 2 && lab[i + 2] !== c) || (y > 1 && lab[i - 2 * W] !== c) || (y < H - 2 && lab[i + 2 * W] !== c);
            if (!edge) continue;
          }
          buf[i] = c ? CLASS32[c] : (st.diff ? WHITE32 : 0);
        }
      }
      overlays[s].getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(buf.buffer), W, H), 0, 0);
    });
    draw();
  }

  async function load(c) {
    const token = ++loadToken;
    const [img, stack] = await Promise.all([loadImage(c.image), loadImage(c.labels)]);
    if (token !== loadToken) return;
    // the label file is the four maps stacked A to D, grey value = class number x label_scale
    const cv = Object.assign(document.createElement('canvas'), { width: W, height: 4 * H });
    const g = cv.getContext('2d', { willReadFrequently: true });
    g.drawImage(stack, 0, 0);
    const px = g.getImageData(0, 0, W, 4 * H).data;
    const size = W * H;
    const labels = SLOTS.map((_, s) => {
      const a = new Uint8Array(size);
      for (let i = 0, j = s * size * 4; i < size; i++, j += 4) a[i] = Math.round(px[j] / ix.label_scale);
      return a;
    });
    const [a, b, d, e] = labels;
    const dis = new Uint8Array(size);
    let count = 0;
    for (let i = 0; i < size; i++) if (a[i] !== b[i] || b[i] !== d[i] || d[i] !== e[i]) { dis[i] = 1; count++; }
    cur = { c, img, labels, dis, share: count / size };
    paint();
    renderAnswer();
  }

  // ---------- controls ----------
  const press = (btn, on) => btn.setAttribute('aria-pressed', String(!!on));
  const zoomNote = h('span', { class: 'num' });
  const diffNote = h('span', { class: 'muted small' });
  const tally = h('span', { class: 'small num' });
  const hint = h('span', { class: 'small' });
  const fillBtn = h('button', { class: 'btn', onclick: () => setStyle(false) }, 'Filled');
  const lineBtn = h('button', { class: 'btn', onclick: () => setStyle(true) }, 'Outline');
  const diffBtn = h('button', { class: 'btn', onclick: () => { st.diff = !st.diff; syncControls(); paint(); } }, 'Differences');
  const guessBtn = h('button', { class: 'btn', onclick: () => { st.guess = !st.guess; renderAnswer(); } }, 'Guess');
  const showBtn = h('button', { class: 'btn', onclick: () => { st.shown = !st.shown; renderAnswer(); } }, 'Show answer');
  const prevBtn = h('button', { class: 'btn', onclick: () => go(st.index - 1) }, icon('prev'), 'Previous');
  const nextBtn = h('button', { class: 'btn', onclick: () => go(st.index + 1) }, 'Next', icon('next'));
  const segBtns = panes.map((p, i) => h('button', { class: 'btn', onclick: () => { st.one = i; layout(); } }, p.slot < 0 ? 'Picture' : SLOTS[p.slot]));
  const seg = h('div', { class: 'tools seg' }, segBtns);
  function setStyle(outline) { st.outline = outline; syncControls(); paint(); }
  function syncControls() {
    press(fillBtn, !st.outline); press(lineBtn, st.outline); press(diffBtn, st.diff);
    diffNote.textContent = st.diff && cur
      ? `Showing only the ${pct(cur.share, 2)} of the picture where the four do not all agree. White means this candidate says background there.` : '';
  }
  const swatch = (c) => h('span', { class: `swatch${c.color ? '' : ' none'}`, style: { background: c.color || 'transparent' } });
  const legend = h('span', { class: 'small legend' }, LAMELLA_CLASSES.filter((c) => c.color).map((c) => h('span', {}, swatch(c), c.name.split(' ')[0]))); // first word only, to fit one line on a phone
  const about = h('aside', { class: 'about' },
    h('h3', {}, 'What you are looking at'),
    h('p', { class: 'muted' }, 'An electron microscope picture taken while an ion beam mills a frozen cell down to a thin slice, the lamella. A to D are four attempts at marking its parts: three by models, one corrected by a person.'),
    h('ul', {}, [2, 1, 3, 4, 0].map((k) => h('li', {}, swatch(LAMELLA_CLASSES[k]), h('b', {}, LAMELLA_CLASSES[k].name), h('span', { class: 'muted' }, `: ${CLASS_MEANS[k]}`)))));

  const revealed = () => st.shown || (cur && guesses.has(cur.c.id));

  // ---------- one image: heading, captions, tables ----------
  const title = h('h2');
  const meta = h('span', { class: 'muted small' });
  const head = h('div', { class: 'head' }, title, meta, h('span', { class: 'grow' }), h('span', { class: 'group' }, prevBtn, nextBtn));
  const numbers = h('div', { class: 'numbers' });
  const lineup = h('div', { class: 'lineup' }, panes.map((p) => p.fig));

  // Side by side, or one at a time on a phone; and where the explainer sits: the sixth cell of the grid, or under the picture.
  function layout() {
    st.single = isPhone();
    lineup.classList.toggle('single', st.single);
    seg.hidden = !st.single;
    panes.forEach((p, i) => { p.fig.classList.toggle('on', i === st.one); press(segBtns[i], i === st.one); });
    if (isPhone()) tip.after(about); else lineup.append(about);
  }

  function renderAnswer() {
    if (!cur) return;
    const c = cur.c;
    const show = revealed();
    const picked = guesses.get(c.id);
    const picking = st.guess && !show;
    press(guessBtn, st.guess); press(showBtn, show);
    showBtn.textContent = show ? 'Hide answer' : 'Show answer';
    showBtn.disabled = !!picked; // a guess cannot be taken back
    const hits = [...guesses].filter(([id, s]) => cases[byId.get(id)].truth === s).length;
    tally.textContent = guesses.size ? `Your guesses: ${hits} right of ${guesses.size} (${pct(hits / guesses.size)}, blind guessing gets 25%)` : '';
    hint.textContent = !picking ? '' : st.single
      ? 'Flip through A to D, then press Pick under the one you think a person corrected.'
      : 'Click the candidate you think a person corrected.';
    syncControls();

    title.textContent = nice(c.id);
    meta.textContent = `${nice(c.batch)}, image ${st.index + 1} of ${n}, ${c.bits} bit original`
      + (c.px_nm ? `, ${fix(c.px_nm * 2 * W / 1000, 0)} micrometres across` : ''); // px_nm is per full-size pixel; the web picture is half size
    prevBtn.disabled = st.index === 0; nextBtn.disabled = st.index === n - 1;

    const who = (s) => (s === c.truth ? h('span', { class: 'tag truth' }, 'Proofread') : h('span', { class: 'tag' }, WHO[c.slots[s].who]));
    panes.forEach((p, i) => {
      if (p.slot < 0) { p.cap.replaceChildren(h('b', {}, 'Picture'), h('span', { class: 'muted' }, 'no labels')); return; }
      const s = SLOTS[p.slot], info = c.slots[s];
      const isTruth = show && s === c.truth;
      p.well.classList.toggle('answer', isTruth);
      p.fig.classList.toggle('pickable', picking && !st.single);
      segBtns[i].classList.toggle('truth', isTruth);
      p.cap.replaceChildren(...[h('b', {}, `Candidate ${s}`),
        picking && h('button', { class: 'btn', onclick: () => pick(p.slot) }, `Pick ${s}`),
        show && (isTruth ? h('span', { class: 'tag truth' }, 'Proofread by a person')
          : [who(s), h('span', { class: 'muted num' }, `score ${fix(info.vs_truth.miou, 3)}`)]),
        picked === s && h('span', { class: s === c.truth ? 'good' : 'bad' }, s === c.truth ? 'Your pick, right' : 'Your pick, wrong')].flat().filter(Boolean));
    });

    // Per-candidate numbers, one row per measure so it fits a phone. Bold marks what a simple rule would pick from that row.
    const best = (f, sign) => {
      const v = SLOTS.map((s) => sign * f(c.slots[s])), m = Math.max(...v);
      const set = new Set(SLOTS.filter((_, i) => v[i] === m));
      return set.size < SLOTS.length ? set : new Set(); // a four-way tie picks nothing
    };
    const row = (name, what, text, picks) => [
      h('tr', { class: what ? 'has-what' : null }, h('th', {}, name),
        SLOTS.map((s) => h('td', { class: `num${picks?.has(s) ? ' pick' : ''}` }, text(c.slots[s], s)))),
      what && h('tr', { class: 'what' }, h('td', { colspan: SLOTS.length + 1 }, what))];
    const cls = (k) => [swatch(LAMELLA_CLASSES[k]), LAMELLA_CLASSES[k].name];
    const table = h('table', {},
      h('thead', {}, h('tr', {}, h('th', {}, show ? '' : 'Measured without the key'), SLOTS.map((s) => h('th', { class: 'num' }, s)))),
      h('tbody', {},
        show && row('Made by', null, (x, s) => who(s)),
        show && row('Score', 'Mean IoU against the proofread label: overlap per class, averaged. 1 is identical.', (x, s) => (s === c.truth ? '' : fix(x.vs_truth.miou, 3))),
        show && row('Pixels that match', 'Share of pixels given the same class as the proofread label.', (x, s) => (s === c.truth ? '' : pct(x.vs_truth.px, 2))),
        row(cls(1), 'Share of the picture given this label.', (x) => pct(x.cover[1], 2)),
        row(cls(2), null, (x) => pct(x.cover[2], 2)),
        row(cls(3), null, (x) => pct(x.cover[3], 3)),
        row(cls(4), 'Rule: least vacuum.', (x) => pct(x.cover[4], 2), best((x) => x.cover[4], -1)),
        row('Lamella pieces', 'Separate patches labelled lamella. A tidy label has one.', (x) => x.lamella_regions),
        row('Crack patches', 'Separate patches labelled cracks and holes.', (x) => x.crack_regions),
        row('Specks', 'Labelled patches under 64 pixels of the full-size picture. Rule: fewest.', (x) => x.specks, best((x) => x.specks, -1)),
        row('Edge signal', 'How much stronger the picture\'s edges are under this label\'s boundaries than on average. 1 is no better than chance. Rule: highest.', (x) => fix(x.edge, 2), best((x) => x.edge ?? -1, 1)),
        row('Grey evenness', 'Share of the picture\'s brightness variation the classes explain. Higher means each class is more uniform. Rule: highest.', (x) => fix(x.uniform, 4), best((x) => x.uniform, 1)),
        row('Agreement', 'Average overlap (mean IoU) with the other three candidates. 1 is identical. Rule: highest.', (x) => fix(x.agree, 3), best((x) => x.agree, 1))));

    // 4 x 4 agreement, shaded from the lowest value in the grid (white) to 1 (grey)
    const low = Math.min(...c.iou.flat());
    const shade = (v) => `rgba(22,24,26,${(0.22 * (v - low) / Math.max(1 - low, 1e-6)).toFixed(3)})`;
    const name = (s) => (show ? [s, h('small', {}, who(s))] : s);
    const grid = h('table', { class: 'grid' },
      h('thead', {}, h('tr', {}, h('th'), SLOTS.map((s) => h('th', {}, name(s))))),
      h('tbody', {}, SLOTS.map((s, i) => h('tr', {}, h('th', {}, name(s)), SLOTS.map((_, j) => (i === j
        ? h('td', { class: 'muted' }, '')
        : h('td', { class: 'num', style: { background: shade(c.iou[i][j]) } }, fix(c.iou[i][j], 3), h('small', {}, pct(c.px[i][j], 2)))))))));

    numbers.replaceChildren(
      h('div', {}, h('div', { class: 'scroll-x' }, table), h('p', { class: 'muted small', style: { marginTop: '8px' } },
        'Bold is the candidate a simple rule would pick from that row. How often each rule finds the proofread label is under "Across all images".')),
      h('div', {}, h('h3', {}, 'How much each pair agrees'), h('div', { class: 'scroll-x' }, grid), h('p', { class: 'muted small', style: { marginTop: '8px' } },
        'Large number: mean IoU, the overlap of two candidates averaged over the classes (1 is identical). Small number: share of pixels given the same class. Darker is closer.')));
  }

  const tip = h('p', { class: 'muted small', style: { marginTop: '8px' } }, zoomNote, phone
    ? 'Pinch or double tap to zoom. Once zoomed in, one finger pans.'
    : 'Double click to zoom in and back out, wheel to zoom further, drag to pan. All panes move together. Arrow keys change image.');
  const one = h('div', {},
    head,
    h('div', { class: 'tools' },
      h('label', {}, 'Overlay', h('input', { type: 'range', min: 0, max: 1, step: 0.05, value: st.opacity, 'aria-label': 'Overlay opacity', oninput: (e) => { st.opacity = +e.target.value; draw(); } })),
      h('span', { class: 'group' }, fillBtn, lineBtn),
      diffBtn,
      h('span', { class: 'grow' }),
      h('span', { class: 'group' }, guessBtn, showBtn)),
    h('div', { class: 'tools status' }, legend, diffNote, hint, tally),
    seg,
    lineup,
    tip,
    numbers);

  // ---------- across all images ----------
  const points = cases.flatMap((c) => SLOTS.map((s) => ({ id: c.id, slot: s, who: c.slots[s].who, x: c.slots[s].agree, y: c.slots[s].vs_truth.miou })));
  const lo = Math.floor(Math.min(...points.map((p) => Math.min(p.x, p.y))) * 10) / 10;
  // the plot is drawn at the size it is shown, so its text stays readable on a phone
  let PW = 900, PH = 460, M = { l: 62, r: 16, t: 16, b: 46 };
  const sx = (v) => M.l + (v - lo) / (1 - lo) * (PW - M.l - M.r);
  const sy = (v) => PH - M.b - (v - lo) / (1 - lo) * (PH - M.t - M.b);
  const plot = h('canvas', { role: 'img', 'aria-label': 'Agreement with the other three candidates against true score, one dot per candidate' });
  const plotBox = h('div', { class: 'plot' }, plot);
  const plotNote = h('div', { class: 'plotnote small' });
  let hot = null, touch = false;

  function drawPlot() {
    const w = plotBox.clientWidth;
    if (!w) return; // hidden
    const dpr = Math.min(2, devicePixelRatio || 1);
    PW = w; PH = Math.round(w < 600 ? w * 0.95 : w * 0.52);
    M = w < 600 ? { l: 46, r: 10, t: 12, b: 44 } : { l: 62, r: 16, t: 16, b: 46 };
    if (plot.width !== PW * dpr || plot.height !== PH * dpr) { plot.width = PW * dpr; plot.height = PH * dpr; }
    const g = plot.getContext('2d');
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, PW, PH);
    g.font = '12px "IBM Plex Sans", system-ui, sans-serif';
    g.lineWidth = 1;
    for (let v = lo; v <= 1.0001; v += 0.1) {
      g.strokeStyle = '#dfe1de'; g.fillStyle = '#6b7075';
      g.beginPath(); g.moveTo(sx(v), M.t); g.lineTo(sx(v), PH - M.b); g.moveTo(M.l, sy(v)); g.lineTo(PW - M.r, sy(v)); g.stroke();
      g.textAlign = 'center'; g.textBaseline = 'top'; g.fillText(v.toFixed(1), sx(v), PH - M.b + 6);
      g.textAlign = 'right'; g.textBaseline = 'middle'; g.fillText(v.toFixed(1), M.l - 8, sy(v));
    }
    g.strokeStyle = '#b9bcb8'; g.setLineDash([4, 4]); // equal line: true score = agreement
    g.beginPath(); g.moveTo(sx(lo), sy(lo)); g.lineTo(sx(1), sy(1)); g.stroke(); g.setLineDash([]);
    g.fillStyle = '#16181a'; g.textAlign = 'center'; g.textBaseline = 'bottom';
    g.fillText('Agreement with the other three (mean IoU)', (M.l + PW - M.r) / 2, PH - 6);
    g.save(); g.translate(w < 600 ? 4 : 14, (M.t + PH - M.b) / 2); g.rotate(-Math.PI / 2); g.textBaseline = 'top';
    g.fillText('True score (mean IoU against proofread)', 0, 0); g.restore();
    g.globalAlpha = 0.6;
    for (const who of ['model_3', 'model_2', 'model_1', 'proofread']) {
      g.fillStyle = WHO_COLOR[who];
      for (const p of points) if (p.who === who) { g.beginPath(); g.arc(sx(p.x), sy(p.y), 3.2, 0, 7); g.fill(); }
    }
    g.globalAlpha = 1;
    if (hot) { g.strokeStyle = '#16181a'; g.lineWidth = 1.5; g.beginPath(); g.arc(sx(hot.x), sy(hot.y), 6, 0, 7); g.stroke(); }
  }
  function nearest(e, reach) {
    const r = plot.getBoundingClientRect();
    const mx = (e.clientX - r.left) / r.width * PW, my = (e.clientY - r.top) / r.height * PH;
    let best = null, bd = reach * reach;
    for (const p of points) { const d = (sx(p.x) - mx) ** 2 + (sy(p.y) - my) ** 2; if (d < bd) { bd = d; best = p; } }
    return best;
  }
  function setHot(p) {
    hot = p; plot.style.cursor = p ? 'pointer' : '';
    plotNote.replaceChildren(...(p
      ? [h('span', { class: 'num' }, `${nice(p.id)}, slot ${p.slot}, ${p.who === 'proofread' ? 'the proofread label' : WHO[p.who]}: agreement ${fix(p.x, 3)}`
          + (p.who === 'proofread' ? '' : `, true score ${fix(p.y, 3)}`)),
        h('button', { class: 'btn', onclick: () => { location.hash = `#/fibsem/${p.id}`; } }, `Open ${nice(p.id)}`)]
      : [h('span', { class: 'muted' }, phone ? 'Tap a dot to see which image it is, then open it.' : 'Hover a dot to see which image it is. Click to open it.')]));
    drawPlot();
  }
  // mouse: hover names the dot, click opens it. touch: first tap names it (a finger is not precise), tapping it again or the button opens it
  plot.addEventListener('pointerdown', (e) => { touch = e.pointerType !== 'mouse'; });
  plot.addEventListener('pointermove', (e) => { if (e.pointerType !== 'mouse') return; const p = nearest(e, 10); if (p !== hot) setHot(p); });
  plot.addEventListener('click', (e) => {
    const p = nearest(e, touch ? 24 : 10);
    if (p && (!touch || p === hot)) location.hash = `#/fibsem/${p.id}`; else setHot(p);
  });
  const sizer = new ResizeObserver(drawPlot);
  sizer.observe(plotBox);

  const luck = 0.25 + 2 * Math.sqrt(0.25 * 0.75 / n); // two standard errors above blind guessing
  const ranks = [0, 0, 0, 0]; // where the proofread label lands when the four are sorted by agreement, most first
  for (const c of cases) ranks[SLOTS.filter((s) => c.slots[s].agree > c.slots[c.truth].agree).length]++;
  const modelRows = [['Mean IoU', (m) => fix(m.miou, 3)], ['Pixels that match', (m) => pct(m.px, 2)],
    ...[1, 2, 3, 4].map((k) => [[swatch(LAMELLA_CLASSES[k]), `${LAMELLA_CLASSES[k].name} IoU`], (m) => fix(m.class_iou[k], 3)])];
  const dot = (who) => h('span', { class: 'swatch', style: { background: WHO_COLOR[who], borderRadius: '50%' } });
  const all = h('div', { class: 'all' },
    h('p', { class: 'note small', style: { marginTop: '4px' } }, 'Everything on this page was worked out with the answer key, to see which no-key signals are worth pursuing. Opening an image from here does not reveal its answer.'),
    h('h2', {}, 'Can a simple rule find the proofread label?'),
    h('p', {}, `Each rule looks at the four candidates of one image, without the key, and picks one. The hit rate is how often that pick is the proofread label, over all ${n} images. Blind guessing gets 25% (the tick on each bar). With only ${n} images, a rule has to clear about ${pct(luck)} before it is more than luck, and more than that for rules chosen after looking at the key.`),
    h('table', { class: 'rules' },
      h('thead', {}, h('tr', {}, h('th', {}, 'Rule'), h('th', { class: 'num' }, 'Hit rate'))),
      h('tbody', {}, ix.rules.map((r) => h('tr', {},
        h('td', {}, r.name, h('small', {}, r.how)),
        h('td', { class: 'num' }, h('span', { class: `meter${r.after_key ? ' keyed' : ''}` }, h('i', { style: { width: pct(r.rate, 1) } }), h('u')), pct(r.rate, 1)))))),
    h('p', { class: 'muted small', style: { marginTop: '8px' } }, 'Grey bar: the rule was chosen after looking at the key, so its hit rate flatters it. Treat it as a lead to test, not a result.'),

    h('h2', {}, 'How close is each model to the proofread label?'),
    h('p', {}, 'IoU is overlap: the area two labels share divided by the area either covers, 1 for identical. Mean IoU averages it over the classes, so the tiny cracks class weighs as much as the large ones; the share of matching pixels is dominated by the large ones. The two rank the models differently.'),
    h('div', { class: 'scroll-x' }, h('table', {},
      h('thead', {}, h('tr', {}, h('th', {}, `Mean over ${n} images`), Object.keys(ix.models).map((who) => h('th', { class: 'num' }, dot(who), WHO[who])))),
      h('tbody', {}, modelRows.map(([label, f]) => h('tr', {}, h('th', {}, label), Object.values(ix.models).map((m) => h('td', { class: 'num' }, f(m)))))))),

    h('h2', {}, 'Does agreeing with the others mean being right?'),
    h('p', {}, `Every candidate is a dot. Among the three models, yes: agreement tracks the true score (correlation ${fix(ix.consensus.r, 2)}), and the model that agrees most with the others is the truly best model in ${ix.consensus.best_model_hits} of ${n} images. Part of that is built in, because one of "the others" is the proofread label itself.`),
    h('p', {}, `The proofread labels (blue, all at true score 1) do not sit furthest right, which is why "most agreement" does not find them. Sorted by agreement, the proofread label comes first in ${ranks[0]} images, second in ${ranks[1]}, third in ${ranks[2]} and last in ${ranks[3]}.`),
    h('p', { class: 'small key' }, Object.keys(WHO).map((who) => h('span', {}, dot(who), WHO[who]))),
    plotBox,
    plotNote);
  setHot(null);

  // ---------- frame ----------
  const oneBtn = h('button', { class: 'btn', onclick: () => go(st.index) }, 'One image');
  const allBtn = h('button', { class: 'btn', onclick: () => { location.hash = '#/fibsem/all'; } }, 'Across all images');
  const stage = h('div', { class: 'stage' }, h('div', { class: 'tools', style: { marginTop: '0' } }, h('span', { class: 'group' }, oneBtn, allBtn)), one, all);
  root.append(h('style', {}, CSS), h('div', { class: 'split fib' }, rail, stage));
  layout();
  const mq = matchMedia('(max-width: 760px)'); // rotating a phone or resizing the window moves the explainer
  const relayout = () => { layout(); renderAnswer(); if (!st.all) railButtons[st.index].scrollIntoView({ block: 'nearest', inline: 'center' }); };
  mq.addEventListener('change', relayout);

  function route(params) {
    const all_ = params[0] === 'all';
    if (all_ !== st.all) { stage.scrollTop = 0; root.scrollTop = 0; } // desktop scrolls the stage, a phone the whole view
    st.all = all_;
    press(oneBtn, !st.all); press(allBtn, st.all);
    one.hidden = st.all; all.hidden = !st.all;
    if (st.all) { railButtons.forEach((b) => b.removeAttribute('aria-current')); drawPlot(); return; }
    const i = byId.get(params[0]) ?? st.index;
    const same = cur && cur.c === cases[i];
    st.index = i;
    railButtons.forEach((b, j) => (j === i ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')));
    railButtons[i].scrollIntoView({ block: 'nearest', inline: 'center' });
    if (same) return;
    st.shown = false;
    load(cases[i]);
  }

  function onKey(e) {
    if (st.all || e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
    const step = { ArrowLeft: -1, ArrowUp: -1, ArrowRight: 1, ArrowDown: 1 }[e.key];
    if (!step) return;
    e.preventDefault();
    go(st.index + step);
  }
  addEventListener('keydown', onKey);
  route(params);

  return { route, unmount() { removeEventListener('keydown', onKey); mq.removeEventListener('change', relayout); sizer.disconnect(); cleanup.forEach((f) => f()); loadToken++; } };
}
