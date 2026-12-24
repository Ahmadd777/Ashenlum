// Emberfall, where the spark lands: pale ash, burnt roots, and the dead tree that holds up the world.
//   bash Tools/art/draw.sh Tools/art/ember.js Assets/Sprites/Emberfall
const K = require('./kit'); const { f, lerp, rad } = K, bg = process.argv[2] || 'transparent';
const C = { ink: '#1a1214', dark: '#3a2a2c', mid: '#5c4442', soft: '#80625a', rim: '#b08d7c', edge: '#dcc0aa', stone: '#a89488', stoneMid: '#7d6a62', stoneDark: '#54443f', pale: '#efe2d2', glow: '#ffb45a', hot: '#fff0c8', ice: '#c4d4da' };
const colors = Object.values(C), p = (d, c, sw = 3.4, st = C.ink) => K.path(d, c, sw, st), ln = (d, c = C.rim, w = 3) => K.path(d, 'none', w, c), slab = (pts, c = C.stone, sw = 3.6) => p(K.poly(pts), c, sw);
const items = [], far = [], add = (name, w, h, draw, px = .5, py = 0) => items.push({ name, w, h, draw, px, py });

// A root: a crooked tube with a light side, thinning to nothing.
function root(x, y, a, len, w, r, c = C.mid) { const pts = [[x, y]]; let d = a; for (let i = 0; i < 5; i++) { d += (r() - .5) * 46; const q = pts[pts.length - 1]; pts.push([q[0] + Math.cos(rad(d)) * len / 5, q[1] + Math.sin(rad(d)) * len / 5]); } return K.tube(pts, [w, w * .16], c, 3.2) + ln('M' + pts.slice(0, 5).map(q => `${f(q[0] - w * .2)} ${f(q[1] - w * .12)}`).join('L'), C.rim, Math.max(2, w * .13)); }

// A platform is a piece of the tree that came down.
function plat(w, h, seed) { const r = K.rng(seed * 11 + 5); let s = ''; for (let i = 0; i < w / 60; i++) s += root(30 + r() * (w - 60), 50, 90 + (r() - .5) * 40, 50 + r() * 44, 15, r, C.dark);
    s += p(K.smooth([[4, 10], [w * .3, 5], [w * .7, 8], [w - 4, 8], [w - 14, 46], [w * .6, 66], [w * .3, 58], [16, 50]], true), C.mid, 4) + p(`M6 8Q${w * .3} 3 ${w * .7} 6L${w - 6} 8L${w - 12} 24Q${w * .5} 32 12 25Z`, C.edge, 3.4) + ln(`M12 11H${w - 14}`, C.pale, 4);
    for (let x = 40; x < w - 30; x += 58) s += ln(`M${f(x + r() * 20)} 38q14 6 ${f(24 + r() * 12)} 2`, C.dark, 3.4); return s; }
for (const n of [4, 6, 9]) add('plat_' + n, n * 64 + 8, 150, (w, h) => plat(w, h, n), .5, 1 - 8 / 150);
const bark = (w, h) => p(`M10 -4Q4 64 12 128T10 ${h + 4}H34Q40 192 32 128T34 -4Z`, C.mid, 3.4) + ln(`M16 -2Q10 64 18 128T16 ${h}`, C.rim, 4);
add('post', 44, 256, bark, .5, .5); add('chain', 26, 256, (w, h) => ln(`M13 -2Q3 64 13 128T13 ${h + 2}`, C.ink, 13) + ln(`M13 -2Q3 64 13 128T13 ${h + 2}`, C.soft, 7), .5, .5);
add('spikes', 256, 90, (w, h) => { const r = K.rng(9); let s = ''; for (let x = 6; x < w; x += 23) { const l = 44 + r() * 38; s += p(`M${f(x - 6)} ${h}Q${f(x + 4)} ${f(h - l * .5)} ${f(x + 12 + r() * 8)} ${f(h - l)}Q${f(x + 16)} ${f(h - l * .4)} ${f(x + 24)} ${h}Z`, x % 2 ? C.pale : C.edge, 3); } return s; });

// Roots frozen across the road, and the dead ember that holds them shut.
add('roots', 190, 560, (w, h) => { const r = K.rng(21); let s = ''; for (let i = 0; i < 7; i++) { const x = 34 + i * 20; s += K.tube([[x + (r() - .5) * 30, -10], [x + (r() - .5) * 60, h * .3], [x + (r() - .5) * 66, h * .62], [x + (r() - .5) * 40, h + 10]], [20 + r() * 14, 26, 24, 34], i % 2 ? C.mid : C.dark, 3.8) + ln(`M${x - 3} 20L${f(x - 6 + (r() - .5) * 20)} ${h * .3}`, C.rim, 4); } for (const [x, y, q] of [[60, 130, 30], [120, 260, 38], [70, 400, 34], [128, 480, 26]]) s += slab([[x - q, y], [x - q * .3, y - q], [x + q * .7, y - q * .6], [x + q, y + q * .4], [x, y + q]], C.ice, 3) + ln(`M${x - q * .5} ${y - q * .1}L${x - q * .1} ${y - q * .6}`, '#ffffff', 4); return s; });
add('ember', 190, 200, (w, h) => { const r = K.rng(3); let s = ''; for (const a of [200, 232, 308, 340]) s += root(95, h - 30, a, 96, 24, r, C.dark); return s + p(`M20 ${h}Q30 ${h - 46} 95 ${h - 50}T170 ${h}Z`, C.stoneDark, 4) + p(K.smooth([[95, 34], [126, 78], [118, 122], [95, 140], [70, 122], [64, 80]], true), C.glow, 4) + p(K.smooth([[95, 66], [110, 92], [104, 118], [95, 126], [84, 116], [82, 92]], true), C.hot, 0, 'none'); });

// The first one worth saving: a heron-sized bird curled on the ground, head under its wing.
add('sleeper', 420, 260, (w, h) => { let s = p(`M16 ${h}Q60 ${h - 34} 210 ${h - 30}T404 ${h}Z`, C.stoneDark, 4);
    for (const [d, l, c] of [[10, 124, C.dark], [0, 140, C.mid], [-9, 126, C.soft]]) s += K.feather(150, 178, l, 42, 176 + d, c, { rim: c === C.soft ? C.edge : null });
    s += p(K.smooth([[92, 214], [100, 140], [160, 84], [250, 78], [330, 128], [344, 206], [300, 238], [130, 240]], true), C.soft, 4.4);
    for (let q = 0; q < 4; q++) for (let i = 0; i < 6 - q; i++) s += K.feather(286 - i * 32 - q * 4, 104 + q * 27 + i * 3, 88, 32, 142 + i * 5, ['#9b5b46', C.soft, '#b87455', C.mid][(q + i) % 4], { rim: C.edge, sw: 3 });
    s += K.tube(K.bezier([318, 190], [392, 150], [372, 60], [300, 82]), [56, 36], C.soft, 4) + p(K.smooth([[262, 92], [272, 62], [306, 50], [332, 70], [328, 102], [292, 112]], true), C.edge, 4);
    s += p('M272 78Q214 92 196 128Q236 118 280 104Z', C.glow, 3.6) + ln('M286 82q14 9 27 0', C.ink, 5); for (const [a, l] of [[-50, 46], [-34, 56], [-18, 44]]) s += K.feather(318, 60, l, 14, a, '#c4553a', { sw: 2.8 }); return s; });

// Scenery: stumps, broken shell, ribs of old branches.
add('stump', 300, 210, (w, h) => { const r = K.rng(7); let s = ''; for (const a of [160, 178, 2, 22]) s += root(150, h - 34, a, 130, 38, r, C.dark); return s + p(`M84 ${h}Q104 130 88 60L112 82L128 24L150 74L176 36L192 80L214 58Q200 130 222 ${h}Z`, C.mid, 4.4) + ln(`M100 ${h - 6}Q116 130 104 84`, C.rim, 6) + [136, 160, 184].map(x => ln(`M${x} ${h - 8}Q${x + 8} 140 ${x} 100`, C.dark, 5)).join('') + p('M140 150q12 -20 24 0q-2 22 -12 26q-12 -6 -12 -26Z', C.ink, 0, 'none'); });
add('shell', 330, 190, (w, h) => p(`M20 ${h}Q0 90 60 40L88 78L116 22L148 70L180 30L206 84L244 52L262 100L300 92Q330 140 306 ${h}Z`, C.pale, 4.6) + p(`M60 ${h}Q44 120 88 92L116 78L148 104L180 78L206 116L250 106Q280 140 262 ${h}Z`, C.edge, 0, 'none') + ln(`M34 ${h - 14}Q18 100 62 58`, '#ffffff', 6) + ln('M286 120l-20 18l10 24', C.stoneDark, 4) + K.glow(160, h - 6, 74, C.glow, .8));
add('branch', 460, 330, (w, h) => K.tube([[20, h], [70, h * .62], [170, h * .36], [300, h * .26], [440, h * .3]], [74, 60, 44, 28, 8], C.mid, 4.4) + ln(`M22 ${h - 20}Q60 ${h * .55} 168 ${h * .32}T410 ${h * .27}`, C.rim, 7) + K.tube([[160, h * .4], [200, h * .16], [270, 14]], [30, 20, 5], C.mid, 4) + K.tube([[290, h * .27], [350, h * .52], [420, h * .62]], [22, 14, 4], C.dark, 4));
add('sprout', 90, 110, (w, h) => ln(`M45 ${h}Q40 70 46 44`, C.stoneDark, 6) + p('M46 50Q12 48 10 16Q42 18 46 50Z', C.edge, 3) + p('M46 54Q80 46 82 20Q50 20 46 54Z', C.stone, 3) + K.glow(46, 34, 26, C.glow, .5));
K.pack(items, 2040, 'EmberfallScenery', colors, bg);

// Far and near things are out of focus, so only the plane he stands on is sharp.
function soft(s, b) { return `<filter id="s${b}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="${b}"/></filter><g filter="url(#s${b})">${s}</g>`; }
const radial = (id, stops) => `<radialGradient id="${id}">${stops.map(([o, c, a]) => `<stop offset="${o}" stop-color="${c}" stop-opacity="${a}"/>`).join('')}</radialGradient>`;
far.push({ name: 'pool', w: 600, h: 600, draw: () => radial('pool', [[0, '#fff', .95], [.25, '#fff', .62], [.55, '#fff', .22], [.8, '#fff', .05], [1, '#fff', 0]]) + '<circle cx="300" cy="300" r="300" fill="url(#pool)"/>', px: .5, py: .5 });
far.push({ name: 'dark', w: 800, h: 480, draw: () => radial('dark', [[0, '#000', 0], [.45, '#000', 0], [.72, '#000', .42], [1, '#000', .94]]) + '<rect width="800" height="480" fill="url(#dark)" transform="translate(400 240) scale(1.42) translate(-400 -240)"/>', px: .5, py: .5 });
// Black shapes between him and the glass: mounds with dead grass, and roots from above.
far.push({ name: 'mounds', w: 1200, h: 190, draw: (w, h) => { const r = K.rng(31); let d = `M12 ${h - 8}`; for (let x = 12; x < w - 90; x += 88) d += `Q${x + 44} ${f(h * (.42 + r() * .42))} ${x + 88} ${h - 8}`; let s = `<path d="${d}Z" fill="#000"/>`; for (let i = 0; i < 26; i++) { const x = 60 + r() * (w - 120), l = 60 + r() * 84; s += `<path d="M${f(x)} ${h - 10}q${f((r() - .5) * 20)} ${f(-l * .6)} ${f((r() - .5) * 70)} ${f(-l)}" fill="none" stroke="#000" stroke-width="${f(4 + r() * 5)}" stroke-linecap="round"/>`; } return soft(s, 3); }, px: .5, py: 0 });
far.push({ name: 'drape', w: 1200, h: 300, draw: (w, h) => { const r = K.rng(44); let s = ''; for (let i = 0; i < 22; i++) { const x = 60 + i * 50 + r() * 26, l = 70 + r() * 190; s += `<path d="M${f(x - 22)} 6Q${f(x - 6)} ${f(l * .5)} ${f(x + (r() - .5) * 30)} ${f(l)}Q${f(x + 10)} ${f(l * .5)} ${f(x + 26)} 6Z" fill="#000"/>`; } return soft(s, 3); }, px: .5, py: 1 });

// THE TREE. White: the builder gives the colour. Its crown is broken off, and one light burns in the break.
function tree(w, h) { const r = K.rng(12); let s = ''; const q = (pts, a, b) => { s += K.tube(pts, [a, b], '#fff', 0).replace(/stroke="[^"]*"/, 'stroke="none"'); };
    s += `<path d="M${w * .3} ${h}Q${w * .43} ${h * .8} ${w * .425} ${h * .5}T${w * .44} ${h * .12}L${w * .465} ${h * .15}L${w * .485} ${h * .07}L${w * .51} ${h * .14}L${w * .535} ${h * .06}L${w * .56} ${h * .13}Q${w * .57} ${h * .4} ${w * .58} ${h * .52}T${w * .72} ${h}Z" fill="#fff"/>`;
    const limb = (x, y, a, len, wd, deep) => { const e = [x + Math.cos(rad(a)) * len, y + Math.sin(rad(a)) * len], m = [x + Math.cos(rad(a + 16)) * len * .55, y + Math.sin(rad(a + 16)) * len * .55]; q([[x, y], m, e], wd, wd * .42); if (deep) for (const d of [-26, 20]) limb(e[0], e[1], a + d + (r() - .5) * 22, len * (.56 + r() * .2), wd * .42, deep - 1); };
    limb(w * .45, h * .56, 196, 300, 74, 4); limb(w * .55, h * .42, -22, 310, 78, 4); limb(w * .45, h * .32, 212, 220, 52, 3); limb(w * .55, h * .24, -40, 190, 46, 3); limb(w * .56, h * .66, -6, 210, 44, 3);
    return K.group(s, `translate(${w * .11} ${h * .2}) scale(.8)`); }
far.push({ name: 'tree', w: 1430, h: 1300, draw: (w, h) => soft(tree(w, h), 5), px: .5, py: 0 });
function ridge(w, h, seed) { const r = K.rng(seed); let d = `M0 ${h}V${h * .6}`; for (let x = 0; x < w; x += 70) d += `Q${x + 20} ${f(h * (.25 + r() * .4))} ${x + 70} ${f(x + 70 >= w ? h * .6 : h * (.4 + r() * .35))}`; return `<path d="${d}V${h}Z" fill="#fff"/>`; }
far.push({ name: 'ridge_1', w: 1400, h: 300, draw: (w, h) => soft(ridge(w, h, 5), 7), px: .5, py: .5 }, { name: 'ridge_2', w: 1400, h: 260, draw: (w, h) => soft(ridge(w, h, 8), 4), px: .5, py: .5 });
K.pack(far, 1440, 'EmberfallFar', [], bg);
