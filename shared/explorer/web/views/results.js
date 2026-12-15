// Results tab: what the technique tests have taught us so far, per dataset, in one page.
// Numbers are copied from the notes in docs/notes/ (each section names its note); update both together.
import { h } from '../lib.js';

const CSS = `
.res > * { max-width: 78ch; }
.res > .wide { max-width: none; }
.res h2 { margin-top: 40px; }
.res h3 { margin-top: 22px; }
.res .small { font-size: 13px; }
.res ul.take { padding-left: 20px; margin: 8px 0 12px; }
.res ul.take li { margin-bottom: 6px; }
.res .toc { display: flex; flex-wrap: wrap; gap: 0 14px; padding-bottom: 8px; border-bottom: 1px solid var(--line); margin-bottom: 16px; }
.res .toc a { display: inline-flex; align-items: center; min-height: 32px; }
.res .bars.wide { margin: 10px 0 6px; max-width: 820px; }
.res .brow { display: grid; grid-template-columns: minmax(0, 15em) minmax(0, 1fr) 4.2em; gap: 10px; align-items: center; padding: 3px 0; }
.res .brow .lab { font-size: 14px; line-height: 1.3; }
.res .brow .lab .muted { font-size: 12px; }
.res .track { position: relative; height: 16px; }
.res .track .fill { position: absolute; top: 2px; bottom: 2px; background: var(--ink); border-radius: 2px; }
.res .track .fill.weak { background: var(--muted); opacity: .55; }
.res .track .zero { position: absolute; top: -3px; bottom: -3px; width: 1px; background: var(--muted); }
.res .track .ref { position: absolute; top: -4px; bottom: -4px; border-left: 1.5px dashed var(--bad); }
.res .brow .val { text-align: right; font-variant-numeric: tabular-nums; font-size: 14px; }
.res .key { font-size: 12px; color: var(--muted); display: flex; flex-wrap: wrap; gap: 2px 14px; margin-top: 4px; }
.res .key i { display: inline-block; width: 14px; height: 0; border-top: 1.5px dashed var(--bad); vertical-align: middle; margin-right: 5px; }
.res table { margin: 8px 0; }
.res td, .res th { font-size: 14px; }
.res .src { font-size: 13px; color: var(--muted); }
@media (max-width: 760px) {
  .res .brow { grid-template-columns: minmax(0, 1fr) 3.6em; gap: 2px 10px; padding: 6px 0; }
  .res .brow .lab { grid-column: 1 / -1; }
  .res .toc a { min-height: 44px; }
}
`;

/** Horizontal bars. rows: [label, value, note?, weak?]. opts: { min, max, ref, refLabel, fmt } */
function bars(rows, { min = 0, max = 100, ref = null, refLabel = '', fmt = (v) => `${v}%`, label = '' }) {
  const x = (v) => ((v - min) / (max - min)) * 100;
  const z = x(Math.max(min, 0));
  return h('div', { class: 'bars wide', role: 'img', 'aria-label': label || rows.map(([l, v]) => `${l} ${fmt(v)}`).join(', ') },
    rows.map(([lab, v, note, weak]) => {
      const b = x(v);
      const left = v >= 0 ? z : b, width = Math.abs(b - z);
      return h('div', { class: 'brow' },
        h('div', { class: 'lab' }, lab, note && h('span', { class: 'muted' }, ` ${note}`)),
        h('div', { class: 'track' },
          min < 0 && h('span', { class: 'zero', style: { left: `${z}%` } }),
          h('span', { class: `fill${weak ? ' weak' : ''}`, style: { left: `${left}%`, width: `${Math.max(width, 0.6)}%` } }),
          ref != null && h('span', { class: 'ref', style: { left: `${x(ref)}%` } })),
        h('div', { class: 'val' }, fmt(v)));
    }),
    ref != null && h('div', { class: 'key' }, h('span', {}, h('i'), refLabel)));
}

const rho = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(2);

export async function mount(root) {
  const take = (...items) => h('ul', { class: 'take' }, items.map((t) => h('li', {}, t)));
  root.append(h('div', { class: 'page res' },
    h('style', {}, CSS),
    h('h1', {}, 'Results so far'),
    h('p', {}, h('b', {}, 'Agreement works on vesicles and placenta, fails on lamella. '), 'On lamella only image fit works.'),

    h('h2', {}, 'Lamella'),
    h('p', { class: 'muted' }, 'How often the top pick is the proofread label. 132 dev images.'),
    bars([
      ['Trained mix of 32 signals', 64.4],
      ['Image fit + boundary penalty', 60.6],
      ['Image fit: brightness and contrast', 58.3],
      ['Least vacuum', 47.0],
      ['Smoothest boundary', 45.5],
      ['Agrees most with others', 30.3, null, true],
      ['Pixel classifiers', 25, null, true],
      ['DINOv2 judge', 17, null, true],
      ['Edge strength', 15.9, null, true],
    ], { min: 0, max: 70, ref: 25, refLabel: 'chance' }),
    take(
      'Image fit learned inside each image wins.',
      'Agreement fails: the proofread label is model 1, hand-edited.',
      '16-bit images: image fit fails, smoothness works.',
      'Disagreement patches: odd one out is wrong 3 in 4; brightness judge per patch is a coin flip.'),

    h('h2', {}, 'Vesicles'),
    h('p', { class: 'muted' }, 'Spearman with true Dice, 5 labelled tomograms.'),
    bars([
      ['Median Dice with others', 0.89],
      ['Mix of all signals', 0.88],
      ['Membrane thickness', 0.43],
      ['CNN', 0.34, '(0.95 on fake damage)', true],
      ['Image fit', 0.30, '(0.86 on fake damage)', true],
      ['Closed shells', -0.2, null, true],
    ], { min: -0.4, max: 1, fmt: rho }),
    take('Agreement wins. Fake damage overrated the CNN and image fit.'),

    h('h2', {}, 'Placenta'),
    h('p', { class: 'muted' }, 'Spearman with true Dice, mean of 2 labelled volumes.'),
    bars([
      ['Dice with "3+ of the other 9"', 0.975],
      ['Per-volume CNN', 0.845],
      ['Mean Dice with others', 0.78],
      ['STAPLE', 0.45, '(0.98 on fake damage)', true],
      ['Image fit', 0.15, null, true],
      ['Geometry', 0.0, null, true],
    ], { min: -0.4, max: 1, fmt: rho }),
    take('A loose vote wins. Strict consensus prefers cautious masks. Only 2 volumes.'),

    h('h2', {}, 'Lessons'),
    take(
      'No signal wins everywhere.',
      'Fake-damage benchmarks mislead. Always check on real labels.',
      'Shape checks are flags, not scores.'),

    h('h2', {}, 'Dead ends'),
    h('p', {}, 'FFT texture, DINOv2, pixel classifiers, edge strength, layout model, per-patch brightness judge, vesicle CNN, STAPLE.'),

    h('h2', {}, 'Open'),
    take('How is the hidden lamella test scored?', 'Vision-model judge on disputed patches.'),
    h('p', { class: 'src' }, 'Details: ', h('code', {}, 'docs/notes/2026-12-15-*-signal-sweep.md')),
  ));
}
