// The first page, #/start: what the tool is, and the three ways in. And #/open, where a person opens a folder of their own, one step at a time.
// It uses $, esc, icon, ask and others from app.js. The demo (shared/app/demo) shows WHAT and HOW_GOOD on its own first page.
const ONE_LINE = 'Accepts the good masks, sends back the bad ones and asks you about the rest.';
const WHAT = `<div class="hero"><div><h1>Segmentation check</h1><p>${ONE_LINE}</p><p>No right answer needed.</p></div>
    <figure><div><img src="start-image.webp" width="520" height="390" alt="A microscope image of a thin slab. There is a small dark hole in it."><span>Image</span></div>
      <div><img src="start-mask.webp" width="520" height="390" alt="The same image with the mask on it. The slab is green, also over the hole. The hole is marked red."><span>Mask of a model</span><em>Likely wrong</em></div></figure></div>`;
// The numbers are those of docs/what-it-cannot-do.md, and a check compares them
const HOW_GOOD = `<p class="good">Tested on 132 lamella images: about 4 in 100 of the masks it accepted were bad. Worse with other models. <a href="docs/#what-it-cannot-do/how-good-it-is" target="_blank" title="Opens in a new tab">How good it is</a></p>`;
const SIGN = { play: '<path d="M7 5L18 12L7 19Z"/>', folder: '<path d="M3 7C3 5.9 3.9 5 5 5H9L11.5 7.5H19C20.1 7.5 21 8.4 21 9.5V17C21 18.1 20.1 19 19 19H5C3.9 19 3 18.1 3 17Z"/>', link: '<path d="M8 8L4 12L8 16M16 8L20 12L16 16M13.5 6L10.5 18"/>' };
const way = (sign, title, line, rest) => `<${/href/.test(rest) ? 'a' : 'button'} class="way ${/data-blue/.test(rest) ? 'main' : ''}" ${rest}><svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${SIGN[sign]}</svg><b>${title}</b><span>${line}</span></${/href/.test(rest) ? 'a' : 'button'}>`;
const folderName = (path) => path.split(/[\\/]/).filter(Boolean).at(-1) || path;

function start() {
  if (DEMO) return DEMO.start();
  const need = RUN ? inRoute('review').length : 0;
  $('#app').innerHTML = `${notice()}
  <header class="top"><span class="grow"></span><div class="acts">${docsLink()}</div></header>
  <main class="welcome">
    ${WHAT}
    ${RUN ? `<div class="go-on"><div><b>${esc(folderName(RUN.folder))}</b><span>${running() ? `${RUN.done} of ${plural(RUN.total, 'image')} judged` : need ? `${plural(need, 'image')} need${need === 1 ? 's' : ''} you` : 'Nothing needs you'}</span></div><a class="btn main big" href="#/">Go on${icon('next')}</a></div>` : ''}
    <nav class="ways" aria-label="Start">${way('play', 'Try it on sample images', 'With a short tour', `id="try" ${RUN ? '' : 'data-blue'}`)}
      ${way('folder', 'Open your own folder', 'Your images stay on this computer', 'href="#/open"')}
      ${way('link', 'Connect your lab', 'New images come in by themselves', 'href="#/connect"')}</nav>
    <p class="warn" role="alert" id="oops" hidden></p>
    <footer>${HOW_GOOD}<p>Picture: <a href="https://doi.org/10.5281/zenodo.24786597" target="_blank" rel="noopener">Berger and Darrow</a>, <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>, red added</p></footer>
  </main>`;
  $('#try').onclick = async (e) => { const b = e.currentTarget; b.disabled = true; const x = await trySample(true); if (x && b.isConnected) { b.disabled = false; $('#oops').hidden = false; $('#oops').innerHTML = `${icon('alert')}<span>${esc(x)}</span>`; } };
}

/* Opening a folder: first which one, then what is in it. Each is a page of its own, so nothing appears below what can be seen */
let asked = '';  // maskcheck FOLDER: the folder that came with the command. Only what is in the images is still to say
const used = () => { try { return [...new Set([...JSON.parse(localStorage.getItem('folders') || '[]'), localStorage.getItem('folder')].filter(Boolean))].slice(0, 3); } catch { return []; } };
const remember = (folder) => { try { localStorage.setItem('folders', JSON.stringify([folder, ...used().filter((x) => x !== folder)].slice(0, 3))); } catch { /* then it is not in the list next time */ } };
const warn = (text) => { const el = $('#oops'); if (!el) return; el.hidden = !text; el.innerHTML = text ? `${icon('alert')}<span>${esc(text)}</span>` : ''; };
const frameOf = (inside) => { $('#app').innerHTML = `${notice()}
  <header class="top">${brand()}<span class="grow"></span><div class="acts">${docsLink('#your-folder')}</div></header><main class="opening">${inside}</main>`; };

function opening(typed = '', oops = '') {  // which folder
  if (DEMO) return location.replace('#/start');
  if (asked) { const f = asked; asked = ''; document.documentElement.dataset.pointer = ''; return look(f); }
  const last = used();
  frameOf(`<h1>Open your own folder</h1>
    <div class="halves"><div>
      <button class="btn main big large" id="choose">Choose a folder${icon('next')}</button>
      ${last.length ? `<h2>Used before</h2><div class="folders">${last.map((f) => `<button data-used="${esc(f)}"><b>${esc(folderName(f))}</b><span><bdi>${esc(f)}</bdi></span>${icon('next', 18)}</button>`).join('')}</div>` : ''}
      <h2><label for="folder">Or type where it is</label></h2>
      <form class="typing"><input class="field" id="folder" autocomplete="off" spellcheck="false" placeholder="/" value="${esc(typed)}"><button class="btn big" id="look">Open</button></form>
      <p class="warn" role="alert" id="oops" hidden></p>
      <div class="folders" id="there" hidden></div></div>
    <aside><h2>What it needs</h2><pre>my-folder
  images       <span>a.tif  b.tif</span>
  masks
    model_1    <span>a.tif  b.tif</span>
    model_2    <span>a.tif  b.tif</span></pre>
      <p>One folder for each model. A mask has the name of its image.</p><p><a href="docs/#your-folder" target="_blank" title="Opens in a new tab">More about the folder</a></p></aside></div>`);
  warn(oops);
  const field = $('#folder'); let at = 0;
  async function there() {  // the folders that begin with what was typed. Names only, from this computer
    const mine = ++at, r = await ask('folders', { folder: field.value }), el = $('#there');
    if (mine !== at || !el) return;
    const names = r.names || [], join = (n) => `${r.at}${/[\\/]$/.test(r.at) ? '' : r.sep}${n}`;
    el.hidden = !names.length;
    const fits = ['images', 'masks'].every((n) => names.includes(n)); $('#look').classList.toggle('main', fits); $('#choose').classList.toggle('main', !fits);  // this is one: blue is the next step
    el.innerHTML = names.slice(0, 8).map((n) => `<button type="button" data-into="${esc(join(n))}${esc(r.sep)}"><b>${esc(n)}</b>${icon('next', 18)}</button>`).join('') + (names.length > 8 ? `<p>${names.length - 8}${r.more ? ' or more' : ''} others. Type the first letters.</p>` : '');
    el.querySelectorAll('[data-into]').forEach((b) => (b.onclick = () => { field.value = b.dataset.into; field.focus(); there(); }));
  }
  field.oninput = () => { warn(''); there(); };
  field.onfocus = there;
  field.onkeydown = (e) => { if (e.key === 'ArrowDown' && $('#there button')) { e.preventDefault(); $('#there button').focus(); } };
  $('#there').onkeydown = (e) => { const all = [...$('#there').querySelectorAll('button')], i = all.indexOf(document.activeElement); if (e.key === 'ArrowDown') { e.preventDefault(); all[i + 1]?.focus(); } else if (e.key === 'ArrowUp') { e.preventDefault(); (all[i - 1] || field).focus(); } };
  $('.typing').onsubmit = (e) => { e.preventDefault(); look(field.value); };
  document.querySelectorAll('[data-used]').forEach((b) => (b.onclick = () => look(b.dataset.used)));
  $('#choose').onclick = async (e) => {
    const b = e.currentTarget, was = b.innerHTML; b.disabled = true; b.textContent = 'Waiting for the folder window'; warn('');
    const r = await ask('choose', {});
    if (!b.isConnected) return;
    b.disabled = false; b.innerHTML = was;
    if (r.folder) look(r.folder); else if (r.none) { warn('This computer has no folder window for the tool to open. Type where the folder is.'); field.focus(); } else if (r.error) warn(r.error);
  };
}

async function look(folder) {  // what is in it
  if (!folder.trim()) return warn('Choose a folder, or type where it is.');
  const f = await ask('look', { folder });
  if (!/^#\/(open|start)/.test(location.hash) && RUN) return;  // they went on
  if (f.error) return $('#folder') ? warn(f.error) : opening(folder, f.error);
  const last = f.sources.length - 1, from = f.sources.length > f.most ? '' : f.sources.length > 4 ? `${f.sources.length} models` : f.sources.map((s, i) => `${i ? (i === last ? ' and ' : ', ') : ''}${s}`).join('');
  const inside = ['/', '\\'].some((s) => f.results.startsWith(f.folder + s));
  frameOf(`<h1 tabindex="-1">${plural(f.images, 'image')} in ${esc(folderName(f.folder))}</h1>
    <p class="where-is">${esc(f.folder)}</p>
    <p>${!f.sources.length ? 'No masks.' : from ? `Masks from ${esc(from)}.` : `Up to ${plural(f.most, 'mask')} each.`}${f.bare ? ` ${plural(f.bare, 'image')} without a mask: the tool will ask you about ${f.bare === 1 ? 'it' : 'them'}.` : ''}${f.notes.map((n) => ` ${esc(n)}`).join('')}</p>
    <div id="kind"></div>
    <details class="where" id="place"><summary>Results are saved in ${inside ? `a folder called ${esc(folderName(f.results))} inside it` : esc(f.results)}${icon('down')}</summary><label class="small" for="results">Save them here</label><input class="field" id="results" autocomplete="off" spellcheck="false" value="${esc(f.results)}"></details>
    ${RUN && RUN.status === 'running' && RUN.mine ? `<p class="warn">${icon('alert')}<span>The images that are being judged now will wait. Open their folder again to carry on.</span></p>` : ''}
    <p class="warn" role="alert" id="oops" hidden></p>
    <div class="end"><button class="btn big large" id="begin" disabled></button><button class="btn quiet big" id="another">Another folder</button></div>`);
  const b = $('#begin'), label = `Judge ${plural(f.images, 'image')}${icon('next')}`; let what = null;
  b.innerHTML = label;
  kindAsk($('#kind'), { ...f, read: () => ask('numbers', { folder: f.folder }), say: (x, reading) => {  // reading: some seconds, if the masks are large
    what = x; b.disabled = !x; b.classList.toggle('main', !!x); b.innerHTML = reading ? '<i class="spin" aria-hidden="true"></i>Reading the first masks' : label;
  } });
  $('.opening h1').focus({ preventScroll: true });
  $('#another').onclick = () => opening();
  b.onclick = async () => {
    b.disabled = true; b.innerHTML = '<i class="spin" aria-hidden="true"></i>Reading the files'; warn('');  // half a minute for 10 GB
    const x = await ask('open', { folder: f.folder, ...what, results: $('#results').value });
    if (x.error) {
      b.disabled = false; b.innerHTML = label; warn(x.error); $('#oops').scrollIntoView({ block: 'nearest' });
      if (/another place/.test(x.error)) { $('#place').open = true; $('#results').focus(); }
      return;
    }
    remember(f.folder); tab = 'review'; note = null; sync.watched = true; location.hash = '#/'; await poll();
  };
}
