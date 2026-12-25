// See and hear a video that is open in the browser pane. Nothing is downloaded: the page plays it, and
// this looks at the picture and the sound while it runs. Paste it into the page once, then:
//   await watch(1857, 6)          from second 1857, six seconds, a picture every half second
//   await watch(1857, 6, 0.1)     the same, a picture every tenth: for one attack or one jump
// One call of the browser tool ends after 45 seconds, so never ask for more than 38 at a time.
// It draws a sheet over the page: the pictures with their times, and under each row its sound, low notes at the
// bottom, loudness as a white line. Take a screenshot to read it. It returns the hits: moments the sound jumps.
window.watch = async (from, secs, every = 0.5, cols = 8, S = 70) => { // S: height of the sound strip, 40 for long sheets
  const v = document.querySelector('video');
  if (document.querySelector('.ad-showing')) return 'an advert is playing, wait';
  document.getElementById('sheet')?.remove();
  if (!window.__ear || window.__ear.v !== v || window.__ear.src !== v.currentSrc) {
    const ac = new AudioContext(); await ac.resume();
    const an = ac.createAnalyser(); an.fftSize = 2048; an.smoothingTimeConstant = 0;
    ac.createMediaStreamSource(v.captureStream()).connect(an);
    window.__ear = { ac, an, v, src: v.currentSrc };
  }
  const { ac, an } = window.__ear; await ac.resume();
  // Quiet for the person at the desk. The numbers are scaled back below.
  v.muted = false; v.volume = 0.02; v.playbackRate = 1; v.currentTime = from;
  await new Promise(r => v.addEventListener('seeked', r, { once: true })); await v.play();
  const W = 240, H = 135, rows = Math.ceil(secs / every / cols), sheet = document.createElement('canvas');
  sheet.width = W * cols; sheet.height = rows * (H + S); const g = sheet.getContext('2d'); g.fillRect(0, 0, sheet.width, sheet.height);
  const bins = new Uint8Array(an.frequencyBinCount), wave = new Float32Array(an.fftSize), sound = []; let n = 0;
  const X = t => { const k = (t - from) / every, r = Math.floor(k / cols); return [(k - r * cols) * W, r * (H + S)]; };
  for (const t0 = performance.now(); v.currentTime < from + secs && performance.now() - t0 < 40000;) {
    const t = v.currentTime; an.getByteFrequencyData(bins); an.getFloatTimeDomainData(wave);
    let s = 0; for (const x of wave) s += x * x; s = Math.sqrt(s / wave.length); sound.push([t, s]);
    const [x, y] = X(t);
    for (let i = 0; i < S; i++) { const b = bins[Math.floor(2 * Math.pow(380, i / S))]; if (b > 40) { g.fillStyle = `hsl(${260 - b},90%,${b / 5}%)`; g.fillRect(x, y + H + S - i, 7, 1); } }
    if (t >= from + n * every && n < rows * cols) { const [px, py] = X(from + n * every + 0.0001); g.drawImage(v, px, py, W, H); g.fillStyle = '#ff0'; g.font = '14px sans-serif'; g.fillText(t.toFixed(2), px + 4, py + 15); n++; }
    await new Promise(r => setTimeout(r, 16));
  }
  v.pause();
  const top = Math.max(...sound.map(s => s[1]), 1e-6), hits = [];
  g.fillStyle = '#fff'; for (const [t, s] of sound) { const [x, y] = X(t); g.fillRect(x, y + H + S - s / top * (S - 4), 3, 2); }
  for (let i = 4; i < sound.length; i++) { const before = (sound[i - 2][1] + sound[i - 3][1] + sound[i - 4][1]) / 3; if (sound[i][1] > before * 1.6 && sound[i][1] > top * 0.3 && (!hits.length || sound[i][0] - hits[hits.length - 1] > 0.12)) hits.push(+sound[i][0].toFixed(2)); }
  sheet.id = 'sheet'; sheet.style.cssText = 'position:fixed;left:0;top:0;width:100vw;z-index:99999'; document.body.appendChild(sheet);
  return { pictures: n, loudest: +top.toFixed(3), quietest: +Math.min(...sound.map(s => s[1])).toFixed(4), hits };
};
// A whole video in a minute, without sound: jumps to every `step`th second and takes a picture. For counting shots.
window.skim = async (from, step, count, cols = 10) => {
  const v = document.querySelector('video'); if (document.querySelector('.ad-showing')) return 'an advert is playing, wait';
  document.getElementById('sheet')?.remove(); v.muted = true; v.pause();
  const W = 192, H = 108, c = document.createElement('canvas'); c.width = W * cols; c.height = Math.ceil(count / cols) * H; const g = c.getContext('2d'), t0 = performance.now(); let n = 0;
  for (; n < count && performance.now() - t0 < 36000; n++) {
    v.currentTime = from + n * step; await new Promise(r => { const k = setTimeout(r, 1500); v.addEventListener('seeked', () => { clearTimeout(k); setTimeout(r, 40); }, { once: true }); });
    const x = n % cols * W, y = Math.floor(n / cols) * H; g.drawImage(v, x, y, W, H); g.fillStyle = '#ff0'; g.font = 'bold 15px sans-serif'; g.fillText(String(Math.round(from + n * step)), x + 4, y + 15);
  }
  c.id = 'sheet'; c.style.cssText = 'position:fixed;left:0;top:0;width:100vw;z-index:99999'; document.body.appendChild(c); return { n, last: from + (n - 1) * step, length: v.duration };
};
// What is said in it, without the times. Opens the transcript panel first.
window.said = async () => {
  document.querySelector('tp-yt-paper-button#expand')?.click(); await new Promise(r => setTimeout(r, 1500));
  [...document.querySelectorAll('button')].find(b => /show transcript/i.test(b.innerText || b.ariaLabel || ''))?.click(); await new Promise(r => setTimeout(r, 5000));
  return [...document.querySelectorAll('ytd-transcript-segment-renderer, transcript-segment-view-model')].map(s => s.innerText.replace(/\s+/g, ' ').trim().replace(/^[\d:]+ (\d+ (hour|minute|second)s?,? ?)+/, '')).join(' ');
};
// The same with the times, from one second to another: what a player says at the moment something happens to him.
window.saidAt = async (from = 0, to = 1e9) => {
  const all = () => [...document.querySelectorAll('ytd-transcript-segment-renderer, transcript-segment-view-model')];
  if (!all().length) {
    document.querySelector('tp-yt-paper-button#expand')?.click(); await new Promise(r => setTimeout(r, 1500));
    [...document.querySelectorAll('button')].find(b => /show transcript/i.test(b.innerText || b.ariaLabel || ''))?.click(); await new Promise(r => setTimeout(r, 6000));
  }
  const sec = t => t.split(':').reduce((a, n) => a * 60 + +n, 0);
  return all().map(e => e.innerText.replace(/\s+/g, ' ').trim().match(/^([\d:]+) (?:(?:\d+ (?:hour|minute|second)s?,? ?)+)?(.*)$/)).filter(m => m && sec(m[1]) >= from && sec(m[1]) <= to).map(m => sec(m[1]) + ' ' + m[2]).join('\n') || 'no transcript';
};
// How bright and how colourful the picture is at one second, cut into a grid: 0 black, 100 white. For comparing games with ours.
window.values = async (at, cols = 16, rows = 9) => {
  const v = document.querySelector('video'); if (document.querySelector('.ad-showing')) return 'an advert is playing, wait'; v.muted = true; v.pause(); v.currentTime = at;
  await new Promise(r => { const k = setTimeout(r, 2500); v.addEventListener('seeked', () => { clearTimeout(k); setTimeout(r, 80); }, { once: true }); });
  const c = document.createElement('canvas'); c.width = 320; c.height = 180; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(v, 0, 0, 320, 180);
  const d = g.getImageData(0, 0, 320, 180).data, L = [], grid = Array.from({ length: rows }, () => Array(cols).fill(0)); let colour = 0;
  for (let i = 0; i < d.length; i += 4) { const l = (0.3 * d[i] + 0.59 * d[i + 1] + 0.11 * d[i + 2]) / 2.55, n = i / 4, x = n % 320, y = Math.floor(n / 320); L.push(l); const hi = Math.max(d[i], d[i + 1], d[i + 2]); colour += hi ? (hi - Math.min(d[i], d[i + 1], d[i + 2])) / hi : 0; grid[Math.floor(y * rows / 180)][Math.floor(x * cols / 320)] += l / (320 * 180 / rows / cols); }
  const s = [...L].sort((a, b) => a - b), q = f => +s[Math.floor(f * (s.length - 1))].toFixed(0);
  return { at, darkest10: q(.1), middle: q(.5), bright10: q(.9), top1: q(.99), nearlyBlack: Math.round(100 * L.filter(l => l < 8).length / L.length) + '%', colour: Math.round(100 * colour / L.length) + '%', grid: grid.map(r => r.map(x => String(Math.round(x)).padStart(3)).join('')).join('\n') };
};
'ready'
