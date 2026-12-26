// Every fight of a long video from its first blow to its last, as strips. Paste places.js first, then this.
//   job = strips(await chapters('SE7kje3z9c8'), 24, 4)     24 pictures of each fight, four fights on a sheet. Runs by itself, also behind another tab
//   done()                                                  how far it is
//   show(0)                                                 lays sheet 0 over the page: take a screenshot
window.sheets = []; window.made = 0;
window.strips = async (ch, n = 24, each = 4, from = 0, to = 999, cols = 12, W = 160) => {
  const v = document.querySelector('video'), H = 90, part = ch.slice(from, to), rows = Math.ceil(n / cols), h = rows * H + 14; v.muted = true; v.pause(); window.sheets = []; window.made = 0; window.stopped = '';
  for (let i = 0; i < part.length; i++) {
    if (i % each === 0) { const c = document.createElement('canvas'); c.width = W * cols; c.height = h * each; const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); g.font = 'bold 12px sans-serif'; window.sheets.push(c); }
    const g = window.sheets[window.sheets.length - 1].getContext('2d'), top = i % each * h, k = from + i, a = part[i][0], b = ch[k + 1] ? ch[k + 1][0] : v.duration;
    g.fillStyle = '#ff0'; g.fillText(`${part[i][1]}   ${Math.round(a)}-${Math.round(b)} s, a picture every ${((b - a) / n).toFixed(1)} s`, 4, top + 11);
    for (let j = 0; j < n; j++) {
      for (let s = 0; document.querySelector('.ad-showing') && s < 200; s++) { document.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button-modern')?.click(); await new Promise(r => setTimeout(r, 1000)); v.pause(); }
      v.currentTime = a + (j + 0.5) * (b - a) / n; await Promise.race([new Promise(r => v.addEventListener('seeked', r, { once: true })), new Promise(r => setTimeout(r, 6000))]); await new Promise(r => setTimeout(r, 120));
      g.drawImage(v, j % cols * W, top + 14 + Math.floor(j / cols) * H, W - 1, H - 1);
    }
    window.made++;
  }
  window.stopped = 'all of it';
};
window.done = () => `${window.made} fights, ${window.sheets.length} sheets, ${window.stopped || 'still going'}`;
window.show = i => { document.getElementById('sheet')?.remove(); const c = window.sheets[i]; c.id = 'sheet'; c.style.cssText = 'position:fixed;left:0;top:0;z-index:99999;width:100vw;height:auto;background:#000'; document.body.appendChild(c); return `${i + 1} of ${window.sheets.length}, ${c.width}x${c.height}`; };
'ready'
// The whole of a video, a picture every so many seconds, the name of a fight where it begins. 96 on a sheet: one looks at a fight from its first blow to its last.
//   job = film(ch, 1.5)      done()      show(0)
window.film = async (ch, every = 1.5, from = 0, to = 1e9, cols = 12, rows = 8, W = 160) => {
  const v = document.querySelector('video'), H = 90; v.muted = true; v.pause(); window.sheets = []; window.stopped = ''; window.at = from; let g = null, k = 0; to = Math.min(to, v.duration - 1);
  for (let t = from; t < to; t += every, k++) {
    if (k % (cols * rows) === 0) { const c = document.createElement('canvas'); c.width = W * cols; c.height = H * rows; g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); window.sheets.push(c); }
    for (let s = 0; document.querySelector('.ad-showing') && s < 200; s++) { document.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button-modern')?.click(); await new Promise(r => setTimeout(r, 1000)); v.pause(); }
    v.currentTime = t; await Promise.race([new Promise(r => v.addEventListener('seeked', r, { once: true })), new Promise(r => setTimeout(r, 6000))]); await new Promise(r => setTimeout(r, 90));
    const x = k % cols * W, y = Math.floor(k / cols) % rows * H; g.drawImage(v, x, y, W - 1, H - 1); const c = ch.find(c => c[0] >= t - every && c[0] < t);
    g.font = 'bold 13px sans-serif'; if (c) { g.fillStyle = '#000'; g.fillRect(x, y, W - 1, 17); g.fillStyle = '#ff0'; g.fillText(c[1].slice(0, 24), x + 2, y + 13); } else if (k % cols === 0) { g.fillStyle = '#ff0'; g.fillText(String(Math.round(t)), x + 3, y + 85); }
    window.at = t;
  }
  window.stopped = 'all of it';
};

// The one to use since 26 December: any parts of any video, small pictures, 144 to a page, adverts are played and not paused.
//   job = reel([[from, to, 'name'], ...], 2)      reeled()      page(0)
window.reel = async (parts, every = 2, cols = 12, rows = 12, W = 160) => {
  const v = document.querySelector('video'), H = 90, wait = ms => new Promise(r => setTimeout(r, ms)); v.muted = true; window.pages = []; window.reeledAt = 'begun'; let g = null, k = 0;
  while (document.querySelector('.ad-showing')) await wait(500);
  for (const [from, to, name] of parts)
    for (let t = from, first = true; t < Math.min(to, v.duration - 1); t += every, k++, first = false) {
      if (k % (cols * rows) === 0) { const c = document.createElement('canvas'); c.width = W * cols; c.height = H * rows; g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); window.pages.push(c); }
      for (;;) {
        while (document.querySelector('.ad-showing')) await wait(500);
        v.pause(); v.currentTime = t; await Promise.race([new Promise(r => v.addEventListener('seeked', r, { once: true })), wait(6000)]); await wait(90);
        if (!document.querySelector('.ad-showing')) break;
      }
      const x = k % cols * W, y = Math.floor(k / cols) % rows * H; g.drawImage(v, x, y, W - 1, H - 1); g.font = 'bold 13px sans-serif';
      if (first) { g.fillStyle = '#000'; g.fillRect(x, y, W - 1, 17); g.fillStyle = '#ff0'; g.fillText(name.slice(0, 24), x + 2, y + 13); } else if (k % cols === 0) { g.fillStyle = '#ff0'; g.fillText(String(Math.round(t)), x + 3, y + 85); }
      window.reeledAt = `${name} ${Math.round(t)}`;
    }
  window.reeledAt = 'all of it';
};
window.reeled = () => `${window.pages?.length} pages, ${window.reeledAt}, advert ${!!document.querySelector('.ad-showing')}`;
window.page = i => { document.getElementById('sheet')?.remove(); const c = window.pages[i]; c.id = 'sheet'; c.style.cssText = 'position:fixed;left:0;top:0;z-index:99999;width:100vw;height:auto;background:#000'; document.body.appendChild(c); return reeled(); };
