// The mock-up's three screens: #/ (queue), #/case/<id> and #/start. It shows what is in results/ and works out no score.
// Plain scripts, so index.html opens straight from disk with no server.
const $ = (s, el = document) => el.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const icon = (n, size = 16) => `<svg class="icon" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" aria-hidden="true">${ICONS[n]}</svg>`;
const CASES = Object.fromEntries(RESULTS.cases.map((c) => [c.id, c]));
const OBJECT = { lamella: 'Lamella', vesicle: 'Vesicles', placenta: 'Placenta' };
const ROUTES = {
  review: { name: 'Needs you', icon: 'review', what: 'The tool is not sure. You decide.' },
  accept: { name: 'Accepted', icon: 'accept', what: 'The best mask goes ahead.' },
  reject: { name: 'Sent back', icon: 'reject', what: 'No mask is good enough.' },
};
const SAID = { real: 'real problem', fine: 'looks fine' };
const PILLARS = { fit: 'Fits the image', physics: 'Right shape', others: 'Matches others' };
const CUTS = { relaxed: 'Relaxed', middle: 'Middle', strict: 'Strict' };
const CLASS_RGB = [null, [245, 166, 35], [46, 158, 79], [229, 56, 59], [242, 210, 27]], SINGLE = [40, 184, 176], SUSPECT = [255, 79, 163];

// What the person said is kept apart from what the tool said. The person always wins.
let store = {};
try { store = JSON.parse(localStorage.getItem('answers-v1')) || {}; } catch { /* first visit, or storage is off */ }
store.cases ||= {}; store.cut ||= 'middle';
const save = () => { try { localStorage.setItem('answers-v1', JSON.stringify(store)); } catch { /* answers then last until reload */ } };
const said = (c) => store.cases[c.id] || {};
const route = (c) => said(c).outcome || c.verdict[store.cut];
const best = (c) => c.masks[c.order[0]];
const toCheck = (c) => (c.error ? Infinity : best(c).flags.reduce((n, f) => n + f.size, 0) / (c.size[0] * c.size[1] * c.slices));
const inRoute = (r) => RESULTS.cases.filter((c) => route(c) === r).sort((a, b) => toCheck(b) - toCheck(a));
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;

const notice = () => (RESULTS.placeholder ? `<div class="notice">${icon('info')} Mock-up. The images and masks are real. The scores and cut-offs are placeholders.</div>` : '');
const routeChip = (r) => `<span class="route ${r}">${icon(ROUTES[r].icon, 14)}${ROUTES[r].name}</span>`;
const thumb = (c) => {
  const f = c.masks.length ? best(c).flags : [];
  const z = f[0]?.z, [w, h] = c.size;
  return `<span class="thumb">${c.error ? icon('alert', 24) : `<img src="results/${esc(c.id)}_thumb.webp" alt="" loading="lazy"><svg viewBox="${c.slices > 1 ? '0 43 256 170' : `0 0 ${w} ${h}`}" preserveAspectRatio="none">${f.filter((x) => x.z === z).map((x) => `<path class="outline" d="${x.path}"/>`).join('')}</svg>`}</span>`;
};

/* Queue */
let tab = 'review';
function queue() {
  const list = inRoute(tab), n = (r) => inRoute(r).length;
  const mine = RESULTS.cases.filter((c) => said(c).outcome).length;
  $('#app').innerHTML = `${notice()}
  <header class="top"><a class="brand" href="#/">Segmentation check</a><span class="grow"></span>
    <a class="btn quiet" href="#/start">Run it yourself</a>
    <button class="btn" id="export" aria-label="Export decisions">${icon('export')}Export decisions</button></header>
  <main class="queue">
    <div class="queue-head">
      <div><h1>${n('review') ? `${plural(n('review'), 'case')} need${n('review') === 1 ? 's' : ''} you` : 'Nothing needs you'}</h1>
        <p>The tool checked ${plural(RESULTS.cases.length, 'case')} and settled ${RESULTS.cases.length - mine - n('review')} on its own.${mine ? ` You settled ${mine}.` : ''}</p></div>
      <div class="cut"><h3 id="cut-h">How sure must the tool be?</h3>
        <div class="choice" role="radiogroup" aria-labelledby="cut-h">${Object.entries(CUTS).map(([k, v]) => `<button role="radio" data-cut="${k}" aria-checked="${k === store.cut}">${v}</button>`).join('')}</div></div>
    </div>
    <div class="routes" role="tablist" aria-label="Where cases went">${Object.entries(ROUTES).map(([k, r]) => `
      <button role="tab" data-tab="${k}" aria-selected="${k === tab}"><b>${n(k)}</b><span class="name">${icon(r.icon, 18)}${r.name}</span><small>${r.what}</small></button>`).join('')}</div>
    ${list.length ? `<ol class="list">${list.map(row).join('')}</ol>` : empty()}
  </main>`;
  document.querySelectorAll('[data-tab]').forEach((b) => (b.onclick = () => { tab = b.dataset.tab; queue(); $(`[data-tab="${tab}"]`).focus(); }));
  document.querySelectorAll('[data-cut]').forEach((b) => (b.onclick = () => { store.cut = b.dataset.cut; save(); queue(); $(`[data-cut="${store.cut}"]`).focus(); }));
  $('#export').onclick = exportDecisions;
}
const row = (c) => {
  const a = said(c), f = c.masks.length ? best(c).flags.length : 0;
  const line = a.outcome === 'accept' ? `You accepted mask ${a.mask + 1}.` : a.outcome === 'reject' ? `You sent it back. Next step: ${a.next}.` : c.why;
  return `<li><a class="row" href="#/case/${encodeURIComponent(c.id)}">${thumb(c)}
    <div><span class="id">${esc(c.id)}</span> <span class="subtle small">${OBJECT[c.object]}, ${c.error ? 'could not be read' : `${c.slices > 1 ? `${c.slices} slices, ` : ''}${plural(c.masks.length, 'mask')}`}</span><p>${esc(line)}</p></div>
    ${f ? `<span class="places">${icon('flag')}${plural(f, 'place')}</span>` : '<span></span>'}
    <span class="q">${c.masks.length && best(c).quality != null ? `<b class="num">${Math.round(best(c).quality * 100)}</b>best mask` : 'no score'}</span>
    ${icon('next', 18)}</a></li>`;
};
const empty = () => `<div class="list empty"><h2>${tab === 'review' ? 'You are done' : 'No cases here'}</h2>
  <p>${tab === 'review' ? 'Every case now has an outcome. Export the decisions, or make the tool stricter to see more cases.' : 'Change how sure the tool must be, or decide some cases yourself.'}</p></div>`;

function exportDecisions() {
  const cell = (v) => { v = String(v ?? ''); if (/^[=+\-@]/.test(v)) v = `'${v}`; return /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v; };
  const rows = [['case', 'outcome', 'decided_by', 'mask', 'next_step', 'tool_said', 'cut_off', 'placeholder_scores']];
  for (const c of RESULTS.cases) {
    const a = said(c), r = route(c);
    rows.push([c.id, r, a.outcome ? 'person' : r === 'review' ? '' : 'tool', r === 'accept' ? (a.mask ?? c.order[0]) + 1 : '', a.next || '', c.verdict[store.cut], store.cut, RESULTS.placeholder]);
  }
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([rows.map((r) => r.map(cell).join(',')).join('\n')], { type: 'text/csv' }));
  a.download = 'decisions.csv'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

/* Case */
const loaded = {}, waiting = {};
window.LOADED = (id, packed) => { waiting[id]?.(packed); };
async function unpack(id) {
  return (loaded[id] ||= new Promise((ok, no) => {
    waiting[id] = ok;
    const s = document.createElement('script');
    s.src = `results/${encodeURIComponent(id)}.js`; s.onerror = () => no(new Error('missing')); document.head.append(s);
  }).then((packed) => Promise.all(packed.map(async (b) => {
    const bytes = Uint8Array.from(atob(b), (ch) => ch.charCodeAt(0));
    return new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  }))));
}
let keys = null;
function caseView(c) {
  const queueNow = inRoute('review'), at = queueNow.indexOf(c), r = route(c), a = said(c);
  const go = (k) => queueNow[k] && `#/case/${encodeURIComponent(queueNow[k].id)}`;
  const st = { mask: a.mask ?? c.order[0] ?? 0, z: 0, flag: -1, show: { mask: true, flags: true }, data: null, img: null };
  const answers = () => ((store.cases[c.id] ||= {}).flags ||= {});
  const fkey = (i) => `${st.mask}:${i}`;

  $('#app').innerHTML = `${notice()}
  <header class="top"><a class="btn quiet" href="#/">${icon('back')}All cases</a>
    <span class="strong">${esc(c.id)}</span><span class="subtle small hide-small">${OBJECT[c.object]}</span>${routeChip(r)}<span class="grow"></span>
    ${at >= 0 ? `<span class="subtle small num hide-small">${at + 1} of ${queueNow.length} that need you</span>
    <a class="btn icon-only" aria-label="Previous case" ${go(at - 1) ? `href="${go(at - 1)}"` : 'aria-disabled="true" style="opacity:.4"'}>${icon('prev')}</a>
    <a class="btn icon-only" aria-label="Next case" ${go(at + 1) ? `href="${go(at + 1)}"` : 'aria-disabled="true" style="opacity:.4"'}>${icon('next')}</a>` : ''}</header>
  <main class="case"><section class="stage on-stage" aria-label="Image"><div class="view"></div><div class="under"></div></section>
    <aside class="panel"><div class="scroll"></div><div class="decide"></div></aside></main>`;

  if (c.error) {
    $('.view').innerHTML = `<p style="max-width:40ch;text-align:center;color:var(--stage-subtle)">There is no image to show.</p>`;
    $('.scroll').innerHTML = `<div class="part"><h2>${esc(c.why)}</h2><p>${esc(c.error)}</p></div><div class="part"><p>The tool never accepts a case that it could not read. Fix the file and run the check again, or send the case back.</p></div>`;
    return decide();
  }
  const [W, H] = c.size, flags = () => c.masks[st.mask].flags;
  $('.view').innerHTML = `<div class="frame" style="--ar:${W / H}"><div class="zoom"><canvas width="${W}" height="${H}"></canvas><svg viewBox="0 0 ${W} ${H}"></svg></div><div class="pins"></div></div>
    <div class="map" style="--ar:${W / H}" hidden><canvas width="${W}" height="${H}"></canvas><svg viewBox="0 0 ${W} ${H}"></svg></div>`;
  const names = c.classes.slice(1).map((n, i) => `<span class="key" style="--c:var(--class-${c.classes.length > 2 ? i + 1 : 'single'})">${n}</span>`).join('');
  $('.under').innerHTML = `${c.slices > 1 ? `<div class="jump"><span class="num" id="z-now"></span><div class="track"><div class="bars">${'<i></i>'.repeat(c.slices)}</div><input type="range" min="0" max="${c.slices - 1}" aria-label="Slice"></div><span style="color:var(--stage-subtle)">Tall bar, more to check</span></div>` : ''}
    <button class="btn" data-show="mask">${icon('layers')}Mask</button><button class="btn" data-show="flags">${icon('flag')}Flags</button><button class="btn" id="whole">Whole image</button>
    <div class="keys">${names}</div>`;
  document.querySelectorAll('[data-show]').forEach((b) => (b.onclick = () => { st.show[b.dataset.show] = !st.show[b.dataset.show]; draw(); }));
  $('#whole').onclick = () => { st.flag = -1; panel(); draw(); };
  if (c.slices > 1) $('.jump input').oninput = (e) => { st.z = +e.target.value; st.flag = -1; panel(); draw(); };

  const top = (f) => f.path.slice(1, -1).split('L').map((p) => p.split(' ').map(Number)).reduce((a, b) => (b[1] < a[1] ? b : a));
  function draw() {
    const g = $('.zoom canvas').getContext('2d'), tile = [st.z % 8 * W, Math.floor(st.z / 8) * H];
    if (st.img) c.slices > 1 ? g.drawImage(st.img, ...tile, W, H, 0, 0, W, H) : g.drawImage(st.img, 0, 0, W, H);
    if (st.data && (st.show.mask || st.show.flags)) {
      const v = st.data[st.mask], o = st.z * W * H, px = new ImageData(W, H);
      for (let i = 0; i < W * H; i++) {
        const b = v[o + i], k = b & 127, sus = st.show.flags && b & 128;
        const rgb = sus ? SUSPECT : st.show.mask && k ? (c.classes.length > 2 ? CLASS_RGB[k] : SINGLE) : null;
        if (!rgb) continue;
        const edge = (i % W < W - 1 && (v[o + i + 1] & 127) !== k) || (i + W < W * H && (v[o + i + W] & 127) !== k);
        px.data.set([...rgb, sus ? 130 : edge ? 255 : 56], i * 4);
      }
      const t = new OffscreenCanvas(W, H); t.getContext('2d').putImageData(px, 0, 0); g.drawImage(t, 0, 0);
    }
    const here = flags().map((f, i) => [f, i]).filter(([f]) => st.z >= f.z0 && st.z <= f.z1);
    const lines = st.show.flags ? here.filter(([f]) => f.z === st.z).map(([f]) => `<path class="outline" d="${f.path}"/>`).join('') : '';
    $('.frame svg').innerHTML = lines;
    // Zoom in on the current flag, but keep enough around it to judge it by
    const f = flags()[st.flag];
    const k = f ? Math.min(3, Math.max(1, 0.3 / Math.max((f.box[2] - f.box[0]) / W, (f.box[3] - f.box[1]) / H))) : 1;
    const clamp = (x) => Math.min(0, Math.max(1 - k, x));
    const ox = f ? clamp(0.5 - k * (f.box[0] + f.box[2]) / 2 / W) : 0, oy = f ? clamp(0.5 - k * (f.box[1] + f.box[3]) / 2 / H) : 0;
    $('.zoom').style.transform = `translate(${ox * 100}%, ${oy * 100}%) scale(${k})`;
    $('.frame').style.setProperty('--k', k);
    $('.map').hidden = k === 1;
    if (k > 1) {
      $('.map canvas').getContext('2d').drawImage($('.zoom canvas'), 0, 0);
      $('.map svg').innerHTML = `${lines}<rect x="${-ox / k * W}" y="${-oy / k * H}" width="${W / k}" height="${H / k}"/>`;
    }
    $('.pins').innerHTML = st.show.flags ? here.map(([q, i]) => {
      const [px, py] = top(q), x = ox + k * px / W, y = oy + k * py / H;
      if (x < 0 || x > 1 || y < 0 || y > 1) return '';
      return `<button class="pin ${a.flags?.[fkey(i)] || said(c).flags?.[fkey(i)] ? 'done' : ''}" aria-label="Flag ${i + 1}" aria-current="${i === st.flag}" data-pin="${i}" style="left:${Math.min(.97, Math.max(.03, x)) * 100}%;top:${Math.min(.96, Math.max(.04, y)) * 100}%">${i + 1}</button>`;
    }).join('') : '';
    document.querySelectorAll('[data-pin]').forEach((b) => (b.onclick = () => pick(+b.dataset.pin)));
    document.querySelectorAll('[data-show]').forEach((b) => b.setAttribute('aria-pressed', st.show[b.dataset.show]));
    $('#whole').disabled = k === 1;
    if (c.slices > 1) {
      const p = c.masks[st.mask].profile, most = Math.max(...p, 1);
      document.querySelectorAll('.bars i').forEach((el, i) => { el.style.height = `${100 * p[i] / most}%`; el.className = i === st.z ? 'on' : ''; });
      $('.jump input').value = st.z; $('#z-now').textContent = `Slice ${st.z + 1} of ${c.slices}`;
    }
  }
  function pick(i) { st.flag = i; if (flags()[i]) st.z = flags()[i].z; panel(); draw(); }
  function answer(i, v, all) {
    const same = all ? flags().map((f, j) => j).filter((j) => flags()[j].reason === flags()[i].reason && (j === i || !answers()[fkey(j)])) : [i];
    for (const j of same) answers()[fkey(j)] = v;
    save();
    const next = flags().findIndex((_, j) => !answers()[fkey(j)]);
    next >= 0 ? pick(next) : (panel(), draw());
  }
  function panel() {
    const m = c.masks[st.mask], got = said(c).flags || {}, left = m.flags.filter((_, i) => !got[fkey(i)]).length;
    const groups = [...new Set(m.flags.map((f) => f.reason))].map((t) => [t, m.flags.map((f, i) => i).filter((i) => m.flags[i].reason === t)]);
    const now = st.flag >= 0 ? m.flags[st.flag].reason : null;
    $('.scroll').innerHTML = `
      <div class="part"><h2>${m.flags.length ? `Mask ${st.mask + 1} has ${plural(m.flags.length, 'place')} to check` : `Nothing to check in mask ${st.mask + 1}`}</h2>
        ${m.flags.some((f) => f.reason === c.why) ? '' : `<p class="small">${esc(c.why)}</p>`}
        ${r === 'review' ? '' : `<p class="small">${said(c).outcome ? 'You decided this case.' : 'The tool decided this case. You can still change it.'}</p>`}
        ${groups.length ? `<ol class="flags">${groups.map(([t, ids]) => {
          const open = t === now, rest = ids.filter((i) => i !== st.flag && !got[fkey(i)]).length;
          return `<li class="flag" aria-current="${open}"><p>${esc(t)}</p>
          <div class="spots">${ids.map((i) => `<button class="pin ${got[fkey(i)] ? 'done' : ''}" data-pick="${i}" aria-current="${i === st.flag}" aria-label="Place ${i + 1}${got[fkey(i)] ? `, you said ${SAID[got[fkey(i)]]}` : ''}">${i + 1}</button>`).join('')}
            ${ids.every((i) => got[fkey(i)]) ? `<span class="said">${[...new Set(ids.map((i) => SAID[got[fkey(i)]]))].join(' and ')}</span>` : ''}</div>
          ${open ? `<div class="ask"><button class="btn" data-say="real" aria-pressed="${got[fkey(st.flag)] === 'real'}">Real problem</button><button class="btn" data-say="fine" aria-pressed="${got[fkey(st.flag)] === 'fine'}">Looks fine</button></div>
            ${rest ? `<label class="same"><input type="checkbox" id="same"> Give the other ${rest === 1 ? 'one' : rest} the same answer</label>` : ''}` : ''}</li>`;
        }).join('')}</ol>` : ''}</div>
      <div class="part"><h2>${c.masks.length > 1 ? `${c.masks.length} masks, best first` : 'Why this mask got its score'}</h2>
        ${c.masks[0].quality == null && c.masks.length > 1 ? '<p class="small" style="margin-bottom:8px">These scores rank the masks in this case. They cannot be compared with other cases yet.</p>' : ''}
        <div class="masks">${c.order.map((i) => {
          const x = c.masks[i], on = i === st.mask;
          return `<div class="mask" aria-current="${on}"><button data-mask="${i}" aria-expanded="${on}"><span class="name">Mask ${i + 1}</span>${bar(x.quality ?? x.rank_score)}</button>${on ? pillars(x) : ''}</div>`;
        }).join('')}</div></div>`;
    document.querySelectorAll('[data-pick]').forEach((b) => (b.onclick = () => pick(+b.dataset.pick)));
    document.querySelectorAll('[data-say]').forEach((b) => (b.onclick = () => answer(st.flag, b.dataset.say, $('#same')?.checked)));
    document.querySelectorAll('[data-mask]').forEach((b) => (b.onclick = () => { st.mask = +b.dataset.mask; st.flag = -1; panel(); draw(); $(`[data-mask="${st.mask}"]`).focus(); }));
    decide(left, m);
  }
  function decide(left = 0, m = null) {
    const real = m ? m.flags.filter((_, i) => said(c).flags?.[fkey(i)] === 'real').length : 0;
    const clear = m && !left && !real;  // a wrong Accept is the costly mistake, so it gets no emphasis until the places are checked
    $('.decide').innerHTML = `<p class="small">${!m ? 'Send it back to:' : left ? `${plural(left, 'place')} left to check. You can decide now.` : real ? `You found ${plural(real, 'real problem')} in mask ${st.mask + 1}.` : m.flags.length ? `You checked every place in mask ${st.mask + 1}.` : 'No flags to check.'}</p>
      <div class="acts">${m ? `<button class="btn ${clear ? 'main' : ''} wide" data-do="accept">${icon('accept')}Accept mask ${st.mask + 1}</button>` : ''}
      <button class="btn" data-do="image again">${icon('camera')}Image again</button><button class="btn" data-do="segment again">${icon('reject')}Segment again</button></div>`;
    document.querySelectorAll('[data-do]').forEach((b) => (b.onclick = () => settle(b.dataset.do)));
  }
  function settle(what) {
    const before = JSON.stringify(store.cases[c.id] || {});
    const s = (store.cases[c.id] ||= {});
    if (what === 'accept') Object.assign(s, { outcome: 'accept', mask: st.mask, next: '' }); else Object.assign(s, { outcome: 'reject', next: what, mask: undefined });
    save();
    const next = queueNow[at + 1] || queueNow.find((x) => x !== c);
    location.hash = at >= 0 && next ? `#/case/${encodeURIComponent(next.id)}` : '#/';
    toast(what === 'accept' ? `${c.id} accepted with mask ${st.mask + 1}` : `${c.id} sent back: ${what}`, () => { store.cases[c.id] = JSON.parse(before); save(); location.hash = `#/case/${encodeURIComponent(c.id)}`; render(); });
  }
  keys = (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey || e.target.matches('input[type=range]')) return;
    const k = e.key.toLowerCase();
    if ((k === 'r' || k === 'f') && st.flag >= 0) answer(st.flag, k === 'r' ? 'real' : 'fine', $('#same')?.checked);
    else if (c.slices > 1 && (k === 'arrowleft' || k === 'arrowright')) { st.z = Math.min(c.slices - 1, Math.max(0, st.z + (k === 'arrowleft' ? -1 : 1))); st.flag = -1; panel(); draw(); }
    else return;
    e.preventDefault();
  };
  const first = r === 'review' ? flags().findIndex((_, i) => !said(c).flags?.[fkey(i)]) : -1;
  st.z = flags()[0]?.z ?? Math.floor(c.slices / 2);
  pick(first);
  const mine = $('.frame'), img = new Image(); img.onload = () => { st.img = img; if ($('.frame') === mine) draw(); }; img.src = `results/${encodeURIComponent(c.id)}.webp`;
  unpack(c.id).then((d) => { st.data = d; if ($('.frame') === mine) draw(); }, () => { $('.under').insertAdjacentHTML('afterbegin', '<span>The masks could not be loaded.</span>'); });
}
const bar = (v) => `<span class="score"><i style="--v:${Math.round(v * 100)}"></i><b>${Math.round(v * 100)}</b></span>`;
const pillars = (m) => `<dl class="pillars" style="margin:0">${Object.entries(PILLARS).map(([k, n]) => `<div><dt>${n}${m.pillars[k] ? bar(m.pillars[k].score) : '<span class="subtle">Not used</span>'}</dt><dd>${esc(m.pillars[k]?.reason || 'There is only one mask, so there is nothing to compare it with.')}</dd></div>`).join('')}</dl>`;

let timer;
function toast(text, undo) {
  $('.toast')?.remove(); clearTimeout(timer);
  document.body.insertAdjacentHTML('beforeend', `<div class="toast" role="status">${esc(text)}<button class="btn">Undo</button></div>`);
  $('.toast .btn').onclick = () => { $('.toast').remove(); undo(); };
  timer = setTimeout(() => $('.toast')?.remove(), 6000);
}

/* Start: what a visitor to the public demo sees first */
function start() {
  $('#app').innerHTML = `${notice()}
  <header class="top"><a class="brand" href="#/">Segmentation check</a></header>
  <main class="start">
    <div><h1>Find the bad masks without the right answer</h1><p class="lead">Give it microscope images and the masks a model drew on them. It accepts the good ones, sends back the bad ones and asks you about the rest.</p></div>
    <section><h2>Try it here</h2><p>${plural(RESULTS.cases.length, 'case')} from three public datasets. Your answers stay in this browser.</p><a class="btn main" href="#/">Open the demo${icon('next')}</a></section>
    <section><h2>Run it on your own data</h2><p>It runs on your machine. Your images never leave it.</p>
      <div class="code">segcheck run my-images/ --object lamella</div><div class="code">segcheck view results/</div>
      <p class="small subtle">These commands are a sketch. They do not exist yet, and neither does the name.</p></section>
    <p class="small subtle">Images: Rosalind Franklin Institute. Lamella set <a href="https://zenodo.org/records/24786597">Zenodo 24786597</a>, CC BY 4.0, shown smaller with masks drawn on. Vesicle and placenta sets are CC0. Icons: <a href="https://runeicons.com">Rune Icons</a>, Apache 2.0.</p>
  </main>`;
}

function render() {
  keys = null;
  const [, page, id] = location.hash.split('/');
  const c = page === 'case' && CASES[decodeURIComponent(id || '')];
  c ? caseView(c) : page === 'start' ? start() : queue();
  scrollTo(0, 0);
}
addEventListener('hashchange', render);
addEventListener('keydown', (e) => keys?.(e));
render();
