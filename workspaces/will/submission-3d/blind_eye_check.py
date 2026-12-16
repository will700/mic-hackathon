# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow"]
# ///
"""Build a zero-bias blind human eye-check page for placenta WL006, WL007, WL011, WL019 (shared/test-queue/open/1-placenta-wl006-wl007-by-eye.md).

Why a fresh neutral render instead of claude-look/render.py:
  claude-look coloured pixels against the majority vote, which biases a viewer on WL006/WL007 where 8/10 masks are tiny.
  Here every candidate is shown ONLY as a neutral translucent cyan overlay + contour on the raw synchrotron CT slice, across 3 slices (z=128, 256, 384),
  with volumes shuffled (Case 1..4) and candidates shuffled (A..J). No volume names, filenames, sizes or judge scores are shown.

Usage:
  uv run workspaces/will/submission-3d/blind_eye_check.py build [SEED]
      -> data/_work/submission-3d/blind_placenta_check.html  (open in browser)
      -> data/_work/submission-3d/blind_key.json             (sealed key; do not open before answering)
  uv run workspaces/will/submission-3d/blind_eye_check.py score ANSWERS.json
      -> reveals which volumes were WL006/007/011/019, checks WL011/019 against real GT, and compares WL006/007 with Judge v6
"""
import base64, glob, io, json, os, sys
import numpy as np, scipy.ndimage as ndi, tifffile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../.."))
PLA = f"{REPO}/data/placenta/Hackathon"
OUT = f"{REPO}/data/_work/submission-3d"
VOLS = ["WL006", "WL007", "WL011", "WL019"]
SLICES = [128, 256, 384]
LETTERS = "ABCDEFGHIJ"


def b64_webp(arr, q=82):
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="WEBP", quality=q)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def overlay(g8, mask):
    rgb = np.stack([g8, g8, g8], -1).astype(np.float32)
    m = mask > 0
    rgb[m] = rgb[m] * 0.62 + np.array([30, 210, 255], np.float32) * 0.38
    edge = m & ~ndi.binary_erosion(m, border_value=True)
    rgb[edge] = np.array([255, 220, 40], np.float32)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def build(seed=42):
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(seed)
    vol_order = [VOLS[i] for i in rng.permutation(len(VOLS))]
    cases, key = [], {"seed": seed, "cases": {}}
    for ci, v in enumerate(vol_order, 1):
        cid = f"Case {ci}"
        img = tifffile.imread(f"{PLA}/image/{v}.tif")
        lo, hi = np.percentile(img[::4, ::4, ::4], [1, 99])
        g8_slices = [np.clip((img[z] - lo) / max(hi - lo, 1e-6) * 255, 0, 255).astype(np.uint8) for z in SLICES]
        mpaths = sorted(glob.glob(f"{PLA}/segmentations/{v}_pred_*.tif"))
        perm = rng.permutation(len(mpaths))
        slots, slot_map = [], {}
        for k, idx in enumerate(perm):
            letter = LETTERS[k]
            mp = mpaths[idx]
            m = tifffile.imread(mp) > 0
            slot_map[letter] = dict(file=os.path.basename(mp), share=round(float(m.mean()), 4))
            imgs = [b64_webp(overlay(g8_slices[si], m[z])[::2, ::2]) for si, z in enumerate(SLICES)]
            slots.append(dict(letter=letter, slices=imgs))
        raw_imgs = [b64_webp(np.stack([g, g, g], -1)[::2, ::2]) for g in g8_slices]
        cases.append(dict(id=cid, slices=SLICES, raw=raw_imgs, slots=slots))
        key["cases"][cid] = dict(volume=v, slots=slot_map)
        print(f"rendered {cid}", flush=True)

    json.dump(key, open(f"{OUT}/blind_key.json", "w"), indent=2)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>Blind Placenta Eye Check</title>
<style>
body{{font-family:system-ui,sans-serif;background:#111;color:#eee;margin:20px;max-width:1400px}}
h1,h2{{margin:0 0 10px}} .note{{color:#aaa;margin-bottom:18px}}
.case{{border:1px solid #333;border-radius:10px;padding:16px;margin-bottom:24px;background:#181818}}
.bar{{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:10px 0 14px}}
button,select,input{{background:#252525;color:#eee;border:1px solid #444;border-radius:6px;padding:6px 10px;font-size:14px}}
button.active{{background:#0ea5e9;color:#000;font-weight:700}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}}
.card{{background:#222;border-radius:8px;padding:8px;text-align:center}}
.card img{{width:100%;border-radius:4px;cursor:zoom-in;display:block}}
.lbl{{font-weight:700;margin-bottom:4px}}
.pick{{display:flex;gap:12px;flex-wrap:wrap;margin-top:14px;padding-top:12px;border-top:1px solid #333;align-items:center}}
input.why{{flex:1;min-width:260px}}
#modal{{display:none;position:fixed;inset:0;background:rgba(0,0,0,.9);align-items:center;justify-content:center;z-index:99}}
#modal img{{max-width:92vw;max-height:92vh;image-rendering:pixelated}}
pre{{background:#0d0d0d;padding:12px;border-radius:8px;overflow:auto;max-height:240px}}
</style></head><body>
<h1>Blind Placenta Eye Check (4 cases, shuffled A–J)</h1>
<p class="note">Neutral cyan overlay = mask, yellow = outline. No volume names, file names, sizes or scores are shown. Switch slices (z = 128, 256, 384), click any tile to zoom, then pick the <b>best</b> mask, the <b>worst</b> mask, and a brief reason for each case.</p>
<div id="app"></div>
<div class="case"><h2>Export your blind answers</h2>
<div class="bar"><input id="who" placeholder="Your name (e.g. Will)"><button onclick="exportAns()">Show &amp; copy JSON</button></div>
<pre id="out"></pre></div>
<div id="modal" onclick="this.style.display='none'"><img id="mimg"></div>
<script>
const CASES = {json.dumps(cases)};
const state = {{}};
const app = document.getElementById('app');
CASES.forEach((c, ci) => {{
  state[c.id] = {{si: 1, best: '', worst: '', why: ''}};
  const div = document.createElement('div'); div.className = 'case';
  div.innerHTML = `<h2>${{c.id}}</h2><div class="bar">Slice: ` +
    c.slices.map((z, si) => `<button id="b_${{ci}}_${{si}}" class="${{si===1?'active':''}}" onclick="setSlice(${{ci}},${{si}})">z=${{z}}</button>`).join('') +
    `</div><div class="grid" id="g_${{ci}}"></div>` +
    `<div class="pick">Best: <select onchange="state['${{c.id}}'].best=this.value"><option value="">--</option>` +
    c.slots.map(s => `<option>${{s.letter}}</option>`).join('') +
    `</select> Worst: <select onchange="state['${{c.id}}'].worst=this.value"><option value="">--</option>` +
    c.slots.map(s => `<option>${{s.letter}}</option>`).join('') +
    `</select> Why: <input class="why" placeholder="Why best/worst? (e.g. covers textured tissue / misses most tissue / straight bites)" oninput="state['${{c.id}}'].why=this.value"></div>`;
  app.appendChild(div);
  renderGrid(ci);
}});
function setSlice(ci, si) {{
  const c = CASES[ci]; state[c.id].si = si;
  c.slices.forEach((_, j) => document.getElementById(`b_${{ci}}_${{j}}`).classList.toggle('active', j===si));
  renderGrid(ci);
}}
function renderGrid(ci) {{
  const c = CASES[ci], si = state[c.id].si, g = document.getElementById(`g_${{ci}}`);
  let html = `<div class="card"><div class="lbl">Raw scan (z=${{c.slices[si]}})</div><img src="${{c.raw[si]}}" onclick="zoom(this.src)"></div>`;
  c.slots.forEach(s => {{ html += `<div class="card"><div class="lbl">Mask ${{s.letter}}</div><img src="${{s.slices[si]}}" onclick="zoom(this.src)"></div>`; }});
  g.innerHTML = html;
}}
function zoom(src) {{ document.getElementById('mimg').src = src; document.getElementById('modal').style.display = 'flex'; }}
function exportAns() {{
  const payload = {{reviewer: document.getElementById('who').value || 'anonymous', seed: {seed}, answers: {{}}}};
  CASES.forEach(c => payload.answers[c.id] = {{best: state[c.id].best, worst: state[c.id].worst, why: state[c.id].why}});
  const txt = JSON.stringify(payload, null, 2);
  document.getElementById('out').textContent = txt;
  navigator.clipboard?.writeText(txt).catch(()=>{{}});
}}
</script></body></html>"""
    out_html = f"{OUT}/blind_placenta_check.html"
    open(out_html, "w").write(html)
    print(f"wrote {out_html} (seed={seed}); sealed key at {OUT}/blind_key.json")


def score(ans_path):
    ans = json.load(open(ans_path))
    key = json.load(open(f"{OUT}/blind_key.json"))
    print(f"Reviewer: {ans.get('reviewer')} (seed={key['seed']})\n")
    for cid, cinfo in key["cases"].items():
        v = cinfo["volume"]
        a = ans["answers"].get(cid, {})
        b_slot = cinfo["slots"].get(a.get("best", ""))
        w_slot = cinfo["slots"].get(a.get("worst", ""))
        line = f"{cid} = {v}: best={a.get('best')} ({b_slot['file'] if b_slot else '?'}, share={b_slot['share'] if b_slot else '?'}) | worst={a.get('worst')} ({w_slot['file'] if w_slot else '?'}, share={w_slot['share'] if w_slot else '?'}) | why: {a.get('why', '')}"
        gt_path = f"{PLA}/sample_groundtruth/{v}_gt.tif"
        if os.path.exists(gt_path) and b_slot:
            gt = tifffile.imread(gt_path) > 0
            dices = {}
            for s in cinfo["slots"].values():
                m = tifffile.imread(f"{PLA}/segmentations/{s['file']}") > 0
                dices[s["file"]] = 2 * (m & gt).sum() / (m.sum() + gt.sum())
            best_gt = max(dices.values())
            line += f"\n   [GT check] picked best Dice={dices[b_slot['file']]:.3f} (true best={best_gt:.3f}); picked worst Dice={dices[w_slot['file']]:.3f} (true worst={min(dices.values()):.3f})"
        v6_path = f"{OUT}/scores_v6/{v}.json"
        if os.path.exists(v6_path) and b_slot:
            r = json.load(open(v6_path))
            top_v6 = r["files"][int(np.argmax(r["judge"]))]
            line += f"\n   [Judge v6] top pick={top_v6}"
        print(line)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build(int(sys.argv[2]) if len(sys.argv) > 2 else 42)
    elif cmd == "score":
        score(sys.argv[2])
    else:
        raise SystemExit("usage: blind_eye_check.py build [SEED] | score ANSWERS.json")
