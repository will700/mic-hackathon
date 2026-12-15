// Techniques tab: how other fields judge quality with no answer key, and how each method fits our three datasets.
// All content lives in ../techniques.json (built from a literature survey); this file only lays it out.
import { h, icon } from '../lib.js';

const CSS = `
.tech { overflow-wrap: anywhere; }
.tech p, .tech li, .tech dd { max-width: 72ch; }
.tech > * { max-width: 78ch; }
.tech h2 { margin-top: 36px; }
.tech h3 { margin-top: 28px; }
.tech .small { font-size: 13px; }
.tech a.jump { display: inline-flex; align-items: center; min-height: 32px; font-weight: 600; }
.tech ol.first { margin: 0; padding-left: 22px; }
.tech ol.first li { margin-bottom: 6px; }
.tech ol.first p { margin: 0 0 8px; }
.tech .combo { border-top: 1px solid var(--line); padding: 12px 0 4px; }
.tech .combo h3 { margin: 0 0 2px; }
.tech .chips { display: flex; flex-wrap: wrap; gap: 0 14px; margin-bottom: 8px; }
.tech .chips a { display: inline-flex; align-items: center; min-height: 28px; }
.tech .note p { margin: 12px 0 2px; }
.tech .note p:first-child { margin-top: 0; }
.tech .tools { margin: 12px 0 4px; }
.tech .toc { padding-bottom: 8px; border-bottom: 1px solid var(--line); margin-bottom: 16px; }
.tech [hidden] { display: none !important; }
.tech .tools select { min-height: 44px; max-width: 100%; }
.tech details { border-top: 1px solid var(--line); }
.tech .family > details:last-child { border-bottom: 1px solid var(--line); }
.tech summary { cursor: pointer; padding: 11px 0; min-height: 44px; }
.tech summary:hover b { text-decoration: underline; }
.tech summary b { font-weight: 600; }
.tech summary .meta { display: block; font-size: 13px; color: var(--muted); padding-left: 17px; }
.tech summary .meta span { white-space: nowrap; }
.tech .fit-good { color: var(--ink); font-weight: 600; }
.tech .fit-partial { color: var(--ink); }
.tech .fit-poor { color: var(--muted); }
.tech .tag.unverified { border: 1px solid var(--ink); background: none; margin: 0 0 0 8px; white-space: nowrap; }
.tech .body { padding: 2px 0 18px 17px; }
.tech dl { display: grid; grid-template-columns: 150px minmax(0, 1fr); gap: 8px 16px; margin: 12px 0 0; }
.tech dt { color: var(--muted); }
.tech dd { margin: 0; }
.tech dd ul { margin: 0; padding-left: 18px; }
.tech dd li { margin-bottom: 6px; }
.tech .tag { margin: 0 4px 4px 0; }
@media (max-width: 760px) {
  .tech a.jump, .tech .chips a { min-height: 44px; }
  .tech dl { grid-template-columns: minmax(0, 1fr); gap: 2px; }
  .tech dt { margin-top: 10px; }
  .tech dd li a { display: inline-block; padding: 6px 0; }
  .tech .tools label { width: 100%; }
  .tech .tools select { flex: 1; min-width: 0; }
}
`;

const DATASETS = { fibsem: 'Lamella', cryoet: 'Vesicles', placenta: 'Placenta' };
const RANK = { good: 0, partial: 1, poor: 2 };
const NO_TRUTH = 'no truth';

export async function mount(root, params = []) {
  const res = await fetch('techniques.json');
  if (!res.ok) {
    root.append(h('div', { class: 'empty' }, h('h2', {}, 'The techniques list is missing'), h('p', {}, 'web/techniques.json could not be loaded.')));
    return;
  }
  const doc = await res.json();
  const all = doc.techniques;
  const byId = new Map(all.map((t) => [t.id, t]));
  const families = [...new Set(all.map((t) => t.family))];
  const needs = [...new Set(all.flatMap((t) => t.needs))];

  const st = { dataset: '', need: '' };
  const open = new Set();   // ids of expanded rows, kept when the filters redraw the list
  const rows = new Map();   // id -> <details> currently on screen

  const jump = (id, cls = 'jump') => h('a', { class: cls, href: `#/techniques/${id}`, onclick: () => show(id) }, byId.get(id).name);

  const fitWords = (t) => Object.entries(DATASETS).flatMap(([k, label], i) =>
    [i ? ' · ' : '', h('span', { class: `fit-${t.fit[k]}` }, `${label} ${t.fit[k]}`)]);

  function row(t) {
    const d = h('details', { id: `t-${t.id}`, open: open.has(t.id) },
      h('summary', {},
        h('b', {}, t.name),
        !t.verified && h('span', { class: 'tag unverified' }, 'not verified'),
        h('span', { class: 'meta' }, `From ${t.field}. `, fitWords(t))),
      h('div', { class: 'body' },
        h('p', {}, t.idea),
        h('dl', {},
          h('dt', {}, 'Needs'), h('dd', {}, t.needs.map((n) => h('span', { class: 'tag' }, n))),
          h('dt', {}, 'Can break when'), h('dd', {}, t.assumption_that_can_break),
          h('dt', {}, 'Shared errors'), h('dd', {}, h('b', {}, cap(t.shared_errors.verdict)), '. ', t.shared_errors.why),
          h('dt', {}, 'Fit for us'), h('dd', {}, t.fit.note),
          h('dt', {}, 'Effort'), h('dd', { class: 'num' }, t.effort_hours == null ? 'Not something to build; a lesson to apply.' : `About ${t.effort_hours} ${t.effort_hours === 1 ? 'hour' : 'hours'} for one programmer, no GPU.`),
          h('dt', {}, 'Evidence'), h('dd', {}, t.evidence),
          h('dt', {}, 'Sources'), h('dd', {}, h('ul', {}, t.sources.map((s) => h('li', {},
            h('a', { href: s.url, target: '_blank', rel: 'noopener' }, s.cite),
            s.opened === false && h('span', { class: 'tag unverified' }, 'not opened')))))),
      ));
    d.addEventListener('toggle', () => (d.open ? open.add(t.id) : open.delete(t.id)));
    return d;
  }

  const matches = (t) =>
    (!st.dataset || t.fit[st.dataset] !== 'poor') &&
    (!st.need || (st.need === NO_TRUTH ? !t.needs.includes('some truth') : t.needs.includes(st.need)));

  const list = h('div', {});
  const count = h('span', { class: 'muted small num' });
  const clear = h('button', { class: 'btn', hidden: true, onclick: () => { st.dataset = st.need = ''; selDataset.value = selNeed.value = ''; render(); } }, icon('x'), 'Clear filters');
  function render() {
    rows.clear();
    const shown = all.filter(matches);
    count.textContent = `${shown.length} of ${all.length} techniques`;
    clear.hidden = !st.dataset && !st.need;
    list.replaceChildren(...families.map((fam) => {
      const mine = shown.filter((t) => t.family === fam);
      if (st.dataset) mine.sort((a, b) => RANK[a.fit[st.dataset]] - RANK[b.fit[st.dataset]]);
      if (!mine.length) return null;
      return h('section', { class: 'family' },
        h('h3', {}, fam),
        h('p', { class: 'muted' }, doc.family_notes[fam]),
        mine.map((t) => { const d = row(t); rows.set(t.id, d); return d; }));
    }).filter(Boolean));
    if (!shown.length) list.append(h('p', { class: 'muted' }, 'Nothing matches both filters.'));
  }

  const pick = (key, options) => {
    const sel = h('select', { onchange: () => { st[key] = sel.value; render(); } },
      options.map(([value, label]) => h('option', { value }, label)));
    return sel;
  };
  const selDataset = pick('dataset', [['', 'Any dataset'], ...Object.entries(DATASETS).map(([k, v]) => [k, `${v} (good or partial)`])]);
  const selNeed = pick('need', [['', 'Anything'], [NO_TRUTH, 'No truth needed'], ...needs.map((n) => [n, cap(n)])]);

  /** Open one technique's row and bring it into view, dropping the filters if they hide it. */
  function show(id) {
    const t = byId.get(id);
    if (!t) return;
    open.add(id);
    if (!matches(t)) { st.dataset = st.need = ''; selDataset.value = selNeed.value = ''; }
    render();
    rows.get(id).scrollIntoView({ block: 'start' });
  }

  const byVerdict = (v) => all.filter((t) => t.shared_errors.verdict === v);
  const chips = (ts) => h('div', { class: 'chips' }, ts.map((t) => jump(t.id, '')));

  root.append(h('div', { class: 'page tech' },
    h('style', {}, CSS),
    h('h1', {}, 'Techniques borrowed from other fields'),
    h('p', {}, 'We have to rank candidate segmentations of an image, and say where each is probably wrong, without the true answer. Other fields have met the same problem: hospitals checking automatic organ outlines, satellite scientists comparing instruments that all have errors, statisticians rating diagnostic tests with no perfect test, and microscopists measuring resolution with no reference.'),
    h('p', {}, `This page lists ${all.length} of their methods and judges each one for our three datasets: what it needs, the assumption that can fail, and roughly how long it takes to build. Fit and effort are our own judgement; the evidence lines say what the papers report.`),
    h('nav', { class: 'chips toc', 'aria-label': 'On this page' }, [['first', 'Try first'], ['combos', 'Combinations'], ['all', `All ${all.length} techniques`], ['checked', 'How this was checked']]
      .map(([id, label]) => h('a', { href: `#/techniques`, onclick: (e) => { e.preventDefault(); document.getElementById(`tech-${id}`).scrollIntoView({ block: 'start' }); } }, label))),
    h('div', { class: 'note' },
      h('p', {}, h('b', {}, 'The test every method has to pass. '), doc.lamella_finding),
      h('p', {}, h('b', {}, `Undermined (${byVerdict('undermined').length})`)), chips(byVerdict('undermined')),
      h('p', {}, h('b', {}, `Weakened (${byVerdict('weakened').length})`)), chips(byVerdict('weakened')),
      h('p', {}, h('b', {}, `Survive (${byVerdict('survives').length}): `), 'everything else, because it judges a mask against the image, against physics or against known answers, not against the other candidates.')),

    h('h2', { id: 'tech-first' }, 'Try these first'),
    h('ol', { class: 'first' }, doc.try_first.map((x) => h('li', {}, jump(x.id), h('p', {}, x.why)))),

    h('h2', { id: 'tech-combos' }, 'Combinations worth building'),
    doc.combinations.map((c) => h('div', { class: 'combo' },
      h('h3', {}, c.name),
      chips(c.ids.map((id) => byId.get(id))),
      h('p', {}, c.why))),

    h('h2', { id: 'tech-all' }, 'All techniques'),
    h('div', { class: 'tools' },
      h('label', {}, 'Fits', selDataset),
      h('label', {}, 'Needs', selNeed),
      count, clear),
    list,

    h('h2', { id: 'tech-checked' }, 'How this was checked'),
    h('p', { class: 'muted' }, doc.how_checked),
  ));

  render();
  if (params[0]) show(params[0]);
  return { route: (p) => p[0] && show(p[0]) };
}

const cap = (s) => s[0].toUpperCase() + s.slice(1);
