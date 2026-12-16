// The page "Connect your lab", #/connect: images in, decisions out, and what went through. It uses $, esc, icon, ask and others from app.js.
// The tool never sends the lab's whole address here, only its start, as the rest may hold a password. The signing secret comes once, when
// somebody asks for it, and is gone when they leave.
const lab = { timer: 0, says: null, how: 'curl', changing: false, tested: null, secret: '', renewed: false };

async function connect() {
  if (SAMPLE) return location.replace(DEMO ? '#/start' : '/#/connect');  // the sample has nothing to connect. In the demo, the first page says what to do instead
  Object.assign(lab, { says: null, changing: false, tested: null, secret: '' });
  $('#app').innerHTML = `${notice()}
  <header class="top"><a class="btn quiet" href="#/">${icon('back')}${RUN ? 'All images' : 'Back'}</a><span class="grow"></span>${docsLink('#sending-images')}</header>
  <main class="connect"><div><h1>Connect your lab</h1><p class="lead">Your lab's software sends each image here by itself, and gets the decision back at a web address of its own.</p></div><div id="ends"></div></main>`;
  await labNews();
}
async function labNews() {
  clearTimeout(lab.timer);
  const main = $('.connect'), x = await ask('lab');
  if (!main || !main.isConnected) return;  // they have left the page
  lab.timer = setTimeout(labNews, 2000);
  if (x.error) { if (!down) $('#ends').innerHTML = oopsLine(x.error); lab.says = null; return; }
  if (lab.says?.on !== x.on) x.on ? labOn(x) : labOff(x);
  if (x.on) labLive(x);
  lab.says = x;
}
const oopsLine = (text) => `<p class="warn" role="alert">${icon('alert')}<span>${esc(text)}</span></p>`;
const clock = (t) => { const d = new Date(t), old = d.toDateString() !== new Date().toDateString(); return `${old ? `${d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })}, ` : ''}${d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })}`; };
const copies = (id) => (navigator.clipboard ? `<button class="btn" data-copy="${id}">Copy</button>` : '');
const SENT = { accept: 'accepted', reject: 'sent back', review: 'needs a person' };

/* Not connected yet: which folder, and what is in the images */
function labOff(x) {
  $('#ends').innerHTML = `<form class="card" id="turn-on"><h2>Turn it on</h2>
    <p>Choose the folder where the images are kept. It can be a new one. This window then works for that folder only, until you stop the tool.</p>
    <div class="path"><label for="lab-folder">Folder</label><div><input class="field" id="lab-folder" autocomplete="off" spellcheck="false" value="${esc(x.folder)}"><button type="button" class="btn big" id="lab-choose">Choose</button></div></div>
    <div><h3 id="lab-kind">What is in the images?</h3><div class="choice" role="radiogroup" aria-labelledby="lab-kind">${Object.entries(OBJECT).map(([k, n]) => `<button type="button" role="radio" data-kind="${k}" aria-checked="${k === x.object}">${n}</button>`).join('')}</div></div>
    <div id="lab-oops"></div><button class="btn main big">Connect${icon('next')}</button></form>`;
  const oops = (text) => { $('#lab-oops').innerHTML = text ? oopsLine(text) : ''; };
  document.querySelectorAll('[data-kind]').forEach((b) => (b.onclick = () => document.querySelectorAll('[data-kind]').forEach((y) => y.setAttribute('aria-checked', y === b))));
  $('#lab-choose').onclick = async (e) => {
    const b = e.currentTarget; b.disabled = true; oops(''); const r = await ask('choose', {}); if (!b.isConnected) return;
    b.disabled = false; if (r.folder) $('#lab-folder').value = r.folder; else if (r.none) oops('This computer has no folder window for the tool to open. Paste where the folder is instead.');
  };
  $('#turn-on').onsubmit = async (e) => {
    e.preventDefault(); const b = $('.main', e.target), kind = $('[data-kind][aria-checked="true"]')?.dataset.kind;
    if (!$('#lab-folder').value.trim()) return oops('Choose a folder, or paste where it is.');
    if (!kind) return oops('Choose what is in the images.');
    b.disabled = true; oops('');
    const r = await ask('connect', { folder: $('#lab-folder').value, object: kind });
    if (r.error) { if (b.isConnected) { b.disabled = false; oops(r.error); } } else await poll();  // which draws this page again
  };
}

/* Connected. The parts that change have an id, and labLive fills them, so nothing moves while somebody types */
function labOn(x) {
  $('#ends').innerHTML = `
  <section class="card"><div class="card-head"><h2>Images in</h2><span class="small" id="in-now"></span></div>
    <p>Send each image and its masks to this address.</p>
    <div class="copy"><code id="send-to">${esc(x.send)}</code>${copies('send-to')}</div>
    <div class="choice" role="radiogroup" aria-label="Example for">${[['curl', 'Terminal'], ['python', 'Python']].map(([k, n]) => `<button role="radio" data-how="${k}" aria-checked="${k === lab.how}">${n}</button>`).join('')}</div>
    <div class="copy"><pre id="example" tabindex="0" aria-label="Example"></pre>${copies('example')}</div>
    <p class="small">Change the names to your own. Or save the files in ${esc(x.folder)}, and the tool finds them. <a href="docs/#sending-images" target="_blank" title="Opens in a new tab">More about sending</a></p>
    <p class="small">${x.outside ? `Other computers can send too, with the password, to port ${x.outside} of this one.` : `Only programs on this computer can send. To let others in, start the tool with <code>--listen</code>. <a href="docs/#sending-images/from-another-computer" target="_blank" title="Opens in a new tab">How</a>`}</p></section>
  <section class="card"><div class="card-head"><h2>Decisions out</h2><span class="small" id="out-now"></span></div><div id="out"></div></section>
  <section class="card"><h2>Activity</h2><ol class="went" id="log"></ol></section>
  <details class="where"><summary>How to start it like this next time${icon('down')}</summary><div class="copy"><code id="again">${esc(x.command)}</code>${copies('again')}</div></details>
  <p class="small"><a href="docs/#coding-agent" target="_blank" title="Opens in a new tab">Let a coding agent set this up</a></p>`;
  const example = () => { $('#example').textContent = x.examples[lab.how]; document.querySelectorAll('[data-how]').forEach((b) => b.setAttribute('aria-checked', b.dataset.how === lab.how)); };
  document.querySelectorAll('[data-how]').forEach((b) => (b.onclick = () => { lab.how = b.dataset.how; example(); }));
  $('#ends').onclick = async (e) => {
    const b = e.target.closest('[data-copy]'); if (!b) return;
    try { await navigator.clipboard.writeText($(`#${b.dataset.copy}`).textContent); b.textContent = 'Copied'; } catch { b.textContent = 'Not copied'; }
    setTimeout(() => { b.textContent = 'Copy'; }, 2000);
  };
  example(); labOut(x);
}
function labLive(x) {
  const put = (id, html) => { const el = $(id); if (el && el.dataset.was !== html) el.innerHTML = el.dataset.was = html; };
  put('#in-now', `${x.arrived ? `Last image: ${esc(x.arrived.case)}, ${clock(x.arrived.time)}` : 'No image has come in yet'}${x.judging ? '' : '. Images are kept, but not judged now'}`);
  const waits = x.waiting ? `${plural(x.waiting, 'message')} ${x.waiting === 1 ? 'waits' : 'wait'}` : '';
  put('#out-now', x.to ? `${x.sent ? `Last message: ${esc(x.sent.case)}, ${clock(x.sent.time)}` : 'No message has arrived yet'}` : 'No address yet');
  put('#out-state', !x.to ? (waits ? `${waits}, and ${x.waiting === 1 ? 'goes' : 'go'} out when you save an address.` : '') : x.trouble ? `${icon('alert')}<span>It ${esc(x.trouble)}. ${waits ? `${waits}. ` : ''}${x.stopped ? 'The tool has stopped sending. A test message that arrives starts it again.' : 'The tool keeps trying.'}</span>` : waits ? `<span>${waits} to be sent.</span>` : 'Nothing waits to be sent.');
  put('#log', x.log.map((y) => `<li><span class="num">${clock(y.time)}</span><span>${y.way === 'in' ? `${esc(y.case)} arrived` : `${esc(y.case)}: ${y.outcome === 'review' ? 'message sent, needs a person' : `decision sent, ${SENT[y.outcome]}`}`}</span></li>`).join('') || '<li class="subtle">Nothing yet.</li>');
  if (x.sent && !$('#lab-save')) $('#lab-test')?.classList.remove('main');
  if (lab.says && (lab.says.to !== x.to || lab.says.given !== x.given) && !lab.changing) labOut(x);  // set in another window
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
