// Walks one person through the test of PLAN.md, on the app's own screens. It only says which image is next, takes the answer before the app saves it, and measures the
// time. What is right is not in here, nor anywhere on this page.
{
  const css = document.createElement('style'); document.head.append(css);
  // Only the question is left: no way out to other images, no result, and nothing to draw
  css.textContent = `.top > *, .notice, .foot, .spots, .panel h3, #own, .series #not-now { display: none !important; }
    .top::before { content: attr(data-q); font-weight: 500; color: var(--ink); }
    body.quiet #app { visibility: hidden; }
    #people { position: fixed; inset: 0; overflow: auto; background: var(--page); display: grid; place-items: center; z-index: 50; }
    #people[hidden] { display: none; }
    #people > div { max-width: 560px; padding: 32px; display: grid; gap: 16px; }
    #people ol { margin: 0; padding-left: 1.3em; display: grid; gap: 8px; } #people code { display: block; padding: 12px; background: var(--fill); border-radius: 6px; overflow-wrap: anywhere; user-select: all; }
    #people label { white-space: nowrap; display: flex; gap: 8px; align-items: center; }`;
  const cover = document.createElement('div'); cover.id = 'people'; document.body.append(cover); document.body.classList.add('quiet');
  const post = (x) => fetch('/people', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(x) }).then((r) => r.json());
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), until = async (f) => { for (let i = 0; i < 1500; i++) { const x = f(); if (x) return x; await wait(20); } throw new Error('The next image does not open. Load this page again.'); };
  const seen = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  let now = null, since = 0, away = 0, left = 0, big = 0, plain = 0, busy = true;
  const gone = () => { if (!left) left = performance.now(); }, back = () => { if (left) { away += performance.now() - left; left = 0; } };
  addEventListener('blur', gone); addEventListener('focus', back); document.addEventListener('visibilitychange', () => (document.hidden ? gone() : back()));
  addEventListener('click', (e) => { if (e.target.closest?.('.enlarge')) big++; }, true);
  addEventListener('keydown', (e) => {  // keys of the app that lead out of the question, or draw
    const k = e.key.toUpperCase(); if (k === 'P' && !e.repeat) plain++;
    if (!cover.hidden || busy ? !cover.contains(e.target) : ['D', 'C', 'Y', 'I', 'M', 'N'].includes(k)) { e.stopImmediatePropagation(); if (busy) e.preventDefault(); }
  }, true);
  const headline = () => { const t = document.querySelector('.top'); if (t && now) t.dataset.q = now.practice ? 'Practice' : `${now.n} of ${now.of}`; };
  new MutationObserver(headline).observe(document.querySelector('#app'), { childList: true });

  const say = (html, go) => new Promise((done) => { cover.innerHTML = `<div>${html}</div>`; cover.hidden = false; const b = cover.querySelector('button'); if (b) b.onclick = async () => { if (await go?.() !== false) done(); }; });
  async function take(what) {  // an answer. The app does not get it, so nothing on the screen changes
    if (busy) return; busy = true; back();
    now = await post({ q: now.q, what: { ...what, seconds: +((performance.now() - since - away) / 1000).toFixed(2), away: +(away / 1000).toFixed(1), window: [innerWidth, innerHeight] } });
    next();
  }
  const save = tell;
  tell = async (lines) => {
    if (lines.some((l) => l.people)) return save(lines.map(({ people, ...l }) => l));
    if (lines[0].kind === 'answer') take({ says: lines[0].says });
    else if (lines[0].like) take({ unticked: lines.filter((l) => !l.outcome).map((l) => l.case), shown: lines.map((l) => l.case), enlarged: big, plain });
    return false;
  };
  async function open() {
    document.body.classList.add('quiet'); await post({ part: now.at }); await poll(); await until(() => CASES[now.q]);
    if (now.at === 'ab') {
      const c = CASES[now.q]; await Promise.all([maskData(c), Object.assign(new Image(), { src: picture(c, 'webp') }).decode()]);
      location.hash = '#/'; await wait(60); location.hash = `#/case/${now.q}/check`;
      await until(() => document.querySelector('[data-ab]') && !document.querySelector('.frame.waiting'));
    } else {
      const c = CASES[now.q]; if (said(c).outcome !== 'accept') await tell([{ ...decisionLine(c, { outcome: 'accept', mask: 0 }), people: true }]);
      await until(() => { if (RUN.series?.case === now.q && RUN.series.like.length === now.others.length) return true; if (!(open.n = (open.n || 0) + 1) % 10) poll(); });
      location.hash = '#/'; await wait(60); location.hash = `#/series/${now.q}`; await until(() => document.querySelector('#take') && !document.querySelector('#take').disabled);
    }
    note = null; headline(); document.body.classList.remove('quiet'); cover.hidden = true; await seen();
    press.shown = since = performance.now(); away = big = plain = 0; left = document.hasFocus() ? 0 : since; busy = false;
  }
  async function next() {
    try {
      if (now.at === null) {
        await say(`<h1>Can people see what the tool asks?</h1><ol><li>About 15 minutes, on a laptop, without help from anybody.</li><li>First you choose between two pictures. Then you look for bad masks.</li><li>Some are hard. Nobody sees a score before all four of us are done.</li></ol>
          <label>First name <input class="field" id="name" autocomplete="off"></label><label><input type="checkbox" id="knows"> I have looked at many of these images before</label><p id="wrong"></p><button class="btn main big">Start</button>`,
        async () => { const x = await post({ name: cover.querySelector('#name').value, knows: cover.querySelector('#knows').checked }); if (x.error) { cover.querySelector('#wrong').textContent = x.error; return false; } now = x; });
      }
      if (now.at === 'ab' && now.first) await say(`<h1>1. Which one fits the image better, A or B?</h1><ol><li>Both pictures show the same place. The colours say what a model saw there: lamella (the thin slab), platinum (a layer on its edge), crack, or vacuum (empty space). No colour is background.</li>
        <li>They differ only between the white corners. Choose the one that is right there.</li><li>Hold <b>P</b> to see the plain image. The first two are for practice.</li></ol><button class="btn main big">Go</button>`);
      if (now.at === 'series' && now.first) await say(`<h1>2. Which masks are wrong?</h1><ol><li>The first image is accepted. The others show the same scene, each with its own mask.</li><li>Untick every mask that looks wrong, also if the mistake is small. Some series have none.</li>
        <li>Click an image to see it large. Then press the blue button. The first series is for practice.</li></ol><button class="btn main big">Go</button>`);
      if (now.at === 'done') { const rel = `workspaces/yoel/people-test/results/${now.letter}.json`; document.body.classList.add('quiet');
        return say(`<h1>Done, thank you</h1><p>Push your answers:</p><code>git add ${rel}<br>git commit -m "people-test: ${now.letter}"<br>git pull --rebase origin main<br>git push origin HEAD:main</code><p>Or send this file to Yoel:</p><code>${now.file.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</code>`); }
      await open();
    } catch (e) { say(`<h1>Something went wrong</h1><p>${String(e.message || e).replace(/</g, '&lt;')}</p><button class="btn main big">Load again</button>`, () => location.reload()); }
  }
  until(() => sync.ready && RUN).then(async () => { now = await fetch('/people').then((r) => r.json()); next(); });
}
