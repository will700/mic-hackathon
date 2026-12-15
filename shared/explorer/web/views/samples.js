// Samples tab: what the three samples are, in pictures. Flipbooks of one 3D case per set, synced to a rotating 3D view.
// Data: data/_web/samples (prep/samples.py). Numbers in the text come from that script and from
// docs/notes/2026-12-15-vesicle-first-numbers.md and docs/notes/2026-12-15-placenta-first-look.md.
import { h, data, notBuilt, TRUTH, LAMELLA_CLASSES } from '../lib.js';

const CSS = `
.sp section { padding: 36px 0; border-top: 1px solid var(--line); }
.sp section:first-of-type { border-top: 0; padding-top: 0; }
.sp .lede { font-size: 17px; color: var(--muted); max-width: 64ch; }
.sp .trio { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin: 20px 0; }
.sp .trio a { text-decoration: none; display: grid; gap: 6px; }
.sp .trio .well { aspect-ratio: 3 / 2; }
.sp .trio .well img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.sp .trio small { color: var(--muted); font-size: 13px; line-height: 1.35; }
.sp .ruler svg { display: block; width: 100%; min-width: 620px; height: auto; }
.sp .ruler text { font-size: 11px; fill: var(--muted); font-family: var(--font); }
.sp .ruler .lab { font-size: 12.5px; fill: var(--ink); }
.sp .grid2 { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 32px; align-items: start; }
.sp .col { display: grid; gap: 14px; min-width: 0; }
.sp .over { position: absolute; inset: 0; width: 100%; height: 100%; transition: opacity .35s; }
.sp .pair { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 8px; }
.sp .cap { font-size: 13px; color: var(--muted); margin: 0; }
.sp .cap b { color: var(--ink); font-weight: 500; }
.sp .key { display: flex; flex-wrap: wrap; gap: 4px 16px; font-size: 13px; color: var(--muted); }
.sp dl { display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 6px 16px; margin: 0; }
.sp dt { color: var(--muted); }
.sp dd { margin: 0; }
.sp ul { margin: 0; padding-left: 1.1em; display: grid; gap: 7px; }
.sp li { max-width: 64ch; }
.sp .gallery { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; }
.sp .gallery button { aspect-ratio: 3 / 2; padding: 0; border: 2px solid transparent; cursor: pointer; }
.sp .gallery button[aria-pressed="true"] { border-color: var(--ink); }
.sp .gallery img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.sp .stack { display: flex; height: 22px; border-radius: 4px; overflow: hidden; gap: 2px; }
.sp .stack span { display: block; }
.sp .tools input[type="range"] { flex: 1 1 140px; }
.sp .choice { flex-wrap: wrap; max-width: 100%; }
.sp .z { min-width: 6.5em; text-align: right; color: var(--muted); }
.sp .chart { position: relative; }
.sp .chart svg { display: block; width: 100%; height: auto; overflow: visible; }
.sp .chart text { font-size: 11px; fill: var(--muted); font-family: var(--font); }
.sp .tip { position: absolute; pointer-events: none; background: var(--surface); border: 1px solid var(--line); padding: 5px 8px; border-radius: 4px; font-size: 12px; white-space: nowrap; transform: translate(-50%, -115%); }
@media (max-width: 760px) {
  .sp .grid2 { grid-template-columns: minmax(0, 1fr); }
  .sp .trio { grid-template-columns: minmax(0, 1fr); }
  .sp .trio a { grid-template-columns: 110px minmax(0, 1fr); align-items: center; column-gap: 12px; }
  .sp .trio .well { grid-row: span 2; }
  .sp .gallery { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}`;

const D = 'data/samples/';
const LAM_GREY = '#c9ccc8';
const lamColor = id => LAMELLA_CLASSES[id].color || LAM_GREY;

function html(s) { const t = document.createElement('template'); t.innerHTML = s.trim(); return t.content; }

export async function mount(root, params = []) {
  const stats = await data('samples/stats.json');
  if (!stats) { root.append(notBuilt('The Samples tab', 'samples.py')); return; }
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cleanups = [];

  const page = h('div', { class: 'page sp' }, h('style', {}, CSS));
  page.append(html(`
<section>
  <h1>The three samples</h1>
  <p class="lede">Three very different things to look at: a frozen slab of cell being cut thin by an ion beam, nerve endings full of tiny bubbles, and a block of human placenta. Here is what each one is, what the files hold, and what a first look found.</p>
  <div class="trio">
    <a href="#/samples/lamella"><div class="well"><img src="${D}lam_0.webp" alt=""><img src="${D}lam_0_proofread.png" alt=""></div><h3>Lamella</h3><small>2D electron images of a slab being milled. 169 images.</small></a>
    <a href="#/samples/vesicles"><div class="well"><img src="${D}ves_hero.webp" alt=""><img src="${D}ves_hero_gt.png" alt=""></div><h3>Synaptic vesicles</h3><small>3D cryo-electron tomograms of mouse brain. 47 volumes.</small></a>
    <a href="#/samples/placenta"><div class="well"><img src="${D}pla_hero.webp" alt=""><img src="${D}pla_hero_gt.png" alt=""></div><h3>Placenta</h3><small>3D synchrotron X-ray CT of human placenta. 20 volumes.</small></a>
  </div>
  <h3>How big are these things?</h3>
  <div class="ruler scroll-x"><svg viewBox="0 0 900 120" role="img" aria-label="Typical sizes on a log scale from 1 nanometre to 1 millimetre"></svg></div>
  <p class="cap">Typical sizes from the literature, log scale. Not measured from our files: none of them carries a pixel size.</p>
</section>

<section id="sp-lamella">
  <h2>Lamella: a window cut into frozen cells</h2>
  <p class="muted">An electron beam only sees through ice a few hundred nanometres thick, and a cell is far thicker. So a focused ion beam mills away material above and below until a slab 100 to 200 nm thick is left: the lamella. A platinum layer (GIS) is laid down first to shield its front edge. These are scanning electron images taken during milling. The organisers' software segments each one to decide where to cut next, so a bad segmentation means a bad cut.</p>
  <div class="grid2">
    <div class="col">
      <div class="well" style="aspect-ratio:3/2"><img data-k="lamImg" src="${D}lam_0.webp" alt="Electron image of a lamella between two milled trenches"><img data-k="lamOver" class="over" src="${D}lam_0_proofread.png" alt=""></div>
      <div class="tools">
        <span class="choice" data-k="lamChoice">
          <button class="btn" data-lam="proofread">Proofread</button><button class="btn" data-lam="model_1">Model 1</button><button class="btn" data-lam="model_2">Model 2</button><button class="btn" data-lam="model_3">Model 3</button><button class="btn" data-lam="none">Image</button>
        </span>
        <button class="btn" data-k="lamPlay">Cycle</button>
      </div>
      <div class="key">${[2, 1, 4, 3].map(i => `<span><i class="swatch" style="background:${lamColor(i)}"></i>${LAMELLA_CLASSES[i].name}</span>`).join('')}</div>
      <p class="cap"><b>The four candidates for one image.</b> One was corrected by a person, three come from models. In the files the four slots are shuffled per image. The differences are small: watch the lamella's lower edge and the platinum line.</p>
      <div class="gallery" data-k="lamGallery"></div>
      <p class="cap">More images with their proofread labels. Tap one to load it. The lamella shrinks as milling goes on; debris and stripes appear; cracks are rare.</p>
    </div>
    <div class="col">
      <dl>
        <dt>Images</dt><dd>169, each 1536 × 1024 pixels, 8 or 16 bit</dd>
        <dt>Candidates</dt><dd>4 per image: 1 proofread, 3 from models</dd>
        <dt>Answer</dt><dd>All 169 (<code>key.csv</code>)</dd>
        <dt>Held back</dt><dd>169 more images, kept by the organisers to test our method</dd>
      </dl>
      <h3>Where the pixels go (proofread labels, mean of 169)</h3>
      <div class="stack" data-k="lamBar"></div>
      <div class="key" data-k="lamBarKey"></div>
      <h3>What we noticed</h3>
      <ul>
        <li>The one set we can score ourselves on: every image has its answer. The task is sharp: find the proofread label among four.</li>
        <li>The lamella is about 12% of the image and cracks 0.1%, so one missed crack barely moves a pixel score.</li>
        <li>The geometry is fixed: platinum on top, a slab, vacuum above and below. A label that breaks that order is suspect.</li>
        <li>These images also exist in a public dataset. Using it to find the proofread labels is not allowed.</li>
      </ul>
    </div>
  </div>
</section>

<section id="sp-vesicles">
  <h2>Synaptic vesicles: bubbles of neurotransmitter</h2>
  <p class="muted">Where one nerve cell talks to the next, its ending is packed with synaptic vesicles: membrane bubbles about 40 nm across, each holding a dose of neurotransmitter. Cryo-electron tomography tilts a frozen sample in the beam and rebuilds a 3D volume. The result is noisy, and blurred along the beam because the sample can't be tilted all the way round.</p>
  <div class="grid2">
    <div class="col">
      <div class="pair">
        <div class="well" style="aspect-ratio:1"><canvas data-k="vesFlip" aria-label="Slices through tomogram CryoET008"></canvas></div>
        <div class="well" style="aspect-ratio:1"><canvas data-k="ves3d" aria-label="Every labelled vesicle in 3D, rotating"></canvas></div>
      </div>
      <div class="tools">
        <button class="btn" data-k="vesPlay">Pause</button>
        <button class="btn" data-k="vesMask" aria-pressed="true">Answer</button>
        <input type="range" data-k="vesZ" min="0" value="0" aria-label="Slice">
        <span class="z num" data-k="vesZr"></span>
      </div>
      <p class="cap"><b>Left:</b> tomogram CryoET008 slice by slice, the true answer in blue. <b>Right:</b> every labelled vesicle as a sphere in the box of the tomogram, with the current slice as a plane. The volume is a thin slab: 512 × 512 pixels across, 103 slices deep.</p>
      <h3>How close is each candidate to the answer? (CryoET008)</h3>
      <div class="chart" data-k="vesChart"></div>
      <p class="cap">Dice overlap with the answer, one dot per candidate; 1 is perfect. Tap a dot for details.</p>
    </div>
    <div class="col">
      <dl>
        <dt>Volumes</dt><dd>47 tomograms, 512 × 512, 25 to 135 slices, 32-bit float</dd>
        <dt>Candidates</dt><dd>8 per volume (376 in all), 0/1 masks</dd>
        <dt>Answer</dt><dd>5 volumes: CryoET008, 020, 024, 030, 042</dd>
        <dt>Label</dt><dd>1 = vesicle membrane</dd>
      </dl>
      <h3>What we noticed</h3>
      <ul>
        <li>The labels are hollow shells, the membrane only. Only 0.6% of CryoET008 is labelled.</li>
        <li>The vesicles cluster in one corner, the nerve ending.</li>
        <li>All 8 candidates are close (Dice 0.81 to 0.89). Some only leave parts out, others only add: they look like the answer made thinner or thicker on purpose.</li>
        <li>Two candidates break into 1,300 to 1,700 pieces against 163 in the answer: speckle a shape check would catch.</li>
        <li>A vesicle should be round and about the size of its neighbours. That is the physics check for this set.</li>
      </ul>
      <p class="cap">More in <code>docs/notes/2026-12-15-vesicle-first-numbers.md</code> and the Vesicles tab.</p>
    </div>
  </div>
</section>

<section id="sp-placenta">
  <h2>Placenta: a tree bathed in blood</h2>
  <p class="muted">The placenta swaps oxygen and nutrients between mother and baby. The baby's side grows a branching villous tree whose finest branches, tens of micrometres wide, sit in a pool of the mother's blood. Synchrotron X-ray CT images a block of tissue in 3D without cutting it. The label marks the tree, so a good one should be one large connected object.</p>
  <div class="grid2">
    <div class="col">
      <div class="pair">
        <div class="well" style="aspect-ratio:1"><canvas data-k="plaFlip" aria-label="Slices through volume WL011"></canvas></div>
        <div class="well" style="aspect-ratio:1"><canvas data-k="pla3d" aria-label="Surface of the labelled tissue in 3D, rotating"></canvas></div>
      </div>
      <div class="tools">
        <button class="btn" data-k="plaPlay">Pause</button>
        <button class="btn" data-k="plaMask" aria-pressed="true">Answer</button>
        <input type="range" data-k="plaZ" min="0" value="0" aria-label="Slice">
        <span class="z num" data-k="plaZr"></span>
      </div>
      <p class="cap"><b>Left:</b> volume WL011, every 8th slice, the answer outlined in blue. <b>Right:</b> the surface of the labelled tissue as points (4× downsampled), cut by the current slice; points above the cut are faded.</p>
      <div class="pair">
        <div class="col" style="gap:6px"><div class="well" style="aspect-ratio:1"><img src="${D}pla_hero.webp" alt=""><img class="over" src="${D}pla_agree.png" alt=""></div>
          <p class="cap"><b>Where the 10 candidates agree</b>, middle slice. Stronger orange means more candidates mark the pixel. Note the hard-edged squares and discs.</p></div>
        <div class="col" style="gap:6px"><div class="well" style="aspect-ratio:1"><img src="${D}pla_hero.webp" alt=""><img class="over" src="${D}pla_hero_gt.png" alt=""></div>
          <p class="cap"><b>The answer on the same slice.</b> Its edges step in straight lines in places, which looks like hand correction.</p></div>
      </div>
      <h3>How close is each candidate to the answer? (WL011)</h3>
      <div class="chart" data-k="plaChart"></div>
      <p class="cap">Dice overlap with the answer, one dot per candidate. The ringed pair are the same file.</p>
    </div>
    <div class="col">
      <dl>
        <dt>Volumes</dt><dd>20 blocks, 512 × 512 × 512, 32-bit float (512 MB each)</dd>
        <dt>Candidates</dt><dd>10 per volume (200 in all), 0/1 masks</dd>
        <dt>Answer</dt><dd>2 volumes: WL011 and WL019</dd>
        <dt>Label</dt><dd>1 = villous tree</dd>
      </dl>
      <h3>What we noticed</h3>
      <ul>
        <li>The label covers 85% of WL011. The unlabelled parts are smooth patches, which fits them being the blood space. Worth confirming with the organisers.</li>
        <li>Every candidate under-labels: each misses 15% to 42% of the tree and adds at most 5%. Dice 0.73 to 0.91.</li>
        <li>Square blocks and round discs that no network would draw: the answer with shapes cut out or pasted in.</li>
        <li>Four candidate pairs are byte-for-byte copies, two of them in the volumes with an answer (WL011 035 = 073, WL019 017 = 030). A ranking should give copies the same score.</li>
        <li>One connected piece holds 99.96% of the answer. "One big tree" holds; the rest are specks.</li>
      </ul>
      <p class="cap">More in <code>docs/notes/2026-12-15-placenta-first-look.md</code>.</p>
    </div>
  </div>
</section>`));
  root.append(page);
  const $ = k => page.querySelector(`[data-k="${k}"]`);

  /* ruler */
  {
    const svg = page.querySelector('.ruler svg'), NS = 'http://www.w3.org/2000/svg';
    const x0 = 30, x1 = 870, X = v => x0 + Math.log10(v) / 6 * (x1 - x0);
    const el = (t, a, txt) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); if (txt) e.textContent = txt; svg.append(e); };
    el('line', { x1: x0, x2: x1, y1: 86, y2: 86, stroke: 'var(--line)', 'stroke-width': 2 });
    [[1, '1 nm'], [10, '10 nm'], [100, '100 nm'], [1e3, '1 µm'], [1e4, '10 µm'], [1e5, '100 µm'], [1e6, '1 mm']].forEach(([v, t]) => {
      el('line', { x1: X(v), x2: X(v), y1: 80, y2: 92, stroke: 'var(--muted)' });
      el('text', { x: X(v), y: 110, 'text-anchor': 'middle' }, t);
    });
    [[40, 'Synaptic vesicle', '~40 nm', 0], [150, 'Lamella thickness', '100 to 200 nm', 1], [12e3, 'Lamella width', '~12 µm', 0], [6e4, 'Finest villi', 'tens of µm', 1]].forEach(([v, name, size, row]) => {
      const y = row ? 50 : 22;
      el('line', { x1: X(v), x2: X(v), y1: y + 8, y2: 86, stroke: 'var(--ink)', 'stroke-width': 1.5 });
      el('circle', { cx: X(v), cy: 86, r: 4.5, fill: 'var(--ink)' });
      el('text', { x: X(v) + 7, y, class: 'lab' }, name);
      el('text', { x: X(v) + 7, y: y + 14 }, size);
    });
  }

  /* lamella */
  {
    const over = $('lamOver'), base = $('lamImg'), play = $('lamPlay');
    const chips = [...page.querySelectorAll('[data-lam]')];
    const order = ['proofread', 'model_1', 'model_2', 'model_3'];
    let idx = 0, cur = 0, timer = null;
    const show = role => {
      chips.forEach(c => c.setAttribute('aria-pressed', c.dataset.lam === role));
      over.style.opacity = role === 'none' ? 0 : 1;
      if (role !== 'none') over.src = `${D}lam_${cur}_${cur === 0 ? role : 'proofread'}.png`;
    };
    const gal = [1, 2, 3, 4, 5].map(i => {
      const b = h('button', { class: 'well', 'aria-label': `Lamella example ${i + 1}`, onclick: () => { stop(); setImage(i); } });
      b.innerHTML = `<img src="${D}lam_${i}.webp" alt=""><img src="${D}lam_${i}_proofread.png" alt="">`;
      $('lamGallery').append(b); return b;
    });
    const setImage = i => {
      cur = i; base.src = `${D}lam_${i}.webp`;
      chips.forEach(c => { if (c.dataset.lam.startsWith('model')) c.disabled = i !== 0; });
      gal.forEach((g, k) => g.setAttribute('aria-pressed', k + 1 === i));
      show('proofread');
    };
    const stop = () => { clearInterval(timer); timer = null; play.setAttribute('aria-pressed', 'false'); };
    const start = () => { if (cur !== 0) setImage(0); timer = setInterval(() => { idx = (idx + 1) % 4; show(order[idx]); }, 1600); play.setAttribute('aria-pressed', 'true'); };
    chips.forEach(c => c.addEventListener('click', () => { stop(); show(c.dataset.lam); }));
    play.addEventListener('click', () => (timer ? stop() : start()));
    show('proofread');
    if (!reduce) start();
    cleanups.push(stop);

    const fr = stats.lamella.class_frac_mean;
    [0, 4, 2, 1, 3].forEach(id => {
      const v = 100 * fr[id], c = lamColor(id), n = LAMELLA_CLASSES[id].name;
      $('lamBar').append(h('span', { style: { flex: `${Math.max(v, 0.4)} 0 0`, background: c }, title: `${n}: ${v.toFixed(1)}%` }));
      $('lamBarKey').append(h('span', {}, h('i', { class: 'swatch', style: { background: c } }), `${n} `, h('b', { class: 'num' }, `${v.toFixed(1)}%`)));
    });
  }

  /* flipbook + 3D */
  function proj(wx, wy, wz, a, e) {
    const rx = wx * Math.cos(a) - wy * Math.sin(a), ry = wx * Math.sin(a) + wy * Math.cos(a);
    return [rx, -wz * Math.cos(e) + ry * Math.sin(e), ry * Math.cos(e) + wz * Math.sin(e)];
  }
  function ctx2d(c) { const d = Math.min(2, devicePixelRatio || 1); c.width = 512 * d; c.height = 512 * d; const g = c.getContext('2d'); g.scale(d, d); return g; }
  function boxAndPlane(g, [hx, hy, hz], s, a, e, cx, cy, planeZ) {
    const P = (x, y, z) => { const p = proj(x, y, z, a, e); return [cx + p[0] * s, cy + p[1] * s]; };
    const cs = [];
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) cs.push([sx * hx, sy * hy, sz * hz]);
    g.strokeStyle = 'rgba(220,225,230,0.25)'; g.lineWidth = 1;
    for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++)
      if (cs[i].filter((v, k) => v !== cs[j][k]).length === 1) { g.beginPath(); g.moveTo(...P(...cs[i])); g.lineTo(...P(...cs[j])); g.stroke(); }
    g.beginPath(); [[-hx, -hy], [hx, -hy], [hx, hy], [-hx, hy]].forEach(([x, y], i) => (i ? g.lineTo : g.moveTo).call(g, ...P(x, y, planeZ)));
    g.closePath(); g.fillStyle = 'rgba(255,255,255,0.08)'; g.fill(); g.strokeStyle = 'rgba(255,255,255,0.6)'; g.lineWidth = 1.2; g.stroke();
  }
  const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });

  function viewer(p, o) {
    const fg = ctx2d($(p + 'Flip')), g3 = ctx2d($(p + '3d'));
    const slider = $(p + 'Z'), zr = $(p + 'Zr'), playB = $(p + 'Play'), maskB = $(p + 'Mask');
    const n = o.zs.length;
    let k = 0, dir = 1, playing = !reduce, showMask = true, angle = 0.6, last = 0, acc = 0, visible = false, drawn = false, raf = 0, dead = false;
    slider.max = n - 1;
    const setPlay = v => { playing = v; playB.textContent = v ? 'Pause' : 'Play'; };
    setPlay(playing);
    playB.addEventListener('click', () => setPlay(!playing));
    maskB.addEventListener('click', () => { showMask = !showMask; maskB.setAttribute('aria-pressed', showMask); });
    slider.addEventListener('input', () => { k = +slider.value; setPlay(false); });
    const io = new IntersectionObserver(es => { visible = es[0].isIntersecting; });
    io.observe($(p + 'Flip'));
    cleanups.push(() => { dead = true; cancelAnimationFrame(raf); io.disconnect(); });
    Promise.all([img(D + o.sheet), img(D + o.mask), o.points]).then(([sheet, ms, pts]) => {
      const T = 256, cols = 8;
      const frame = t => {
        if (dead) return;
        const dt = Math.min(64, t - (last || t)); last = t;
        if (visible || !drawn) {
          drawn = true;
          if (playing && visible) {
            acc += dt; angle += dt * 0.00025;
            if (acc > o.ms) { acc = 0; k += dir; if (k >= n - 1 || k <= 0) { dir = -dir; k = Math.max(0, Math.min(n - 1, k)); } }
          }
          const sx = (k % cols) * T, sy = Math.floor(k / cols) * T;
          fg.drawImage(sheet, sx, sy, T, T, 0, 0, 512, 512);
          if (showMask) fg.drawImage(ms, sx, sy, T, T, 0, 0, 512, 512);
          slider.value = k; zr.textContent = `slice ${o.zs[k]} of ${o.depth}`;
          g3.clearRect(0, 0, 512, 512);
          o.draw3d(g3, pts, angle, o.zs[k]);
        }
        raf = requestAnimationFrame(frame);
      };
      raf = requestAnimationFrame(frame);
    });
  }
  const json = u => fetch(D + u).then(r => r.json());
  const [tr, tg, tb] = [1, 3, 5].map(i => parseInt(TRUTH.slice(i, i + 2), 16));

  const vz = stats.vesicles.zs, vd = stats.vesicles.shape[0];
  viewer('ves', {
    sheet: 'ves_sheet.webp', mask: 'ves_mask_sheet.png', zs: vz, depth: vd, ms: 90, points: json('ves_points.json'),
    draw3d(g, pts, a, z) {
      const e = 0.62, s = 0.62, cx = 256, cy = 262, hz = vd / 2;
      boxAndPlane(g, [256, 256, hz], s, a, e, cx, cy, hz - z);
      const P = pts.map(([x, y, zz, r]) => { const p = proj(x - 256, y - 256, hz - zz, a, e); return [cx + p[0] * s, cy + p[1] * s, p[2], r * s, zz]; }).sort((p, q) => p[2] - q[2]);
      for (const [x, y, d, r, zz] of P) {
        const l = 0.55 + 0.45 * Math.max(-1, Math.min(1, d / 260));
        const gr = g.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r);
        gr.addColorStop(0, `rgba(210,225,255,${0.95 * l})`); gr.addColorStop(0.6, `rgba(${tr},${tg},${tb},${0.9 * l})`); gr.addColorStop(1, `rgba(15,40,120,${0.85 * l})`);
        g.beginPath(); g.arc(x, y, Math.max(1.5, r), 0, 7); g.fillStyle = gr; g.fill();
        if (Math.abs(zz - z) < 8) { g.strokeStyle = '#fff'; g.lineWidth = 1.4; g.stroke(); }
      }
    },
  });

  const pz = stats.placenta.zs, pd = stats.placenta.shape[0], h2 = pd / 8;  // points live on a 4x downsampled grid
  viewer('pla', {
    sheet: 'pla_sheet.webp', mask: 'pla_mask_sheet.png', zs: pz, depth: pd, ms: 110,
    points: json('pla_points.json').then(f => Float32Array.from(f)),
    draw3d(g, A, a, z) {
      const e = 0.5, s = 2.05 * 64 / h2, cx = 256, cy = 262, zc = z / 4;
      boxAndPlane(g, [h2, h2, h2], s, a, e, cx, cy, h2 - zc);
      const ca = Math.cos(a), sa = Math.sin(a), ce = Math.cos(e), se = Math.sin(e);
      for (let i = 0; i < A.length; i += 3) {
        const x = A[i] - h2, y = A[i + 1] - h2, zz = A[i + 2], wz = h2 - zz;
        const rx = x * ca - y * sa, ry = x * sa + y * ca, d = ry * ce + wz * se;
        if (zz < zc) g.fillStyle = 'rgba(120,150,255,0.07)';
        else { const l = 0.45 + 0.55 * (d + 90) / 180; g.fillStyle = `rgba(${Math.round(30 + 120 * l)},${Math.round(70 + 120 * l)},255,0.85)`; }
        g.fillRect(cx + rx * s, cy + (-wz * ce + ry * se) * s, 1.7, 1.7);
      }
    },
  });

  /* dot strips: true Dice per candidate (from the notes) */
  function strip(host, rows) {
    const NS = 'http://www.w3.org/2000/svg', W = 560, x0 = 16, x1 = W - 16, lo = 0.7, hi = 0.95, X = v => x0 + (v - lo) / (hi - lo) * (x1 - x0);
    const svg = document.createElementNS(NS, 'svg'); svg.setAttribute('viewBox', `0 0 ${W} 74`); svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', rows.map(r => `candidate ${r[0]}: Dice ${r[1]}`).join(', '));
    let s = '';
    for (let t = lo; t <= hi + 1e-9; t += 0.05) s += `<line x1="${X(t)}" x2="${X(t)}" y1="14" y2="50" stroke="var(--line)"/><text x="${X(t)}" y="66" text-anchor="middle">${t.toFixed(2)}</text>`;
    s += `<line x1="${x0}" x2="${x1}" y1="32" y2="32" stroke="var(--line)" stroke-width="1.5"/>`;
    const seen = {};
    rows.forEach(([name, v, , dup]) => {
      const off = (seen[v] = (seen[v] || 0) + 1) - 1, cy = 32 - off * 13;
      s += `<circle cx="${X(v)}" cy="${cy}" r="6" fill="var(--ink)" stroke="var(--surface)" stroke-width="2"/>`;
      if (dup) s += `<circle cx="${X(v)}" cy="${cy}" r="10" fill="none" stroke="var(--ink)" stroke-width="1.2"/>`;
      s += `<circle data-i="${name}" cx="${X(v)}" cy="${cy}" r="14" fill="transparent" style="cursor:pointer"/>`;
    });
    svg.innerHTML = s; host.append(svg);
    const tip = h('div', { class: 'tip', hidden: true }); host.append(tip);
    const on = ev => {
      const t = ev.target.closest('[data-i]'); if (!t) { tip.hidden = true; return; }
      const r = rows.find(r => r[0] === t.dataset.i), b = host.getBoundingClientRect(), c = t.getBoundingClientRect();
      tip.innerHTML = `candidate ${r[0]}, Dice ${r[1].toFixed(3)}<br>${r[2]}`;
      tip.style.left = `${c.left + c.width / 2 - b.left}px`; tip.style.top = `${c.top - b.top}px`; tip.hidden = false;
    };
    svg.addEventListener('pointermove', on); svg.addEventListener('pointerdown', on);
    svg.addEventListener('pointerleave', () => { tip.hidden = true; });
  }
  strip($('vesChart'), [
    ['094', .865, '184 pieces, adds nothing'], ['106', .810, '1,729 pieces (speckle)'], ['199', .832, '161 pieces, adds nothing'], ['222', .824, '155 pieces, misses nothing'],
    ['293', .888, '157 pieces, misses nothing'], ['318', .812, '178 pieces, adds nothing'], ['356', .881, '156 pieces, adds nothing'], ['376', .865, '1,309 pieces (speckle)'],
  ]);
  strip($('plaChart'), [
    ['010', .886, 'misses 20%, adds 0%'], ['035', .888, 'misses 15%, adds 5%, same file as 073', 1], ['039', .912, 'misses 16%, adds 1%'], ['061', .846, 'misses 27%, adds 0%'],
    ['073', .888, 'misses 15%, adds 5%, same file as 035', 1], ['128', .832, 'misses 29%, adds 0%'], ['147', .893, 'misses 19%, adds 0%'], ['149', .888, 'misses 20%, adds 0%'],
    ['171', .843, 'misses 27%, adds 0%'], ['190', .727, 'misses 42%, adds 1%'],
  ]);

  const route = ([part]) => { if (part) page.querySelector(`#sp-${part}`)?.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' }); };
  route(params);
  return { route, unmount: () => cleanups.forEach(f => f()) };
}
