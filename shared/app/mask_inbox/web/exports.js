// The page "Export", at #/export: a copy that stays as it is, of a window the person chooses. exports.py counts and writes, and this only shows it.
// In the public demo there is no tool that could write one, so the menu in the inbox stays there.
const PARTS = {
  masks: ['Approved masks', 'In your file type, with your class numbers', 'file'], decisions: ['Decisions', 'CSV, one row for each image', 'row'],
  ranking: ['Ranking and scores', 'CSV, best mask first for each image', 'row'], 'error-maps': ['Error maps', 'TIFF, and CSV with position and doubt from 0 to 1', 'file'],
  pictures: ['Pictures', 'PNG in colour, opens anywhere', 'file'], images: ['Images', 'Your own files, beside their masks', 'file'],
};
const USES = { software: ['For my software', ['masks', 'decisions']], train: ['To train a model', ['masks', 'decisions', 'images']], look: ['To look at', ['decisions', 'pictures']] };
const ex = { what: null, since: '', from: '', until: '', checked: false, x: null, rev: -1, busy: false, turn: 0 };  // since: "last", "all" or "days". "" until the tool says whether there was one before
const many = (n, w) => `${n.toLocaleString('en')} ${w}${n === 1 ? '' : 's'}`;
const bytes = (n) => (n >= 1e9 ? `${(n / 1e9).toFixed(1)} GB` : n >= 9.95e5 ? `${n < 9.95e6 ? (n / 1e6).toFixed(1) : Math.round(n / 1e6)} MB` : `${Math.max(1, Math.round(n / 1e3))} KB`);
const onDay = (t, start) => {  // "today, 14:02". The computer of the tool wrote it with its own time zone
  const d = new Date(t), now = new Date(), yes = new Date(now); yes.setDate(now.getDate() - 1);
  const day = d.toDateString() === now.toDateString() ? 'today' : d.toDateString() === yes.toDateString() ? 'yesterday' : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', ...(d.getFullYear() === now.getFullYear() ? {} : { year: 'numeric' }) });
  return `${start ? day.replace(/^./, (x) => x.toUpperCase()) : day}, ${d.toTimeString().slice(0, 5)}`;
};
const listWords = (a) => (a.length > 1 ? `${a.slice(0, -1).join(', ')} and ${a.at(-1)}` : a[0] || '');
const partWords = (a) => listWords(a.map((k) => PARTS[k][0].toLowerCase().replace(/approved | and scores/, '')));
const exportAsk = () => ({ what: ex.what.join(), since: ex.since === 'days' ? ex.from : ex.since || 'last', until: ex.since === 'days' ? ex.until : '', checked: ex.checked && ex.what.includes('images') ? '1' : '' });

async function exportPage() {
  if (DEMO) return location.replace('#/');
  Object.assign(ex, { what: ex.what || [...USES.software[1]], x: null, rev: -1, busy: false, since: '' });
  $('#app').innerHTML = `${notice()}<header class="top">${brand()}<a class="btn quiet" href="#/">${icon('back')}All images</a><span class="grow">${noteHtml()}</span><span class="hide-small">${docsLink('#reading-the-results')}</span></header>
    <main class="queue exports"><div class="queue-head"><div><h1>Export</h1><p id="ex-live"></p></div></div><div class="cols" id="ex-now"></div><div id="ex-past"></div></main>`;
  wireNote();
  await exportNews();
}
// Asked again when a tick changes, and when something was decided or judged meanwhile
async function exportNews() {
  if (!$('.exports') || !RUN || ex.busy || ex.since === 'days' && !ex.from && !ex.until && !ex.x) return;
  const turn = ++ex.turn, rev = sync.rev;
  const days = ex.since === 'days' && !ex.from && !ex.until;  // no day yet: nothing is chosen
  const x = ex.what.length && !days ? await ask(`export?${new URLSearchParams(exportAsk())}`) : { earlier: [], ...ex.x, files: {}, why: true, choose: days ? 'Choose a day.' : 'Choose what to export.' };
  if (turn !== ex.turn || !$('.exports')) return;  // they ticked something else meanwhile
  if (x.error) { note = { text: x.error, label: '', act: () => {}, bad: true }; return showNote(); }
  Object.assign(ex, { x, rev });
  if (!ex.since) { ex.since = x.last || x.earlier.length ? 'last' : 'all'; if (ex.since === 'all') return exportNews(); }
  exportDraw();
}
function exportDraw() {
  const x = ex.x, held = document.activeElement?.dataset?.ex, open = RUN.approved?.open;
  const pick = (k, name, says, n) => `<label><input type="radio" name="window" data-ex="since:${k}" ${ex.since === k ? 'checked' : ''}><span><b>${name}</b>${says ? `<span>${says}</span>` : ''}</span><span class="num">${n == null ? '' : n.toLocaleString('en')}</span></label>`;
  const since = x.last ? `Since ${onDay(x.last.time)}, the last export with ${partWords(ex.what)}${x.newer ? `. ${x.newer} of them changed` : ''}` : `You have not exported ${partWords(ex.what)} together yet, so this is all`;
  const day = (k, name) => `<span>${name} <input type="date" class="field" data-ex="${k}" aria-label="${name} this day" value="${ex[k]}"></span>`;
  $('#ex-live').innerHTML = `Always up to date: <button class="link" data-approved>results/approved</button>`;
  $('#ex-now').innerHTML = `<div>
    <section><h2 id="ex-w">Which images</h2><div class="card opts" role="radiogroup" aria-labelledby="ex-w">
      ${x.earlier.length || x.last ? pick('last', 'New since the last export', ex.what.length ? since : '', x.new) : ''}
      ${pick('all', 'All', '', x.all)}
      ${pick('days', 'From a day to a day', ex.since === 'days' ? `<span class="days">${day('from', 'From')}${day('until', 'to')}</span>` : '', ex.since === 'days' && (ex.from || ex.until) ? x.images : null)}</div></section>
    <section><h2>What</h2><div class="chips">${Object.entries(USES).map(([k, [name, what]]) => `<button class="btn" data-use="${k}" data-ex="use:${k}" aria-pressed="${what.join() === Object.keys(PARTS).filter((p) => ex.what.includes(p)).join()}">${name}</button>`).join('')}</div>
      <div class="card opts">${Object.entries(PARTS).map(([k, [name, says, unit]]) => `<label><input type="checkbox" data-ex="part:${k}" ${ex.what.includes(k) ? 'checked' : ''}><span><b>${name}</b><span>${says}</span></span><span class="num">${x.files?.[k] ? many(x.files[k], unit) : ''}</span></label>
        ${k === 'images' && ex.what.includes('images') ? `<label class="more"><input type="checkbox" data-ex="checked" ${ex.checked ? 'checked' : ''}><span><b>Only those a person checked</b></span><span></span></label>` : ''}`).join('')}</div></section></div>
    <aside class="card">${exportSum(x)}</aside>`;
  $('#ex-past').innerHTML = x.earlier.length ? `<section><h2>Earlier exports</h2><div class="card">${x.earlier.slice(0, 30).map((p) => `<div class="past"><span>${onDay(p.time, true)}</span><span>${many(p.images, 'image')}, ${p.window === 'all' ? 'all' : p.window === 'last' ? `new since ${onDay(p.since)}` : [p.days.from && `from ${p.days.from}`, p.days.until && `until ${p.days.until}`].filter(Boolean).join(' ')}</span>
    <span>${listWords(p.parts.map((k, i) => (i ? PARTS[k][0].toLowerCase() : PARTS[k][0])))}${p.changed ? `<b>${many(p.changed, 'decision')} changed since</b>` : ''}</span>
    ${open ? `<button class="link" data-show="${p.id}">Open</button>` : `<a class="link" href="results/exports/${p.id}.zip" download>Download</a>`}</div>`).join('')}</div>${x.earlier.length > 30 ? `<p class="small subtle">${x.earlier.length - 30} older ones are in results/exports.</p>` : ''}</section>` : '';
  if (held) $(`[data-ex="${held}"]`)?.focus();
  document.querySelectorAll('[data-ex]').forEach((i) => (i[i.type === 'date' || i.tagName === 'INPUT' ? 'onchange' : 'onclick'] = () => {
    const [k, v] = i.dataset.ex.split(':');
    if (k === 'since') { ex.since = v; if (v === 'days' && !ex.from && !ex.until) { ex.from = new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10); } }
    else if (k === 'use') ex.what = [...USES[v][1]];
    else if (k === 'part') ex.what = Object.keys(PARTS).filter((p) => (p === v ? i.checked : ex.what.includes(p)));
    else if (k === 'checked') ex.checked = i.checked;
    else ex[k] = i.value;
    exportNews();
  }));
  document.querySelectorAll('[data-show]').forEach((b) => (b.onclick = () => exportShow(b.dataset.show)));
  $('#ex-go').onclick = exportGo;
  approved();
}
const exportSum = (x) => {
  const n = x.why ? 0 : x.images, rows = n ? [['Accepted', x.accept], ['Sent back', x.reject], ...(x.taken_back ? [['Taken back since', x.taken_back]] : []), ['Size', `about ${bytes(x.size)}`]] : [];
  const left = [x.waiting && `${many(x.waiting, 'image')} still need${x.waiting === 1 ? 's' : ''} you`, x.early && `${many(x.early, 'image')} ${x.early === 1 ? 'is' : 'are'} not judged yet`].filter(Boolean), one = x.waiting + x.early === 1;
  return `<div class="big">${many(n, 'image')}</div>${rows.length ? `<dl>${rows.map(([k, v]) => `<dt>${k}</dt><dd class="num">${v.toLocaleString('en')}</dd>`).join('')}</dl>` : ''}
    ${x.choose || x.why ? `<p>${x.choose || (ex.since === 'days' ? 'Nothing was decided in these days.' : !x.all ? 'Nothing is decided yet.' : ex.since === 'last' && x.last ? 'Nothing changed since the last export.' : 'No mask here was checked by a person.')}</p>` : ''}
    ${left.length && !x.choose ? `<p>${left.length > 1 ? `${left.join(', and ')}. All of these are left out.` : `${left[0]}, and ${one ? 'is' : 'are'} left out.`}</p>` : ''}
    ${x.undecided ? `<p>The ranking holds all ${many(x.ranked, 'image')}, also ${x.undecided} that still need${x.undecided === 1 ? 's' : ''} you.</p>` : ''}
    <button class="btn main big" id="ex-go" ${x.why || ex.busy ? 'disabled' : ''}>${ex.busy ? 'Exporting' : 'Export'}</button>`;
};
async function exportShow(id) {
  if (!RUN.approved?.open) { const l = document.createElement('a'); l.href = `results/exports/${id}.zip`; l.download = ''; l.click(); return { text: 'Download started.' }; }
  const x = await ask('show', { id });
  note = { text: x.error || 'The folder is open.', label: '', act: () => {}, bad: !!x.error }; showNote();
}
async function exportGo() {
  ex.busy = true; exportDraw();
  const x = await ask('export', exportAsk());
  ex.busy = false;
  if (!$('.exports')) return;
  if (x.error) { note = { text: x.error, label: '', act: () => {}, bad: true }; showNote(); } else await exportShow(x.id);
  ex.since = ''; await exportNews();
}
