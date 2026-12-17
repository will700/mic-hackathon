// Results tab: what we tested, how, and what it means for the product. Pictures from
// workspaces/will/results-figs/make_figs.py (written to web/results/). Numbers from the sweep notes in docs/notes/.
import { h, icon } from '../lib.js';

const CSS = `
.res { max-width: 1040px; }
.res .lede { font-size: 17px; max-width: 62ch; }
.res h2 { margin-top: 44px; font-size: 22px; }
.res .kicker { font-size: 13px; color: var(--muted); margin: 0 0 4px; }

/* what is a technique */
.res .anat { display: grid; grid-template-columns: auto auto minmax(0, 1fr) auto auto; gap: 12px; align-items: center; margin: 16px 0 6px; max-width: 820px; }
.res .anat .ins { display: grid; gap: 6px; }
.res .anat .in { font-size: 13px; padding: 5px 10px; border-radius: 99px; border: 1px solid var(--line); background: var(--surface); white-space: nowrap; }
.res .anat .in.must { border-color: var(--ink); font-weight: 600; }
.res .anat .in small { color: var(--muted); font-weight: 400; }
.res .anat .calc { border: 1.5px solid var(--ink); border-radius: var(--radius); padding: 12px 14px; background: var(--surface); }
.res .anat .calc b { display: block; }
.res .anat .calc span { font-size: 13px; color: var(--muted); }
.res .anat .num { font-size: 30px; font-weight: 600; font-variant-numeric: tabular-nums; text-align: center; line-height: 1; }
.res .anat .num small { display: block; font-size: 12px; font-weight: 400; color: var(--muted); margin-top: 4px; }
.res .anat .ar { color: var(--muted); font-size: 22px; }
.res .ex { display: grid; grid-template-columns: 9.5em repeat(4, minmax(0, 92px)); gap: 6px 10px; align-items: center; margin-top: 14px; }
.res .ex .cand { text-align: center; font-size: 13px; align-self: start; }
.res .ex .cand img { width: 100%; border-radius: 4px; display: block; margin-bottom: 4px; }
.res .ex .tag.truth { font-size: 11px; padding: 0 5px; }
.res [hidden] { display: none !important; }
.res .ex .rl { font-size: 14px; font-weight: 600; }
.res .ex .rl small { display: block; font-weight: 400; font-size: 12px; color: var(--muted); }
.res .ex .v { text-align: center; font-variant-numeric: tabular-nums; font-size: 15px; padding: 5px 0; border-radius: var(--radius); }
.res .ex .v.top { background: var(--ink); color: var(--surface); font-weight: 600; }
.res .ex .hint { grid-column: 1 / -1; font-size: 12px; color: var(--muted); }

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

/* headline jobs + harsh yardstick */
.res .jobsnum { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 12px; }
.res .jobsnum > div { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 16px; }
.res .jobsnum .big { font-size: 30px; font-weight: 600; line-height: 1; font-variant-numeric: tabular-nums; }
.res .jobsnum .big small { font-size: 14px; font-weight: 500; color: var(--muted); margin-left: 6px; }
.res .jobsnum p { margin: 6px 0 0; font-size: 13px; color: var(--muted); }
.res .jobsnum p b { color: var(--ink); font-weight: 600; }
.res .harsh { margin-top: 14px; padding: 12px 14px; border-left: 3px solid #c9a227; background: var(--surface); max-width: 86ch; font-size: 14px; }
.res .harsh p { margin: 0 0 6px; }
.res .harsh p:last-child { margin: 0; }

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

/* chains */
.res .chains { display: grid; gap: 8px; margin-top: 12px; max-width: 900px; }
.res .chain { display: grid; grid-template-columns: auto auto auto auto minmax(0, 1fr) auto; gap: 8px; align-items: center; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; }
.res .pl { font-size: 13px; font-weight: 600; padding: 3px 10px; border-radius: 99px; border: 1.5px solid var(--ink); white-space: nowrap; }
.res .pl.plus { border-style: dashed; }
.res .verb { font-size: 12px; color: var(--muted); white-space: nowrap; }
.res .chain .why { font-size: 13px; color: var(--muted); }
.res .chain .res-n { font-size: 18px; font-weight: 600; font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
.res .chain .res-n small { display: block; font-size: 11px; font-weight: 400; color: var(--muted); }
.res .switch { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px; margin-top: 12px; max-width: 900px; }
.res .switch > div { border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; background: var(--surface); }
.res .switch .if { font-size: 13px; color: var(--muted); margin-bottom: 6px; }
.res .switch .then { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; font-size: 13px; }
.res .warn { margin-top: 12px; font-size: 14px; max-width: 80ch; padding: 10px 12px; border-left: 3px solid var(--bad); background: var(--surface); }

/* takeaways */
.res .jobs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 12px; }
.res .job { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px 14px; }
.res .job b { display: block; margin-bottom: 4px; }
.res .job p { margin: 0; font-size: 14px; }
.res .chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.res .chips span { font-size: 13px; padding: 3px 9px; border-radius: 99px; border: 1px solid var(--line); background: var(--surface); text-decoration: line-through; color: var(--muted); }
.res .src { font-size: 12px; color: var(--muted); margin-top: 36px; }

/* all tests */
.res .alltools { display: flex; flex-wrap: wrap; gap: 8px 16px; align-items: center; margin: 12px 0 6px; }
.res .alltools .count { font-size: 13px; color: var(--muted); }
.res .grp { margin-top: 18px; }
.res .grp h3 { font-size: 14px; margin: 0 0 4px; color: var(--muted); font-weight: 500; }
.res details.t { border-top: 1px solid var(--line); }
.res .grp details.t:last-child { border-bottom: 1px solid var(--line); }
.res details.t > summary { display: grid; grid-template-columns: 14px minmax(0, 1fr) minmax(60px, 160px) 3.6em 10px; gap: 10px; align-items: center; padding: 9px 0; min-height: 44px; cursor: pointer; list-style: none; font-size: 14px; }
.res details.t > summary::-webkit-details-marker { display: none; }
.res details.t > summary > .icon { color: var(--muted); transition: transform .15s; }
.res details.t[open] > summary > .icon { transform: rotate(90deg); }
.res details.t > summary:hover .nm b { text-decoration: underline; }
.res details.t .nm b { font-weight: 500; }
.res details.t .nm small { display: block; color: var(--muted); font-size: 12px; }
.res details.t .mini { position: relative; height: 8px; background: var(--bg); border-radius: 2px; box-shadow: inset 0 0 0 1px var(--line); }
.res details.t .mini i { position: absolute; top: 0; bottom: 0; border-radius: 2px; background: var(--ink); }
.res details.t .mini .z { position: absolute; top: -3px; bottom: -3px; width: 1px; background: var(--muted); }
.res details.t .mini .c { position: absolute; top: -3px; bottom: -3px; border-left: 1.5px dashed var(--bad); }
.res details.t .sc { text-align: right; font-variant-numeric: tabular-nums; }
.res .vd { width: 10px; height: 10px; border-radius: 50%; }
/* every experiment */
.res .exp details.t > summary { grid-template-columns: 14px 4.2em minmax(0, 1fr) auto 10px; }
.res .exp .when { font-size: 12px; color: var(--muted); font-variant-numeric: tabular-nums; }
.res .exp .dsc { font-size: 11px; padding: 1px 7px; border-radius: 99px; border: 1px solid var(--line); color: var(--muted); white-space: nowrap; }
.res .exp .tb p { margin: 6px 0; }
.res .exp .vd.started, .res .exp .vd.info { background: var(--line); }
@media (max-width: 560px) { .res .exp details.t > summary { grid-template-columns: 14px 3.4em minmax(0, 1fr) 10px; } .res .exp .dsc { display: none; } }
.res .vd.works { background: var(--good); } .res .vd.weak { background: #c9a227; } .res .vd.fails { background: var(--bad); }
.res .tb { padding: 2px 0 16px 24px; font-size: 14px; max-width: 86ch; }
.res .tb p { margin: 0 0 6px; }
.res .tb .how { color: var(--muted); font-size: 13px; }
.res .tb dl { display: grid; grid-template-columns: 15em minmax(0, 1fr); gap: 4px 14px; margin: 8px 0; font-size: 13px; }
.res .tb dt { color: var(--muted); }
.res .tb dd { margin: 0; }
.res .tb code { font-size: 12px; color: var(--muted); }
.res .fakebar { display: grid; grid-template-columns: 6.5em minmax(0, 220px) 3em; gap: 8px; align-items: center; font-size: 12px; color: var(--muted); }
@media (max-width: 760px) {
  .res details.t > summary { grid-template-columns: 14px minmax(0, 1fr) 3.4em 10px; }
  .res details.t > summary .mini { display: none; }
  .res .tb { padding-left: 0; }
  .res .tb dl { grid-template-columns: 1fr; gap: 0; }
  .res .tb dt { margin-top: 6px; }
}

@media (max-width: 760px) {
  .res .chain { grid-template-columns: auto auto auto; justify-content: start; }
  .res .chain > span:nth-child(4) { display: none; }
  .res .chain .why { grid-column: 1 / -1; }
  .res .chain .res-n { grid-column: 1 / -1; text-align: left; }
  .res .switch { grid-template-columns: 1fr; }
  .res .anat { grid-template-columns: minmax(0, 1fr); justify-items: start; }
  .res .anat > * { max-width: 100%; }
  .res .ex .cw { display: none; }
  .res .anat .ar { transform: rotate(90deg); justify-self: center; }
  .res .anat .ins { display: flex; flex-wrap: wrap; gap: 4px; }
  .res .anat .num { justify-self: center; }
  .res .ex { grid-template-columns: 6.2em repeat(4, minmax(0, 1fr)); gap: 4px 6px; }
  .res .pipe { grid-template-columns: 1fr; }
  .res .pipe .arrow { transform: rotate(90deg); justify-self: center; line-height: 1; }
  .res .steps, .res .jobs, .res .ds, .res .read, .res .jobsnum { grid-template-columns: 1fr; }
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

const DS = { fibsem: 'Lamella', fibsem_mat: 'Lamella per material', cryoet: 'Vesicles', placenta: 'Placenta', overnight: 'Real model masks (overnight)', dayrun: 'One given mask, ML checks (day run)' };
const PILLARS = ['Image fit', 'Physics', 'Disagreement', 'Learned or combined'];

/** Every experiment any of us ran, newest first, from results/experiments.json (workspaces/will/results-figs/make_experiments.py). */
function allExperiments(exps) {
  const st = { f: 'all' };
  const F = { all: 'All', kept: 'Kept', dropped: 'Dropped' };
  const list = h('div', { class: 'exp' });
  const VD = { kept: 'works', dropped: 'fails', started: 'started', info: 'info' };
  const day = (d) => (d === '2026-12-15' ? '15 Dec' : d === '2026-12-16' ? '16 Dec' : d === '2026-12-17' ? '17 Dec' : d);
  const btns = Object.entries(F).map(([k, label]) => h('button', { class: 'btn', 'aria-pressed': String(k === st.f),
    onclick: () => { st.f = k; btns.forEach((b, i) => b.setAttribute('aria-pressed', String(Object.keys(F)[i] === k))); draw(); } },
    `${label} (${k === 'all' ? exps.length : exps.filter((e) => e.status === k).length})`));
  const row = (e) => h('details', { class: 't' },
    h('summary', {}, icon('next', 14),
      h('span', { class: 'when' }, e.time),
      h('span', { class: 'nm' }, h('b', {}, e.name), h('small', {}, e.why)),
      h('span', { class: 'dsc' }, e.ds),
      h('span', { class: `vd ${VD[e.status] || 'info'}`, title: e.status, 'aria-label': e.status })),
    h('div', { class: 'tb' },
      h('p', {}, h('b', {}, 'Result: '), e.result),
      h('p', { class: 'how' }, h('b', {}, 'Who: '), e.who, ' · ', h('b', {}, 'Status: '), e.status),
      h('code', {}, e.source)));
  function draw() {
    const mine = exps.filter((e) => st.f === 'all' || e.status === st.f).slice().reverse();
    const groups = [];
    for (const e of mine) {
      const key = `${day(e.date)} · ${e.who}`;
      if (!groups.length || groups[groups.length - 1].key !== key) groups.push({ key, items: [] });
      groups[groups.length - 1].items.push(e);
    }
    list.replaceChildren(...groups.map((g) => h('section', { class: 'grp' }, h('h3', {}, `${g.key} · ${g.items.length}`), g.items.map(row))));
  }
  draw();
  return [h('div', { class: 'alltools' }, h('div', { class: 'choice' }, btns),
    h('span', { class: 'count' }, 'Newest first. Dot: green kept, red dropped, grey a job starting. Tap a row for the result and where it lives.')), list];
}

/** Every test we ran, per dataset, grouped by pillar; each row opens to a full explanation. */
function allTests(tests) {
  const st = { ds: 'fibsem' };
  const list = h('div', {});
  const count = h('span', { class: 'count' });
  const btns = Object.entries(DS).map(([k, label]) => h('button', { class: 'btn', 'aria-pressed': String(k === st.ds),
    onclick: () => { st.ds = k; btns.forEach((b, i) => b.setAttribute('aria-pressed', String(Object.keys(DS)[i] === k))); draw(); } },
    `${label} (${tests.filter((t) => t.ds === k).length})`));
  const pct = (t) => t.unit === '%';
  const pos = (t, v) => (pct(t) ? v / 70 : (v + 0.5) / 1.5) * 100;     // % on 0..70, rho on -0.5..1
  const fmt = (t, v) => (v == null ? 'n/a' : pct(t) ? `${v}%` : t.unit === 'auc' ? v.toFixed(2) : (v < 0 ? '−' : '') + Math.abs(v).toFixed(2));
  const mini = (t, v) => {
    const z = pct(t) ? 0 : pos(t, 0), b = Math.max(0, Math.min(100, pos(t, v)));
    return h('span', { class: 'mini', 'aria-hidden': 'true' },
      !pct(t) && h('span', { class: 'z', style: { left: `${z}%` } }),
      h('i', { style: { left: `${Math.min(z, b)}%`, width: `${Math.max(Math.abs(b - z), 1)}%` } }),
      pct(t) && h('span', { class: 'c', style: { left: `${pos(t, t.chance ?? 25)}%` } }));
  };
  const row = (t) => h('details', { class: 't' },
    h('summary', {}, icon('next', 14),
      h('span', { class: 'nm' }, h('b', {}, t.name), h('small', {}, t.what)),
      mini(t, t.score),
      h('span', { class: 'sc' }, fmt(t, t.score)),
      h('span', { class: `vd ${t.verdict}`, title: t.verdict, 'aria-label': t.verdict })),
    h('div', { class: 'tb' },
      h('p', {}, h('b', {}, 'What it asks: '), t.what),
      h('p', { class: 'how' }, h('b', {}, 'How: '), t.how),
      t.fake != null && h('div', {},
        h('div', { class: 'fakebar' }, 'Fake damage', mini(t, t.fake), fmt(t, t.fake)),
        h('div', { class: 'fakebar' }, 'Real answers', mini(t, t.score), fmt(t, t.score))),
      h('dl', {}, t.detail.flatMap(([a, b]) => [h('dt', {}, a), h('dd', {}, b)])),
      h('code', {}, t.code)));
  function draw() {
    const mine = tests.filter((t) => t.ds === st.ds);
    count.textContent = st.ds === 'fibsem' ? 'Score: how often it finds the corrected mask (dashed: chance)'
      : st.ds === 'fibsem_mat' ? 'Score: how often it flags the worst of the 3 model masks, mean of Pt, lamella and vacuum (dashed: chance)'
      : st.ds === 'overnight' ? 'Score: AUROC for spotting the worst quarter of masks from real models, mean of lamella, vesicles and placenta (0.5 = coin flip)'
      : st.ds === 'dayrun' ? 'Score: AUROC for spotting the worst quarter of the masks we were given, one at a time, mean of lamella, vesicles and placenta (0.5 = coin flip)'
      : 'Score: rank correlation with the true quality on the labelled volumes';
    list.replaceChildren(...PILLARS.map((p) => {
      const ts = mine.filter((t) => t.pillar === p).sort((a, b) => (b.score ?? -9) - (a.score ?? -9));
      return ts.length ? h('section', { class: 'grp' }, h('h3', {}, `${p} · ${ts.length}`), ts.map(row)) : null;
    }).filter(Boolean));
  }
  draw();
  return [h('div', { class: 'alltools' }, h('div', { class: 'choice' }, btns), count), list];
}

/** The worked example: three techniques score the four candidates of one lamella image. */
function technique(ex) {
  if (!ex) return null;
  const C = ex.candidates;
  const ROWS = [
    ['Image fit', 'does it match the picture?', 'fit', (v) => v.toFixed(2), 'max'],
    ['Agreement', '% pixels shared with the others', 'agree', (v) => `${v.toFixed(2)}%`, 'max'],
    ['Pieces', 'regions in the mask, fewer is better', 'pieces', (v) => String(v), 'min'],
  ];
  const tags = C.map((c) => h('span', { class: 'tag truth', hidden: true }, 'human-corrected'));
  const reveal = h('button', { class: 'btn', onclick: () => { tags.forEach((t, i) => (t.hidden = C[i].who !== 'proofread')); reveal.hidden = true; } }, 'Show which one a person corrected');
  return h('div', {},
    h('div', { class: 'ex' },
      h('span'),
      C.map((c, i) => h('div', { class: 'cand' }, h('img', { src: `results/${c.img}.webp`, alt: `Candidate ${c.slot}`, loading: 'lazy' }), h('span', { class: 'cw' }, 'Candidate '), c.slot, h('br'), tags[i])),
      ROWS.flatMap(([name, sub, k, fmt, best]) => {
        const vals = C.map((c) => c[k]); const top = best === 'max' ? Math.max(...vals) : Math.min(...vals);
        return [h('div', { class: 'rl' }, name, h('small', {}, sub)), ...vals.map((v) => h('div', { class: `v${v === top ? ' top' : ''}` }, fmt(v)))];
      }),
      h('div', { class: 'hint' }, 'Dark cell: the candidate that technique would pick. Crops of lamella image ', ex.image.replace('img_', ''), '; outline: where the candidates disagree.')),
    h('div', { class: 'tools' }, reveal));
}

export async function mount(root) {
  const ex = await fetch('results/example.json').then((r) => (r.ok ? r.json() : null)).catch(() => null);
  const exps = await fetch('results/experiments.json').then((r) => (r.ok ? r.json() : { experiments: [] })).then((d) => d.experiments).catch(() => []);
  const tests = await fetch('results/tests.json').then((r) => (r.ok ? r.json() : { tests: [] })).then((d) => d.tests).catch(() => []);
  root.append(h('div', { class: 'page res' },
    h('style', {}, CSS),
    h('p', { class: 'kicker' }, 'Results, 15 Dec'),
    h('h1', {}, 'Which techniques actually work?'),
    h('p', { class: 'lede' }, 'Our tool has to say how good a segmentation is when nobody knows the right answer. It does that with techniques. We tested ', h('a', { href: '#/results', onclick: (e) => { e.preventDefault(); document.getElementById('res-all').scrollIntoView({ block: 'start' }); } }, `${tests.length} techniques`), ' in ', h('a', { href: '#/results', onclick: (e) => { e.preventDefault(); document.getElementById('res-exp').scrollIntoView({ block: 'start' }); } }, `${exps.length} experiments`), '.'),

    h('h2', {}, 'What is a technique?'),
    h('p', {}, 'A small calculation that looks at one candidate mask and gives back one number: how good this mask looks. It never sees the right answer. Other notes call it a check or a signal.'),
    h('div', { class: 'anat' },
      h('div', { class: 'ins' },
        h('span', { class: 'in must' }, 'One mask'),
        h('span', { class: 'in' }, '+ the image ', h('small', {}, 'sometimes')),
        h('span', { class: 'in' }, '+ the other masks ', h('small', {}, 'sometimes'))),
      h('span', { class: 'ar' }, '→'),
      h('div', { class: 'calc' }, h('b', {}, 'A question, as a calculation'), h('span', {}, 'e.g. "is the lamella one smooth slab?" or "does each label match the grey level under it?"')),
      h('span', { class: 'ar' }, '→'),
      h('div', { class: 'num' }, '0.82', h('small', {}, 'one score per mask'))),
    h('p', { style: { marginTop: '18px' } }, h('b', {}, 'Example. '), 'One lamella image has 4 candidate masks. Three techniques score each of them:'),
    technique(ex),
    h('p', {}, 'Each technique picks a different candidate, and one image proves nothing. So we run every technique on all 132 lamella images and count how often its pick is the one a person corrected. That count is the score below: image fit gets it right 60% of the time, agreement 30%, random guessing 25%. That is a harsh test, explained below.'),
    h('p', {}, h('b', {}, 'Techniques that ask the same kind of question form a pillar. '), 'The tool combines three pillars:'),

    h('div', { class: 'pipe' },
      h('div', { class: 'box' }, h('b', {}, 'In'), h('p', {}, 'An image or volume, plus one or more candidate masks')),
      h('div', { class: 'arrow' }, '→'),
      h('div', { class: 'pillars' },
        h('div', { class: 'pillar' }, 'Image fit', h('span', {}, 'does the mask match the picture? e.g. is everything labelled lamella lamella-grey?')),
        h('div', { class: 'pillar' }, 'Physics', h('span', {}, 'does it look like the real object? e.g. one slab, round shells, even membranes')),
        h('div', { class: 'pillar' }, 'Disagreement', h('span', {}, 'do the other masks say the same? e.g. overlap with the rest, odd one out'))),
      h('div', { class: 'arrow' }, '→'),
      h('div', { class: 'box' }, h('b', {}, 'Out'), h('p', {}, 'Score and rank per mask, a map of likely errors, and accept / review / reject'))),
    h('p', { class: 'here' }, 'This page answers: which techniques belong in each pillar?'),

    // ---- how
    h('h2', {}, 'How we tested'),
    h('div', { class: 'steps' },
      h('div', { class: 'step' }, h('span', { class: 'n' }, '1'), h('p', {}, h('b', {}, 'Score every candidate blind. '), 'Each technique gives one number per mask without seeing the answer.')),
      h('div', { class: 'step' }, h('span', { class: 'n' }, '2'), h('p', {}, h('b', {}, 'Rehearse on fake damage. '), 'Break good masks on purpose (thin, holes, specks) and see if the technique notices.')),
      h('div', { class: 'step' }, h('span', { class: 'n' }, '3'), h('p', {}, h('b', {}, 'Check against real answers. '), 'Lamella: is the top pick the human-corrected mask? (132 images). 3D: does the ranking match the true score? (7 volumes)'))),

    // ---- headline: the jobs the tool does
    h('h2', {}, 'What the tool can already do'),
    h('div', { class: 'jobsnum' },
      h('div', {}, h('div', { class: 'big' }, '0.93', h('small', {}, 'AUROC')), h('p', {}, h('b', {}, 'Spots bad lamella masks. '), '0.84 from a single mask, where the image alone gives 0.73: part of it is spotting hard images. 1 = perfect, 0.5 = coin flip.')),
      h('div', {}, h('div', { class: 'big' }, '57%', h('small', {}, 'vs 18% random')), h('p', {}, h('b', {}, 'Of wrong lamella pixels caught '), 'by reviewing the worst 20% of masks first. Rule picked after a look, so slightly optimistic.')),
      h('div', {}, h('div', { class: 'big' }, '0.89–0.93', h('small', {}, '±0.1')), h('p', {}, h('b', {}, 'Ranks 3D candidates. '), 'Only 7 labelled volumes, and their candidates are the answer with planted damage, so voting wins by construction. Real model masks are the real test.'))),
    h('div', { class: 'harsh' },
      h('p', {}, h('b', {}, 'Finding the corrected lamella mask is our harshest yardstick. '), 'The model masks already match it on 99.7% of pixels. The best model differs from it by a median of 0.18% of pixels, and by under 0.1% in 27 of 132 images: a few border pixels. Picking it out is close to impossible, so 60% (50% counting each milling sequence once) against 25% by chance is a strong result, not a weak one.'),
      h('p', {}, 'We report it because it is the only lamella test with a known right answer. The jobs the tool is for are above.')),

    // ---- scoreboard: one row per expected output of the challenge
    h('h2', {}, 'Scoreboard: the four things the organisers ask for'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), 'judge version 5 and the checks behind it, on the masks we were given, against real answers: 132 lamella images, 5 vesicle volumes, 2 placenta volumes. Anything else is marked.'),
    h('div', { class: 'board' },
      h('span'), ['Lamella', 'Vesicles', 'Placenta'].map((d) => h('div', { class: 'hd' }, d)),
      h('div', { class: 'rowh' }, '1. Quality score', h('span', {}, 'spots bad masks (AUROC, 0.5 = luck)')),
      cell('win', '0.93', 'from 3 model masks, by agreement. One mask: 0.84 (image alone: 0.73)'),
      cell('win', '0.94–0.98', 'by agreement, on masks from models we trained (answer = vote)'),
      cell('win', '0.94–0.98', 'as vesicles. Another microscope, real answers: 0.97'),
      h('div', { class: 'rowh' }, '2. Ranking', h('span', {}, '3D: order, 1 = perfect, 0 = luck. This is what gets scored')),
      cell('win', '60%', 'corrected mask first: harsh test (luck 25%; 50% per sequence)'),
      cell('win', '0.89', 'order of all 8 masks (5 volumes, ±0.1). One mask: 0.66'),
      cell('win', '0.93', 'order of all 10 masks (2 volumes). One mask: 0.95'),
      h('div', { class: 'rowh' }, '3. Error maps', h('span', {}, 'wrong pixels inside the first 10% of area marked')),
      cell('win', '63%', 'random places near borders: 15%'),
      cell('win', '58%', 'random: 17%. Names the mistake right for 9 in 10 masks'),
      cell('weak', '23%', 'random: 10%. Names the kind of damage for 19 of 20 masks'),
      h('div', { class: 'rowh' }, '4. Review queue', h('span', {}, 'accepted with nobody looking, and how many of those are bad')),
      cell('win', '68%', 'of model masks accepted, 5.9% of them bad. Rejects are bad 87% of the time'),
      cell('weak', '97%', 'first-ranked mask accepted in a test, none bad (42 volumes, answer = vote). Today: all 3D goes to Review'),
      cell('weak', '92%', 'first-ranked mask accepted in a test, none bad (16 volumes, answer = vote). Today: all 3D goes to Review')),
    h('div', { class: 'legend' },
      h('span', {}, h('i', { style: { background: 'var(--good)' } }), 'works'),
      h('span', {}, h('i', { style: { background: '#c9a227' } }), 'weak, or tested but not in the judge yet'),
      h('span', {}, 'Maps (row 3) were measured on masks from models we trained.')),
    h('div', { class: 'read' },
      h('div', {}, h('b', {}, 'AUROC'), ' The chance that a bad mask gets a worse score than a good one. 1 = perfect, 0.5 = coin flip.'),
      h('div', {}, h('b', {}, 'Order'), ' Does our order of a volume\'s masks match their true quality? 1 = perfect, 0 = random. The 3D task is scored on this.'),
      h('div', {}, h('b', {}, '60%'), ' How often the top pick of the 4 lamella masks is the human-corrected one. Picking at random gets 25%.')),
    h('div', { class: 'harsh' },
      h('p', {}, h('b', {}, 'Read the 3D numbers with care. '), 'Only 7 volumes have an answer, and their masks are the answer with planted damage, so voting wins partly by construction. Where the answer is the vote of the masks, numbers are optimistic.')),

    // ---- lamella
    h('h2', {}, 'Lamella'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), '38 techniques on 132 electron-microscope images. Each image has 4 candidates: 3 models and 1 a person corrected. The test: can a technique find the corrected one without being told?'),
    h('div', { class: 'ds' },
      h('div', { class: 'figs', style: { gridTemplateColumns: 'repeat(3, 1fr)' } },
        fig('lamella_image', ['Image. ', h('b', {}, 'Outlined:'), ' the disputed strip']),
        fig('lamella_agree', [h('b', {}, 'Agreement picks this one.'), ' It calls the strip lamella (green).']),
        fig('lamella_fit', [h('b', {}, 'Image fit picks this one.'), ' It is the human-corrected mask.'])),
      h('div', {},
        h('p', { class: 'verdict' }, 'The picture wins, voting loses.'),
        h('p', {}, 'The corrected mask is one model\'s output, hand-edited. The models share mistakes, so they outvote the fix.'),
        h('p', { class: 'metric' }, 'How often the top pick is the corrected mask (dashed: chance). A harsh test: the masks differ by about 0.2% of pixels. About 42 milling sequences, so gaps under 10 points are noise: the trained mix is no better than image fit.'),
        bars([
          ['Trained mix', 64.4], ['Image fit, short border', 60.6], ['Image fit, plain', 58.3], ['Least vacuum', 47.0], ['Smooth boundary', 45.5],
          ['Agreement', 30.3, true], ['DINOv2', 17, true], ['Edge strength', 15.9, true],
        ], { max: 70, ref: 25 }))),

    // ---- lamella, one material at a time
    h('h2', {}, 'Lamella, one material at a time'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), '15 techniques that each see one mask, on the same 132 images. Fred\'s question: for each material (Pt, lamella, cracks, vacuum), which of the 3 model masks got it most wrong? A job the tool needs: say not just "this mask is bad" but "its vacuum is bad".'),
    h('div', { class: 'ds' },
      h('div', { class: 'figs', style: { gridTemplateColumns: 'repeat(3, 1fr)' } },
        fig('mat_image', ['Image 155. ', h('b', {}, 'The slab\'s top is dim lamella.')]),
        fig('mat_model3', [h('b', {}, 'model_3 calls it vacuum.'), ' Its border crosses flat grey: edge score 0.33']),
        fig('mat_proof', [h('b', {}, 'Corrected mask'), ' (blue). Its border sits on edges: 0.44'])),
      h('div', {},
        h('p', { class: 'verdict' }, 'Thin-border edges find the bad material.'),
        h('p', {}, 'A border that runs across flat grey is in the wrong place. Measured on a 1 to 3 px band at full resolution, this flags the worst mask for vacuum and lamella far more often than always blaming the model that is usually worst. It catches 31 of the 39 large failures (12 milling sequences), including every dim-lamella image like this one, though always blaming model_3 catches 35. It ranks the 3 masks of one image, so it needs more than one mask.'),
        h('p', { class: 'metric' }, 'How often it flags the worst of the 3 model masks (dashed: chance 33%). Grey: always blame the usually-worst model. Settings chosen on other folds.'),
        bars([
          ['Edges: vacuum', 89], ['Usual worst: vacuum', 72, true], ['Edges: lamella', 78], ['Usual worst: lamella', 66, true],
          ['Edges: Pt', 62], ['Usual worst: Pt', 59, true], ['Edges: cracks', 43], ['Image fit (own labels)', 38, true], ['Physics', 45, true],
        ], { max: 100, ref: 33 }),
        h('p', { class: 'metric', style: { marginTop: '8px' } }, 'Edges failed the harsh whole-mask test above (16%): the corrected mask differs by a few border pixels. Per material it is the best one-mask technique we have. Levelling the image changes nothing.'))),

    // ---- vesicles
    h('h2', {}, 'Vesicles'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), '34 techniques on 3D tomograms with 8 candidates each. First rehearsed on 1,890 masks we damaged on purpose, then checked on the 5 tomograms that have the answer.'),
    h('div', { class: 'ds' },
      h('div', { class: 'figs four', style: { gridTemplateColumns: 'repeat(4, 1fr)' } },
        fig('ves_truth', [h('b', {}, 'Answer'), ' (blue)']),
        fig('ves_votes', [h('b', {}, 'All 8 candidates.'), ' Red = most mark it']),
        fig('ves_thin', [h('b', {}, 'A candidate drawn thin')]),
        fig('ves_thick', [h('b', {}, 'A candidate drawn thick')])),
      h('div', {},
        h('p', { class: 'verdict' }, 'Voting wins.'),
        h('p', {}, 'Every tomogram has the same 8 candidates: 4 kinds of damage, each mild and severe. Voting mostly tells mild from severe, so it wins by construction. Fake-damage tests fooled us here: the CNN scored 0.95 on them and 0.34 on real masks.'),
        h('p', { class: 'metric' }, 'Rank correlation with the true score, 5 tomograms (±0.1)'),
        bars([
          ['Agreement', 0.89], ['Membrane thickness', 0.44], ['CNN', 0.34, true], ['Image fit', 0.30, true], ['Closed shells', -0.2, true],
        ], { min: -0.4, max: 1, fmt: rho }))),

    // ---- placenta
    h('h2', {}, 'Placenta'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), '38 techniques on 3D X-ray volumes with 10 candidates each. Rehearsed on damaged masks in 18 volumes, then checked on the 2 that have the answer.'),
    h('div', { class: 'ds' },
      h('div', { class: 'figs', style: { gridTemplateColumns: 'repeat(3, 1fr)' } },
        fig('pla_truth', [h('b', {}, 'Answer'), ' (blue)']),
        fig('pla_strict', [h('b', {}, 'Strict vote'), ' (6 of 10). Red = missed tissue']),
        fig('pla_loose', [h('b', {}, 'Loose vote'), ' (3 of 10). Misses far less'])),
      h('div', {},
        h('p', { class: 'verdict' }, 'A loose vote wins.'),
        h('p', {}, 'The candidates mostly miss tissue, so "marked by at least 3" is closest to the answer. STAPLE, top on fake damage, ranks poorly on the real answers. Only 2 labelled volumes, and "3" was picked with the answer in view.'),
        h('p', { class: 'metric' }, 'Rank correlation with the true score, 2 volumes (very uncertain)'),
        bars([
          ['Loose vote (3 of 9)', 0.975], ['Learned image model (1 seed; 0.5 to 0.96 over 6)', 0.845], ['Mean agreement', 0.76], ['STAPLE', 0.45, true], ['Image fit', 0.15, true], ['Geometry', 0, true],
        ], { min: -0.4, max: 1, fmt: rho }))),

    // ---- overnight, 16 Dec: how the judge should work (docs/notes/2026-12-15-judge-design-decision.md)
    h('h2', {}, 'Overnight: how should the judge combine its checks?'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), '16 checks and 10 ways of combining them, on masks from real models we trained ourselves: 132 lamella images × 11 masks, 65 vesicle and placenta volumes × 11 masks, and 55 tomograms from another microscope with real answers (SynapseNet). Every choice made on some folds and scored on others; then one look at held-back volumes and the labelled ones.'),
    h('div', { class: 'ds' },
      h('div', { class: 'figs', style: { gridTemplateColumns: 'repeat(3, 1fr)' } },
        fig('on_mistakes', [h('b', {}, 'A real model\'s mistakes.'), ' Red: rings drawn on the wrong objects. Blue: a missed vesicle']),
        fig('on_agree', [h('b', {}, 'Where the other masks disagree.'), ' It lights up the same rings']),
        fig('on_synapse', [h('b', {}, 'Another microscope, real answer'), ' (blue). A failed model floods the image'])),
      h('div', {},
        h('p', { class: 'verdict' }, 'Keep it simple: agreement when there are several masks.'),
        h('p', {}, 'With several masks, agreement alone spots bad masks as well as any combination, on held-back volumes and real answers too. With one mask, a plain average of the one-mask checks holds up; a cleverer recipe of 2 to 3 checks won on the folds but not on held-back data. Grouping the checks into the three pillars did no better than random groups (0 of 15 tests). Choosing the check by what the image looks like never helped. Reasons taken from how a mask differs from the vote of the others are right 64 to 100% of the time. One placenta mask cannot be judged yet (2 labelled volumes). On a structure we never designed for (mitochondria, 6 tissues) it drops to about 0.8.'),
        h('p', { class: 'metric' }, 'Spotting the worst quarter of masks on held-back data (AUROC; dashed: coin flip). Sealed: 19 volumes scored against the vote. Real answers: 7 labelled volumes (very uncertain) and 18 SynapseNet volumes.'),
        bars([
          ['Agreement, real answers', 0.98], ['Agreement, SynapseNet', 0.98], ['Agreement, sealed', 0.94],
          ['One mask, sealed', 0.91], ['One mask, SynapseNet', 0.92], ['One mask, mitochondria (new structure)', 0.79, true], ['One mask, real answers', 0.62, true],
          ['Only the image\'s average', 0.75, true],
        ], { min: 0.4, max: 1, ref: 0.5, fmt: (v) => v.toFixed(2) }),
        h('p', { class: 'metric', style: { marginTop: '8px' } }, 'A judge in the app\'s format: workspaces/will/overnight/judge/. Full report at the top of docs/notes/2026-12-15-overnight-plan.md.'))),

    // ---- day run, 16 Dec: checks for one mask (docs/notes/2026-12-16-day-run-ml-checks.md)
    h('h2', {}, 'Day run: one mask needs a reference model'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), 'machine-learning checks for a single mask, on the masks we were given first: ready-made segmenters (SAM2, micro-sam), pretrained image features (SAM2 encoder, DINOv2), reverse classification accuracy, and our own trained models as a reference. Real answers on the 7 labelled volumes, looked at once.'),
    h('div', { class: 'ds' },
      h('div', { class: 'figs', style: { gridTemplateColumns: 'repeat(2, 1fr)' } },
        fig('day_wrong', [h('b', {}, 'One given vesicle mask, against the answer.'), ' Blue: vesicles it missed']),
        fig('day_ref', [h('b', {}, 'Where it differs from our reference model.'), ' The same rings, found without the answer or any other mask'])),
      h('div', {},
        h('p', { class: 'verdict' }, 'For one 3D mask, compare it with a model we trained.'),
        h('p', {}, 'A small 2D network trained on the vote of the given masks of other volumes orders single given masks far better than any one-mask check. One such model is as good as eleven, stable over seeds, and holds on noisy or blurred images. With two masks it picks the better one, where agreement cannot. On placenta, simply preferring the bigger mask does nearly as well, so the proven gain is on vesicles. Its map finds 75% of a vesicle mask\'s wrong voxels in the first 10% of the volume, as well as all the other masks together on real model mistakes; for one lamella mask a lamella reference\'s map finds 80% in 10% of the image. A lab can build its own reference for new data from about 5 volumes that have several masks, no labels needed. With one 3D mask it could even accept about half the masks with 5 to 6% bad (not switched on). Ready-made segmenters and pretrained features catch our own models\' mistakes but not the given masks\'. For ordering one lamella mask nothing beats "few loose pieces".'),
        h('p', { class: 'metric' }, 'Ordering given masks one at a time, real answers (Spearman inside a volume; 5 vesicle and 2 placenta volumes, very uncertain)'),
        bars([
          ['Reference model, placenta', 0.955], ['"Bigger mask is better", placenta', 0.735, true], ['Reference model, vesicles', 0.66], ['"Bigger mask is better", vesicles', 0.15, true], ['Judge v5 one mask, vesicles', 0.27, true], ['Judge v5 one mask, placenta', 0.10, true],
          ['SAM2 / DINOv2 checks, best', 0.60, true], ['Agreement, all 8 vesicle masks (for comparison)', 0.88],
        ], { min: -0.2, max: 1, fmt: (v) => v.toFixed(2) }),
        h('p', { class: 'metric', style: { marginTop: '8px' } }, 'Code and weights: workspaces/will/dayrun/reference/. Brief and every number: docs/notes/2026-12-16-day-run-ml-checks.md.'))),

    // ---- day run, 16 Dec: does the Accept promise hold on real model output? (workspaces/will/dayrun/e22, e23, e26)
    h('h2', {}, 'Day run: does Accept keep its promise on real model masks?'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), 'the judge the app ships, unchanged, on the masks we were given and on masks from our own trained models (real mistakes, not planted damage). Coverage = share accepted; risk = share bad among the accepted. Dots: the balanced setting.'),
    h('div', { class: 'figs', style: { gridTemplateColumns: '1fr', marginBottom: '14px' } },
      fig('day_risk', [h('b', {}, 'Blue: masks we were given. Orange: masks from our own models.'), ' Lamella with 3 masks (the first one); vesicles and placenta with one mask'])),
    h('div', {},
      h('div', {},
        h('p', { class: 'verdict' }, 'Placenta and lamella keep it; vesicles do not.'),
        h('p', {}, 'On the given masks every setting stays under its promise (balanced: 4% bad lamella, 7% vesicles, 3% placenta). On our own models\' placenta masks it accepts 85% with none bad. Lamella turns cautious with worse masks (11% accepted) and never accepts one below 99% of pixels right. Vesicle masks from real models agree with the reference far more than the given ones do, so the same limit accepts 81% with 31% bad; a limit that fixes this accepts none of the given masks. Proposal: vesicles always go to a person.'),
        h('p', { class: 'metric', style: { marginTop: '8px' } }, 'Counted per mask; 14 vesicle and 5 placenta held-back volumes. workspaces/will/dayrun/e22/, e23/, e26/report_risk.md.'))),

    // ---- day run, 16 Dec: one judge for objects we never designed for (workspaces/will/dayrun/e27, e30)
    h('h2', {}, 'Day run: one judge for objects we never designed for'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), 'one function with no settings for the object: agreement when there are 3 or more masks; loose pieces and borders on real edges for 1 or 2; always Review. Unchanged on two outside 3D sets and on nuclei in light microscopy, all with real answers.'),
    h('div', { class: 'ds' },
      h('div', {},
        h('p', { class: 'verdict' }, 'It works on real model output of new objects.'),
        h('p', {}, 'From one mask it spots the worst quarter of masks on vesicles from another microscope (SynapseNet) and on nuclei almost as well as with all the masks. Mitochondria are harder. It is at luck on one of the given 3D masks, whose planted damage keeps clean shapes and borders, so we do not claim it for those.'),
        h('p', { class: 'metric' }, 'Spotting the worst quarter of masks (AUROC; dashed: coin flip). Real answers.'),
        bars([
          ['Nuclei, light microscopy, all 10 masks', 0.88], ['Nuclei, one mask', 0.86],
          ['SynapseNet vesicles, all masks', 0.97], ['SynapseNet vesicles, one mask', 0.91],
          ['Mitochondria, all masks', 0.83], ['Mitochondria, one mask', 0.75],
          ['Given vesicle masks, one mask (planted damage)', 0.49, true],
        ], { min: 0.4, max: 1, ref: 0.5, fmt: (v) => v.toFixed(2) }),
        h('p', { class: 'metric', style: { marginTop: '8px' } }, 'workspaces/will/dayrun/reference/judge_general.py; e27/report_e27.md, e30/report_e30.md. Nuclei: BBBC038 (Data Science Bowl 2018, CC0), 120 images, candidates from thresholds and Cellpose.'))),

    // ---- day run, 16 Dec evening: judge v6 with a few 3D masks (workspaces/will/dayrun/e41, e44, e46, e47, e48)
    h('h2', {}, 'Day run: judge v6 with a few 3D masks'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), 'judge v6 unchanged against Fred\'s rule for 3 to 5 masks (the average of a mask\'s rank by our reference model and by its median overlap with the others), on random draws from the given masks of 58 volumes; the same with our own models\' masks; STAPLE on real labels for two outside objects; a mask sent twice.'),
    h('div', {},
      h('div', {},
        h('p', { class: 'verdict' }, 'With 3 to 5 masks, Fred\'s rule orders better; with 5 vesicle masks, much better.'),
        h('p', {}, 'v6 switches vesicles to STAPLE at 5 masks. On the given masks, made by damaging the answer, STAPLE then orders worse than plain overlap; from 7 masks it is best, so our 8-mask submission is unaffected. On real model output STAPLE is right from 5 masks (SynapseNet and mitochondria, real labels), and Fred\'s rule is level with it there. Accept keeps its promise with either order (0 to 1.3% bad), and accepts more with Fred\'s. One trap: if a lab sends the same mask twice, STAPLE can put a bad mask first (18% of cases; twice: 49%); judging exact copies once removes it. v6\'s new error map finds wrong voxels as well as the old one.'),
        h('p', { class: 'metric' }, 'Ordering 5 given vesicle masks (Spearman inside a draw, 42 volumes, truth = vote of the given masks left out)'),
        bars([
          ['Fred\'s rule (reference + overlap ranks)', 0.59], ['Reference model alone', 0.60], ['v6 now (STAPLE)', 0.13, true], ['Median overlap (v6 for 3 to 4 masks)', 0.57],
        ], { min: 0, max: 1, fmt: (v) => v.toFixed(2) }),
        h('p', { class: 'metric', style: { marginTop: '8px' } }, 'Real labels, 5 vesicle volumes: Fred\'s rule 0.72, v6 0.44. workspaces/will/dayrun/e41/report_e41.md, e44/, e46/, e47/, e48/.'))),

    // ---- day run, 16 Dec evening: judge v6's lamella numbers rechecked (workspaces/will/dayrun/e49, e51, e52)
    h('h2', {}, 'Day run: judge v6\'s lamella numbers, rechecked'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), 'judge v6 unchanged, by a second agent, on the 132 dev images: one given model mask at a time, pairs of them, and the 16-bit images, with the settings v6 chose varied or fitted again in folds.'),
    h('div', {},
      h('div', {},
        h('p', { class: 'verdict' }, 'v6\'s lamella claims hold, and beat our earlier checks.'),
        h('p', {}, 'With one mask, v6\'s five shape and edge features spot the worst quarter better than "few loose pieces" (0.89 with its scales fitted in folds). With two masks it picks the better one 78% of the time per milling sequence. On 16-bit images it finds the corrected mask far above luck for every setting of its one tuned number, but only 6 sequences stand behind that, so the range is wide.'),
        h('p', { class: 'metric' }, 'Lamella, given masks (luck: 0.50 for one and two masks, 0.25 for the corrected mask first)'),
        bars([
          ['One mask, spot the worst quarter: v6 (AUROC)', 0.888], ['One mask: few loose pieces (earlier best)', 0.837, true],
          ['Two masks, better one first: v6 (per sequence)', 0.78], ['Two masks: borders on real edges (earlier)', 0.735, true],
          ['16-bit, corrected mask first: v6 (per sequence, 37 to 98%)', 0.704], ['16-bit: judge v5', 0.241, true],
        ], { min: 0, max: 1, fmt: (v) => v.toFixed(2) }),
        h('p', { class: 'metric', style: { marginTop: '8px' } }, 'workspaces/will/dayrun/e49/, e51/, e52/ (reports with intervals).'))),

    // ---- night 2, 16-17 Dec: closed loop and judge v7 candidate (docs/notes/2026-12-16-overnight-plan-night-2.md)
    h('h2', {}, 'Night 2: does picking by the judge retrain a model faster?'),
    h('p', { class: 'what' }, h('b', {}, 'Tested: '), 'a model is trained, then K more images are corrected and added, chosen by the judge without labels, at random, in arrival order, or by their true error (oracle). Lamella: 5 folds of milling sequences × 3 seeds at K = 3, 5, 10, then × 5 seeds at K = 3, 5, 10, 15, 20. Cryo-ET vesicles: SynapseNet, 18 test tomograms with real labels. Mitochondria: MitoEM, 8 held-out volumes. Also error maps without model files, a judge v7 candidate, and judge100 on masks from our own models.'),
    h('div', { class: 'figs', style: { gridTemplateColumns: '1fr', marginBottom: '14px' } },
      fig('n2_loop_syn', [h('b', {}, 'Vesicles: the label-free pick finds the tomograms the model cannot do,'), ' and fixes them; elsewhere it is level with random']),
      fig('n2_loop_curve', [h('b', {}, 'Lamella, 25 runs per budget: the judge\'s picks beat random from 5 images up;'), ' not at 3, and the truly worst images (grey) do not at 10']),
      fig('n2_loop_lam', [h('b', {}, 'Lamella, first run: with 10 images the judge\'s picks beat random;'), ' with 3 or 5, not clearly'])),
    h('div', {},
      h('div', {},
        h('p', { class: 'verdict' }, 'It helps, modestly and repeatably: on lamella from 5 corrected images up, and on vesicles where the model fails outright. Not with 3 lamella images.'),
        h('p', {}, 'Vesicles: picking the 3 tomograms where three models agree least gives the same picks as the oracle and lifts Dice from 0.63 to 0.74 (random 0.65); all of it comes from 3 tomograms of a kind the model could not do, so the interval still touches zero. Lamella: correcting the 10 images the judge rates worst, spread over different scenes, leaves 3.38% wrong pixels against 4.32% for random (interval clear of zero); with 3 or 5 images no pick is clearly better, and at 5 even the oracle loses to random, so that first lamella run fails its own sanity check. A second lamella run, 5 folds × 5 seeds, repeats the win: 0.70, 0.53 and 0.47 points fewer wrong pixels than random at 10, 15 and 20 images, every interval clear of zero, ahead in 21 or 22 of 25 runs; run the same way at 5 images it is 0.66 points (interval clear of zero), at 3 images nothing clear. On mitochondria, a structure the judge was not built for, the pick points the same way (+0.03 Dice at 5 volumes) but the interval crosses zero. judge100, the learned lamella pick, loses its lead on masks from our own models: the corrected mask first 73% against v6\'s 79% per sequence. Error maps without model files: for one lamella mask the right place is in the top 3 for 47% of masks (was 10%); for three masks 70% of wrong pixels sit in the top 10% (was 61%). The weightless 3D orders and the vesicle physics checks failed on the real labels.'),
        h('p', { class: 'metric' }, 'Wrong pixels on held-out lamella sequences after correcting 10 images (%, lower is better)'),
        bars([
          ['Worst by judge, diverse scenes', 3.38], ['Worst by judge', 3.55], ['Oracle (true worst)', 3.69], ['Arrival order', 4.05, true], ['Random', 4.32, true], ['No fine-tuning', 5.52, true],
        ], { min: 0, max: 6, fmt: (v) => v.toFixed(2) }),
        h('p', { class: 'metric', style: { marginTop: '8px' } }, 'shared/night2/out_closed_loop_lamella.md, out_closed_loop_lamella_curve.md, out_closed_loop_lamella_curve_small.md, out_closed_loop_synapsenet.md, out_closed_loop_mitoem.md, out_judge100_own_audit.md, out_error_maps_zero_nn.md; judge v7 candidate: shared/night2/judge_v7_zero_nn.py.'))),

    // ---- product meaning
    h('h2', {}, 'What this means for the tool'),
    h('div', { class: 'jobs' },
      h('div', { class: 'job' }, h('b', {}, 'Disagreement ranks'), h('p', {}, 'Best ranker on 3D, and best at spotting bad lamella masks (0.93). Needs several masks.')),
      h('div', { class: 'job' }, h('b', {}, 'Physics flags a lone mask'), h('p', {}, 'For when the user has only one mask. Shown on lamella; nothing strong on 3D yet.')),
      h('div', { class: 'job' }, h('b', {}, 'Image fit catches shared mistakes'), h('p', {}, 'The only technique that sees errors all models make. Finds the corrected lamella mask, and edges show which material a lone mask got wrong.'))),
    h('p', { style: { marginTop: '14px' } }, h('b', {}, 'Lesson: '), 'tests on fake damage picked the wrong winner twice. Only the real answers count.'),

    h('h2', {}, 'Pillars show, chains do the work'),
    h('p', { class: 'what' }, 'Proposal, not agreed yet. The three pillars are what the tool shows a person. They are not walls: our best techniques already pass information from one pillar to another. ', h('b', {}, 'Overnight test (16 Dec): '), 'the switch by number of masks holds; the image-based parts and the pillar groups did not help (section above).'),
    h('div', { class: 'chains' },
      [
        ['Disagreement', 'teaches', 'Image fit', 'Where all masks agree shows what each class looks like; then judge the disputed pixels against the picture.', '58%', 'lamella'],
        ['Image fit', 'plus', 'Physics', 'Add a penalty for wiggly borders.', '61%', 'lamella'],
        ['Disagreement', 'trains', 'Image fit', 'A small image model trained on the candidates judges each mask. Unstable: 0.50 to 0.96 over seeds.', '0.84', 'placenta'],
      ].map(([a, v, b, why, n, ds]) => h('div', { class: 'chain' },
        h('span', { class: 'pl' }, a), h('span', { class: 'verb' }, `${v} →`), h('span', { class: 'pl' }, b), h('span'),
        h('span', { class: 'why' }, why),
        h('span', { class: 'res-n' }, n, h('small', {}, ds))))),
    h('p', { style: { marginTop: '18px' } }, h('b', {}, 'One chain picks which pillar to trust, case by case:')),
    h('div', { class: 'switch' },
      h('div', {}, h('div', { class: 'if' }, 'Several masks, each wrong in its own way (our 3D data)'),
        h('div', { class: 'then' }, 'lead with', h('span', { class: 'pl' }, 'Disagreement'))),
      h('div', {}, h('div', { class: 'if' }, 'Masks that share mistakes (lamella models), or only one mask'),
        h('div', { class: 'then' }, 'lead with', h('span', { class: 'pl' }, 'Image fit'), '+', h('span', { class: 'pl' }, 'Physics')))),
    h('p', { class: 'warn' }, h('b', {}, 'Design chains, do not search for them. '), 'A model that mixes all 32 lamella techniques scores 64% overall but 8 to 15% on one unseen group of images. The 3D mixes are no better than their best member. With 7 labelled volumes, a free search memorises them.'),

    h('h2', { id: 'res-all' }, `Every technique we tested (${tests.length})`),
    h('p', { class: 'what' }, 'Tap any technique for what it does, how it is computed and its full results. Dot: green works, amber weak, red fails.'),
    allTests(tests),

    h('h2', { id: 'res-exp' }, `Every experiment we ran (${exps.length})`),
    h('p', { class: 'what' }, 'Each test of an idea by any of us, including the overnight and day runs on the workstation, with its result. Updated as runs finish.'),
    allExperiments(exps),

    h('h2', {}, 'Dropped'),
    h('div', { class: 'chips' }, ['DINOv2 features', 'FFT texture', 'Pixel classifiers', 'Edge strength, whole mask', 'Layout model', 'Patch brightness judge', 'Vesicle CNN', 'STAPLE', 'Slice-to-slice checks']
      .map((t) => h('span', {}, t))),

    h('h2', {}, 'Next'),
    h('p', {}, 'Ask the organisers how the hidden lamella test is scored. Find a check that works on one placenta mask against the real answer. Warn when most masks come from one kind of model: agreement then distrusts the odd one out, even when it is right. Try a vision model on disputed lamella patches.'),

    h('p', { class: 'src' }, 'Details: docs/notes/2026-12-15-*-signal-sweep.md, docs/notes/2026-12-15-lamella-per-material.md and workspaces/yoel/pillar-combos/'),
  ));
}
