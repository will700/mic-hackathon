// Explain tab: the organisers' four asks, one page each: what the tool does, how we measure it, our number, how to say it.
// All words and numbers live in ../explain.json so teammates can fix them without touching code. The demos use real masks:
// results/explain.json, built by workspaces/will/explain-figs/make_explain_data.py.
import { h, icon, isPhone } from '../lib.js';

const CSS = `
.xp [hidden] { display: none !important; }
.xp .rail button { align-items: flex-start; min-height: 44px; }
.xp .rail .t { flex: 1; }
.xp .rail small { display: block; color: var(--muted); font-size: 12px; }
.xp .rail .left { padding: 10px 12px; border-bottom: 1px solid var(--line); font-size: 13px; color: var(--muted); }
.xp .stage > * { max-width: 72ch; }
.xp .stage > .wide { max-width: 940px; }
.xp h1 { font-size: 26px; margin: 2px 0 12px; }
.xp h2 { margin: 30px 0 8px; }
.xp .stepper { display: none; gap: 8px; margin-bottom: 12px; }
.xp .stepper select { flex: 1; min-width: 0; }
.xp .asks { margin: 0 0 14px; padding: 10px 14px; background: var(--surface); border: 1px solid var(--line); border-left: 3px solid var(--ink); border-radius: var(--radius); }
.xp .asks small { display: block; color: var(--muted); font-size: 12px; margin-bottom: 2px; }
.xp .asks q { font-size: 16px; font-weight: 500; quotes: none; }
.xp .lede { font-size: 17px; }
.xp .rule { border-left: 3px solid var(--ink); padding-left: 12px; font-weight: 500; }
.xp code { font: 13px ui-monospace, SFMono-Regular, Menlo, monospace; background: var(--surface); padding: 1px 4px; border-radius: 3px; }
.xp table { margin: 0 0 12px; font-size: 14px; }
.xp .pics { display: grid; gap: 8px; margin: 0 0 12px; }
.xp figure { margin: 0; min-width: 0; }
.xp figcaption { font-size: 13px; padding: 6px 0 0; color: var(--muted); }
.xp figcaption b { color: var(--ink); font-weight: 600; }

.xp .tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 10px; margin: 0 0 14px; }
.xp .tile { background: var(--surface); border: 1px solid var(--line); border-left: 5px solid var(--good); border-radius: var(--radius); padding: 12px 14px; }
.xp .tile.weak { border-left-color: #c9a227; }
.xp .tile.mark { border-left-color: var(--muted); }
.xp .tile .v { font-size: 28px; font-weight: 600; line-height: 1.05; font-variant-numeric: tabular-nums; }
.xp .tile .s { font-size: 12px; color: var(--muted); margin: 2px 0 6px; text-transform: uppercase; letter-spacing: .04em; }
.xp .tile p { margin: 0; font-size: 13px; color: var(--muted); }
.xp .tile p b { color: var(--ink); }

.xp .steps3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 0 0 14px; }
.xp .steps3 > div { background: var(--surface); border: 1px solid var(--line); border-top: 4px solid var(--good); border-radius: var(--radius); padding: 10px 12px; }
.xp .steps3 > div:nth-child(2) { border-top-color: #c9a227; }
.xp .steps3 > div:nth-child(3) { border-top-color: var(--bad); }
.xp .steps3 b { display: block; font-size: 16px; }
.xp .steps3 span { font-size: 13px; color: var(--muted); }

.xp .say { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 10px; margin: 0 0 14px; font-size: 14px; }
.xp .say .hd { font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); padding: 0 2px; }
.xp .say .y, .xp .say .n { padding: 9px 12px; border-radius: var(--radius); background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--good); }
.xp .say .n { border-left-color: var(--bad); color: var(--muted); }

.xp details { border-top: 1px solid var(--line); }
.xp details:last-of-type { border-bottom: 1px solid var(--line); margin-bottom: 14px; }
.xp summary { cursor: pointer; padding: 11px 0; min-height: 44px; font-weight: 500; }
.xp details p { margin: 0 0 12px; }
.xp .item { border-top: 1px solid var(--line); padding: 12px 0 2px; }
.xp .item h3 { font-size: 17px; margin-bottom: 6px; }
.xp .item p { margin-bottom: 6px; }

.xp .q { border-top: 1px solid var(--line); padding: 16px 0 2px; margin-top: 22px; }
.xp .q .kick { font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); margin: 0 0 4px; }
.xp .ask { font-weight: 500; margin-bottom: 8px; }
.xp .opts { display: grid; gap: 6px; margin-bottom: 8px; }
.xp .opt { justify-content: flex-start; text-align: left; min-height: 44px; white-space: normal; }
.xp .fb { min-height: 22px; }
.xp .fb.good b { color: var(--good); } .xp .fb.bad b { color: var(--bad); }

.xp .board { display: grid; grid-template-columns: 11.5em repeat(3, minmax(0, 1fr)); gap: 6px; margin: 4px 0 8px; }
.xp .board .hd { font-size: 13px; color: var(--muted); padding: 0 4px; align-self: end; }
.xp .board a.rowh { text-decoration: none; align-self: center; font-weight: 600; font-size: 14px; padding: 4px 0; }
.xp .board a.rowh:hover b { text-decoration: underline; }
.xp .board a.rowh span { display: block; font-weight: 400; font-size: 12px; color: var(--muted); }
.xp .cell { border-radius: var(--radius); padding: 9px 12px; background: var(--surface); border: 1px solid var(--line); border-left: 5px solid var(--good); }
.xp .cell.weak { border-left-color: #c9a227; }
.xp .cell.mark { border-left-color: var(--muted); }
.xp .cell .v { font-size: 22px; font-weight: 600; font-variant-numeric: tabular-nums; line-height: 1.1; }
.xp .cell .t { font-size: 12px; color: var(--muted); }
.xp .legend { display: flex; gap: 6px 16px; font-size: 12px; color: var(--muted); flex-wrap: wrap; margin-bottom: 12px; }
.xp .legend i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }

.xp .demo { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 16px; margin: 0 0 14px; }
.xp .demo .cap { font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); margin: 0 0 8px; }
.xp .demo svg { display: block; width: 100%; max-width: 720px; height: auto; overflow: visible; }
.xp .demo .axis { font-size: 12px; color: var(--muted); margin: 2px 0 8px; }
.xp .demo svg text { font-family: var(--font); fill: var(--muted); }
.xp .demo .tools { margin: 10px 0 6px; }
.xp .demo .out { font-size: 14px; min-height: 44px; margin: 0; }
.xp .demo .out b { font-variant-numeric: tabular-nums; }
.xp .demo .fine { font-size: 12px; color: var(--muted); margin: 8px 0 0; }
.xp .demo .big { font-size: 28px; font-weight: 600; font-variant-numeric: tabular-nums; line-height: 1; }
.xp .demo .stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 10px; }
.xp .demo .stats > div { border-left: 3px solid var(--line); padding-left: 10px; }
.xp .demo .stats span { display: block; font-size: 12px; color: var(--muted); }
.xp .demo input[type="range"] { width: 100%; max-width: 720px; display: block; accent-color: var(--ink); }
.xp .gain .row { display: grid; grid-template-columns: 5.5em minmax(0, 1fr) 13em; gap: 10px; align-items: center; padding: 5px 0; font-size: 14px; }
.xp .gain .track { position: relative; height: 22px; background: var(--bg); border-radius: 3px; }
.xp .gain .fill { position: absolute; inset: 0 auto 0 0; background: var(--ink); border-radius: 3px; }
.xp .gain .rnd { position: absolute; top: -3px; bottom: -3px; border-left: 2px dashed var(--bad); }
.xp .gain .n { font-variant-numeric: tabular-nums; font-size: 13px; color: var(--muted); }
.xp .gain .n b { color: var(--ink); font-size: 15px; }
.xp .yard .bar2 { display: flex; height: 34px; border-radius: 3px; overflow: hidden; margin: 6px 0; }
.xp .yard .same { flex: 1; background: #b9c0bb; display: flex; align-items: center; padding: 0 10px; font-size: 13px; }
.xp .yard .diff { flex: 0 0 3px; background: var(--bad); }
.xp .yard .lab { display: flex; justify-content: space-between; font-size: 13px; color: var(--muted); }
.xp .yard .lab b { color: var(--bad); }
.xp .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px; margin: 0 0 12px; }
.xp .mcard { background: var(--surface); border: 1px solid var(--line); border-top: 4px solid var(--ink); border-radius: var(--radius); padding: 12px 14px; display: flex; flex-direction: column; min-width: 0; }
.xp .mcard h3 { font-size: 19px; margin: 0; }
.xp .mcard h3 small { font-weight: 400; font-size: 12px; color: var(--muted); margin-left: 6px; }
.xp .mcard .asks2 { font-weight: 500; margin: 4px 0 8px; }
.xp .mcard .lab { font-size: 11px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); margin: 10px 0 2px; }
.xp .mcard a.used { display: block; font-size: 13px; text-decoration: none; padding: 7px 9px; background: var(--bg); border-radius: var(--radius); }
.xp .mcard a.used:hover { text-decoration: underline; }
.xp .mcard ol { margin: 0; padding-left: 1.3em; font-size: 13px; flex: 1; }
.xp .mcard li { margin-bottom: 4px; }
.xp .mcard svg { display: block; width: 100%; max-width: 330px; height: auto; overflow: visible; }
.xp .mcard svg text { font-family: var(--font); fill: var(--muted); }
.xp .mcard .cap2, .xp .mcard .note2 { font-size: 13px; color: var(--muted); margin: 4px 0 0; }
.xp .mcard .cap2 b { color: var(--ink); }
.xp .foot { display: flex; flex-wrap: wrap; gap: 8px; justify-content: space-between; margin-top: 28px; padding-top: 14px; border-top: 1px solid var(--line); }
.xp .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
.xp .pics.one { display: block; }
.xp .item.pic { display: grid; grid-template-columns: 210px minmax(0, 1fr); gap: 4px 18px; align-items: start; }
.xp .item.pic .well { grid-row: 1 / span 9; }
.xp .item.pic > * { grid-column: 2; } .xp .item.pic > .well { grid-column: 1; }
.xp .io { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1.1fr) auto minmax(0, 1fr); gap: 12px; align-items: center; margin: 4px 0 16px; }
.xp .io .col { display: grid; gap: 6px; }
.xp .io .box { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 9px 12px; font-size: 14px; }
.xp .io .box b { display: block; } .xp .io .box span { color: var(--muted); font-size: 12px; }
.xp .io .mid { border: 2px solid var(--ink); text-align: center; padding: 18px 12px; }
.xp .io .mid b { font-size: 16px; }
.xp .io .arrow { color: var(--muted); font-size: 20px; }
.xp .tech { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 16px 6px; margin: 0 0 14px; max-width: 860px !important; }
.xp .tech .hd { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: baseline; margin-bottom: 10px; }
.xp .tech h3 { font-size: 19px; margin: 0; }
.xp .tech .needs { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }
.xp .tech .clip video { display: block; width: 100%; height: auto; border-radius: 4px; cursor: pointer; background: #fff; }
.xp .tech .res { display: flex; flex-wrap: wrap; gap: 6px 14px; align-items: center; margin: 10px 0 4px; }
.xp .tech .tag { display: inline-block; font-size: 12px; font-weight: 600; padding: 2px 9px; border-radius: 99px; color: #fff; background: var(--good); box-shadow: none; }
.xp .tech .tag.same { background: #8a9096; } .xp .tech .tag.fooled { background: var(--bad); } .xp .tech .tag.differs { background: #9a7b00; }
.xp .tech .scores { font-size: 13px; color: var(--muted); }
.xp .tech .scores b { color: var(--ink); font-variant-numeric: tabular-nums; }
.xp .tech details { border-top: 0; border-bottom: 0 !important; margin: 0 !important; }
.xp .tech summary { font-size: 13px; font-weight: 400; color: var(--muted); padding: 6px 0; min-height: 32px; }
.xp .tech details p { font-size: 14px; margin: 0 0 10px; }
.xp .tech .lab { display: block; font-size: 11px; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); margin-bottom: 1px; }
.xp .tech .who.b { color: var(--bad); font-weight: 600; } .xp .tech .who.g { color: var(--good); font-weight: 600; }
.xp .tech table { font-size: 13px; margin: 0 0 8px; max-width: 420px; } .xp .tech td, .xp .tech th { padding: 5px 10px 5px 0; } .xp .tech td.lo { color: var(--bad); font-weight: 600; }
.xp .tech .tbl p { font-size: 14px; margin: 0 0 8px; }
.xp .flow { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 2.1fr) auto minmax(0, 1.1fr); gap: 10px; align-items: center; margin: 4px 0 14px; }
.xp .flow .box { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; font-size: 14px; }
.xp .flow .box.in, .xp .flow .box.outb { border-color: var(--ink); }
.xp .flow .box b { display: block; }
.xp .flow .box small { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .04em; display: block; margin-bottom: 4px; }
.xp .flow .lanes { display: grid; gap: 6px; }
.xp .flow .lane { display: grid; grid-template-columns: 9.5em minmax(0, 1fr); gap: 10px; background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--ink); border-radius: var(--radius); padding: 8px 12px; font-size: 14px; }
.xp .flow .lane span:first-child { font-weight: 600; }
.xp .flow .arrow { color: var(--muted); font-size: 20px; }
.xp .flow .outb a { display: block; padding: 3px 0; }
.xp .dice { display: grid; grid-template-columns: 250px minmax(0, 1fr); gap: 18px; align-items: center; }
.xp .dice .f { font-size: 15px; }
.xp .dice .f div { margin-bottom: 6px; }
.xp .dice .f .r { font-size: 18px; font-weight: 600; }
.xp .databar { display: flex; gap: 6px; margin: 0 0 12px; }
.xp .databar > div { border-radius: var(--radius); padding: 10px 12px; color: #fff; min-width: 0; }
.xp .databar .dev { background: var(--ink); } .xp .databar .hold { background: #8a9096; } .xp .databar .hidden { background: repeating-linear-gradient(45deg, #b9bfc4, #b9bfc4 6px, #a9b0b6 6px, #a9b0b6 12px); color: var(--ink); }
.xp .databar b { display: block; font-size: 22px; line-height: 1.1; } .xp .databar span { font-size: 12px; }
.xp .folds { display: grid; gap: 5px; margin: 0 0 6px; max-width: 520px; }
.xp .folds .r { display: grid; grid-template-columns: 4.5em repeat(5, 1fr); gap: 4px; align-items: center; font-size: 12px; color: var(--muted); }
.xp .folds i { height: 20px; border-radius: 3px; background: #d6dad6; display: block; }
.xp .folds i.t { background: var(--ink); }
.xp .whisk .row { display: grid; grid-template-columns: minmax(0, 17em) minmax(0, 1fr) 8.5em; gap: 12px; align-items: center; padding: 7px 0; font-size: 14px; }
.xp .whisk .track { position: relative; height: 22px; }
.xp .whisk .track::before { content: ''; position: absolute; left: 0; right: 0; top: 10px; border-top: 1px solid var(--line); }
.xp .whisk .iv { position: absolute; top: 9px; height: 4px; background: var(--ink); border-radius: 2px; }
.xp .whisk .pt { position: absolute; top: 4px; width: 14px; height: 14px; margin-left: -7px; border-radius: 50%; background: var(--ink); border: 2px solid var(--surface); }
.xp .whisk .lk { position: absolute; top: -2px; bottom: -2px; border-left: 2px dashed var(--bad); }
.xp .whisk .n { font-variant-numeric: tabular-nums; font-size: 13px; color: var(--muted); }
.xp .whisk .n b { color: var(--ink); font-size: 15px; }
.xp dl.terms { display: grid; grid-template-columns: 210px minmax(0, 1fr); gap: 0; margin: 0 0 12px; }
.xp dl.terms dt { font-weight: 600; padding: 9px 12px 9px 0; border-top: 1px solid var(--line); }
.xp dl.terms dd { margin: 0; padding: 9px 0; border-top: 1px solid var(--line); }
@media (max-width: 760px) {
  .xp .rail { display: none; }
  .xp .pics:not(.narrow):not(.one) { grid-template-columns: repeat(2, minmax(0, 1fr)) !important; }
  .xp .pics.solo { grid-template-columns: 1fr !important; }
  .xp .item.pic { display: block; } .xp .item.pic .well { max-width: 260px; margin-bottom: 8px; }
  .xp .io { grid-template-columns: 1fr; } .xp .io .arrow { justify-self: center; transform: rotate(90deg); line-height: 1; }
  .xp .tech { padding: 12px 12px 4px; }
  .xp .flow { grid-template-columns: 1fr; } .xp .flow .arrow { justify-self: center; transform: rotate(90deg); line-height: 1; }
  .xp .flow .lane { grid-template-columns: 1fr; gap: 2px; }
  .xp .dice { grid-template-columns: 1fr; }
  .xp .databar { flex-direction: column; } .xp .databar > div { flex: none !important; }
  .xp .whisk .row { grid-template-columns: 1fr; gap: 2px; padding: 9px 0; }
  .xp dl.terms { grid-template-columns: 1fr; } .xp dl.terms dd { border-top: 0; padding-top: 0; }
  .xp .stepper { display: flex; }
  .xp .say { grid-template-columns: 1fr; }
  .xp .say .hd { display: none; }
  .xp .say .n { margin-bottom: 8px; }
  .xp .say .n::before { content: 'Not: '; font-weight: 600; color: var(--bad); }
  .xp .steps3 { grid-template-columns: 1fr; }
  .xp .board { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 4px; }
  .xp .board > span:first-child { display: none; }
  .xp .board a.rowh { grid-column: 1 / -1; margin-top: 8px; }
  .xp .cell { padding: 7px 8px; border-left-width: 4px; }
  .xp .cell .v { font-size: 17px; }
  .xp .cell .t { font-size: 11px; }
  .xp .demo { padding: 12px; }
  .xp .demo .stats { grid-template-columns: 1fr; gap: 6px; }
  .xp .gain .row { grid-template-columns: 4.6em minmax(0, 1fr); }
  .xp .gain .n { grid-column: 2; }
}
`;

const KEY = 'explain.v1';

/** "plain **bold** `code` [label](href)" -> nodes */
function rich(s) {
  const out = [];
  let last = 0;
  for (const m of String(s).matchAll(/\*\*([^*]+)\*\*|`([^`]+)`|\[([^\]]+)\]\(([^)]+)\)/g)) {
    out.push(s.slice(last, m.index));
    out.push(m[1] ? h('b', {}, m[1]) : m[2] ? h('code', {}, m[2]) : h('a', m[4].startsWith('#') ? { href: m[4] } : { href: m[4], target: '_blank', rel: 'noopener' }, m[3]));
    last = m.index + m[0].length;
  }
  out.push(s.slice(last));
  return out;
}
const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const svg = (markup) => { const t = document.createElement('template'); t.innerHTML = markup.trim(); return t.content.firstChild; };
const pc = (x, d = 0) => `${(100 * x).toFixed(d)}%`;

/** Average ranks (ties share a rank), then Pearson on the ranks = Spearman. */
function spearman(a, b) {
  const rank = (v) => { const o = v.map((x, i) => [x, i]).sort((p, q) => p[0] - q[0]); const r = Array(v.length);
    for (let i = 0; i < o.length;) { let j = i; while (j + 1 < o.length && o[j + 1][0] === o[i][0]) j++; for (let k = i; k <= j; k++) r[o[k][1]] = (i + j) / 2 + 1; i = j + 1; } return r; };
  const ra = rank(a), rb = rank(b), n = a.length, m = (n + 1) / 2;
  let sab = 0, saa = 0, sbb = 0;
  for (let i = 0; i < n; i++) { sab += (ra[i] - m) * (rb[i] - m); saa += (ra[i] - m) ** 2; sbb += (rb[i] - m) ** 2; }
  return saa && sbb ? sab / Math.sqrt(saa * sbb) : 0;
}

// ---------- demos on real masks ----------

/** The 396 given lamella model masks as dots: left = disputes many pixels with the other two (worse score). */
function strip(spot, { line = null, pick = null } = {}) {
  const ph = isPhone(), W = ph ? 340 : 640, H = 182, L = 8, Rr = 8, lo = Math.log10(0.0008), hi = Math.log10(0.06), fs = ph ? 11 : 12;
  const x = (agree) => { const d = Math.min(0.06, Math.max(0.0008, 1 - agree)); return W - Rr - ((Math.log10(d) - lo) / (hi - lo)) * (W - L - Rr); };
  const jit = (i) => ((i * 7919) % 97) / 97;
  let dots = '';
  spot.masks.forEach(([ag, , bad], i) => {
    const y = bad ? 34 + jit(i) * 36 : 98 + jit(i) * 52;
    dots += `<circle cx="${x(ag).toFixed(1)}" cy="${y.toFixed(1)}" r="${ph ? 2.3 : 3.2}" fill="${bad ? '#c9372c' : '#7d858c'}" fill-opacity="${bad ? 0.8 : 0.55}"/>`;
  });
  let extra = '';
  if (line != null) {
    const lx = x(line);
    extra += `<rect x="0" y="18" width="${lx}" height="140" fill="#c9a227" fill-opacity="0.13"/><line x1="${lx}" x2="${lx}" y1="12" y2="160" stroke="#16181a" stroke-width="2"/>
      <text x="${Math.max(4, lx - 6)}" y="12" text-anchor="end" font-size="${fs}">a person looks</text><text x="${Math.min(W - 4, lx + 6)}" y="12" font-size="${fs}">accepted</text>`;
  }
  if (pick) {
    const [b, g] = pick.map((i) => ({ cx: x(spot.masks[i][0]), cy: spot.masks[i][2] ? 34 + jit(i) * 36 : 98 + jit(i) * 52 }));
    extra += `<line x1="${b.cx}" y1="${b.cy}" x2="${g.cx}" y2="${g.cy}" stroke="#16181a" stroke-width="1.5" stroke-dasharray="4 3"/>
      <circle cx="${b.cx}" cy="${b.cy}" r="7" fill="#c9372c" stroke="#16181a" stroke-width="2"/><circle cx="${g.cx}" cy="${g.cy}" r="7" fill="#7d858c" stroke="#16181a" stroke-width="2"/>`;
  }
  const ticks = (ph ? [0.05, 0.01, 0.002] : [0.05, 0.02, 0.01, 0.005, 0.002, 0.001]).map((d) => `<line x1="${x(1 - d)}" x2="${x(1 - d)}" y1="160" y2="165" stroke="#6b7075"/><text x="${x(1 - d)}" y="178" text-anchor="middle" font-size="${fs}">${+(d * 100).toFixed(1)}%</text>`).join('');
  return svg(`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Each dot is one mask. Bad masks, in red, sit to the left: they dispute more pixels with the other two masks.">
    <text x="${W - 2}" y="${line != null ? 30 : 24}" text-anchor="end" font-size="${fs}" style="fill:#c9372c;font-weight:600">bad masks (worst quarter)</text>
    <text x="2" y="92" font-size="${fs}" style="font-weight:600">good masks</text>
    ${dots}${extra}<line x1="0" x2="${W}" y1="160" y2="160" stroke="#dfe1de"/>${ticks}</svg>`);
}

function demoPairs(real) {
  const spot = real.spot, M = spot.masks;
  const bad = M.map((m, i) => (m[2] ? i : -1)).filter((i) => i >= 0), good = M.map((m, i) => (m[2] ? -1 : i)).filter((i) => i >= 0);
  let n = 0, ok = 0, pick = null;
  const plot = h('div', {}), out = h('p', { class: 'out', role: 'status' }, 'Each dot is one real mask. Draw a pair: one bad mask, one good one.');
  const draw = (times) => {
    for (let k = 0; k < times; k++) {
      const b = bad[Math.floor(Math.random() * bad.length)], g = good[Math.floor(Math.random() * good.length)];
      n++; ok += M[b][0] < M[g][0] ? 1 : M[b][0] === M[g][0] ? 0.5 : 0; pick = [b, g];
    }
    const [b, g] = pick, right = M[b][0] < M[g][0];
    plot.replaceChildren(strip(spot, { pick }));
    out.replaceChildren(
      ...(times === 1 ? ['The bad mask disputes ', h('b', {}, pc(1 - M[b][0], 2)), ' of its pixels, the good one ', h('b', {}, pc(1 - M[g][0], 2)), '. ',
        h('b', { style: { color: right ? 'var(--good)' : 'var(--bad)' } }, right ? 'The bad one scores worse: right. ' : 'The good one scores worse: wrong. ')] : []),
      'So far right in ', h('b', {}, `${+ok.toFixed(1)} of ${n}`), ' pairs: ', h('b', {}, (ok / n).toFixed(2)), '. Over all ', (bad.length * good.length).toLocaleString('en-GB'), ' possible pairs: ', h('b', {}, spot.auroc.toFixed(2)), '.');
  };
  plot.append(strip(spot));
  return h('div', { class: 'demo wide' },
    h('p', { class: 'cap' }, `Try it: ${M.length} real lamella masks from 3 models, scored by agreement`), plot,
    h('div', { class: 'tools' }, h('button', { class: 'btn', onclick: () => draw(1) }, 'Draw a pair'), h('button', { class: 'btn', onclick: () => draw(100) }, 'Draw 100'),
      h('button', { class: 'btn', onclick: () => { n = ok = 0; pick = null; plot.replaceChildren(strip(spot)); out.replaceChildren('Each dot is one real mask. Draw a pair: one bad mask, one good one.'); } }, 'Reset')),
    h('p', { class: 'axis' }, 'Across: the share of its pixels a mask disputes with the other two. Further left is a worse score.'),
    out,
    h('p', { class: 'fine' }, `Bad = under ${pc(spot.bad_below, 1)} of pixels right, the worst quarter of these masks. The colours use the answer; the positions do not.`));
}

function demoThreshold(real) {
  const spot = real.spot, M = spot.masks, n = M.length, nbad = M.filter((m) => m[2]).length;
  const sorted = M.map((m) => m[0]).sort((a, b) => b - a);
  const plot = h('div', {}), stats = h('div', { class: 'stats' });
  const range = h('input', { type: 'range', min: 5, max: 100, step: 1, value: 68, 'aria-label': 'Share of masks accepted' });
  const set = () => {
    const share = +range.value / 100, t = sorted[Math.min(n - 1, Math.max(0, Math.round(share * n) - 1))];
    const acc = M.filter((m) => m[0] >= t), badIn = acc.filter((m) => m[2]).length;
    plot.replaceChildren(strip(spot, { line: share >= 1 ? 0 : t }));
    const stat = (v, label, colour) => h('div', { style: { borderLeftColor: colour } }, h('div', { class: 'big' }, v), h('span', {}, label));
    stats.replaceChildren(
      stat(pc(acc.length / n), 'of masks accepted: nobody looks', 'var(--good)'),
      stat(pc(badIn / acc.length, 1), 'of the accepted are bad: the price', 'var(--bad)'),
      stat(pc((nbad - badIn) / nbad), 'of all bad masks reach a person', '#c9a227'));
  };
  range.addEventListener('input', set); set();
  return h('div', { class: 'demo wide' },
    h('p', { class: 'cap' }, `Try it: move the Accept line across ${n} real lamella masks`), plot,
    h('p', { class: 'axis' }, 'Across: the share of its pixels a mask disputes with the other two. Further left is a worse score.'),
    range, stats,
    h('p', { class: 'fine' }, 'Counted on these same masks, so slightly kind. With the line set on other folds, balanced mode accepts 68% with 5.9% bad.'));
}

function demoOrder(real, methods) {
  const O = real.order, T = O.masks.map((m) => m.true_dice);
  let cur = methods[0].key, perm = null;
  const plot = h('div', {}), out = h('p', { class: 'out', role: 'status' });
  const btns = methods.map((m) => h('button', { class: 'btn', 'aria-pressed': 'false', onclick: () => { cur = m.key; perm = null; draw(); } }, m.label));
  const rnd = h('button', { class: 'btn', 'aria-pressed': 'false', onclick: () => { cur = null; perm = shuffle(O.masks.map((_, i) => i)); draw(); } }, 'A random order');
  function draw() {
    const score = cur ? O.masks.map((m) => m[cur]) : (() => { const s = []; perm.forEach((i, r) => { s[i] = -r; }); return s; })();
    const idx = O.masks.map((_, i) => i);
    const ours = [...idx].sort((a, b) => score[b] - score[a]), truth = [...idx].sort((a, b) => T[b] - T[a]);
    const rho = spearman(score, T);
    const ph = isPhone(), W = ph ? 340 : 640, rowH = 30, top = 30, xl = ph ? 122 : 214, xr = ph ? 218 : 426, y = (r) => top + r * rowH + rowH / 2, nm = (i) => `${ph ? '' : 'mask '}${O.masks[i].name.replace('pred_', '')}`;
    let s = `<text x="${xl - 10}" y="14" text-anchor="end" font-size="12" style="font-weight:600;fill:#16181a">${ph ? 'Our order' : 'Our order (no answer used)'}</text><text x="${xr + 10}" y="14" font-size="12" style="font-weight:600;fill:#16181a">${ph ? 'True order (Dice)' : 'True order (Dice with the answer)'}</text>`;
    ours.forEach((i, r) => {
      const tr = truth.indexOf(i), d = Math.abs(tr - r), col = d === 0 ? '#1f8a4c' : d >= 3 ? '#c9372c' : '#8a9096';
      s += `<line x1="${xl}" y1="${y(r)}" x2="${xr}" y2="${y(tr)}" stroke="${col}" stroke-width="${d === 0 ? 3 : 2}" stroke-opacity="0.85"/>
        <circle cx="${xl}" cy="${y(r)}" r="4" fill="${col}"/><circle cx="${xr}" cy="${y(tr)}" r="4" fill="${col}"/>
        <text x="${xl - 10}" y="${y(r) + 4}" text-anchor="end" font-size="13" style="fill:#16181a">${r + 1}.  ${nm(i)}${cur ? `  <tspan style="fill:#6b7075">${score[i].toFixed(3)}</tspan>` : ''}</text>
        <text x="${xr + 10}" y="${y(tr) + 4}" font-size="13" style="fill:#16181a">${tr + 1}.  ${nm(i)}  <tspan style="fill:#6b7075">${T[i].toFixed(3)}</tspan></text>`;
    });
    plot.replaceChildren(svg(`<svg viewBox="0 0 ${W} ${top + 8 * rowH + 4}" role="img" aria-label="Lines join each mask's place in our order to its place in the true order. Spearman ${rho.toFixed(2)}.">${s}</svg>`));
    btns.forEach((b, k) => b.setAttribute('aria-pressed', String(methods[k].key === cur))); rnd.setAttribute('aria-pressed', String(!cur));
    const m = methods.find((x) => x.key === cur);
    out.replaceChildren(h('span', { class: 'big' }, rho.toFixed(2)), ' Spearman on this tomogram. ',
      ...(m ? [`${m.label}: ${m.note}. Average over the 5 labelled tomograms: `, h('b', {}, m.avg), '.'] : ['A random order lands anywhere around 0. Press again: it jumps about, which is why 5 volumes is not many.']));
  }
  draw();
  return h('div', { class: 'demo wide' },
    h('p', { class: 'cap' }, `Try it: the 8 given masks of vesicle tomogram ${O.volume}, real scores`),
    h('div', { class: 'tools', style: { marginTop: '0' } }, btns, rnd), plot, out,
    h('p', { class: 'fine' }, 'Green: same place in both orders. Red: three or more places off. Flat lines are what we want.'));
}

function demoGain(doc) {
  return h('div', { class: 'demo gain' },
    h('p', { class: 'cap' }, 'Wrong pixels found by looking at the first 10% of the area'),
    doc.gain.map((g) => h('div', { class: 'row' }, h('b', {}, g.name),
      h('div', { class: 'track' }, h('div', { class: 'fill', style: { width: `${g.map}%` } }), h('div', { class: 'rnd', style: { left: `${g.random}%` } })),
      h('div', { class: 'n' }, h('b', {}, `${g.map}%`), ` · random ${g.random}% · ×${(g.map / g.random).toFixed(1)}`))),
    h('p', { class: 'fine' }, 'Dashed line: random places near borders. Measured on masks from models we trained, so the mistakes are real model mistakes.'));
}

function demoYardstick() {
  return h('div', { class: 'demo yard' },
    h('p', { class: 'cap' }, 'The best model mask against the corrected one, a typical lamella image'),
    h('div', { class: 'bar2' }, h('div', { class: 'same' }, '99.82% of pixels: identical'), h('div', { class: 'diff' })),
    h('div', { class: 'lab' }, h('span', {}, '1.57 million pixels'), h('span', {}, h('b', {}, '0.18% differ'), ' (drawn wider than true, so you can see it)')),
    h('p', { class: 'fine' }, 'In 27 of the 132 images the difference is under 0.1%: a few border pixels. Finding the corrected mask means finding that sliver and deciding who is right about it.'));
}

// ---------- the three numbers, each as a card: where it is used, a worked example, how it is worked out, its scale ----------

const OK = (x, y, ok) => `<text x="${x}" y="${y}" text-anchor="middle" font-size="14" style="font-weight:700;fill:${ok ? '#1f8a4c' : '#c9372c'}">${ok ? '✓' : '✗'}</text>`;

/** Spot: four made-up pairs on a score line; right when the bad mask (red) sits left of the good one (grey). */
function picPairs() {
  const pairs = [[52, 176], [96, 214], [168, 118], [34, 140]];
  let s = '<text x="8" y="11" font-size="11">worse score</text><text x="236" y="11" text-anchor="end" font-size="11">better score</text>';
  pairs.forEach(([b, g], i) => {
    const y = 28 + i * 22;
    s += `<line x1="8" x2="236" y1="${y}" y2="${y}" stroke="#dfe1de" stroke-width="2"/><line x1="${b}" x2="${g}" y1="${y}" y2="${y}" stroke="#16181a" stroke-width="1.5" stroke-dasharray="3 3"/>
      <circle cx="${b}" cy="${y}" r="6" fill="#c9372c"/><circle cx="${g}" cy="${y}" r="6" fill="#7d858c"/>${OK(262, y + 5, b < g)}`;
  });
  return { el: svg(`<svg viewBox="0 0 280 108" role="img" aria-label="Four pairs of one bad and one good mask on a score line. In three the bad mask has the worse score.">${s}</svg>`) };
}

/** Order: four made-up masks, two neighbours swapped. The number in the caption is computed, not typed. */
function picOrder() {
  const ours = ['A', 'B', 'C', 'D'], truth = ['A', 'C', 'B', 'D'], xl = 96, xr = 184, y = (r) => 30 + r * 22;
  let s = `<text x="${xl - 10}" y="11" text-anchor="end" font-size="11" style="font-weight:600;fill:#16181a">Our order</text><text x="${xr + 10}" y="11" font-size="11" style="font-weight:600;fill:#16181a">True order</text>`;
  ours.forEach((m, r) => {
    const tr = truth.indexOf(m), col = tr === r ? '#1f8a4c' : '#c9372c';
    s += `<line x1="${xl}" y1="${y(r)}" x2="${xr}" y2="${y(tr)}" stroke="${col}" stroke-width="2.5"/><circle cx="${xl}" cy="${y(r)}" r="4" fill="${col}"/><circle cx="${xr}" cy="${y(tr)}" r="4" fill="${col}"/>
      <text x="${xl - 10}" y="${y(r) + 4}" text-anchor="end" font-size="12" style="fill:#16181a">${r + 1}. mask ${m}</text><text x="${xr + 10}" y="${y(tr) + 4}" font-size="12" style="fill:#16181a">${tr + 1}. mask ${m}</text>`;
  });
  const rho = spearman(ours.map((_, r) => -r), ours.map((m) => -truth.indexOf(m)));
  return { el: svg(`<svg viewBox="0 0 280 108" role="img" aria-label="Two lists of four masks joined by lines. Masks B and C have swapped places.">${s}</svg>`), rho: rho.toFixed(2) };
}

/** Corrected mask first: ten made-up images, four masks each; blue = the corrected one, ring = our pick. */
function picFirst() {
  const corrected = [0, 2, 1, 3, 0, 2, 3, 1, 0, 2], pick = [0, 2, 3, 3, 1, 2, 3, 0, 0, 1];
  let s = '';
  corrected.forEach((c, i) => {
    const x = 9 + i * 27;
    for (let k = 0; k < 4; k++) s += `<rect x="${x}" y="${4 + k * 19}" width="15" height="15" rx="2" fill="${k === c ? '#2f6bff' : '#c3c8c4'}"/>`;
    s += `<rect x="${x - 3}" y="${1 + pick[i] * 19}" width="21" height="21" rx="4" fill="none" stroke="#16181a" stroke-width="2.5"/>${OK(x + 7.5, 100, pick[i] === c)}`;
  });
  return { el: svg(`<svg viewBox="0 0 280 108" role="img" aria-label="Ten images as columns of four masks. The ringed pick is the blue corrected mask in six of them.">${s}</svg>`) };
}

/** Luck on the left, perfect on the right, our number marked between. */
function scaleBar(c) {
  const L = 6, R = 274, x = (v) => L + ((v - c.lo) / (c.hi - c.lo)) * (R - L), top = Math.max(...c.marks), xt = x(top);
  return svg(`<svg viewBox="0 0 280 54" role="img" aria-label="${c.lo_t}; ${c.hi_t}; ${c.ours}.">
    <text x="${xt + 3}" y="12" text-anchor="end" font-size="13" style="font-weight:700;fill:#16181a">${c.ours}</text>
    <rect x="${L}" y="20" width="${R - L}" height="10" rx="3" fill="#dfe1de"/><rect x="${L}" y="20" width="${xt - L}" height="10" rx="3" fill="#1f8a4c"/>
    ${c.marks.map((v) => `<line x1="${x(v)}" x2="${x(v)}" y1="15" y2="35" stroke="#16181a" stroke-width="2.5"/>`).join('')}
    <text x="${L}" y="48" font-size="11.5">${c.lo_t}</text><text x="${R}" y="48" text-anchor="end" font-size="11.5">${c.hi_t}</text></svg>`);
}

function metricCards(list) {
  const pics = { pairs: picPairs, order: picOrder, first: picFirst };
  return h('div', { class: 'metrics wide' }, list.map((m) => {
    const p = pics[m.pic]();
    return h('div', { class: 'mcard' },
      h('h3', {}, m.name, h('small', {}, m.aka)),
      h('p', { class: 'asks2' }, m.asks),
      h('a', { class: 'used', href: `#/explain/${m.to}` }, h('b', {}, 'Used for: '), rich(m.used)),
      h('p', { class: 'lab' }, 'A small example'), p.el,
      h('p', { class: 'cap2' }, rich(m.cap.replace('{rho}', p.rho))),
      h('p', { class: 'lab' }, 'How it is worked out'),
      h('ol', {}, m.steps.map((t) => h('li', {}, rich(t)))),
      h('p', { class: 'lab' }, 'Where we are'), scaleBar(m.scale),
      h('p', { class: 'note2' }, rich(m.scale.note)));
  }));
}

export async function mount(root, params = []) {
  const [docR, realR, tkR, testsR] = await Promise.all([fetch('explain.json'), fetch('results/explain.json'), fetch('results/techniques_examples.json'), fetch('results/tests.json')]);
  if (!docR.ok) { root.append(h('div', { class: 'empty' }, h('h2', {}, 'The explanations are missing'), h('p', {}, 'web/explain.json could not be loaded.'))); return; }
  const doc = await docR.json();
  const real = realR.ok ? await realR.json() : null;
  const TK = tkR.ok ? await tkR.json() : {};
  const TESTS = testsR.ok ? Object.fromEntries((await testsR.json()).tests.filter((t) => t.ds === 'overnight').map((t) => [t.id, t])) : {};
  const sections = doc.sections;
  let st = { a: {} };
  try { st = { ...st, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { /* private mode: kept for this visit only */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch { /* same */ } };
  const order = new Map();
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let clips = new IntersectionObserver(() => {});
  const watchClips = () => { clips.disconnect(); clips = new IntersectionObserver((es) => es.forEach((e) => {
    const v = e.target; if (e.isIntersecting && !v.dataset.off) v.play().catch(() => {}); else v.pause(); }), { threshold: 0.5 }); };
  let current = null;
  const questions = (s) => s.parts.filter((b) => b.q);
  const done = (s) => questions(s).length > 0 && questions(s).every((q) => st.a[q.id] != null);

  function table(t) {
    return h('div', { class: 'scroll-x wide' }, h('table', {},
      t.head && h('thead', {}, h('tr', {}, t.head.map((c) => h('th', {}, rich(c))))),
      h('tbody', {}, t.rows.map((r) => h('tr', {}, r.map((c) => h('td', {}, rich(String(c)))))))));
  }
  function figure(f) {
    const well = h('div', { class: 'well' });
    const img = h('img', { src: `results/${f.img}.webp`, alt: String(f.cap || '').replace(/\*\*/g, ''), loading: 'lazy' });
    if (f.img.endsWith('_hist')) well.style.background = '#fff';
    img.addEventListener('error', () => well.replaceWith(h('p', { class: 'note muted' }, `Picture missing (${f.img}).`)));
    well.append(img);
    return h('figure', {}, well, h('figcaption', {}, rich(f.cap || '')));
  }
  function pics(list, w) {
    const narrow = list.some((f) => /^(lamella_|tech_c)/.test(f.img));   // tall, thin crops: keep them small
    const px = w || (narrow ? 170 : 300);
    return h('div', { class: `pics wide${narrow ? ' narrow' : ''}${list.length === 1 ? ' solo' : ''}`, style: { gridTemplateColumns: `repeat(${list.length}, minmax(0, ${px}px))` } }, list.map(figure));
  }
  function board() {
    const B = doc.board;
    return h('div', { class: 'wide' },
      h('div', { class: 'board' }, h('span'), B.cols.map((c) => h('div', { class: 'hd' }, c)),
        B.rows.flatMap((r) => [h('a', { class: 'rowh', href: `#/explain/${r.to}` }, h('b', {}, r.name), h('span', {}, r.metric)),
          ...r.cells.map(([cls, v, t]) => h('div', { class: `cell ${cls}` }, h('div', { class: 'v' }, v), h('div', { class: 't' }, t)))])),
      h('div', { class: 'legend' }, B.legend.map(([cls, t]) => h('span', {}, h('i', { style: { background: cls === 'win' ? 'var(--good)' : cls === 'weak' ? '#c9a227' : 'var(--muted)' } }), t))));
  }
  function io() {
    const I = doc.io, box = ([t, x]) => h('div', { class: 'box' }, h('b', {}, t), h('span', {}, x));
    return h('div', { class: 'io wide' }, h('div', { class: 'col' }, I.in.map(box)), h('div', { class: 'arrow' }, '→'),
      h('div', { class: 'box mid' }, h('b', {}, I.mid[0]), h('span', {}, I.mid[1])), h('div', { class: 'arrow' }, '→'), h('div', { class: 'col' }, I.out.map(box)));
  }
  /** One technique: a short clip (picture, two masks, what it looks at, its number), then one line of results. The words are behind "More". */
  function tech(t) {
    const ex = TK[t.id] || {}, test = TESTS[t.id];
    const cap = (x) => `It says: **${x.says}**.`;
    const goodName = ex.good && ex.good.who === 'proofread' ? 'The corrected mask' : 'The best model mask';
    let show;
    if (t.table && ex.table) show = h('div', { class: 'tbl' },
      h('table', {}, h('thead', {}, h('tr', {}, h('th', {}, 'Overlap between'), ex.table.names.map((n) => h('th', {}, n.replace('_', ' '))))),
        h('tbody', {}, ex.table.rows.map((r, i) => h('tr', {}, h('td', {}, ex.table.names[i].replace('_', ' ')), r.map((v, j) => h('td', { class: i !== j && (ex.table.names[i] === ex.bad.who || ex.table.names[j] === ex.bad.who) ? 'lo' : null }, i === j ? '–' : v.toFixed(2))))))),
      h('p', {}, h('span', { class: 'who b lab' }, 'The bad mask'), rich(cap(ex.bad))), h('p', {}, h('span', { class: 'who g lab' }, goodName), rich(cap(ex.good))));
    else {
      const v = h('video', { src: `results/tkv_${t.id}.mp4`, poster: `results/tkv_${t.id}.webp`, preload: 'none', playsinline: true, loop: true, 'aria-label': `${t.name}: ${t.asks}` });
      v.muted = true;
      v.addEventListener('click', () => { if (v.paused) { v.dataset.off = ''; v.play().catch(() => {}); } else { v.dataset.off = '1'; v.pause(); } });
      if (still) v.controls = true; else clips.observe(v);
      show = h('div', { class: 'clip' }, v);
    }
    const TAG = { right: ['', 'Tells them apart here'], same: ['same', 'Sees no difference here'], fooled: ['fooled', 'Points the wrong way here'], differs: ['differs', 'Measures a clear difference'] };
    const tag = !t.own && ex.tag && TAG[ex.tag];
    const sc = test && test.detail.filter(([k, v]) => k.startsWith('Spot bad masks') && v !== 'n/a').map(([k, v]) => [k.split(', ')[1], v.replace('AUROC ', '')]);
    return h('div', { class: 'tech wide' },
      h('div', { class: 'hd' }, h('h3', {}, t.name), h('span', { class: 'needs' }, t.needs)),
      show,
      h('div', { class: 'res' }, tag && h('span', { class: `tag ${tag[0]}` }, tag[1]),
        sc && sc.length ? h('span', { class: 'scores' }, 'Spots bad masks: ', sc.flatMap(([ds, v], k) => [k ? ' · ' : '', `${ds} `, h('b', {}, v)])) : null),
      h('details', {}, h('summary', {}, 'More'),
        h('p', {}, h('span', { class: 'lab' }, 'It asks'), t.asks),
        h('p', {}, h('span', { class: 'lab' }, 'Colours'), rich(t.read)),
        t.two && h('p', {}, h('span', { class: 'lab' }, 'Careful'), 'Neither a high nor a low value is good by itself. The judge compares with what is normal for this kind of object.'),
        h('p', {}, h('span', { class: 'lab' }, 'In the judge'), t.judge, ' In our code: ', h('code', {}, t.id), '.'),
        sc && sc.length ? h('p', {}, h('span', { class: 'lab' }, 'The numbers'), 'How often it gives a bad mask the worse score: 0.5 is luck, 1 is always. Measured on masks from models we trained.') : null));
  }
  function flow() {
    const F = doc.flow;
    return h('div', { class: 'flow wide' },
      h('div', { class: 'box in' }, h('small', {}, 'You give it'), h('b', {}, F.in[0]), F.in[1]),
      h('div', { class: 'arrow' }, '→'),
      h('div', {}, h('div', { class: 'box', style: { marginBottom: '6px', textAlign: 'center', fontWeight: '600' } }, F.ask),
        h('div', { class: 'lanes' }, F.lanes.map(([t, x]) => h('div', { class: 'lane' }, h('span', {}, t), h('span', {}, rich(x)))))),
      h('div', { class: 'arrow' }, '→'),
      h('div', { class: 'box outb' }, h('small', {}, 'You get'), F.out.map(([t, to]) => h('a', { href: to }, t))));
  }
  function dice() {
    const pic = svg(`<svg viewBox="0 -12 250 162" role="img" aria-label="Two overlapping shapes: the mask and the answer. The shared part is 80 of 100 in each.">
      <circle cx="95" cy="75" r="62" fill="#2f6bff" fill-opacity="0.55"/><circle cx="155" cy="75" r="62" fill="none" stroke="#e8590c" stroke-width="5"/>
      <text x="52" y="80" text-anchor="middle" font-size="13" style="fill:#fff;font-weight:600">20</text><text x="125" y="80" text-anchor="middle" font-size="15" style="fill:#fff;font-weight:600">80</text><text x="198" y="80" text-anchor="middle" font-size="13" style="fill:#e8590c;font-weight:600">20</text>
      <text x="60" y="0" text-anchor="middle" font-size="12" style="fill:#2f6bff;font-weight:600">the answer: 100</text><text x="190" y="0" text-anchor="middle" font-size="12" style="fill:#e8590c;font-weight:600">a mask: 100</text></svg>`);
    return h('div', { class: 'demo dice' }, pic,
      h('div', { class: 'f' }, h('div', {}, h('b', {}, 'Dice'), ' = 2 × shared ÷ (mask + answer)'), h('div', {}, '= 2 × 80 ÷ (100 + 100)'), h('div', { class: 'r' }, '= 0.80'),
        h('p', { class: 'fine' }, 'A drawing, not data. Blue is always the answer on this site.')));
  }
  function whisk() {
    return h('div', { class: 'demo whisk wide' }, h('p', { class: 'cap' }, 'Four of our numbers with their 95% intervals'),
      doc.whisk.map((w) => { const x = (v) => `${(100 * (v - w.min)) / (w.max - w.min)}%`;
        return h('div', { class: 'row' }, h('span', {}, w.name),
          h('div', { class: 'track' }, h('div', { class: 'lk', style: { left: x(w.luck) } }), h('div', { class: 'iv', style: { left: x(w.lo), width: `calc(${x(w.hi)} - ${x(w.lo)})` } }), h('div', { class: 'pt', style: { left: x(w.v) } })),
          h('div', { class: 'n' }, h('b', {}, `${w.v}${w.unit}`), ` (${w.lo} to ${w.hi}${w.unit})`)); }),
      h('p', { class: 'fine' }, 'Dot: our number. Bar: where it could plausibly be. Dashed: luck. All four clear luck; none is as exact as one number suggests.'));
  }
  function choice(q) {
    if (!order.has(q.id)) order.set(q.id, shuffle(q.options.map((_, i) => i)));
    const fb = h('p', { class: 'fb', role: 'status' });
    const show = (i) => {
      const o = q.options[i];
      btns.forEach((b, k) => b.setAttribute('aria-pressed', String(order.get(q.id)[k] === i)));
      fb.className = `fb ${o.ok ? 'good' : 'bad'}`;
      fb.replaceChildren(h('b', {}, o.ok ? 'Right. ' : 'Not quite. '), ...rich(o.why));
    };
    const btns = order.get(q.id).map((i) => h('button', { class: 'btn opt', 'aria-pressed': 'false', onclick: () => {
      if (st.a[q.id] == null) { st.a[q.id] = i; save(); drawRail(); }
      show(i);
    } }, rich(q.options[i].t)));
    if (st.a[q.id] != null && q.options[st.a[q.id]]) show(st.a[q.id]);
    return h('div', { class: 'q' }, h('p', { class: 'kick' }, 'Check yourself'), h('p', { class: 'ask' }, rich(q.q)), h('div', { class: 'opts' }, btns), fb);
  }
  function demo(name) {
    if (name === 'gain') return demoGain(doc);
    if (name === 'yardstick') return demoYardstick();
    if (!real) return h('p', { class: 'note muted' }, 'Demo data missing (results/explain.json).');
    if (name === 'pairs') return demoPairs(real);
    if (name === 'threshold') return demoThreshold(real);
    if (name === 'order') return demoOrder(real, doc.order_methods);
    return null;
  }
  function block(b) {
    if (typeof b === 'string') return h('p', {}, rich(b));
    if (b.h) return h('h2', {}, b.h);
    if (b.rule) return h('p', { class: 'rule' }, rich(b.rule));
    if (b.table) return table(b.table);
    if (b.metrics) return metricCards(b.metrics);
    if (b.imgs) return pics(b.imgs, b.w);
    if (b.board) return board();
    if (b.demo) return demo(b.demo);
    if (b.tiles) return h('div', { class: 'tiles wide' }, b.tiles.map((t) => h('div', { class: `tile ${t.cls || ''}` }, h('div', { class: 'v' }, t.v), h('div', { class: 's' }, t.small), h('p', {}, rich(t.t)))));
    if (b.steps) return h('div', { class: 'steps3 wide' }, b.steps.map(([t, p]) => h('div', {}, h('b', {}, t), h('span', {}, p))));
    if (b.say) return h('div', {}, h('h2', {}, 'Say it right'),
      h('div', { class: 'say wide' }, h('div', { class: 'hd' }, 'Say'), h('div', { class: 'hd' }, 'Not'), b.say.flatMap(([y, n]) => [h('div', { class: 'y' }, rich(y)), h('div', { class: 'n' }, rich(n))])));
    if (b.asked) return h('div', {}, b.asked.map(([q, a]) => h('details', {}, h('summary', {}, q), h('p', {}, rich(a)))));
    if (b.list) return h('div', { class: 'wide' }, b.list.map((x) => h('div', { class: `item${x.img ? ' pic' : ''}` },
      x.img && h('div', { class: 'well' }, h('img', { src: `results/${x.img}.webp`, alt: '', loading: 'lazy' })), h('h3', {}, x.t), x.lines.map((s) => h('p', {}, rich(s))))));
    if (b.flow) return flow();
    if (b.io) return io();
    if (b.techs) return h('div', { class: 'wide' }, b.techs.map(tech));
    if (b.dice) return dice();
    if (b.databar) return h('div', { class: 'databar wide' }, doc.databar.map(([n, t, cls]) => h('div', { class: cls, style: { flex: `${n} 1 0` } }, h('b', {}, n), h('span', {}, t))));
    if (b.folds) return h('div', { class: 'demo' }, h('p', { class: 'cap' }, 'The 42 dev sequences in 5 folds'),
      h('div', { class: 'folds' }, [0, 1, 2, 3, 4].map((k) => h('div', { class: 'r' }, h('span', {}, `Round ${k + 1}`), [0, 1, 2, 3, 4].map((j) => h('i', { class: j === k ? 't' : null }))))),
      h('p', { class: 'fine' }, 'Light: the choice is made here. Dark: it is scored here. Every sequence is scored exactly once, by a rule that never saw it.'));
    if (b.whisk) return whisk();
    if (b.terms) return h('dl', { class: 'terms wide' }, b.terms.flatMap(([t, m]) => [h('dt', {}, t), h('dd', {}, rich(m))]));
    if (b.q) return choice(b);
    return null;
  }

  const rail = h('nav', { class: 'rail', 'aria-label': 'Explain sections' });
  const select = h('select', { 'aria-label': 'Section', onchange: () => go(select.value) });
  const stage = h('div', { class: 'stage' });
  const go = (id) => { location.hash = `#/explain/${id}`; };
  const step = (d) => { const i = sections.indexOf(current) + d; if (sections[i]) go(sections[i].id); };

  function drawRail() {
    const withQ = sections.filter((s) => questions(s).length), n = withQ.filter(done).length;
    rail.replaceChildren(h('div', { class: 'left num' }, n === withQ.length ? 'Every check answered' : `${n} of ${withQ.length} checks answered`),
      ...sections.map((s) => h('button', { 'aria-current': s === current ? 'true' : null, onclick: () => go(s.id) },
        h('span', { class: 't' }, s.title, h('small', {}, s.sub)), done(s) && [icon('check', 16), h('span', { class: 'sr' }, 'answered')])));
    select.replaceChildren(...sections.map((s) => h('option', { value: s.id, selected: s === current }, s.title + (done(s) ? ' (answered)' : ''))));
  }
  function draw(s) {
    current = s; watchClips();
    const i = sections.indexOf(s), prev = sections[i - 1], next = sections[i + 1];
    stage.replaceChildren(...[
      h('div', { class: 'stepper' },
        h('button', { class: 'btn', disabled: !prev, 'aria-label': 'Previous section', onclick: () => step(-1) }, icon('prev')), select,
        h('button', { class: 'btn', disabled: !next, 'aria-label': 'Next section', onclick: () => step(1) }, icon('next'))),
      h('h1', {}, s.title.replace(/^\d\. /, '')),
      s.ask && h('div', { class: 'asks' }, h('small', {}, `The organisers ask, expected output ${s.title[0]} of 4`), h('q', {}, s.ask)),
      s.intro && h('p', { class: 'lede' }, rich(s.intro)),
      ...s.parts.map(block),
      h('div', { class: 'foot' },
        prev ? h('button', { class: 'btn', onclick: () => step(-1) }, icon('prev'), prev.title) : h('span'),
        next && h('button', { class: 'btn', onclick: () => step(1) }, `Next: ${next.title}`, icon('next'))),
    ].flat().filter(Boolean));
    drawRail();
    stage.scrollTop = 0; root.scrollTop = 0;
  }
  function route(p = []) {
    const s = sections.find((x) => x.id === p[0]) || current || sections[0];
    if (s !== current) draw(s);
  }

  root.append(h('style', {}, CSS), h('div', { class: 'split xp' }, rail, stage));
  route(params);
  return { route };
}
