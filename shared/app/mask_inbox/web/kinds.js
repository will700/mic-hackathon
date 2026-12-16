// "What is in the images?", for the start page and "Connect your lab": the kind of object, a name for anything we have no settings for, and what
// the numbers in the masks mean if they are not ours. The first image is shown in colour, so somebody who swaps two numbers sees it.
// The tool checks all of it again (kinds.py). This file uses $, esc, icon, ask and others from app.js.
let KINDS = {}, CLASSES = {};  // what the tool offers
const OURS = [[245, 166, 35], [46, 158, 79], [229, 56, 59], [242, 210, 27]];  // the same as --class-1 to 4 in style.css
// For classes the person named. The set by Okabe and Ito, made to be told apart by colour-blind people too. Seven, so seven names at most
const THEIRS = [[230, 159, 0], [86, 180, 233], [0, 158, 115], [240, 228, 66], [0, 114, 178], [213, 94, 0], [204, 121, 167]];
const TEAL = [40, 184, 176], rgb = (c) => `rgb(${c.join(' ')})`;
function kindsFrom(s) {  // each time the tool reports. A run is about one kind, so its colours are set once for the whole page
  KINDS = s.objects; CLASSES = s.classes || {};
  const free = !!s.run && CLASSES[s.run.object]?.length === 0, set = free ? THEIRS : OURS;
  CLASS_RGB.splice(1, 99, ...set);
  document.documentElement.classList.toggle('patterned', !free);  // crack and platinum then have a pattern beside their colour
  set.forEach((c, i) => document.documentElement.style.setProperty(`--class-${i + 1}`, rgb(c)));
  return s.run?.called ? { ...KINDS, [s.run.object]: esc(s.run.called) } : KINDS;
}
// Draws the question into el. say(answer) is called each time the answer changes: { object, numbers }, or null while something is missing.
function kindAsk(el, { guess, before, most, read, say }) {
  const st = { kind: before?.object || guess || '', name: before?.called || '', mean: {}, seen: null, open: false, at: null };  // at: the number whose row they are on
  const free = () => CLASSES[st.kind]?.length === 0, names = () => CLASSES[st.kind] || [], marked = () => numbers().filter((n) => n > 0);
  const many = () => names().length > 2, odd = () => many() && marked().some((n) => n >= names().length);
  const asks = () => (free() || !many() ? marked().length > 1 : marked().length > 0);
  const usual = (n) => (n === 0 ? 'Background' : free() ? '' : !many() ? names()[1] : odd() ? '' : names()[n]);
  const numbers = () => [...new Set([...(st.seen?.numbers || []), ...Object.keys((before?.object === st.kind && before.numbers) || {}).map(Number)])].sort((a, b) => a - b);  // those that were explained before stay, also if no mask was found with them now
  const fill = () => { const was = before?.object === st.kind ? before.numbers : {}; st.mean = {}; numbers().forEach((n) => { st.mean[n] = was[n] && !(free() && was[n] === before.called) ? was[n] : usual(n); }); st.open = odd() || free() || !!st.seen?.mixed || Object.keys(was).length > 0; };
  const is = (n) => (st.mean[n] || '').trim() || (free() ? st.name.trim() : '');
  const same = (a, b) => a.toLowerCase() === b.toLowerCase();
  // Which class a number gets, in the order the tool gives them
  const list = () => (free() ? ['Background', ...numbers().map(is).filter((x, i, l) => x && !same(x, 'Background') && l.findIndex((y) => same(x, y)) === i)] : names());
  const colour = (n) => { const l = list(), k = l.findIndex((x) => same(x, is(n))); return k < 1 ? null : l.length === 2 ? TEAL : (free() ? THEIRS : OURS)[(k - 1) % 7]; };
  const answer = () => {
    if (!st.kind || !st.seen || (free() && !st.name.trim())) return null;
    const own = asks() && Object.keys(st.mean).some((n) => st.mean[n].trim() !== usual(+n));
    if (asks() && Object.keys(st.mean).some((n) => !is(n))) return null;
    return { object: free() ? `${st.kind}:${st.name.trim()}` : st.kind, numbers: own ? Object.fromEntries(Object.keys(st.mean).map((n) => [n, is(n)])) : {} };
  };
  const hint = () => (!free() ? '' : `<p class="small" id="by-hand">You decide about every image. The tool has no limits for this object, so it only puts the masks in order and marks places to look at.${most && most < 3 ? ' With one or two masks it finds loose pieces and borders in odd places, and can miss other mistakes.' : ''}</p>`);
  const rows = () => Object.keys(st.mean).map((n) => `<div><label for="n-${n}" class="num">${n}</label><i class="swatch" data-n="${n}"></i>${free()
    ? `<input class="field" id="n-${n}" aria-label="What number ${n} means" data-mean="${n}" autocomplete="off" maxlength="40" placeholder="${+n ? 'The same' : ''}" value="${esc(st.mean[n])}">`
    : `<select class="field" id="n-${n}" aria-label="What number ${n} means" data-mean="${n}"><option value="">Choose</option>${names().map((x) => `<option ${x === st.mean[n] ? 'selected' : ''}>${x}</option>`).join('')}</select>`}</div>`).join('');
  const table = (ask = true) => { const p = st.seen; return `<div class="meaning">${p.at ? `<figure><canvas width="${p.size[0]}" height="${p.size[1]}" role="img" aria-label="The image with the mask in colour"></canvas><figcaption class="small subtle">${esc(p.case)}, mask from ${esc(p.source)}</figcaption></figure>` : ''}${ask ? `<div class="rows">${rows()}</div>` : `<p class="small">If it is upside down, save the masks as MRC files too. <a href="docs/#your-folder/file-types" target="_blank" title="Opens in a new tab">More about this</a></p>`}</div>`; };
  const says = () => (many() ? names().slice(1).map((x, i) => `${i + 1} is ${x.toLowerCase()}`).join(', ') : `Every number above 0 is ${names()[1].toLowerCase()}`);
  function draw() {
    el.innerHTML = `<h3 id="kind-h">What is in the images?</h3>${st.kind ? '' : '<p class="small">Pick one to start.</p>'}
      <div class="choice" role="radiogroup" aria-labelledby="kind-h">${Object.entries(KINDS).map(([k, n]) => `<button type="button" role="radio" data-kind="${k}" aria-checked="${k === st.kind}">${n}</button>`).join('')}</div>
      ${free() ? `<div class="path"><label for="kind-name">What is its name?</label><input class="field" id="kind-name" autocomplete="off" maxlength="40" placeholder="For example: Nucleus" value="${esc(st.name)}"></div>${hint()}` : ''}
      ${!st.kind ? '' : !st.seen ? '<p class="small" role="status">Reading the first masks</p>' : !asks() ? (st.seen.mixed && st.seen.at ? `<h3>Is the mask the right way up?</h3>${table(false)}` : '') : free() || odd()
    ? `<h3>${free() ? 'What is each number in your masks?' : 'Your masks use other numbers. What does each one mean?'}</h3><p class="small">${free() ? `Leave a number empty if it is the same thing. ` : ''}Check in the image that each colour is in the right place.</p>${table()}`
    : `<details class="where" ${st.open ? 'open' : ''}><summary>${says()}. Not right?${icon('down')}</summary>${table()}</details>`}`;
    el.querySelectorAll('[data-kind]').forEach((b) => (b.onclick = () => { if (st.kind !== b.dataset.kind) { st.kind = b.dataset.kind; fill(); } draw(); $(free() ? '#kind-name' : `[data-kind="${st.kind}"]`, el).focus(); }));
    if ($('#kind-name', el)) $('#kind-name', el).oninput = (e) => { st.name = e.target.value; paint(); };
    el.querySelectorAll('[data-mean]').forEach((x) => (x.oninput = x.onchange = () => { st.mean[x.dataset.mean] = x.value; paint(); }, x.onfocus = () => { st.at = +x.dataset.mean; paint(); }));
    paint();
  }
  let grey = null;
  function paint() {
    el.querySelectorAll('.swatch').forEach((x) => { const c = colour(+x.dataset.n); x.style.background = c ? rgb(c) : ''; });
    say(answer());
    const canvas = $('canvas', el), p = st.seen; if (!canvas || !grey) return;
    const g = canvas.getContext('2d'), [W, H] = p.size, at = Uint8Array.from(atob(p.at), (x) => x.charCodeAt(0)), px = new ImageData(W, H), by = p.numbers.map((n) => colour(n) || (n === st.at && n > 0 && !same(is(n), 'Background') ? [255, 255, 255] : null));  // no name yet: white, to see where it is
    for (let i = 0; i < W * H; i++) { const c = by[at[i]]; if (c) px.data.set([...c, (i % W < W - 1 && at[i + 1] !== at[i]) || (i + W < W * H && at[i + W] !== at[i]) ? 255 : 110], i * 4); }
    const t = new OffscreenCanvas(W, H); t.getContext('2d').putImageData(px, 0, 0); g.drawImage(grey, 0, 0, W, H); g.drawImage(t, 0, 0);
  }
  draw();
  read().then((x) => {
    if (!el.isConnected) return;
    st.seen = x.error ? { numbers: null } : x;  // whatever is wrong with the files, the run says it
    if (x.before && !before) { before = x.before; st.kind = st.kind || before.object; st.name = st.name || before.called; }
    fill(); const on = document.activeElement?.id; draw(); if (on === 'kind-name') { const i = $('#kind-name', el); i.focus(); i.setSelectionRange(99, 99); }
    if (x.grey) { const i = new Image(); i.onload = () => { grey = i; paint(); }; i.src = x.grey; }
  });
}
