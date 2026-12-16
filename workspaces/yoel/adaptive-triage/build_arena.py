# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Build standalone workspaces/yoel/adaptive-triage/arena.html from arena_data.json.
Desktop-first, calm, plain words, 4-entry key, 2 headline numbers per card, scene overview lit up.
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
<title>Which image should a person see next?</title>
<style>
:root {
  --ink: #1f1f1f;
  --text: #525252;
  --subtle: #707070;
  --line: #e6e6e6;
  --fill: #f5f5f5;
  --paper: #ffffff;
  --page: #fafafa;
  --go: #1d5fe0;
  --go-dark: #174bb3;
  --go-soft: #e8f0fe;
  --error: #e82127;
  --error-soft: #fdecec;
  --ok-soft: #dff2e4;
  --ok-edge: #a7dbb5;
  --warn: #b45309;
  --warn-soft: #fef3c7;
  --font: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--text); font: 400 14px/1.45 var(--font); -webkit-font-smoothing: antialiased; }
h1, h2, h3, p { margin: 0; }
.wrap { max-width: 1240px; margin: 0 auto; padding: 24px 28px 36px; }
.num { font-variant-numeric: tabular-nums; }

/* Header */
.head { margin-bottom: 16px; }
.head h1 { font-size: 22px; font-weight: 500; color: var(--ink); letter-spacing: -0.02em; }
.head p { font-size: 13px; color: var(--subtle); margin-top: 4px; }

/* Controls */
.bar { display: flex; align-items: center; gap: 10px; padding: 10px 14px; background: var(--paper); border: 1px solid var(--line); border-radius: 10px; margin-bottom: 14px; }
.tabs { display: flex; gap: 6px; }
.btn { display: inline-flex; align-items: center; justify-content: center; height: 32px; padding: 0 12px; border: 1px solid var(--line); border-radius: 7px; background: var(--paper); color: var(--ink); font: 500 13px/1 var(--font); cursor: pointer; transition: background 120ms, border-color 120ms; white-space: nowrap; }
.btn:hover { background: var(--fill); }
.btn.on { background: var(--ink); border-color: var(--ink); color: var(--paper); }
.btn.main { background: var(--go); border-color: var(--go); color: #fff; min-width: 72px; }
.btn.main:hover { background: var(--go-dark); border-color: var(--go-dark); }
.sep { width: 1px; height: 22px; background: var(--line); margin: 0 2px; }
.scrub { display: flex; align-items: center; gap: 10px; flex: 1; min-width: 180px; }
.scrub input[type=range] { flex: 1; accent-color: var(--ink); cursor: pointer; }
.scrub .lbl { font-size: 13px; color: var(--ink); font-weight: 500; white-space: nowrap; min-width: 128px; text-align: right; }

/* Key: 4 entries only */
.legend { display: flex; align-items: center; gap: 22px; font-size: 12.5px; color: var(--subtle); margin: 0 2px 14px; }
.legend span { display: inline-flex; align-items: center; gap: 7px; }
.sw { width: 13px; height: 13px; border-radius: 3px; display: inline-block; flex: none; position: relative; }
.sw-wait { background: linear-gradient(135deg, #d4d4d4 50%, var(--error) 50%); }
.sw-bad { background: #262626; }
.sw-bad::after { content: ""; position: absolute; inset: 3.5px; border-radius: 50%; background: var(--error); }
.sw-ok { background: var(--ok-soft); border: 1px solid var(--ok-edge); }
.sw-wrong { background: var(--error-soft); border: 1.5px solid var(--error); }
.sw-mistake { background: repeating-linear-gradient(135deg, #f5f5f5, #f5f5f5 2.5px, #b8b8b8 2.5px, #b8b8b8 4px); border: 1px solid #9e9e9e; }

/* 3 lanes */
.lanes { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }
.lane { background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 18px; display: flex; flex-direction: column; gap: 14px; transition: border-color 180ms, box-shadow 180ms; }
.lane.lit { border-color: var(--go); box-shadow: 0 0 0 2px rgba(29, 95, 224, 0.14); }
.lane-head { display: flex; flex-direction: column; gap: 3px; min-height: 50px; }
.lane-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 24px; }
.lane h2 { font-size: 15px; font-weight: 600; color: var(--ink); white-space: nowrap; }
.lane .rule { font-size: 12.5px; color: var(--subtle); line-height: 1.35; }
.badge { font-size: 11.5px; font-weight: 500; padding: 3px 9px; border-radius: 99px; white-space: nowrap; flex: none; }
.badge.drift { background: var(--warn-soft); color: var(--warn); border: 1px solid #fcd34d; }
.badge.ov { background: var(--go-soft); color: var(--go); border: 1px solid rgba(29, 95, 224, 0.25); }

/* 2 large numbers only */
.kpis { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; padding: 12px 0; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
.kpi .v { font-size: 24px; font-weight: 600; color: var(--ink); line-height: 1.15; letter-spacing: -0.02em; }
.kpi .v small { font-size: 13px; font-weight: 400; color: var(--subtle); letter-spacing: 0; }
.kpi .k { font-size: 12px; color: var(--subtle); margin-top: 4px; }

/* Frame grid */
.grid-wrap { min-height: 154px; }
.grid { display: grid; gap: 4px; }
.cell { aspect-ratio: 1; border-radius: 3px; position: relative; transition: transform 160ms, background 160ms, box-shadow 160ms; }
.cell.empty { background: #f2f2f2; }
.cell.s0 { background: #d4d4d4; }                                                 /* waiting good */
.cell.s1 { background: var(--error); }                                            /* waiting bad */
.cell.s2 { background: var(--ok-soft); box-shadow: inset 0 0 0 1px var(--ok-edge); } /* accepted good */
.cell.s3 { background: #262626; }                                                 /* found bad */
.cell.s3::after { content: ""; position: absolute; inset: 28%; border-radius: 50%; background: var(--error); }
.cell.s4 { background: var(--error-soft); box-shadow: inset 0 0 0 1.5px var(--error); } /* wrongly accepted */
.cell.s5 { background: repeating-linear-gradient(135deg, #f5f5f5, #f5f5f5 2.5px, #b8b8b8 2.5px, #b8b8b8 4px); box-shadow: inset 0 0 0 1px #9e9e9e; } /* sent back by mistake */
.cell.cur { outline: 2px solid var(--go); outline-offset: 1px; z-index: 2; transform: scale(1.16); }
.cell.ov-lit { background: var(--go-soft) !important; box-shadow: 0 0 0 2px var(--go), 0 0 10px rgba(29, 95, 224, 0.35) !important; z-index: 3; transform: scale(1.14); }
.cell.drift-mark::before { content: ""; position: absolute; left: -2px; top: -2px; bottom: -2px; width: 2px; background: var(--warn); }

/* One calm summary line under the picture */
.caption { font-size: 12.5px; color: var(--text); min-height: 20px; display: flex; align-items: center; justify-content: space-between; gap: 8px; padding-top: 2px; }
.caption .ov-note { color: var(--go); font-weight: 500; }

/* Expert table below */
.bench { margin-top: 22px; background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; }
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
    <h1>Which image should a person see next?</h1>
    <p id="sub"></p>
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
      <span class="lbl num" id="clock">Image 0</span>
    </div>
  </div>

  <div class="legend">
    <span><i class="sw sw-wait"></i>Waiting (bad masks in red)</span>
    <span><i class="sw sw-bad"></i>Found bad</span>
    <span><i class="sw sw-ok"></i>Accepted</span>
    <span><i class="sw sw-wrong"></i>Wrongly accepted</span>
    <span><i class="sw sw-mistake"></i>Sent back by mistake</span>
  </div>

  <div class="lanes" id="lanes"></div>

  <div class="bench">
    <h3>Averages across 100 streams (for the write-up: 1 full review per 4 arrivals, 10% review error)</h3>
    <table>
      <thead>
        <tr>
          <th>Stream and rule</th>
          <th class="r">Waiting on average</th>
          <th class="r">Images opened</th>
          <th class="r">Scene checks</th>
          <th class="r">Bad among accepted</th>
          <th class="r">Bad-mask wait (% of stream)</th>
        </tr>
      </thead>
      <tbody>
        <tr><td>Lamella (3 given models, sequences, nothing unseen): Worst first alone</td><td class="r">38.3%</td><td class="r">100.0%</td><td class="r">0%</td><td class="r">3.8% (1.5-6.5%)</td><td class="r">66.6%</td></tr>
        <tr><td><strong>Lamella (3 given models, sequences, nothing unseen): Worst first + scene overview (70% catch)</strong></td><td class="r"><strong>28.7%</strong></td><td class="r"><strong>53.5%</strong></td><td class="r">15.2%</td><td class="r"><strong>5.5%</strong> (2.7-9.3%)</td><td class="r"><strong>39.2%</strong></td></tr>
        <tr><td>Lamella (3 given models, sequences, with learned limit): Worst first</td><td class="r">21.9%</td><td class="r">28.9%</td><td class="r">0%</td><td class="r">12.3% (7.0-18.9%)</td><td class="r">14.6%</td></tr>
        <tr><td>SynapseNet (real labels, independent, with learned limit): Arrival order</td><td class="r">22.0%</td><td class="r">47.5%</td><td class="r">0%</td><td class="r">4.4%</td><td class="r">76.4%</td></tr>
        <tr><td><strong>SynapseNet (real labels, independent, with learned limit): Worst first</strong></td><td class="r">25.2%</td><td class="r"><strong>34.7%</strong></td><td class="r">0%</td><td class="r"><strong>5.0%</strong></td><td class="r"><strong>30.5%</strong></td></tr>
        <tr><td>SynapseNet (real labels, independent, with learned limit): Check high scores first (dropped)</td><td class="r">18.9%</td><td class="r">43.0%</td><td class="r">0%</td><td class="r">5.7%</td><td class="r">63.5%</td></tr>
      </tbody>
    </table>
    <p class="foot">Drop alert (Rank-CUSUM, h = 1.5): detects 50-82% of sudden drops in 5-14 frames with 2.0-7.7% false alarms on steady streams. Source: workspaces/yoel/adaptive-triage/README.md.</p>
  </div>
</div>

<script>
const SCENARIOS = __DATA__;
const LABELS = {
  lamella_burst: "Lamella sequences",
  synapse_drift: "Sudden quality drop",
  synapse_indep: "Another microscope",
};
const SPEEDS = [1, 3, 8];
let scIdx = 0, tick = 0, playing = false, timer = 0, speedIdx = 0;

const $ = (s, el = document) => el.querySelector(s);

function maxSteps(sc) {
  return Math.max(...sc.lanes.map(l => l.trace.steps.length));
}

function initialTick(sc) {
  // Start on a clear mid-to-late moment (prefer an overview tick near the end of arrivals if present)
  const ovLane = sc.lanes.find(l => l.trace.mode === 'worst_ov_noblind');
  if (ovLane) {
    const steps = ovLane.trace.steps;
    for (let k = Math.min(sc.n - 1, steps.length - 1); k >= Math.floor(sc.n * 0.65); k--) {
      if ((steps[k].ov_c && steps[k].ov_c.length >= 3)) return k;
    }
  }
  return Math.min(sc.n - 1, maxSteps(sc) - 1);
}

function renderTabs() {
  $('#tabs').innerHTML = SCENARIOS.map((s, i) =>
    `<button class="btn ${i === scIdx ? 'on' : ''}" data-sc="${i}">${LABELS[s.id] || s.title}</button>`
  ).join('');
  document.querySelectorAll('[data-sc]').forEach(b => b.onclick = () => {
    stop(); scIdx = +b.dataset.sc; tick = initialTick(SCENARIOS[scIdx]); setupScenario();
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
        <div class="lane-top">
          <h2>${ln.label}</h2>
          <div id="b-${li}"></div>
        </div>
        <p class="rule">${ln.rule}</p>
      </div>
      <div class="kpis" id="k-${li}"></div>
      <div class="grid-wrap">
        <div class="grid" id="g-${li}" style="grid-template-columns:repeat(${cols}, 1fr)"></div>
      </div>
      <div class="caption" id="c-${li}"></div>
    </section>
  `).join('');
  draw();
}

function draw() {
  const sc = SCENARIOS[scIdx];
  const ms = maxSteps(sc);
  const curStep0 = sc.lanes[0].trace.steps[Math.min(tick, sc.lanes[0].trace.steps.length - 1)];
  $('#range').value = tick;
  $('#clock').textContent = curStep0.here < sc.n ? `Arrived ${curStep0.here} of ${sc.n}` : `Finishing queue (${tick + 1}/${ms})`;

  sc.lanes.forEach((ln, li) => {
    const steps = ln.trace.steps;
    const idx = Math.min(tick, steps.length - 1);
    const st = steps[idx];
    const done = idx === steps.length - 1;

    const ovCount = (st.ov_c ? st.ov_c.length : 0) + (st.ov_h ? st.ov_h.length : 0);
    const isOvNow = !done && ovCount > 0;
    $(`#lane-${li}`).classList.toggle('lit', isOvNow);

    // Badge: only Quality dropped (on drift scenario) or Scene overview firing now
    let badge = '';
    if (isOvNow) {
      badge = `<span class="badge ov">${ovCount + 1} in same scene</span>`;
    } else if (sc.show_drift && st.drift && li === 1) {
      badge = `<span class="badge drift">Quality dropped</span>`;
    }
    $(`#b-${li}`).innerHTML = badge;

    // 2 headline numbers only
    const ovSub = st.ovs ? ` <small>+ ${st.ovs} scene ${st.ovs === 1 ? 'check' : 'checks'}</small>` : '';
    $(`#k-${li}`).innerHTML = `
      <div class="kpi"><div class="v num">${st.bc} <small>of ${sc.n_bad}</small></div><div class="k">Bad masks found</div></div>
      <div class="kpi"><div class="v num">${st.full}${ovSub}</div><div class="k">Images opened</div></div>
    `;

    // Grid cells
    const ovLit = new Set(isOvNow ? [st.rev, ...(st.ov_c || []), ...(st.ov_h || [])] : []);
    let cells = '';
    for (let i = 0; i < sc.n; i++) {
      if (i >= st.here) {
        cells += `<div class="cell empty"></div>`;
      } else {
        const code = st.st[i];
        const cls = ['cell', `s${code}`];
        if (ovLit.has(i)) cls.push('ov-lit');
        else if (st.rev === i && !done) cls.push('cur');
        if (sc.drift_start != null && i === sc.drift_start) cls.push('drift-mark');
        cells += `<div class="${cls.join(' ')}" title="${sc.cases[i]}"></div>`;
      }
    }
    $(`#g-${li}`).innerHTML = cells;

    // One plain line under the picture
    const leftText = done ? `Finished` : `${st.q} waiting`;
    const wrongText = st.acc ? `${st.ab} of ${st.acc} wrongly accepted` : `None accepted yet`;
    const rightText = isOvNow
      ? `<span class="ov-note">Checked ${ovCount} matching ${ovCount === 1 ? 'image' : 'images'} at once</span>`
      : `<span>${wrongText}</span>`;
    $(`#c-${li}`).innerHTML = `<span class="num">${leftText}</span>${rightText}`;
  });
}

function stop() {
  playing = false;
  clearTimeout(timer);
  $('#play').textContent = 'Play';
}

function scheduleNext() {
  if (!playing) return;
  const sc = SCENARIOS[scIdx];
  const ms = maxSteps(sc);
  if (tick >= ms - 1) { stop(); return; }
  // Pause slightly longer when a scene overview lights up so the viewer sees it clearly
  const ovNow = sc.lanes.some(ln => {
    const s = ln.trace.steps[Math.min(tick, ln.trace.steps.length - 1)];
    return (s.ov_c && s.ov_c.length > 0);
  });
  const base = Math.round(220 / SPEEDS[speedIdx]);
  const delay = ovNow ? Math.max(base * 3, 450) : base;
  timer = setTimeout(() => {
    tick += 1;
    draw();
    scheduleNext();
  }, delay);
}

function start() {
  const ms = maxSteps(SCENARIOS[scIdx]);
  if (tick >= ms - 1) tick = 0;
  playing = true;
  $('#play').textContent = 'Pause';
  clearTimeout(timer);
  scheduleNext();
}

$('#play').onclick = () => playing ? stop() : start();
$('#step').onclick = () => { stop(); tick = Math.min(tick + 1, maxSteps(SCENARIOS[scIdx]) - 1); draw(); };
$('#reset').onclick = () => { stop(); tick = 0; draw(); };
$('#speed').onclick = () => {
  speedIdx = (speedIdx + 1) % SPEEDS.length;
  $('#speed').textContent = `${SPEEDS[speedIdx]}x`;
};
$('#range').oninput = (e) => { stop(); tick = +e.target.value; draw(); };

tick = initialTick(SCENARIOS[0]);
setupScenario();
</script>
</body>
</html>
"""

out = HERE / "arena.html"
out.write_text(HTML.replace("__DATA__", json.dumps(DATA, separators=(",", ":"))))
print(f"Built {out} ({out.stat().st_size / 1024:.1f} KB)")
