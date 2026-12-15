// Overview tab: what the challenge asks, the three datasets side by side, where to look next.
import { h, data, pct } from '../lib.js';

const CSS = `
.ov .sets { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 28px; margin: 12px 0 36px; }
.ov .set { display: grid; grid-template-rows: subgrid; grid-row: span 11; gap: 0; }
.ov .set.labels { display: none; color: var(--muted); font-size: 13px; }
.ov .set .well { aspect-ratio: 3 / 2; margin-bottom: 12px; }
.ov .set .well img { width: 100%; height: 100%; object-fit: cover; }
.ov .set .well span { position: absolute; inset: 0; display: grid; place-items: center; color: #8b9096; font-size: 13px; padding: 12px; text-align: center; }
.ov .set h2 { margin: 0 0 2px; }
.ov .set > div { padding: 8px 0; border-top: 1px solid var(--line); }
.ov .set > div small { display: block; color: var(--muted); font-size: 13px; }
.ov .set > a.btn { justify-self: start; margin-top: 10px; text-decoration: none; display: inline-flex; align-items: center; }
.ov ol, .ov ul { margin: 0 0 12px; padding-left: 20px; max-width: 72ch; }
.ov li { margin-bottom: 6px; }
.ov section { margin-bottom: 36px; }
.ov .lede { font-size: 17px; }
@media (min-width: 900px) {
  .ov .sets { grid-template-columns: 150px repeat(3, minmax(0, 1fr)); }
  .ov .set.labels { display: grid; }
  .ov .set:not(.labels) > div > small.lab { display: none; }
}
@media (max-width: 760px) {
  .ov .sets { grid-template-columns: 1fr; }
  .ov .set { grid-template-rows: none; grid-row: auto; margin-bottom: 32px; }
}
`;

// What is known from the organisers' brief; counts are replaced by the prepared index when it exists.
const SETS = [
  {
    id: 'fibsem', tab: 'Lamella', script: 'fibsem.py', name: 'Lamella milling',
    kind: '2D pictures from a scanning electron microscope',
    what: 'A thin slice of frozen cell (a lamella) being cut by an ion beam. Each pixel is labelled as background, platinum layer, lamella, crack or hole, or vacuum.',
    cases: 169, cands: '4', truth: 'all 169',
    task: 'One of the four candidates was corrected by a person. Say which, or better, score all four.',
    hidden: 'A second set of 169 pictures we never see. Whatever we build is judged there.',
    regular: 'One slab, vacuum on both sides, platinum along one edge [?]',
    size: '1.1 GB',
  },
  {
    id: 'cryoet', tab: 'Vesicles', script: 'cryoet.py', name: 'Synaptic vesicles',
    kind: '3D volumes from cryo-electron tomography of mouse brain',
    what: 'Small membrane bubbles inside nerve endings. Each voxel (3D pixel) is marked vesicle or not.',
    cases: 47, cands: 'up to 8', truth: '5 of 47',
    task: 'Rank the candidates of every volume from best to worst and show where each is likely wrong.',
    hidden: 'The answer for the other 42 volumes.',
    regular: 'Near-spherical, all of similar size [?]',
    size: '4 GB',
  },
  {
    id: 'placenta', tab: 'Placenta', script: 'placenta.py', name: 'Placenta villous tree',
    kind: '3D volumes from synchrotron X-ray CT of human placenta',
    what: 'The villous tree, the branching structure that carries the baby\'s blood vessels. Each voxel is marked tree or not.',
    cases: 20, cands: 'up to 10', truth: '2 of 20',
    task: 'Rank the candidates of every volume from best to worst and show where each is likely wrong.',
    hidden: 'The answer for the other 18 volumes.',
    regular: 'One connected, branching structure [?]',
    size: '11.6 GB',
  },
];

const LABELS = ['What it shows', 'Cases and candidates', 'Cases where we have the answer', 'What is asked', 'What is hidden from us', 'What a right answer tends to look like', 'Size on disk'];
const row = (i, value) => h('div', {}, h('small', { class: 'lab' }, LABELS[i]), value);

export async function mount(root) {
  const indexes = await Promise.all(SETS.map((s) => data(`${s.id}/index.json`).catch(() => null)));
  const fib = indexes[0];
  const rule = (id) => fib?.rules?.find((r) => r.id === id);

  const sets = SETS.map((s, i) => {
    const sum = indexes[i]?.summary;
    const hero = sum?.hero
      ? h('img', { src: `data/${s.id}/${sum.hero}`, alt: `Example from the ${s.name} set`, loading: 'lazy' })
      : h('span', {}, `Not prepared yet. Run uv run prep/${s.script}`);
    return h('article', { class: 'set' },
      h('div', { class: 'well' }, hero),
      h('h2', {}, s.name),
      h('p', { class: 'muted', style: { margin: '0 0 10px' } }, s.kind),
      row(0, s.what),
      row(1, h('span', { class: 'num' }, `${sum?.cases ?? s.cases} cases, ${s.cands} candidates each`)),
      row(2, h('span', { class: 'num' }, s.truth)),
      row(3, s.task),
      row(4, s.hidden),
      row(5, s.regular),
      row(6, h('span', { class: 'num' }, s.size)),
      h('a', { class: 'btn', href: `#/${s.id}` }, `Open ${s.tab}`));
  });

  const seen = [];
  if (rule('consensus')) {
    seen.push(h('li', {}, 'Lamella: picking the candidate that agrees most with the other three finds the person-corrected one in ',
      h('b', { class: 'num' }, pct(rule('consensus').rate)), ' of pictures. Blind guessing gets 25%. The three models agree with each other more than with the person, so simple voting does not work here.'));
  }
  if (fib?.models) {
    const m = Object.values(fib.models).map((x) => x.miou);
    seen.push(h('li', {}, 'Lamella: all three models are close to the corrected label (average overlap ',
      h('span', { class: 'num' }, `${pct(Math.min(...m))} to ${pct(Math.max(...m))}`), '), so the differences to look for are small and local: thin cracks, edges, specks.'));
  }

  root.append(h('style', {}, CSS), h('div', { class: 'page ov' },
    h('section', {},
      h('h1', {}, 'Which segmentation can you trust?'),
      h('p', { class: 'lede' }, 'A segmentation is a picture coloured in by a program: every pixel gets a label saying what it is. Programs get this wrong, and checking by eye does not scale. The challenge (1.8, set by the Rosalind Franklin Institute) is to judge how good a segmentation is without having the right answer to compare against.'),
      h('p', {}, 'For every image we are given several candidate segmentations made by models of varying quality. For a few images we also get the right answer; for most we do not. This tool shows each image beside all of its candidates, with the numbers that might tell good from bad.')),
    h('section', {},
      h('h2', {}, 'What has to be handed in'),
      h('ol', {},
        h('li', {}, 'An automatic quality score for a segmentation, computed without the right answer.'),
        h('li', {}, 'A ranking of the candidates for every image or volume.'),
        h('li', {}, 'Numbers or maps that show where a candidate is probably wrong.'),
        h('li', {}, 'A plan for which images or regions an expert should check first.')),
      h('p', { class: 'muted' }, 'One rule: the lamella pictures come from a public dataset, and using that dataset to find the corrected labels is not allowed.')),
    h('section', {},
      h('h2', {}, 'The three datasets'),
      h('div', { class: 'sets' }, h('div', { class: 'set labels', 'aria-hidden': 'true' }, h('span'), h('span'), h('span'), LABELS.map((l) => h('div', {}, l)), h('span')), sets),
      h('p', { class: 'muted' }, 'Lines marked [?] are our reading of the physics and still need Will to confirm.')),
    seen.length ? h('section', {}, h('h2', {}, 'First things the numbers say'), h('ul', {}, seen)) : null,
    h('section', {},
      h('h2', {}, 'Where to start'),
      h('ol', {},
        h('li', {}, h('a', { href: '#/fibsem' }, 'Lamella'), ': switch on "Guess" and try to spot the person-corrected candidate yourself. It is the only set where every guess can be checked.'),
        h('li', {}, 'Then "Across all images" in the same tab: which simple rules beat chance.'),
        h('li', {}, h('a', { href: '#/cryoet' }, 'Vesicles'), ' and ', h('a', { href: '#/placenta' }, 'Placenta'), ': scrub through slices, turn candidates on and off in 3D, and see how much they disagree.'),
        h('li', {}, h('a', { href: '#/techniques' }, 'Techniques'), ': how other fields score quality with no right answer, and which of their methods fit ours.'))),
  ));
}
