# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Build standalone workspaces/yoel/adaptive-triage/arena.html from arena_data.json.
Works directly from file:// with no server or network.
Run from repo root: uv run workspaces/yoel/adaptive-triage/build_arena.py
"""
import json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
DATA = json.loads((HERE / "arena_data.json").read_text())

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Review order: live stream replay</title>
<style>
:root {
  --ink: #1f1f1f;
  --text: #525252;
  --subtle: #707070;
  --line: #e6e6e6;
  --edge: #b5b5b5;
  --fill: #f5f5f5;
  --paper: #ffffff;
  --page: #fafafa;
  --go: #1d5fe0;
  --go-dark: #174bb3;
  --error: #e82127;
  --error-soft: #fdecec;
  --ok: #2e9e4f;
  --ok-soft: #e6f4ea;
  --warn: #b45309;
  --warn-soft: #fef3c7;
  --font: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--text); font: 400 14px/1.45 var(--font); -webkit-font-smoothing: antialiased; }
h1, h2, h3, p { margin: 0; }
.wrap { max-width: 1260px; margin: 0 auto; padding: 24px 28px 36px; }
.num { font-variant-numeric: tabular-nums; }

/* Header */
.head { display: flex; align-items: flex-end; justify-content: space-between; gap: 16px; margin-bottom: 16px; }
.head h1 { font-size: 22px; font-weight: 500; color: var(--ink); letter-spacing: -0.02em; }
.head p { font-size: 13px; color: var(--subtle); margin-top: 4px; }

/* Controls bar */
.bar { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; padding: 12px 14px; background: var(--paper); border: 1px solid var(--line); border-radius: 10px; margin-bottom: 14px; }
.tabs { display: flex; gap: 6px; flex-wrap: wrap; }
.btn { display: inline-flex; align-items: center; justify-content: center; height: 32px; padding: 0 12px; border: 1px solid var(--line); border-radius: 7px; background: var(--paper); color: var(--ink); font: 500 13px/1 var(--font); cursor: pointer; transition: background 120ms, border-color 120ms; }
.btn:hover { background: var(--fill); }
.btn.on { background: var(--ink); border-color: var(--ink); color: var(--paper); }
.btn.main { background: var(--go); border-color: var(--go); color: #fff; min-width: 72px; }
.btn.main:hover { background: var(--go-dark); border-color: var(--go-dark); }
.sep { width: 1px; height: 22px; background: var(--line); margin: 0 2px; }
.scrub { display: flex; align-items: center; gap: 10px; flex: 1; min-width: 200px; }
.scrub input[type=range] { flex: 1; accent-color: var(--ink); cursor: pointer; }
.scrub .lbl { font-size: 13px; color: var(--ink); font-weight: 500; white-space: nowrap; min-width: 112px; text-align: right; }

/* Legend */
.legend { display: flex; flex-wrap: wrap; align-items: center; gap: 16px; font-size: 12px; color: var(--subtle); margin: 0 2px 14px; }
.legend span { display: inline-flex; align-items: center; gap: 6px; }
.sw { width: 12px; height: 12px; border-radius: 3px; display: inline-block; flex: none; }
.sw-wg { background: #d4d4d4; }
.sw-wb { background: var(--error); }
.sw-bc { background: #262626; box-shadow: inset 0 0 0 2px #262626; position: relative; }
.sw-bc::after { content: ""; position: absolute; inset: 3px; border-radius: 50%; background: var(--error); }
.sw-ag { background: var(--ok-soft); border: 1px solid #a7dbb5; }
.sw-ov { background: var(--ok-soft); border: 1px solid var(--go); }
.sw-ab { background: var(--error-soft); border: 1.5px solid var(--error); }
.sw-cur { background: var(--go); }

/* 3 lanes */
.lanes { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }
.lane { background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 16px; display: flex; flex-direction: column; gap: 12px; }
.lane-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; min-height: 58px; }
.lane h2 { font-size: 15px; font-weight: 600; color: var(--ink); }
.lane .rule { font-size: 12px; color: var(--subtle); margin-top: 2px; }
.badge { font-size: 11px; font-weight: 500; padding: 3px 8px; border-radius: 99px; white-space: nowrap; }
.badge.drift { background: var(--warn-soft); color: var(--warn); border: 1px solid #fcd34d; }
.badge.ov { background: #e8f0fe; color: var(--go); }

/* KPIs */
.kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; padding: 10px 0; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
.kpi .v { font-size: 19px; font-weight: 600; color: var(--ink); line-height: 1.15; }
.kpi .v.bad { color: var(--error); }
.kpi .v.good { color: var(--ok); }
.kpi .k { font-size: 11px; color: var(--subtle); margin-top: 3px; }

/* Frame grid */
.grid-wrap { min-height: 138px; }
.grid { display: grid; grid-template-columns: repeat(16, 1fr); gap: 4px; }
.cell { aspect-ratio: 1; border-radius: 3px; position: relative; transition: transform 140ms, background 140ms; }
.cell.empty { background: #f2f2f2; }
.cell.s0 { background: #d4d4d4; }                                        /* waiting good */
.cell.s1 { background: var(--error); }                                   /* waiting bad */
.cell.s2 { background: #ccebd5; }                                        /* full review good */
.cell.s3 { background: #262626; }                                        /* bad caught */
.cell.s3::after { content: ""; position: absolute; inset: 28%; border-radius: 50%; background: var(--error); }
.cell.s4 { background: var(--error-soft); box-shadow: inset 0 0 0 1.5px var(--error); } /* bad missed in full */
.cell.s5 { background: var(--ok-soft); box-shadow: inset 0 0 0 1px #b6e2c2; }           /* auto good */
.cell.s6 { background: var(--error-soft); box-shadow: inset 0 0 0 1.5px var(--error); } /* auto bad */
.cell.s7 { background: var(--ok-soft); box-shadow: inset 0 0 0 1.2px var(--go); }       /* overview good */
.cell.s8 { background: var(--error-soft); box-shadow: inset 0 0 0 1.5px var(--error); } /* overview bad */
.cell.s9 { background: #e5e5e5; }                                        /* false reject */
.cell.cur { outline: 2px solid var(--go); outline-offset: 1px; z-index: 2; transform: scale(1.18); }
.cell.ov-flash { outline: 2px solid var(--go); outline-offset: 0px; z-index: 1; }
.cell.drift-mark::before { content: ""; position: absolute; left: -2px; top: -2px; bottom: -2px; width: 2px; background: var(--warn); }

/* Sparkline */
.spark-box { margin-top: auto; }
.spark-head { display: flex; justify-content: space-between; font-size: 11px; color: var(--subtle); margin-bottom: 4px; }
.spark { width: 100%; height: 48px; display: block; background: var(--page); border: 1px solid var(--line); border-radius: 6px; }

/* Summary benchmark footer */
.bench { margin-top: 20px; background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; }
.bench h3 { font-size: 13px; font-weight: 600; color: var(--ink); margin-bottom: 8px; }
.bench table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
.bench th, .bench td { text-align: left; padding: 6px 10px; border-bottom: 1px solid var(--line); }
.bench th { color: var(--subtle); font-weight: 500; }
.bench td.r, .bench th.r { text-align: right; font-variant-numeric: tabular-nums; }
.bench tr:last-child td { border-bottom: 0; }
.foot { margin-top: 10px; font-size: 12px; color: var(--subtle); }
</style>
</head>
<body>
<div class="wrap">
  <div class="head">
    <div>
      <h1>Which image should a person see next?</h1>
      <p id="sub"></p>
    </div>
  </div>

  <div class="bar">
    <div class="tabs" id="tabs"></div>
    <span class="sep"></span>
    <button class="btn main" id="play">Play</button>
    <button class="btn" id="step">Step</button>
    <button class="btn" id="reset">Reset</button>
    <button class="btn" id="speed">1x</button>
    <div class="scrub">
      <input type="range" id="range" min="0" max="1" value="0">
      <span class="lbl num" id="clock">Frame 0</span>
    </div>
  </div>

  <div class="legend">
    <span><i class="sw sw-wb"></i>Waiting (bad mask)</span>
    <span><i class="sw sw-wg"></i>Waiting (good mask)</span>
    <span><i class="sw sw-bc"></i>Bad mask caught</span>
    <span><i class="sw sw-ag"></i>Accepted (good)</span>
    <span><i class="sw sw-ov"></i>Accepted in scene overview</span>
    <span><i class="sw sw-ab"></i>Bad mask slipped through</span>
    <span><i class="sw sw-cur"></i>Being checked now</span>
  </div>

  <div class="lanes" id="lanes"></div>

  <div class="bench">
    <h3>Measured averages across 100 streams (real score tables, 1 full review per 4 arrivals, 10% human slip rate)</h3>
    <table>
      <thead>
        <tr>
          <th>Stream &amp; rule</th>
          <th class="r">Avg waiting queue</th>
          <th class="r">Full reviews</th>
          <th class="r">Overviews</th>
          <th class="r">Bad in accepted</th>
          <th class="r">Bad-mask wait</th>
        </tr>
      </thead>
      <tbody>
        <tr><td>Lamella (3 given models, burst): Arrival order + learned limit</td><td class="r">17.1%</td><td class="r">46.4%</td><td class="r">0%</td><td class="r">11.3%</td><td class="r">57.7%</td></tr>
        <tr><td>Lamella (3 given models, burst): Worst first + learned limit</td><td class="r">21.9%</td><td class="r">28.9%</td><td class="r">0%</td><td class="r">12.3%</td><td class="r"><strong>14.6%</strong></td></tr>
        <tr><td><strong>Lamella (3 given models, burst): Worst first + Scene overview (zero unseen accepts, 70% catch)</strong></td><td class="r">28.7%</td><td class="r">53.5%</td><td class="r">15.2%</td><td class="r"><strong>5.5%</strong> (CI 2.7-9.3%)</td><td class="r">39.2%</td></tr>
        <tr><td>SynapseNet (real labels, independent): Arrival order + learned limit</td><td class="r">22.0%</td><td class="r">47.5%</td><td class="r">0%</td><td class="r">4.4%</td><td class="r">76.4%</td></tr>
        <tr><td><strong>SynapseNet (real labels, independent): Worst first + learned limit</strong></td><td class="r">25.2%</td><td class="r"><strong>34.7%</strong></td><td class="r">0%</td><td class="r"><strong>5.0%</strong></td><td class="r"><strong>30.5%</strong></td></tr>
        <tr><td>SynapseNet (real labels, independent): Naive threshold-probing VoI (dropped)</td><td class="r">18.9%</td><td class="r">43.0%</td><td class="r">0%</td><td class="r">5.7%</td><td class="r">63.5%</td></tr>
      </tbody>
    </table>
    <p class="foot">Rank-CUSUM drift alert (h = 1.5): flags 50-82% of sudden drops in 5-14 frames with 2.0-7.7% false alarms on stationary streams. Source: workspaces/yoel/adaptive-triage/README.md.</p>
  </div>
</div>

<script>
const SCENARIOS = __DATA__;
const LABELS = {
  lamella_burst: "Lamella sequences",
  synapse_drift: "Mid-run drift",
  synapse_indep: "SynapseNet (independent)",
};
const SPEEDS = [1, 3, 8];
let scIdx = 0, tick = 0, playing = false, timer = 0, speedIdx = 0;

const $ = (s, el = document) => el.querySelector(s);

function maxSteps(sc) {
  return Math.max(...sc.lanes.map(l => l.trace.steps.length));
}

function renderTabs() {
  $('#tabs').innerHTML = SCENARIOS.map((s, i) =>
    `<button class="btn ${i === scIdx ? 'on' : ''}" data-sc="${i}">${LABELS[s.id] || s.title}</button>`
  ).join('');
  document.querySelectorAll('[data-sc]').forEach(b => b.onclick = () => {
    stop(); scIdx = +b.dataset.sc; tick = Math.min(Math.floor(SCENARIOS[scIdx].n * 0.75), maxSteps(SCENARIOS[scIdx]) - 1); tick = Math.min(Math.floor(SCENARIOS[0].n * 0.75), maxSteps(SCENARIOS[0]) - 1);
setupScenario();
  });
}

function setupScenario() {
  const sc = SCENARIOS[scIdx];
  renderTabs();
  $('#sub').textContent = `${sc.title}. ${sc.subtitle}`;
  const ms = maxSteps(sc);
  const r = $('#range');
  r.max = ms - 1;
  r.value = tick;

  const cols = sc.n > 100 ? 16 : sc.n > 58 ? 12 : 11;
  $('#lanes').innerHTML = sc.lanes.map((ln, li) => `
    <section class="lane" id="lane-${li}">
      <div class="lane-head">
        <div>
          <h2>${ln.label}</h2>
          <p class="rule">${ln.rule}</p>
        </div>
        <div class="badges" id="b-${li}"></div>
      </div>
      <div class="kpis" id="k-${li}"></div>
      <div class="grid-wrap">
        <div class="grid" id="g-${li}" style="grid-template-columns:repeat(${cols}, 1fr)"></div>
      </div>
      <div class="spark-box">
        <div class="spark-head"><span>Waiting queue</span><span class="num" id="q-${li}">0 waiting</span></div>
        <svg class="spark" id="s-${li}" viewBox="0 0 300 48" preserveAspectRatio="none"></svg>
      </div>
    </section>
  `).join('');
  draw();
}

function draw() {
  const sc = SCENARIOS[scIdx];
  const ms = maxSteps(sc);
  const curStep0 = sc.lanes[0].trace.steps[Math.min(tick, sc.lanes[0].trace.steps.length - 1)];
  $('#range').value = tick;
  $('#clock').textContent = curStep0.here < sc.n ? `Arrived ${curStep0.here} / ${sc.n}` : `Draining (${tick + 1}/${ms})`;

  const maxQ = Math.max(10, ...sc.lanes.flatMap(l => l.trace.steps.map(x => x.q)));

  sc.lanes.forEach((ln, li) => {
    const steps = ln.trace.steps;
    const idx = Math.min(tick, steps.length - 1);
    const st = steps[idx];
    const done = idx === steps.length - 1;

    // Badges
    let badges = '';
    if (st.drift && (sc.drift_start != null || li === 1)) {
      badges += `<span class="badge drift">Drift alert (f.${ln.trace.drift_at})</span>`;
    }
    if (st.ov_c && st.ov_c.length) {
      badges += `<span class="badge ov">Overview cleared ${st.ov_c.length}</span>`;
    }
    $(`#b-${li}`).innerHTML = badges;

    // KPIs
    const badAccPct = st.acc ? ((100 * st.ab) / st.acc).toFixed(1) + '%' : '-';
    const badAccClass = st.acc && (st.ab / st.acc) > 0.10 ? 'bad' : st.acc ? 'good' : '';
    const revStr = st.ovs ? `${st.full} <span style="font-size:12px;font-weight:400;color:var(--subtle)">+${st.ovs} ov</span>` : `${st.full}`;
    $(`#k-${li}`).innerHTML = `
      <div class="kpi"><div class="v num">${st.bc}<span style="font-size:12px;font-weight:400;color:var(--subtle)">/${sc.n_bad}</span></div><div class="k">Bad caught</div></div>
      <div class="kpi"><div class="v num">${st.bw == null ? '-' : st.bw.toFixed(1)}</div><div class="k">Avg bad wait</div></div>
      <div class="kpi"><div class="v num">${revStr}</div><div class="k">Full reviews</div></div>
      <div class="kpi"><div class="v num ${badAccClass}">${badAccPct}</div><div class="k">Bad in accepted</div></div>
    `;

    // Grid cells
    const ovSet = new Set(st.ov_c || []);
    let cells = '';
    for (let i = 0; i < sc.n; i++) {
      if (i >= st.here) {
        cells += `<div class="cell empty"></div>`;
      } else {
        const code = st.st[i];
        const cls = ['cell', `s${code}`];
        if (st.rev === i && !done) cls.push('cur');
        if (ovSet.has(i) && !done) cls.push('ov-flash');
        if (sc.drift_start != null && i === sc.drift_start) cls.push('drift-mark');
        cells += `<div class="${cls.join(' ')}" title="${sc.cases[i]} (score ${sc.scores[i]}, ${sc.bad[i] ? 'bad' : 'good'})"></div>`;
      }
    }
    $(`#g-${li}`).innerHTML = cells;

    // Sparkline of waiting queue up to idx
    $(`#q-${li}`).textContent = `${st.q} waiting`;
    const pts = [];
    for (let k = 0; k <= idx; k++) {
      const x = (k / Math.max(ms - 1, 1)) * 300;
      const y = 44 - (steps[k].q / maxQ) * 38;
      pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
    }
    let driftLine = '';
    if (sc.drift_start != null) {
      const dx = (sc.drift_start / Math.max(ms - 1, 1)) * 300;
      driftLine = `<line x1="${dx.toFixed(1)}" y1="2" x2="${dx.toFixed(1)}" y2="46" stroke="#f59e0b" stroke-width="1.2" stroke-dasharray="3 3"/>`;
    }
    const poly = pts.length > 1 ? `<polyline fill="none" stroke="#1f1f1f" stroke-width="1.6" points="${pts.join(' ')}"/>` : '';
    const area = pts.length > 1 ? `<polygon fill="rgba(31,31,31,0.08)" points="0,46 ${pts.join(' ')} ${pts[pts.length - 1].split(',')[0]},46"/>` : '';
    $(`#s-${li}`).innerHTML = driftLine + area + poly;
  });
}

function stop() {
  playing = false;
  clearInterval(timer);
  $('#play').textContent = 'Play';
}

function start() {
  const ms = maxSteps(SCENARIOS[scIdx]);
  if (tick >= ms - 1) tick = 0;
  playing = true;
  $('#play').textContent = 'Pause';
  clearInterval(timer);
  const interval = Math.round(240 / SPEEDS[speedIdx]);
  timer = setInterval(() => {
    const m = maxSteps(SCENARIOS[scIdx]);
    if (tick >= m - 1) { stop(); return; }
    tick += 1;
    draw();
  }, interval);
}

$('#play').onclick = () => playing ? stop() : start();
$('#step').onclick = () => { stop(); tick = Math.min(tick + 1, maxSteps(SCENARIOS[scIdx]) - 1); draw(); };
$('#reset').onclick = () => { stop(); tick = 0; draw(); };
$('#speed').onclick = () => {
  speedIdx = (speedIdx + 1) % SPEEDS.length;
  $('#speed').textContent = `${SPEEDS[speedIdx]}x`;
  if (playing) start();
};
$('#range').oninput = (e) => { stop(); tick = +e.target.value; draw(); };

tick = Math.min(Math.floor(SCENARIOS[0].n * 0.75), maxSteps(SCENARIOS[0]) - 1);
setupScenario();
</script>
</body>
</html>
"""

out = HERE / "arena.html"
out.write_text(HTML.replace("__DATA__", json.dumps(DATA, separators=(",", ":"))))
print(f"Built {out} ({out.stat().st_size / 1024:.1f} KB)")
