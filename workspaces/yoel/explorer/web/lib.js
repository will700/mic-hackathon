// Shared helpers for the views. Keep this small; a view's own code lives in views/<name>.js.

/** h('div', {class:'x', onclick: f}, 'text', childNode) -> element */
export function h(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
    else if (k === 'style' && typeof v === 'object') Object.assign(node.style, v);
    else node.setAttribute(k, v === true ? '' : v);
  }
  for (const c of children.flat()) if (c != null && c !== false) node.append(c.nodeType ? c : String(c));
  return node;
}

/** JSON from the web cache; null when the file is not built yet. */
export async function data(path) {
  const r = await fetch(`data/${path}`);
  return r.ok ? r.json() : null;
}

/** Raw binary from the web cache as a typed array, e.g. raw('vesicles/x.u8', Uint8Array). */
export async function raw(path, Type = Uint8Array) {
  const r = await fetch(`data/${path}`);
  if (!r.ok) throw new Error(`missing data/${path}`);
  return new Type(await r.arrayBuffer());
}

/** Shown when a dataset's cache is missing. */
export function notBuilt(name, script) {
  return h('div', { class: 'empty' },
    h('h2', {}, `${name} is not prepared yet`),
    h('p', {}, `Run `, h('code', {}, `uv run prep/${script}`), ` in explorer/, then reload.`));
}

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

/** Shared zoom and pan for a line-up, mouse and touch.
 *  view = { k, x, y }: zoom factor (1 = whole image) and the top-left corner in image pixels. Pass the SAME object
 *  to every canvas of a line-up so they move together, and redraw them all in onChange.
 *  Wheel or pinch zooms, drag pans, double click or double tap resets. onTap(event) fires for a press that did not
 *  move. While zoomed out a one-finger drag scrolls the page as usual; once zoomed in it pans the image.
 *  Returns a function that removes the listeners. */
export function panZoom(el, view, { W, H, onChange = () => {}, onTap, maxK = 16 }) {
  const pts = new Map();
  let moved = 0, lastTap = 0;
  const els = (view._els ||= new Set());
  els.add(el);
  const changed = () => {
    view.k = clamp(view.k, 1, maxK);
    view.x = clamp(view.x, 0, W - W / view.k);
    view.y = clamp(view.y, 0, H - H / view.k);
    for (const e of els) e.style.touchAction = view.k > 1.01 ? 'none' : 'pan-x pan-y';
    onChange(view);
  };
  const zoomAt = (cx, cy, k) => {
    const r = el.getBoundingClientRect();
    k = clamp(k, 1, maxK);
    view.x += ((cx - r.left) / r.width) * W * (1 / view.k - 1 / k);
    view.y += ((cy - r.top) / r.height) * H * (1 / view.k - 1 / k);
    view.k = k;
  };
  const panBy = (dx, dy) => {
    const r = el.getBoundingClientRect();
    view.x -= (dx / r.width) * W / view.k;
    view.y -= (dy / r.height) * H / view.k;
  };
  const reset = () => { view.k = 1; view.x = view.y = 0; changed(); };
  const on = {
    wheel(e) { e.preventDefault(); zoomAt(e.clientX, e.clientY, view.k * Math.exp(-e.deltaY * 0.002)); changed(); },
    pointerdown(e) {
      if (!pts.size) moved = 0;
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (e.pointerType === 'mouse' || view.k > 1.01 || pts.size > 1) el.setPointerCapture(e.pointerId);
    },
    pointermove(e) {
      const p = pts.get(e.pointerId);
      if (!p) return;
      if (pts.size === 1) {
        const dx = e.clientX - p.x, dy = e.clientY - p.y;
        moved += Math.abs(dx) + Math.abs(dy);
        if (e.pointerType === 'mouse' || view.k > 1.01) { panBy(dx, dy); changed(); }
      } else if (pts.size === 2) {
        const o = [...pts.values()].find((q) => q !== p);
        const d0 = Math.hypot(p.x - o.x, p.y - o.y) || 1, d1 = Math.hypot(e.clientX - o.x, e.clientY - o.y) || 1;
        panBy((e.clientX - p.x) / 2, (e.clientY - p.y) / 2);
        zoomAt((e.clientX + o.x) / 2, (e.clientY + o.y) / 2, view.k * (d1 / d0));
        moved += 10;
        changed();
      }
      p.x = e.clientX; p.y = e.clientY;
    },
    pointerup(e) {
      if (!pts.delete(e.pointerId) || pts.size || moved >= 6) return;
      const now = performance.now();
      if (e.pointerType !== 'mouse' && now - lastTap < 300) reset(); else onTap?.(e);
      lastTap = now;
    },
    pointercancel(e) { pts.delete(e.pointerId); },
    dblclick: reset,
  };
  for (const [k, f] of Object.entries(on)) el.addEventListener(k, f, { passive: false });
  el.style.touchAction = 'pan-x pan-y';
  return () => { els.delete(el); for (const [k, f] of Object.entries(on)) el.removeEventListener(k, f); };
}

/** True at phone width. Views use it to load less (for example no 3D until asked for). */
export const isPhone = () => matchMedia('(max-width: 760px)').matches;

export const pct = (x, d = 0) => (x == null ? 'n/a' : `${(100 * x).toFixed(d)}%`);
export const fix = (x, d = 2) => (x == null ? 'n/a' : Number(x).toFixed(d));

// Colours for candidate segmentations (A, B, C ... or prediction 1..10). Blue is left out: it means the known answer.
export const CANDIDATE = ['#e8590c', '#12a150', '#c2255c', '#e6a700', '#7048e8', '#0c8599', '#a0522d', '#5c940d', '#d6336c', '#495057'];
export const TRUTH = '#2f6bff';
// Lamella classes, same colours as the organisers' own tool.
export const LAMELLA_CLASSES = [
  { id: 0, name: 'Background', color: null },
  { id: 1, name: 'Platinum layer (GIS)', color: '#f5a623' },
  { id: 2, name: 'Lamella', color: '#2e9e4f' },
  { id: 3, name: 'Cracks and holes', color: '#e5383b' },
  { id: 4, name: 'Vacuum', color: '#f2d21b' },
];
