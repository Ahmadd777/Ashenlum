// One picture from every chapter of a long video ("all bosses"), on one sheet, with names. Paste it into the page once.
//   ch = await chapters('SE7kje3z9c8')      the chapters written in its description, in seconds
//   await look(middle(ch).slice(0, 24))     a picture from 45 % into each
//   await look(row(120, 3, 12))             twelve pictures, one every three seconds: one fight as a strip
// The video is not played, only looked at. Take a screenshot to read the sheet.
window.chapters = async id => { const t = await (await fetch('/watch?v=' + id)).text(), m = t.match(/"shortDescription":"((?:[^"\\]|\\.)*)"/), d = JSON.parse('"' + m[1] + '"'); return d.split('\n').map(l => { const k = l.match(/(?:(\d+):)?(\d{1,2}):(\d{2})/); return k ? [(+k[1] || 0) * 3600 + +k[2] * 60 + +k[3], l.replace(k[0], '').replace(/[\[\]\r]/g, '').trim().slice(0, 34)] : null; }).filter(Boolean); };
window.middle = (ch, at = 0.45) => ch.map((c, i) => [c[0] + at * ((ch[i + 1] ? ch[i + 1][0] : document.querySelector('video').duration) - c[0]), c[1]]);
window.row = (from, every, n) => Array.from({ length: n }, (_, i) => [from + i * every, '']);
window.look = async (list, cols = 6, W = 320) => {
  const v = document.querySelector('video'); let s = 0;
  while (document.querySelector('.ad-showing') && s++ < 36) await new Promise(r => setTimeout(r, 1000));
  if (document.querySelector('.ad-showing')) return 'an advert is playing, call again';
  v.muted = true; v.pause(); document.getElementById('sheet')?.remove();
  const H = Math.round(W * 9 / 16), c = document.createElement('canvas'), g = c.getContext('2d'); c.width = W * cols; c.height = Math.ceil(list.length / cols) * (H + 16); g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); g.font = '13px sans-serif';
  for (let i = 0; i < list.length; i++) { const [t, n] = list[i]; v.currentTime = t; await Promise.race([new Promise(r => v.addEventListener('seeked', r, { once: true })), new Promise(r => setTimeout(r, 6000))]); await new Promise(r => setTimeout(r, 250)); const x = i % cols * W, y = Math.floor(i / cols) * (H + 16); g.drawImage(v, x, y, W, H); g.fillStyle = '#fff'; g.fillText(Math.round(t) + ' ' + n, x + 4, y + H + 12); }
  c.id = 'sheet'; c.style.cssText = 'position:fixed;left:0;top:0;z-index:99999;width:100vw;height:auto;background:#000'; document.body.appendChild(c); return c.width + 'x' + c.height;
};
