// Paste into the page of one image, after `window.TRUTH = {...}` from walk.py. It clicks like a person who knows the truth, and follows the blue button until there is none.
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), id = decodeURIComponent(location.hash.split('/')[2]), $1 = (s) => document.querySelector(s), log = [], c = CASES[id];
  // Which of the two is this mask's? The page does not say it, so it is worked out here as mineIsA() in app.js does
  const isA = (f, m) => { let h = 2166136261; for (const ch of `${id}|${c.masks[m].source}|${f.z}|${f.box}`) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return (h >>> 15 & 1) === 1; };
  for (let n = 0; n < 60; n++) {
    await wait(600);
    if (!location.hash.includes(encodeURIComponent(id))) break;  // accepted, and the next image is there
    if ($1('.answers')) {
      const d = $1('.outline.lit').getAttribute('d'), m = c.masks.findIndex((x) => x.flags.some((f) => f.path === d)), f = c.masks[m].flags.find((x) => x.path === d), says = window.TRUTH[`${id}|${d}`];
      log.push(says);
      if ($1('[data-ab]')) {
        if (says === 'mask' || says === 'others') { $1(`[data-ab="${(says === 'mask') === isA(f, m) ? 'A' : 'B'}"]`).click(); continue; }
        if (says !== 'unsure') { $1('[data-say="name"]').click(); await wait(500); }
      } else if (!$1(`[data-say="${says}"]`)) { $1('[data-say="more"]').click(); await wait(500); }
      $1(`[data-say="${says}"]`).click(); continue;
    }
    const blue = $1('.foot .main');
    log.push(`${$1('.panel h2').textContent} | ${$1('.panel .part p').textContent} | blue: ${blue ? blue.textContent : 'none'}`);
    await wait(700);  // without a blue button the page leaves it to them, and what is open stays open for this person. They then accept what is on screen
    if (blue && blue.id !== 'reask') blue.click(); else { log.push('accepted without a blue button'); ($1('[data-do="corrected"]') || $1('[data-do="accept"]'))?.click(); break; }
  }
  return log;
})()
