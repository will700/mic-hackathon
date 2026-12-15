// Results tab: what we tested, how, and what it means for the product. Pictures from
// workspaces/will/results-figs/make_figs.py (written to web/results/). Numbers from the sweep notes in docs/notes/.
import { h } from '../lib.js';

const CSS = `
.res { max-width: 1040px; }
.res .lede { font-size: 17px; max-width: 62ch; }
.res h2 { margin-top: 44px; font-size: 22px; }
.res .kicker { font-size: 13px; color: var(--muted); margin: 0 0 4px; }

/* product pipeline */
.res .pipe { display: grid; grid-template-columns: 1fr auto 1.6fr auto 1.2fr; gap: 10px; align-items: stretch; margin: 18px 0 8px; }
.res .pipe .box { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; }
.res .pipe .box b { display: block; margin-bottom: 4px; }
.res .pipe .box p { margin: 0; font-size: 13px; color: var(--muted); }
.res .pipe .arrow { align-self: center; color: var(--muted); font-size: 22px; }
.res .pipe .pillars { display: grid; gap: 6px; }
.res .pipe .pillar { border: 1px solid var(--ink); border-radius: var(--radius); padding: 6px 10px; font-size: 14px; background: var(--surface); }
.res .pipe .pillar span { color: var(--muted); font-size: 12px; display: block; }
.res .here { font-size: 13px; color: var(--muted); }

/* how we test */
.res .steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 12px; }
.res .step .n { display: inline-flex; width: 26px; height: 26px; border-radius: 50%; background: var(--ink); color: var(--surface); align-items: center; justify-content: center; font-size: 13px; font-weight: 600; margin-bottom: 6px; }
.res .step p { margin: 0; font-size: 14px; }

/* scoreboard */
.res .board { display: grid; grid-template-columns: 9em repeat(3, 1fr); gap: 6px; margin-top: 14px; }
.res .board .hd { font-size: 13px; color: var(--muted); padding: 0 4px; align-self: end; }
.res .board .rowh { font-weight: 600; align-self: center; font-size: 14px; }
.res .board .rowh span { display: block; font-weight: 400; font-size: 12px; color: var(--muted); }
.res .cell { border-radius: var(--radius); padding: 10px 12px; background: var(--surface); border: 1px solid var(--line); border-left-width: 5px; }
.res .cell.win { border-left-color: var(--good); }
.res .cell.weak { border-left-color: #c9a227; }
.res .cell.fail { border-left-color: var(--bad); }
.res .cell .v { font-size: 22px; font-weight: 600; font-variant-numeric: tabular-nums; line-height: 1.1; }
.res .cell .t { font-size: 13px; color: var(--muted); }
.res .legend { display: flex; gap: 16px; font-size: 12px; color: var(--muted); margin-top: 8px; flex-wrap: wrap; }
.res .legend i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }

.res .read { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px 20px; margin-top: 12px; font-size: 13px; color: var(--muted); }
.res .read b { color: var(--ink); margin-right: 4px; }
.res .what { font-size: 14px; color: var(--muted); max-width: 80ch; margin: -2px 0 12px; }
.res .what b { color: var(--ink); }

/* dataset sections */
.res .ds { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: 28px; align-items: start; margin-top: 10px; }
.res .figs { display: grid; gap: 6px; }
.res figure { margin: 0; }
.res figure img { width: 100%; display: block; border-radius: 4px; background: var(--well); }
.res figcaption { font-size: 12px; line-height: 1.35; color: var(--muted); margin-top: 4px; }
.res figcaption b { color: var(--ink); font-weight: 600; }
.res .verdict { font-size: 16px; font-weight: 600; margin: 0 0 10px; }
.res .bars { margin: 4px 0; }
.res .brow { display: grid; grid-template-columns: minmax(0, 11em) minmax(0, 1fr) 3.4em; gap: 8px; align-items: center; padding: 2px 0; font-size: 13px; }
.res .track { position: relative; height: 12px; }
.res .fill { position: absolute; top: 1px; bottom: 1px; background: var(--ink); border-radius: 2px; }
.res .fill.weak { background: var(--muted); opacity: .5; }
.res .zero { position: absolute; top: -3px; bottom: -3px; width: 1px; background: var(--muted); }
.res .ref { position: absolute; top: -4px; bottom: -4px; border-left: 1.5px dashed var(--bad); }
.res .val { text-align: right; font-variant-numeric: tabular-nums; }
.res .metric { font-size: 12px; color: var(--muted); margin: 0 0 6px; }

/* takeaways */
.res .jobs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 12px; }
.res .job { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; }
.res .job b { display: block; margin-bottom: 4px; }
.res .job p { margin: 0; font-size: 14px; }
.res .chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.res .chips span { font-size: 13px; padding: 3px 9px; border-radius: 99px; border: 1px solid var(--line); background: var(--surface); text-decoration: line-through; color: var(--muted); }
.res .src { font-size: 12px; color: var(--muted); margin-top: 36px; }

@media (max-width: 760px) {
  .res .pipe { grid-template-columns: 1fr; }
  .res .pipe .arrow { transform: rotate(90deg); justify-self: center; line-height: 1; }
  .res .steps, .res .jobs, .res .ds, .res .read { grid-template-columns: 1fr; }
  .res .board { grid-template-columns: 5.5em repeat(3, minmax(0, 1fr)); gap: 4px; }
  .res .cell { padding: 7px; border-left-width: 4px; }
  .res .cell .v { font-size: 17px; }
  .res .cell .t { font-size: 11px; }
  .res .board .rowh { font-size: 13px; }
  .res .board .rowh span { display: none; }
  .res .brow { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) 3.2em; }
  .res .figs.four { grid-template-columns: repeat(2, 1fr) !important; }
}
`;

function bars(rows, { min = 0, max = 100, ref = null, fmt = (v) => `${v}%` }) {
  const x = (v) => ((v - min) / (max - min)) * 100, z = x(Math.max(min, 0));
  return h('div', { class: 'bars' }, rows.map(([lab, v, weak]) => {
    const b = x(v);
    return h('div', { class: 'brow' }, h('span', {}, lab),
      h('div', { class: 'track' },
        min < 0 && h('span', { class: 'zero', style: { left: `${z}%` } }),
        h('span', { class: `fill${weak ? ' weak' : ''}`, style: { left: `${Math.min(b, z)}%`, width: `${Math.max(Math.abs(b - z), 0.8)}%` } }),
        ref != null && h('span', { class: 'ref', style: { left: `${x(ref)}%` } })),
      h('span', { class: 'val' }, fmt(v)));
  }));
}
const rho = (v) => (v < 0 ? '−' : '') + Math.abs(v).toFixed(2);
const text = (parts) => parts.map((p) => (typeof p === 'string' ? p : p.textContent)).join('');
const fig = (src, cap) => h('figure', {}, h('img', { src: `results/${src}.webp`, alt: text(cap), loading: 'lazy' }), h('figcaption', {}, ...cap));
const cell = (cls, v, t) => h('div', { class: `cell ${cls}` }, h('div', { class: 'v' }, v), h('div', { class: 't' }, t));

export async function mount(root) {
  root.append(h('div', { class: 'page res' },
    h('style', {}, CSS),
    h('p', { class: 'kicker' }, 'Results, 15 Dec'),
    h('h1', {}, 'Which checks actually work?'),
    h('p', { class: 'lede' }, 'Our tool scores segmentations with no right answer to compare against. It does that with three kinds of evidence. We tested about 70 checks to see which ones belong in each.'),

    // ---- product
    h('div', { class: 'pipe' },
      h('div', { class: 'box' }, h('b', {}, 'In'), h('p', {}, 'An image or volume, plus one or more candidate masks')),
      h('div', { class: 'arrow' }, '→'),
      h('div', { class: 'pillars' },
        h('div', { class: 'pillar' }, 'Image fit', h('span', {}, 'does the mask match the picture? e.g. is everything labelled lamella lamella-grey?')),
        h('div', { class: 'pillar' }, 'Physics', h('span', {}, 'does it look like the real object? e.g. one slab, round shells, even membranes')),
        h('div', { class: 'pillar' }, 'Disagreement', h('span', {}, 'do the other masks say the same? e.g. overlap with the rest, odd one out'))),
      h('div', { class: 'arrow' }, '→'),
      h('div', { class: 'box' }, h('b', {}, 'Out'), h('p', {}, 'Score and rank per mask, a map of likely errors, and accept / review / reject'))),
    h('p', { class: 'here' }, 'This page answers: which checks belong in each pillar?'),

    // ---- how
    h('h2', {}, 'How we tested'),
    h('div', { class: 'steps' },
      h('div', { class: 'step' }, h('span', { class: 'n' }, '1'), h('p', {}, h('b', {}, 'Score every candidate blind. '), 'Each check gives one number per mask without seeing the answer.')),
      h('div', { class: 'step' }, h('span', { class: 'n' }, '2'), h('p', {}, h('b', {}, 'Rehearse on fake damage. '), 'Break good masks on purpose (thin, holes, specks) and see if the check notices.')),
      h('div', { class: 'step' }, h('span', { class: 'n' }, '3'), h('p', {}, h('b', {}, 'Check against real answers. '), 'Lamella: is the top pick the human-corrected mask? (132 images). 3D: does the ranking match the true score? (7 volumes)'))),

    // ---- scoreboard
    h('h2', {}, 'Scoreboard'),
    h('div', { class: 'board' },
      h('span'), ['Lamella', 'Vesicles', 'Placenta'].map((d) => h('div', { class: 'hd' }, d)),
      h('div', { class: 'rowh' }, 'Image fit', h('span', {}, 'mask vs picture')),
      cell('win', '58%', 'finds the corrected mask (chance 25%)'),
      cell('fail', '0.30', 'dark-membrane overlap'),
      cell('weak', '0.15', 'plain fit; a learned one gets 0.84'),
      h('div', { class: 'rowh' }, 'Physics', h('span', {}, 'one mask is enough')),
      cell('win', '0.89', 'spots bad masks (AUROC) from one mask'),
      cell('weak', '0.43', 'even membrane thickness'),
      cell('fail', '0', 'no shape rule works'),
      h('div', { class: 'rowh' }, 'Disagreement', h('span', {}, 'needs several masks')),
      cell('fail', '30%', 'cannot find the corrected mask'),
      cell('win', '0.89', 'ranks candidates'),
      cell('win', '0.97', 'loose vote ranks candidates')),
    h('div', { class: 'legend' },
      h('span', {}, h('i', { style: { background: 'var(--good)' } }), 'works'),
      h('span', {}, h('i', { style: { background: '#c9a227' } }), 'weak'),
      h('span', {}, h('i', { style: { background: 'var(--bad)' } }), 'fails'),
      ),
    h('div', { class: 'read' },
      h('div', {}, h('b', {}, '58%'), ' How often the check\'s top pick is the human-corrected mask. Picking at random gets 25%.'),
      h('div', {}, h('b', {}, '0.89'), ' How well the check puts candidates in their true order of quality. 1 = perfect, 0 = random.'),
      h('div', {}, h('b', {}, 'AUROC'), ' How well it tells bad masks from good ones. 1 = perfect, 0.5 = coin flip.')),

    // ---- lamella
    h('h2', {}, 'Lamella'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), '32 checks on 132 electron-microscope images. Each image has 4 candidates: 3 models and 1 a person corrected. The test: can a check find the corrected one without being told?'),
    h('div', { class: 'ds' },
      h('div', { class: 'figs', style: { gridTemplateColumns: 'repeat(3, 1fr)' } },
        fig('lamella_image', ['Image. ', h('b', {}, 'Outlined:'), ' the disputed strip']),
        fig('lamella_agree', [h('b', {}, 'Agreement picks this one.'), ' It calls the strip lamella (green).']),
        fig('lamella_fit', [h('b', {}, 'Image fit picks this one.'), ' It is the human-corrected mask.'])),
      h('div', {},
        h('p', { class: 'verdict' }, 'The picture wins, voting loses.'),
        h('p', {}, 'The corrected mask is one model\'s output, hand-edited. The models share mistakes, so they outvote the fix.'),
        h('p', { class: 'metric' }, 'How often the top pick is the corrected mask (dashed: chance)'),
        bars([
          ['Trained mix', 64.4], ['Image fit', 58.3], ['Least vacuum', 47.0], ['Smooth boundary', 45.5],
          ['Agreement', 30.3, true], ['DINOv2', 17, true], ['Edge strength', 15.9, true],
        ], { max: 70, ref: 25 }))),

    // ---- vesicles
    h('h2', {}, 'Vesicles'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), '30 checks on 3D tomograms with 8 candidates each. First rehearsed on 1,890 masks we damaged on purpose, then checked on the 5 tomograms that have the answer.'),
    h('div', { class: 'ds' },
      h('div', { class: 'figs four', style: { gridTemplateColumns: 'repeat(4, 1fr)' } },
        fig('ves_truth', [h('b', {}, 'Answer'), ' (blue)']),
        fig('ves_votes', [h('b', {}, 'All 8 candidates.'), ' Red = most mark it']),
        fig('ves_thin', [h('b', {}, 'A candidate drawn thin')]),
        fig('ves_thick', [h('b', {}, 'A candidate drawn thick')])),
      h('div', {},
        h('p', { class: 'verdict' }, 'Voting wins.'),
        h('p', {}, 'Each candidate is the answer with one kind of damage, so the vote lands on the answer. Fake-damage tests fooled us here: the CNN scored 0.95 on them and 0.34 on real masks.'),
        h('p', { class: 'metric' }, 'Rank correlation with the true score, 5 tomograms'),
        bars([
          ['Agreement', 0.89], ['Membrane thickness', 0.43], ['CNN', 0.34, true], ['Image fit', 0.30, true], ['Closed shells', -0.2, true],
        ], { min: -0.4, max: 1, fmt: rho }))),

    // ---- placenta
    h('h2', {}, 'Placenta'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), 'About 40 checks on 3D X-ray volumes with 10 candidates each. Rehearsed on damaged masks in 18 volumes, then checked on the 2 that have the answer.'),
    h('div', { class: 'ds' },
      h('div', { class: 'figs', style: { gridTemplateColumns: 'repeat(3, 1fr)' } },
        fig('pla_truth', [h('b', {}, 'Answer'), ' (blue)']),
        fig('pla_strict', [h('b', {}, 'Strict vote'), ' (6 of 10). Red = missed tissue']),
        fig('pla_loose', [h('b', {}, 'Loose vote'), ' (3 of 10). Misses far less'])),
      h('div', {},
        h('p', { class: 'verdict' }, 'A loose vote wins.'),
        h('p', {}, 'The candidates mostly miss tissue, so "marked by at least 3" is closest to the answer. STAPLE, top on fake damage, ranks poorly on the real answers. Only 2 labelled volumes.'),
        h('p', { class: 'metric' }, 'Rank correlation with the true score, 2 volumes'),
        bars([
          ['Loose vote (3 of 9)', 0.975], ['Learned image model', 0.845], ['Mean agreement', 0.78], ['STAPLE', 0.45, true], ['Image fit', 0.15, true], ['Geometry', 0, true],
        ], { min: -0.4, max: 1, fmt: rho }))),

    // ---- product meaning
    h('h2', {}, 'What this means for the tool'),
    h('div', { class: 'jobs' },
      h('div', { class: 'job' }, h('b', {}, 'Disagreement ranks'), h('p', {}, 'Best ranker on 3D, and best at spotting bad lamella masks (0.93). Needs several masks.')),
      h('div', { class: 'job' }, h('b', {}, 'Physics flags a lone mask'), h('p', {}, 'For when the user has only one mask. Shown on lamella; nothing strong on 3D yet.')),
      h('div', { class: 'job' }, h('b', {}, 'Image fit catches shared mistakes'), h('p', {}, 'The only check that sees errors all models make. Finds the corrected lamella mask.'))),
    h('p', { style: { marginTop: '14px' } }, h('b', {}, 'Lesson: '), 'tests on fake damage picked the wrong winner twice. Only the real answers count.'),

    h('h2', {}, 'Dropped'),
    h('div', { class: 'chips' }, ['DINOv2 features', 'FFT texture', 'Pixel classifiers', 'Edge strength', 'Layout model', 'Patch brightness judge', 'Vesicle CNN', 'STAPLE', 'Slice-to-slice checks']
      .map((t) => h('span', {}, t))),

    h('h2', {}, 'Next'),
    h('p', {}, 'Ask the organisers how the hidden lamella test is scored. Find a check that works on one 3D mask. Try a vision model on disputed lamella patches.'),

    h('p', { class: 'src' }, 'Details: docs/notes/2026-12-15-*-signal-sweep.md and workspaces/yoel/pillar-combos/'),
  ));
}
