// Learn tab: a guided, question-first path through the problem, about 25 minutes. All words live in ../learn.json so
// teammates can fix them without touching code; this file only lays the blocks out and remembers the answers.
import { h, icon, CANDIDATE, TRUTH, LAMELLA_CLASSES } from '../lib.js';

const CSS = `
.learn [hidden] { display: none !important; }
.learn .rail button { align-items: flex-start; min-height: 44px; }
.learn .rail .n { flex: none; width: 20px; color: var(--muted); font-variant-numeric: tabular-nums; }
.learn .rail .t { flex: 1; }
.learn .rail small { display: block; color: var(--muted); font-size: 12px; }
.learn .rail .left { padding: 10px 12px; border-bottom: 1px solid var(--line); font-size: 13px; color: var(--muted); }
.learn .stage > * { max-width: 70ch; }
.learn .stage > .wide { max-width: 940px; }
.learn h1 { font-size: 26px; margin: 2px 0 14px; }
.learn h2 { margin: 28px 0 8px; }
.learn .stepper { display: none; gap: 8px; margin-bottom: 12px; }
.learn .stepper select { flex: 1; min-width: 0; }
.learn .pics { display: grid; gap: 8px; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); margin: 0 0 12px; }
.learn figure { margin: 0 0 12px; min-width: 0; }
.learn .pics figure { margin: 0; }
.learn figcaption { font-size: 13px; padding: 6px 0 0; color: var(--muted); }
.learn figcaption span { white-space: nowrap; margin-right: 12px; color: var(--ink); }
.learn table { margin: 0 0 12px; font-size: 14px; }
.learn td.num { white-space: nowrap; }
.learn .rule { border-left: 3px solid var(--ink); padding-left: 12px; font-weight: 500; }
.learn .q { border-top: 1px solid var(--line); padding: 14px 0 2px; }
.learn .ask { font-weight: 500; margin-bottom: 8px; }
.learn .opts { display: grid; gap: 6px; margin-bottom: 8px; }
.learn .opt { justify-content: flex-start; text-align: left; min-height: 44px; white-space: normal; }
.learn .fb { min-height: 22px; }
.learn .fb.good b { color: var(--good); } .learn .fb.bad b { color: var(--bad); }
.learn textarea, .learn input[type="text"] { width: 100%; font: inherit; padding: 8px 10px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); color: var(--ink); margin-bottom: 8px; }
.learn textarea[readonly] { background: var(--bg); }
.learn label.pick { display: flex; gap: 10px; align-items: center; min-height: 44px; padding: 5px 0; cursor: pointer; }
.learn label.pick input { flex: none; width: 18px; height: 18px; accent-color: var(--ink); }
.learn .btn:disabled { opacity: 0.45; cursor: default; }
.learn .marks { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 12px; }
.learn details { border-top: 1px solid var(--line); margin-bottom: 12px; }
.learn summary { cursor: pointer; padding: 11px 0; min-height: 44px; font-weight: 500; }
.learn details ul, .learn .plain { margin: 0 0 12px; padding-left: 20px; }
.learn li { margin-bottom: 6px; }
.learn .item { border-top: 1px solid var(--line); padding: 10px 0 2px; }
.learn .item p { margin-bottom: 4px; }
.learn dl { display: grid; grid-template-columns: 190px minmax(0, 1fr); gap: 6px 16px; margin: 0 0 12px; }
.learn dt { font-weight: 500; } .learn dd { margin: 0; }
.learn .foot { display: flex; flex-wrap: wrap; gap: 8px; justify-content: space-between; margin-top: 28px; padding-top: 14px; border-top: 1px solid var(--line); }
.learn .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
.learn svg.grid { display: block; width: 100%; max-width: 264px; height: auto; }
@media (max-width: 760px) {
  .learn .rail { display: none; }
  .learn .stepper { display: flex; }
  .learn .pics { grid-template-columns: 1fr; }
  .learn dl { grid-template-columns: 1fr; gap: 0; } .learn dd { margin-bottom: 8px; }
  .learn li a, .learn dd a { display: inline-block; padding: 6px 0; }
}
`;

const KEY = 'learn.v1';
const LEVELS = ['understand', 'apply', 'analyse', 'evaluate', 'create'];
const SWATCH = {
  truth: [TRUTH, 'Known answer'], candidate: [CANDIDATE[0], 'Candidate'],
  platinum: [LAMELLA_CLASSES[1].color, 'Platinum layer'], lamella: [LAMELLA_CLASSES[2].color, 'Lamella'],
  cracks: [LAMELLA_CLASSES[3].color, 'Cracks and holes'], vacuum: [LAMELLA_CLASSES[4].color, 'Vacuum'],
};

/** "plain **bold** [label](href)" -> nodes. A bare [?] stays as text. */
function rich(s) {
  const out = [];
  let last = 0;
  for (const m of String(s).matchAll(/\*\*([^*]+)\*\*|\[([^\]]+)\]\(([^)]+)\)/g)) {
    out.push(s.slice(last, m.index));
    out.push(m[1] ? h('b', {}, m[1]) : h('a', m[3].startsWith('#') ? { href: m[3] } : { href: m[3], target: '_blank', rel: 'noopener' }, m[2]));
    last = m.index + m[0].length;
  }
  out.push(s.slice(last));
  return out;
}

const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

export async function mount(root, params = []) {
  const res = await fetch('learn.json');
  if (!res.ok) { root.append(h('div', { class: 'empty' }, h('h2', {}, 'The lessons are missing'), h('p', {}, 'web/learn.json could not be loaded.'))); return; }
  const doc = await res.json();
  const lessons = doc.lessons;
  const path = lessons.filter((l) => !l.reference);   // the numbered lessons; the cheat sheet is reference
  let st = { a: {}, done: {} };
  try { st = { ...st, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { /* private mode: progress is kept for this visit only */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch { /* same */ } };
  const order = new Map();   // question id -> shuffled option order, fixed for this visit
  let current = null;

  // every scored thing in a lesson: its questions, and for a decision the "when does it fail" answer
  const scored = (l) => (l.parts || []).filter((b) => b.q || b.decision);
  const isChoice = (b) => !!(b.q && b.options);
  const answered = (b) => { const a = st.a[b.id]; return !!a && (isChoice(b) ? a.first != null : !!a.shown); };
  function settle(l) {
    const qs = scored(l);
    if (qs.length && qs.every(answered) && !st.done[l.id]) { st.done[l.id] = true; }
    save(); drawRail();
  }

  // ---------- blocks ----------
  function figure(f) {
    const well = h('div', { class: 'well' });
    const img = h('img', { src: `data/learn/${f.img}`, alt: f.alt || '', loading: 'lazy' });
    img.addEventListener('error', () => well.replaceWith(h('p', { class: 'note muted' }, `Picture not prepared (${f.img}). Run uv run prep/learn.py in explorer/.`)));
    well.append(img);
    return h('figure', {}, well, h('figcaption', {}, rich(f.cap || ''), f.key && h('div', {},
      f.key.map((k) => h('span', {}, h('i', { class: 'swatch', style: { background: SWATCH[k][0] } }), SWATCH[k][1])))));
  }

  function table(t) {
    const cell = (tag, c) => h(tag, { class: /^\d/.test(c) && String(c).length < 17 ? 'num' : null }, rich(String(c)));
    return h('div', { class: 'scroll-x' }, h('table', {},
      t.head && h('thead', {}, h('tr', {}, t.head.map((c) => cell('th', c)))),
      h('tbody', {}, t.rows.map((r) => h('tr', {}, r.map((c) => cell('td', c)))))));
  }

  /** Worked overlap example. rows of letters: c candidate only, a answer only, b both, . neither. */
  function grid(g) {
    const S = 40, W = g.rows[0].length, H = g.rows.length;
    const count = (ch) => g.rows.join('').split(ch).length - 1;
    let cells = '';
    g.rows.forEach((row, y) => [...row].forEach((ch, x) => {
      cells += `<rect x="${x * S + 1}" y="${y * S + 1}" width="${S - 2}" height="${S - 2}" fill="${ch === 'a' || ch === 'b' ? TRUTH : '#fff'}" stroke="#dfe1de"/>`;
      if (ch === 'c' || ch === 'b') cells += `<rect x="${x * S + 5}" y="${y * S + 5}" width="${S - 10}" height="${S - 10}" fill="none" stroke="${CANDIDATE[0]}" stroke-width="4"/>`;
    }));
    const t = document.createElement('template');
    t.innerHTML = `<svg class="grid" viewBox="0 0 ${W * S} ${H * S}" role="img" aria-label="Grid of squares: ${count('b')} in both masks, ${count('c')} in the candidate only, ${count('a')} in the answer only">${cells}</svg>`;
    return h('figure', {}, t.content.firstChild, h('figcaption', {},
      h('span', {}, h('i', { class: 'swatch', style: { background: TRUTH } }), 'The answer'),
      h('span', {}, h('i', { class: 'swatch', style: { boxShadow: `inset 0 0 0 3px ${CANDIDATE[0]}` } }), 'The candidate')));
  }

  /** Self-marking after a model answer is shown. */
  function marks(id, lesson) {
    const set = (v) => { st.a[id].mark = v; settle(lesson); btns.forEach(([b, x]) => b.setAttribute('aria-pressed', String(x === v))); };
    const btns = [['Had it', 1], ['Half', 0.5], ['Missed it', 0]].map(([label, v]) => [h('button', { class: 'btn', 'aria-pressed': String(st.a[id]?.mark === v), onclick: () => set(v) }, label), v]);
    return h('div', { class: 'marks' }, h('span', { class: 'muted' }, 'Mark yourself strictly:'), btns.map(([b]) => b));
  }

  function choice(q, lesson, opening) {
    if (!order.has(q.id)) order.set(q.id, shuffle(q.options.map((_, i) => i)));
    const fb = h('p', { class: 'fb', role: 'status' });
    const show = (i) => {
      const o = q.options[i];
      btns.forEach((b, k) => b.setAttribute('aria-pressed', String(order.get(q.id)[k] === i)));
      fb.className = `fb ${o.ok ? 'good' : o.neutral ? '' : 'bad'}`;
      fb.replaceChildren(h('b', {}, o.ok ? 'Right. ' : o.neutral ? '' : 'Not quite. '), ...rich(o.why),
        ...(opening && q.skip && o.ok ? [' ', h('button', { class: 'btn', onclick: () => { st.done[lesson.id] = true; save(); step(1); } }, 'Skip this lesson', icon('next'))] : []));
    };
    const btns = order.get(q.id).map((i) => h('button', { class: 'btn opt', 'aria-pressed': 'false', onclick: () => {
      if (!st.a[q.id]) { st.a[q.id] = { first: i, ok: !!q.options[i].ok }; settle(lesson); }   // the first pick is the one that counts
      show(i);
    } }, rich(q.options[i].t)));
    if (st.a[q.id]) show(st.a[q.id].first);
    return h('div', { class: 'q' }, h('p', { class: 'ask' }, rich(q.q)), h('div', { class: 'opts' }, btns), fb);
  }

  function written(q, lesson) {
    const a = (st.a[q.id] ||= {});
    const ta = h('textarea', { rows: 4, 'aria-label': 'Your answer', placeholder: 'Type your answer first' });
    ta.value = a.text || '';
    const reveal = h('div', { hidden: !a.shown });
    const btn = h('button', { class: 'btn', disabled: (a.text || '').trim().length < 15 }, q.checklist ? 'Show the checklist' : 'Compare with a model answer');
    ta.addEventListener('input', () => { a.text = ta.value; btn.disabled = ta.value.trim().length < 15; save(); });
    const ticks = () => {
      a.ticks ||= [];
      return [h('p', {}, 'Tick each link your answer made:'), q.checklist.map((line, i) => {
        const box = h('input', { type: 'checkbox', checked: a.ticks.includes(i), onchange: () => {
          a.ticks = box.checked ? [...a.ticks, i] : a.ticks.filter((x) => x !== i);
          a.mark = a.ticks.length / q.checklist.length; settle(lesson); drawExtras();
        } });
        return h('label', { class: 'pick' }, box, h('span', {}, rich(line)));
      })];
    };
    const fill = () => reveal.replaceChildren(...(q.checklist ? ticks() : [h('p', {}, h('b', {}, 'Model answer. '), rich(q.model)), marks(q.id, lesson)]).flat());
    btn.addEventListener('click', () => { a.shown = true; a.mark ??= 0; btn.hidden = true; reveal.hidden = false; fill(); settle(lesson); drawExtras(); });
    if (a.shown) { btn.hidden = true; fill(); }
    return h('div', { class: 'q' }, h('p', { class: 'ask' }, rich(q.q)), ta, h('p', {}, btn), reveal);
  }

  function decision(d, lesson) {
    const a = (st.a[d.id] ||= {});
    const ready = () => a.pick != null && (a.why || '').trim().length >= 10;
    const radios = d.options.map((o, i) => h('label', { class: 'pick' },
      h('input', { type: 'radio', name: d.id, checked: a.pick === i, disabled: !!a.seen, onchange: () => { a.pick = i; save(); btn.disabled = !ready(); } }), h('span', {}, rich(o))));
    const why = h('input', { type: 'text', 'aria-label': 'Your reason in one line', placeholder: 'Why? One line', disabled: !!a.seen });
    why.value = a.why || '';
    why.addEventListener('input', () => { a.why = why.value; save(); btn.disabled = !ready(); });
    const btn = h('button', { class: 'btn', disabled: !ready() || !!a.seen }, 'Show the trade-offs');
    const reveal = h('div', { hidden: !a.seen });
    const fill = () => {
      const fail = h('textarea', { rows: 3, 'aria-label': 'When does your choice fail?', placeholder: 'One or two lines' });
      fail.value = a.text || '';
      const cmp = h('button', { class: 'btn', disabled: (a.text || '').trim().length < 15 }, 'Compare');
      const after = h('div', { hidden: !a.shown });
      const showFail = () => after.replaceChildren(h('p', {}, h('b', {}, 'One way it fails. '), rich(d.fails[a.pick])), marks(d.id, lesson),
        h('details', {}, h('summary', {}, 'How the other options fail'), h('ul', {}, d.options.map((o, i) => i !== a.pick && h('li', {}, h('b', {}, `${o}: `), rich(d.fails[i]))))));
      fail.addEventListener('input', () => { a.text = fail.value; cmp.disabled = fail.value.trim().length < 15; save(); });
      cmp.addEventListener('click', () => { a.shown = true; a.mark ??= 0; after.hidden = false; showFail(); settle(lesson); });
      if (a.shown) showFail();
      reveal.replaceChildren(...[
        table({ head: ['Option', 'For', 'Against'], rows: d.tradeoffs.map((r, i) => [i === a.pick ? `**${d.options[i]}** (your pick)` : d.options[i], ...r]) }),
        h('p', {}, h('b', {}, 'Already decided? '), rich(d.settled)),
        d.note && h('p', {}, rich(d.note)),
        h('p', { class: 'ask' }, 'When does your choice fail?'), fail, h('p', {}, cmp), after].filter(Boolean));
    };
    btn.addEventListener('click', () => { a.seen = true; save(); radios.forEach((r) => { r.firstChild.disabled = true; }); why.disabled = btn.disabled = true; reveal.hidden = false; fill(); drawExtras(); });
    if (a.seen) fill();
    return h('div', { class: 'q' }, h('h2', { style: { marginTop: '0' } }, d.decision), h('p', {}, rich(d.choice)),
      h('ul', { class: 'plain' }, d.constraints.map((c) => h('li', {}, rich(c)))), radios, why, h('p', {}, btn), reveal);
  }

  function block(b, lesson) {
    if (typeof b === 'string') return h('p', {}, rich(b));
    if (b.imgs) return h('div', { class: 'pics wide' }, b.imgs.map(figure));
    if (b.table) return table(b.table);
    if (b.grid) return grid(b.grid);
    if (b.rule) return h('p', { class: 'rule' }, rich(b.rule));
    if (b.like) return h('p', {}, h('b', {}, 'Like: '), rich(b.like), ' ', h('b', {}, 'Breaks when: '), rich(b.breaks));
    if (b.list) return h('div', {}, b.list.map((x) => h('div', { class: 'item' }, h('h3', {}, x.t), x.lines.map((s) => h('p', {}, rich(s))))));
    if (b.more) return h('details', {}, h('summary', {}, b.more), b.blocks.map((x) => block(x, lesson)));
    if (b.link) return h('p', {}, h('a', { class: 'btn', href: b.link }, b.label, icon('next')));
    if (b.h) return h('h2', {}, b.h);
    if (b.decision) return decision(b, lesson);
    if (b.q) return b.options ? choice(b, lesson) : written(b, lesson);
    if (b.extra) return extras[b.extra];
    return null;
  }

  // ---------- score, picks, cheat sheet (filled by drawExtras) ----------
  const extras = { score: h('div', {}), picks: h('div', {}), glossary: h('div', {}), open: h('div', {}), sources: h('div', {}) };
  const decisions = lessons.flatMap((l) => (l.parts || []).filter((b) => b.decision));
  function picksText() {
    return ['My picks, 1.8 ramp-up', ...decisions.map((d, i) => {
      const a = st.a[d.id] || {};
      return `${i + 1}. ${d.decision}: ${a.pick == null ? '(no pick yet)' : d.options[a.pick]}\n   Why: ${a.why || ''}\n   Fails when: ${(a.text || '').replace(/\s+/g, ' ')}`;
    })].join('\n');
  }
  function drawExtras() {
    const by = Object.fromEntries(LEVELS.map((lv) => [lv, { got: 0, of: 0, seen: 0 }]));
    for (const l of path) for (const b of scored(l)) {
      const lv = by[b.level]; if (!lv) continue;
      lv.of++; if (answered(b)) { lv.seen++; lv.got += isChoice(b) ? +st.a[b.id].ok : (st.a[b.id].mark || 0); }
    }
    const what = { understand: 'Understand: say what it is', apply: 'Apply: use it on a new case', analyse: 'Analyse: how the parts connect', evaluate: 'Evaluate: when a choice fails', create: 'Create: explain it yourself' };
    extras.score.replaceChildren(table({ head: ['Level', 'Score', 'Answered'], rows: LEVELS.map((lv) => [what[lv], `${+by[lv].got.toFixed(1)} of ${by[lv].of}`, `${by[lv].seen} of ${by[lv].of}`]) }),
      h('p', {}, 'Read the bottom rows first. A high score on the top rows can hide a shallow session.'),
      h('p', {}, h('b', {}, 'This score is not retention. '), 'Explain the project again tomorrow, without notes. That is the real test.'));

    const box = h('textarea', { rows: 9, readonly: true, 'aria-label': 'Your picks as plain text' });
    box.value = picksText();
    const said = h('span', { class: 'muted', role: 'status' });
    extras.picks.replaceChildren(box, h('p', {}, h('button', { class: 'btn', onclick: async () => {
      try { await navigator.clipboard.writeText(box.value); said.textContent = ' Copied. Paste it into Slack.'; }
      catch { box.select(); said.textContent = ' Copying is blocked here. The text is selected: copy it by hand.'; }   // no clipboard on plain http
    } }, 'Copy my picks'), said));
  }
  extras.glossary.append(h('dl', {}, doc.glossary.flatMap(([term, means]) => [h('dt', {}, term), h('dd', {}, rich(means))])));
  extras.open.append(table({ head: ['Who can answer', 'Question'], rows: doc.open_questions }));
  extras.sources.append(h('ul', { class: 'plain' }, Object.values(doc.sources).map((s) => h('li', {}, h('a', { href: s.url, target: '_blank', rel: 'noopener' }, s.cite), s.note ? ` ${s.note}` : ''))));

  // ---------- frame ----------
  const rail = h('nav', { class: 'rail', 'aria-label': 'Lessons' });
  const select = h('select', { 'aria-label': 'Lesson', onchange: () => go(select.value) });
  const stage = h('div', { class: 'stage' });
  const go = (id) => { location.hash = `#/learn/${id}`; };
  const step = (d) => { const i = lessons.indexOf(current) + d; if (lessons[i]) go(lessons[i].id); };
  const label = (l) => (l.reference ? l.title : `${path.indexOf(l) + 1}. ${l.title}`);

  function drawRail() {
    const left = path.filter((l) => !st.done[l.id]);
    rail.replaceChildren(h('div', { class: 'left num' }, left.length ? `${path.length - left.length} of ${path.length} done, about ${left.reduce((s, l) => s + l.minutes, 0)} minutes left` : 'All lessons done'),
      ...lessons.map((l) => h('button', { 'aria-current': l === current ? 'true' : null, onclick: () => go(l.id) },
        h('span', { class: 'n' }, l.reference ? '' : path.indexOf(l) + 1),
        h('span', { class: 't' }, l.title, !l.reference && h('small', {}, `${l.minutes} min`)),
        st.done[l.id] && [icon('check', 16), h('span', { class: 'sr' }, 'done')])));
    select.replaceChildren(...lessons.map((l) => h('option', { value: l.id, selected: l === current }, label(l) + (st.done[l.id] ? ' (done)' : ''))));
  }

  function draw(l) {
    current = l;
    const i = lessons.indexOf(l), prev = lessons[i - 1], next = lessons[i + 1];
    const cites = (l.sources || []).map((id) => doc.sources[id]).filter(Boolean);
    // The teaching stays hidden until the reader has made their guess, so the page cannot give the answer away.
    const rest = h('div', { hidden: !!l.open && !st.a[l.open.id] }, [
      ...(l.parts || []).map((b) => block(b, l)),
      l.matters && h('p', {}, h('b', {}, 'Why this matters for our decisions. '), rich(l.matters)),
      cites.length && h('details', {}, h('summary', {}, `Sources (${cites.length})`),
        h('ul', {}, cites.map((s) => h('li', {}, h('a', { href: s.url, target: '_blank', rel: 'noopener' }, s.cite), s.note ? ` ${s.note}` : '')))),
    ].filter(Boolean));
    const opener = l.open && choice(l.open, l, true);
    opener?.addEventListener('click', () => { if (st.a[l.open.id]) rest.hidden = false; });
    stage.replaceChildren(...[
      h('div', { class: 'stepper' },
        h('button', { class: 'btn', disabled: !prev, 'aria-label': 'Previous lesson', onclick: () => step(-1) }, icon('prev')), select,
        h('button', { class: 'btn', disabled: !next, 'aria-label': 'Next lesson', onclick: () => step(1) }, icon('next'))),
      !l.reference && h('p', { class: 'muted num', style: { margin: '0' } }, `Lesson ${path.indexOf(l) + 1} of ${path.length}, about ${l.minutes} minutes`),
      h('h1', {}, l.title),
      l.intro && h('p', {}, rich(l.intro)),
      l.open && h('p', { class: 'muted', style: { margin: '0 0 8px' } }, 'First, a guess. It is not scored.'),
      opener,
      rest,
      h('div', { class: 'foot' },
        prev ? h('button', { class: 'btn', onclick: () => step(-1) }, icon('prev'), 'Previous') : h('span'),
        next && h('button', { class: 'btn', onclick: () => step(1) }, `Next: ${next.title}`, icon('next'))),
      l === lessons.at(-1) && h('p', { style: { marginTop: '20px' } }, h('button', { class: 'btn', onclick: () => {
        if (confirm('Clear all your answers and progress on this device?')) { st = { a: {}, done: {} }; save(); order.clear(); drawExtras(); draw(current); }
      } }, 'Clear my answers')),
    ].flat().filter(Boolean));
    drawRail();
    stage.scrollTop = 0; root.scrollTop = 0;   // desktop scrolls the stage, a phone the whole view
  }

  function route(p = []) {
    const l = lessons.find((x) => x.id === p[0]) || current || path.find((x) => !st.done[x.id]) || lessons[0];
    if (l !== current) draw(l);
  }

  drawExtras();
  root.append(h('style', {}, CSS), h('div', { class: 'split learn' }, rail, stage));
  route(params);
  return { route };
}
