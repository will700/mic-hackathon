// Explain tab: interactive guide to challenge 1.8, our shipped judge, techniques, metrics and caveats.
// All words, numbers and interactive specs live in ../explain.json so teammates can update facts without editing code.
// Real mask data lives in results/explain.json (workspaces/will/explain-figs/make_explain_data.py).
import { h, icon, isPhone } from '../lib.js';
import { makeDiagrams, DIAGRAM_CSS } from './explain_diagrams.js';

const CSS = `
.xp [hidden] { display: none !important; }
.xp .rail { display: flex; flex-direction: column; }
.xp .rail .rail-head { padding: 12px 12px 10px; border-bottom: 1px solid var(--line); background: var(--surface); position: sticky; top: 0; z-index: 2; }
.xp .rail .rail-stat { font-size: 13px; color: var(--muted); margin-bottom: 6px; display: flex; justify-content: space-between; align-items: baseline; }
.xp .rail .rail-bar { height: 5px; background: var(--bg); border-radius: 99px; overflow: hidden; }
.xp .rail .rail-bar i { display: block; height: 100%; background: var(--good); transition: width .2s ease; }
.xp .rail .grp { padding: 12px 12px 4px; font-size: 12px; font-weight: 600; color: var(--muted); letter-spacing: .01em; border-bottom: 1px solid var(--line); background: var(--bg); }
.xp .rail button { align-items: flex-start; min-height: 44px; padding: 9px 12px; }
.xp .rail .t { flex: 1; line-height: 1.3; }
.xp .rail small { display: block; color: var(--muted); font-size: 12px; margin-top: 2px; line-height: 1.3; }
.xp .rail .chk { color: var(--good); flex: none; margin-top: 2px; }

.xp .stage { position: relative; padding: 0 24px 56px; }
.xp .readbar { position: sticky; top: 0; z-index: 4; height: 3px; margin: 0 -24px 18px; background: transparent; pointer-events: none; }
.xp .readbar i { display: block; height: 100%; width: 0; background: var(--ink); transition: width .08s linear; }
.xp .stage > * { max-width: 74ch; }
.xp .stage > .wide { max-width: 960px; }
.xp h1 { font-size: 28px; margin: 2px 0 10px; letter-spacing: -0.015em; }
.xp h2 { font-size: 19px; margin: 32px 0 10px; scroll-margin-top: 20px; }
.xp .stepper { display: none; gap: 8px; margin-bottom: 12px; }
.xp .stepper select { flex: 1; min-width: 0; }
.xp .toc { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 16px; padding: 8px 0; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
.xp .toc button { font: inherit; font-size: 13px; padding: 4px 10px; min-height: 32px; border: 1px solid var(--line); border-radius: 99px; background: var(--surface); color: var(--muted); cursor: pointer; }
.xp .toc button:hover { color: var(--ink); border-color: var(--muted); }

.xp .asks { margin: 0 0 14px; padding: 11px 14px; background: var(--surface); border: 1px solid var(--line); border-left: 3px solid var(--ink); border-radius: var(--radius); }
.xp .asks small { display: block; color: var(--muted); font-size: 12px; margin-bottom: 2px; }
.xp .asks q { font-size: 16px; font-weight: 500; quotes: none; }
.xp .lede { font-size: 17px; line-height: 1.5; color: var(--ink); margin-bottom: 14px; }
.xp .rule { border-left: 3px solid var(--ink); padding: 6px 0 6px 14px; font-weight: 500; background: var(--surface); border-radius: 0 var(--radius) var(--radius) 0; padding-right: 12px; }
.xp code { font: 13px ui-monospace, SFMono-Regular, Menlo, monospace; background: var(--surface); padding: 1px 5px; border: 1px solid var(--line); border-radius: 3px; }
.xp table { margin: 0 0 14px; font-size: 14px; }
.xp .pics { display: grid; gap: 10px; margin: 0 0 14px; }
.xp figure { margin: 0; min-width: 0; }
.xp figure .well { cursor: zoom-in; }
.xp figure .well:hover::after { content: 'Zoom'; position: absolute; right: 8px; bottom: 8px; padding: 2px 8px; border-radius: 3px; background: rgba(10,11,12,.78); color: #fff; font-size: 12px; pointer-events: none; }
.xp figcaption { font-size: 13px; padding: 6px 0 0; color: var(--muted); line-height: 1.4; }
.xp figcaption b { color: var(--ink); font-weight: 600; }

/* Scorecard & KPI tiles */
.xp .tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; margin: 0 0 16px; }
.xp .tile { background: var(--surface); border: 1px solid var(--line); border-left: 5px solid var(--good); border-radius: var(--radius); padding: 12px 14px; }
.xp .tile.weak { border-left-color: #c9a227; }
.xp .tile.mark { border-left-color: var(--muted); }
.xp .tile.bad { border-left-color: var(--bad); }
.xp .tile .v { font-size: 26px; font-weight: 600; line-height: 1.08; font-variant-numeric: tabular-nums; }
.xp .tile .s { font-size: 12px; color: var(--muted); margin: 3px 0 6px; font-weight: 500; }
.xp .tile p { margin: 0; font-size: 13px; color: var(--muted); line-height: 1.4; }
.xp .tile p b { color: var(--ink); }

.xp .steps3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 0 0 14px; }
.xp .steps3 > div { background: var(--surface); border: 1px solid var(--line); border-top: 4px solid var(--good); border-radius: var(--radius); padding: 11px 13px; }
.xp .steps3 > div:nth-child(2) { border-top-color: #c9a227; }
.xp .steps3 > div:nth-child(3) { border-top-color: var(--bad); }
.xp .steps3 b { display: block; font-size: 16px; margin-bottom: 2px; }
.xp .steps3 span { font-size: 13px; color: var(--muted); }

.xp .say { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 10px; margin: 0 0 14px; font-size: 14px; }
.xp .say .hd { font-size: 12px; font-weight: 600; color: var(--muted); padding: 0 2px; }
.xp .say .y, .xp .say .n { padding: 9px 12px; border-radius: var(--radius); background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--good); }
.xp .say .n { border-left-color: var(--bad); color: var(--muted); }

/* Copy-ready pitch cards */
.xp .copy-bar { display: flex; justify-content: flex-end; margin-bottom: 8px; }
.xp .ccards { display: grid; gap: 10px; margin: 0 0 16px; }
.xp .ccard { background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--ink); border-radius: var(--radius); padding: 12px 14px; }
.xp .ccard .chd { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 6px; }
.xp .ccard h3 { margin: 0; font-size: 15px; }
.xp .ccard p { margin: 0; font-size: 14px; max-width: none; }
.xp .copy-btn { font-size: 13px; padding: 3px 10px; min-height: 32px; }

.xp details { border-top: 1px solid var(--line); }
.xp details:last-of-type { border-bottom: 1px solid var(--line); margin-bottom: 14px; }
.xp summary { cursor: pointer; padding: 11px 0; min-height: 44px; font-weight: 500; }
.xp details p { margin: 0 0 12px; }
.xp .item { border-top: 1px solid var(--line); padding: 12px 0 2px; }
.xp .item h3 { font-size: 16px; margin-bottom: 6px; }
.xp .item p { margin-bottom: 6px; }

/* Quiz check */
.xp .q { border-top: 1px solid var(--line); padding: 16px 0 4px; margin-top: 24px; }
.xp .q .kick { font-size: 12px; font-weight: 600; color: var(--muted); margin: 0 0 4px; }
.xp .ask { font-weight: 500; margin-bottom: 8px; }
.xp .opts { display: grid; gap: 6px; margin-bottom: 8px; }
.xp .opt { justify-content: flex-start; text-align: left; min-height: 44px; white-space: normal; }
.xp .fb { min-height: 22px; font-size: 14px; }
.xp .fb.good b { color: var(--good); } .xp .fb.bad b { color: var(--bad); }

/* Summary scorecard board */
.xp .board { display: grid; grid-template-columns: 12.5em repeat(3, minmax(0, 1fr)); gap: 6px; margin: 4px 0 8px; }
.xp .board .hd { font-size: 13px; font-weight: 600; color: var(--muted); padding: 0 4px; align-self: end; }
.xp .board a.rowh { text-decoration: none; align-self: center; font-weight: 600; font-size: 14px; padding: 6px 4px; border-radius: var(--radius); }
.xp .board a.rowh:hover { background: var(--surface); }
.xp .board a.rowh:hover b { text-decoration: underline; }
.xp .board a.rowh span { display: block; font-weight: 400; font-size: 12px; color: var(--muted); margin-top: 1px; }
.xp .cell { border-radius: var(--radius); padding: 10px 12px; background: var(--surface); border: 1px solid var(--line); border-left: 5px solid var(--good); }
.xp .cell.weak { border-left-color: #c9a227; }
.xp .cell.mark { border-left-color: var(--muted); }
.xp .cell .v { font-size: 21px; font-weight: 600; font-variant-numeric: tabular-nums; line-height: 1.15; }
.xp .cell .t { font-size: 12px; color: var(--muted); margin-top: 2px; line-height: 1.35; }
.xp .legend { display: flex; gap: 6px 16px; font-size: 12px; color: var(--muted); flex-wrap: wrap; margin-bottom: 12px; }
.xp .legend i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }

/* Interactive demo panels */
.xp .demo { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 15px 16px; margin: 0 0 16px; }
.xp .demo .cap { font-size: 13px; font-weight: 600; color: var(--muted); margin: 0 0 10px; }
.xp .demo svg { display: block; width: 100%; max-width: 720px; height: auto; overflow: visible; }
.xp .demo .axis { font-size: 12px; color: var(--muted); margin: 4px 0 8px; }
.xp .demo svg text { font-family: var(--font); fill: var(--muted); }
.xp .demo .tools { margin: 10px 0 8px; }
.xp .demo .out { font-size: 14px; min-height: 44px; margin: 0; }
.xp .demo .out b { font-variant-numeric: tabular-nums; }
.xp .demo .fine { font-size: 12px; color: var(--muted); margin: 8px 0 0; line-height: 1.4; }
.xp .demo .big { font-size: 26px; font-weight: 600; font-variant-numeric: tabular-nums; line-height: 1.05; }
.xp .demo .stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 10px; }
.xp .demo .stats > div { border-left: 3px solid var(--line); padding-left: 10px; }
.xp .demo .stats span { display: block; font-size: 12px; color: var(--muted); }
.xp .demo input[type="range"] { width: 100%; max-width: 720px; display: block; accent-color: var(--ink); }

/* 3-pile triage bar inside demoThreshold */
.xp .piles { display: flex; height: 24px; border-radius: 4px; overflow: hidden; margin: 10px 0 6px; border: 1px solid var(--line); font-size: 12px; font-weight: 600; color: #fff; }
.xp .piles > div { display: flex; align-items: center; justify-content: center; overflow: hidden; white-space: nowrap; transition: width .12s ease; }
.xp .piles .p-acc { background: var(--good); }
.xp .piles .p-rev { background: #c9a227; color: var(--ink); }
.xp .piles .p-rej { background: var(--bad); }

/* Interactive Judge Simulator */
.xp .sim-ctrls { display: grid; gap: 10px; margin-bottom: 14px; }
.xp .sim-row { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; }
.xp .sim-row .sl { width: 5.5em; font-size: 13px; font-weight: 600; color: var(--muted); flex: none; }
.xp .sim-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; margin-bottom: 12px; }
.xp .sim-card { background: var(--bg); border: 1px solid var(--line); border-top: 3px solid var(--ink); border-radius: var(--radius); padding: 9px 11px; }
.xp .sim-card small { display: block; font-size: 12px; color: var(--muted); margin-bottom: 2px; }
.xp .sim-card b { display: block; font-size: 14px; margin-bottom: 3px; }
.xp .sim-card span { display: block; font-size: 12px; color: var(--muted); line-height: 1.35; }
.xp .sim-card.good { border-top-color: var(--good); }
.xp .sim-card.warn { border-top-color: #c9a227; }
.xp .sim-card.bad { border-top-color: var(--bad); }
.xp .sim-foot { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px; }
.xp .sim-box { padding: 10px 12px; border-radius: var(--radius); border: 1px solid var(--line); background: var(--surface); border-left: 4px solid var(--good); font-size: 13px; line-height: 1.45; }
.xp .sim-box.warn { border-left-color: #c9a227; }
.xp .sim-box.bad { border-left-color: var(--bad); }
.xp .sim-box b.hd { display: block; font-size: 12px; color: var(--muted); margin-bottom: 3px; }

/* Interactive Before/After Curtain Compare */
.xp .cmp-bar { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px; }
.xp .cmp-stage { position: relative; background: var(--well); border-radius: var(--radius); overflow: hidden; user-select: none; touch-action: pan-y; max-width: 680px; }
.xp .cmp-stage img { display: block; width: 100%; height: auto; pointer-events: none; }
.xp .cmp-over { position: absolute; inset: 0; overflow: hidden; }
.xp .cmp-over img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.xp .cmp-line { position: absolute; top: 0; bottom: 0; width: 2px; background: #fff; box-shadow: 0 0 0 1px rgba(0,0,0,.55); pointer-events: none; }
.xp .cmp-knob { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 34px; height: 34px; border-radius: 50%; background: var(--surface); border: 2px solid var(--ink); display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 700; color: var(--ink); box-shadow: 0 2px 6px rgba(0,0,0,.35); }
.xp .cmp-lbl { position: absolute; bottom: 8px; padding: 3px 8px; border-radius: 3px; background: rgba(10,11,12,.78); color: #fff; font-size: 12px; max-width: 46%; line-height: 1.25; pointer-events: none; }
.xp .cmp-lbl.l { left: 8px; } .xp .cmp-lbl.r { right: 8px; text-align: right; }
.xp .cmp-range { margin: 8px 0 4px; max-width: 680px !important; }
.xp .cmp-side { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; max-width: 760px; }
.xp .cmp-flicker { max-width: 680px; }

/* Metric sensitivity panel */
.xp .ms-bars { display: grid; gap: 10px; margin: 12px 0 8px; }
.xp .ms-row { display: grid; grid-template-columns: 7em minmax(0, 1fr) 5.5em; gap: 10px; align-items: center; font-size: 14px; }
.xp .ms-track { position: relative; height: 22px; background: var(--bg); border-radius: 3px; border: 1px solid var(--line); }
.xp .ms-zero { position: absolute; top: -3px; bottom: -3px; border-left: 2px dashed var(--muted); }
.xp .ms-fill { position: absolute; top: 2px; bottom: 2px; border-radius: 2px; transition: left .2s ease, width .2s ease, background-color .2s ease; }
.xp .ms-val { font-variant-numeric: tabular-nums; font-weight: 600; text-align: right; }
.xp .ms-note { grid-column: 1 / -1; font-size: 12px; color: var(--muted); margin-top: -6px; }

/* Lab calibration panel */
.xp .cal-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 10px 0 12px; }
.xp .cal-stat { background: var(--bg); border: 1px solid var(--line); border-left: 4px solid var(--good); border-radius: var(--radius); padding: 9px 11px; }
.xp .cal-stat.bad { border-left-color: var(--bad); }
.xp .cal-stat.weak { border-left-color: #c9a227; }
.xp .cal-stat b { display: block; font-size: 20px; font-variant-numeric: tabular-nums; }
.xp .cal-stat span { font-size: 12px; color: var(--muted); }
.xp .cal-steps { margin: 0 0 8px; padding-left: 1.3em; font-size: 14px; }
.xp .cal-steps li { margin-bottom: 4px; }

/* Gain bars & yardstick & metric cards */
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

.xp .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; margin: 0 0 14px; }
.xp .mcard { background: var(--surface); border: 1px solid var(--line); border-top: 4px solid var(--ink); border-radius: var(--radius); padding: 12px 14px; display: flex; flex-direction: column; min-width: 0; }
.xp .mcard h3 { font-size: 18px; margin: 0; }
.xp .mcard h3 small { font-weight: 400; font-size: 12px; color: var(--muted); margin-left: 6px; }
.xp .mcard .asks2 { font-weight: 500; margin: 4px 0 8px; font-size: 14px; }
.xp .mcard .lab { font-size: 12px; font-weight: 600; color: var(--muted); margin: 10px 0 3px; }
.xp .mcard a.used { display: block; font-size: 13px; text-decoration: none; padding: 7px 9px; background: var(--bg); border-radius: var(--radius); }
.xp .mcard a.used:hover { text-decoration: underline; }
.xp .mcard ol { margin: 0; padding-left: 1.3em; font-size: 13px; flex: 1; }
.xp .mcard li { margin-bottom: 4px; }
.xp .mcard svg { display: block; width: 100%; max-width: 330px; height: auto; overflow: visible; }
.xp .mcard svg text { font-family: var(--font); fill: var(--muted); }
.xp .mcard .cap2, .xp .mcard .note2 { font-size: 13px; color: var(--muted); margin: 4px 0 0; }
.xp .mcard .cap2 b { color: var(--ink); }

/* Techniques filterable explorer */
.xp .tf-bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin: 0 0 12px; padding: 10px 12px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); }
.xp .tf-pills { display: flex; flex-wrap: wrap; gap: 5px; flex: 1; }
.xp .tf-bar input[type="search"] { font: inherit; font-size: 14px; padding: 6px 10px; min-height: 36px; border: 1px solid var(--line); border-radius: var(--radius); background: var(--bg); color: var(--ink); min-width: 190px; }
.xp .tf-matrix { margin-bottom: 16px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 4px 12px; }
.xp .tf-matrix tr.jump { cursor: pointer; }
.xp .tf-matrix tr.jump:hover { background: var(--bg); }
.xp .pill { display: inline-block; font-size: 12px; font-weight: 500; padding: 2px 8px; border-radius: 99px; background: var(--bg); border: 1px solid var(--line); color: var(--ink); white-space: nowrap; }
.xp .pill.shipped { background: #e8f4ec; border-color: #b7dec4; color: #166236; }
.xp .pill.fallback { background: #f7f3e2; border-color: #e4d49b; color: #755b09; }
.xp .pill.dropped { background: var(--bg); color: var(--muted); }

.xp .tech { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 14px 16px 8px; margin: 0 0 14px; max-width: 880px !important; scroll-margin-top: 20px; }
.xp .tech .hd { display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; margin-bottom: 4px; }
.xp .tech h3 { font-size: 18px; margin: 0; }
.xp .tech .needs { font-size: 12px; color: var(--muted); }
.xp .tech .oneq { font-size: 14px; color: var(--ink); margin: 0 0 10px; }
.xp .tech .clip { position: relative; border: 1px solid var(--line); border-radius: 4px; overflow: hidden; background: #fff; }
.xp .tech .clip video { display: block; width: 100%; height: auto; cursor: pointer; background: #fff; }
.xp .tech .clip-bar { display: flex; align-items: center; gap: 10px; padding: 6px 10px; background: var(--bg); border-top: 1px solid var(--line); font-size: 12px; color: var(--muted); }
.xp .tech .clip-btn { font-size: 12px; padding: 3px 9px; min-height: 30px; }
.xp .tech .clip-prog { flex: 1; height: 4px; background: var(--line); border-radius: 99px; overflow: hidden; }
.xp .tech .clip-prog i { display: block; height: 100%; width: 0; background: var(--ink); }
.xp .tech .res { display: flex; flex-wrap: wrap; gap: 6px 12px; align-items: center; margin: 10px 0 4px; }
.xp .tech .tag { display: inline-block; font-size: 12px; font-weight: 600; padding: 2px 9px; border-radius: 99px; color: #fff; background: var(--good); box-shadow: none; }
.xp .tech .tag.same { background: #8a9096; } .xp .tech .tag.fooled { background: var(--bad); } .xp .tech .tag.differs { background: #9a7b00; }
.xp .tech .scores { font-size: 13px; color: var(--muted); }
.xp .tech .scores b { color: var(--ink); font-variant-numeric: tabular-nums; }
.xp .tech details { border-top: 0; border-bottom: 0 !important; margin: 0 !important; }
.xp .tech summary { font-size: 13px; font-weight: 500; color: var(--muted); padding: 6px 0; min-height: 34px; }
.xp .tech details p { font-size: 14px; margin: 0 0 9px; }
.xp .tech .lab { display: block; font-size: 12px; font-weight: 600; color: var(--muted); margin-bottom: 1px; }
.xp .tech .who.b { color: var(--bad); font-weight: 600; } .xp .tech .who.g { color: var(--good); font-weight: 600; }
.xp .tech table { font-size: 13px; margin: 0 0 8px; max-width: 440px; }
.xp .tech td, .xp .tech th { padding: 5px 10px 5px 0; }
.xp .tech td.lo { color: var(--bad); font-weight: 600; }
.xp .tech .tbl p { font-size: 14px; margin: 0 0 8px; }

/* Diagrams: IO, flow, dice, databar, folds, whiskers */
.xp .io { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1.1fr) auto minmax(0, 1fr); gap: 12px; align-items: center; margin: 4px 0 16px; }
.xp .io .col { display: grid; gap: 6px; }
.xp .io .box { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 9px 12px; font-size: 14px; }
.xp .io .box b { display: block; } .xp .io .box span { color: var(--muted); font-size: 12px; }
.xp .io .mid { border: 2px solid var(--ink); text-align: center; padding: 18px 12px; }
.xp .io .mid b { font-size: 16px; }
.xp .io .arrow { color: var(--muted); font-size: 20px; }

.xp .flow { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 2.2fr) auto minmax(0, 1.1fr); gap: 10px; align-items: center; margin: 4px 0 16px; }
.xp .flow .box { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; font-size: 14px; }
.xp .flow .box.in, .xp .flow .box.outb { border-color: var(--ink); }
.xp .flow .box b { display: block; }
.xp .flow .box small { color: var(--muted); font-size: 12px; font-weight: 600; display: block; margin-bottom: 4px; }
.xp .flow .lanes { display: grid; gap: 6px; }
.xp .flow .lane { display: grid; grid-template-columns: 10em minmax(0, 1fr); gap: 10px; background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--ink); border-radius: var(--radius); padding: 8px 12px; font-size: 14px; }
.xp .flow .lane span:first-child { font-weight: 600; }
.xp .flow .arrow { color: var(--muted); font-size: 20px; }
.xp .flow .outb a { display: block; padding: 3px 0; }

.xp .dice { display: grid; grid-template-columns: 250px minmax(0, 1fr); gap: 18px; align-items: center; }
.xp .dice .f { font-size: 15px; }
.xp .dice .f div { margin-bottom: 6px; }
.xp .dice .f .r { font-size: 18px; font-weight: 600; }
.xp .databar { display: flex; gap: 6px; margin: 0 0 12px; }
.xp .databar > div { border-radius: var(--radius); padding: 10px 12px; color: #fff; min-width: 0; }
.xp .databar .dev { background: var(--ink); } .xp .databar .hold { background: #8a9096; } .xp .databar .hidden { background: #c5cacd; color: var(--ink); border: 1px dashed var(--muted); }
.xp .databar b { display: block; font-size: 22px; line-height: 1.1; } .xp .databar span { font-size: 12px; }
.xp .folds { display: grid; gap: 5px; margin: 0 0 6px; max-width: 520px; }
.xp .folds .r { display: grid; grid-template-columns: 4.5em repeat(5, 1fr); gap: 4px; align-items: center; font-size: 12px; color: var(--muted); }
.xp .folds i { height: 20px; border-radius: 3px; background: #d6dad6; display: block; }
.xp .folds i.t { background: var(--ink); }
.xp .whisk .row { display: grid; grid-template-columns: minmax(0, 18.5em) minmax(0, 1fr) 9.5em; gap: 12px; align-items: center; padding: 7px 0; font-size: 14px; }
.xp .whisk .track { position: relative; height: 22px; }
.xp .whisk .track::before { content: ''; position: absolute; left: 0; right: 0; top: 10px; border-top: 1px solid var(--line); }
.xp .whisk .iv { position: absolute; top: 9px; height: 4px; background: var(--ink); border-radius: 2px; }
.xp .whisk .pt { position: absolute; top: 4px; width: 14px; height: 14px; margin-left: -7px; border-radius: 50%; background: var(--ink); border: 2px solid var(--surface); }
.xp .whisk .lk { position: absolute; top: -2px; bottom: -2px; border-left: 2px dashed var(--bad); }
.xp .whisk .n { font-variant-numeric: tabular-nums; font-size: 13px; color: var(--muted); }
.xp .whisk .n b { color: var(--ink); font-size: 15px; }

/* Searchable Glossary */
.xp dl.terms { display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: 0; margin: 0 0 12px; }
.xp dl.terms dt { font-weight: 600; padding: 10px 12px 10px 0; border-top: 1px solid var(--line); }
.xp dl.terms dd { margin: 0; padding: 10px 0; border-top: 1px solid var(--line); }

/* Footer nav & Lightbox */
.xp .foot { display: flex; flex-wrap: wrap; gap: 8px; justify-content: space-between; margin-top: 28px; padding-top: 14px; border-top: 1px solid var(--line); }
.xp .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }

.xp-lb { position: fixed; inset: 0; z-index: 999; background: rgba(10,11,12,.88); display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 20px; }
.xp-lb-box { max-width: min(96vw, 1120px); max-height: 92vh; display: flex; flex-direction: column; gap: 10px; }
.xp-lb-top { display: flex; justify-content: flex-end; }
.xp-lb-box img { display: block; max-width: 100%; max-height: calc(88vh - 80px); object-fit: contain; border-radius: var(--radius); background: var(--well); }
.xp-lb-cap { color: #e6e8ea; font-size: 14px; max-width: 72ch; margin: 0 auto; text-align: center; }
.xp-lb-cap b { color: #fff; }

@media (max-width: 760px) {
  .xp .rail { display: none; }
  .xp .stage { padding: 0 16px 44px; }
  .xp .readbar { margin: 0 -16px 12px; }
  .xp .stepper { display: flex; }
  .xp .pics:not(.narrow):not(.one) { grid-template-columns: repeat(2, minmax(0, 1fr)) !important; }
  .xp .pics.solo { grid-template-columns: 1fr !important; }
  .xp .io, .xp .flow { grid-template-columns: 1fr; }
  .xp .io .arrow, .xp .flow .arrow { justify-self: center; transform: rotate(90deg); line-height: 1; }
  .xp .flow .lane { grid-template-columns: 1fr; gap: 2px; }
  .xp .sim-grid { grid-template-columns: 1fr 1fr; }
  .xp .sim-foot { grid-template-columns: 1fr; }
  .xp .sim-row .sl { width: 100%; }
  .xp .cmp-side { grid-template-columns: 1fr; }
  .xp .cal-grid { grid-template-columns: 1fr; }
  .xp .ms-row { grid-template-columns: 5.5em minmax(0, 1fr) 4em; }
  .xp .dice { grid-template-columns: 1fr; }
  .xp .databar { flex-direction: column; } .xp .databar > div { flex: none !important; }
  .xp .whisk .row { grid-template-columns: 1fr; gap: 2px; padding: 9px 0; }
  .xp dl.terms { grid-template-columns: 1fr; } .xp dl.terms dd { border-top: 0; padding-top: 0; }
  .xp .say { grid-template-columns: 1fr; }
  .xp .say .hd { display: none; }
  .xp .say .n { margin-bottom: 8px; }
  .xp .say .n::before { content: 'Not: '; font-weight: 600; color: var(--bad); }
  .xp .steps3 { grid-template-columns: 1fr; }
  .xp .board { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 4px; }
  .xp .board > span:first-child { display: none; }
  .xp .board a.rowh { grid-column: 1 / -1; margin-top: 8px; }
  .xp .cell { padding: 7px 8px; border-left-width: 4px; }
  .xp .cell .v { font-size: 16px; }
  .xp .cell .t { font-size: 11px; }
  .xp .demo { padding: 12px; }
  .xp .demo .stats { grid-template-columns: 1fr; gap: 6px; }
  .xp .gain .row { grid-template-columns: 4.8em minmax(0, 1fr); }
  .xp .gain .n { grid-column: 2; }
  .xp .tf-bar input[type="search"] { width: 100%; }
  .xp .tech { padding: 12px 12px 6px; }
}
`;

const KEY = 'explain.v2';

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

/** Average ranks (ties share a rank), then Pearson on ranks = Spearman. */
function spearman(a, b) {
  const rank = (v) => {
    const o = v.map((x, i) => [x, i]).sort((p, q) => p[0] - q[0]);
    const r = Array(v.length);
    for (let i = 0; i < o.length;) {
      let j = i;
      while (j + 1 < o.length && o[j + 1][0] === o[i][0]) j++;
      for (let k = i; k <= j; k++) r[o[k][1]] = (i + j) / 2 + 1;
      i = j + 1;
    }
    return r;
  };
  const ra = rank(a), rb = rank(b), n = a.length, m = (n + 1) / 2;
  let sab = 0, saa = 0, sbb = 0;
  for (let i = 0; i < n; i++) { sab += (ra[i] - m) * (rb[i] - m); saa += (ra[i] - m) ** 2; sbb += (rb[i] - m) ** 2; }
  return saa && sbb ? sab / Math.sqrt(saa * sbb) : 0;
}

// ---------- Interactive Judge Decision Simulator ----------

function evalJudgePath(obj, cnt, src) {
  const own = src === 'own';
  const few = cnt === '1' || cnt === '2';
  const small3 = cnt === '3-5';

  if (obj === 'other') {
    return {
      rank: few ? ['Loose pieces + edges', 'Universal 1-mask recipe (`general.py`), no object ranges.'] : ['Agreement', 'Median overlap across the masks of this case.'],
      score: ['Unscaled rank order', 'No calibrated probability yet for an unseen object.'],
      map: few ? ['Image-edge mismatch', 'Highlights borders cutting across flat image.'] : ['Disagreement map', 'Marks pixels/voxels where masks disagree.'],
      verdict: ['Always Review', 'A person decides about every image.', 'warn'],
      perf: few
        ? 'Tested unchanged on 3 external real-label datasets (1 mask): SynapseNet 0.91, cell nuclei 0.86, MitoEM mitochondria 0.75.'
        : 'Tested unchanged on 3 external real-label datasets (all masks): SynapseNet 0.97, cell nuclei 0.88, MitoEM mitochondria 0.83.',
      caveat: 'No Accept limit exists for an unknown object, so every case goes to Review and a person decides.',
      caveatCls: 'warn',
    };
  }

  if (obj === 'lamella') {
    if (few) {
      return {
        rank: cnt === '1' ? ['1-mask checks (v5 avg)', 'Loose pieces alone scores 0.84; shipped 1-mask avg scores 0.74.'] : ['1-mask checks (2 masks)', 'Best 2-mask check is borders on real edges (75% of pairs).'],
        score: ['Unscaled z-score', 'No calibrated quality probability for 1 to 2 lamella masks.'],
        map: ['ONNX lamella reference', 'Shipped reference model flags likely wrong regions (80% in top 10%).'],
        verdict: ['Always Review', 'Never auto-accepts or rejects 1 to 2 lamella masks.', 'warn'],
        perf: 'Loose pieces spots bad single lamella masks at 0.84 AUROC (0.73 to 0.91). Fold reference map catches 80% of wrong pixels in top 10% area (vs 59% border-random).',
        caveat: 'Part of single-mask AUROC reflects image difficulty (image alone gets 0.73). On 1 to 2 masks, the app never decides by itself.',
        caveatCls: 'warn',
      };
    }
    return {
      rank: own
        ? ['One-piece + image fit (shipped)', 'Proposed E34 switch: Agreement wins on model-only pools (0.4% vs 2.1% lost).']
        : ['One-piece rule + image fit', 'Fred\'s rule drops broken slabs, then `energy_l1` picks the best pixel match.'],
      score: ['Agreement (isotonic)', 'Mean pixel agreement with the other masks, mapped to good-mask probability.'],
      map: ['Multi-mask disagreement', 'Marks disputed pixels; captures 63% of wrong pixels in top 10% (x4.2 random).'],
      verdict: own
        ? ['Review advised', 'Given-mask Accept breaks on weaker own models (45% bad strict).', 'bad']
        : ['Accept / Review / Reject', 'Balanced: 68% accepted (5.9% bad), 33 rejects (97% bad).', 'good'],
      perf: own
        ? 'On model-only pools (E34), agreement loses 0.40% pixels and puts worst first in 5/132, vs 2.09% and 39/132 for image fit. Shipped Accept rarely accepts own masks (0% below 99% right on strict models, 26 to 43% on weaker pools).'
        : 'Shipped judge puts the human-corrected mask first in 65.9% of 132 dev images (55.8% per sequence, +5.6 pts over v5; luck 25%), and spots worst-quarter model masks at 0.93 AUROC (0.87 to 0.96).',
      caveat: own
        ? 'Image fit was designed to spot a human-proofread mask among correlated models. When all masks come from your own models, use agreement ordering (`judge_with_reference_accept_agree`) and look through what is accepted.'
        : 'Drops from 65% on 8-bit images to 32% (26%/seq) on 16-bit images (6 sequences). E21 recommends routing 16-bit lamella straight to Review.',
      caveatCls: own ? 'bad' : 'warn',
    };
  }

  if (obj === 'vesicle') {
    if (few) {
      return {
        rank: ['Shipped ONNX reference', '2D U-Net trained on votes of other volumes + E25 extra-voxel penalty.'],
        score: ['Reference Dice (isotonic)', 'Overlap with reference model mapped to probability.'],
        map: ['Reference diff map', 'Catches 61% of real model errors in top 10% (75% on given masks).'],
        verdict: own
          ? ['Accept does not hold', 'Given-mask cut fails on own models (39% bad with 1 mask).', 'bad']
          : ['Accept or Review', 'Accepts from Dice cut (cautious / balanced / lenient).', 'good'],
        perf: 'Orders single given vesicle masks at 0.66 Spearman (0.53 to 0.75), rising to 0.71 with E25 extra-voxel penalty (vs 0.27 for v5 shape checks). Names error kind right 88 to 91%.',
        caveat: own
          ? 'E22 proved that fixed cuts from planted-damage volumes accept 36 to 39% bad masks on real trained vesicle models. In a test, a limit from 3 to 5 checked volumes fixed this for most models (E32b/c). The app does not do that.'
          : '2D slice-by-slice reference is fast (~2 s CPU) but ignores 3D Z-context. Isotonic curve was fit on 14 sealed volumes, so treat probabilities as approximate.',
        caveatCls: own ? 'bad' : 'warn',
      };
    }
    return {
      rank: small3
        ? ['Agreement (shipped); Ref proposed', 'E36: with 3 to 5 masks, reference orders better (0.55 vs 0.38).']
        : ['Median pairwise Dice', 'Middle Dice overlap across all other masks of this volume.'],
      score: ['Agreement (isotonic)', 'Mapped from median Dice against sealed volumes.'],
      map: ['Multi-mask disagreement', 'Catches 58% of real model wrong voxels in top 10% (x3.4 border-random).'],
      verdict: own
        ? ['Accept does not hold', 'Given-mask cut accepts 16 to 25% bad on own vesicle models (E22).', 'bad']
        : ['Accept or Review', 'Accepts 47 of 47 given volumes (0/42 bad vs vote, 5/5 good on GT).', 'good'],
      perf: small3
        ? 'With 3 masks (E36, 58 volumes, held-out vote): reference reaches 0.55 Spearman vs 0.38 for agreement; with 5 masks top-1 best is 40% vs 22%.'
        : 'With all 8 masks: 0.89 Spearman on the 5 labelled volumes (worst 0.77) against voxel Dice, 0.87 against surface Dice. Spot AUROC on own models: 0.94 to 0.98 (vote).',
      caveat: own
        ? 'Real vesicle models agree even when wrong, breaking the fixed 0.748 Accept cut (16 to 25% bad). In a test, a limit from 3 to 5 checked volumes fixed this for most models (E32b). The app does not do that.'
        : 'Holds for voxel overlap (0.89) and borders (0.87), but drops to 0.30 on filled-vesicle Dice and 0.14 to 0.24 on whole-object F1. Also: cautious/balanced/lenient share one floor on 3+ masks.',
      caveatCls: own ? 'bad' : 'warn',
    };
  }

  // Placenta
  if (few) {
    return {
      rank: ['Shipped ONNX reference', '2D U-Net reference (fallback without weights: `fit_self`).'],
      score: ['Reference Dice (isotonic)', 'Overlap with reference model mapped to probability.'],
      map: ['Reference diff map', 'Catches 26% of wrong voxels in top 10% (weak, ~2.5x random).'],
      verdict: ['Accept or Review', 'Holds on both given masks and own placenta models (0 to 7% bad).', 'good'],
      perf: 'Orders single given placenta masks at 0.95 and 0.96 on the 2 labelled volumes (0.81 by vote across 16 volumes; v5 shape checks got 0.10). Detects misplaced smooth blobs in 98% of masks (size rewards them).',
      caveat: 'Only 2 labelled volumes exist, and mask size alone already gets 0.90 / 0.57 on them. Error maps are weak on placenta (~23 to 26%).',
      caveatCls: 'warn',
    };
  }
  return {
    rank: small3
      ? ['Fit-weighted vote (shipped)', 'E36: with 3 to 5 masks, reference orders better (0.61 vs 0.46).']
      : ['Fit-weighted consensus vote', 'Overlap with vote of other masks weighted by `fit_self`.'],
    score: ['Median Dice (isotonic)', 'Used for the Accept floor (0.792).'],
    map: ['Disagreement map (weak)', '23% of wrong voxels in top 10% vs 10% random. 6 damage kinds proposed.'],
    verdict: ['Accept or Review', '17 of 20 given volumes accepted (WL006, WL007, WL009 in Review). Holds on own models (0 to 7% bad).', 'good'],
    perf: small3
      ? 'With 3 masks (E36, held-out vote): reference reaches 0.61 Spearman vs 0.46 for agreement.'
      : 'With all 10 masks: 0.93 Spearman on the 2 labelled volumes (0.89 and 0.96; CSV list 0.92). Holds on own models (0 to 7% bad in every E22 configuration).',
    caveat: 'Stands on just 2 labelled volumes; holds for Dice/IoU (0.93) but drops to 0.34 on surface Dice and -0.06 on object F1. Byte-identical mask pairs in WL011 inflate each other (tracked for pre-submission fix).',
    caveatCls: 'warn',
  };
}

function demoJudgeSim() {
  const objs = [['lamella', 'Lamella (2D)'], ['vesicle', 'Vesicles (3D)'], ['placenta', 'Placenta (3D)'], ['other', 'Any new object']];
  const cnts = [['1', '1 mask'], ['2', '2 masks'], ['3-5', '3 to 5 masks'], ['6+', '6+ masks']];
  const srcs = [['given', 'Given challenge masks'], ['own', 'Lab\'s own models']];
  let obj = 'lamella', cnt = '6+', src = 'given';

  const body = h('div', {});
  const makeGroup = (items, get, set) => h('div', { class: 'choice' }, items.map(([k, label]) =>
    h('button', { class: 'btn', 'data-k': k, 'aria-pressed': String(get() === k), onclick: () => { set(k); render(); } }, label)));

  const gObj = makeGroup(objs, () => obj, (k) => { obj = k; if (k === 'other') src = 'own'; });
  const gCnt = makeGroup(cnts, () => cnt, (k) => { cnt = k; });
  const gSrc = makeGroup(srcs, () => src, (k) => { src = k; });

  function syncBtns(group, val) {
    for (const b of group.children) b.setAttribute('aria-pressed', String(b.dataset.k === val));
  }
  function render() {
    syncBtns(gObj, obj); syncBtns(gCnt, cnt); syncBtns(gSrc, src);
    const r = evalJudgePath(obj, cnt, src);
    const card = (label, pair, cls = '') => h('div', { class: `sim-card ${cls}` }, h('small', {}, label), h('b', {}, pair[0]), h('span', {}, rich(pair[1])));
    body.replaceChildren(
      h('div', { class: 'sim-grid' },
        card('1. Ranks masks by', r.rank),
        card('2. Quality score', r.score),
        card('3. Error map', r.map),
        card('4. Triage verdict', r.verdict, r.verdict[2] || '')),
      h('div', { class: 'sim-foot' },
        h('div', { class: 'sim-box' }, h('b', { class: 'hd' }, 'Measured performance'), rich(r.perf)),
        h('div', { class: `sim-box ${r.caveatCls}` }, h('b', { class: 'hd' }, 'Honest limit and advice'), rich(r.caveat))));
  }
  render();
  return h('div', { class: 'demo wide' },
    h('p', { class: 'cap' }, 'What the judge in the app does for your case (version 5 with the one-piece rule)'),
    h('div', { class: 'sim-ctrls' },
      h('div', { class: 'sim-row' }, h('span', { class: 'sl' }, 'Object'), gObj),
      h('div', { class: 'sim-row' }, h('span', { class: 'sl' }, 'Masks'), gCnt),
      h('div', { class: 'sim-row' }, h('span', { class: 'sl' }, 'Source'), gSrc)),
    body);
}

// ---------- Interactive Before/After Curtain Compare ----------

function demoCompare(c, openZoom) {
  let mode = 'wipe', pct = 50, showB = false;
  const view = h('div', {});
  const modes = [['wipe', 'Wipe slider'], ['side', 'Side by side'], ['flicker', 'Toggle A / B']];
  const mBtns = modes.map(([k, label]) => h('button', { class: 'btn', 'aria-pressed': String(mode === k), onclick: () => { mode = k; render(); } }, label));

  function render() {
    mBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(modes[i][0] === mode)));
    if (mode === 'side') {
      const mk = (img, lbl) => h('figure', {},
        h('div', { class: 'well', onclick: () => openZoom(`results/${img}.webp`, lbl) }, h('img', { src: `results/${img}.webp`, alt: lbl, loading: 'lazy' })),
        h('figcaption', {}, h('b', {}, lbl)));
      view.replaceChildren(h('div', { class: 'cmp-side' }, mk(c.left, c.left_label), mk(c.right, c.right_label)));
      return;
    }
    if (mode === 'flicker') {
      const img = h('img', { src: `results/${showB ? c.right : c.left}.webp`, alt: showB ? c.right_label : c.left_label });
      const lbl = h('span', { class: 'cmp-lbl l' }, showB ? `B: ${c.right_label}` : `A: ${c.left_label}`);
      const stage = h('div', { class: 'cmp-stage cmp-flicker', style: { cursor: 'pointer' }, onclick: () => { showB = !showB; render(); } }, img, lbl);
      const toggle = h('button', { class: 'btn', style: { marginTop: '8px' }, onclick: () => { showB = !showB; render(); } }, showB ? `Showing B (${c.right_label}) - switch to A` : `Showing A (${c.left_label}) - switch to B`);
      view.replaceChildren(stage, toggle);
      return;
    }
    // Wipe curtain mode
    const over = h('div', { class: 'cmp-over', style: { clipPath: `inset(0 ${100 - pct}% 0 0)` } },
      h('img', { src: `results/${c.left}.webp`, alt: c.left_label }));
    const line = h('div', { class: 'cmp-line', style: { left: `${pct}%` } }, h('div', { class: 'cmp-knob', 'aria-hidden': 'true' }, '↔'));
    const stage = h('div', { class: 'cmp-stage', style: { cursor: 'ew-resize' } },
      h('img', { src: `results/${c.right}.webp`, alt: c.right_label }),
      over, line,
      h('span', { class: 'cmp-lbl l' }, c.left_label),
      h('span', { class: 'cmp-lbl r' }, c.right_label));
    const range = h('input', { type: 'range', class: 'cmp-range', min: 0, max: 100, value: pct, 'aria-label': `Compare ${c.left_label} and ${c.right_label}` });
    const update = (v) => {
      pct = Math.max(0, Math.min(100, v));
      over.style.clipPath = `inset(0 ${100 - pct}% 0 0)`;
      line.style.left = `${pct}%`;
      range.value = Math.round(pct);
    };
    range.addEventListener('input', () => update(+range.value));
    let dragging = false;
    const setFromEvent = (e) => {
      const r = stage.getBoundingClientRect();
      if (r.width > 0) update(((e.clientX - r.left) / r.width) * 100);
    };
    stage.addEventListener('pointerdown', (e) => { dragging = true; stage.setPointerCapture(e.pointerId); setFromEvent(e); });
    stage.addEventListener('pointermove', (e) => { if (dragging) setFromEvent(e); });
    stage.addEventListener('pointerup', () => { dragging = false; });
    stage.addEventListener('pointercancel', () => { dragging = false; });
    view.replaceChildren(stage, range);
  }
  render();
  return h('div', { class: 'demo wide' },
    h('div', { class: 'cmp-bar' },
      h('div', { class: 'choice' }, mBtns),
      h('div', { style: { display: 'flex', gap: '6px' } },
        h('button', { class: 'btn', style: { fontSize: '13px' }, onclick: () => openZoom(`results/${c.left}.webp`, c.left_label) }, 'Zoom A'),
        h('button', { class: 'btn', style: { fontSize: '13px' }, onclick: () => openZoom(`results/${c.right}.webp`, c.right_label) }, 'Zoom B'))),
    view,
    h('p', { class: 'fine' }, rich(c.cap)));
}

// ---------- Interactive 3D Metric Sensitivity Switcher ----------

function demoMetricSens(list) {
  let cur = list[0].key;
  const btns = list.map((m) => h('button', { class: 'btn', 'aria-pressed': String(m.key === cur), onclick: () => { cur = m.key; render(); } }, m.label));
  const bars = h('div', { class: 'ms-bars' });
  const sum = h('p', { class: 'out' });

  const xPos = (v) => ((v + 0.2) / 1.2) * 100; // scale -0.2 .. 1.0
  function row(label, v, note) {
    const zero = xPos(0);
    const bar = v == null ? null : (() => {
      const lo = Math.min(0, v), hi = Math.max(0, v);
      const col = v >= 0.7 ? 'var(--good)' : v >= 0.35 ? '#c9a227' : 'var(--bad)';
      return h('div', { class: 'ms-fill', style: { left: `${xPos(lo)}%`, width: `${Math.max(1, xPos(hi) - xPos(lo))}%`, background: col } });
    })();
    return h('div', { class: 'ms-row' },
      h('b', {}, label),
      h('div', { class: 'ms-track' }, h('div', { class: 'ms-zero', style: { left: `${zero}%` } }), bar),
      h('div', { class: 'ms-val' }, v == null ? 'n/a' : v.toFixed(2)),
      h('div', { class: 'ms-note' }, note));
  }
  function render() {
    btns.forEach((b, i) => b.setAttribute('aria-pressed', String(list[i].key === cur)));
    const m = list.find((x) => x.key === cur);
    bars.replaceChildren(row('Vesicles (5)', m.ves, m.ves_note), row('Placenta (2)', m.pla, m.pla_note));
    sum.replaceChildren(rich(m.summary));
  }
  render();
  return h('div', { class: 'demo wide' },
    h('p', { class: 'cap' }, 'Metric sensitivity: same shipped 3D ranking scored against 4 ground-truth definitions (Spearman, dashed = 0 luck)'),
    h('div', { class: 'tools', style: { marginTop: '0' } }, h('div', { class: 'choice' }, btns)),
    bars, sum,
    h('p', { class: 'fine' }, 'Source: workspaces/will/submission-3d/truth_metric_report.md and data/_web/cryoet/index.json.'));
}

// ---------- Interactive Lab Self-Calibration Comparison ----------

function demoLabCal(cfg) {
  const list = cfg.strategies;
  let cur = list[0].key;
  const btns = list.map((s) => h('button', { class: 'btn', 'aria-pressed': String(s.key === cur), onclick: () => { cur = s.key; render(); } }, s.label));
  const body = h('div', {});

  function render() {
    btns.forEach((b, i) => b.setAttribute('aria-pressed', String(list[i].key === cur)));
    const s = list.find((x) => x.key === cur);
    const c = s.cls === 'good' ? '' : s.cls;
    body.replaceChildren(
      h('div', { class: 'cal-grid' },
        h('div', { class: `cal-stat ${c}` }, h('b', {}, s.accepted), h('span', {}, 'Masks accepted unseen')),
        h('div', { class: `cal-stat ${c}` }, h('b', {}, s.bad), h('span', {}, 'Bad share among accepted')),
        h('div', { class: `cal-stat ${c}` }, h('b', {}, s.verdict), h('span', {}, s.risk))),
      h('ol', { class: 'cal-steps' }, s.steps.map((t) => h('li', {}, rich(t)))),
      h('p', { class: 'fine' }, rich(s.note)));
  }
  render();
  return h('div', { class: 'demo wide' },
    h('p', { class: 'cap' }, 'Where to set the Accept limit, tested on real vesicle models (E22, E32b, E32c). The app uses the given-mask line'),
    h('div', { class: 'tools', style: { marginTop: '0' } }, h('div', { class: 'choice' }, btns)),
    body);
}

// ---------- Existing Real-Mask Demos (Upgraded) ----------

function strip(spot, { line = null, rejLine = null, pick = null } = {}) {
  const ph = isPhone(), W = ph ? 340 : 640, H = 182, L = 8, Rr = 8, lo = Math.log10(0.0008), hi = Math.log10(0.06), fs = ph ? 11 : 12;
  const x = (agree) => { const d = Math.min(0.06, Math.max(0.0008, 1 - agree)); return W - Rr - ((Math.log10(d) - lo) / (hi - lo)) * (W - L - Rr); };
  const jit = (i) => ((i * 7919) % 97) / 97;
  let dots = '';
  spot.masks.forEach(([ag, , bad], i) => {
    const y = bad ? 34 + jit(i) * 36 : 98 + jit(i) * 52;
    dots += `<circle cx="${x(ag).toFixed(1)}" cy="${y.toFixed(1)}" r="${ph ? 2.3 : 3.2}" fill="${bad ? '#c9372c' : '#7d858c'}" fill-opacity="${bad ? 0.8 : 0.55}"/>`;
  });
  let extra = '';
  if (rejLine != null) {
    const rx = x(rejLine);
    extra += `<rect x="0" y="18" width="${rx}" height="140" fill="#c9372c" fill-opacity="0.12"/><line x1="${rx}" x2="${rx}" y1="18" y2="160" stroke="#c9372c" stroke-width="1.5" stroke-dasharray="4 3"/>`;
  }
  if (line != null) {
    const lx = x(line), rx = rejLine != null ? x(rejLine) : 0;
    extra += `<rect x="${rx}" y="18" width="${Math.max(0, lx - rx)}" height="140" fill="#c9a227" fill-opacity="0.13"/><line x1="${lx}" x2="${lx}" y1="12" y2="160" stroke="#16181a" stroke-width="2"/>
      <text x="${Math.max(4, lx - 6)}" y="12" text-anchor="end" font-size="${fs}">Review / Reject</text><text x="${Math.min(W - 4, lx + 6)}" y="12" font-size="${fs}">Accepted</text>`;
  }
  if (pick) {
    const [b, g] = pick.map((i) => ({ cx: x(spot.masks[i][0]), cy: spot.masks[i][2] ? 34 + jit(i) * 36 : 98 + jit(i) * 52 }));
    extra += `<line x1="${b.cx}" y1="${b.cy}" x2="${g.cx}" y2="${g.cy}" stroke="#16181a" stroke-width="1.5" stroke-dasharray="4 3"/>
      <circle cx="${b.cx}" cy="${b.cy}" r="7" fill="#c9372c" stroke="#16181a" stroke-width="2"/><circle cx="${g.cx}" cy="${g.cy}" r="7" fill="#7d858c" stroke="#16181a" stroke-width="2"/>`;
  }
  const ticks = (ph ? [0.05, 0.01, 0.002] : [0.05, 0.02, 0.01, 0.005, 0.002, 0.001]).map((d) => `<line x1="${x(1 - d)}" x2="${x(1 - d)}" y1="160" y2="165" stroke="#6b7075"/><text x="${x(1 - d)}" y="178" text-anchor="middle" font-size="${fs}">${+(d * 100).toFixed(1)}%</text>`).join('');
  return svg(`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Each dot is one real lamella mask. Bad masks (red) sit further left because they dispute more pixels.">
    <text x="${W - 2}" y="${line != null ? 30 : 24}" text-anchor="end" font-size="${fs}" style="fill:#c9372c;font-weight:600">bad masks (worst quarter)</text>
    <text x="2" y="92" font-size="${fs}" style="font-weight:600">good masks</text>
    ${dots}${extra}<line x1="0" x2="${W}" y1="160" y2="160" stroke="#dfe1de"/>${ticks}</svg>`);
}

function demoPairs(real) {
  const spot = real.spot, M = spot.masks;
  const bad = M.map((m, i) => (m[2] ? i : -1)).filter((i) => i >= 0), good = M.map((m, i) => (m[2] ? -1 : i)).filter((i) => i >= 0);
  let n = 0, ok = 0, pick = null;
  const plot = h('div', {}), out = h('p', { class: 'out', role: 'status' }, 'Each dot is one real mask. Draw a pair: one bad mask and one good mask.');
  const draw = (times) => {
    for (let k = 0; k < times; k++) {
      const b = bad[Math.floor(Math.random() * bad.length)], g = good[Math.floor(Math.random() * good.length)];
      n++; ok += M[b][0] < M[g][0] ? 1 : M[b][0] === M[g][0] ? 0.5 : 0; pick = [b, g];
    }
    const [b, g] = pick, right = M[b][0] < M[g][0];
    plot.replaceChildren(strip(spot, { pick }));
    out.replaceChildren(
      ...(times === 1 ? ['Bad mask disputes ', h('b', {}, pc(1 - M[b][0], 2)), ' of pixels; good mask disputes ', h('b', {}, pc(1 - M[g][0], 2)), '. ',
        h('b', { style: { color: right ? 'var(--good)' : 'var(--bad)' } }, right ? 'Bad scores worse: spotted. ' : 'Good scores worse: missed. ')] : []),
      'Running score: ', h('b', {}, `${+ok.toFixed(1)} of ${n}`), ' pairs = ', h('b', {}, (ok / n).toFixed(2)), '. Exact over all ', (bad.length * good.length).toLocaleString('en-GB'), ' pairs: ', h('b', {}, spot.auroc.toFixed(2)), '.');
  };
  plot.append(strip(spot));
  return h('div', { class: 'demo wide' },
    h('p', { class: 'cap' }, `Try it: ${M.length} real lamella masks from 3 models, scored by agreement`), plot,
    h('div', { class: 'tools' }, h('button', { class: 'btn', onclick: () => draw(1) }, 'Draw a pair'), h('button', { class: 'btn', onclick: () => draw(100) }, 'Draw 100'),
      h('button', { class: 'btn', onclick: () => { n = ok = 0; pick = null; plot.replaceChildren(strip(spot)); out.replaceChildren('Each dot is one real mask. Draw a pair: one bad mask and one good mask.'); } }, 'Reset')),
    h('p', { class: 'axis' }, 'Horizontal axis: share of pixels disputed with the other two masks. Further left = worse score.'),
    out,
    h('p', { class: 'fine' }, `Bad = under ${pc(spot.bad_below, 1)} of pixels right (worst quarter). Colours reveal ground truth; horizontal positions use agreement only.`));
}

function demoThreshold(real) {
  const spot = real.spot, M = spot.masks, n = M.length, nbad = M.filter((m) => m[2]).length;
  const sorted = M.map((m) => m[0]).sort((a, b) => b - a);
  const rejShare = 33 / n; // shipped reject count after rounding fix (~33 masks, 97% bad)
  const rejCut = sorted[Math.min(n - 1, n - 33)];
  const presets = [['Cautious', 55], ['Balanced', 68], ['Lenient', 77]];

  const plot = h('div', {}), piles = h('div', { class: 'piles' }), stats = h('div', { class: 'stats' });
  const range = h('input', { type: 'range', min: 5, max: 95, step: 1, value: 68, 'aria-label': 'Share of masks accepted' });
  const pBtns = presets.map(([label, val]) => h('button', { class: 'btn', 'data-v': val, 'aria-pressed': String(val === 68), onclick: () => { range.value = val; set(); } }, label));

  const set = () => {
    const share = +range.value / 100;
    const t = sorted[Math.min(n - 1, Math.max(0, Math.round(share * n) - 1))];
    const acc = M.filter((m) => m[0] >= t);
    const rej = M.filter((m) => m[0] < Math.min(t, rejCut));
    const revN = Math.max(0, n - acc.length - rej.length);
    const badIn = acc.filter((m) => m[2]).length;
    pBtns.forEach((b) => b.setAttribute('aria-pressed', String(+b.dataset.v === +range.value)));
    plot.replaceChildren(strip(spot, { line: t, rejLine: Math.min(t, rejCut) }));
    const wAcc = (100 * acc.length) / n, wRev = (100 * revN) / n, wRej = (100 * rej.length) / n;
    piles.replaceChildren(
      h('div', { class: 'p-acc', style: { width: `${wAcc}%` } }, wAcc > 14 ? `Accept ${acc.length}` : ''),
      h('div', { class: 'p-rev', style: { width: `${wRev}%` } }, wRev > 14 ? `Review ${revN}` : ''),
      h('div', { class: 'p-rej', style: { width: `${wRej}%` } }, wRej > 10 ? `Reject ${rej.length}` : ''));
    const stat = (v, label, colour) => h('div', { style: { borderLeftColor: colour } }, h('div', { class: 'big' }, v), h('span', {}, label));
    stats.replaceChildren(
      stat(pc(acc.length / n), 'accepted unseen (time saved)', 'var(--good)'),
      stat(pc(badIn / acc.length, 1), 'of accepted are bad (the price)', 'var(--bad)'),
      stat(pc((nbad - badIn) / nbad), 'of all bad masks caught', '#c9a227'));
  };
  range.addEventListener('input', set); set();
  return h('div', { class: 'demo wide' },
    h('p', { class: 'cap' }, `Try it: move the Accept line across ${n} real lamella masks (dashed red = shipped Reject line)`),
    h('div', { class: 'tools', style: { marginTop: '0' } }, h('div', { class: 'choice' }, pBtns)),
    plot,
    h('p', { class: 'axis' }, 'Across: share of pixels disputed with the other two masks. Further left = worse score.'),
    range, piles, stats,
    h('p', { class: 'fine' }, 'In-sample count on these 396 masks (slightly optimistic). Cross-fitted across 5 folds: cautious 4.1% bad, balanced 68% accepted with 5.9% bad, lenient 8.4% bad. Shipped reject cut sends back 33 masks (97% bad).'));
}

function demoOrder(real, methods) {
  const O = real.order, T = O.masks.map((m) => m.true_dice);
  let cur = methods[0].key, perm = null;
  const plot = h('div', {}), out = h('p', { class: 'out', role: 'status' });
  const btns = methods.map((m) => h('button', { class: 'btn', 'aria-pressed': 'false', onclick: () => { cur = m.key; perm = null; draw(); } }, m.label));
  const rnd = h('button', { class: 'btn', 'aria-pressed': 'false', onclick: () => { cur = null; perm = shuffle(O.masks.map((_, i) => i)); draw(); } }, 'Random order');
  function draw() {
    const score = cur ? O.masks.map((m) => m[cur]) : (() => { const s = []; perm.forEach((i, r) => { s[i] = -r; }); return s; })();
    const idx = O.masks.map((_, i) => i);
    const ours = [...idx].sort((a, b) => score[b] - score[a]), truth = [...idx].sort((a, b) => T[b] - T[a]);
    const rho = spearman(score, T);
    const ph = isPhone(), W = ph ? 340 : 640, rowH = 30, top = 30, xl = ph ? 122 : 214, xr = ph ? 218 : 426, y = (r) => top + r * rowH + rowH / 2, nm = (i) => `${ph ? '' : 'mask '}${O.masks[i].name.replace('pred_', '')}`;
    let s = `<text x="${xl - 10}" y="14" text-anchor="end" font-size="12" style="font-weight:600;fill:#16181a">${ph ? 'Our order' : 'Our order (no answer used)'}</text><text x="${xr + 10}" y="14" font-size="12" style="font-weight:600;fill:#16181a">${ph ? 'True order (Dice)' : 'True order (Dice with answer)'}</text>`;
    ours.forEach((i, r) => {
      const tr = truth.indexOf(i), d = Math.abs(tr - r), col = d === 0 ? '#1f8a4c' : d >= 3 ? '#c9372c' : '#8a9096';
      s += `<line x1="${xl}" y1="${y(r)}" x2="${xr}" y2="${y(tr)}" stroke="${col}" stroke-width="${d === 0 ? 3 : 2}" stroke-opacity="0.85"/>
        <circle cx="${xl}" cy="${y(r)}" r="4" fill="${col}"/><circle cx="${xr}" cy="${y(tr)}" r="4" fill="${col}"/>
        <text x="${xl - 10}" y="${y(r) + 4}" text-anchor="end" font-size="13" style="fill:#16181a">${r + 1}.  ${nm(i)}${cur ? `  <tspan style="fill:#6b7075">${score[i].toFixed(3)}</tspan>` : ''}</text>
        <text x="${xr + 10}" y="${y(tr) + 4}" font-size="13" style="fill:#16181a">${tr + 1}.  ${nm(i)}  <tspan style="fill:#6b7075">${T[i].toFixed(3)}</tspan></text>`;
    });
    plot.replaceChildren(svg(`<svg viewBox="0 0 ${W} ${top + 8 * rowH + 4}" role="img" aria-label="Lines join each mask's place in our order to its true Dice place. Spearman ${rho.toFixed(2)}.">${s}</svg>`));
    btns.forEach((b, k) => b.setAttribute('aria-pressed', String(methods[k].key === cur))); rnd.setAttribute('aria-pressed', String(!cur));
    const m = methods.find((x) => x.key === cur);
    out.replaceChildren(h('span', { class: 'big' }, rho.toFixed(2)), ' Spearman on this tomogram. ',
      ...(m ? [`${m.label}: ${m.note}. Mean across the 5 labelled tomograms: `, h('b', {}, m.avg), '.'] : ['A random order lands around 0 and jumps wildly across clicks, illustrating why 5 volumes is small.']));
  }
  draw();
  return h('div', { class: 'demo wide' },
    h('p', { class: 'cap' }, `Try it: the 8 given masks of vesicle tomogram ${O.volume}, real scores`),
    h('div', { class: 'tools', style: { marginTop: '0' } }, btns, rnd), plot, out,
    h('p', { class: 'fine' }, 'Green: exact match. Red: 3 or more places off. Flat parallel lines are ideal.'));
}

function demoGain(doc) {
  return h('div', { class: 'demo gain' },
    h('p', { class: 'cap' }, 'Share of truly wrong pixels found in the first 10% of area flagged'),
    doc.gain.map((g) => h('div', { class: 'row' }, h('b', {}, g.name),
      h('div', { class: 'track' }, h('div', { class: 'fill', style: { width: `${g.map}%` } }), h('div', { class: 'rnd', style: { left: `${g.random}%` } })),
      h('div', { class: 'n' }, h('b', {}, `${g.map}%`), ` · random ${g.random}% · x${(g.map / g.random).toFixed(1)}`))),
    h('p', { class: 'fine' }, 'Dashed line: random places near borders (fair baseline). Measured on masks from models we trained so mistakes are real model errors.'));
}

function demoYardstick() {
  return h('div', { class: 'demo yard' },
    h('p', { class: 'cap' }, 'Best model mask vs human-corrected mask, median lamella image'),
    h('div', { class: 'bar2' }, h('div', { class: 'same' }, '99.82% of pixels: identical'), h('div', { class: 'diff' })),
    h('div', { class: 'lab' }, h('span', {}, '1.57 million pixels'), h('span', {}, h('b', {}, '0.18% differ'), ' (drawn wider than true so you can see it)')),
    h('p', { class: 'fine' }, 'In 27 of 132 dev images the gap is under 0.1%: a few border pixels. Finding the corrected mask means locating that sliver and deciding who is right about it.'));
}

// ---------- Three Metric Cards ----------

const OK = (x, y, ok) => `<text x="${x}" y="${y}" text-anchor="middle" font-size="14" style="font-weight:700;fill:${ok ? '#1f8a4c' : '#c9372c'}">${ok ? '✓' : '✗'}</text>`;

function picPairs() {
  const pairs = [[52, 176], [96, 214], [168, 118], [34, 140]];
  let s = '<text x="8" y="11" font-size="11">worse score</text><text x="236" y="11" text-anchor="end" font-size="11">better score</text>';
  pairs.forEach(([b, g], i) => {
    const y = 28 + i * 22;
    s += `<line x1="8" x2="236" y1="${y}" y2="${y}" stroke="#dfe1de" stroke-width="2"/><line x1="${b}" x2="${g}" y1="${y}" y2="${y}" stroke="#16181a" stroke-width="1.5" stroke-dasharray="3 3"/>
      <circle cx="${b}" cy="${y}" r="6" fill="#c9372c"/><circle cx="${g}" cy="${y}" r="6" fill="#7d858c"/>${OK(262, y + 5, b < g)}`;
  });
  return { el: svg(`<svg viewBox="0 0 280 108" role="img" aria-label="Four pairs of one bad and one good mask on a score line. In three the bad mask scores worse.">${s}</svg>`) };
}

function picOrder() {
  const ours = ['A', 'B', 'C', 'D'], truth = ['A', 'C', 'B', 'D'], xl = 96, xr = 184, y = (r) => 30 + r * 22;
  let s = `<text x="${xl - 10}" y="11" text-anchor="end" font-size="11" style="font-weight:600;fill:#16181a">Our order</text><text x="${xr + 10}" y="11" font-size="11" style="font-weight:600;fill:#16181a">True order</text>`;
  ours.forEach((m, r) => {
    const tr = truth.indexOf(m), col = tr === r ? '#1f8a4c' : '#c9372c';
    s += `<line x1="${xl}" y1="${y(r)}" x2="${xr}" y2="${y(tr)}" stroke="${col}" stroke-width="2.5"/><circle cx="${xl}" cy="${y(r)}" r="4" fill="${col}"/><circle cx="${xr}" cy="${y(tr)}" r="4" fill="${col}"/>
      <text x="${xl - 10}" y="${y(r) + 4}" text-anchor="end" font-size="12" style="fill:#16181a">${r + 1}. mask ${m}</text><text x="${xr + 10}" y="${y(tr) + 4}" font-size="12" style="fill:#16181a">${tr + 1}. mask ${m}</text>`;
  });
  const rho = spearman(ours.map((_, r) => -r), ours.map((m) => -truth.indexOf(m)));
  return { el: svg(`<svg viewBox="0 0 280 108" role="img" aria-label="Two lists of four masks joined by lines. Masks B and C swapped places.">${s}</svg>`), rho: rho.toFixed(2) };
}

function picFirst() {
  const corrected = [0, 2, 1, 3, 0, 2, 3, 1, 0, 2], pick = [0, 2, 3, 3, 1, 2, 3, 0, 0, 1];
  let s = '';
  corrected.forEach((c, i) => {
    const x = 9 + i * 27;
    for (let k = 0; k < 4; k++) s += `<rect x="${x}" y="${4 + k * 19}" width="15" height="15" rx="2" fill="${k === c ? '#2f6bff' : '#c3c8c4'}"/>`;
    s += `<rect x="${x - 3}" y="${1 + pick[i] * 19}" width="21" height="21" rx="4" fill="none" stroke="#16181a" stroke-width="2.5"/>${OK(x + 7.5, 100, pick[i] === c)}`;
  });
  return { el: svg(`<svg viewBox="0 0 280 108" role="img" aria-label="Ten images as columns of four masks. The ringed pick matches the blue corrected mask in six.">${s}</svg>`) };
}

function scaleBar(c) {
  const L = 6, R = 274, x = (v) => L + ((v - c.lo) / (c.hi - c.lo)) * (R - L), top = Math.max(...c.marks), xt = x(top);
  return svg(`<svg viewBox="0 0 280 54" role="img" aria-label="${c.lo_t}; ${c.hi_t}; ${c.ours}.">
    <text x="${Math.min(R, Math.max(L + 80, xt + 3))}" y="12" text-anchor="end" font-size="13" style="font-weight:700;fill:#16181a">${c.ours}</text>
    <rect x="${L}" y="20" width="${R - L}" height="10" rx="3" fill="#dfe1de"/><rect x="${L}" y="20" width="${Math.max(0, xt - L)}" height="10" rx="3" fill="#1f8a4c"/>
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

// ---------- Mount ----------

export async function mount(root, params = []) {
  const [docR, realR, tkR, testsR] = await Promise.all([
    fetch('explain.json'),
    fetch('results/explain.json'),
    fetch('results/techniques_examples.json'),
    fetch('results/tests.json'),
  ]);
  if (!docR.ok) {
    root.append(h('div', { class: 'empty' }, h('h2', {}, 'The explanations are missing'), h('p', {}, 'web/explain.json could not be loaded.')));
    return;
  }
  const doc = await docR.json();
  const real = realR.ok ? await realR.json() : null;
  const TK = tkR.ok ? await tkR.json() : {};
  const TESTS = testsR.ok ? Object.fromEntries((await testsR.json()).tests.filter((t) => t.ds === 'overnight').map((t) => [t.id, t])) : {};
  const sections = doc.sections;
  const groups = doc.groups || [{ id: 'all', label: 'Sections' }];

  let st = { a: {} };
  try {
    const prevV1 = JSON.parse(localStorage.getItem('explain.v1') || '{}');
    const curV2 = JSON.parse(localStorage.getItem(KEY) || '{}');
    st = { a: { ...(prevV1.a || {}), ...(curV2.a || {}) } };
  } catch { /* private mode */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch { /* ignore */ } };

  const order = new Map();
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let clips = new IntersectionObserver(() => {});
  const watchClips = () => {
    clips.disconnect();
    clips = new IntersectionObserver((es) => es.forEach((e) => {
      const v = e.target;
      if (e.isIntersecting && !v.dataset.off) v.play().catch(() => {});
      else v.pause();
    }), { threshold: 0.45 });
  };

  let current = null;
  let lightbox = null;
  const closeZoom = () => { if (lightbox) { lightbox.remove(); lightbox = null; } };
  const openZoom = (src, cap = '') => {
    closeZoom();
    lightbox = h('div', { class: 'xp-lb', role: 'dialog', 'aria-modal': 'true', onclick: (e) => { if (e.target === lightbox) closeZoom(); } },
      h('div', { class: 'xp-lb-box' },
        h('div', { class: 'xp-lb-top' }, h('button', { class: 'btn', onclick: closeZoom }, icon('x', 16), 'Close')),
        h('img', { src, alt: String(cap).replace(/\*\*/g, '') }),
        cap && h('p', { class: 'xp-lb-cap' }, rich(cap))));
    document.body.append(lightbox);
  };

  const questions = (s) => s.parts.filter((b) => b.q);
  const done = (s) => questions(s).length > 0 && questions(s).every((q) => st.a[q.id] != null);

  function table(t) {
    return h('div', { class: 'scroll-x wide' }, h('table', {},
      t.head && h('thead', {}, h('tr', {}, t.head.map((c) => h('th', {}, rich(c))))),
      h('tbody', {}, t.rows.map((r) => h('tr', {}, r.map((c) => h('td', {}, rich(String(c)))))))));
  }
  function figure(f) {
    const src = `results/${f.img}.webp`;
    const well = h('div', { class: 'well', onclick: () => openZoom(src, f.cap || '') });
    const img = h('img', { src, alt: String(f.cap || '').replace(/\*\*/g, ''), loading: 'lazy' });
    if (f.img.endsWith('_hist')) well.style.background = '#fff';
    img.addEventListener('error', () => well.replaceWith(h('p', { class: 'note muted' }, `Picture missing (${f.img}).`)));
    well.append(img);
    return h('figure', {}, well, h('figcaption', {}, rich(f.cap || '')));
  }
  function pics(list, w) {
    const narrow = list.some((f) => /^(lamella_|tech_c)/.test(f.img));
    const px = w || (narrow ? 170 : 300);
    return h('div', { class: `pics wide${narrow ? ' narrow' : ''}${list.length === 1 ? ' solo' : ''}`, style: { gridTemplateColumns: `repeat(${list.length}, minmax(0, ${px}px))` } }, list.map(figure));
  }
  function board() {
    const B = doc.board;
    return h('div', { class: 'wide' },
      h('div', { class: 'board' }, h('span'), B.cols.map((c) => h('div', { class: 'hd' }, c)),
        B.rows.flatMap((r) => [
          h('a', { class: 'rowh', href: `#/explain/${r.to}` }, h('b', {}, r.name), h('span', {}, r.metric)),
          ...r.cells.map(([cls, v, t]) => h('div', { class: `cell ${cls}` }, h('div', { class: 'v' }, v), h('div', { class: 't' }, t))),
        ])),
      h('div', { class: 'legend' }, B.legend.map(([cls, t]) =>
        h('span', {}, h('i', { style: { background: cls === 'win' ? 'var(--good)' : cls === 'weak' ? '#c9a227' : 'var(--muted)' } }), t))));
  }
  function io() {
    const I = doc.io, box = ([t, x]) => h('div', { class: 'box' }, h('b', {}, t), h('span', {}, x));
    return h('div', { class: 'io wide' },
      h('div', { class: 'col' }, I.in.map(box)), h('div', { class: 'arrow' }, '→'),
      h('div', { class: 'box mid' }, h('b', {}, I.mid[0]), h('span', {}, I.mid[1])), h('div', { class: 'arrow' }, '→'),
      h('div', { class: 'col' }, I.out.map(box)));
  }
  function flow() {
    const F = doc.flow;
    return h('div', { class: 'flow wide' },
      h('div', { class: 'box in' }, h('small', {}, 'You give it'), h('b', {}, F.in[0]), F.in[1]),
      h('div', { class: 'arrow' }, '→'),
      h('div', {},
        h('div', { class: 'box', style: { marginBottom: '6px', textAlign: 'center', fontWeight: '600' } }, F.ask),
        h('div', { class: 'lanes' }, F.lanes.map(([t, x]) => h('div', { class: 'lane' }, h('span', {}, t), h('span', {}, rich(x)))))),
      h('div', { class: 'arrow' }, '→'),
      h('div', { class: 'box outb' }, h('small', {}, 'You get'), F.out.map(([t, to]) => h('a', { href: to }, t))));
  }
  function dice() {
    const pic = svg(`<svg viewBox="0 -12 250 162" role="img" aria-label="Two overlapping shapes: the answer (blue) and a mask (orange). Shared part is 80 of 100 each.">
      <circle cx="95" cy="75" r="62" fill="#2f6bff" fill-opacity="0.55"/><circle cx="155" cy="75" r="62" fill="none" stroke="#e8590c" stroke-width="5"/>
      <text x="52" y="80" text-anchor="middle" font-size="13" style="fill:#fff;font-weight:600">20</text><text x="125" y="80" text-anchor="middle" font-size="15" style="fill:#fff;font-weight:600">80</text><text x="198" y="80" text-anchor="middle" font-size="13" style="fill:#e8590c;font-weight:600">20</text>
      <text x="60" y="0" text-anchor="middle" font-size="12" style="fill:#2f6bff;font-weight:600">the answer: 100</text><text x="190" y="0" text-anchor="middle" font-size="12" style="fill:#e8590c;font-weight:600">a mask: 100</text></svg>`);
    return h('div', { class: 'demo dice' }, pic,
      h('div', { class: 'f' },
        h('div', {}, h('b', {}, 'Dice'), ' = 2 x shared / (mask + answer)'),
        h('div', {}, '= 2 x 80 / (100 + 100)'),
        h('div', { class: 'r' }, '= 0.80'),
        h('p', { class: 'fine' }, 'Illustration only. Blue always means the known answer on this site.')));
  }
  function whisk() {
    return h('div', { class: 'demo whisk wide' }, h('p', { class: 'cap' }, 'Five headline numbers with their 95% bootstrap intervals'),
      doc.whisk.map((w) => {
        const x = (v) => `${(100 * (v - w.min)) / (w.max - w.min)}%`;
        return h('div', { class: 'row' }, h('span', {}, w.name),
          h('div', { class: 'track' },
            h('div', { class: 'lk', style: { left: x(w.luck) } }),
            h('div', { class: 'iv', style: { left: x(w.lo), width: `calc(${x(w.hi)} - ${x(w.lo)})` } }),
            h('div', { class: 'pt', style: { left: x(w.v) } })),
          h('div', { class: 'n' }, h('b', {}, `${w.v}${w.unit}`), ` (${w.lo} to ${w.hi}${w.unit})`));
      }),
      h('p', { class: 'fine' }, 'Dot: measured value. Bar: 95% interval resampling whole sequences or volumes. Dashed red: luck / zero gain. All five clear luck; none is as exact as one point suggests.'));
  }

  // ---------- Filterable Techniques Explorer ----------
  function techCard(t) {
    const ex = TK[t.id] || {}, test = TESTS[t.id];
    const cap = (x) => `It says: **${x.says}**.`;
    const goodName = ex.good && ex.good.who === 'proofread' ? 'The corrected mask' : 'The best model mask';
    let show;
    if (t.table && ex.table) {
      show = h('div', { class: 'tbl' },
        h('table', {},
          h('thead', {}, h('tr', {}, h('th', {}, 'Overlap between'), ex.table.names.map((n) => h('th', {}, n.replace('_', ' '))))),
          h('tbody', {}, ex.table.rows.map((r, i) => h('tr', {}, h('td', {}, ex.table.names[i].replace('_', ' ')),
            r.map((v, j) => h('td', { class: i !== j && (ex.table.names[i] === ex.bad.who || ex.table.names[j] === ex.bad.who) ? 'lo' : null }, i === j ? '-' : v.toFixed(2))))))),
        h('p', {}, h('span', { class: 'who b lab' }, 'The bad mask'), rich(cap(ex.bad))),
        h('p', {}, h('span', { class: 'who g lab' }, goodName), rich(cap(ex.good))));
    } else {
      const v = h('video', { src: `results/tkv_${t.id}.mp4`, poster: `results/tkv_${t.id}.webp`, preload: 'none', playsinline: true, loop: true, 'aria-label': `${t.name}: ${t.asks}` });
      v.muted = true;
      const playBtn = h('button', { class: 'btn clip-btn' }, icon('play', 14), 'Play');
      const stateTxt = h('span', {}, 'Tap clip to play or pause');
      const barFill = h('i', {});
      const syncBtn = () => {
        const playing = !v.paused;
        playBtn.replaceChildren(icon(playing ? 'pause' : 'play', 14), playing ? 'Pause' : 'Play');
        stateTxt.textContent = playing ? 'Playing loop' : 'Paused';
      };
      const toggle = () => {
        if (v.paused) { v.dataset.off = ''; v.play().catch(() => {}); }
        else { v.dataset.off = '1'; v.pause(); }
        syncBtn();
      };
      v.addEventListener('click', toggle);
      playBtn.addEventListener('click', toggle);
      v.addEventListener('play', syncBtn);
      v.addEventListener('pause', syncBtn);
      v.addEventListener('timeupdate', () => {
        if (v.duration > 0) barFill.style.width = `${(100 * v.currentTime) / v.duration}%`;
      });
      if (still) { v.dataset.off = '1'; } else { clips.observe(v); }
      show = h('div', { class: 'clip' }, v, h('div', { class: 'clip-bar' }, playBtn, h('div', { class: 'clip-prog' }, barFill), stateTxt));
    }
    const TAG = { right: ['', 'Tells them apart here'], same: ['same', 'Sees no difference here'], fooled: ['fooled', 'Points the wrong way here'], differs: ['differs', 'Measures a clear difference'] };
    const tag = !t.own && ex.tag && TAG[ex.tag];
    const sc = test && test.detail.filter(([k, v]) => k.startsWith('Spot bad masks') && v !== 'n/a').map(([k, v]) => [k.split(', ')[1], v.replace('AUROC ', '')]);
    return h('div', { class: 'tech wide', id: `tech-${t.id}` },
      h('div', { class: 'hd' },
        h('h3', {}, t.name),
        h('span', { class: `pill ${t.role}` }, t.role_label),
        h('span', { class: 'needs' }, `${t.family_label} · ${t.needs}`)),
      h('p', { class: 'oneq' }, t.asks),
      show,
      h('div', { class: 'res' },
        tag && h('span', { class: `tag ${tag[0]}` }, tag[1]),
        sc && sc.length ? h('span', { class: 'scores' }, 'Spot AUROC (own models): ', sc.flatMap(([ds, v], k) => [k ? ' · ' : '', `${ds} `, h('b', {}, v)])) : null),
      h('details', {}, h('summary', {}, 'How to read colours, role in judge and code ID'),
        h('p', {}, h('span', { class: 'lab' }, 'How to read the colours'), rich(t.read)),
        t.two && h('p', {}, h('span', { class: 'lab' }, 'Two-sided check'), 'Neither high nor low is good by itself; the judge compares with what is normal for this object.'),
        h('p', {}, h('span', { class: 'lab' }, 'Role in shipped judge'), rich(t.judge), ' Code: ', h('code', {}, t.id), '.')));
  }

  function techExplorer(list) {
    let filter = 'all', q = '';
    const filters = [
      ['all', `All (${list.length})`],
      ['shipped', `Shipped in judge (${list.filter((t) => t.role === 'shipped').length})`],
      ['image', 'Match image (5)'],
      ['shape', 'Shape & physics (7)'],
      ['agree', 'Agreement (5)'],
      ['m1', '1 mask'],
      ['m3', '3+ masks'],
    ];
    const pBtns = filters.map(([k, label]) => h('button', { class: 'btn', style: { fontSize: '13px', padding: '4px 10px' }, 'aria-pressed': String(k === 'all'), onclick: () => { filter = k; render(); } }, label));
    const search = h('input', { type: 'search', placeholder: 'Filter by name or code...', 'aria-label': 'Filter techniques', oninput: (e) => { q = e.target.value.trim().toLowerCase(); render(); } });
    const summaryWrap = h('div', { class: 'tf-matrix scroll-x wide' });
    const cardsWrap = h('div', { class: 'wide' });

    function matches(t) {
      if (filter === 'shipped' && t.role !== 'shipped') return false;
      if ((filter === 'image' || filter === 'shape' || filter === 'agree') && t.family !== filter) return false;
      if (filter === 'm1' && t.masks !== '1') return false;
      if (filter === 'm3' && t.masks !== '3+') return false;
      if (q && !`${t.name} ${t.id} ${t.asks} ${t.judge} ${t.role_label}`.toLowerCase().includes(q)) return false;
      return true;
    }
    function render() {
      pBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(filters[i][0] === filter)));
      const shown = list.filter(matches);
      if (!shown.length) {
        summaryWrap.replaceChildren(h('p', { class: 'muted', style: { padding: '10px 0' } }, 'No techniques match that filter.'));
        cardsWrap.replaceChildren();
        return;
      }
      summaryWrap.replaceChildren(h('table', { style: { margin: '0' } },
        h('thead', {}, h('tr', {}, h('th', {}, 'Technique (click to jump)'), h('th', {}, 'Family'), h('th', {}, 'Needs'), h('th', {}, 'Status'), h('th', {}, 'Example verdict'))),
        h('tbody', {}, shown.map((t) => {
          const ex = TK[t.id] || {};
          const lbl = { right: 'Tells apart', same: 'Blind here', fooled: 'Wrong way', differs: 'Differs' }[ex.tag] || '3D only';
          return h('tr', { class: 'jump', onclick: () => document.getElementById(`tech-${t.id}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' }) },
            h('td', {}, h('b', {}, t.name), ' ', h('code', {}, t.id)),
            h('td', {}, t.family_label),
            h('td', {}, t.needs),
            h('td', {}, h('span', { class: `pill ${t.role}` }, t.role_label)),
            h('td', { class: 'muted' }, lbl));
        }))));
      cardsWrap.replaceChildren(...shown.map(techCard));
    }
    render();
    return h('div', { class: 'wide' },
      h('div', { class: 'tf-bar' }, h('div', { class: 'tf-pills' }, pBtns), search),
      summaryWrap, cardsWrap);
  }

  // ---------- Copy-Ready Pitch Cards ----------
  function copyCards(list) {
    const copyText = async (txt, btn) => {
      try {
        await navigator.clipboard.writeText(txt);
        const orig = btn.textContent;
        btn.textContent = 'Copied';
        setTimeout(() => { btn.textContent = orig; }, 1400);
      } catch {
        btn.textContent = 'Select to copy';
      }
    };
    const allBtn = h('button', { class: 'btn copy-btn', onclick: (e) => copyText(list.map((c) => `${c.t}: ${c.text}`).join('\n\n'), e.currentTarget) }, 'Copy all 5 sentences');
    return h('div', { class: 'wide' },
      h('div', { class: 'copy-bar' }, allBtn),
      h('div', { class: 'ccards' }, list.map((c) => {
        const b = h('button', { class: 'btn copy-btn', onclick: () => copyText(c.text, b) }, 'Copy');
        return h('div', { class: 'ccard' }, h('div', { class: 'chd' }, h('h3', {}, c.t), b), h('p', {}, rich(c.text)));
      })));
  }

  // ---------- Searchable Categorized Glossary ----------
  function glossary(list) {
    let cat = 'all', q = '';
    const cats = [['all', `All (${list.length})`], ['data', 'Data & masks'], ['judge', 'Judge & checks'], ['metrics', 'Metrics & testing'], ['app', 'App & triage']];
    const cBtns = cats.map(([k, label]) => h('button', { class: 'btn', style: { fontSize: '13px', padding: '4px 10px' }, 'aria-pressed': String(k === 'all'), onclick: () => { cat = k; render(); } }, label));
    const search = h('input', { type: 'search', placeholder: 'Search glossary...', 'aria-label': 'Search glossary', oninput: (e) => { q = e.target.value.trim().toLowerCase(); render(); } });
    const dl = h('dl', { class: 'terms wide' });
    const count = h('p', { class: 'muted', style: { fontSize: '13px', marginBottom: '6px' } });

    function render() {
      cBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(cats[i][0] === cat)));
      const shown = list.filter(([t, m, c]) => (cat === 'all' || c === cat) && (!q || `${t} ${m}`.toLowerCase().includes(q)));
      count.textContent = `Showing ${shown.length} of ${list.length} terms`;
      dl.replaceChildren(...shown.flatMap(([t, m]) => [h('dt', {}, t), h('dd', {}, rich(m))]));
    }
    render();
    return h('div', { class: 'wide' },
      h('div', { class: 'tf-bar' }, h('div', { class: 'tf-pills' }, cBtns), search),
      count, dl);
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
    const btns = order.get(q.id).map((i) => h('button', {
      class: 'btn opt', 'aria-pressed': 'false', onclick: () => {
        if (st.a[q.id] == null) { st.a[q.id] = i; save(); drawRail(); }
        show(i);
      },
    }, rich(q.options[i].t)));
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

  const diagram = makeDiagrams({ doc, rich });
  let hIdx = 0;
  function block(b) {
    if (typeof b === 'string') return h('p', {}, rich(b));
    if (b.h) return h('h2', { id: `xp-h-${hIdx++}` }, rich(b.h));
    if (b.rule) return h('p', { class: 'rule' }, rich(b.rule));
    if (b.table) return table(b.table);
    if (b.diagram) return diagram(b);
    if (b.metrics) return metricCards(b.metrics);
    if (b.imgs) return pics(b.imgs, b.w);
    if (b.board) return board();
    if (b.judge_sim) return demoJudgeSim();
    if (b.compare) return demoCompare(b.compare, openZoom);
    if (b.metric_sens) return demoMetricSens(doc.metric_sens);
    if (b.lab_cal) return demoLabCal(doc.lab_cal);
    if (b.demo) return demo(b.demo);
    if (b.tiles) return h('div', { class: 'tiles wide' }, b.tiles.map((t) => h('div', { class: `tile ${t.cls || ''}` }, h('div', { class: 'v' }, t.v), h('div', { class: 's' }, t.small), h('p', {}, rich(t.t)))));
    if (b.steps) return h('div', { class: 'steps3 wide' }, b.steps.map(([t, p]) => h('div', {}, h('b', {}, t), h('span', {}, p))));
    if (b.say) return h('div', {}, h('h2', { id: `xp-h-${hIdx++}` }, 'Say it right'),
      h('div', { class: 'say wide' }, h('div', { class: 'hd' }, 'Say'), h('div', { class: 'hd' }, 'Not'), b.say.flatMap(([y, n]) => [h('div', { class: 'y' }, rich(y)), h('div', { class: 'n' }, rich(n))])));
    if (b.copy_cards) return copyCards(b.copy_cards);
    if (b.asked) return h('div', {}, b.asked.map(([q, a]) => h('details', {}, h('summary', {}, q), h('p', {}, rich(a)))));
    if (b.list) return h('div', { class: 'wide' }, b.list.map((x) => h('div', { class: 'item' }, h('h3', {}, x.t), x.lines.map((s) => h('p', {}, rich(s))))));
    if (b.flow) return flow();
    if (b.io) return io();
    if (b.tech_explorer) return techExplorer(b.tech_explorer);
    if (b.dice) return dice();
    if (b.databar) return h('div', { class: 'databar wide' }, doc.databar.map(([n, t, cls]) => h('div', { class: cls, style: { flex: `${n} 1 0` } }, h('b', {}, n), h('span', {}, t))));
    if (b.folds) return h('div', { class: 'demo' }, h('p', { class: 'cap' }, 'The 42 dev sequences in 5 grouped folds'),
      h('div', { class: 'folds' }, [0, 1, 2, 3, 4].map((k) => h('div', { class: 'r' }, h('span', {}, `Round ${k + 1}`), [0, 1, 2, 3, 4].map((j) => h('i', { class: j === k ? 't' : null }))))),
      h('p', { class: 'fine' }, 'Light: choices made here. Dark: scored here. Whole milling sequences never split across train and test.'));
    if (b.whisk) return whisk();
    if (b.terms) return glossary(b.terms);
    if (b.q) return choice(b);
    return null;
  }

  const rail = h('nav', { class: 'rail', 'aria-label': 'Explain sections' });
  const select = h('select', { 'aria-label': 'Section', onchange: () => go(select.value) });
  const readFill = h('i', {});
  const readBar = h('div', { class: 'readbar' }, readFill);
  const stage = h('div', { class: 'stage' });
  const go = (id) => { location.hash = `#/explain/${id}`; };
  const step = (d) => { const i = sections.indexOf(current) + d; if (sections[i]) go(sections[i].id); };

  const updateReadBar = () => {
    const el = isPhone() ? root : stage;
    const max = Math.max(1, el.scrollHeight - el.clientHeight);
    readFill.style.width = `${Math.min(100, Math.max(0, (el.scrollTop / max) * 100))}%`;
  };
  stage.addEventListener('scroll', updateReadBar, { passive: true });
  root.addEventListener('scroll', updateReadBar, { passive: true });

  function drawRail() {
    const withQ = sections.filter((s) => questions(s).length), n = withQ.filter(done).length;
    const nodes = [
      h('div', { class: 'rail-head' },
        h('div', { class: 'rail-stat num' }, h('span', {}, n === withQ.length ? 'All checks answered' : `${n} of ${withQ.length} checks answered`), h('span', {}, `${Math.round((100 * n) / Math.max(1, withQ.length))}%`)),
        h('div', { class: 'rail-bar' }, h('i', { style: { width: `${(100 * n) / Math.max(1, withQ.length)}%` } }))),
    ];
    for (const g of groups) {
      const items = sections.filter((s) => (s.group || 'all') === g.id);
      if (!items.length) continue;
      nodes.push(h('div', { class: 'grp' }, g.label));
      for (const s of items) {
        nodes.push(h('button', { 'aria-current': s === current ? 'true' : null, onclick: () => go(s.id) },
          h('span', { class: 't' }, s.title, h('small', {}, s.sub)),
          done(s) && h('span', { class: 'chk' }, icon('check', 16), h('span', { class: 'sr' }, 'answered'))));
      }
    }
    rail.replaceChildren(...nodes);
    select.replaceChildren(...groups.map((g) => {
      const items = sections.filter((s) => (s.group || 'all') === g.id);
      return h('optgroup', { label: g.label }, items.map((s) => h('option', { value: s.id, selected: s === current }, s.title + (done(s) ? ' (done)' : ''))));
    }));
  }

  function draw(s) {
    current = s; watchClips(); hIdx = 0;
    const i = sections.indexOf(s), prev = sections[i - 1], next = sections[i + 1];
    const rendered = s.parts.map(block).filter(Boolean);
    const headings = rendered.flatMap((el) => (el.tagName === 'H2' ? [el] : [...el.querySelectorAll('h2')]));
    const toc = headings.length >= 3 ? h('div', { class: 'toc wide', 'aria-label': 'On this page' },
      headings.map((hd) => h('button', { onclick: () => hd.scrollIntoView({ behavior: 'smooth', block: 'start' }) }, hd.textContent))) : null;

    stage.replaceChildren(...[
      readBar,
      h('div', { class: 'stepper' },
        h('button', { class: 'btn', disabled: !prev, 'aria-label': 'Previous section', onclick: () => step(-1) }, icon('prev')), select,
        h('button', { class: 'btn', disabled: !next, 'aria-label': 'Next section', onclick: () => step(1) }, icon('next'))),
      h('h1', {}, s.title.replace(/^\d\. /, '')),
      s.ask && h('div', { class: 'asks' }, h('small', {}, `Organisers' expected output ${s.title[0]} of 4`), h('q', {}, s.ask)),
      s.intro && h('p', { class: 'lede' }, rich(s.intro)),
      toc,
      ...rendered,
      h('div', { class: 'foot wide' },
        prev ? h('button', { class: 'btn', onclick: () => step(-1) }, icon('prev'), prev.title) : h('span'),
        next && h('button', { class: 'btn', onclick: () => step(1) }, `Next: ${next.title}`, icon('next'))),
    ].flat().filter(Boolean));
    drawRail();
    stage.scrollTop = 0; root.scrollTop = 0; readFill.style.width = '0%';
  }

  function route(p = []) {
    const s = sections.find((x) => x.id === p[0]) || current || sections[0];
    if (s !== current) draw(s);
  }

  const onKey = (e) => {
    if (e.key === 'Escape' && lightbox) { closeZoom(); return; }
    if (e.altKey && !e.ctrlKey && !e.metaKey) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); step(1); }
    }
  };
  addEventListener('keydown', onKey);

  root.append(h('style', {}, CSS + DIAGRAM_CSS), h('div', { class: 'split xp' }, rail, stage));
  route(params);
  return {
    route,
    unmount() {
      clips.disconnect();
      closeZoom();
      removeEventListener('keydown', onKey);
      stage.removeEventListener('scroll', updateReadBar);
      root.removeEventListener('scroll', updateReadBar);
    },
  };
}
