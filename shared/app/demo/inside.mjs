// Runs the tool's own Python (inside.py) in a worker, so that a visitor's folder is judged on their own computer. Nothing leaves this page.
import { loadPyodide } from './inside/pyodide.mjs';
const here = (f) => new URL(`./inside/${f}`, import.meta.url);
let py, tool, quiet = 0, busy = false;

// The files, with a count of what has come so far. They are read from the browser's store after that
async function get(sizes) {
  const all = Object.values(sizes).reduce((a, b) => a + b, 0); let got = 0;
  return Object.fromEntries(await Promise.all(Object.keys(sizes).map(async (f) => {
    const r = await fetch(here(f), { cache: 'no-cache' }); if (!r.ok) throw Error(`${f} did not come`);
    const parts = []; for (const from = r.body.getReader(); ;) { const { done, value } = await from.read(); if (done) break; parts.push(value); got += value.length; postMessage({ got, all }); }
    return [f, new Blob(parts, { type: r.headers.get('Content-Type') || '' })];
  })));
}
const ready = (async () => {
  const sizes = await (await fetch(here('sizes.json'), { cache: 'no-cache' })).json(), files = await get(sizes), bytes = (f) => files[f].arrayBuffer();
  py = await loadPyodide({ indexURL: here('').href, stdout() {}, stderr: (s) => console.warn(s) });
  py.unpackArchive(await bytes('packages.zip'), 'zip', { extractDir: py.runPython('import site; site.getsitepackages()[0]') });
  py.unpackArchive(await bytes('tool.zip'), 'zip', { extractDir: '/tool' });
  py.runPython('import sys; sys.path.insert(0, "/tool")');
  py.FS.mkdirTree('/in'); tool = py.pyimport('inside');
  postMessage({ ready: true });
})();
ready.catch((e) => postMessage({ broken: String(e) }));

function open({ name, files }) {  // files: [path inside the folder, File]. They stay where they are and are read when they are needed
  const at = `/in/${name}`;
  py.FS.mkdirTree(at); try { py.FS.unmount(at); } catch { /* not opened before */ }
  py.FS.mount(py.FS.filesystems.WORKERFS, { blobs: files.map(([path, data]) => ({ name: path, data })) }, at);
  tool.opened(name);
  return { folder: at };
}
function call({ method, path, body }) {
  const r = tool.ask(method, path, body || ''), [status, type, out] = r.toJs(); r.destroy();
  return { status, type, out };
}
// One image after the other, with room for the page in between. While somebody answers, the judge waits a moment
async function work() {
  if (busy) return; busy = true;
  try {
    while (tool.step()) {
      do { await new Promise((ok) => setTimeout(ok, Math.max(0, Math.min(200, quiet - Date.now())))); } while (Date.now() < quiet);
    }
  } catch (e) { postMessage({ broken: String(e) }); }
  busy = false;
}
onmessage = async ({ data: { id, ...what } }) => {
  await ready;
  try {
    const r = what.files ? open(what) : call(what);
    postMessage({ id, r }, r.out ? [r.out.buffer] : []);
  } catch (e) { postMessage({ id, broken: String(e) }); }
  if (/^\/api\/say|masks\.gz/.test(what.path)) quiet = Date.now() + 1200;
  work();
};
