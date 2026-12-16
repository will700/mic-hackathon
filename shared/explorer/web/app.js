// Hash router: #/<view>/<rest...>. Each view is views/<view>.js exporting
//   async function mount(root, params) -> { route?(params), unmount?() } | undefined
// The view is mounted once; later hash changes inside the same view call route(params).
const VIEWS = { learn: 'Learn', task: 'Task', samples: 'Samples', fibsem: 'Lamella', cryoet: 'Vesicles', placenta: 'Placenta', techniques: 'Techniques', results: 'Results', explain: 'Explain' };

const HOME = Object.keys(VIEWS)[0]; // the first tab is where a new reader lands

const nav = document.getElementById('nav');
const root = document.getElementById('view');
for (const [id, label] of Object.entries(VIEWS)) {
  const a = document.createElement('a');
  a.href = `#/${id}`; a.textContent = label; a.dataset.view = id;
  nav.append(a);
}

let current = { name: null, handle: null };

async function go() {
  const [name = HOME, ...params] = location.hash.replace(/^#\/?/, '').split('/').filter(Boolean).map(decodeURIComponent);
  const view = VIEWS[name] ? name : HOME;
  for (const a of nav.children) a.toggleAttribute('aria-current', false), a.dataset.view === view && a.setAttribute('aria-current', 'page');
  nav.querySelector('[aria-current]')?.scrollIntoView({ block: 'nearest', inline: 'center' }); // phone: the tab bar scrolls sideways
  if (current.name === view) { current.handle?.route?.(params); return; }
  current.handle?.unmount?.();
  root.replaceChildren();
  current = { name: view, handle: null };
  try {
    const mod = await import(`./views/${view}.js`);
    if (current.name !== view) return; // navigated away while loading
    current.handle = (await mod.mount(root, params)) || null;
  } catch (err) {
    console.error(err);
    root.innerHTML = `<div class="empty"><h2>This view failed to load</h2><p>${String(err.message || err)}</p></div>`;
  }
}

addEventListener('hashchange', go);
go();
