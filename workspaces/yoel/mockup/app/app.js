// The mock-up's three screens: #/ (queue), #/case/<id> and #/start. It shows what is in results/ and works out no score.
// Plain scripts, so index.html opens straight from disk with no server.
const $ = (s, el = document) => el.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const icon = (n, size = 16) => `<svg class="icon" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" aria-hidden="true">${ICONS[n]}</svg>`;
const CASES = Object.fromEntries(RESULTS.cases.map((c) => [c.id, c]));
const OBJECT = { lamella: 'Lamella', vesicle: 'Vesicles', placenta: 'Placenta' };
const ROUTES = {
  review: { name: 'Needs you', formal: 'Review', icon: 'review', what: 'The tool is not sure. You decide.' },
  accept: { name: 'Accepted', icon: 'accept', what: 'The best mask is used.' },
  reject: { name: 'Sent back', formal: 'Rejected', icon: 'reject', what: 'Needs a new image or new masks.' },
};
const PILLARS = { image_fit: 'Fits the image', physics: 'Right shape', disagreement: 'Matches others' };
const MODES = {  // how often the tool asks a person
  cautious: ['Cautious', 'Asks about anything it doubts.'], balanced: ['Balanced', 'Asks when it is not sure.'], lenient: ['Lenient', 'Asks only about the hardest. More mistakes can slip through.'],
};
const CLASS_NOTE = { Lamella: 'the thin slab', Platinum: 'protective layer on its edge', Crack: 'a crack or hole', Vacuum: 'empty space', Background: 'what surrounds it', Vesicle: 'a small round bubble', Tissue: 'part of the placenta tree' };
const CLASS_RGB = [null, [245, 166, 35], [46, 158, 79], [229, 56, 59], [242, 210, 27]], SINGLE = [40, 184, 176];

// What the person said is kept apart from what the tool said. The person always wins.
let store = {};
try { store = JSON.parse(localStorage.getItem('answers-v3')) || {}; } catch { /* first visit, or storage is off */ }
store.cases ||= {}; store.mode ||= 'balanced'; store.n ??= null;  // n: how many cases the run has judged. null: not started
const save = () => { try { localStorage.setItem('answers-v3', JSON.stringify(store)); } catch { /* answers then last until reload */ } };
const said = (c) => store.cases[c.id] || {};
// Does mask j agree with what the person said about place f? null: cannot tell.
const agrees = (f, v, j) => (v === 'unsure' ? null : v === 'mask' ? f.by[j] === f.says : v === 'others' ? (f.others != null ? f.by[j] === f.others : f.by[j] !== f.says) : f.by[j] === f.says || f.by[j] === f.others ? false : null);
const told = (c) => Object.entries(said(c).flags || {}).map(([k, v]) => { const [m, i] = k.split(':').map(Number); return { m, i, v, f: c.masks[m].flags[i] }; });
const tally = (c, j) => told(c).reduce((t, { f, v }) => { const a = agrees(f, v, j); if (a != null) t[a ? 'right' : 'wrong'] += 1; return t; }, { right: 0, wrong: 0 });
// The tool accepted it, and then a person found a mistake in that mask: it needs the person again.
const doubted = (c, mode = store.mode) => c.verdict[mode] === 'accept' && told(c).some((t) => t.m === c.order[0] && (t.v === 'others' || t.v === 'else'));
const ruling = (c, mode = store.mode) => (doubted(c, mode) ? 'review' : c.verdict[mode]);
const route = (c) => said(c).outcome || ruling(c);
const mistakes = (n) => (n === 1 ? 'a mistake' : `${n} mistakes`);
function reason(c) {  // why the tool did what it did, in one line
  const q = c.masks.length ? best(c).quality : null, [yes, no] = (RESULTS.cuts[store.mode] || []).map((x) => Math.round(x * 100)), name = MODES[store.mode][0];
  if (q == null) return c.limit || '';
  return `The best mask scores ${Math.round(q * 100)}. ${{ accept: `${name} mode accepts ${yes} and above.`, reject: `${name} mode sends back anything below ${no}.`, review: `${name} mode asks you from ${no} up to ${yes}.` }[c.verdict[store.mode]]}`;
}
const best = (c) => c.masks[c.order[0]];
const toCheck = (c) => (c.error ? -1 : best(c).flags.reduce((n, f) => n + f.size, 0) / (c.size[0] * c.size[1] * c.slices));
const ALL = RESULTS.cases, judged = () => ALL.slice(0, store.n ?? 0), running = () => store.n != null && store.n < ALL.length;
// While cases still arrive, new ones go to the end, so nothing moves under the pointer. After that, most to check first.
let arrival = running();
const inRoute = (r) => { const l = judged().filter((c) => route(c) === r); return arrival ? l : l.sort((a, b) => toCheck(b) - toCheck(a)); };
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;

const notice = () => (RESULTS.placeholder ? `<div class="notice">${icon('info')} Mock-up. The images and masks are real. The scores and cut-offs are placeholders.</div>` : '');
const routeChip = (r) => `<span class="route ${r}">${icon(ROUTES[r].icon, 14)}${ROUTES[r].name}</span>`;
const thumb = (c) => {
  const f = c.masks.length ? best(c).flags : [];
  const z = f[0]?.z, [w, h] = c.size;
  return `<span class="thumb">${c.error ? icon('alert', 24) : `<img src="results/${esc(c.id)}_thumb.webp" alt="" loading="lazy"><svg viewBox="${c.slices > 1 ? '0 43 256 170' : `0 0 ${w} ${h}`}" preserveAspectRatio="none">${f.filter((x) => x.z === z).map((x) => `<path class="halo" d="${x.path}"/><path class="outline" d="${x.path}"/>`).join('')}</svg>`}</span>`;
};

/* Inbox: the home screen. A run is the inbox filling up. */
let tab = 'review';
const asks = (mode) => judged().filter((c) => !said(c).outcome && ruling(c, mode) === 'review').length;
function queue() {
  if (!running()) arrival = false;
  const list = inRoute(tab);
  $('#app').innerHTML = `${notice()}
  <header class="top"><a class="brand" href="#/">Segmentation check</a><span class="grow">${noteHtml()}</span>
    <a class="btn quiet hide-small" href="#/start">New run</a>
    <details class="menu"><summary class="btn quiet">${MODES[store.mode][0]} mode${icon('down')}</summary>
      <div class="sheet"><h2 id="mode-h">How often should it ask you?</h2>
        <div role="radiogroup" aria-labelledby="mode-h">${Object.entries(MODES).map(([k, [n, what]]) => `<button role="radio" data-mode="${k}" aria-checked="${k === store.mode}"><span><b>${n}</b>${what}</span><span class="num"></span></button>`).join('')}</div>
        <p class="small subtle">Your own decisions never change.</p></div></details>
    <button class="btn" id="export" aria-label="Export decisions">${icon('export')}Export decisions</button></header>
  <main class="queue">
    <div class="queue-head" id="head"></div>
    <div id="live"></div>
    <div class="routes" role="tablist" aria-label="Where cases went">${Object.entries(ROUTES).map(([k, r]) => `
      <button role="tab" data-tab="${k}" aria-selected="${k === tab}"><b></b><span class="name">${icon(r.icon, 18)}${r.name}${r.formal ? ` <span class="formal">(${r.formal})</span>` : ''}</span><small>${r.what}</small></button>`).join('')}</div>
    <div id="list">${list.length ? `<ol class="list">${list.map(row).join('')}</ol>` : empty()}</div>
    <p class="small subtle" id="models"></p>
  </main>`;
  document.querySelectorAll('[data-tab]').forEach((b) => (b.onclick = () => { tab = b.dataset.tab; queue(); $(`[data-tab="${tab}"]`).focus(); }));
  document.querySelectorAll('[data-mode]').forEach((b) => (b.onclick = () => { store.mode = b.dataset.mode; save(); queue(); $('.menu').open = true; $(`[data-mode="${store.mode}"]`).focus(); }));
  document.querySelectorAll('#export, #export2').forEach((b) => (b.onclick = exportDecisions));
  counts(); strip(); wireNote();
}
function counts() {
  const n = (r) => judged().filter((c) => route(c) === r).length, need = inRoute('review'), mine = judged().filter((c) => said(c).outcome).length;
  document.querySelectorAll('[data-tab]').forEach((b) => { $('b', b).textContent = n(b.dataset.tab); });
  document.querySelectorAll('[data-mode]').forEach((b) => { $('.num', b).textContent = `${plural(asks(b.dataset.mode), 'case')}${running() ? ' so far' : ''}`; });
  const begun = mine || need.some((c) => Object.keys(said(c).flags || {}).length);
  $('#head').innerHTML = `<div><h1>${need.length ? `${plural(need.length, 'case')} need${need.length === 1 ? 's' : ''} you` : running() ? 'Nothing needs you yet' : 'Nothing needs you'}</h1>
      <p>${running() ? `${store.n} of ${ALL.length} cases judged.` : `The tool judged ${plural(ALL.length, 'case')} and settled ${ALL.length - mine - need.length} on its own.`}${mine ? ` You settled ${mine}.` : ''}</p></div>
    ${need.length ? `<a class="btn main big" href="#/case/${encodeURIComponent(need[0].id)}">${begun ? 'Continue' : 'Start checking'}${icon('next')}</a>` : ''}`;
  // One line for the person who builds the models: whose mask came out best most often
  const won = {}, named = judged().filter((c) => c.masks.length > 1 && best(c).source);
  named.forEach((c) => { won[best(c).source] = (won[best(c).source] || 0) + 1; });
  const [top] = Object.entries(won).sort((a, b) => b[1] - a[1]);
  $('#models').textContent = !running() && top ? `${top[0]} drew the best mask most often, in ${top[1]} of the ${named.length} lamella images with several masks.` : '';
}

/* The run. This is a replay: the results were made beforehand and are shown again at about the speed they were made. */
const run = { on: false, step: 0, timer: 0 };
const STEPS = Object.keys(PILLARS);
function strip() {
  const el = $('#live'); if (!el) return;
  if (!running()) { el.innerHTML = ''; return; }
  const c = ALL[store.n], m = c.masks.length && best(c), shown = (k) => STEPS.indexOf(k) < run.step, out = run.step > STEPS.length;
  el.innerHTML = `<section class="live on-stage" aria-label="Run">
    <span class="thumb">${c.error ? icon('alert', 24) : `<img src="results/${esc(c.id)}${c.slices > 1 ? '_thumb' : ''}.webp" alt=""><svg viewBox="${c.slices > 1 ? '0 43 256 170' : `0 0 ${c.size[0]} ${c.size[1]}`}" preserveAspectRatio="none">${run.step >= STEPS.length && m ? m.flags.filter((f) => f.z === m.flags[0].z).map((f) => `<path class="halo" d="${f.path}"/><path class="outline" d="${f.path}"/>`).join('') : ''}</svg>`}</span>
    <div class="now"><p><b>${esc(c.id)}</b> <span>${OBJECT[c.object]}${m ? `, ${plural(c.masks.length, 'mask')}` : ''}</span></p>
      ${c.error ? `<p>${esc(c.why)}</p>` : `<dl>${STEPS.map((k) => `<div class="${shown(k) ? '' : 'wait'}"><dt>${PILLARS[k]}</dt><dd>${!shown(k) ? '' : m.pillars[k] ? Math.round(m.pillars[k].score * 100) : 'only one mask'}</dd></div>`).join('')}</dl>`}
      <p class="out">${out || (c.error && run.step) ? `${icon(ROUTES[route(c)].icon)}${ROUTES[route(c)].name}` : run.on ? 'Judging' : 'Paused'}</p></div>
    <div class="ctl"><button class="btn" id="pause">${run.on ? 'Pause' : 'Continue'}</button><button class="btn" id="skip">Skip to the end</button><span>Replay of a run</span></div>
    <progress max="${ALL.length}" value="${store.n}" aria-label="Cases judged"></progress></section>`;
  $('#pause').onclick = () => { run.on ? halt() : go(); strip(); $('#pause').focus(); };
  $('#skip').onclick = () => { halt(); store.n = ALL.length; arrival = false; save(); queue(); $('.big')?.focus(); };
}
const halt = () => { run.on = false; clearInterval(run.timer); };
function go() { halt(); run.on = true; run.timer = setInterval(tick, 320); }
function tick() {
  if (!running()) return halt();
  if (++run.step <= STEPS.length + 2) return strip();
  const c = ALL[store.n]; run.step = 0; store.n += 1; save();
  if ($('#live')) {
    if (route(c) === tab) { const ol = $('#list ol'); ol ? ol.insertAdjacentHTML('beforeend', row(c)) : ($('#list').innerHTML = `<ol class="list">${row(c)}</ol>`); }
    counts(); strip();
  }
  if (!running()) halt();
}
const row = (c) => {
  const a = said(c), f = c.masks.length ? best(c).flags.length : 0, r = route(c), q = c.masks.length ? best(c).quality : null;
  const line = a.outcome === 'accept' ? `You accepted mask ${a.mask + 1}.` : a.outcome === 'reject' ? `You sent it back. Next step: ${a.next}.`
    : doubted(c) ? `You found ${mistakes(tally(c, c.order[0]).wrong)} in the mask the tool accepted.` : r === 'accept' ? `The tool accepted mask ${c.order[0] + 1}.` : c.why;
  const done = Object.keys(a.flags || {}).filter((k) => k.startsWith(`${c.order[0]}:`)).length;
  return `<li><a class="row" href="#/case/${encodeURIComponent(c.id)}">${thumb(c)}
    <div><span class="id">${esc(c.id)}</span> <span class="subtle small">${OBJECT[c.object]}${c.error ? '' : `, ${c.slices > 1 ? `${c.slices} slices, ` : ''}${plural(c.masks.length, 'mask')}`}</span><p>${esc(line)}</p></div>
    ${r === 'review' ? (f ? `<span class="places">${icon('flag')}${done ? `${done} of ${f} checked` : `${plural(f, 'place')}`}</span>` : '<span></span>')
      : `<span class="subtle small">${q != null ? `best mask ${Math.round(q * 100)} / 100` : ''}</span>`}
    ${icon('next', 18)}</a></li>`;
};
const empty = () => {
  const done = tab === 'review' && !running();
  return `<div class="list empty"><h2>${running() ? 'Nothing here yet' : done ? 'You are done' : 'No cases here'}</h2>
  <p>${running() ? 'Cases appear here as the tool judges them.' : done ? `All ${ALL.length} cases have an outcome. Export the decisions to use them.` : 'Cases appear here once you or the tool decide them.'}</p>
  ${done ? `<button class="btn main big" id="export2">${icon('export')}Export decisions</button>` : ''}</div>`;
};

function download(name, rows) {
  const cell = (v) => { v = String(v ?? ''); if (/^[=+\-@]/.test(v)) v = `'${v}`; return /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v; };
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([rows.map((x) => x.map(cell).join(',')).join('\n')], { type: 'text/csv' }));
  a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function exportDecisions() {
  const cases = judged().map((c) => {
    const a = said(c), r = route(c);
    return [c.id, r, a.outcome ? 'person' : r === 'review' ? '' : 'tool', r === 'accept' ? (a.mask ?? c.order[0]) + 1 : '', a.next || '', c.verdict[store.mode], store.mode, RESULTS.placeholder];
  });
  const answers = judged().flatMap((c) => told(c).map(({ m, i, v, f }) => [c.id, m + 1, i + 1, f.z + 1, f.box.join(' '), c.classes[f.says], f.others == null ? '' : c.classes[f.others],
    { mask: c.classes[f.says], others: f.others == null ? `not ${c.classes[f.says]}` : c.classes[f.others], else: 'something else', unsure: 'not sure' }[v]]));
  download('decisions.csv', [['case', 'outcome', 'decided_by', 'mask', 'next_step', 'tool_said', 'mode', 'placeholder_scores'], ...cases]);
  note = { text: `Saved decisions.csv, ${plural(cases.length, 'case')}.`, label: answers.length ? `Save your ${plural(answers.length, 'answer')} too` : '', act: () => {
    download('answers.csv', [['case', 'mask', 'place', 'slice', 'box_x0_y0_x1_y1', 'mask_says', 'others_say', 'person_says'], ...answers]);
    note = { text: `Saved answers.csv, ${plural(answers.length, 'answer')}.`, label: '', act: () => {} }; queue();
  } };
  queue();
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
const norm = (v) => v.toLowerCase();
function caseView(c) {
  const queueNow = inRoute('review'), at = queueNow.indexOf(c), r = route(c);
  const go = (k) => queueNow[k] && `#/case/${encodeURIComponent(queueNow[k].id)}`;
  const st = { mask: said(c).mask ?? c.order[0] ?? 0, z: 0, flag: -1, step: 'decide', colours: true, peek: null, open: false, last: null, data: null, img: null, k: 1, x: 0, y: 0 };
  const flags = () => c.masks[st.mask]?.flags || [];
  const answers = () => said(c).flags || {};
  const fkey = (i) => `${st.mask}:${i}`, got = (i) => answers()[fkey(i)];
  const open = () => flags().findIndex((_, i) => !got(i));

  $('#app').innerHTML = `${notice()}
  <header class="top"><a class="btn quiet" href="#/">${icon('back')}All cases</a>
    <span class="strong">${esc(c.id)}</span><span class="subtle small hide-small">${OBJECT[c.object]}</span>${r === 'review' ? '' : routeChip(r)}<span class="grow">${noteHtml()}</span>
    ${at >= 0 ? `<span class="subtle small num hide-small">${plural(queueNow.length, 'case')} left</span>
    <a class="btn icon-only" aria-label="Previous case" ${go(at - 1) ? `href="${go(at - 1)}"` : 'aria-disabled="true" style="opacity:.4"'}>${icon('prev')}</a>
    <a class="btn icon-only" aria-label="Next case" ${go(at + 1) ? `href="${go(at + 1)}"` : 'aria-disabled="true" style="opacity:.4"'}>${icon('next')}</a>` : ''}</header>
  <main class="case"><section class="stage on-stage" aria-label="Image"><div class="view"></div><div class="under"></div></section><aside class="panel"></aside></main>`;

  /* Decide: three ways out, each says what happens next */
  function settle(what) {
    const before = JSON.stringify(store.cases[c.id] || {}), s = (store.cases[c.id] ||= {});
    if (what === 'accept') Object.assign(s, { outcome: 'accept', mask: st.mask, next: '' }); else Object.assign(s, { outcome: 'reject', next: what, mask: undefined });
    save();
    note = { text: what === 'accept' ? `${c.id}: mask ${st.mask + 1} accepted.` : `${c.id}: sent back. Next step: ${what}.`, label: 'Undo decision', act: () => {
      store.cases[c.id] = JSON.parse(before); save();
      const back = `#/case/${encodeURIComponent(c.id)}`; location.hash === back ? render() : (location.hash = back);
    } };
    const next = queueNow[at + 1] || queueNow.find((x) => x !== c);
    location.hash = at >= 0 && next ? `#/case/${encodeURIComponent(next.id)}` : '#/';
  }
  const ways = (accept) => `<div class="ways">${accept || ''}
    <button class="way" data-do="image again">${icon('camera', 18)}<span><b>Retake the image</b>The image itself is the problem.</span><kbd>I</kbd></button>
    <button class="way" data-do="segment again">${icon('reject', 18)}<span><b>Redo the masks</b>The image is fine. The masks are wrong.</span><kbd>M</kbd></button></div>`;
  const wire = () => {
    document.querySelectorAll('[data-do]').forEach((b) => (b.onclick = () => { if (b.dataset.use) st.mask = +b.dataset.use; settle(b.dataset.do); }));
    wireNote();
  };

  if (c.error) {
    $('.view').innerHTML = `<p class="nothing">There is no image to show.</p>`; $('.under').remove();
    $('.panel').innerHTML = `<div class="scroll"><div class="part"><h2>${esc(c.why)}</h2><p>${esc(c.error)}</p><p>Fix the file and run the tool again. The case then comes back here by itself.</p><p>Or send it back:</p>${ways()}</div></div>`;
    return wire();
  }

  const [W, H] = c.size;
  $('.view').innerHTML = `<div class="frame" style="--ar:${W / H}"><div class="zoom"><canvas width="${W}" height="${H}"></canvas><svg viewBox="0 0 ${W} ${H}"></svg></div><div class="pins"></div></div>
    <div class="map" style="--ar:${W / H}" hidden><canvas width="${W}" height="${H}"></canvas><svg viewBox="0 0 ${W} ${H}"></svg></div>`;
  $('.under').innerHTML = `${c.slices > 1 ? `<div class="jump"><span><span class="num" id="z-now"></span><small>Tall bars have more to check</small></span><div class="track"><div class="bars">${'<i></i>'.repeat(c.slices)}</div><input type="range" min="0" max="${c.slices - 1}" aria-label="Slice"></div><button class="btn" id="back-z" hidden></button></div>` : ''}
    <button class="btn" id="colours">${icon('layers')}Mask colours</button>
    <span class="zoomer"><button class="btn icon-only" id="out" aria-label="Zoom out">−</button><button class="btn icon-only" id="in" aria-label="Zoom in">+</button><button class="btn" id="whole">Whole image</button></span>
    <div class="keys">${c.classes.slice(1).map((n, i) => `<span class="key" style="--c:var(--class-${c.classes.length > 2 ? i + 1 : 'single'})">${n}</span>`).join('')}</div>`;
  const frame = $('.frame'), zoom = $('.zoom');

  /* Looking around: drag, scroll, pinch on a trackpad, or the buttons */
  const look = (k, cx = .5, cy = .5) => {
    k = Math.min(10, Math.max(1, k));
    st.x += cx * (1 / st.k - 1 / k); st.y += cy * (1 / st.k - 1 / k); st.k = k; place();
  };
  const at01 = (e) => { const b = frame.getBoundingClientRect(); return [(e.clientX - b.left) / b.width, (e.clientY - b.top) / b.height]; };
  $('.view').addEventListener('wheel', (e) => { e.preventDefault(); still(); look(st.k * Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .002)), ...at01(e)); }, { passive: false });
  let grab = null;
  frame.onpointerdown = (e) => { if (e.target.closest('.pin') || st.k === 1) return; grab = [e.clientX, e.clientY]; frame.setPointerCapture(e.pointerId); still(); };
  frame.onpointermove = (e) => { if (!grab) return; const b = frame.getBoundingClientRect(); st.x -= (e.clientX - grab[0]) / b.width / st.k; st.y -= (e.clientY - grab[1]) / b.height / st.k; grab = [e.clientX, e.clientY]; place(); };
  frame.onpointerup = frame.onpointercancel = () => { grab = null; };
  const still = () => { zoom.style.transition = 'none'; }, glide = () => { zoom.style.transition = ''; };
  $('#in').onclick = () => { glide(); look(st.k * 1.6); }; $('#out').onclick = () => { glide(); look(st.k / 1.6); };
  $('#whole').onclick = () => { glide(); st.k = 1; place(); };
  $('#colours').onclick = () => { st.colours = !st.colours; draw(); };
  if (c.slices > 1) { $('.jump input').oninput = (e) => { st.z = +e.target.value; draw(); }; $('#back-z').onclick = () => { st.z = flags()[st.flag].z; draw(); };
    $('.bars').onclick = (e) => { const b = $('.bars').getBoundingClientRect(); st.z = Math.min(c.slices - 1, Math.max(0, Math.floor((e.clientX - b.left) / b.width * c.slices))); draw(); }; }

  const tip = (f) => f.path.slice(1, -1).split('L').map((p) => p.split(' ').map(Number)).reduce((a, b) => (b[1] < a[1] ? b : a));
  // Places on this slice. The one being asked about stays visible on every slice, dashed, so the eye keeps its spot.
  const here = () => flags().map((f, i) => [f, i]).filter(([f, i]) => f.z === st.z || (st.step === 'check' && i === st.flag));
  const mark = (i) => ({ right: 'accept', wrong: 'x' }[verdict(i)] ? icon({ right: 'accept', wrong: 'x' }[verdict(i)], 14) : verdict(i) === 'unsure' ? '?' : i + 1);
  const verdict = (i) => (!got(i) ? '' : got(i) === 'mask' ? 'right' : got(i) === 'unsure' ? 'unsure' : 'wrong');
  const VERDICT = { right: 'mask is right', wrong: 'mask is wrong', unsure: 'not sure' };

  function place() {  // where the picture sits; cheap, so it can run on every drag step
    st.x = Math.min(1 - 1 / st.k, Math.max(0, st.x)); st.y = Math.min(1 - 1 / st.k, Math.max(0, st.y));
    zoom.style.transform = `scale(${st.k}) translate(${-st.x * 100}%, ${-st.y * 100}%)`;
    frame.style.setProperty('--k', st.k); frame.style.cursor = st.k > 1 ? 'grab' : ''; frame.style.touchAction = st.k > 1 ? 'none' : '';
    $('.map').hidden = st.k < 1.05;
    const box = $('.map rect'); if (box) { box.setAttribute('x', st.x * W); box.setAttribute('y', st.y * H); box.setAttribute('width', W / st.k); box.setAttribute('height', H / st.k); }
    $('#whole').disabled = $('#out').disabled = st.k === 1;
    $('.pins').innerHTML = here().map(([f, i]) => {
      const [px, py] = tip(f), x = (px / W - st.x) * st.k, y = (py / H - st.y) * st.k;
      if (x < 0 || x > 1 || y < 0 || y > 1) return '';
      return `<button class="pin ${verdict(i)}" aria-label="Place ${i + 1}${got(i) ? `, ${VERDICT[verdict(i)]}` : ''}" aria-current="${st.step === 'check' && i === st.flag}" data-pin="${i}" style="left:${Math.min(.97, Math.max(.03, x)) * 100}%;top:${Math.min(.96, Math.max(.04, y)) * 100}%">${mark(i)}</button>`;
    }).join('');
    document.querySelectorAll('[data-pin]').forEach((b) => (b.onclick = () => pick(+b.dataset.pin)));
  }
  function draw() {
    const g = $('.zoom canvas').getContext('2d');
    if (st.img) c.slices > 1 ? g.drawImage(st.img, st.z % 8 * W, Math.floor(st.z / 8) * H, W, H, 0, 0, W, H) : g.drawImage(st.img, 0, 0, W, H);
    if (st.data && st.colours) {
      const v = st.data[st.peek ?? st.mask], asked = st.data[st.mask], o = st.z * W * H, px = new ImageData(W, H);
      // While a question is open, the disputed pixels stay uncoloured: the person sees the image and not the mask's answer.
      const blank = (i) => st.step === 'check' && asked[i] & 128;
      for (let i = 0; i < W * H; i++) {
        const b = v[o + i], k = b & 127;
        if (!k || blank(o + i)) continue;
        const same = (n) => (v[n] & 127) === k || blank(n);
        const edge = (i % W < W - 1 && !same(o + i + 1)) || (i + W < W * H && !same(o + i + W));
        px.data.set([...(c.classes.length > 2 ? CLASS_RGB[k] : SINGLE), edge ? 255 : 56], i * 4);
      }
      const t = new OffscreenCanvas(W, H); t.getContext('2d').putImageData(px, 0, 0); g.drawImage(t, 0, 0);
    }
    const lines = here().map(([f, i]) => `<path class="halo" d="${f.path}"/><path class="outline ${st.step === 'check' && i !== st.flag ? 'dim' : ''} ${f.z === st.z ? '' : 'away'}" d="${f.path}"/>`).join('');
    $('.zoom svg').innerHTML = lines;
    $('.map canvas').getContext('2d').drawImage($('.zoom canvas'), 0, 0); $('.map svg').innerHTML = `${lines}<rect/>`;
    $('#colours').setAttribute('aria-pressed', st.colours);
    if (c.slices > 1) {
      const p = c.masks[st.mask].profile, most = Math.max(...p, 1), f = flags()[st.flag];
      document.querySelectorAll('.bars i').forEach((el, i) => { el.style.height = `${100 * p[i] / most}%`; el.className = i === st.z ? 'on' : ''; });
      $('.jump input').value = st.z; $('#z-now').textContent = `Slice ${st.z + 1} of ${c.slices}`;
      $('#back-z').hidden = !(st.step === 'check' && f && f.z !== st.z); if (f) $('#back-z').textContent = `Back to place ${st.flag + 1}`;
    }
    place();
  }
  function pick(i) {
    const f = flags()[i];
    st.step = 'check'; st.flag = i; st.z = f.z; st.peek = null; glide();
    const w = (f.box[2] - f.box[0]) / W, h = (f.box[3] - f.box[1]) / H;
    st.k = Math.min(2.5, Math.max(1, .3 / Math.max(w, h))); st.x = (f.box[0] + f.box[2]) / 2 / W - .5 / st.k; st.y = (f.box[1] + f.box[3]) / 2 / H - .5 / st.k;
    panel(); draw();
  }
  function decide() { st.step = 'decide'; st.peek = null; st.k = 1; glide(); panel(); draw(); }

  /* Check: one place, one question, answered by looking */
  const two = (f) => (c.classes.length > 2 && f.others != null ? [f.says, f.others].sort((a, b) => !a - !b || a - b).map((k) => [c.classes[k], k === f.says ? 'mask' : 'others'])
    : ((n, yes) => [[n, yes ? 'mask' : 'others'], [n === 'Vesicle' ? 'Not a vesicle' : `Not ${norm(n)}`, yes ? 'others' : 'mask']])(c.classes[c.classes.length > 2 ? f.says : 1], f.others == null || f.says === 1));
  // The same key always means the same thing, whatever order the answers are in.
  const keyOf = (name, v) => ({ else: 'E', unsure: 'U' }[v] || Math.max(0, c.classes.indexOf(name)));
  const swatch = (name) => { const k = c.classes.indexOf(name); return `<i class="swatch" style="${k > 0 ? `background:var(--class-${c.classes.length > 2 ? k : 'single'})` : ''}"></i>`; };
  const extra = (f) => (c.classes.length > 2 && f.others != null ? [['Something else', 'else'], ['Not sure', 'unsure']] : [['Not sure', 'unsure']]);
  const same = (i) => flags().map((f, j) => j).filter((j) => j !== i && !got(j) && flags()[j].says === flags()[i].says && flags()[j].others === flags()[i].others);
  const word = (i, v) => ({ else: 'something else', unsure: 'not sure' }[v] || norm(two(flags()[i]).find((o) => o[1] === v)[0]));
  function answer(list, v) {
    st.last = { list, v, before: JSON.stringify(answers()) };
    const s = (store.cases[c.id] ||= {}); s.flags ||= {};
    for (const i of list) s.flags[fkey(i)] = v;
    save();
    open() >= 0 ? pick(open()) : decide();
  }
  const listed = (l) => l.map((j) => j + 1).join(', ').replace(/, (\d+)$/, ' and $1');
  function lastLine() {
    if (!st.last) return '';
    const { list, v } = st.last, i = list[0], more = v === 'unsure' || v === 'else' ? [] : same(i), n = list.length;
    const what = v === 'unsure' ? `You were not sure about place ${i + 1}.`
      : `${n > 1 ? `${n} places` : `Place ${i + 1}`}: you said ${word(i, v)}. ${v === 'mask' ? `Mask ${st.mask + 1} says the same.` : `Mask ${st.mask + 1} does not, so it is wrong there.`}`;
    return `<div class="last" role="status"><p>${what}</p><button class="link" id="undo">Undo answer</button>${more.length ? `<button class="link" id="more">Answer ${word(i, v)} for ${more.length === 1 ? 'place' : 'places'} ${listed(more)} too</button>` : ''}</div>`;
  }
  function panel() {
    const had = document.activeElement?.closest('.panel'), f = flags()[st.flag], n = flags().length, count = (v) => flags().filter((_, i) => verdict(i) === v).length;
    const spots = n ? `<div class="spots">${flags().map((_, i) => `<button class="pin ${verdict(i)}" data-pick="${i}" aria-current="${st.step === 'check' && i === st.flag}" aria-label="Place ${i + 1}${got(i) ? `, ${VERDICT[verdict(i)]}` : ', not checked'}">${mark(i)}</button>`).join('')}</div>` : '';
    let main;
    if (st.step === 'check') {
      main = `<div class="part"><h3>Place ${st.flag + 1} of ${n}</h3>${spots}
        <h2 class="question" tabindex="-1">What is inside the outline?</h2>
        <div class="answers">${two(f).map(([name, v]) => `<button class="answer" data-say="${v}" aria-pressed="${got(st.flag) === v}">${swatch(name)}<span><b>${name}</b>${CLASS_NOTE[name] || ''}</span><kbd>${keyOf(name, v)}</kbd></button>`).join('')}</div>
        <div class="others">${extra(f).map(([name, v]) => `<button class="btn quiet" data-say="${v}" aria-pressed="${got(st.flag) === v}">${name} <kbd>${keyOf(name, v)}</kbd></button>`).join('')}</div>
        ${lastLine()}</div>`;
    } else {
      const left = n - count('right') - count('wrong') - count('unsure'), bad = count('wrong'), clear = !left && !bad && !count('unsure') && r === 'review';
      const t = told(c).filter((x) => x.v !== 'unsure').length, mineNow = tally(c, st.mask);
      // The person's answers say what is really there, so they also say which of the other masks got it right.
      const other = c.order.filter((j) => j !== st.mask).map((j) => ({ j, ...tally(c, j) })).sort((x, y) => (y.right - y.wrong) - (x.right - x.wrong))[0];
      const better = other && other.right - other.wrong > mineNow.right - mineNow.wrong && other.right ? other : null;
      const settled = said(c).outcome, dbt = !settled && doubted(c);
      const head = settled ? `You ${r === 'accept' ? `accepted mask ${said(c).mask + 1}` : 'sent this back'}` : dbt ? `You found ${mistakes(tally(c, c.order[0]).wrong)} in the mask the tool accepted`
        : r === 'accept' ? `The tool accepted mask ${c.order[0] + 1}` : r === 'reject' ? 'The tool sent this back' : n && !left ? 'You checked every place' : 'What should happen next?';
      const parts = [[bad, 'wrong in'], [count('right'), 'right in'], [count('unsure'), 'unclear in']].filter(([k]) => k).map(([k, w]) => `${w} ${k}`);
      const line = settled ? `${settled === 'reject' ? `Next step: ${said(c).next}. ` : ''}You can still change it.` : parts.length ? `Of its ${plural(n, 'place')}, mask ${st.mask + 1} is ${parts.join(', ')}.${left ? ` ${left} not checked.` : ''}` : '';
      const way = (j, text, main) => `<button class="way ${main ? 'main' : ''}" data-do="accept" data-use="${j}">${icon('accept', 18)}<span><b>Accept mask ${j + 1}</b>${text}</span>${j === (better ? better.j : st.mask) ? '<kbd>A</kbd>' : ''}</button>`;
      const held = !dbt && r === 'accept' && st.mask === (said(c).mask ?? c.order[0]);
      main = `<div class="part"><h2 tabindex="-1">${head}</h2>
        ${line ? `<p>${line}</p>` : ''}${settled ? '' : `<p class="small">${esc(reason(c))}</p>`}
        ${spots}${t ? `<p class="small subtle">${icon('accept', 14)} mask is right ${icon('x', 14)} mask is wrong</p>` : ''}${st.last ? lastLine() : ''}
        ${ways(`${better ? way(better.j, `It agrees with ${better.right} of your ${plural(better.right + better.wrong, 'answer')}.`) : ''}${held ? '' : way(st.mask, bad ? `Use it, with the ${bad === 1 ? 'mistake' : `${bad} mistakes`} you found.` : 'Use it as it is.', clear)}`)}</div>`;
    }
    $('.panel').innerHTML = `<div class="scroll">${main}
      <details class="part" ${st.open ? 'open' : ''}><summary>${c.masks.length > 1 ? `Scores of the ${c.masks.length} masks` : 'Score of this mask'}${icon('down')}</summary>
        ${c.limit ? `<p class="small">${esc(c.limit)}</p>` : ''}<p class="small subtle">Out of 100.${best(c).quality != null ? ` The mark on the bar is where ${MODES[store.mode][0].toLowerCase()} mode accepts.` : ''}${c.masks.length > 1 ? ' Choose a mask to see its colours.' : ''}</p>
        <div class="masks">${c.order.map((i) => {
          const x = c.masks[i], on = i === (st.peek ?? st.mask);
          return `<div class="mask" aria-current="${on}"><button data-mask="${i}" aria-expanded="${on}"><span class="name">Mask ${i + 1}${x.source ? `<small>${esc(x.source)}</small>` : ''}</span>${bar(x.quality ?? x.rank_score, x.quality != null && RESULTS.cuts[store.mode][0])}</button>${on ? pillars(x) : ''}</div>`;
        }).join('')}</div></details></div>
      ${st.step === 'check' ? `<div class="foot"><button class="btn" id="now">Skip to the decision</button></div>` : n ? `<div class="foot"><button class="btn" id="again">${icon('flag')}${open() >= 0 ? 'Check the places' : 'Look at the places again'}</button></div>` : ''}`;
    document.querySelectorAll('[data-pick]').forEach((b) => (b.onclick = () => pick(+b.dataset.pick)));
    document.querySelectorAll('[data-say]').forEach((b) => (b.onclick = () => answer([st.flag], b.dataset.say)));
    document.querySelectorAll('[data-mask]').forEach((b) => (b.onclick = () => {
      const m = +b.dataset.mask;
      if (st.step === 'check') { st.peek = m; panel(); draw(); } else { st.mask = m; st.last = null; st.flag = -1; decide(); }  // while a question is open, only look
      $(`[data-mask="${m}"]`).focus();
    }));
    $('details').ontoggle = (e) => { st.open = e.target.open; };
    if ($('#now')) $('#now').onclick = decide;
    if ($('#again')) $('#again').onclick = () => pick(Math.max(0, open()));
    if ($('#undo')) $('#undo').onclick = () => { store.cases[c.id].flags = JSON.parse(st.last.before); save(); const i = st.last.list[0]; st.last = null; pick(i); };
    if ($('#more')) $('#more').onclick = () => answer([...same(st.last.list[0])], st.last.v);
    wire();
    if (had) $('.panel h2').focus({ preventScroll: true });  // a keyboard user carries on where they were
  }
  keys = (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key.toUpperCase(), say = st.step === 'check' && [...two(flags()[st.flag]), ...extra(flags()[st.flag])].find(([n, v]) => String(keyOf(n, v)) === k)?.[1];
    const way = st.step === 'decide' && { A: '.way[data-do="accept"]', I: '[data-do="image again"]', M: '[data-do="segment again"]' }[k];
    if (say) { answer([st.flag], say); $('.panel h2').focus({ preventScroll: true }); }
    else if (way && $(way)) $(way).click();
    else if (e.key === '+' || e.key === '=') $('#in').click(); else if (e.key === '-') $('#out').click();
    else if (c.slices > 1 && /^Arrow(Left|Right)$/.test(e.key) && !e.target.matches('input')) { st.z = Math.min(c.slices - 1, Math.max(0, st.z + (e.key === 'ArrowLeft' ? -1 : 1))); draw(); }
    else return;
    e.preventDefault();
  };
  st.z = flags()[0]?.z ?? Math.floor(c.slices / 2);
  r === 'review' && open() >= 0 ? pick(open()) : decide();
  const img = new Image(); img.onload = () => { st.img = img; if ($('.frame') === frame) draw(); }; img.src = `results/${encodeURIComponent(c.id)}.webp`;
  unpack(c.id).then((d) => { st.data = d; if ($('.frame') === frame) draw(); }, () => { if ($('.frame') === frame) $('.under').insertAdjacentHTML('afterbegin', '<span>The masks could not be loaded. Reload the page to try again.</span>'); });
}
const bar = (v, mark) => `<span class="score"><i ${mark ? 'class="marked"' : ''} style="--v:${Math.round(v * 100)};--m:${Math.round((mark || 0) * 100)}"></i><b>${Math.round(v * 100)}</b></span>`;
const pillars = (m) => `<dl class="pillars" style="margin:0">${Object.entries(PILLARS).map(([k, n]) => `<div><dt>${n}${m.pillars[k] ? bar(m.pillars[k].score) : '<span class="subtle">Not used</span>'}</dt><dd>${esc(m.pillars[k]?.reason || 'There is only one mask, so there is nothing to compare it with.')}</dd></div>`).join('')}</dl>`;

// The last decision, with its undo. It sits in the header, so it covers nothing and needs no timer.
let note = null;
const noteHtml = () => (note ? `<span class="note" role="status"><span>${esc(note.text)}</span><button class="link" id="note-do">${note.label}</button><button class="btn quiet icon-only" id="note-x" aria-label="Close this message">${icon('x')}</button></span>` : '');
function wireNote() {
  if ($('#note-do')) $('#note-do').onclick = () => { const f = note.act; note = null; f(); };
  if ($('#note-x')) $('#note-x').onclick = () => { note = null; $('.note').remove(); };
}

/* Start: the inbox before anything is in it */
function start() {
  $('#app').innerHTML = `${notice()}
  <header class="top"><a class="brand" href="#/">Segmentation check</a></header>
  <main class="start">
    <div><h1>Find the bad masks without the right answer</h1><p class="lead">Open a folder of microscope images and the masks a model drew on them. The tool accepts the good ones, sends back the bad ones and asks you about the rest.</p></div>
    <section><h2>See it work</h2><p>${plural(ALL.length, 'case')} from three public datasets. It takes about ${Math.round(ALL.length * .32 * (STEPS.length + 3) / 10) * 10} seconds, and you can start answering straight away.</p>${Object.keys(store.cases).length ? `<p class="warn">${icon('alert')}<span>This clears the decisions and answers from your last run. <a href="#/">Go back to it</a></span></p>` : ''}
      <div class="pair"><button class="btn main big" id="watch">Watch it run${icon('next')}</button><button class="btn quiet big" id="jump">Skip to the results</button></div></section>
    <section><h2>Use your own images</h2><p>You will install it on your machine and open a folder. Your images never leave it.</p>
      <p class="small subtle">Not built yet.</p></section>
    <p class="small subtle">Images: Rosalind Franklin Institute. Lamella set <a href="https://zenodo.org/records/24786597">Zenodo 24786597</a>, CC BY 4.0, shown smaller with masks drawn on. Vesicle and placenta sets are CC0. Icons: <a href="https://runeicons.com">Rune Icons</a>, Apache 2.0.</p>
  </main>`;
  const begin = (n) => { halt(); store = { cases: {}, mode: store.mode, n }; arrival = n < ALL.length; tab = 'review'; run.step = 0; save(); if (n < ALL.length) go(); location.hash === '#/' || !location.hash ? render() : (location.hash = '#/'); };
  $('#watch').onclick = () => begin(0); $('#jump').onclick = () => begin(ALL.length);
}

function render() {
  keys = null;
  const [, page, id] = location.hash.split('/');
  const c = page === 'case' && CASES[decodeURIComponent(id || '')];
  if (c && store.n == null) store.n = ALL.length;  // opened from a link
  c ? caseView(c) : page === 'start' || store.n == null ? start() : queue();
  scrollTo(0, 0);
}
// The focus ring is for people on a keyboard. A re-drawn button that gets its focus back after a click does not need one.
addEventListener('pointerdown', () => { document.documentElement.dataset.pointer = ''; }, true);
addEventListener('keydown', () => { delete document.documentElement.dataset.pointer; }, true);
addEventListener('hashchange', render);
addEventListener('keydown', (e) => { if (e.key === 'Escape' && $('.menu[open]')) { $('.menu').open = false; $('.menu summary').focus(); } else keys?.(e); });
addEventListener('click', (e) => { const m = $('.menu[open]'); if (m && e.target.isConnected && !m.contains(e.target)) m.open = false; });
render();
