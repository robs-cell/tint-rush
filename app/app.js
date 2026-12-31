// Version badge and updates. The game page itself does not know about any of this.
(() => {
  const HAVE = window.APP_VERSION, SW = 'serviceWorker' in navigator && location.protocol != 'file:';
  const label = v => `v${v.version} build ${v.build}`;
  let next = null, note = '', busy = false, reloading = false, noteT;

  const pill = document.createElement('button');
  pill.id = 'appver'; pill.type = 'button';
  const paint = () => {
    pill.classList.toggle('new', !!next && !busy);
    const small = note || (next ? 'Tap to update' : label(HAVE));
    pill.innerHTML = '<b></b><span></span>';
    pill.firstChild.textContent = next && !busy ? `Build ${next.build} is ready` : 'Tint Rush';
    pill.lastChild.textContent = small;
    pill.setAttribute('aria-label', `${pill.firstChild.textContent}. ${small}`);
  };
  const say = (t, ms) => { note = t; paint(); clearTimeout(noteT); if (ms) noteT = setTimeout(() => { note = ''; paint(); }, ms); };
  // The game redraws its menu from scratch, so put the badge back each time.
  const place = () => { const m = document.getElementById('menu'); if (m.firstElementChild && m.lastElementChild != pill) m.append(pill); };
  new MutationObserver(place).observe(document.getElementById('menu'), { childList: true });
  paint(); place();

  async function check(byHand) {
    if (busy) return;
    if (byHand) say('Checking...');
    try {
      const r = await fetch('version.json?t=' + Date.now(), { cache: 'no-store' });
      if (!r.ok) throw 0;
      const v = await r.json();
      next = v.build > HAVE.build ? v : null;
      if (byHand && !next) say('You have the newest', 2500); else say('');
    } catch (e) { byHand ? say('No internet', 2500) : paint(); }
  }
  const go = () => { if (!reloading) { reloading = true; location.reload(); } };
  // Last resort: drop the saved copy and load everything fresh. Stars and money are kept elsewhere and are not touched.
  async function fresh() {
    try { const r = await navigator.serviceWorker.getRegistration(); if (r) await r.unregister(); for (const k of await caches.keys()) if (k.startsWith('paint-counter-')) await caches.delete(k); } catch (e) {}
    go();
  }
  async function update() {
    if (busy) return;
    busy = true; say('Updating...');
    if (!SW) return go();
    setTimeout(fresh, 30000);
    try {
      const reg = await navigator.serviceWorker.getRegistration();
      if (!reg) return fresh();
      navigator.serviceWorker.addEventListener('controllerchange', go);
      const swap = w => { const f = () => { if (w.state == 'installed') w.postMessage('use-now'); if (w.state == 'activated') go(); if (w.state == 'redundant') fresh(); }; w.addEventListener('statechange', f); f(); };
      await reg.update();
      const w = reg.installing || reg.waiting;
      w ? swap(w) : fresh();
    } catch (e) { fresh(); }
  }
  pill.addEventListener('click', e => { e.stopPropagation(); next ? update() : check(true); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) check(); });
  setInterval(() => { if (!document.hidden) check(); }, 15 * 60000);
  if (SW) navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).catch(() => {});
  check();
})();
