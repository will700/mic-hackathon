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
  return `<span class="thumb">${c.error ? icon('alert', 24) : `<img src="results/${esc(c.id)}_thumb.webp" alt="" loading="lazy"><svg viewBox="${c.slices > 1 ? '0 43 256 170' : `0 0 ${w} ${h}`}" preserveAspectRatio="none">${f.filter((x) => x.z === z).map((x) => `<path class="wrong-area" d="${x.path}"/>`).join('')}</svg>`}</span>`;
};

/* Inbox: the home screen. A run is the inbox filling up. */
let tab = 'review';
const asks = (mode) => judged().filter((c) => !said(c).outcome && ruling(c, mode) === 'review').length;
function queue() {
  if (!running()) arrival = false;
  const list = inRoute(tab);
  $('#app').innerHTML = `${notice()}
  <header class="top"><a class="brand" href="#/">Segmentation check</a><span class="grow">${noteHtml()}</span>
    <button class="btn quiet" id="tour-again">${icon('info')}<span class="hide-small">Take the tour</span></button>
    <a class="btn quiet hide-small" id="new-run" href="#/start">New run</a>
    <details class="menu modes"><summary class="btn quiet">${MODES[store.mode][0]} mode${icon('down')}</summary>
      <div class="sheet"><h2 id="mode-h">How often should it ask you?</h2>
        <div role="radiogroup" aria-labelledby="mode-h">${Object.entries(MODES).map(([k, [n, what]]) => `<button role="radio" data-mode="${k}" aria-checked="${k === store.mode}"><span><b>${n}</b>${what}</span><span class="num"></span></button>`).join('')}</div>
        <p class="small subtle">Your own decisions never change.</p></div></details>
    <details class="menu" id="export"><summary class="btn quiet" aria-label="Export">${icon('export')}<span class="hide-small">Export</span></summary><div class="sheet">${exportList()}</div></details></header>
  <main class="queue">
    <div class="queue-head" id="head"></div>
    <div id="live"></div>
    <div class="routes" role="tablist" aria-label="Where cases went">${Object.entries(ROUTES).map(([k, r]) => `
      <button role="tab" data-tab="${k}" aria-selected="${k === tab}"><b></b><span class="name">${icon(r.icon, 18)}${r.name}${r.formal ? ` <span class="formal">(${r.formal})</span>` : ''}</span><small>${r.what}</small></button>`).join('')}</div>
    <div id="list">${list.length ? `${columns()}<ol class="list">${list.map(row).join('')}</ol>` : empty()}</div>
    <p class="small subtle" id="models"></p>
  </main>`;
  document.querySelectorAll('[data-tab]').forEach((b) => (b.onclick = () => { tab = b.dataset.tab; queue(); $(`[data-tab="${tab}"]`).focus(); }));
  document.querySelectorAll('[data-mode]').forEach((b) => (b.onclick = () => { store.mode = b.dataset.mode; save(); queue(); $('.menu.modes').open = true; $(`[data-mode="${store.mode}"]`).focus(); }));
  document.querySelectorAll('[data-export]').forEach((b) => (b.onclick = () => { const n = EXPORTS[b.dataset.export].save(); note = { text: `Saved ${b.dataset.export}.csv, ${plural(n, 'row')}.`, label: '', act: () => {} }; queue(); }));
  $('#tour-again').onclick = () => tourStart();
  counts(); strip(); wireNote();
}
function counts() {
  const n = (r) => judged().filter((c) => route(c) === r).length, need = inRoute('review'), mine = judged().filter((c) => said(c).outcome).length;
  document.querySelectorAll('[data-tab]').forEach((b) => { $('b', b).textContent = n(b.dataset.tab); });
  document.querySelectorAll('[data-mode]').forEach((b) => { $('.num', b).textContent = `${plural(asks(b.dataset.mode), 'case')}${running() ? ' so far' : ''}`; });
  const begun = mine || need.some((c) => Object.keys(said(c).flags || {}).length);
  $('#head').innerHTML = `<div><h1>${need.length ? `${plural(need.length, 'case')} need${need.length === 1 ? 's' : ''} you` : running() ? 'Nothing needs you yet' : 'Nothing needs you'}</h1>
      <p>${running() ? `${store.n} of ${ALL.length} cases judged.` : `The tool judged ${plural(ALL.length, 'case')} and settled ${ALL.length - mine - need.length} on its own.`}${mine ? ` You settled ${mine}.` : ''}</p></div>
    ${need.length ? `<a class="btn main big" href="#/case/${encodeURIComponent((tour.on && need.find((c) => c.id === TOUR_CASE) || need[0]).id)}/check">${begun ? 'Continue' : 'Start checking'}${icon('next')}</a>` : ''}`;
  // One line for the person who builds the models: whose mask came out best most often
  const won = {}, named = judged().filter((c) => c.masks.length > 1 && best(c).source);
  named.forEach((c) => { won[best(c).source] = (won[best(c).source] || 0) + 1; });
  const [top] = Object.entries(won).sort((a, b) => b[1] - a[1]);
  $('#models').textContent = !running() && top ? `${top[0]} drew the best mask most often, in ${top[1]} of the ${named.length} lamella images with several masks.` : '';
}

/* The run. This is a replay: the results were made beforehand and are shown again at about the speed they were made. */
const run = { on: false, step: 0, timer: 0 };
const STEPS = 3, PER_CASE = STEPS + 3;
function strip() {
  const el = $('#live'); if (!el) return;
  if (!running()) { el.innerHTML = ''; return; }
  const c = ALL[store.n], left = Math.max(1, Math.round((ALL.length - store.n - run.step / PER_CASE) * PER_CASE * .32));
  const done = (store.n + run.step / PER_CASE) / ALL.length;
  if (!$('.working')) {
    el.innerHTML = `<section class="working" aria-label="Run"><i class="spin" aria-hidden="true"></i><div><b></b><p class="small"></p></div>
      <button class="btn quiet" id="pause"></button><button class="btn quiet" id="skip">Skip to the end</button><progress max="1" aria-label="Cases judged"></progress></section>`;
    $('#pause').onclick = () => { run.on ? halt() : go(); strip(); };
    $('#skip').onclick = () => { halt(); store.n = ALL.length; arrival = false; save(); queue(); };
  }
  $('.working').classList.toggle('paused', !run.on);
  $('.working b').textContent = run.on ? `Checking image ${store.n + 1} of ${ALL.length}` : `Paused at image ${store.n + 1} of ${ALL.length}`;
  $('.working p').textContent = `${c.id}${run.on ? `. About ${plural(left, 'second')} left` : ''}. This is a replay.`;
  $('#pause').textContent = run.on ? 'Pause' : 'Continue'; $('.working progress').value = done;
}
const halt = () => { run.on = false; clearInterval(run.timer); };
function go() { halt(); run.on = true; run.timer = setInterval(tick, 320); }
function tick() {
  if (!running()) return halt();
  if (++run.step < PER_CASE) return strip();
  const c = ALL[store.n]; run.step = 0; store.n += 1; save();
  if ($('#live')) {
    if (route(c) === tab) { const ol = $('#list ol'); ol ? ol.insertAdjacentHTML('beforeend', row(c)) : ($('#list').innerHTML = `${columns()}<ol class="list">${row(c)}</ol>`); }
    counts(); strip();
  }
  if (!running()) halt();
}
const row = (c) => {
  const a = said(c), m = c.masks.length && best(c), f = m ? m.flags.length : 0, r = route(c), q = m ? m.quality : null;
  const line = a.outcome === 'accept' ? `You accepted mask ${a.mask + 1}.` : a.outcome === 'reject' ? `You sent it back. Next step: ${a.next}.`
    : doubted(c) ? `You found ${mistakes(tally(c, c.order[0]).wrong)} in the mask the tool accepted.` : r === 'accept' ? `The tool accepted mask ${c.order[0] + 1}.` : c.why;
  const done = Object.keys(a.flags || {}).filter((k) => k.startsWith(`${c.order[0]}:`)).length, top = c.order.slice(0, 3).map((i) => i + 1).join(', ');
  return `<li><a class="row" href="#/case/${encodeURIComponent(c.id)}">${thumb(c)}
    <div><span class="id">${esc(c.id)}</span> <span class="subtle small">${OBJECT[c.object]}${c.slices > 1 ? `, ${c.slices} slices` : ''}</span><p>${esc(line)}</p></div>
    <span class="cell"><small>Places</small>${f ? (done ? `${done} of ${f} done` : f) : m ? 'none' : ''}</span>
    <span class="cell"><small>Ranking</small>${!m ? '' : c.masks.length === 1 ? 'one mask' : `${top}${c.order.length > 3 ? ` <i>+${c.order.length - 3}</i>` : ''}`}</span>
    <span class="cell big-n"><small>Score</small>${q != null ? Math.round(q * 100) : m ? '<i>not yet</i>' : ''}</span>
    ${icon('next', 18)}</a></li>`;
};
const columns = () => `<div class="row heads" aria-hidden="true"><span>Error map</span><span>${arrival ? 'Case' : tab === 'review' ? 'Case, most to check first' : 'Case'}</span><span>Places to check</span><span>Ranking of masks</span><span>Best score</span><span></span></div>`;
const empty = () => {
  const done = tab === 'review' && !running();
  return `<div class="list empty"><h2>${running() ? 'Nothing here yet' : done ? 'You are done' : 'No cases here'}</h2>
  <p>${running() ? 'Cases appear here as the tool judges them.' : done ? `All ${ALL.length} cases have an outcome. Scores, ranking and your answers are under Export.` : 'Cases appear here once you or the tool decide them.'}</p>
  ${done ? `<button class="btn main big" data-export="decisions">${icon('export')}Export decisions</button>` : ''}</div>`;
};

function download(name, rows) {
  const cell = (v) => { v = String(v ?? ''); if (/^[=+\-@]/.test(v)) v = `'${v}`; return /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v; };
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([rows.map((x) => x.map(cell).join(',')).join('\n')], { type: 'text/csv' }));
  a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
const pc = (x) => (x == null ? '' : Math.round(x * 100));
const EXPORTS = {
  decisions: { name: 'Decisions', what: 'One row per case: accept, review or reject.', save() {
    const rows = judged().map((c) => {
      const a = said(c), r = route(c);
      return [c.id, r, a.outcome ? 'person' : r === 'review' ? '' : 'tool', r === 'accept' ? (a.mask ?? c.order[0]) + 1 : '', a.next || '', c.verdict[store.mode], store.mode, RESULTS.placeholder];
    });
    download('decisions.csv', [['case', 'outcome', 'decided_by', 'mask', 'next_step', 'tool_said', 'mode', 'placeholder_scores'], ...rows]); return rows.length;
  } },
  scores: { name: 'Scores and ranking', what: 'One row per mask, best first in each case.', save() {
    const rows = judged().flatMap((c) => c.order.map((i, k) => { const m = c.masks[i]; return [c.id, k + 1, i + 1, m.source || '', pc(m.quality ?? m.rank_score), m.quality != null, ...Object.keys(PILLARS).map((p) => pc(m.pillars[p]?.score)), m.flags.length, RESULTS.placeholder]; }));
    download('scores.csv', [['case', 'rank', 'mask', 'source', 'score', 'comparable_between_cases', ...Object.keys(PILLARS), 'places_to_check', 'placeholder_scores'], ...rows]); return rows.length;
  } },
  answers: { name: 'Your answers', what: 'One row per place you checked.', save() {
    const rows = judged().flatMap((c) => told(c).map(({ m, i, v, f }) => [c.id, m + 1, i + 1, f.z + 1, f.box.join(' '), c.classes[f.says], f.others == null ? '' : c.classes[f.others],
      { mask: c.classes[f.says], others: f.others == null ? `not ${c.classes[f.says]}` : c.classes[f.others], else: 'something else', unsure: 'not sure' }[v]]));
    download('answers.csv', [['case', 'mask', 'place', 'slice', 'box_x0_y0_x1_y1', 'mask_says', 'others_say', 'person_says'], ...rows]); return rows.length;
  } },
};
const exportList = () => Object.entries(EXPORTS).map(([k, e]) => `<button data-export="${k}" ${k === 'answers' && !judged().some((c) => told(c).length) ? 'disabled' : ''}><span><b>${e.name}</b>${e.what}</span>${icon('export')}</button>`).join('');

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
const LOOKS = { mask: 'Mask', error: 'Error map', none: 'Image only' };
let keys = null;
const norm = (v) => v.toLowerCase();
function caseView(c, checking) {
  const queueNow = inRoute('review'), at = queueNow.indexOf(c), r = route(c);
  const link = (x) => `#/case/${encodeURIComponent(x.id)}${checking ? '/check' : ''}`;
  const go = (k) => queueNow[k] && link(queueNow[k]);
  const st = { mask: said(c).mask ?? c.order[0] ?? 0, z: 0, flag: -1, step: 'result', view: null, pick: null, open: false, last: null, data: null, img: null, k: 1, x: 0, y: 0 };
  const flags = () => c.masks[st.mask]?.flags || [];
  const answers = () => said(c).flags || {};
  const fkey = (i) => `${st.mask}:${i}`, got = (i) => answers()[fkey(i)];
  // Still to ask about mask j: not answered yet, and not a spot the person already answered for another mask.
  const apart = (f, g) => f.z !== g.z || f.box[0] > g.box[2] || g.box[0] > f.box[2] || f.box[1] > g.box[3] || g.box[1] > f.box[3];
  const unseen = (j) => c.masks[j].flags.map((f, i) => i).filter((i) => !answers()[`${j}:${i}`] && told(c).every((t) => t.m === j || apart(t.f, c.masks[j].flags[i])));
  const open = () => unseen(st.mask)[0] ?? -1;

  $('#app').innerHTML = `${notice()}
  <header class="top"><a class="btn quiet" href="#/">${icon('back')}All cases</a>
    <span class="strong">${esc(c.id)}</span><span class="subtle small hide-small">${OBJECT[c.object]}</span>${r === 'review' ? '' : routeChip(r)}<span class="grow">${noteHtml()}</span>
    ${at >= 0 ? `<span class="subtle small num hide-small">${plural(queueNow.length, 'case')} left</span>
    <a class="btn quiet icon-only" aria-label="Previous case" ${go(at - 1) ? `href="${go(at - 1)}"` : 'aria-disabled="true" style="opacity:.4"'}>${icon('prev')}</a>
    <a class="btn quiet icon-only" aria-label="Next case" ${go(at + 1) ? `href="${go(at + 1)}"` : 'aria-disabled="true" style="opacity:.4"'}>${icon('next')}</a>` : ''}</header>
  <main class="case"><section class="stage on-stage" aria-label="Image"><div class="view"></div><div class="under"></div></section><aside class="panel"></aside></main>`;

  /* Decide: three ways out, each says what happens next */
  function settle(what) {
    const before = JSON.stringify(store.cases[c.id] || {}), s = (store.cases[c.id] ||= {});
    if (what === 'accept') Object.assign(s, { outcome: 'accept', mask: sel(), next: '' }); else Object.assign(s, { outcome: 'reject', next: what, mask: undefined });
    save();
    note = { text: what === 'accept' ? `${c.id}: mask ${sel() + 1} accepted.` : `${c.id}: sent back. Next step: ${what}.`, label: 'Undo decision', act: () => {
      store.cases[c.id] = JSON.parse(before); save();
      const back = `#/case/${encodeURIComponent(c.id)}`; location.hash === back ? render() : (location.hash = back);
    } };
    if (tour.on) { location.hash = '#/'; return; }
    const next = queueNow[at + 1] || queueNow.find((x) => x !== c);
    location.hash = at >= 0 && next ? link(next) : '#/';
  }
  const back = `<div class="back"><button class="btn two" data-do="image again">${icon('camera')}<span><b>Retake the image</b>The image is bad</span></button>
    <button class="btn two" data-do="segment again">${icon('reject')}<span><b>Redo the masks</b>The masks are bad</span></button></div>`;
  const wire = () => { document.querySelectorAll('[data-do]').forEach((b) => (b.onclick = () => settle(b.dataset.do))); wireNote(); };

  if (c.error) {
    $('.view').innerHTML = `<p class="nothing">There is no image to show.</p>`; $('.under').remove();
    $('.panel').innerHTML = `<div class="scroll"><div class="part"><h2>${esc(c.why)}</h2><p>${esc(c.error)}</p><p>Fix the file and run the tool again. The case then comes back here by itself.</p></div></div><div class="foot">${back}</div>`;
    return wire();
  }

  const [W, H] = c.size;
  $('.view').innerHTML = `<div class="frame" style="--ar:${W / H}"><div class="zoom"><canvas width="${W}" height="${H}"></canvas><svg viewBox="0 0 ${W} ${H}"></svg></div><div class="pins"></div></div>
    <div class="map" style="--ar:${W / H}" hidden><canvas width="${W}" height="${H}"></canvas><svg viewBox="0 0 ${W} ${H}"></svg></div>`;
  $('.under').innerHTML = `${c.slices > 1 ? `<div class="jump"><span><span class="num" id="z-now"></span><small>Tall bars have more to check</small></span><div class="track"><div class="bars">${'<i></i>'.repeat(c.slices)}</div><input type="range" min="0" max="${c.slices - 1}" aria-label="Slice"></div><button class="btn" id="back-z" hidden></button></div>` : ''}
    <div class="choice looks" role="radiogroup" aria-label="What to show">${Object.entries(LOOKS).map(([k, n]) => `<button role="radio" data-look="${k}">${n}</button>`).join('')}</div>
    <span class="zoomer"><button class="btn icon-only" id="out" aria-label="Zoom out">−</button><button class="btn icon-only" id="in" aria-label="Zoom in">+</button><button class="btn" id="whole">Whole image</button></span>
    <div class="keys">${c.classes.slice(1).map((n, i) => `<span class="key" style="--c:var(--class-${c.classes.length > 2 ? i + 1 : 'single'})">${n}</span>`).join('')}</div>`;
  const legend = $('.keys').innerHTML;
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
  document.querySelectorAll('[data-look]').forEach((b) => (b.onclick = () => { st.view = b.dataset.look; draw(); }));
  if (c.slices > 1) { $('.jump input').oninput = (e) => { st.z = +e.target.value; draw(); }; $('#back-z').onclick = () => { st.z = flags()[st.flag].z; draw(); };
    $('.bars').onclick = (e) => { const b = $('.bars').getBoundingClientRect(); st.z = Math.min(c.slices - 1, Math.max(0, Math.floor((e.clientX - b.left) / b.width * c.slices))); draw(); }; }

  const tip = (f) => f.path.slice(1, -1).split('L').map((p) => p.split(' ').map(Number)).reduce((a, b) => (b[1] < a[1] ? b : a));
  // Which mask the result is about: the one chosen in the list, else the one that fits the answers best, else the tool's best.
  const asked = () => told(c).filter((t) => t.v !== 'unsure').length;
  const ranked = () => (asked() ? [...c.order].sort((a, b) => { const x = tally(c, a), y = tally(c, b); return (y.right - y.wrong) - (x.right - x.wrong); }) : c.order);
  const sel = () => st.pick ?? (st.step === 'check' ? st.mask : said(c).outcome === 'accept' ? said(c).mask : ranked()[0]);
  // The places on screen: while checking, those of the mask being asked about. In the result, also every place already answered.
  const places = () => (st.step === 'check' ? flags().map((f, i) => ({ m: st.mask, i, f })).filter(({ i }) => got(i) || i === st.flag || unseen(st.mask).includes(i))
    : [...told(c), ...(asked() ? [] : c.masks[sel()].flags.map((f, i) => ({ m: sel(), i, f })).filter((x) => !answers()[`${x.m}:${x.i}`]))]);
  // Places on this slice. The one being asked about stays visible on every slice, dashed, so the eye keeps its spot.
  // The other places wait in the panel, so only one thing on the image asks for attention.
  const here = () => places().filter(({ f, i }) => (st.step === 'check' ? i === st.flag : f.z === st.z));
  const verdict = ({ m, i, f }) => { const v = answers()[`${m}:${i}`]; if (!v) return ''; const a = agrees(f, v, sel()); return a == null ? 'unsure' : a ? 'right' : 'wrong'; };
  const VERDICT = { right: 'the mask is right', wrong: 'the mask is wrong', unsure: 'not sure' }, SIGN = { right: 'accept', wrong: 'x' };
  const mark = (x) => { const v = verdict(x); return SIGN[v] ? icon(SIGN[v], 14) : v ? '?' : places().findIndex((y) => y.m === x.m && y.i === x.i) + 1; };
  const look_ = () => st.view ?? (st.step === 'check' || asked() || !c.masks[sel()].flags.length ? 'mask' : 'error');

  function place() {  // where the picture sits; cheap, so it can run on every drag step
    st.x = Math.min(1 - 1 / st.k, Math.max(0, st.x)); st.y = Math.min(1 - 1 / st.k, Math.max(0, st.y));
    zoom.style.transform = `scale(${st.k}) translate(${-st.x * 100}%, ${-st.y * 100}%)`;
    frame.style.setProperty('--k', st.k); frame.style.cursor = st.k > 1 ? 'grab' : ''; frame.style.touchAction = st.k > 1 ? 'none' : '';
    $('.map').hidden = st.k < 1.05;
    const box = $('.map rect'); if (box) { box.setAttribute('x', st.x * W); box.setAttribute('y', st.y * H); box.setAttribute('width', W / st.k); box.setAttribute('height', H / st.k); }
    $('#whole').disabled = $('#out').disabled = st.k === 1;
    $('.pins').innerHTML = here().map((q) => {
      const { f, i, m } = q, [px, py] = tip(f), x = (px / W - st.x) * st.k, y = (py / H - st.y) * st.k;
      if (x < 0 || x > 1 || y < 0 || y > 1) return '';
      return `<button class="pin ${verdict(q)}" aria-label="Place ${i + 1}${verdict(q) ? `, ${VERDICT[verdict(q)]}` : ''}" aria-current="${st.step === 'check' && i === st.flag}" data-pin="${m}:${i}" style="left:${Math.min(.97, Math.max(.03, x)) * 100}%;top:${Math.min(.96, Math.max(.04, y)) * 100}%">${mark(q)}</button>`;
    }).join('');
    document.querySelectorAll('[data-pin]').forEach((b) => (b.onclick = () => { const [m, i] = b.dataset.pin.split(':').map(Number); st.mask = m; pick(i); }));
  }
  function draw() {
    const g = $('.zoom canvas').getContext('2d');
    if (st.img) c.slices > 1 ? g.drawImage(st.img, st.z % 8 * W, Math.floor(st.z / 8) * H, W, H, 0, 0, W, H) : g.drawImage(st.img, 0, 0, W, H);
    const view = look_();
    if (st.data && view !== 'none') {
      const v = st.data[sel()], ask = st.data[st.mask], o = st.z * W * H, px = new ImageData(W, H);
      // While a question is open, the disputed pixels stay uncoloured: the person sees the image and not the mask's answer.
      const blank = (i) => st.step === 'check' && ask[i] & 128;
      for (let i = 0; i < W * H; i++) {
        if (view === 'error') { px.data.set(v[o + i] & 128 ? [232, 33, 39, 205] : [0, 0, 0, 40], i * 4); continue; }  // red: likely wrong
        const k = v[o + i] & 127;
        if (!k || blank(o + i)) continue;
        const same = (n) => (v[n] & 127) === k || blank(n);
        const edge = (i % W < W - 1 && !same(o + i + 1)) || (i + W < W * H && !same(o + i + W));
        px.data.set([...(c.classes.length > 2 ? CLASS_RGB[k] : SINGLE), edge ? 255 : 56], i * 4);
      }
      const t = new OffscreenCanvas(W, H); t.getContext('2d').putImageData(px, 0, 0); g.drawImage(t, 0, 0);
    }
    const lit = st.step === 'check' && flags()[st.flag];
    const lines = (lit && view !== 'none' ? `<path class="dark" fill-rule="evenodd" d="M0 0H${W}V${H}H0Z${lit.path}"/>` : '')
      + here().map(({ f }) => `<path class="halo" d="${f.path}"/><path class="outline ${lit ? 'lit' : ''} ${lit && st.arrived ? 'arrive' : ''} ${f.z === st.z ? '' : 'away'}" d="${f.path}"/>`).join('');
    st.arrived = false;
    $('.zoom svg').innerHTML = lines;
    $('.map canvas').getContext('2d').drawImage($('.zoom canvas'), 0, 0); $('.map svg').innerHTML = `${lines}<rect/>`;
    document.querySelectorAll('[data-look]').forEach((b) => b.setAttribute('aria-checked', b.dataset.look === view));
    $('.keys').innerHTML = view === 'mask' ? legend : view === 'error' ? '<span class="key" style="--c:var(--error)">Likely wrong</span>' : '';
    if (c.slices > 1) {
      const p = c.masks[sel()].profile, most = Math.max(...p, 1), f = flags()[st.flag];
      document.querySelectorAll('.bars i').forEach((el, i) => { el.style.height = `${100 * p[i] / most}%`; el.className = i === st.z ? 'on' : ''; });
      $('.jump input').value = st.z; $('#z-now').textContent = `Slice ${st.z + 1} of ${c.slices}`;
      $('#back-z').hidden = !(st.step === 'check' && f && f.z !== st.z); if (f) $('#back-z').textContent = `Back to place ${nth(st.flag)}`;
    }
    place();
  }
  function pick(i) {
    const f = flags()[i];
    st.step = 'check'; st.arrived = true; st.flag = i; st.z = f.z; st.pick = null; st.view = null; glide();
    const w = (f.box[2] - f.box[0]) / W, h = (f.box[3] - f.box[1]) / H;
    st.k = Math.min(2.5, Math.max(1, .3 / Math.max(w, h))); st.x = (f.box[0] + f.box[2]) / 2 / W - .5 / st.k; st.y = (f.box[1] + f.box[3]) / 2 / H - .5 / st.k;
    panel(); draw();
  }
  function result() { st.step = 'result'; st.pick = null; st.view = null; st.k = 1; glide(); const p = places()[0]; if (p) st.z = p.f.z; panel(); draw(); }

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
    open() >= 0 ? pick(open()) : result();
  }
  const nth = (i) => places().findIndex((x) => x.i === i) + 1;
  const listed = (l) => l.map((j) => places().findIndex((x) => x.i === j) + 1).join(', ').replace(/, (\d+)$/, ' and $1');
  function lastLine() {
    if (!st.last) return '';
    const { list, v } = st.last, i = list[0], more = v === 'unsure' || v === 'else' ? [] : same(i), n = list.length;
    const what = v === 'unsure' ? `You were not sure about place ${nth(i)}.`
      : `${n > 1 ? `${n} places` : `Place ${nth(i)}`}: you said ${word(i, v)}. ${v === 'mask' ? `Mask ${st.mask + 1} says the same.` : `Mask ${st.mask + 1} does not, so it is wrong there.`}`;
    return `<div class="last" role="status"><p>${what}</p><button class="link" id="undo">Undo answer</button>${more.length ? `<button class="link" id="more">Answer ${word(i, v)} for ${more.length === 1 ? 'place' : 'places'} ${listed(more)} too</button>` : ''}</div>`;
  }
  /* Result: what the tool found, changed by what the person said. One conclusion, then the ranking it rests on */
  function conclusion() {
    const t = asked(), top = ranked()[0], w = tally(c, top), n = w.right + w.wrong, q = best(c).quality, one = c.masks.length === 1, name = `Mask ${top + 1}`;
    const all = n === 1 ? 'your answer' : n === 2 ? 'both of your answers' : `all ${n} of your answers`;
    const rest = unseen(top).length, yet = rest ? ` ${plural(rest, 'more place')} to check in it.` : '';
    const was = top !== c.order[0] ? ` The tool had ranked mask ${c.order[0] + 1} first.` : '';
    if (said(c).outcome === 'accept') return [`You accepted mask ${said(c).mask + 1}`, 'You can still change this.'];
    if (said(c).outcome) return ['You sent this back', `Next step: ${said(c).next}. You can still change this.`];
    if (t && !w.right) return [one ? 'This mask does not fit what you saw' : 'No mask fits what you saw', one ? `It is wrong in ${n === 1 ? 'the place' : `all ${n} places`} you checked.` : 'Every mask is wrong in the places you checked.'];
    if (t && !w.wrong) return [`${name} fits what you saw`, `It agrees with ${all}.${was}${yet}`];
    if (t) return [`${name} comes closest to what you saw`, `It agrees with ${w.right} of your ${n} answers.${was}${yet}`];
    if (r === 'accept') return [`The tool accepted mask ${top + 1}`, `It scores ${pc(q)}${one ? '' : `, the best of ${c.masks.length}`}.`];
    if (r === 'reject') return ['The tool sent this back', `The highest score is ${pc(q)}. No mask is good enough to use.`];
    return [one ? 'The tool is not sure about this mask' : `${name} looks best, but the tool is not sure`, `${best(c).flags.length ? `${plural(best(c).flags.length, 'place')} in it may be wrong, shown in red.` : 'Its score is not high enough to accept by itself.'}${c.limit ? ` ${c.limit}` : ''}`];
  }
  const scale = (m) => {  // one line from 0 to 100: where each mode draws the limits, and where the masks are
    const [yes, no] = RESULTS.cuts[store.mode].map((x) => x * 100);
    return `<div class="scale" role="img" aria-label="Score ${pc(m.quality)}. Below ${no} is sent back, from ${no} the tool asks you, from ${yes} it accepts.">
      <div class="zones"><span style="width:${no}%">Send back</span><span style="width:${yes - no}%">Ask</span><span style="width:${100 - yes}%">Accept</span></div>
      <div class="line"><i style="left:${no}%"></i><i style="left:${yes}%"></i>${c.order.map((j) => `<u class="${c.masks[j] === m ? 'on' : ''}" style="left:${pc(c.masks[j].quality)}%"></u>`).join('')}</div></div>`;
  };
  const ranking = () => {
    const t = asked(), on = sel(), m = c.masks[on], none = best(c).quality == null;
    return `${c.masks.length > 1 ? `<div class="rank ${t ? 'with' : ''}" role="radiogroup" aria-label="Masks, best first">
      <div class="rank-head" aria-hidden="true"><span>Masks, best first</span>${t ? '<span>Your answers</span>' : ''}<span>Score</span></div>
      ${ranked().map((j) => { const x = c.masks[j], w = tally(c, j); return `<button role="radio" aria-checked="${j === on}" data-mask="${j}"><span><b>Mask ${j + 1}</b>${x.source ? ` <small>${esc(x.source)}</small>` : ''}</span>${t ? `<span>${w.right} of ${w.right + w.wrong}</span>` : ''}<b class="num">${pc(x.quality ?? x.rank_score)}</b></button>`; }).join('')}</div>` : ''}
      ${none ? `<p class="small subtle">${c.masks.length > 1 ? 'These scores only rank the masks in this case.' : `Score ${pc(m.rank_score)} of 100. It cannot be compared with other cases.`}</p>` : scale(m)}
      <details ${st.open ? 'open' : ''}><summary>Why mask ${on + 1} scores ${pc(m.quality ?? m.rank_score)}${icon('down')}</summary><p class="small">The score combines three checks.</p>${pillars(m)}</details>`;
  };
  function panel() {
    const had = document.activeElement?.closest('.panel'), n = flags().length;
    let main, foot;
    if (st.step === 'check') {
      const f = flags()[st.flag];
      main = `<div class="part"><h3>Place ${places().findIndex((x) => x.i === st.flag) + 1} of ${places().length}</h3>
        <div class="spots">${places().map((x) => `<button class="pin ${verdict(x)}" data-pick="${x.i}" aria-current="${x.i === st.flag}" aria-label="Place ${x.i + 1}${verdict(x) ? `, ${VERDICT[verdict(x)]}` : ', not checked'}">${mark(x)}</button>`).join('')}</div>
        <h2 class="question" tabindex="-1">What is inside the outline?</h2>
        <div class="answers">${two(f).map(([name, v]) => `<button class="answer" data-say="${v}" aria-pressed="${got(st.flag) === v}">${swatch(name)}<span><b>${name}</b>${CLASS_NOTE[name] || ''}</span><kbd>${keyOf(name, v)}</kbd></button>`).join('')}</div>
        <div class="others">${extra(f).map(([name, v]) => `<button class="btn quiet" data-say="${v}" aria-pressed="${got(st.flag) === v}">${name} <kbd>${keyOf(name, v)}</kbd></button>`).join('')}</div>
        ${lastLine()}</div>`;
      foot = `<button class="btn quiet" id="now">Stop and see the result</button>`;
    } else {
      const [head, text] = conclusion(), t = asked(), on = sel(), w = tally(c, on), more = unseen(on), left = t ? more.length : c.masks[on].flags.length;
      const held = !doubted(c) && r === 'accept' && on === (said(c).mask ?? c.order[0]), open_ = r === 'review';
      // One filled button: the next sensible step. Accept only earns it from the person's own answers.
      const accept = held ? '' : `<button class="btn tall ${open_ && t && !w.wrong && !left ? 'main' : ''}" data-do="accept">${icon('accept')}Accept mask ${on + 1}${w.wrong ? ' anyway' : ''}<kbd>A</kbd></button>`;
      const check = left ? `<button class="btn tall ${open_ && !w.wrong ? 'main' : ''}" id="again">${icon('flag')}Check ${t ? `its ${more.length === 1 ? 'other place' : `${more.length} other places`}` : plural(left, 'place')}<kbd>C</kbd></button>` : '';
      main = `<div class="part"><h2 class="head" tabindex="-1">${head}</h2><p>${esc(text)}</p>${st.last ? '<button class="link" id="undo">Undo last answer</button>' : ''}</div><div class="part">${ranking()}</div>`;
      foot = `${check}${accept}<p class="small subtle or">Or send it back</p>${back}`;
    }
    $('.panel').innerHTML = `<div class="scroll">${main}</div><div class="foot">${foot}</div>`;
    document.querySelectorAll('[data-pick]').forEach((b) => (b.onclick = () => pick(+b.dataset.pick)));
    document.querySelectorAll('[data-say]').forEach((b) => (b.onclick = () => answer([st.flag], b.dataset.say)));
    document.querySelectorAll('[data-mask]').forEach((b) => (b.onclick = () => { st.pick = +b.dataset.mask; panel(); draw(); $(`[data-mask="${st.pick}"]`).focus(); }));
    if ($('details', $('.panel'))) $('details', $('.panel')).ontoggle = (e) => { st.open = e.target.open; };
    if ($('#now')) $('#now').onclick = result;
    if ($('#again')) $('#again').onclick = () => { const j = sel(), next = asked() ? unseen(j)[0] : 0; st.mask = j; st.last = null; pick(asked() ? next : Math.max(0, open())); };
    if ($('#undo')) $('#undo').onclick = () => { store.cases[c.id].flags = JSON.parse(st.last.before); save(); const i = st.last.list[0]; st.last = null; pick(i); };
    if ($('#more')) $('#more').onclick = () => answer([...same(st.last.list[0])], st.last.v);
    wire();
    if (had) $('.panel h2').focus({ preventScroll: true });  // a keyboard user carries on where they were
  }
  keys = (e) => {
    if (tour.on && tour.info) return;  // a tip is open and covers the screen
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key.toUpperCase(), say = st.step === 'check' && [...two(flags()[st.flag]), ...extra(flags()[st.flag])].find(([n, v]) => String(keyOf(n, v)) === k)?.[1];
    const way = st.step === 'result' && { A: '[data-do="accept"]', C: '#again', I: '[data-do="image again"]', M: '[data-do="segment again"]' }[k];
    if (say) { answer([st.flag], say); $('.panel h2').focus({ preventScroll: true }); }
    else if (way && $(way)) $(way).click();
    else if (e.key === '+' || e.key === '=') $('#in').click(); else if (e.key === '-') $('#out').click();
    else if (c.slices > 1 && /^Arrow(Left|Right)$/.test(e.key) && !e.target.matches('input')) { st.z = Math.min(c.slices - 1, Math.max(0, st.z + (e.key === 'ArrowLeft' ? -1 : 1))); draw(); }
    else return;
    e.preventDefault();
  };
  st.z = flags()[0]?.z ?? Math.floor(c.slices / 2);
  checking && r === 'review' && open() >= 0 ? pick(open()) : result();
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
    <section><h2>See it work</h2><p>${plural(ALL.length, 'image')} from three public datasets. The run takes about ${Math.round(ALL.length * .32 * PER_CASE / 10) * 10} seconds.</p>${Object.keys(store.cases).length ? `<p class="warn">${icon('alert')}<span>This clears the decisions and answers from your last run. <a href="#/">Go back to it</a></span></p>` : ''}
      <div class="pair">${store.toured ? `<button class="btn main big" id="watch">Watch it run${icon('next')}</button><button class="btn quiet big" id="guide">Take the tour</button>` : `<button class="btn main big" id="guide">Take the tour${icon('next')}</button><button class="btn quiet big" id="watch">Watch without the tour</button>`}<button class="btn quiet big" id="jump">Go to the results</button></div></section>
    <section><h2>Use your own images</h2><p>You will install it on your machine and open a folder. Your images never leave it.</p>
      <p class="small subtle">Not built yet.</p></section>
    <p class="small subtle">Images: Rosalind Franklin Institute. Lamella set <a href="https://zenodo.org/records/24786597">Zenodo 24786597</a>, CC BY 4.0, shown smaller with masks drawn on. Vesicle and placenta sets are CC0. Icons: <a href="https://runeicons.com">Rune Icons</a>, Apache 2.0.</p>
  </main>`;
  const begin = (n) => { halt(); store = { cases: {}, mode: store.mode, n, toured: store.toured }; arrival = n < ALL.length; tab = 'review'; run.step = 0; save(); if (n < ALL.length) go(); location.hash === '#/' || !location.hash ? render() : (location.hash = '#/'); };
  $('#watch').onclick = () => { store.toured = true; begin(0); }; $('#jump').onclick = () => { store.toured = true; begin(ALL.length); };
  $('#guide').onclick = () => { begin(0); tourStart(); };
}

/* Tour: the person finishes one real case while tips point at what matters. A tip either explains (Next) or waits for the
   person to do it. Steps that wait leave the lit part clickable and block the rest. */
const TOUR_CASE = 'img_0146', tour = { on: false, i: 0, info: false };
const answered = () => told(CASES[TOUR_CASE]).length, settled = () => !!said(CASES[TOUR_CASE]).outcome;
const TOUR = [  // one short line each. If a tip needs more words, fix the screen instead
  { on: '#live', text: ['The tool is checking your images', 'This bar moves while it works.'], skip: () => !running() },
  { on: '.routes', text: ['Every image goes into one of these lists', '<b>Needs you</b> is your to-do list.'] },
  { on: `.row[href*="${TOUR_CASE}"]`, text: ['One row is one image', 'Red marks likely mistakes.'] },
  { on: '#head .main', text: ['Blue is your next step', 'Click it.'], until: () => /\/check$/.test(location.hash) },
  { on: '.answers', lit: '.case', text: ['What is in the lit area?', 'Click your answer.'], until: () => answered() > 0 },
  { on: '.answers', lit: '.case', text: ['And this one?', 'Answer again.'], until: () => answered() > 1 },
  { on: '.rank', text: ['Your answers re-ranked the masks', 'The best match is now first.'] },
  { on: '.foot', text: ['Keep following blue', 'You finish by accepting a mask.'], until: () => settled() || /Place/.test($('.panel h3')?.textContent || '') },
  { quiet: true, until: settled },
  { on: '.routes', text: ['Done. That image is off your list', 'You can open it again any time.'] },
  { on: '.modes', text: ['Too many questions, or too few?', 'Change how often it asks you.'] },
  { on: '#export', text: ['Save your results', 'Decisions, scores and answers.'] },
  { on: '#new-run', text: ['Ready for more images?', 'Start a new run here.'], skip: () => !$('#new-run')?.offsetWidth },
];
function tourStart() {
  delete store.cases[TOUR_CASE]; tab = 'review'; note = null; Object.assign(tour, { on: true, i: 0 }); store.toured = true; save();
  if (location.hash && location.hash !== '#/') location.hash = '#/'; else render();
  if (!$('#tour')) document.body.insertAdjacentHTML('beforeend', '<div id="tour"><i></i><i></i><i></i><i></i><i class="cover"></i><div class="ring"></div><div class="tip" role="dialog" aria-live="polite"></div></div>');
  tour.shown = -1; requestAnimationFrame(tourFrame);
}
function tourEnd() { tour.on = tour.info = false; $('#tour')?.remove(); if (!location.hash || location.hash === '#/') queue(); }
function tourFrame() {  // follows the lit part on every frame, so scrolling, resizing and new rows cannot leave it behind
  if (!tour.on) return;
  const step = TOUR[tour.i], box = $('#tour');
  if (!step) return tourEnd();
  const next = () => { tour.i += 1; };
  if (step.until?.() || step.skip?.()) { next(); return requestAnimationFrame(tourFrame); }
  const el = step.on && $(step.on), b = el?.getBoundingClientRect();
  box.hidden = !b || !b.width; tour.info = !box.hidden && !step.until;
  if (!box.hidden) {
    const tip = $('.tip', box), W = innerWidth, H = innerHeight, p = 6;
    if (tour.shown !== tour.i) {
      tour.shown = tour.i; el.scrollIntoView({ block: 'center' });
      const real = TOUR.filter((x) => !x.quiet), at = real.indexOf(step) + 1, last = tour.i === TOUR.length - 1;
      tip.innerHTML = `<p class="small subtle">${at} of ${real.length}</p><h2>${step.text[0]}</h2><p>${step.text[1]}</p><div><button class="link" id="tour-x">${last ? '' : 'Skip the tour'}</button>${step.until ? '' : `<button class="btn main" id="tour-n">${last ? 'Finish' : 'Next'}</button>`}</div>`;
      $('#tour-x').onclick = tourEnd; if ($('#tour-n')) { $('#tour-n').onclick = next; $('#tour-n').focus({ preventScroll: true }); }
      $('.cover', box).hidden = !!step.until;
    }
    const x0 = Math.max(0, b.left - p), y0 = Math.max(0, b.top - p), x1 = Math.min(W, b.right + p), y1 = Math.min(H, b.bottom + p);
    const put = (n, x, y, w, h) => Object.assign(n.style, { left: `${x}px`, top: `${y}px`, width: `${Math.max(0, w)}px`, height: `${Math.max(0, h)}px` });
    // Some steps need more than the thing they point at: to answer a question you must see the image
    const l = step.lit ? $(step.lit).getBoundingClientRect() : { left: x0, top: y0, right: x1, bottom: y1 };
    const [a, c, d, e] = box.children; put(a, 0, 0, W, l.top); put(c, 0, l.bottom, W, H - l.bottom); put(d, 0, l.top, l.left, l.bottom - l.top); put(e, l.right, l.top, W - l.right, l.bottom - l.top);
    put($('.cover', box), x0, y0, x1 - x0, y1 - y0); put($('.ring', box), x0, y0, x1 - x0, y1 - y0);
    // The tip goes where there is room: below, above, left, right, or over the corner of something very large
    const w = tip.offsetWidth, h = tip.offsetHeight, g = 14, mid = Math.min(W - w - 12, Math.max(12, (x0 + x1) / 2 - w / 2)), side = Math.min(H - h - 12, Math.max(12, y0));
    const [x, y] = y1 + g + h < H ? [mid, y1 + g] : y0 - g - h > 0 ? [mid, y0 - g - h] : x0 - g - w > 0 ? [x0 - g - w, side] : x1 + g + w < W ? [x1 + g, side] : [x0 + 20, y0 + 20];
    tip.style.transform = `translate(${x}px, ${y}px)`;
  }
  requestAnimationFrame(tourFrame);
}

function render() {
  keys = null;
  const [, page, id, step] = location.hash.split('/');
  const c = page === 'case' && CASES[decodeURIComponent(id || '')];
  if (c && store.n == null) store.n = ALL.length;  // opened from a link
  c ? caseView(c, step === 'check') : page === 'start' || store.n == null ? start() : queue();
  scrollTo(0, 0);
}
// The focus ring is for people on a keyboard. A re-drawn button that gets its focus back after a click does not need one.
addEventListener('pointerdown', () => { document.documentElement.dataset.pointer = ''; }, true);
addEventListener('keydown', () => { delete document.documentElement.dataset.pointer; }, true);
addEventListener('hashchange', render);
addEventListener('keydown', (e) => { const m = $('.menu[open]'); if (e.key === 'Escape' && tour.on) tourEnd(); else if (e.key === 'Escape' && m) { m.open = false; $('summary', m).focus(); } else keys?.(e); });
addEventListener('click', (e) => { if (e.target.isConnected) document.querySelectorAll('.menu[open]').forEach((m) => { if (!m.contains(e.target)) m.open = false; }); });
render();
