// The sample as a game: 640 x 360 dots, 60 steps a second. It knows nothing of the screen: every step gives back a list of what to draw.
// The numbers are those of the real game, 16 dots to a unit: he runs 13 units a second and jumps 7 high.
const FLOOR = 296, W = 640, H = 360, ROOM = 1280, HEARTH = 1040;
const GROUND = [[0, 470, FLOOR], [470, 640, FLOOR - 32], [640, 1280, FLOOR]], LEDGES = [[300, 396, 226], [700, 812, 218]], WALLS = [40, 1160];
const LAYERS = [['sky', 0], ['far', .15], ['mid', .32], ['near', .68], ['game', 1]];
function Game(book, seed = 7) {
  let s = seed; const rnd = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const floorAt = x => GROUND.find(g => x >= g[0] && x < g[1])?.[2] ?? FLOOR, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), DT = 1 / 60;
  const g = { t: 0, cam: 0, camX: 0, shake: 0, stop: 0, parts: [], ash: [], fire: 0, lit: 0, fade: 1, won: 0 };
  const hero = { x: 96, y: FLOOR, vx: 0, vy: 0, face: 1, on: true, coy: 0, buf: 0, move: 'idle', f: 0, ft: 0, dist: 0, hp: 5, safe: 0, hit: false, sbuf: 0, land: 0, dead: 0 };
  let foe; const spawn = x => foe = { x, y: FLOOR, face: -1, move: 'walk', f: 0, ft: 0, dist: 0, hp: 7, flash: 0, wait: .4, hit: false, push: 0, back: 0 }; spawn(860);
  for (let i = 0; i < 46; i++) g.ash.push([rnd() * W, rnd() * H, .3 + rnd() * .7, rnd() * 6.28]);
  const puff = (x, y, n, o) => { for (let i = 0; i < n; i++) g.parts.push({ x: x + (rnd() - .5) * (o.w || 4), y: y + (rnd() - .5) * (o.h || 4), vx: (o.vx || 0) + (rnd() - .5) * (o.s || 60), vy: (o.vy || 0) + (rnd() - .5) * (o.s || 60), g: o.g || 0, life: (o.life || .5) * (.5 + rnd()), t: 0, c: o.c, z: o.z || 1, home: o.home || 0 }); };
  const set = (e, m) => { e.move = m; e.f = 0; e.ft = 0; e.hit = false; };
  const play = (e, B) => { const fr = B[e.move]; e.ft += DT * 1000; while (e.ft >= fr[e.f][6]) { e.ft -= fr[e.f][6]; if (++e.f >= fr.length) { e.f = fr.length - 1; return true; } } return false; };
  const SPARK = ['#fff3c4', '#ffb03c', '#f0761e', '#c23c16'], ASH = ['#938981', '#6a6262', '#48424a'], DUST = ['#c2c3a2', '#98a08a', '#6f7b72'];
  g.step = k => {
    if (g.stop > 0) { g.stop -= DT; return; }
    g.t += DT; const h = hero, hot = h.hp <= 1;
    // he
    h.buf = k.jump ? .12 : h.buf - DT; h.sbuf = k.strike ? .15 : h.sbuf - DT; h.coy = h.on ? .09 : h.coy - DT; h.safe -= DT;
    const dir = h.dead || h.move === 'hurt' ? 0 : (k.right ? 1 : 0) - (k.left ? 1 : 0), busy = h.move === 'strike', want = dir * (busy && h.on ? 90 : 205), acc = (h.on ? (dir ? 1500 : 1900) : 1050) * DT;
    if (h.move !== 'hurt') h.vx += clamp(want - h.vx, -acc, acc); if (dir && !busy) h.face = dir;
    if (h.buf > 0 && h.coy > 0 && !h.dead) { h.vy = -442; h.on = false; h.coy = h.buf = 0; puff(h.x, h.y, 7, { c: DUST, s: 70, vy: -10, life: .35, g: 120, w: 14 }); if (!busy) set(h, 'jump'), h.f = 1; }
    if (h.vy < -170 && !k.hold && !h.on) h.vy = -170;
    h.vy = Math.min(h.vy + (h.vy < 0 ? 880 : 1120) * DT, 520); const y0 = h.y, x0 = h.x; h.x = clamp(h.x + h.vx * DT, WALLS[0], WALLS[1]); h.y += h.vy * DT;
    if (floorAt(h.x + Math.sign(h.vx) * 7) < y0 - 3) { h.x = x0; h.vx = 0; }
    const gy = Math.min(floorAt(h.x - 6), floorAt(h.x + 6)); let land = null; if (h.vy >= 0) { if (h.y >= gy) land = gy; for (const l of LEDGES) if (h.x > l[0] - 8 && h.x < l[1] + 8 && y0 <= l[2] + 1 && h.y >= l[2]) land = Math.min(land ?? 1e9, l[2]); }
    if (land !== null) { if (!h.on) { if (h.vy > 200) { h.land = .13; puff(h.x, land, 9, { c: DUST, s: 90, vy: -12, life: .4, g: 140, w: 18 }); } if (h.move === 'jump') set(h, 'idle'); } h.y = land; h.vy = 0; h.on = true; } else h.on = false;
    h.land -= DT;
    if (h.sbuf > 0 && !h.dead && h.move !== 'hurt' && (!busy || h.f >= 5)) { h.sbuf = 0; set(h, 'strike'); if (dir) h.face = dir; if (h.on) h.vx = h.face * 170; }
    if (h.move === 'strike') { if (play(h, book.hero)) set(h, 'idle'); }
    else if (h.move === 'hurt') { if (play(h, book.hero)) set(h, 'idle'); }
    else if (!h.on) { if (h.move !== 'jump') set(h, 'jump'); h.f = h.vy < -230 ? 1 : h.vy < -60 ? 2 : h.vy < 70 ? 3 : h.vy < 190 ? 4 : 5 + (Math.floor(g.t * 10) & 1); }
    else if (h.land > 0 && Math.abs(h.vx) < 60) { h.move = 'jump'; h.f = h.land > .06 ? 7 : 8; }
    else if (Math.abs(h.vx) > 24) { if (h.move !== 'run') set(h, 'run'); h.dist += Math.abs(h.vx) * DT; const f = Math.floor(h.dist / 97 * 8) % 8; if (f !== h.f && (f === 0 || f === 4)) puff(h.x - h.face * 4, h.y, 3, { c: DUST, s: 34, vy: -14, life: .3, g: 60 }); h.f = f; }
    else { if (h.move !== 'idle') set(h, 'idle'); if (play(h, book.hero)) h.f = 0; }
    if (rnd() < (hot ? .5 : .12)) puff(h.x - h.face * 2, h.y - 44, 1, { c: SPARK, s: 20, vy: -34, vx: -h.vx * .1, life: .6 });
    // his blade
    const cut = h.move === 'strike' && h.f >= 2 && h.f <= 3, e = foe;
    if (cut && !h.hit && e && e.move !== 'death' && (e.x - h.x) * h.face > -14 && (e.x - h.x) * h.face < 72 && Math.abs(e.y - h.y) < 60) { h.hit = true; const d = hot ? 2 : 1; e.hp -= d; e.flash = .07; e.push = h.face * 95; g.stop = hot ? .10 : .065; g.shake = hot ? 4 : 2.5; h.vx = -h.face * 70; const px = e.x - h.face * 12, py = e.y - 34; puff(px, py, hot ? 26 : 15, { c: SPARK, s: 300, vx: h.face * 120, vy: -30, g: 420, life: .38 }); puff(px, py, 9, { c: ['#7c1720', '#ad2a28', '#4a0c14'], s: 150, vx: h.face * 90, vy: -40, g: 520, life: .6, z: 2 }); if (e.hp <= 0) { set(e, 'death'); g.stop = .16; g.shake = 6; } else if (e.move !== 'strike') set(e, 'hurt'); }
    // the Mourner
    if (e) {
      const d = h.x - e.x, a = Math.abs(d); e.flash -= DT; e.wait -= DT; e.push *= .86; e.x = clamp(e.x + e.push * DT, 664, 1130);
      if (e.move === 'walk') { if (h.dead) { } else if (h.x < 600 || a > 420) { e.back = 1; } else e.back = 0;
        if (!e.back) { if (a > 6) e.face = Math.sign(d); if (a < 82 && e.wait <= 0 && Math.abs(h.y - e.y) < 90) set(e, 'strike'); }
        if (e.move === 'walk') { const go = e.back ? (Math.abs(e.x - 860) > 6 ? Math.sign(860 - e.x) : 0) : a > 62 ? e.face : 0; if (e.back && go) e.face = go; const v = go * 36; e.x = clamp(e.x + v * DT, 664, 1130); e.dist += Math.abs(v) * DT; e.f = Math.floor(e.dist / 40 * 8) % 8; } }
      else if (e.move === 'strike') { const f0 = e.f; if (e.f < 4) { if (e.f < 3 && a > 6) e.face = Math.sign(d); } if (play(e, book.mourner)) { set(e, 'walk'); e.wait = .7; } if (e.f === 4 && f0 === 3) { e.push = e.face * 130; g.shake = Math.max(g.shake, 3); } if (e.f === 5 && f0 === 4) puff(e.x + e.face * 66, FLOOR, 16, { c: DUST, s: 130, vy: -50, g: 260, life: .5, w: 20 });
        if ((e.f === 4 || e.f === 5) && !e.hit && h.safe <= 0 && !h.dead && d * e.face > -8 && d * e.face < 78 && e.y - h.y < 66) { e.hit = true; h.hp--; h.safe = 1.1; set(h, 'hurt'); h.vx = e.face * 230; h.vy = -130; h.on = false; g.stop = .09; g.shake = 6; puff(h.x, h.y - 26, 18, { c: SPARK, s: 220, vx: e.face * 90, g: 300, life: .5 }); if (h.hp <= 0) h.dead = 1.6; } }
      else if (e.move === 'hurt') { if (play(e, book.mourner)) { set(e, 'walk'); e.wait = Math.min(e.wait, .15); } }
      else if (e.move === 'death') { if (e.f > 4 && rnd() < .8) puff(e.x + e.face * 14, FLOOR - 14, 2, { c: rnd() < .4 ? SPARK : ASH, w: 80, h: 22, s: 26, vy: -46, vx: -14, life: 1.1 }); if (play(e, book.mourner)) { for (let i = 0; i < 12; i++) puff(e.x + e.face * 14, FLOOR - 16, 1, { c: SPARK, w: 60, h: 20, s: 130, vy: -60, life: 3, z: 2, home: 1 }); foe = null; g.won = 0; } }
    } else { g.won += DT; if (g.won > 9 && h.x < 760) spawn(1000); }
    if (h.dead) { h.dead -= DT; if (h.dead < .6) g.fade = Math.min(1, g.fade + DT * 2.5); if (h.dead <= 0) { Object.assign(h, { x: 96, y: FLOOR, vx: 0, vy: 0, hp: 5, dead: 0, face: 1, safe: 1 }); set(h, 'idle'); spawn(860); g.camX = 0; } } else g.fade = Math.max(0, g.fade - DT * 1.6);
    // the hearth wakes when he comes near, and gives him back what he lost
    const by = Math.abs(h.x - HEARTH) < 64 && !foe; g.fire = clamp(g.fire + (by ? .9 : -.25) * DT, 0, 1); if (by && g.fire > .9 && h.hp < 5 && !h.dead) { h.hp = 5; puff(h.x, h.y - 26, 24, { c: SPARK, s: 120, vy: -60, life: .8 }); }
    if (rnd() < .05 + g.fire * .5) puff(HEARTH, FLOOR - 26 - g.fire * 22, 1, { c: SPARK, w: 30 * (.3 + g.fire), s: 22, vy: -50, life: 1.3 });
    for (const p of g.parts) { p.t += DT; if (p.home && p.t > .35) { const dx = h.x - p.x, dy = h.y - 26 - p.y, r = Math.hypot(dx, dy) + 1; p.vx += dx / r * 1500 * DT; p.vy += dy / r * 1500 * DT; p.vx *= .95; p.vy *= .95; if (r < 12) p.t = 9; } p.vy += p.g * DT; p.x += p.vx * DT; p.y += p.vy * DT; if (p.g && p.y > floorAt(p.x)) { p.y = floorAt(p.x); p.vx *= .6; p.vy *= -.25; } } g.parts = g.parts.filter(p => p.t < p.life);
    for (const a of g.ash) { a[3] += DT * 1.3; a[0] -= (9 + 12 * a[2] + Math.sin(a[3]) * 9) * DT; a[1] += (9 + 17 * a[2]) * DT; if (a[1] > H) { a[1] = -2; a[0] = rnd() * W; } if (a[0] < 0) a[0] += W; }
    g.lead = (g.lead || 0) + (h.face * 46 - (g.lead || 0)) * .03; g.camX += (clamp(h.x + g.lead - W / 2, 0, ROOM - W) - g.camX) * .09; g.shake = Math.max(0, g.shake - 22 * DT); g.cam = Math.round(clamp(g.camX + (g.shake > .5 ? (rnd() - .5) * 2 * g.shake : 0), 0, ROOM - W)); g.up = g.shake > .5 ? Math.round((rnd() - .5) * g.shake) : 0;
  };
  // what is on the screen, from the back to the front: ['l', layer, x] a sheet, ['g', light, x, y, a] added light, ['s', sheet, move, frame, x, y, flip, white] a figure, ['p', x, y, size, colour] a dot
  g.draw = () => {
    const o = [], c = g.cam, h = hero, hot = h.hp <= 1, b = Math.floor(g.t * 1000 / 85) % 8; for (const [n, k] of LAYERS) o.push(['l', n, Math.floor(c * k)]);
    const fl = Math.floor(g.t * 11) % 3; o.push(['g', g.fire > .35 ? 'warm' : 'half', HEARTH - c, FLOOR - 34, (.28 + .55 * g.fire) * (1 - .07 * fl)]); o.push(['g', hot ? 'half' : 'small', Math.round(h.x) - c, Math.round(h.y) - 34, hot ? .7 : .6]);
    o.push(['s', 'fx', g.fire > .7 ? 'big' : g.fire > .3 ? 'mid' : 'low', b, HEARTH - c, FLOOR - 17, 0, 0]);
    if (foe) o.push(['s', 'mourner', foe.move, foe.f, Math.round(foe.x) - c, foe.y, foe.face < 0 ? 1 : 0, foe.flash > 0 ? 1 : 0]);
    if (!(h.safe > 0 && h.move !== 'hurt' && Math.floor(g.t * 16) & 1) && !(h.dead && h.dead < 1.3)) o.push(['s', hot ? 'hot' : 'hero', h.move, h.f, Math.round(h.x) - c, Math.round(h.y), h.face < 0 ? 1 : 0, 0]);
    for (const p of g.parts) { const i = Math.min(p.c.length - 1, Math.floor(p.t / p.life * p.c.length)); o.push(['p', Math.round(p.x) - c, Math.round(p.y) - 1, p.z, p.c[i]]); }
    for (const a of g.ash) o.push(['p', Math.floor(a[0]), Math.floor(a[1]), a[2] > .8 ? 2 : 1, a[2] > .6 ? '#c2c3a2' : '#8a9384']);
    o.push(['l', 'front', Math.floor(c * 1.55)]); for (let i = 0; i < 5; i++) o.push(['s', 'fx', i < h.hp ? 'pip' : 'out', i < h.hp ? (b + i * 3) % 8 : 0, 52 + i * 14, 86, 0, 0]);
    if (g.fade > 0) o.push(['f', Math.ceil(g.fade * 6) / 6]); return o;
  };
  g.hero = hero; Object.defineProperty(g, 'foe', { get: () => foe }); return g;
}
// plays by itself, for the film and for whoever only looks
function Pilot(g, brave = 0) { let phase = 0; return () => {      // brave: takes the first blow, to show what near death does
  const h = g.hero, e = g.foe, k = { left: 0, right: 0, jump: 0, hold: 1, strike: 0 };
  if (g.t < 1.0) return k;
  if (h.x < 660) { k.right = 1; if (h.on && ((h.x > 246 && h.x < 270) || (h.x > 425 && h.x < 450) )) k.jump = 1; return k; }
  if (e && e.move !== 'death') { const d = e.x - h.x, a = Math.abs(d), s = Math.sign(d);
    if (brave && h.hp > 1) { if (a > 70) k[s > 0 ? 'right' : 'left'] = 1; return k; }
    if (e.move === 'strike' && e.f < 6) { if (a < 112) k[s > 0 ? 'left' : 'right'] = 1; }                     // sees the hook go up and steps out of its way
    else if (a > 62) k[s > 0 ? 'right' : 'left'] = 1; else if (h.move !== 'strike' || h.f >= 5) { if (h.face !== s) k[s > 0 ? 'right' : 'left'] = 1; k.strike = 1; } return k; }
  if (e) return k; if (Math.abs(h.x - (HEARTH - 52)) > 6 && phase < 1) k[h.x < HEARTH - 52 ? 'right' : 'left'] = 1; else phase = 1; return k; }; }
if (typeof module !== 'undefined') module.exports = { Game, Pilot };
