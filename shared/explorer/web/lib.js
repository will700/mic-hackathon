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
 *  Double click or double tap zooms in (and back out); pinch, or the wheel once zoomed in or with Ctrl/Cmd held,
 *  zooms; drag pans. onTap(event) fires for a press that did not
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
  view.reset = reset; // for a visible "Reset zoom" button
  const on = {
    wheel(e) {
      // Zoomed out, a plain wheel scrolls the page; hold Ctrl or Cmd, pinch on a trackpad, or double click to zoom in.
      if (view.k <= 1.01 && !e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      zoomAt(e.clientX, e.clientY, view.k * Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.002)));
      changed();
    },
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
      if (e.pointerType !== 'mouse' && now - lastTap < 300) on.dblclick(e); else onTap?.(e);
      lastTap = now;
    },
    pointercancel(e) { pts.delete(e.pointerId); },
    dblclick(e) { if (view.k > 1.01) reset(); else { zoomAt(e.clientX, e.clientY, 3); changed(); } },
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

// A few icons from Rune Icons (https://runeicons.com, Apache 2.0), outline style, copied in so the app needs no
// build step and works offline. icon('next') -> an <svg> element that takes the colour of the text around it.
const ICON = {
  prev: '<path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  next: '<path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  down: '<path d="M6 9L12 15L18 9" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  eye: '<path d="M2.06202 12.3481C1.97868 12.1236 1.97868 11.8766 2.06202 11.6521C2.87372 9.68397 4.25153 8.00116 6.02079 6.81701C7.79004 5.63287 9.87106 5.00073 12 5.00073C14.129 5.00073 16.21 5.63287 17.9792 6.81701C19.7485 8.00116 21.1263 9.68397 21.938 11.6521C22.0214 11.8766 22.0214 12.1236 21.938 12.3481C21.1263 14.3163 19.7485 15.9991 17.9792 17.1832C16.21 18.3674 14.129 18.9995 12 18.9995C9.87106 18.9995 7.79004 18.3674 6.02079 17.1832C4.25153 15.9991 2.87372 14.3163 2.06202 12.3481Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M12 15C13.6569 15 15 13.6569 15 12C15 10.3431 13.6569 9 12 9C10.3431 9 9 10.3431 9 12C9 13.6569 10.3431 15 12 15Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  eyeOff: '<path d="M10.733 5.07599C13.0624 4.7984 15.4186 5.29081 17.4419 6.47804C19.4652 7.66527 21.0442 9.48207 21.938 11.651C22.0214 11.8755 22.0214 12.1225 21.938 12.347C21.5705 13.238 21.0848 14.0755 20.494 14.837M14.084 14.158C13.5182 14.7045 12.7604 15.0069 11.9738 15C11.1872 14.9932 10.4348 14.6777 9.87856 14.1215C9.32233 13.5652 9.00683 12.8128 8.99999 12.0262C8.99316 11.2396 9.29554 10.4818 9.84201 9.91602M17.479 17.499C16.1525 18.2848 14.6725 18.776 13.1394 18.9394C11.6063 19.1028 10.056 18.9345 8.59365 18.4459C7.13133 17.9573 5.79121 17.1599 4.66423 16.1078C3.53725 15.0556 2.64977 13.7734 2.06202 12.348C1.97868 12.1235 1.97868 11.8765 2.06202 11.652C2.94865 9.50189 4.50869 7.69728 6.50802 6.50903M2 2L22 22" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  layers: '<g clip-path="url(#layouts-layers-2--clip0_1_3467)"><path d="M20 14.2849L21.5 15.1299C21.6539 15.2171 21.7819 15.3436 21.871 15.4965C21.96 15.6493 22.0069 15.823 22.0069 15.9999C22.0069 16.1768 21.96 16.3505 21.871 16.5034C21.7819 16.6562 21.6539 16.7827 21.5 16.8699L13 21.7399C12.696 21.9154 12.3511 22.0079 12 22.0079C11.6489 22.0079 11.304 21.9154 11 21.7399L2.49999 16.8699C2.34609 16.7827 2.21808 16.6562 2.12902 16.5034C2.03997 16.3505 1.99304 16.1768 1.99304 15.9999C1.99304 15.823 2.03997 15.6493 2.12902 15.4965C2.21808 15.3436 2.34609 15.2171 2.49999 15.1299L3.99999 14.2849M13 13.7399C12.696 13.9154 12.3511 14.0078 12 14.0078C11.6489 14.0078 11.304 13.9154 11 13.7399L2.49999 8.86989C2.34609 8.78267 2.21808 8.65619 2.12902 8.50335C2.03997 8.35051 1.99304 8.17679 1.99304 7.99989C1.99304 7.823 2.03997 7.64927 2.12902 7.49643C2.21808 7.34359 2.34609 7.21711 2.49999 7.12989L11 2.25989C11.304 2.08436 11.6489 1.99194 12 1.99194C12.3511 1.99194 12.696 2.08436 13 2.25989L21.5 7.12989C21.6539 7.21711 21.7819 7.34359 21.871 7.49643C21.96 7.64927 22.0069 7.823 22.0069 7.99989C22.0069 8.17679 21.96 8.35051 21.871 8.50335C21.7819 8.65619 21.6539 8.78267 21.5 8.86989L13 13.7399Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><defs><clipPath id="layouts-layers-2--clip0_1_3467"><rect width="24" height="24" fill="white"/></clipPath></defs>',
  cube: '<path d="M3.30005 7L12 12M12 12L20.7001 7M12 12L12 22M21 7.9999C20.9996 7.64918 20.9071 7.30471 20.7315 7.00106C20.556 6.69742 20.3037 6.44526 20 6.2699L13 2.2699C12.696 2.09437 12.3511 2.00195 12 2.00195C11.6489 2.00195 11.304 2.09437 11 2.2699L4 6.2699C3.69626 6.44526 3.44398 6.69742 3.26846 7.00106C3.09294 7.30471 3.00036 7.64918 3 7.9999V15.9999C3.00036 16.3506 3.09294 16.6951 3.26846 16.9987C3.44398 17.3024 3.69626 17.5545 4 17.7299L11 21.7299C11.304 21.9054 11.6489 21.9979 12 21.9979C12.3511 21.9979 12.696 21.9054 13 21.7299L20 17.7299C20.3037 17.5545 20.556 17.3024 20.7315 16.9987C20.9071 16.6951 20.9996 16.3506 21 15.9999V7.9999Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  grid: '<path d="M12 3V21M3 12H21M5 3H19C20.1046 3 21 3.89543 21 5V19C21 20.1046 20.1046 21 19 21H5C3.89543 21 3 20.1046 3 19V5C3 3.89543 3.89543 3 5 3Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  chart: '<path d="M3 3V19C3 19.5304 3.21071 20.0391 3.58579 20.4142C3.96086 20.7893 4.46957 21 5 21H21M19 9L14 14L10 10L7 13" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  reset: '<path d="M3 12C3 13.78 3.52784 15.5201 4.51677 17.0001C5.50571 18.4802 6.91131 19.6337 8.55585 20.3149C10.2004 20.9961 12.01 21.1743 13.7558 20.8271C15.5016 20.4798 17.1053 19.6226 18.364 18.364C19.6226 17.1053 20.4798 15.5016 20.8271 13.7558C21.1743 12.01 20.9961 10.2004 20.3149 8.55585C19.6337 6.91131 18.4802 5.50571 17.0001 4.51677C15.5201 3.52784 13.78 3 12 3C9.48395 3.00947 7.06897 3.99122 5.26 5.74L3 8M8 8H3V3" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  external: '<path d="M21 13V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H11M21 3L12 12M21 9V3H15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  check: '<path d="M20 6L9 17L4 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  x: '<path d="M18 6L6 18M6 6L18 18" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  info: '<path d="M12 16V12M12 8H12.01M22 12C22 17.5228 17.5228 22 12 22C6.47715 22 2 17.5228 2 12C2 6.47715 6.47715 2 12 2C17.5228 2 22 6.47715 22 12Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  play: '<path d="M5 4.99998C4.9999 4.64807 5.09265 4.30237 5.26888 3.99777C5.44512 3.69318 5.69861 3.44047 6.00375 3.26518C6.30889 3.08988 6.65488 2.99821 7.00679 2.9994C7.3587 3.0006 7.70406 3.09462 8.008 3.27198L20.005 10.27C20.3078 10.4457 20.5591 10.6977 20.7339 11.001C20.9088 11.3042 21.0009 11.6481 21.0012 11.9981C21.0015 12.3482 20.91 12.6922 20.7357 12.9957C20.5614 13.2993 20.3105 13.5518 20.008 13.728L8.008 20.728C7.70406 20.9053 7.3587 20.9994 7.00679 21.0006C6.65488 21.0018 6.30889 20.9101 6.00375 20.7348C5.69861 20.5595 5.44512 20.3068 5.26888 20.0022C5.09265 19.6976 4.9999 19.3519 5 19V4.99998Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  pause: '<path d="M18 3H15C14.4477 3 14 3.44772 14 4V20C14 20.5523 14.4477 21 15 21H18C18.5523 21 19 20.5523 19 20V4C19 3.44772 18.5523 3 18 3Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M9 3H6C5.44772 3 5 3.44772 5 4V20C5 20.5523 5.44772 21 6 21H9C9.55228 21 10 20.5523 10 20V4C10 3.44772 9.55228 3 9 3Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  filter: '<path d="M10 20C9.99992 20.1858 10.0516 20.368 10.1493 20.5261C10.247 20.6842 10.3868 20.8119 10.553 20.895L12.553 21.895C12.7055 21.9712 12.8749 22.0072 13.0452 21.9994C13.2156 21.9917 13.3811 21.9406 13.526 21.8509C13.671 21.7613 13.7907 21.636 13.8736 21.4871C13.9566 21.3381 14.0001 21.1705 14 21V14C14.0002 13.5044 14.1845 13.0265 14.517 12.659L21.74 4.67C21.8695 4.52656 21.9546 4.34868 21.9851 4.15788C22.0156 3.96708 21.9902 3.77153 21.9119 3.59487C21.8336 3.41822 21.7058 3.26802 21.544 3.16245C21.3822 3.05688 21.1932 3.00046 21 3H3.00001C2.80661 3.00007 2.61739 3.05622 2.45526 3.16164C2.29312 3.26706 2.16503 3.41723 2.08651 3.59396C2.00799 3.7707 1.98239 3.96641 2.01283 4.15739C2.04327 4.34837 2.12843 4.52643 2.25801 4.67L9.48301 12.659C9.81554 13.0265 9.99978 13.5044 10 14V20Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
  pointer: '<path d="M10 10V9C10 8.46957 10.2107 7.96086 10.5858 7.58579C10.9609 7.21071 11.4696 7 12 7C12.5304 7 13.0391 7.21071 13.4142 7.58579C13.7893 7.96086 14 8.46957 14 9V10C14 9.46957 14.2107 8.96086 14.5858 8.58579C14.9609 8.21071 15.4696 8 16 8C16.5304 8 17.0391 8.21071 17.4142 8.58579C17.7893 8.96086 18 9.46957 18 10V11C18 10.4696 18.2107 9.96086 18.5858 9.58579C18.9608 9.21071 19.4695 9 20 9C20.5304 9 21.0391 9.21071 21.4142 9.58579C21.7893 9.96086 22 10.4696 22 11L22 14C22 16.1217 21.1571 18.1566 19.6569 19.6569C18.1566 21.1571 16.1217 22 14 22H12C9.19998 22 7.49998 21.14 6.00998 19.66L2.40998 16.06C2.06592 15.6789 1.88157 15.1802 1.89511 14.6669C1.90864 14.1537 2.11903 13.6653 2.4827 13.303C2.84638 12.9406 3.33548 12.7319 3.84875 12.7202C4.36202 12.7085 4.86014 12.8946 5.23998 13.24L6.99998 15M10 9.5V4C10 3.46957 9.78929 2.96086 9.41421 2.58579C9.03914 2.21071 8.53043 2 8 2C7.46957 2 6.96086 2.21071 6.58579 2.58579C6.21071 2.96086 6 3.46957 6 4V14" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
};
export function icon(name, size = 18) {
  const t = document.createElement('template');
  t.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" aria-hidden="true" class="icon">${ICON[name]}</svg>`;
  return t.content.firstChild;
}
