// Diagrams for the Explain tab: plain HTML, CSS and inline SVG, so they stay sharp and reflow on a phone.
// Layout lives here. Every word and number comes from "diagrams" in ../explain.json, so a teammate can change a
// fact without touching this file. A part { "diagram": "<name>" } in a section draws the diagram of that name.
import { h } from '../lib.js';

const S = (m) => { const t = document.createElement('template'); t.innerHTML = m.trim(); return t.content.firstChild; };

// Small line icons, 24 x 24, drawn in the text colour.
const G = {
  image: '<rect x="3" y="4.5" width="18" height="15" rx="2"/><circle cx="8.5" cy="9.5" r="1.6"/><path d="M21 15.5l-5-5-8.5 9"/>',
  masks: '<rect x="3" y="3" width="12" height="12" rx="2"/><rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9" y="9" width="12" height="12" rx="2"/>',
  question: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.6 2.2c-.7.4-1.1.9-1.1 1.8"/><path d="M12 17h.01"/>',
  judge: '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6.5"/>',
  split: '<path d="M12 3v6"/><path d="M12 9c0 4-7 3-7 8v3"/><path d="M12 9c0 4 7 3 7 8v3"/>',
  shape: '<path d="M5 13c-1-5 3-8 8-8s7 4 6 8-5 6-9 6-4-2-5-6z"/><circle cx="20.5" cy="19.5" r="1"/><circle cx="3.5" cy="5" r="1"/>',
  model: '<circle cx="5" cy="7" r="2"/><circle cx="5" cy="17" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="19" cy="12" r="2"/><path d="M6.6 8.2l3.8 2.7M6.6 15.8l3.8-2.7M14 12h3"/>',
  score: '<path d="M4 17a8 8 0 0 1 16 0"/><path d="M12 17l4-6"/><path d="M4 20h16"/>',
  rank: '<path d="M9 6h11M9 12h8M9 18h5"/><path d="M4 6h.01M4 12h.01M4 18h.01"/>',
  map: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18M15 3v18M3 9h18M3 15h18"/><rect x="9" y="9" width="6" height="6" fill="currentColor" stroke="none"/>',
  piles: '<path d="M4 13l3-8h10l3 8v6H4z"/><path d="M4 13h5l1 2.5h4l1-2.5h5"/>',
  person: '<circle cx="12" cy="8" r="3.5"/><path d="M5 20c0-4 3-6 7-6s7 2 7 6"/>',
  ab: '<rect x="3" y="5" width="8" height="14" rx="1.5"/><rect x="13" y="5" width="8" height="14" rx="1.5"/><path d="M5.5 14.5l1.5-5 1.5 5M6 13h2"/><path d="M16 9.5v5M16 9.5h1.2a1.25 1.25 0 0 1 0 2.5H16h1.4a1.25 1.25 0 0 1 0 2.5H16"/>',
  pencil: '<path d="M4 20l1-4.5L16 4.5l3.5 3.5L8.5 19z"/><path d="M14 6.5l3.5 3.5"/>',
  file: '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4"/><path d="M10 13h5M10 17h5"/>',
  table: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M3 14.5h18M9 5v14"/>',
  server: '<rect x="4" y="4" width="16" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="16" height="6.5" rx="1.5"/><path d="M7.5 7.2h.01M7.5 16.8h.01"/>',
  folder: '<path d="M3 7h6l2 2.5h10V19H3z"/>',
  lock: '<rect x="5.5" y="11" width="13" height="9" rx="2"/><path d="M8.5 11V8a3.5 3.5 0 0 1 7 0v3"/>',
  compare: '<circle cx="9" cy="12" r="6"/><circle cx="15" cy="12" r="6"/>',
  numbers: '<path d="M4 19V9M10 19V5M16 19v-7M21 19H3"/>',
};
const ico = (k) => S(`<svg class="dg-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${G[k] || G.judge}</svg>`);

// Small pictures for the cards. Colours: green good, amber unsure, red wrong, blue the known answer.
const PIC = {
  score: `<svg viewBox="0 0 120 64" aria-hidden="true"><path d="M22 54a38 38 0 0 1 19-33" fill="none" stroke="#c9372c" stroke-width="9"/><path d="M41 21a38 38 0 0 1 38 0" fill="none" stroke="#c9a227" stroke-width="9"/><path d="M79 21a38 38 0 0 1 19 33" fill="none" stroke="#1f8a4c" stroke-width="9"/><path d="M60 54l22-25" stroke="#0a0b0c" stroke-width="3.5" stroke-linecap="round"/><circle cx="60" cy="54" r="5" fill="#0a0b0c"/></svg>`,
  rank: `<svg viewBox="0 0 120 64" aria-hidden="true"><rect x="12" y="30" width="28" height="30" rx="2" fill="#aeb2b6"/><rect x="46" y="12" width="28" height="48" rx="2" fill="#1f8a4c"/><rect x="80" y="40" width="28" height="20" rx="2" fill="#cfd2d5"/><text x="26" y="50" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">2</text><text x="60" y="40" text-anchor="middle" font-size="16" font-weight="700" fill="#fff">1</text><text x="94" y="55" text-anchor="middle" font-size="12" font-weight="700" fill="#fff">3</text></svg>`,
  map: `<svg viewBox="0 0 120 64" aria-hidden="true">${[0, 1, 2, 3, 4, 5].flatMap((c) => [0, 1, 2].map((r) => {
    const hot = { '3,0': '#c9372c', '4,0': '#e8873a', '3,1': '#e8873a', '4,1': '#f2c94c', '1,2': '#f2c94c' }[`${c},${r}`];
    return `<rect x="${6 + c * 18.5}" y="${4 + r * 19}" width="16.5" height="17" rx="2" fill="${hot || '#e3e5e2'}"/>`;
  })).join('')}</svg>`,
  piles: `<svg viewBox="0 0 120 64" aria-hidden="true"><rect x="6" y="6" width="108" height="15" rx="3" fill="#1f8a4c"/><rect x="6" y="25" width="62" height="15" rx="3" fill="#c9a227"/><rect x="6" y="44" width="30" height="15" rx="3" fill="#c9372c"/><text x="14" y="17.5" font-size="10.5" font-weight="700" fill="#fff">Accept</text><text x="14" y="36.5" font-size="10.5" font-weight="700" fill="#fff">Review</text><text x="42" y="55.5" font-size="10.5" font-weight="700" fill="#c9372c">Reject</text></svg>`,
  agree: `<svg viewBox="0 0 120 64" aria-hidden="true"><rect x="22" y="10" width="52" height="38" rx="9" fill="none" stroke="#8b9096" stroke-width="2.5"/><rect x="26" y="13" width="52" height="38" rx="9" fill="none" stroke="#8b9096" stroke-width="2.5"/><rect x="46" y="22" width="52" height="38" rx="9" fill="#b8328022" stroke="#b83280" stroke-width="3"/></svg>`,
  image: `<svg viewBox="0 0 120 64" aria-hidden="true"><rect x="8" y="6" width="104" height="52" rx="4" fill="#3a3d40"/><rect x="8" y="24" width="104" height="22" fill="#9a9ea3"/><path d="M14 24h52" stroke="#3ddc84" stroke-width="3.5" stroke-linecap="round"/><path d="M66 24l14 12h26" stroke="#ff6b5e" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>`,
  shape: `<svg viewBox="0 0 120 64" aria-hidden="true"><path d="M30 34c-3-16 12-26 30-25s27 12 24 25-16 22-31 21-20-8-23-21z" fill="#6b46c133" stroke="#6b46c1" stroke-width="2.5"/><circle cx="100" cy="14" r="3" fill="#6b46c1"/><circle cx="100" cy="14" r="8" fill="none" stroke="#c9372c" stroke-width="2"/><circle cx="16" cy="52" r="2.5" fill="#6b46c1"/><circle cx="16" cy="52" r="7.5" fill="none" stroke="#c9372c" stroke-width="2"/></svg>`,
};

export const DIAGRAM_CSS = `
.xp { --fam-agree: #b83280; --fam-image: #c05621; --fam-shape: #6b46c1; --fam-ref: #0f766e; --amber: #c9a227; }
.xp .dg { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 16px; margin: 0 0 16px; }
.xp .dg-cap { font-size: 13px; font-weight: 600; color: var(--muted); margin: 0 0 12px; }
.xp .dg-fine { font-size: 12px; color: var(--muted); margin: 12px 0 0; line-height: 1.45; max-width: 86ch; }
.xp .dg-ico { width: 26px; height: 26px; color: var(--ink); flex: none; }
.xp .dg svg text { font-family: var(--font); }

.xp .dg-flow { display: flex; align-items: stretch; gap: 6px; }
.xp .dg-node { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 4px; background: var(--bg); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; font-size: 13px; line-height: 1.4; color: var(--muted); }
.xp .dg-node > b { color: var(--ink); font-size: 14px; line-height: 1.3; }
.xp .dg-node.key { border: 2px solid var(--ink); background: var(--surface); }
.xp .dg-node.q { border: 2px dashed var(--bad); background: var(--surface); }
.xp .dg-node.bad { border-top: 4px solid var(--bad); }
.xp .dg-node.good { border-top: 4px solid var(--good); }
.xp .dg-node img { width: 100%; aspect-ratio: 3 / 2; object-fit: cover; border-radius: 3px; display: block; margin-bottom: 2px; }
.xp .dg-tag { font-size: 11px; font-weight: 700; letter-spacing: .05em; text-transform: uppercase; color: var(--muted); }
.xp .dg-arr { flex: none; align-self: center; color: var(--muted); font-size: 20px; line-height: 1; text-align: center; }
.xp .dg-arr::before { content: '→'; }
.xp .dg-arr.txt { font-size: 12px; font-weight: 600; }
.xp .dg-arr.txt::before { content: none; }

.xp .dg-cards { display: grid; gap: 10px; }
.xp .dg-cards.four { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.xp .dg-cards.three { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.xp .dg-card { display: flex; flex-direction: column; gap: 3px; background: var(--bg); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px; font-size: 13px; color: var(--muted); text-decoration: none; line-height: 1.4; }
.xp a.dg-card:hover { border-color: var(--ink); }
.xp .dg-card > svg { width: 100%; max-width: 150px; height: auto; margin-bottom: 6px; }
.xp .dg-card > img { width: 100%; aspect-ratio: 3 / 2; object-fit: cover; border-radius: 3px; margin-bottom: 6px; }
.xp .dg-card > b { color: var(--ink); font-size: 15px; }
.xp .dg-card .ask { color: var(--ink); font-size: 14px; }
.xp .dg-card ul { margin: 4px 0 0; padding-left: 18px; }
.xp .dg-card.fam-agree { border-top: 4px solid var(--fam-agree); }
.xp .dg-card.fam-image { border-top: 4px solid var(--fam-image); }
.xp .dg-card.fam-shape { border-top: 4px solid var(--fam-shape); }

/* Architecture */
.xp .dg-arch { display: grid; grid-template-columns: minmax(0, 1fr) 44px; }
.xp .dg-lane { grid-column: 1; display: grid; grid-template-columns: 11.5em minmax(0, 1fr); gap: 12px; align-items: center; background: var(--bg); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 12px; }
.xp .dg-lane.key { border: 2px solid var(--ink); }
.xp .dg-lane-hd small { display: block; font-size: 11px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }
.xp .dg-lane-hd b { display: block; font-size: 14px; line-height: 1.3; }
.xp .dg-lane-items { display: flex; flex-wrap: wrap; gap: 6px; }
.xp .dg-box { flex: 1 1 150px; display: flex; gap: 8px; align-items: flex-start; text-align: left; font: inherit; color: var(--ink); background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 8px 10px; min-height: 44px; cursor: pointer; }
.xp .dg-box:hover { border-color: var(--muted); }
.xp .dg-box[aria-pressed="true"] { border-color: var(--ink); box-shadow: inset 0 0 0 1px var(--ink); }
.xp .dg-box b { display: block; font-size: 13.5px; line-height: 1.25; }
.xp .dg-box small { display: block; font-size: 12px; color: var(--muted); line-height: 1.3; margin-top: 1px; }
.xp .dg-box .dg-ico { width: 22px; height: 22px; margin-top: 1px; }
.xp .dg-box.fam-agree, .xp .dg-cell.fam-agree { border-left: 4px solid var(--fam-agree); }
.xp .dg-box.fam-image, .xp .dg-cell.fam-image { border-left: 4px solid var(--fam-image); }
.xp .dg-box.fam-shape, .xp .dg-cell.fam-shape { border-left: 4px solid var(--fam-shape); }
.xp .dg-box.fam-ref, .xp .dg-cell.fam-ref { border-left: 4px solid var(--fam-ref); }
.xp .dg-link { grid-column: 1; display: flex; align-items: center; justify-content: center; gap: 8px; padding: 3px 0; font-size: 12px; color: var(--muted); }
.xp .dg-link i { font-style: normal; font-size: 18px; line-height: 1; }
.xp .dg-loop { grid-column: 2; position: relative; margin: 26px 0; border: 2px dashed var(--muted); border-left: 0; border-radius: 0 12px 12px 0; display: flex; align-items: center; justify-content: center; }
.xp .dg-loop::before { content: '◀'; position: absolute; left: -3px; top: -9px; font-size: 13px; line-height: 1; color: var(--muted); }
.xp .dg-loop span { writing-mode: vertical-rl; font-size: 12px; color: var(--muted); padding-left: 12px; white-space: nowrap; }
.xp .dg-loop-note { font-size: 13px; color: var(--muted); margin: 10px 0 0; max-width: none; }
.xp .dg-detail { margin-top: 12px; padding: 12px 14px; border: 1px solid var(--line); border-left: 4px solid var(--ink); border-radius: var(--radius); background: var(--bg); min-height: 96px; }
.xp .dg-detail > b { font-size: 15px; }
.xp .dg-detail p { margin: 4px 0 0; font-size: 14px; max-width: 80ch; }
.xp .dg-detail .dg-code { font-size: 12px; color: var(--muted); }

/* Which check runs */
.xp .dg-qs { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.xp .dg-q { border: 2px solid var(--ink); border-radius: var(--radius); padding: 8px 12px; }
.xp .dg-q small { display: block; font-size: 11px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }
.xp .dg-q b { font-size: 15px; }
.xp .dg-grid { display: grid; grid-template-columns: 9em repeat(2, minmax(0, 1fr)); gap: 6px; }
.xp .dg-grid .hd { font-size: 13px; font-weight: 600; color: var(--muted); padding: 0 2px; align-self: end; }
.xp .dg-grid .rh { font-size: 14px; font-weight: 600; align-self: center; }
.xp .dg-cell { background: var(--bg); border: 1px solid var(--line); border-radius: var(--radius); padding: 8px 10px; font-size: 13px; color: var(--muted); line-height: 1.4; }
.xp .dg-cell b { display: block; color: var(--ink); font-size: 14px; }
.xp .dg .legend { margin: 10px 0 0; }

/* Panes: vote, image fit */
.xp .dg-panes { display: grid; gap: 10px; }
.xp .dg-panes.two { grid-template-columns: 1fr 1fr; }
.xp .dg-panes.three { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.xp .dg-pane { background: var(--bg); border: 1px solid var(--line); border-radius: var(--radius); padding: 12px; font-size: 13px; color: var(--muted); line-height: 1.4; }
.xp .dg-pane.good { border-top: 4px solid var(--good); }
.xp .dg-pane.bad { border-top: 4px solid var(--bad); }
.xp .dg-pane > b { display: block; color: var(--ink); font-size: 15px; margin-bottom: 8px; }
.xp .dg-pane svg { display: block; width: 100%; height: auto; margin-bottom: 8px; }
.xp .dg-pane p { margin: 0 0 4px; max-width: none; }
.xp .dg-pane .n { color: var(--ink); font-weight: 600; }

/* Three piles */
.xp .dg-piles { flex: 1.5 1 0; display: grid; gap: 6px; }
.xp .dg-pile { border: 1px solid var(--line); border-left: 6px solid var(--good); border-radius: var(--radius); background: var(--bg); padding: 7px 12px; font-size: 13px; color: var(--muted); line-height: 1.35; }
.xp .dg-pile b { color: var(--ink); font-size: 14px; margin-right: 6px; }
.xp .dg-pile.review { border-left-color: var(--amber); }
.xp .dg-pile.reject { border-left-color: var(--bad); }

/* Error map funnel */
.xp .dg-funnel { display: grid; grid-template-columns: minmax(0, 250px) minmax(0, 1fr); gap: 20px; align-items: center; }
.xp .dg-funnel svg { width: 100%; height: auto; display: block; }
.xp .dg-stat { display: grid; grid-template-columns: 4.2em minmax(0, 1fr); gap: 10px; align-items: baseline; padding: 8px 0; border-top: 1px solid var(--line); font-size: 14px; }
.xp .dg-stat:first-child { border-top: 0; }
.xp .dg-stat b { font-size: 26px; font-weight: 600; line-height: 1; font-variant-numeric: tabular-nums; }
.xp .dg-stat.flag b { color: #a07d00; } .xp .dg-stat.hit b { color: var(--bad); } .xp .dg-stat.rand b { color: var(--muted); }

/* Tool above the line, answer below it */
.xp .dg-rowlab { display: block; font-size: 11px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); margin: 0 0 6px; }
.xp .dg-wall { display: flex; align-items: center; gap: 8px; margin: 12px 0; padding: 6px 0; border-top: 2px dashed var(--bad); font-size: 13px; font-weight: 600; color: var(--bad); }
.xp .dg-wall .dg-ico { width: 20px; height: 20px; color: var(--bad); }

/* Chips for the ranking picture */
.xp .dg-chips { display: grid; gap: 4px; margin-top: 4px; }
.xp .dg-chips span { display: block; border: 1px solid var(--line); border-radius: 3px; background: var(--surface); padding: 3px 8px; font-size: 13px; color: var(--ink); }
.xp .dg-chips span.top { border-color: var(--good); box-shadow: inset 4px 0 0 var(--good); font-weight: 600; }

/* Before and after */
.xp .dg-jump .row { display: grid; grid-template-columns: minmax(0, 17em) minmax(0, 1fr) 8.5em; gap: 12px; align-items: center; padding: 8px 0; border-top: 1px solid var(--line); font-size: 14px; }
.xp .dg-jump .row:first-child { border-top: 0; }
.xp .dg-jump .nm small { display: block; font-size: 12px; color: var(--muted); }
.xp .dg-jump .track { position: relative; height: 22px; }
.xp .dg-jump .track::before { content: ''; position: absolute; left: 0; right: 0; top: 10px; border-top: 1px solid var(--line); }
.xp .dg-jump .track i { position: absolute; top: 4px; }
.xp .dg-jump .lk { height: 14px; border-left: 2px dashed var(--bad); }
.xp .dg-jump .span { top: 9px !important; height: 4px; background: var(--good); opacity: .45; }
.xp .dg-jump .a, .xp .dg-jump .b { width: 14px; height: 14px; margin-left: -7px; border-radius: 50%; }
.xp .dg-jump .a { background: var(--surface); border: 2px solid var(--muted); }
.xp .dg-jump .b { background: var(--good); }
.xp .dg-jump .n { font-variant-numeric: tabular-nums; color: var(--muted); white-space: nowrap; }
.xp .dg-jump .n b { color: var(--ink); font-size: 16px; }
.xp .dg-key { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 12px; color: var(--muted); margin-top: 8px; }
.xp .dg-key i { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 5px; vertical-align: -1px; }

@media (max-width: 760px) {
  .xp .dg { padding: 12px; }
  .xp .dg-flow { flex-direction: column; }
  .xp .dg-arr::before { content: '↓'; }
  .xp .dg-node img { aspect-ratio: 2 / 1; }
  .xp .dg-cards.four { grid-template-columns: 1fr 1fr; }
  .xp .dg-cards.three, .xp .dg-panes.two, .xp .dg-panes.three, .xp .dg-qs { grid-template-columns: 1fr; }
  .xp .dg-arch { grid-template-columns: 1fr; }
  .xp .dg-loop { display: none; }
  .xp .dg-lane { grid-template-columns: 1fr; gap: 8px; }
  .xp .dg-grid { grid-template-columns: 1fr 1fr; }
  .xp .dg-grid > span:first-child { display: none; }
  .xp .dg-grid .rh { grid-column: 1 / -1; margin-top: 8px; }
  .xp .dg-funnel { grid-template-columns: 1fr; }
  .xp .dg-funnel svg { max-width: 240px; }
  .xp .dg-jump .row { grid-template-columns: 1fr; gap: 3px; }
}
`;

export function makeDiagrams({ doc, rich }) {
  const D = doc.diagrams || {};
  const R = (s) => rich(String(s));

  const frame = (spec, body, cls = '') => h('div', { class: `dg wide ${cls}` },
    spec.cap && h('p', { class: 'dg-cap' }, spec.cap), body, spec.fine && h('p', { class: 'dg-fine' }, R(spec.fine)));
  const node = (o) => h('div', { class: `dg-node ${o.cls || ''}` },
    o.tag && h('small', { class: 'dg-tag' }, o.tag),
    o.img && h('img', { src: `results/${o.img}.webp`, alt: '', loading: 'lazy' }),
    o.ico && ico(o.ico),
    h('b', {}, o.t), o.s && h('span', {}, R(o.s)), o.kids);
  const arr = (txt) => h('div', { class: `dg-arr${txt ? ' txt' : ''}`, 'aria-hidden': txt ? null : 'true' }, txt);
  const chain = (steps) => h('div', { class: 'dg-flow' }, steps.flatMap((s, i) => (i ? [arr(s.via), node(s)] : [node(s)])));

  // A row of boxes joined by arrows: the problem, one mask, the three days.
  const flow = (spec) => frame(spec, chain(spec.steps));

  function cards(spec) {
    return frame(spec, h('div', { class: `dg-cards ${spec.items.length === 4 ? 'four' : 'three'}` }, spec.items.map((it) =>
      h(it.to ? 'a' : 'div', { class: `dg-card ${it.fam ? `fam-${it.fam}` : ''}`, href: it.to ? `#/explain/${it.to}` : null },
        it.pic && S(PIC[it.pic]),
        it.img && h('img', { src: `results/${it.img}.webp`, alt: '', loading: 'lazy' }),
        h('b', {}, it.t),
        it.q && h('span', { class: 'ask' }, it.q),
        it.s && h('span', {}, R(it.s)),
        it.facts && h('ul', {}, it.facts.map((f) => h('li', {}, R(f))))))));
  }

  function arch(spec) {
    const flat = spec.lanes.flatMap((l) => l.items);
    const btns = new Map();
    const detail = h('div', { class: 'dg-detail', role: 'status' });
    const show = (id) => {
      const it = flat.find((x) => x.id === id) || flat[0];
      btns.forEach((b, k) => b.setAttribute('aria-pressed', String(k === it.id)));
      detail.replaceChildren(h('b', {}, it.t), h('p', {}, R(it.d)),
        it.code && h('p', { class: 'dg-code' }, 'In the code: ', it.code.split(', ').flatMap((c, i) => [i ? ', ' : '', h('code', {}, c)])));
    };
    const rows = spec.lanes.flatMap((l, i) => {
      const lane = h('div', { class: `dg-lane ${l.key ? 'key' : ''}`, style: { gridRow: String(2 * i + 1) } },
        h('div', { class: 'dg-lane-hd' }, h('small', {}, l.tag), h('b', {}, l.title)),
        h('div', { class: 'dg-lane-items' }, l.items.map((it) => {
          const b = h('button', { class: `dg-box ${it.fam ? `fam-${it.fam}` : ''}`, type: 'button', 'aria-pressed': 'false', onclick: () => show(it.id) },
            ico(it.ico), h('span', {}, h('b', {}, it.t), h('small', {}, it.s)));
          btns.set(it.id, b);
          return b;
        })));
      const link = spec.links[i] && h('div', { class: 'dg-link', style: { gridRow: String(2 * i + 2) } }, h('i', { 'aria-hidden': 'true' }, '↓'), h('span', {}, spec.links[i]));
      return link ? [lane, link] : [lane];
    });
    // The dashed bracket on the right runs from the last lane (back to the lab) up to the first (in).
    const loop = h('div', { class: 'dg-loop', style: { gridRow: '1 / 10' }, 'aria-hidden': 'true' }, h('span', {}, spec.loop_short));
    show(spec.start);
    return frame(spec, [h('div', { class: 'dg-arch' }, rows, loop), h('p', { class: 'dg-loop-note' }, '↺ ', R(spec.loop)), detail], 'arch');
  }

  function router(spec) {
    return frame(spec, [
      h('div', { class: 'dg-qs' }, spec.q.map((q, i) => h('div', { class: 'dg-q' }, h('small', {}, `Question ${i + 1}`), h('b', {}, q)))),
      h('div', { class: 'dg-link' }, h('i', { 'aria-hidden': 'true' }, '↓'), h('span', {}, spec.link)),
      h('div', { class: 'dg-grid' }, h('span'), spec.cols.map((c) => h('div', { class: 'hd' }, c)),
        spec.rows.flatMap((r) => [h('div', { class: 'rh' }, r.name),
          ...r.cells.map((c) => h('div', { class: `dg-cell fam-${c.fam}` }, h('b', {}, c.t), h('span', {}, R(c.s))))])),
      h('div', { class: 'legend' }, spec.legend.map(([f, t]) => h('span', {}, h('i', { style: { background: `var(--fam-${f})` } }), t))),
    ]);
  }

  function consensus(spec) {
    const lab = (x, t, col = '#6b7075') => `<text x="${x + 32}" y="90" text-anchor="middle" font-size="11" fill="${col}">${t}</text>`;
    const ring = (x, rot, col = '#5b6168') => `<g transform="translate(${x} 8)"><rect width="64" height="64" rx="6" fill="#fff" stroke="#dfe1de"/>
      <circle cx="32" cy="32" r="19" fill="none" stroke="${col}" stroke-width="8" ${rot == null ? '' : `stroke-dasharray="94.4 25" transform="rotate(${rot} 32 32)"`}/>
      ${rot == null ? '' : `<circle cx="32" cy="32" r="19" fill="none" stroke="#ff6b5e" stroke-width="8" opacity=".3" stroke-dasharray="0 94.4 25 0" transform="rotate(${rot} 32 32)"/>`}</g>`;
    const slab = (x, notch, fixed) => `<g transform="translate(${x} 8)"><rect width="64" height="64" rx="6" fill="#3a3d40"/><rect x="14" y="14" width="36" height="36" fill="#3aa76d"/>
      ${notch ? '<rect x="33" y="13" width="18" height="13" fill="#3a3d40" stroke="#ff6b5e" stroke-width="1.5" stroke-dasharray="3 2"/>' : ''}
      ${fixed ? '<rect x="14" y="14" width="36" height="36" fill="none" stroke="#2f6bff" stroke-width="3"/>' : ''}</g>`;
    const to = (x) => `<text x="${x}" y="46" text-anchor="middle" font-size="20" fill="#6b7075">→</text>`;
    const mark = (x, ok) => `<text x="${x}" y="26" text-anchor="middle" font-size="17" font-weight="700" fill="${ok ? '#1f8a4c' : '#c9372c'}">${ok ? '✓' : '✗'}</text>`;
    const left = S(`<svg viewBox="0 0 400 96" role="img" aria-label="Three ring-shaped masks, each with a gap in a different place. Their vote is a complete ring.">
      ${ring(8, -50)}${ring(84, 70)}${ring(160, 190)}${to(254)}${ring(284, null, '#1f8a4c')}${mark(366, true)}
      ${lab(8, 'Mask 1')}${lab(84, 'Mask 2')}${lab(160, 'Mask 3')}${lab(284, 'The vote', '#1f8a4c')}</svg>`);
    const right = S(`<svg viewBox="0 0 400 96" role="img" aria-label="Three AI masks with the same corner missing and one corrected mask. The vote also has the corner missing.">
      ${slab(0, true)}${slab(70, true)}${slab(140, true)}${slab(210, false, true)}${to(296)}${slab(318, true)}${mark(392, false)}
      ${lab(0, 'AI 1')}${lab(70, 'AI 2')}${lab(140, 'AI 3')}${lab(210, 'Corrected', '#2f6bff')}${lab(318, 'The vote', '#c9372c')}</svg>`);
    const pane = (p, pic, cls) => h('div', { class: `dg-pane ${cls}` }, h('b', {}, p.t), pic, h('p', {}, R(p.s)), h('p', { class: 'n' }, R(p.n)));
    return frame(spec, h('div', { class: 'dg-panes two' }, pane(spec.left, left, 'good'), pane(spec.right, right, 'bad')));
  }

  function imgfit(spec) {
    const base = (extra, label) => S(`<svg viewBox="0 0 200 132" role="img" aria-label="${label}">
      <rect width="200" height="132" rx="6" fill="#c9cccf"/><rect x="16" y="8" width="76" height="116" fill="#2b2e31"/><rect x="16" y="44" width="76" height="52" fill="#8c9196"/>${extra}</svg>`);
    const t = (y, s, col = '#0a0b0c', w = 400) => `<text x="100" y="${y}" font-size="11" font-weight="${w}" fill="${col}">${s}</text>`;
    const p1 = base(`<rect x="16" y="8" width="76" height="36" fill="#e3c21a" opacity=".5"/><rect x="16" y="96" width="76" height="28" fill="#e3c21a" opacity=".5"/><rect x="16" y="56" width="76" height="40" fill="#1f8a4c" opacity=".55"/>
      <rect x="16" y="44" width="76" height="12" fill="none" stroke="#fff" stroke-width="1.5" stroke-dasharray="4 3"/>
      ${t(24, 'All say empty:', '#0a0b0c', 600)}${t(37, 'it looks dark')}${t(74, 'All say slab:', '#0a0b0c', 600)}${t(87, 'it looks grey')}`, 'Where all masks agree, empty space looks dark and the slab looks grey.');
    const p2 = base(`<rect x="15" y="43" width="78" height="14" fill="none" stroke="#c9372c" stroke-width="2.5" stroke-dasharray="5 3"/>
      <text x="54" y="54" text-anchor="middle" font-size="12" font-weight="700" fill="#fff">?</text>
      ${t(44, 'Mask A: slab', '#0a0b0c', 600)}${t(59, 'Mask B: empty', '#0a0b0c', 600)}`, 'The masks disagree about one thin strip at the top of the slab.');
    const p3 = S(`<svg viewBox="0 0 200 132" role="img" aria-label="The strip is grey in the picture, like the slab. Mask A is right.">
      <rect width="200" height="132" rx="6" fill="#c9cccf"/>
      <rect x="14" y="12" width="172" height="34" fill="#8c9196" stroke="#c9372c" stroke-width="2.5" stroke-dasharray="5 3"/>
      <text x="100" y="33" text-anchor="middle" font-size="11" font-weight="600" fill="#fff">the strip, zoomed in</text>
      <rect x="14" y="62" width="28" height="22" fill="#8c9196"/><text x="50" y="77" font-size="11" fill="#0a0b0c">like slab: </text><text x="103" y="77" font-size="12" font-weight="700" fill="#1f8a4c">yes ✓</text>
      <rect x="14" y="94" width="28" height="22" fill="#2b2e31"/><text x="50" y="109" font-size="11" fill="#0a0b0c">like empty: </text><text x="111" y="109" font-size="12" font-weight="700" fill="#c9372c">no ✗</text></svg>`);
    const pics = [p1, p2, p3];
    return frame(spec, h('div', { class: 'dg-panes three' }, spec.steps.map((s, i) => h('div', { class: 'dg-pane' }, h('b', {}, s.t), pics[i], h('p', {}, R(s.s))))));
  }

  function triage(spec) {
    return frame(spec, [
      h('div', { class: 'dg-flow' }, node(spec.in), arr(), node({ ...spec.judge, cls: 'key' }), arr(),
        h('div', { class: 'dg-piles' }, spec.piles.map(([cls, t, s]) => h('div', { class: `dg-pile ${cls}` }, h('b', {}, t), R(s))))),
      h('div', { class: 'dg-link' }, h('i', { 'aria-hidden': 'true' }, '↓'), h('span', {}, spec.link)),
      chain(spec.review),
      h('p', { class: 'dg-loop-note' }, '↺ ', R(spec.loop)),
    ]);
  }

  function funnel(spec) {
    const flagged = ['2,3', '2,4', '2,5', '2,6', '2,7', '3,5', '3,6', '3,7', '6,1', '6,2'];
    const other = ['0,1', '1,8', '4,2', '4,7', '5,9', '7,5', '8,0', '8,7', '9,3', '3,1', '6,8', '0,5', '9,8', '5,4'];
    let seed = 11;
    const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    const dot = (key) => { const [r, c] = key.split(',').map(Number); return `<circle cx="${(c * 20 + 4 + rnd() * 11).toFixed(1)}" cy="${(r * 20 + 4 + rnd() * 11).toFixed(1)}" r="2.6" fill="#c9372c"/>`; };
    let cells = '';
    for (let r = 0; r < 10; r++) for (let c = 0; c < 10; c++) cells += `<rect x="${c * 20}" y="${r * 20}" width="19" height="19" rx="2" fill="${flagged.includes(`${r},${c}`) ? '#f2c94c' : '#e3e5e2'}"/>`;
    const inside = Array.from({ length: spec.inside }, (_, i) => dot(flagged[i % flagged.length])).join('');
    const outside = Array.from({ length: spec.total - spec.inside }, (_, i) => dot(other[i % other.length])).join('');
    const pic = S(`<svg viewBox="0 0 199 199" role="img" aria-label="${spec.alt}">${cells}${inside}${outside}</svg>`);
    return frame(spec, h('div', { class: 'dg-funnel' }, pic,
      h('div', {}, spec.lines.map(([v, t, cls]) => h('div', { class: `dg-stat ${cls}` }, h('b', {}, v), h('span', {}, R(t)))))));
  }

  function fair(spec) {
    return frame(spec, [
      h('small', { class: 'dg-rowlab' }, spec.top_label), chain(spec.top),
      h('div', { class: 'dg-wall' }, ico('lock'), h('span', {}, spec.wall)),
      h('small', { class: 'dg-rowlab' }, spec.bottom_label), chain(spec.bottom),
    ]);
  }

  function rank(spec) {
    const chips = (list, ranked) => h('div', { class: 'dg-chips' }, list.map((c, i) => h('span', { class: ranked && !i ? 'top' : null }, ranked ? `${i + 1}. ${c}` : c)));
    return frame(spec, h('div', { class: 'dg-flow' },
      node({ t: spec.in.t, s: spec.in.s, kids: chips(spec.in.list) }), arr(),
      node({ ...spec.judge, cls: 'key' }), arr(),
      node({ t: spec.out.t, s: spec.out.s, kids: chips(spec.out.list, true) })));
  }

  function jump(spec) {
    const x = (v) => `${100 * v}%`;
    return frame(spec, [h('div', { class: 'dg-jump' }, spec.rows.map((r) => h('div', { class: 'row' },
      h('span', { class: 'nm' }, r.name, r.sub && h('small', {}, r.sub)),
      h('div', { class: 'track' },
        h('i', { class: 'lk', style: { left: x(r.luck) } }),
        h('i', { class: 'span', style: { left: x(Math.min(r.from, r.to)), width: x(Math.abs(r.to - r.from)) } }),
        h('i', { class: 'a', style: { left: x(r.from) } }), h('i', { class: 'b', style: { left: x(r.to) } })),
      h('span', { class: 'n' }, r.from_t, ' → ', h('b', {}, r.to_t))))),
    h('div', { class: 'dg-key' },
      h('span', {}, h('i', { style: { background: 'var(--surface)', border: '2px solid var(--muted)' } }), spec.key[0]),
      h('span', {}, h('i', { style: { background: 'var(--good)' } }), spec.key[1]),
      h('span', {}, h('i', { style: { borderRadius: '0', width: '0', borderLeft: '2px dashed var(--bad)' } }), spec.key[2]))]);
  }

  const KIND = { problem: flow, one_mask: flow, timeline: flow, outputs: cards, datasets: cards, families: cards, arch, router, consensus, imgfit, triage, map_funnel: funnel, fair_split: fair, rank, v6_jump: jump };

  return (part) => {
    const spec = D[part.diagram], draw = KIND[part.diagram];
    if (!spec || !draw) return h('p', { class: 'note muted' }, `Diagram missing (${part.diagram}).`);
    return draw(spec);
  };
}
