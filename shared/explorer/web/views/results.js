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
const note = (path) => h('p', { class: 'src' }, 'Source: ', h('code', {}, path));

export async function mount(root) {
  root.append(h('div', { class: 'page res' },
    h('style', {}, CSS),
    h('h1', {}, 'What the tests have taught us'),
    h('p', {}, 'Every technique we have tried so far, scored without looking at the answer and checked against the few answers we have. Last updated 15 Dec, evening.'),
    h('nav', { class: 'toc', 'aria-label': 'On this page' },
      [['big', 'The short version'], ['lamella', 'Lamella'], ['vesicles', 'Vesicles'], ['placenta', 'Placenta'], ['lessons', 'Lessons'], ['dead', 'Dead ends'], ['open', 'Still open']]
        .map(([id, label]) => h('a', { href: '#/results', onclick: (e) => { e.preventDefault(); document.getElementById(`res-${id}`).scrollIntoView({ block: 'start' }); } }, label))),

    // ---------------------------------------------------------------- summary
    h('h2', { id: 'res-big' }, 'The short version'),
    h('table', { class: 'wide' },
      h('thead', {}, h('tr', {}, h('th', {}, 'Dataset'), h('th', {}, 'What wins'), h('th', {}, 'What fails'))),
      h('tbody', {},
        h('tr', {}, h('td', {}, h('b', {}, 'Lamella'), h('br'), h('span', { class: 'muted small' }, '2D, 4 candidates')),
          h('td', {}, 'Image fit: do the labels match each class\'s brightness and contrast in that image? Finds the proofread label 58 to 61% of the time (chance 25%). A trained mix reaches 64%.'),
          h('td', {}, 'Agreement between candidates (30%, near chance). Edges, pixel classifiers, DINOv2.')),
        h('tr', {}, h('td', {}, h('b', {}, 'Vesicles'), h('br'), h('span', { class: 'muted small' }, '3D, 8 candidates')),
          h('td', {}, 'Agreement: median Dice with the others ranks candidates at Spearman 0.89 on the 5 labelled tomograms.'),
          h('td', {}, 'Everything else is 0.44 or less. The CNN and image fit looked great on fake damage, then fell apart on real data.')),
        h('tr', {}, h('td', {}, h('b', {}, 'Placenta'), h('br'), h('span', { class: 'muted small' }, '3D, 10 candidates')),
          h('td', {}, 'A loose vote: Dice with "3 or more of the other 9" gives Spearman 0.99 and 0.96, best candidate picked in both labelled volumes.'),
          h('td', {}, 'STAPLE (the benchmark winner) drops to 0.55 and 0.35. Geometry. Image fit is inconsistent.')))),
    h('p', {}, h('b', {}, 'In one line: '), 'agreement works when the candidates are independent noisy copies of the truth (vesicles, placenta) and fails when the answer is one model\'s output, hand-corrected (lamella). There, only the image itself can tell.'),

    // ---------------------------------------------------------------- lamella
    h('h2', { id: 'res-lamella' }, 'Lamella'),
    h('p', {}, 'Question: which of the 4 candidates is the proofread (hand-corrected) one? Scored on the 132 dev images, holdout never loaded. Bar = how often the top-scored candidate is the proofread one.'),
    bars([
      ['Trained mix of 32 signals', 64.4, '16-bit images weighted separately'],
      ['Image fit + short-boundary penalty', 60.6],
      ['No-training sum: image fit + smoothness', 60.6, 'picked after a look, slightly optimistic'],
      ['Image fit: brightness and contrast', 58.3, 'the number to beat'],
      ['Least area labelled as vacuum', 47.0],
      ['Smoothest lamella boundary', 45.5, '58% on 16-bit images'],
      ['Agrees most with the others', 30.3, '24% if each milling sequence counts once', true],
      ['Pixel classifiers (forest, logistic, kNN)', 25, '21 to 28%', true],
      ['Shortest boundary', 19.7, null, true],
      ['DINOv2 features as the judge', 17, '15 to 19%', true],
      ['Boundaries sit on strong image edges', 15.9, null, true],
    ], { min: 0, max: 70, ref: 25, refLabel: 'chance (25%)' }),
    h('ul', { class: 'take' },
      h('li', {}, h('b', {}, 'Image fit is the core signal. '), 'Learn what each class looks like from the pixels all 4 candidates agree on, in that image only, then ask which candidate\'s labels fit best. Pooling across images or training a pixel classifier makes it worse.'),
      h('li', {}, h('b', {}, 'Agreement ranks the models but cannot find the proofread label. '), 'It has the best accuracy ranking of all (Spearman +0.54) yet picks the proofread one only 30% of the time. Model 1 matches the proofread label in 99.67% of pixels: a person edited a model\'s output, so the models\' shared mistakes outvote the corrections.'),
      h('li', {}, h('b', {}, '16-bit images behave differently. '), 'Image fit fails there (26 to 32%), boundary smoothness works (58%). Only 19 such images from a few sequences, so this is a hint.'),
      h('li', {}, h('b', {}, 'Some of the score is near-duplicate frames. '), 'Counting each milling sequence once, the best signal drops from 59% to 50%. Trained mixes collapse on one fold (8 to 15%), so they may not carry over to new sequences.')),
    h('h3', {}, 'Disagreement as a review queue'),
    h('p', {}, 'Patches where the candidates disagree are 1.1% of pixels. 81% of them are "odd one out" (3 against 1).'),
    h('ul', { class: 'take' },
      h('li', {}, 'The odd one out is wrong 3 times in 4. Large lone regions are almost always model blunders; small edge disputes (2 to 20 px) are where the person made corrections.'),
      h('li', {}, 'Majority vote per pixel: 17.5% error on disputed pixels. Best candidate per patch, if we could choose perfectly: 8.6%. That gap is the prize for a better patch judge.'),
      h('li', {}, 'The brightness judge is a coin flip per patch (52%): most patches are bands 1 to 9 px wide, finer than its features. As a queue it helps a little: 30% of errors caught at 20% reviewed, against 19% at random.')),
    note('docs/notes/2026-12-15-lamella-signal-sweep.md, -disagreement-patches.md, -texture-check.md, -first-numbers.md'),

    // ---------------------------------------------------------------- vesicles
    h('h2', { id: 'res-vesicles' }, 'Vesicles'),
    h('p', {}, 'Built on the 42 unlabelled tomograms with 11 kinds of deliberate damage, then checked once on the 5 labelled ones. Bar = how well the signal ranks the 8 real candidates by true Dice (mean Spearman; 1 is perfect, 0 is random, one standard error is about 0.1).'),
    bars([
      ['Median Dice with the others', 0.89, 'agreement'],
      ['Ridge mix of all signals', 0.88],
      ['Soft vote', 0.85, 'agreement'],
      ['Membrane thickness is even', 0.43, 'the only physics check that holds'],
      ['Mix without agreement', 0.35, null, true],
      ['CNN error predictor', 0.34, '0.95 on fake damage', true],
      ['Overlap with a dark-sheet detector', 0.30, '0.86 on fake damage', true],
      ['Closed shells, slice-to-slice smoothness', -0.2, 'reversed', true],
    ], { min: -0.4, max: 1, fmt: rho }),
    h('ul', { class: 'take' },
      h('li', {}, h('b', {}, 'Use agreement to rank vesicle candidates. '), 'The candidates look like copies of the truth with one kind of damage each, so they vote well.'),
      h('li', {}, h('b', {}, 'Our fake damage misled us. '), 'On it, the CNN scored 0.95 and image fit 0.86. On real candidates: 0.34 and 0.30. The real candidates differ mostly by membranes drawn too thin or too thick, which is exactly the damage the CNN misses when it has not been shown it (0.38 on unseen thinning).'),
      h('li', {}, h('b', {}, 'Shape checks are blind to whole kinds of damage. '), 'The closed-shell check catches fake blobs perfectly and is fully reversed on fake rings: it rewards adding fake closed shells. Useful as a flag on one object, not as a score.'),
      h('li', {}, 'The result does not depend on how the stand-in truth was built (rankings agree at 0.996).')),
    note('docs/notes/2026-12-15-vesicle-signal-sweep.md, -vesicle-first-numbers.md'),

    // ---------------------------------------------------------------- placenta
    h('h2', { id: 'res-placenta' }, 'Placenta'),
    h('p', {}, 'Built on the 18 unlabelled volumes with 15 kinds of damage, then checked once on WL011 and WL019. Bar = mean Spearman with true Dice over the two labelled volumes (each volume is in the note).'),
    bars([
      ['Dice with "3 or more of the other 9"', 0.975, 'picks the best in both'],
      ['Per-volume CNN', 0.845],
      ['Mean or median Dice with the others', 0.78],
      ['Voxel classifier on agreed voxels', 0.755],
      ['Mix chosen on fake damage', 0.63, null, true],
      ['STAPLE', 0.45, 'top of the fake-damage benchmark (0.98)', true],
      ['Image fit (Otsu, Fisher, edge step)', 0.15, 'negative on one volume', true],
      ['Geometry', 0.0, 'about 0, swings both ways', true],
    ], { min: -0.4, max: 1, fmt: rho }),
    h('ul', { class: 'take' },
      h('li', {}, h('b', {}, 'A loose vote wins. '), 'The candidates mostly miss tissue rather than add it, so the truth sits close to "marked by at least 3". Careful: the stand-in truth was built the same way, so its benchmark score was not independent.'),
      h('li', {}, h('b', {}, 'Strict consensus (STAPLE, majority) prefers cautious masks '), 'and so ranks backwards on real data. The fake-damage benchmark picked the wrong winner again.'),
      h('li', {}, h('b', {}, 'Learned image models are the best signal that does not use agreement '), '(0.80 to 0.91), better than plain image fit.'),
      h('li', {}, 'Two labelled volumes is very little evidence: a direction, not a result. 4 candidate pairs are identical files.')),
    note('docs/notes/2026-12-15-placenta-signal-sweep.md, -placenta-first-look.md'),

    // ---------------------------------------------------------------- lessons
    h('h2', { id: 'res-lessons' }, 'Lessons across all three'),
    h('ol', { class: 'take' },
      h('li', {}, h('b', {}, 'No single signal wins everywhere. '), 'The tool has to choose per dataset, or know when agreement can be trusted. A simple test: do the candidates look like independent copies of the truth, or like one model with small edits?'),
      h('li', {}, h('b', {}, 'Benchmarks of fake damage overrate everything except agreement. '), 'Twice the benchmark winner flopped on the real labels (vesicle CNN, placenta STAPLE). Real candidate errors do not look like our damage. Always end with the labelled cases.'),
      h('li', {}, h('b', {}, 'Image fit only works learned inside one image. '), 'Pooled models, pixel classifiers and DINOv2 features all do worse than per-image brightness and contrast.'),
      h('li', {}, h('b', {}, 'Physics and shape checks are flags, not scores. '), 'Each catches some damage and is reversed on another. Membrane thickness (vesicles) and boundary smoothness (16-bit lamella) are the ones that held up.'),
      h('li', {}, h('b', {}, 'Watch for near-duplicates. '), 'Repeated lamella frames inflate scores; near-copy candidates inflate each other\'s agreement.')),

    // ---------------------------------------------------------------- dead ends
    h('h2', { id: 'res-dead' }, 'Dead ends (do not redo)'),
    h('table', { class: 'wide' },
      h('thead', {}, h('tr', {}, h('th', {}, 'Tried'), h('th', {}, 'Result'))),
      h('tbody', {}, [
        ['FFT filter bank texture (lamella)', 'No better than plain brightness and contrast.'],
        ['DINOv2 features as the judge (lamella)', '15 to 19%, below chance; its 14 px patches are too coarse for the thin disputed bands, and it drags image fit down when added.'],
        ['Pixel classifiers trained on agreed pixels (lamella)', '21 to 28%: they extrapolate badly to the class edges where disputes sit.'],
        ['Edge strength on label boundaries (lamella)', '16%.'],
        ['Class-layout transition model (lamella)', '16 to 28%.'],
        ['Brightness judge per disputed patch (lamella)', 'Coin flip.'],
        ['CNN error predictor (vesicles)', '0.95 on fake damage, 0.34 on real.'],
        ['STAPLE and strict majority (placenta)', '0.98 on fake damage, 0.45 on real.'],
        ['Shape-only and slice-to-slice scores (vesicles, placenta)', 'Reversed on some damage types; near zero overall.'],
      ].map(([a, b]) => h('tr', {}, h('td', {}, a), h('td', {}, b))))),

    // ---------------------------------------------------------------- open
    h('h2', { id: 'res-open' }, 'Still open'),
    h('ul', { class: 'take' },
      h('li', {}, h('b', {}, 'How is the hidden lamella test scored? '), '"Find the proofread one" favours image fit; "rank by likely accuracy" favours agreement. Question is with the organisers.'),
      h('li', {}, h('b', {}, 'A vision-model judge on disputed lamella patches of 20 px or more. '), 'Untested; about 6,000 such patches on dev. The team has API credit for it.'),
      h('li', {}, h('b', {}, 'A crop classifier for "is the odd one out right?" '), 'trained on dev folds.'),
      h('li', {}, h('b', {}, 'A detector that says when agreement can be trusted, '), 'so one tool can pick the right signal per dataset.')),
  ));
}
