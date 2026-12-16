// Paste into the page of one image, after `window.TRUTH = {...}` from walk.py. It clicks like a person who knows the truth, and follows the blue button until there is none.
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), id = decodeURIComponent(location.hash.split('/')[2]), $1 = (s) => document.querySelector(s), log = [];
  for (let n = 0; n < 60 && location.hash.includes(encodeURIComponent(id)); n++) {
    await wait(350);
    if (!location.hash.includes(encodeURIComponent(id))) break;  // accepted, and the next image is there
    if ($1('.answers')) {
      const says = window.TRUTH[`${id}|${$1('.outline.lit').getAttribute('d')}`], hit = () => $1(`[data-say="${says}"]`);
      if (!hit()) { $1('[data-say="more"]').click(); await wait(60); }
      log.push(says); hit().click(); continue;
    }
    const blue = $1('.foot .main');
    log.push(`${$1('.panel h2').textContent} | ${$1('.panel .part p').textContent} | blue: ${blue ? blue.textContent : 'none'}`);
    await wait(600); // without a blue button the page leaves it to them. This person then accepts what is on screen
    if (blue) blue.click(); else { log.push('accepted without a blue button'); ($1('[data-do="corrected"]') || $1('[data-do="accept"]'))?.click(); break; }
  }
  return log;
})()
