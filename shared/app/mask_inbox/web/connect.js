// The page "Connect your lab", #/connect: images in, decisions out, and what went through. It uses $, esc, icon, ask and others from app.js.
// The tool never sends the lab's whole address here, only its start, as the rest may hold a password. The signing secret comes once, when
// somebody asks for it, and is gone when they leave. So does the key for other computers.
const lab = { timer: 0, says: null, moving: false, how: 'curl', place: '', get: '', key: '', changing: false, tested: null, secret: '', renewed: false };

async function connect() {
  if (DEMO || SAMPLE) return location.replace(DEMO ? '#/start' : '/#/connect');  // the sample has nothing to connect. In the demo, the first page says what to do instead
  Object.assign(lab, { says: null, moving: false, changing: false, tested: null, secret: '', key: '' });
  $('#app').innerHTML = `${notice()}
  <header class="top">${brand()}${RUN ? `<a class="btn quiet" href="#/">${icon('back')}All images</a>` : ''}<span class="grow"></span>${docsLink('#sending-images')}</header>
  <main class="connect"><div><h1>Connect your lab</h1><p class="lead">Your lab's software sends each image here by itself, and gets the decision back.</p></div><div id="ends"></div></main>`;
  await labNews();
}
async function labNews() {
  clearTimeout(lab.timer);
  const main = $('.connect'), x = await ask('lab');
  if (!main || !main.isConnected) return;  // they have left the page
  lab.timer = setTimeout(labNews, 2000);
  if (x.error) { if (!down) $('#ends').innerHTML = oopsLine(x.error); lab.says = null; return; }
  if (lab.says?.on !== x.on) x.on ? labOn(x) : labOff(x);
  if (x.on && !lab.moving) labLive(x);
  lab.says = x;
}
const oopsLine = (text) => `<p class="warn" role="alert">${icon('alert')}<span>${esc(text)}</span></p>`;
const clock = (t) => { const d = new Date(t), old = d.toDateString() !== new Date().toDateString(); return `${old ? `${d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })}, ` : ''}${d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })}`; };
const copies = (id) => (navigator.clipboard ? `<button class="btn" data-copy="${id}">Copy</button>` : '');
const SENT = { accept: 'accepted', reject: 'sent back', review: 'needs a person' };

/* The first question. The rest of the page shows only what fits the answer */
const PLACES = { here: ['On this computer', ''], network: ['On another computer in our network', ''], else: ['Somewhere else', 'For example a cluster or a cloud'] };
const where = (x) => lab.place || x.outside?.where || 'here';
const question = (x) => `<h2 id="where-h">Where does the software run that makes your masks?</h2>
  <div class="picks" role="radiogroup" aria-labelledby="where-h">${Object.entries(PLACES).map(([k, [n, more]]) => `<button type="button" role="radio" data-place="${k}" aria-checked="${k === where(x)}"><b>${n}</b>${more ? `<span>${more}</span>` : ''}</button>`).join('')}</div>`;

/* Not connected yet, or moving to another folder or kind: which folder, and what is in the images */
function labOff(x) {
  lab.moving = x.on;
  $('#ends').innerHTML = `${x.on ? '' : `<section class="card">${question(x)}</section>`}<form class="card" id="turn-on"><h2>${x.on ? 'Change the folder or what is in the images' : 'Where should the images be kept?'}</h2>
    <p>${x.on ? 'Images that came in stay in the folder they are in. Your lab sends to the same address, with the same key.' : 'Choose a folder on this computer. It can be a new one.'}</p>
    <div class="path"><label for="lab-folder">Folder</label><div><input class="field" id="lab-folder" autocomplete="off" spellcheck="false" value="${esc(x.folder)}"><button type="button" class="btn big" id="lab-choose">Choose</button></div></div>
    <div id="kind"></div>
    <p class="small" id="again-note" hidden>All images are judged again. ${x.decided ? `You decided about ${plural(x.decided, 'image')}. ${x.decided === 1 ? 'It comes' : 'They come'} back to you.` : ''}</p>
    <div id="lab-oops"></div><div class="pair"><button class="btn main big">${x.on ? 'Change' : `Connect${icon('next')}`}</button>${x.on ? '<button type="button" class="btn quiet big" id="lab-stay">Cancel</button><button type="button" class="btn quiet big" id="lab-leave">Disconnect</button>' : ''}</div></form>`;
  document.querySelectorAll('[data-place]').forEach((b) => (b.onclick = () => { lab.place = b.dataset.place; document.querySelectorAll('[data-place]').forEach((y) => y.setAttribute('aria-checked', y === b)); }));
  const oops = (text) => { $('#lab-oops').innerHTML = text ? oopsLine(text) : ''; };
  let what = null;
  const sorted = (n) => JSON.stringify(Object.entries(n || {}).sort()), other = () => !!x.kind && !!what && $('#lab-folder').value.trim() === x.folder && (what.object.toLowerCase() !== x.kind.toLowerCase() || sorted(what.numbers) !== sorted(x.numbers));
  const kinds = () => { const folder = $('#lab-folder').value.trim(); kindAsk($('#kind'), { guess: $('[data-kind][aria-checked="true"]')?.dataset.kind || x.object, before: folder === x.folder && x.kind ? x : null, read: () => (folder ? ask('numbers', { folder }) : Promise.resolve({})), say: (y) => { what = y; $('#again-note').hidden = !other(); } }); };
  kinds(); $('#lab-folder').onchange = kinds;  // another folder may hold other numbers
  if ($('#lab-stay')) $('#lab-stay').onclick = () => { lab.moving = false; labOn(lab.says || x); labLive(lab.says || x); };
  if ($('#lab-leave')) $('#lab-leave').onclick = async (e) => { e.currentTarget.disabled = true; const r = await ask('leave', {}); if (r.error) return oops(r.error); lab.moving = false; await poll(); };
  $('#lab-choose').onclick = async (e) => {
    const b = e.currentTarget; b.disabled = true; oops(''); const r = await ask('choose', {}); if (!b.isConnected) return;
    b.disabled = false; if (r.folder) { $('#lab-folder').value = r.folder; kinds(); } else if (r.none) oops('This computer has no folder window for the tool to open. Paste where the folder is instead.');
  };
  $('#turn-on').onsubmit = async (e) => {
    e.preventDefault(); const b = $('.main', e.target);
    if (!$('#lab-folder').value.trim()) return oops('Choose a folder, or paste where it is.');
    if (!what) return oops(!$('[data-kind][aria-checked="true"]') ? 'Choose what is in the images.' : $('#kind-name') && !$('#kind-name').value.trim() ? 'Say what is in the images.' : 'Say what each number in the masks means.');
    b.disabled = true; oops('');
    const r = await ask('connect', { folder: $('#lab-folder').value, ...what });
    if (r.error) { if (b.isConnected) { b.disabled = false; oops(r.error); } } else { if (lab.moving) { lab.moving = false; lab.says = null; } await poll(); if ($('#turn-on')) await labNews(); }  // the first draws this page again if something changed
  };
}

/* Connected. The parts that change have an id, and labLive fills them, so nothing moves while somebody types */
const picks = (name, all, on, label) => `<div class="choice" role="radiogroup" aria-label="${label}">${all.map(([k, n]) => `<button type="button" role="radio" data-${name}="${k}" aria-checked="${k === on}">${n}</button>`).join('')}</div>`;
const getting = (x) => lab.get || (where(x) === 'else' && !x.to ? 'ask' : 'call');
const ready = (x) => where(x) === 'here' || !!x.outside;  // without a way in, an example would not work
function labOn(x) {
  $('#ends').innerHTML = `<p class="small kept">Images are kept in <b class="strong">${esc(x.folder)}</b>, as ${esc(x.called || x.object)}. ${x.fixed ? '' : '<button type="button" class="link" id="lab-move">Change or disconnect</button>'}</p>
  <section class="card">${question(x)}<div id="way-in"></div></section>
  ${ready(x) ? `<section class="card"><div class="card-head"><h2>Send images</h2><span class="small" id="in-now"></span></div>
    ${picks('how', [['curl', 'Terminal'], ['python', 'Python']], lab.how, 'Example for')}
    ${lab.how === 'python' && getting(x) === 'ask' ? '<p>One program does both: it sends your images and waits for the decisions. It is below.</p>' : `<div class="copy"><pre id="send" tabindex="0" aria-label="Example"></pre>${copies('send')}</div>`}
    <p class="small">Change the names to your own.${where(x) === 'here' ? ' Or save the files in the folder above, and the tool finds them.' : ''} <a href="docs/#sending-images" target="_blank" title="Opens in a new tab">More about sending</a></p></section>
  <section class="card"><div class="card-head"><h2>Get the decisions</h2><span class="small" id="out-now"></span></div>
    ${picks('get', [['call', 'We call your address'], ['ask', 'Your software asks us']], getting(x), 'How your software hears of a decision')}
    <div id="out"></div></section>` : ''}
  <section class="card"><h2>Activity</h2><ol class="went" id="log"></ol></section>
  <details class="where"><summary>How to start it like this next time${icon('down')}</summary><div class="copy"><code id="again">${esc(x.command)}</code>${copies('again')}</div></details>
  <p class="small"><a href="docs/#coding-agent" target="_blank" title="Opens in a new tab">Let a coding agent set this up</a></p>`;
  const pick = (name, act) => document.querySelectorAll(`[data-${name}]`).forEach((b) => (b.onclick = () => { act(b.dataset[name]); const y = lab.says || x; labOn(y); labLive(y); $(`[data-${name}="${b.dataset[name]}"]`)?.focus(); }));
  pick('place', (k) => { lab.place = k; lab.get = ''; }); pick('how', (k) => { lab.how = k; }); pick('get', (k) => { lab.get = k; lab.changing = false; });
  $('#ends').onclick = async (e) => {
    const b = e.target.closest('[data-copy]'); if (!b) return;
    try { await navigator.clipboard.writeText($(`#${b.dataset.copy}`).textContent); b.textContent = 'Copied'; } catch { b.textContent = 'Not copied'; }
    setTimeout(() => { b.textContent = 'Copy'; }, 2000);
  };
  if ($('#lab-move')) $('#lab-move').onclick = () => labOff(lab.says || x);
  wayIn(x);
  if (!ready(x)) return;
  if (getting(x) === 'call') return labOut(x);
  $('#out').innerHTML = `<p>${lab.how === 'python' ? 'This sends images, waits for each decision and goes on.' : 'Ask about one image, or for everything that was decided since you last asked.'} Nothing has to reach your software from outside.</p>
    <div class="copy"><pre id="ask" tabindex="0" aria-label="Example"></pre>${copies('ask')}</div><p class="small"><a href="docs/#receiving-decisions/ask-instead" target="_blank" title="Opens in a new tab">What an answer holds</a></p>`;
}
const FIREWALL = { darwin: 'If this computer asks whether to accept incoming connections, click Allow.', win32: 'If Windows asks whether to allow it, tick private networks and click Allow.' };
function wayIn(x) {
  const at = where(x), o = x.outside, el = $('#way-in');
  const off = `<button type="button" class="btn quiet" data-way="keep-out">Turn off</button>`;
  if (at === 'here') el.innerHTML = o ? `<p class="small">Other computers can still send images${o.by_command ? '' : ' with the key'}. ${o.by_command ? '' : off}</p>` : '';
  else if (!o && x.boxed) el.innerHTML = `<p>The tool runs in a container here. Put a password in <code>${esc(x.boxed)}</code> in its settings, and start it again. Other computers then get in with that password. <a href="docs/#on-a-lab-computer" target="_blank" title="Opens in a new tab">How</a></p>`;
  else if (!o) el.innerHTML = `<p>${at === 'network' ? 'It needs a key to get in, which you get now. It can only send images and hear decisions. This page and your images stay on this computer.'
    : 'First get a key here. Then Tailscale or a web server on this computer lets the calls in, encrypted.'}</p>
    <button type="button" class="btn main big" data-way="let-in">Let other computers send images</button>${at === 'network' && FIREWALL[x.system] ? `<p class="small subtle">${FIREWALL[x.system]}</p>` : ''}`;
  else {
    const key = o.by_command ? '<p>The command that started the tool let other computers in. The key is the password you gave it.</p>'
      : lab.key ? `<p><b class="strong">Your key.</b> Copy it now, as it is shown only once. It is in the examples below too.</p><div class="copy"><code id="key">${esc(lab.key)}</code>${copies('key')}</div>` : `<p>Other computers get in with the key that starts with <b class="strong">${esc(o.start)}</b>.</p>`;
    el.innerHTML = `${key}${o.by_command ? '' : `<div class="pair"><button type="button" class="btn" data-way="new-key">New key</button>${off}</div>`}
      ${at === 'else' ? `<div class="path"><p><b class="strong">Let the calls in.</b> Run one of these on this computer.</p>
        <p class="small"><a href="https://tailscale.com/docs/reference/tailscale-cli/serve" target="_blank" rel="noopener">Tailscale</a> joins your computers in a private network. This prints the address to use.</p><div class="copy"><code id="ts">tailscale serve --bg ${o.port}</code>${copies('ts')}</div>
        <p class="small"><a href="https://caddyserver.com/docs/quick-starts/reverse-proxy" target="_blank" rel="noopener">Caddy</a> is a web server with HTTPS. Use a name that leads to this computer.</p><div class="copy"><code id="cd">caddy reverse-proxy --from masks.your-lab.example --to 127.0.0.1:${o.port}</code>${copies('cd')}</div></div>
        ${o.by_command ? '' : `<form class="path" id="outer"><label for="outer-to">Address others use</label><div><input class="field" id="outer-to" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="https://masks.your-lab.example" value="${esc(o.address || '')}"><button class="btn big${o.address ? '' : ' main'}">Save</button></div></form>`}` : ''}
      <div class="path"><p><b class="strong">Try it at the other computer.</b> It must answer: It works.</p><div class="copy"><code id="try"></code>${copies('try')}</div>
      ${at === 'network' && x.boxed ? '<p class="small">Put the name or number of the computer that runs the container in place of lab-computer.</p>' : at === 'network' ? `<p class="small">No answer, or the number has changed? Use this computer's name: <code id="by-name"></code></p>` : ''}</div>
      <ul class="went" id="knocks" aria-live="polite"></ul>
      ${at === 'network' ? '<p class="small subtle">These calls are not encrypted, so others in your network could read them, and the key. "Somewhere else" shows how to avoid that.</p>' : ''}`;
  }
  el.insertAdjacentHTML('beforeend', '<div id="way-oops"></div>');
  const oops = (text) => { if ($('#way-oops')) $('#way-oops').innerHTML = text ? oopsLine(text) : ''; };
  const act = async (what, body) => { const r = await ask(what, body); if (r.error) return oops(r.error); if (what !== 'outer') lab.key = r.key || ''; const y = await ask('lab'); if (!y.error && $('#ends')) { lab.says = y; labOn(y); labLive(y); } };
  document.querySelectorAll('[data-way]').forEach((b) => (b.onclick = () => { b.disabled = true; act(b.dataset.way, { where: at }).then(() => { b.disabled = false; }); }));
  if ($('#outer')) $('#outer').onsubmit = (e) => { e.preventDefault(); act('outer', { address: $('#outer-to').value }); };
}
// What other computers did, in words. Times are the first or the last, whichever says more
const KNOCK = { image: (k) => (k.times > 1 ? `${plural(k.times, 'image')} from ${esc(k.from)}, the last at ${clock(k.last)}` : `First image from ${esc(k.from)}, ${clock(k.first)}`),
  asked: (k) => `${esc(k.from)} got in and asked, ${clock(k.last)}`, refused: (k) => `${esc(k.from)} was refused, ${clock(k.last)}: ${esc(k.why)}` };
const knock = (k) => `<li>${icon(k.what === 'image' || k.what === 'asked' ? 'accept' : 'alert')}<span>${(KNOCK[k.what] || ((y) => `${esc(y.from)} ${esc(y.why)}, ${clock(y.last)}`))(k)}</span></li>`;
function labLive(x) {
  const put = (id, html) => { const el = $(id); if (el && el.dataset.was !== html) el.innerHTML = el.dataset.was = html; };
  const all = x.examples[where(x)] || x.examples.here, fill = (t) => esc(lab.key ? t.replaceAll('YOUR-KEY', lab.key) : t), o = x.outside;
  put('#send', fill(all.send[lab.how])); put('#ask', fill(all.ask[lab.how])); put('#try', fill(all.try));
  if (o) {
    put('#by-name', esc(`${o.name}/cases`));
    put('#knocks', o.shut ? `<li>${icon('alert')}<span>Other computers cannot get in now. ${esc(o.shut)} The tool keeps trying.</span></li>` : o.knocks.map(knock).join('') || `<li class="subtle">No other computer has called yet. You see it here when one does. ${FIREWALL[x.system] || ''}</li>`);
  }
  put('#in-now', `${x.arrived ? `Last image: ${esc(x.arrived.case)}, ${clock(x.arrived.time)}` : 'No image has come in yet'}${x.judging ? '' : '. Images are kept, but not judged now'}`);
  const waits = x.waiting ? `${plural(x.waiting, 'message')} ${x.waiting === 1 ? 'waits' : 'wait'}` : '';
  put('#out-now', getting(x) === 'ask' ? '' : x.to ? `${x.sent ? `Last message: ${esc(x.sent.case)}, ${clock(x.sent.time)}` : 'No message has arrived yet'}` : 'No address yet');
  put('#out-state', !x.to ? (waits ? `${waits}, and ${x.waiting === 1 ? 'goes' : 'go'} out when you save an address.` : '') : x.trouble ? `${icon('alert')}<span>It ${esc(x.trouble)}. ${waits ? `${waits}. ` : ''}${x.stopped ? 'The tool has stopped sending. A test message that arrives starts it again.' : 'The tool keeps trying.'}</span>` : waits ? `<span>${waits} to be sent.</span>` : 'Nothing waits to be sent.');
  put('#log', x.log.map((y) => `<li><span class="num">${clock(y.time)}</span><span>${y.way === 'in' ? `${esc(y.case)} arrived` : `${esc(y.case)}: ${y.outcome === 'review' ? 'message sent, needs a person' : `decision sent, ${SENT[y.outcome]}`}`}</span></li>`).join('') || '<li class="subtle">Nothing yet.</li>');
  if (x.sent && !$('#lab-save')) $('#lab-test')?.classList.remove('main');
  const way = (y) => JSON.stringify([y.folder, y.object, y.to, y.given, y.outside && [y.outside.start, y.outside.address, y.outside.where]]);
  if (lab.says && way(lab.says) !== way(x) && !lab.changing) { if (lab.says.outside?.start !== x.outside?.start) lab.key = ''; lab.says = x; labOn(x); labLive(x); }  // changed in another window
}
function labOut(x) {
  const asks = !x.given && (!x.to || lab.changing), first = !x.sent && !lab.tested;  // one blue button: save, then try it, then nothing is left to do
  $('#out').innerHTML = `${asks ? `<form class="path" id="lab-save"><label for="lab-to">${x.to ? `New address, in place of ${esc(x.to)}/…` : "Your lab's address"}</label>
      <input class="field" id="lab-to" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="https://lab.example/decisions">
      <p class="small subtle">${x.to ? 'The new address gets what still waits and all that follows, not what the old one already has.' : 'The tool calls it each time something is decided.'}</p>
      <div class="pair"><button class="btn main big">Save</button>${x.to ? '<button type="button" class="btn quiet big" id="lab-keep">Cancel</button><button type="button" class="btn quiet big" id="lab-clear">Stop sending</button>' : ''}</div></form>`
    : `<p>Decisions go to <b class="strong">${esc(x.to)}/…</b>${x.given ? ' This was set by the command that started the tool, after <code>--notify</code>. Change it there.' : ''}</p>
      ${lab.secret ? `<div class="path"><p><b class="strong">Signing secret.</b> Your software uses it to check that a message is really from this tool. Copy it now, as it is shown only once.${lab.renewed ? ' The old one works for one more day.' : ''}</p><div class="copy"><code id="secret">${esc(lab.secret)}</code>${copies('secret')}</div></div>` : ''}
      <div class="pair"><button type="button" class="btn big${first ? ' main' : ''}" id="lab-test">Send a test message</button>${x.given ? '' : '<button type="button" class="btn quiet big" id="lab-change">Change address</button>'}${x.secret === 'given' || lab.secret ? '' : `<button type="button" class="btn quiet big" id="lab-sign">${x.secret === 'new' ? 'Show the signing secret' : 'New signing secret'}</button>`}</div>`}
    <div id="lab-said" role="status"></div><p class="small" id="out-state"></p>
    <p class="small"><a href="docs/#receiving-decisions" target="_blank" title="Opens in a new tab">What a message holds</a></p>`;
  const said = (html) => { if ($('#lab-said')) $('#lab-said').innerHTML = html; }, again = async (changing) => { lab.changing = changing; const y = await ask('lab'); if (!y.error && $('#out')) { labOut(y); labLive(y); lab.says = y; } return y; };
  const sign = async (fresh) => { const r = await ask('secret', { new: fresh }); if (r.error) return said(oopsLine(r.error)); Object.assign(lab, { secret: r.secret, renewed: fresh }); await again(false); };
  const save = async (address) => { const r = await ask('address', { address }); if (r.error) return said(oopsLine(r.error)); Object.assign(lab, { tested: null, secret: '' }); if ((await again(false)).secret === 'new') await sign(false); };
  if (asks) $('#lab-save').onsubmit = (e) => { e.preventDefault(); const to = $('#lab-to').value.trim(); to ? save(to) : said(oopsLine('Type the address first.')); };
  if ($('#lab-keep')) $('#lab-keep').onclick = () => again(false);
  if ($('#lab-clear')) $('#lab-clear').onclick = () => save('');
  if ($('#lab-change')) $('#lab-change').onclick = async () => { await again(true); $('#lab-to')?.focus(); };
  if ($('#lab-sign')) $('#lab-sign').onclick = (e) => { e.currentTarget.disabled = true; sign(x.secret !== 'new'); };
  if ($('#lab-test')) $('#lab-test').onclick = async (e) => {
    const b = e.currentTarget; b.disabled = true; b.textContent = 'Waiting for an answer'; said('');
    const r = await ask('test', {}); if (!b.isConnected) return;
    b.disabled = false; b.textContent = 'Send a test message';
    if (r.error) return said(oopsLine(r.error));
    const took = `${r.seconds < .1 ? 'less than 0.1 seconds' : plural(r.seconds, 'second')}`;
    if (!r.trouble) { lab.tested = true; b.classList.remove('main'); return said(`<p class="warn">${icon('accept')}<span>It arrived. ${esc(r.to)} answered with status ${r.status}, in ${took}.</span></p>`); }
    said(oopsLine(r.status ? `It was not taken. ${r.to} answered with status ${r.status}, in ${took}. ${statusMeans(r.status)}` : `It did not arrive. ${r.to} ${r.trouble}.`));
  };
}
const statusMeans = (s) => (s < 400 ? 'It points to another address, and the tool does not follow that. Use the final address.' : s === 401 || s === 403 ? 'The signing secret there may be wrong, or the password in the address.' : s === 404 ? 'The part after the name may be wrong.' : s === 410 ? 'It wants no more messages from this tool.'
  : s === 405 ? 'It does not take POST calls there.' : s >= 500 ? 'The lab\'s software had an error of its own.' : 'The tool needs a status from 200 to 299.');
