// The way from one region into the next: not a gate stood in front of a wall, but the end of the
// room itself. The passage runs on into light, and the next region is seen against it. Everything is
// drawn with the outside on the left and white, because the game mirrors and tints it.
//   node Tools/art/door.js   then render.ps1 for each line it prints
const fs = require('fs'), K = require('./kit.js');
const U = 50; // pixels to a unit. x = 0 is 24 units outside the room, x = EDGE is where the room ends.
const EDGE = 24 * U, W = 38 * U;
const r = K.rng(23), out = [];
const save = (name, w, h, body) => { fs.writeFileSync(`Temp/art/${name}.html`, `<!doctype html><style>html,body{margin:0;background:transparent;overflow:hidden}</style><svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">${body}</svg>`); console.log(name, w, h); };
const fill = (d, c = '#fff', o = 1) => `<path d="${d}" fill="${c}" opacity="${o}"/>`;
const fade = (id, stops, dir = 'x1="0" y1="0" x2="1" y2="0"') => `<linearGradient id="${id}" ${dir}>${stops.map(([o, a, c = '#fff']) => `<stop offset="${o}" stop-color="${c}" stop-opacity="${a}"/>`).join('')}</linearGradient>`;

// Light: solid outside, dying away over fourteen units of room, with a few slanting beams.
const at = u => (24 + u) / 38;
let beams = '';
for (const [y, h, len, a] of [[0, 150, 11, .16], [190, 70, 13, .12], [330, 190, 9, .14], [560, 60, 12, .1]]) beams += `<path d="M${EDGE - 100} ${y - 60}L${EDGE + len * U} ${y + 260}L${EDGE + len * U} ${y + 260 + h * 1.5}L${EDGE - 100} ${y + h - 60}Z" fill="url(#b)" opacity="${a * 2}"/>`;
save('DoorLight', W, 800, `<defs>${fade('g', [[0, 1], [at(-1), 1], [at(1.5), .74], [at(4), .4], [at(7), .17], [at(10.5), .05], [1, 0]])}${fade('b', [[0, .9], [1, 0]])}</defs><rect width="${W}" height="800" fill="url(#g)"/>${beams}`);

// Glare: the same light once more in front of everything, so that he walks into it and is gone. It
// also covers whatever the room really ends with.
save('DoorGlare', W, 16, `<defs>${fade('g', [[0, 1], [at(-3), 1], [at(-1), .86], [at(.5), .5], [at(2), .2], [at(4), 0], [1, 0]])}</defs><rect width="${W}" height="16" fill="url(#g)"/>`);

// Shade: the rock above and below sinks into black before the picture ends.
save('DoorShade', W, 16, `<defs>${fade('s', [[0, 1, '#000'], [at(-.5), 1, '#000'], [at(2), .8, '#000'], [at(5), .35, '#000'], [at(9), 0, '#000'], [1, 0, '#000']])}</defs><rect width="${W}" height="16" fill="url(#s)"/>`);

// The lip: ragged rock in front of everything, heavy outside and thinning to nothing inside.
function lip(depth, reach) {
    const end = EDGE + reach * U, pts = [];
    // Broad lumps with a hanging stone here and there. Even teeth look like a saw.
    for (let x = 0; x < end; x += 16 + r() * 46) {
        const k = Math.min(1, (end - x) / (13 * U)), lump = .5 + .16 * Math.sin(x * .011 + 1) + .1 * Math.sin(x * .031), hang = r() < .22 ? .28 + r() * .2 : r() * .12;
        pts.push([x, depth * k * k * (lump + hang)]);
    }
    let d = `M0 0L0 ${pts[0][1].toFixed(1)}`;
    for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i]; d += `Q${(a[0] + (b[0] - a[0]) * .7).toFixed(1)} ${(b[1] > a[1] ? a[1] : b[1]).toFixed(1)} ${b[0].toFixed(1)} ${b[1].toFixed(1)}`; }
    return fill(`${d}L${end} 0Z`, '#000');
}
save('DoorLip', W, 200, lip(190, 9));
save('DoorSill', W, 60, lip(52, 4));

// What waits on the other side, one line of it for each region.
const H = 700, base = H, ways = {
    Start: () => { let s = ''; for (let i = 0; i < 9; i++) { const x = 30 + i * 118 + r() * 50, h = 170 + r() * 380, w = 34 + r() * 40; s += fill(`M${x - w} ${base}L${x - w * .55} ${base - h * .6}L${x - w * .7} ${base - h * .72}L${x - 6} ${base - h}L${x + w * .3} ${base - h * .7}L${x + w * .5} ${base - h * .35}L${x + w} ${base}Z`, '#fff', .5 + (i % 3) * .25); } return s + fill(`M0 ${base}V${base - 60}Q300 ${base - 120} 560 ${base - 50}T1100 ${base - 40}V${base}Z`); },
    Right: () => { let s = ''; for (let i = 0; i < 7; i++) { const x = 60 + i * 150 + r() * 40, h = 330 + r() * 240, w = 13 + r() * 9, o = .5 + (i % 3) * .25; s += `<path d="M${x} ${base}Q${x - 26 + r() * 50} ${base - h * .5} ${x + 10} ${base - h}" stroke="#fff" stroke-width="${w * 2}" fill="none" opacity="${o}"/>`; for (let j = 0; j < 7; j++) s += `<ellipse cx="${x + (r() - .5) * 190}" cy="${base - h + (r() - .5) * 120}" rx="${50 + r() * 40}" ry="${30 + r() * 24}" fill="#fff" opacity="${o}"/>`; } for (let x = 0; x < 1100; x += 17) s += fill(`M${x} ${base}Q${x + 4} ${base - 40} ${x + 14 * (r() - .5) * 3} ${base - 40 - r() * 70}Q${x + 12} ${base - 30} ${x + 14} ${base}Z`); return s; },
    Mire: () => { let s = ''; for (let i = 0; i < 6; i++) { const x = 70 + i * 170 + r() * 40, h = 260 + r() * 230, o = .55 + (i % 2) * .4; s += `<path d="M${x} ${base}L${x} ${base - h}Q${x} ${base - h - 70} ${x + 60} ${base - h - 60}Q${x + 90} ${base - h - 50} ${x + 86} ${base - h - 10}" stroke="#fff" stroke-width="13" fill="none" opacity="${o}"/>` + fill(`M${x + 66} ${base - h - 12}L${x + 106} ${base - h - 12}L${x + 114} ${base - h + 46}L${x + 86} ${base - h + 62}L${x + 58} ${base - h + 46}Z`, '#fff', o); } for (let x = 0; x < 1100; x += 26) { const h = 90 + r() * 190; s += `<path d="M${x} ${base}Q${x + 8} ${base - h * .6} ${x + 16 * (r() - .5) * 3} ${base - h}" stroke="#fff" stroke-width="6" fill="none" opacity=".8"/>`; } return s + fill(`M0 ${base}V${base - 34}H1100V${base}Z`); },
    CinderWorks: () => { let s = ''; for (let i = 0; i < 6; i++) { const x = 40 + i * 175 + r() * 40, h = 260 + r() * 320, w = 34 + r() * 26, o = .5 + (i % 3) * .25; s += fill(`M${x - w} ${base}L${x - w * .7} ${base - h}L${x - w * .9} ${base - h}V${base - h - 22}H${x + w * .9}V${base - h}L${x + w * .7} ${base - h}L${x + w} ${base}Z`, '#fff', o) + `<circle cx="${x + 88}" cy="${base - 80}" r="${50 + r() * 26}" fill="none" stroke="#fff" stroke-width="16" stroke-dasharray="20 9" opacity="${o}"/>`; } return s + fill(`M0 ${base}V${base - 70}H260V${base - 110}H420V${base - 60}H760V${base - 96}H900V${base - 50}H1100V${base}Z`); },
    Spires: () => { let s = ''; for (let i = 0; i < 7; i++) { const x = 40 + i * 155 + r() * 40, h = 300 + r() * 330, w = 26 + r() * 26, o = .5 + (i % 3) * .25; s += fill(`M${x - w} ${base}L${x - w * .8} ${base - h}L${x - w * .3} ${base - h + 34}L${x} ${base - h - 46}L${x + w * .4} ${base - h + 20}L${x + w * .8} ${base - h - 10}L${x + w} ${base}Z`, '#fff', o) + (i % 2 ? fill(`M${x + w} ${base - h * .6}H${x + 150}L${x + 140} ${base - h * .6 + 22}H${x + w}Z`, '#fff', o) : ''); } return s; },
    DimArchive: () => { let s = ''; for (let i = 0; i < 6; i++) { const x = 20 + i * 180, h = 420 + (i % 3) * 90, w = 126, o = .45 + (i % 3) * .2; s += fill(`M${x} ${base}V${base - h}H${x + w}V${base}H${x + w - 10}V${base - h + 14}H${x + 10}V${base}Z`, '#fff', o); for (let y = base - h + 80; y < base; y += 78) { s += fill(`M${x} ${y}H${x + w}v8H${x}Z`, '#fff', o); for (let b = x + 14; b < x + w - 18; b += 13) if (r() > .24) { const k = 34 + r() * 26; s += fill(`M${b} ${y}v${-k}h10v${k}Z`, '#fff', o * (.6 + r() * .4)); } } } return s; },
    MirrorLake: () => { let s = ''; const half = base - 210; for (let i = 0; i < 7; i++) { const x = 40 + i * 160 + r() * 50, h = 170 + r() * 270, w = 24 + r() * 24, o = .55 + (i % 2) * .4, d = k => `M${x - w} ${half}L${x - w * .5} ${half - h * .7 * k}L${x} ${half - h * k}L${x + w * .6} ${half - h * .6 * k}L${x + w} ${half}Z`; s += fill(d(1), '#fff', o) + fill(d(-.6), '#fff', o * .35); } for (let i = 0; i < 16; i++) { const x = r() * 1000, y = half + r() * 200; s += fill(`M${x} ${y}h${70 + r() * 150}v4h-${60 + r() * 60}Z`, '#fff', .8); } return s + fill(`M0 ${half - 3}H1100v7H0Z`); },
    Finish: () => { let s = ''; for (let i = 0; i < 6; i++) { const x = 50 + i * 170, o = .5 + (i % 2) * .4, h = 560 + (i % 2) * 90, w = 34; s += fill(`M${x - w} ${base}V${base - 30}H${x - w * .7}V${base - h}H${x - w * 1.1}V${base - h - 34}H${x + w * 1.1}V${base - h}H${x + w * .7}V${base - 30}H${x + w}V${base}Z`, '#fff', o); } for (let i = 0; i < 4; i++) s += fill(`M0 ${base - i * 22}H${1000 - i * 170}V${base - i * 22 - 24}H0Z`); return s; },
};
for (const [name, draw] of Object.entries(ways)) save('DoorFar' + name, 1100, H, `<defs>${fade('m', [[0, 0], [.12, 1], [.62, 1], [.8, .55], [1, 0]])}<mask id="k"><rect width="1100" height="${H}" fill="url(#m)"/></mask></defs><g mask="url(#k)">${draw()}</g>`);

// A hooded bird of the same stone as the place, watching the way. Worn, sunk and overgrown.
{
    const S = { ink: '#0a0a0e', a: '#6e7078', b: '#8c8f99', c: '#54565e', d: '#3e4047', e: '#b4b7c2' }, g = (d, c, w = 7) => K.path(d, c, w, S.ink);
    let s = g('M70 900L92 800L408 800L432 900Z', S.c) + g('M104 800L122 742L380 742L396 800Z', S.b) + K.path('M128 754L374 754', 'none', 6, S.e);
    s += g('M130 742C96 590 112 380 176 268C206 214 292 206 326 262C392 380 408 600 372 742Z', S.a);
    s += K.path('M150 700C130 560 142 400 192 296', 'none', 7, S.e);
    for (let row = 0; row < 5; row++) for (let i = 0; i < 5; i++) { const x = 166 + i * 42 + (row % 2) * 20, y = 372 + row * 70; if (x < 366 - Math.abs(row - 3) * 4) s += g(`M${x - 23} ${y}Q${x - 22} ${y + 62} ${x} ${y + 88}Q${x + 22} ${y + 62} ${x + 23} ${y}Z`, (row + i) % 3 ? S.c : S.a, 6); }
    s += g('M158 330C136 210 184 128 262 122C338 118 372 180 366 250C360 316 330 346 300 352C240 362 186 356 158 330Z', S.b) + g('M344 178C396 186 440 214 462 256C424 252 384 262 354 258Z', S.a) + K.path('M174 268C174 200 208 154 262 144', 'none', 7, S.e);
    s += g('M214 128C220 84 252 62 288 58C274 82 280 100 298 122Z', S.c);
    s += K.path('M300 420l22 44l-18 34l30 58M182 560l-22 40l16 30M220 742l14 40', 'none', 7, S.ink);
    for (const [x, y, q] of [[60, 900, 42], [122, 902, 30], [404, 900, 48], [456, 902, 26], [350, 904, 24]]) s += g(`M${x - q} ${y}L${x - q * .8} ${y - q * .7}L${x - q * .1} ${y - q}L${x + q * .7} ${y - q * .6}L${x + q} ${y}Z`, x % 4 ? S.c : S.d, 6);
    save('DoorWatcher', 500, 900, s);
    save('DoorEye', 500, 900, `<defs><radialGradient id="e"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><circle cx="318" cy="216" r="60" fill="url(#e)"/><ellipse cx="318" cy="216" rx="13" ry="17" fill="#fff"/>`);
}
