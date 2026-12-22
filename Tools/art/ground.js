// The ground of a region, for TerrainSkin: a rock face that tiles both ways, three edges that tile
// sideways (floor, wall, ceiling), and the shapes that fill the air behind a room.
//   node Tools/art/ground.js     then render each html it names with render.ps1
const K = require('./kit'); const { f, rng, lerp } = K; const fs = require('fs');
const G = ['#8fb7ff', '#ffd76b'].map(c => `<radialGradient id="g${c.slice(1)}"><stop offset="0" stop-color="${c}"/><stop offset=".35" stop-color="${c}" stop-opacity=".45"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`).join('');
const page = (file, w, h, inner) => { inner = `<defs>${G}</defs>` + inner; fs.mkdirSync('Temp/art', { recursive: true }); fs.writeFileSync(file, `<!doctype html><style>html,body{margin:0;overflow:hidden}</style><svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">${inner}</svg>`); console.log(file, w, h); };

// ROCK. Near white, because the mesh multiplies its own depth colour in.
function rock(N, seed) {
    const r = rng(seed); let s = `<rect width="${N}" height="${N}" fill="#c9c9cf"/>`;
    const stones = [];
    for (let tries = 0; tries < 5000 && stones.length < 120; tries++) {
        const R = lerp(34, 120, Math.pow(r(), 1.7)), x = r() * N, y = r() * N;
        const d = (a, b) => { const k = Math.abs(a - b); return Math.min(k, N - k); };
        if (stones.every(o => Math.hypot(d(o.x, x), d(o.y, y) * 1.25) > (o.R + R) * .86)) stones.push({ x, y, R });
    }
    const wrap = (x, y, R, draw) => { let o = ''; for (const dx of [-N, 0, N]) for (const dy of [-N, 0, N]) if (x + dx > -R * 1.6 && x + dx < N + R * 1.6 && y + dy > -R * 1.6 && y + dy < N + R * 1.6) o += K.group(draw, `translate(${dx} ${dy})`); return o; };
    for (const o of stones) {
        const n = 7 + Math.floor(r() * 3), a0 = r() * 6, pts = [];
        for (let i = 0; i < n; i++) { const a = a0 + i / n * Math.PI * 2, q = o.R * (.86 + r() * .3); pts.push([o.x + Math.cos(a) * q * 1.14, o.y + Math.sin(a) * q * .82]); }
        const v = 214 + Math.floor(r() * 30), c = `rgb(${v},${v},${v + 4})`;
        const top = pts.map(p => [lerp(p[0], o.x, .16), lerp(p[1], o.y, .2) - o.R * .1]);
        let d = K.path(K.poly(pts), c, 7, '#a9a9b2') + K.path(K.poly(top), '#f1f1f4', 0, 'none', 'opacity=".55"');
        if (o.R > 60) d += K.path(`M${f(o.x - o.R * .5)} ${f(o.y + o.R * .1)}L${f(o.x - o.R * .1)} ${f(o.y + o.R * .28)}L${f(o.x + o.R * .12)} ${f(o.y + o.R * .12)}L${f(o.x + o.R * .5)} ${f(o.y + o.R * .34)}`, 'none', 4, '#b4b4bd');
        s += wrap(o.x, o.y, o.R, d);
    }
    return s;
}
// EDGES. 1024 wide, 256 tall; the surface is at y = 96, the air above it. 64 pixels to a unit.
const L = 1024, SF = 96;
const wave = (seed, amp, n = 5) => { const r = rng(seed), k = Array.from({ length: n }, (_, i) => [1 + i * 2 + Math.floor(r() * 2), r() * 6.28, amp / (1 + i * .7)]); return x => k.reduce((t, [q, p, a]) => t + Math.sin(x / L * 6.2832 * q + p) * a, 0); };
const tiled = (x, m, d) => (x < m ? K.group(d, `translate(${L} 0)`) : x > L - m ? K.group(d, `translate(${-L} 0)`) : '') + d;
const ribbon = (up, down, fill) => { let a = '', b = ''; for (let x = -8; x <= L + 8; x += 8) { a += `L${x} ${f(up(x))}`; b = `L${x} ${f(down(x))}` + b; } return K.path('M' + a.slice(1) + b + 'Z', fill, 0, 'none'); };
function floor(seed) {
    const r = rng(seed), lo = wave(seed + 1, 9), mid = wave(seed + 2, 7); let s = '';
    // Moss hangs over the lip in tongues, long ones rare.
    for (let i = 0; i < 46; i++) { const x = r() * L, w = 14 + r() * 26, len = 26 + Math.pow(r(), 2.6) * 96; s += tiled(x, 60, K.path(`M${f(x - w)} ${SF + 22}Q${f(x - w * .7)} ${f(SF + 26 + len * .6)} ${f(x)} ${f(SF + 28 + len)}Q${f(x + w * .7)} ${f(SF + 26 + len * .55)} ${f(x + w)} ${SF + 22}Z`, i % 3 ? '#1d3a36' : '#16302f', 0, 'none')); }
    s += ribbon(x => SF + 2, x => SF + 40 + lo(x), '#1f423a');
    for (let i = 0; i < 40; i++) { const x = r() * L, w = 10 + r() * 20, len = 12 + r() * 34; s += tiled(x, 60, K.path(`M${f(x - w)} ${SF + 14}Q${f(x)} ${f(SF + 18 + len * 1.5)} ${f(x + w)} ${SF + 14}Z`, '#2f6149', 0, 'none')); }
    s += ribbon(x => SF, x => SF + 20 + mid(x) * .8, '#3b7552') + ribbon(x => SF - 1, x => SF + 7 + mid(x + 90) * .35, '#7fbf6e');
    // Blades in clumps, with bare ground between: an even fringe is what looks machine-made.
    for (let c = 0; c < 15; c++) { const cx = r() * L, n = 3 + Math.floor(r() * 8), sp = 10 + r() * 34; for (let i = 0; i < n; i++) { const x = cx + (r() - .5) * sp * 2, h = 9 + r() * 24 * (1 - Math.abs(x - cx) / sp * .6), t = (r() - .5) * 18; s += tiled(x, 60, K.path(`M${f(x - 3.4)} ${SF + 4}Q${f(x + t * .2)} ${f(SF - h * .6)} ${f(x + t)} ${f(SF - h)}Q${f(x + t * .5 + 3)} ${f(SF - h * .4)} ${f(x + 3.4)} ${SF + 4}Z`, r() > .55 ? '#8fcf78' : '#5fa062', 0, 'none')); } }
    return s;
}
function wall(seed) { // cold stone with a thin catch of light, and moss only here and there
    const r = rng(seed), a = wave(seed, 8), b = wave(seed + 3, 10); let s = ribbon(x => SF - 2 + a(x) * .3, x => SF + 34 + b(x), '#1b2b40') + ribbon(x => SF - 2 + a(x) * .3, x => SF + 13 + b(x) * .5, '#2c4560');
    for (let i = 0; i < 26; i++) { const x = r() * L, w = 14 + r() * 34, d = 12 + r() * 26; s += tiled(x, 70, K.path(`M${f(x - w)} ${f(SF + 2)}L${f(x - w * .6)} ${f(SF - 5 - r() * 5)}L${f(x + w * .5)} ${f(SF - 4 - r() * 6)}L${f(x + w)} ${f(SF + 3)}L${f(x + w * .5)} ${f(SF + d)}L${f(x - w * .5)} ${f(SF + d * .8)}Z`, i % 2 ? '#273d57' : '#223550', 0, 'none') + K.path(`M${f(x - w * .6)} ${f(SF - 5)}L${f(x + w * .5)} ${f(SF - 6)}`, 'none', 3.5, '#5f86a6')); }
    for (let i = 0; i < 7; i++) { const x = r() * L, w = 20 + r() * 50; s += tiled(x, 80, K.path(`M${f(x - w)} ${SF + 6}Q${f(x - w * .4)} ${SF - 12} ${f(x)} ${SF - 9}Q${f(x + w * .6)} ${SF - 12} ${f(x + w)} ${SF + 6}Q${f(x)} ${SF + 26} ${f(x - w)} ${SF + 6}Z`, '#2f5f4c', 0, 'none')); }
    return s;
}
function ceiling(seed) { // roots and drips, dark: a roof must never read as a floor
    const r = rng(seed), b = wave(seed + 3, 9); let s = ribbon(x => SF, x => SF + 26 + b(x), '#152339') + ribbon(x => SF - 1, x => SF + 7 + b(x) * .3, '#2a4358');
    for (let i = 0; i < 34; i++) { const x = r() * L, w = 7 + r() * 17, len = 10 + Math.pow(r(), 2) * 62; s += tiled(x, 60, K.path(`M${f(x - w)} ${SF + 6}Q${f(x - w * .3)} ${f(SF - len * .4)} ${f(x + (r() - .5) * 8)} ${f(SF - len)}Q${f(x + w * .4)} ${f(SF - len * .35)} ${f(x + w)} ${SF + 6}Z`, i % 3 ? '#1a2b42' : '#24423f', 0, 'none')); }
    return s;
}
// SHAPES FOR THE AIR. Pale grey; the builder tints them by distance. 64 pixels to a unit.
const items = []; const add = (name, w, h, inner, px = .5, py = 0) => items.push({ name, w, h, px, py, inner });
const C = '#e9ecf4', C2 = '#c6ccdb', C3 = '#a4acc2';
function spire(w, h, seed, n) { const r = rng(seed); let s = ''; const list = Array.from({ length: n }, (_, i) => ({ x: lerp(w * .14, w * .86, n < 2 ? .5 : i / (n - 1)) + (r() - .5) * w * .08, h: h * (.35 + r() * .62), b: w / n * (.55 + r() * .4) })).sort((a, b) => b.h - a.h); list.forEach((o, i) => { const t = (r() - .5) * o.b * .5, k = Array.from({ length: 4 }, (_, j) => o.b * (1 - (j + 1) * .22) * (.75 + r() * .3)); let l = `M${f(o.x - o.b)} ${h + 6}`, R = ''; k.forEach((q, j) => { const y = h - o.h * (j + 1) * .21; l += `L${f(o.x - q + t * j * .2)} ${f(y + 9)}L${f(o.x - q * .84 + t * j * .2)} ${f(y)}`; R = `L${f(o.x + q * .84 + t * j * .2)} ${f(y)}L${f(o.x + q + t * j * .2)} ${f(y + 9)}` + R; }); s += K.path(l + `L${f(o.x + t)} ${f(h - o.h)}` + R + `L${f(o.x + o.b)} ${h + 6}Z`, i % 2 ? C : C2, 0, 'none') + K.path(`M${f(o.x + t)} ${f(h - o.h)}L${f(o.x + o.b * .16)} ${f(h - o.h * .4)}L${f(o.x)} ${h}L${f(o.x + o.b)} ${h}L${f(o.x + o.b * .5)} ${f(h - o.h * .5)}Z`, C3, 0, 'none', 'opacity=".45"'); }); return s; }
add('spire_a', 360, 420, spire(360, 420, 5, 3)); add('spire_b', 520, 300, spire(520, 300, 9, 5)); add('spire_c', 240, 520, spire(240, 520, 14, 2));
function ribs(w, h) { // something enormous died here, long before the water came
    let s = ''; for (let i = 0; i < 6; i++) { const x = w * (.1 + i * .135), k = 1 - Math.abs(i - 2) * .13, sp = K.bezier([x, h * .3 + (1 - k) * 60], [x + 30, h * (.3 - .3 * k)], [x + 210 * k, h * (.32 - .3 * k)], [x + 150 * k, h + 10], 14); s += K.tube(sp, [30 * k, 11], i % 2 ? C : C2, 0); }
    return K.tube([[w * .02, h * .46], [w * .2, h * .3], [w * .5, h * .27], [w * .84, h * .42], [w * .99, h * .6]], [26, 34, 38, 30, 16], C3, 0) + s; }
add('ribs', 900, 460, ribs(900, 460));
function skull(w, h) { return K.path(`M${w * .04} ${h}C${w * .02} ${h * .5} ${w * .14} ${h * .08} ${w * .42} ${h * .06}C${w * .62} ${h * .05} ${w * .7} ${h * .26} ${w * .78} ${h * .44}C${w * .88} ${h * .6} ${w * .98} ${h * .74} ${w * .97} ${h * .97}C${w * .84} ${h * .82} ${w * .7} ${h * .78} ${w * .6} ${h * .8}L${w * .56} ${h}Z`, C, 0, 'none') + K.path(`M${w * .34} ${h * .46}A${w * .1} ${w * .1} 0 1 0 ${w * .54} ${h * .46}A${w * .1} ${w * .1} 0 1 0 ${w * .34} ${h * .46}Z`, '#39415c', 0, 'none') + K.path(`M${w * .7} ${h * .5}Q${w * .76} ${h * .5} ${w * .8} ${h * .6}Q${w * .74} ${h * .62} ${w * .7} ${h * .5}Z`, '#39415c', 0, 'none') + K.path(`M${w * .12} ${h * .4}Q${w * .2} ${h * .18} ${w * .4} ${h * .14}M${w * .2} ${h}L${w * .24} ${h * .8}M${w * .36} ${h}L${w * .38} ${h * .84}`, 'none', 9, C3); }
add('skull', 420, 300, skull(420, 300));
function roots(w, h, seed, n) { const r = rng(seed); let s = ''; for (let i = 0; i < n; i++) { const x = w * (.1 + .8 * i / (n - 1)), e = x + (r() - .5) * w * .5, L2 = h * (.45 + r() * .53), sp = K.bezier([x, -8], [x + (r() - .5) * 150, L2 * .35], [e + (r() - .5) * 170, L2 * .6], [e, L2], 14); s += K.tube(sp, [16 + r() * 34, 3], i % 3 ? C2 : C, 0); for (const j of [6, 9]) { const p = sp[j], q = (r() - .5) * 130; s += K.tube(K.bezier(p, [p[0] + q * .5, p[1] + 14], [p[0] + q, p[1] + 40], [p[0] + q * .9, p[1] + 60 + r() * 60], 8), [9, 2], C3, 0); } } return s; }
add('roots_a', 640, 460, roots(640, 460, 3, 7), .5, 1); add('roots_b', 420, 640, roots(420, 640, 8, 5), .5, 1);
function arch(w, h) { // a window of the drowned town, taller than anyone needed
    let s = K.path(`M0 ${h}L0 ${h * .36}Q${w * .04} ${h * .05} ${w * .5} 0Q${w * .96} ${h * .05} ${w} ${h * .36}L${w} ${h}L${w * .8} ${h}L${w * .8} ${h * .42}Q${w * .76} ${h * .2} ${w * .5} ${h * .15}Q${w * .24} ${h * .2} ${w * .2} ${h * .42}L${w * .2} ${h}Z`, C, 0, 'none');
    for (const y of [.42, .56, .7, .84]) s += K.path(`M0 ${h * y}L${w * .2} ${h * (y + .02)}M${w * .8} ${h * (y + .02)}L${w} ${h * (y - .01)}`, 'none', 6, C3);
    return s + K.path(`M${w * .5} ${h * .15}L${w * .5} ${h * .62}M${w * .2} ${h * .44}L${w * .8} ${h * .44}`, 'none', 13, C2) + K.path(`M${w * .43} 0L${w * .57} 0L${w * .54} ${h * .16}L${w * .46} ${h * .16}Z`, C2, 0, 'none'); }
add('arch', 380, 620, arch(380, 620));
add('shaft', 420, 900, `<defs><linearGradient id="sh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><filter id="bl"><feGaussianBlur stdDeviation="14"/></filter></defs><g filter="url(#bl)"><path d="M170 30L300 30L390 900L40 900Z" fill="url(#sh)" opacity=".5"/><path d="M200 30L236 30L250 900L110 900Z" fill="url(#sh)" opacity=".5"/><path d="M262 30L280 30L345 900L290 900Z" fill="url(#sh)" opacity=".6"/></g>`, .5, 1);
// Small things that stand on a floor, already in colour.
const st = (x, y, a, b, c) => K.path(`M${x - a} ${y}Q${x - a} ${y - b} ${x - a * .2} ${y - b}Q${x + a * .9} ${y - b * .9} ${x + a} ${y}Z`, c, 3, '#0a0f1c') + K.path(`M${x - a * .7} ${y - b * .55}Q${x - a * .5} ${y - b * .85} ${x + a * .1} ${y - b * .84}`, 'none', 3, '#6d8ba8');
add('stones_a', 170, 70, st(48, 72, 40, 46, '#2b3f58') + st(104, 72, 30, 28, '#24364e') + st(142, 72, 17, 16, '#2b3f58')); add('stones_b', 110, 84, st(52, 86, 44, 66, '#24364e') + st(92, 86, 16, 20, '#2b3f58'));
const sh = (x, y, h, w, c) => K.path(`M${x - w * .13} ${y}Q${x - w * .05} ${y - h * .5} ${x - w * .1} ${y - h}L${x + w * .1} ${y - h}Q${x + w * .16} ${y - h * .5} ${x + w * .16} ${y}Z`, '#b9c4d8', 3, '#0a0f1c') + K.path(`M${x - w * .5} ${y - h * .86}Q${x - w * .4} ${y - h * 1.36} ${x} ${y - h * 1.38}Q${x + w * .4} ${y - h * 1.36} ${x + w * .5} ${y - h * .86}Q${x} ${y - h * .74} ${x - w * .5} ${y - h * .86}Z`, c, 3, '#0a0f1c') + K.path(`M${x - w * .3} ${y - h * 1.1}Q${x - w * .2} ${y - h * 1.26} ${x} ${y - h * 1.28}`, 'none', 3.5, '#d9f56b');
add('shrooms', 130, 110, sh(46, 112, 56, 54, '#5f9a55') + sh(88, 112, 34, 38, '#4c8450') + sh(112, 112, 20, 24, '#5f9a55'));
const fr = (x, y, len, a, c) => { const e = [x + Math.cos(a) * len, y + Math.sin(a) * len], sp = K.bezier([x, y], [x + Math.cos(a) * len * .3, y - len * .7], [e[0] - Math.cos(a) * len * .1, e[1] - len * .35], e, 10); let s = K.path(K.smooth(sp), 'none', 3.5, c); for (let i = 2; i < 10; i++) { const k = 15 * (1 - i / 12); s += K.path(`M${f(sp[i][0])} ${f(sp[i][1])}l${f(-k * .5)} ${f(k)}M${f(sp[i][0])} ${f(sp[i][1])}l${f(k * .6)} ${f(-k * .8)}`, 'none', 4, c); } return s; };
add('fern', 190, 130, fr(95, 132, 84, -.5, '#2f6149') + fr(95, 132, 88, -2.65, '#2f6149') + fr(95, 132, 66, -1.1, '#4f8a5a') + fr(95, 132, 62, -2.05, '#4f8a5a'));
// Things the rock closed over. Drawn dim, well below the surface.
add('fossil_a', 260, 260, [0, 1, 2, 3].map(i => `<circle cx="130" cy="130" r="${108 - i * 27}" fill="none" stroke="${i % 2 ? C2 : C}" stroke-width="${15 - i * 2}" stroke-dasharray="${300 - i * 60} 26"/>`).join('') + Array.from({ length: 14 }, (_, i) => { const a = i / 14 * 6.28; return K.path(`M${f(130 + Math.cos(a) * 60)} ${f(130 + Math.sin(a) * 60)}L${f(130 + Math.cos(a) * 104)} ${f(130 + Math.sin(a) * 104)}`, 'none', 5, C3); }).join(''), .5, .5);
add('fossil_b', 460, 190, K.tube([[20, 100], [160, 78], [320, 90], [440, 120]], [10, 22, 18, 5], C, 0) + Array.from({ length: 9 }, (_, i) => { const x = 70 + i * 36, k = 74 - Math.abs(i - 3) * 9; return K.path(`M${x} 88q-16 ${-k * .7} -34 ${-k}M${x} 88q-10 ${k * .8} -30 ${k * 1.1}`, 'none', 9, C2); }).join(''), .5, .5);

// THINGS HE USES, the same in every region. INK outline like the creatures: the world has none, so an outline means "touch me".
const INK = '#080b16';
add('sporecap', 500, 150, K.path('M190 148Q206 104 186 74L314 74Q294 104 310 148Z', '#8f9fc4', 4, INK) + K.path('M206 146Q222 108 208 84', 'none', 6, '#c9d6f2')
    + K.path('M20 92Q250 128 480 92Q470 112 420 114Q250 132 80 114Q30 112 20 92Z', '#26305e', 4, INK) + Array.from({ length: 19 }, (_, i) => K.path(`M${64 + i * 20.6} ${100 + 9 * Math.sin((i + .5) / 19 * 3.14)}L${84 + i * 18.4} ${116 + 4 * Math.sin(i / 18 * 3.14)}`, 'none', 4, '#9fe8e0', 'opacity=".85"')).join('')
    + K.path('M14 92Q8 60 70 34Q150 6 250 6Q350 6 430 34Q492 60 486 92Q250 122 14 92Z', '#4557a8', 5, INK) + K.path('M34 74Q60 44 130 27Q210 11 300 15Q190 28 120 48Q66 64 34 74Z', '#8296e0', 0, 'none')
    + [[150, 62, 22, 12], [236, 38, 16, 8], [262, 80, 28, 13], [352, 50, 24, 13], [408, 76, 15, 8], [80, 78, 13, 7]].map(e => `<ellipse cx="${e[0]}" cy="${e[1]}" rx="${e[2]}" ry="${e[3]}" fill="#cfe3ff" opacity=".9"/>`).join(''), .5, .02);
add('hooklantern', 180, 210, K.glow(90, 118, 88, '#8fb7ff', .8) + K.path('M90 6Q72 6 74 24Q76 38 90 38L90 48', 'none', 7, INK) + K.path('M90 6Q72 6 74 24Q76 38 90 38L90 48', 'none', 3, '#6c7aa8')
    + `<circle cx="90" cy="118" r="56" fill="#5b7fd6" stroke="${INK}" stroke-width="5"/><circle cx="90" cy="118" r="38" fill="#a8c8ff"/><circle cx="90" cy="118" r="19" fill="#ffffff"/>`
    + K.path('M90 62Q52 118 90 174M90 62Q128 118 90 174M34 118Q90 140 146 118', 'none', 5, '#1a2140') + K.path('M58 66Q90 40 122 66L114 74Q90 60 66 74Z', '#2b3560', 4, INK) + K.path('M66 164Q90 180 114 164L104 184L90 202L76 184Z', '#2b3560', 4, INK) + K.path('M52 98Q58 80 74 74', 'none', 6, '#eaf2ff'), .5, 92 / 210);
const gem = (x, y, h, w, a, lit) => K.group(K.path(`M${x - w * .5} ${y}L${x - w * .55} ${y - h * .68}L${x - w * .05} ${y - h}L${x + w * .55} ${y - h * .6}L${x + w * .5} ${y}Z`, lit ? '#e6c25a' : '#8a7440', 3.5, INK) + K.path(`M${x - w * .5} ${y}L${x - w * .55} ${y - h * .68}L${x - w * .05} ${y - h}L${x - w * .02} ${y}Z`, lit ? '#fff0b0' : '#b89c58', 0, 'none') + K.path(`M${x - w * .05} ${y - h}L${x - w * .02} ${y}`, 'none', 2.5, lit ? '#a97b24' : '#5f4e26'), `rotate(${a} ${x} ${y})`);
const gems = [[52, 134, 78, 24, -24], [138, 136, 70, 24, 26], [74, 136, 112, 30, -9], [118, 138, 98, 28, 12], [96, 142, 74, 28, 2]];
for (let k = 0; k < 4; k++) add('lumenrock_' + k, 190, 170, K.glow(95, 86, 84, '#ffd76b', .55 - k * .1) + gems.map((g, i) => gem(g[0], g[1], g[2] * (i < k ? .34 : i === k && k ? .7 : 1), g[3], g[4], i >= k)).join('') + K.path('M12 168Q14 138 44 134Q62 118 88 132Q112 120 132 134Q168 130 178 168Z', '#38435f', 4, INK) + K.path('M30 150Q44 140 60 143M96 141Q112 136 124 143', 'none', 5, '#7487ad'), .54, 98 / 170);
add('plinth', 130, 140, K.path('M30 138L38 74L92 74L100 138Z', '#3b4763', 4, INK) + K.path('M46 78L42 134', 'none', 7, '#6d80a8') + K.path('M12 138Q14 122 30 122L100 122Q116 122 118 138Z', '#4a587a', 4, INK) + K.path('M8 34Q12 72 65 78Q118 72 122 34Q92 48 65 48Q38 48 8 34Z', '#4a587a', 4, INK) + `<ellipse cx="65" cy="36" rx="56" ry="13" fill="#f6e3a0" stroke="${INK}" stroke-width="4"/><ellipse cx="65" cy="37" rx="36" ry="7" fill="#fffbe6"/>` + K.path('M20 54Q28 68 48 72', 'none', 5, '#8ea2cc'), .5, .5);

page('Temp/art/rock.html', 1024, 1024, rock(1024, 21));
page('Temp/art/edges.html', 1024, 768, [floor(4), wall(12), ceiling(31)].map((s, i) => `<svg y="${i * 256}" width="1024" height="256" overflow="hidden">${s}</svg>`).join(''));
let x = 4, y = 4, row = 0; const W = 2048, out = []; let body = '';
for (const it of items.sort((a, b) => b.h - a.h)) { if (x + it.w + 4 > W) { x = 4; y += row + 8; row = 0; } out.push({ name: it.name, x, y, w: it.w, h: it.h, px: it.px, py: it.py }); body += `<svg x="${x}" y="${y}" width="${it.w}" height="${it.h}" overflow="hidden">${it.inner}</svg>`; x += it.w + 8; row = Math.max(row, it.h); }
page('Temp/art/depth.html', W, y + row + 4, body); fs.writeFileSync('Tools/art/GroundDepth.json', JSON.stringify({ items: out }));
