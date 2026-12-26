// Lays a walk through a region out as sheets of 25 large, brightened pictures, so the ordinary enemies can be counted room by room.
//   window.job = rooms([[from, every, how many, 'name'], ...]);   then   sheet(i)   and a screenshot. ready() says how far it is.
// Adverts have to run on to end: they are played, never paused.
window.adv = setInterval(() => {
  if (!document.querySelector('.ad-showing')) return;
  const v = document.querySelector('video'); v.muted = true; if (v.paused) v.play();
  document.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button-modern, .ytp-ad-skip-button')?.click();
}, 700);
window.rooms = async (ranges, light = 1.7) => {
  const v = document.querySelector('video'), W = 384, H = 216; v.muted = true; window.laid = []; window.laidAt = 'begun';
  for (const [from, every, n, name] of ranges)
    for (let i = 0; i < n; i++) {
      if (i % 25 == 0) { const c = document.createElement('canvas'); c.width = W * 5; c.height = H * 5; c.getContext('2d').fillRect(0, 0, c.width, c.height); window.laid.push(c); }
      while (document.querySelector('.ad-showing')) await new Promise(r => setTimeout(r, 500));
      v.pause(); v.currentTime = from + i * every;
      await Promise.race([new Promise(r => v.addEventListener('seeked', r, { once: true })), new Promise(r => setTimeout(r, 6000))]); await new Promise(r => setTimeout(r, 150));
      if (document.querySelector('.ad-showing')) { i--; continue; }
      const g = window.laid.at(-1).getContext('2d'), x = i % 5 * W, y = Math.floor(i % 25 / 5) * H;
      g.filter = `brightness(${light})`; g.drawImage(v, x, y, W - 2, H - 2); g.filter = 'none';
      g.fillStyle = '#ff0'; g.font = 'bold 18px sans-serif'; g.fillText(name + ' ' + Math.round(from + i * every), x + 5, y + H - 8);
      window.laidAt = `${name} ${i + 1}/${n}`;
    }
  window.laidAt = 'all of it';
};
window.ready = () => `${window.laid?.length} sheets, ${window.laidAt}, advert ${!!document.querySelector('.ad-showing')}`;
window.sheet = i => { document.getElementById('sheet')?.remove(); const c = window.laid[i]; c.id = 'sheet'; c.style.cssText = 'position:fixed;left:0;top:0;z-index:99999;width:100vw;height:auto;background:#000'; document.body.appendChild(c); return ready(); };
