// The Dim Archive: ink, old paper, violet shadow and small warm lamps. Creatures, scenery, far shelves.
//   bash Tools/art/draw.sh Tools/art/archive.js Assets/Sprites/DimArchive
//   Ink Wraith: can you wait for it to stand up?   Archivist: which side of the book are you on?
const K = require('./kit'); const { f, lerp, rad } = K, bg = process.argv[2] || 'transparent';
const C = { ink: '#090814', dark: '#17152b', mid: '#27244a', soft: '#3d3970', rim: '#6d67a8', edge: '#a9a3d6', paper: '#d9cfb4', paperMid: '#a99d80', paperDark: '#6f6552', wood: '#3b2c33', woodMid: '#543f45', woodRim: '#8a6a63', brass: '#b98f4a', brassDark: '#7a5a2c', red: '#8c3148', glow: '#9f95ff', hot: '#ffce7a' };
const p = (d, fill, sw = 3.2, st = C.ink) => K.path(d, fill, sw, st), ln = (d, c = C.rim, w = 3) => K.path(d, 'none', w, c), colors = Object.values(C), poly = (pts, c, sw = 3.4) => p(K.poly(pts), c, sw);
const T = (s, tf) => K.group(s, tf);
const eye = (x, y, r = 9, a = .9) => K.glow(x, y, r * 3.4, C.glow, a) + `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${r}" ry="${r * .55}" fill="#efeaff"/>`;

// INK WRAITH. Feet at the origin. h: how far out of the floor, reach: the arms.
function wraith(o) {
    const { h = 0, reach = 0, lean = 0, wide = 1, eyes = 1, seed = 0 } = o; let s = ''; const w = 74 * wide;
    const drop = (x, r) => `<ellipse cx="${f(x)}" cy="-3" rx="${f(r)}" ry="5" fill="${C.ink}"/>`;
    s += drop(-w - 20 - seed * 4, 9) + drop(w + 16 + seed * 5, 7) + p(`M${f(-w)} 0Q${f(-w * .7)} ${f(-10 - seed * 2)} ${f(-w * .3)} -9Q0 ${f(-17 + seed * 3)} ${f(w * .4)} -9Q${f(w * .8)} ${f(-12 + seed * 2)} ${f(w)} 0Z`, C.dark, 3) + ln(`M${f(-w * .6)} -9Q${f(-w * .2)} -14 ${f(w * .1)} -11`, C.rim, 3);
    if (h < .06) return s + (eyes ? eye(-13, -12, 5, .7) + eye(15, -11, 5, .7) : '');
    const top = -190 * h, b = [];
    if (reach) for (const d of [-1, 1]) { const e = [d * lerp(46, 66, reach), top * .62 - 30 * reach + (1 - reach) * 14], q = [d * lerp(56, 46, reach) + 10, top * (.56 + reach * .44) - 78 * reach]; b.push(K.tube([[d * 24, top * .56], e, q], [26, 17, 9], d < 0 ? C.ink : C.dark, 3)); for (const a of [-28, 0, 28]) b.push(T(p('M-4 0Q-3 -20 0 -34Q4 -18 5 0Z', d < 0 ? C.dark : C.mid, 2.4), `translate(${f(q[0])} ${f(q[1])}) rotate(${a + d * 6})`)); }
    s += (b.slice(0, b.length / 2)).join('');
    s += p(`M${f(-56 * wide)} -4Q${f(-30)} ${f(top * .3)} ${f(-32)} ${f(top * .66)}Q${f(-34)} ${f(top * 1.02)} 0 ${f(top)}Q${f(38)} ${f(top * 1.0)} ${f(33)} ${f(top * .64)}Q${f(30)} ${f(top * .28)} ${f(58 * wide)} -4Q30 -12 14 -2Q0 -14 -16 -2Q-34 -14 ${f(-56 * wide)} -4Z`, C.dark);
    for (const [x, l] of [[-22, .5], [4, .62], [22, .44]]) s += p(`M${x - 6} ${f(top * .62)}Q${x - 4} ${f(top * (.62 - l * .5))} ${x + 2} ${f(top * (.6 - l * .8))}Q${x + 8} ${f(top * (.62 - l * .4))} ${x + 7} ${f(top * .62)}Z`, C.mid, 0, 'none');
    s += ln(`M${f(-27)} ${f(top * .6)}Q${f(-28)} ${f(top * .94)} -4 ${f(top * .95)}`, C.rim, 5);
    // A mask of paper: a bird's face somebody drew and cut out.
    if (h > .3) s += T(p('M-23 -26Q0 -40 24 -26L27 4Q34 16 58 24Q30 36 8 30Q-22 26 -25 0Z', C.paper, 3.2) + ln('M-14 -30L-8 -18M20 14L42 21', C.paperMid, 3) + p('M-12 -8L4 -3L-10 6Z', C.ink, 0, 'none') + p('M10 -3L23 -8L22 5Z', C.ink, 0, 'none') + eye(-6, -2, 4, .8) + eye(18, -2, 4, .8), `translate(4 ${f(top * .82)}) rotate(${f(lean * 6)}) scale(.92)`);
    s += b.slice(b.length / 2).join('');
    return T(s, `skewX(${f(-lean * 5)})`);
}
K.creature('InkWraith', wraith, {
    puddle: [0, 1, 2, 1].map(i => ({ seed: i, wide: 1 + i * .04 })), gather: [{ h: .1, wide: .8, seed: 1 }, { h: .22, wide: .66, seed: 2 }, { h: .34, wide: .6 }],
    rise: [{ h: .8, reach: .6, wide: .7 }, { h: 1.12, reach: 1, wide: .62 }], stand: [0, 1, 2, 1].map(i => ({ h: .96 - i * .03, reach: .22, lean: i * .3 - .3, wide: .8 + i * .03, seed: i })),
    sink: [{ h: .6, lean: .5, wide: .9 }, { h: .3, wide: 1 }, { wide: 1.1, seed: 2 }]
}, { w: 330, h: 370, x: 165, y: 350, cols: 6 }, colors, bg);

// THE ARCHIVIST: a tall heron in a robe of pages, a lamp-snuffer for a staff.
function book(x, y, k, open, a = 0) { return T(open ? p('M0 0Q-26 -16 -58 -8V54Q-26 44 0 60Q26 44 58 54V-8Q26 -16 0 0Z', C.red, 3.4) + p('M0 6Q-24 -8 -50 -2V46Q-24 38 0 52Z', C.paper, 2.4) + p('M0 6Q24 -8 50 -2V46Q24 38 0 52Z', C.paper, 2.4) + ln('M-40 10h26M-40 20h28M-40 30h22M14 10h26M12 20h28M14 30h20', C.paperMid, 2.6) : p('M-24 -30H22V32H-24Z', C.red, 3.4) + p('M22 -26H28V30H-18V26H22Z', C.paper, 2.2) + ln('M-16 -18H12', C.brass, 4), `translate(${f(x)} ${f(y)}) rotate(${a}) scale(${k})`); }
const snuffer = (x, y, a, l = 250) => T(p(`M-5 ${f(l * .42)}L-4 ${f(-l * .58)}H4L5 ${f(l * .42)}Z`, C.wood, 2.8) + p(`M-3 ${f(-l * .56)}Q0 ${f(-l * .74)} 32 ${f(-l * .72)}`, 'none', 8, C.ink) + p(`M-3 ${f(-l * .56)}Q0 ${f(-l * .74)} 32 ${f(-l * .72)}`, 'none', 4, C.brass) + p(`M32 ${f(-l * .75)}L50 ${f(-l * .58)}H14Z`, C.brass, 2.8), `translate(${f(x)} ${f(y)}) rotate(${a})`);
function heron(o) {
    const { step = 0, bow = 0, staff = 6, sx = 58, sy = -120, read = 0, head = 0, sway = 0 } = o; let s = '';
    for (const d of [-1, 1]) s += K.tube([[d * 9, -46], [d * 9 + d * step * 12, -24], [d * 9 + d * step * 20, -3]], [8, 7, 6], C.brassDark, 2.6) + ln(`M${f(d * 9 + d * step * 20 - 7)} -2h22`, C.brassDark, 6);
    let t = ''; const back = [[-30, -198], [-42, -140], [-54, -70]];
    t += p(`M-22 -206Q-58 -130 ${f(-62 - sway * 4)} -30L-40 -38L-26 -22L-6 -36L12 -20L28 -36L44 -24Q48 -130 24 -206Z`, C.dark);
    for (let r = 0; r < 4; r++) for (let i = 0; i < 5; i++) { const x = -46 + i * 20 + r * 3, y = -84 - r * 32 + (i % 2) * 6; t += T(poly([[-11, 0], [10, 2], [8, 42], [-3, 48], [-12, 40]], (i + r) % 3 ? C.mid : C.soft, 2.4), `translate(${f(x * (1 - r * .12))} ${y}) rotate(${f(10 - i * 5 + sway * 2)})`); }
    for (const [x, y, a] of [[-30, -70, 14], [18, -66, -6], [-8, -120, 4]]) t += T(poly([[-11, 0], [10, 2], [8, 38], [-3, 44], [-12, 36]], C.paper, 2.4) + ln('M-6 12h12M-6 20h11', C.paperMid, 2.2), `translate(${x} ${y}) rotate(${a})`);
    t += K.tube([[-2, -196], [-16, -224], [6, -248], [10, -272]].map((q, i) => [q[0] + head * i * 7, q[1] + Math.max(0, head) * i * i * 5]), [30, 22, 18, 20], C.soft, 3);
    const hx = 12 + head * 21, hy = -280 + Math.max(0, head) * 46;
    t += T(p('M-26 -4Q-46 -14 -74 -8Q-48 6 -24 10Z', C.dark, 2.8) + p(K.smooth([[-28, 0], [-14, -22], [12, -22], [28, -6], [20, 14], [-12, 16]], true), C.soft) + p('M22 -12Q70 -10 104 10Q62 14 22 10Z', C.brass, 3) + ln('M28 1Q64 4 92 9', C.brassDark, 3) + `<circle cx="10" cy="-4" r="13" fill="${C.paper}" stroke="${C.brass}" stroke-width="5"/>` + eye(11, -4, 6, .8), `translate(${f(hx)} ${f(hy)}) rotate(${f(head * 26)})`);
    for (let i = 0; i < 7; i++) t += K.feather(-30 + i * 10, -206 + Math.abs(i - 3) * 2, 34, 13, 118 - i * 9, i % 2 ? C.paperMid : C.paper, { sw: 2.4 });
    if (read) t += K.tube([[-16, -184], [10, -150], [48, -150]], [22, 18, 13], C.mid, 3) + K.glow(66, -168, 70, C.glow, .35 + read * .4) + book(66, -178, 1.0, true, -6) + (o.quills || '') + K.tube([[-22, -186], [-14, -146], [40, -132]], [22, 18, 12], C.soft, 3);
    else t += snuffer(sx, sy, staff) + book(-34, -122, .74, false, 12) + K.tube([[-8, -186], [f((sx - 8) * .4) * 1, lerp(-186, sy, .75) + 14], [sx, sy]], [26, 20, 13], C.soft, 3) + ln(`M-10 -178L${f(sx * .3)} ${f(lerp(-178, sy, .6) + 6)}`, C.rim, 4);
    return s + T(t, `rotate(${f(bow)} 0 -40)`);
}
K.creature('Archivist', heron, {
    idle: [0, 1, 2, 1].map(i => ({ sway: i, sy: -120 + i * 2, head: i * .03 })), walk: [0, 1, 2, 3].map(i => ({ step: Math.sin(i * 1.571), sway: Math.cos(i * 1.571), bow: 3, staff: 10, sy: -118 + Math.abs(i - 2) * 3 })),
    raise: [{ staff: -10, sx: 40, sy: -160, bow: -3 }, { staff: -34, sx: 18, sy: -196, bow: -8, head: -.1 }], strike: [{ staff: 58, sx: 74, sy: -138, bow: 12, head: .2 }, { staff: 98, sx: 86, sy: -90, bow: 20, head: .4 }],
    read: [{ read: .3, head: .15 }, { read: 1, head: .1, bow: -2 }], spent: [0, 1, 2, 1].map(i => ({ staff: 16, sx: 60, sy: -106 + i * 2, bow: 14 + i, head: .75, sway: i }))
}, { w: 510, h: 420, x: 190, y: 400, cols: 6 }, colors, bg);

// THE HOLLOW LIBRARIAN: a great owl's cloak with nothing in it but light and pages. It floats; the hem is at the origin.
function librarian(o) {
    const { a = 0, b = 0, staff = 8, sx = 120, sy = -190, spread = 0, open = .25, head = 0, bow = 0, sway = 0, low = 0, pages = 0, dim = 0 } = o; let s = '';
    s += K.glow(0, -150, 190, C.glow, .22 + pages * .2);
    const hem = []; for (let i = 0; i <= 12; i++) hem.push([-96 + i * 16 - sway * 4 * (1 - i / 12), (i % 2 ? -26 : 2) + Math.sin(i * 1.7 + sway) * 8]);
    let t = '';
    for (const d of [-1, 1]) { const w = lerp(20, 130, spread); for (let i = 0; i < 7; i++) t += K.feather(d * (52 + i * 3), -262 + i * 10, 120 + spread * 90 - i * 6, 28, d > 0 ? lerp(78, -20 + i * 14, spread) : lerp(102, 200 - i * 14, spread), i % 2 ? C.dark : C.ink, { rim: i % 2 ? C.soft : null, sw: 3 }); }
    t += p(`M-58 -282Q-104 -170 ${f(hem[0][0])} ${f(hem[0][1])}` + hem.slice(1).map(q => `L${f(q[0])} ${f(q[1])}`).join('') + 'Q104 -170 58 -282Q0 -318 -58 -282Z', C.dark, 4);
    // Open in front: shelves of nothing, and what lit them.
    const w = 14 + open * 46;
    t += p(`M0 -262Q${f(-w * 1.2)} -160 ${f(-w)} -22Q0 -4 ${f(w)} -22Q${f(w * 1.2)} -160 0 -262Z`, C.ink, 3) + K.glow(0, -140, 60 + open * 60, C.glow, .4 + open * .5);
    for (let i = 0; i < 4; i++) { const y = -206 + i * 46, q = w * (.5 + i * .13); t += ln(`M${f(-q)} ${y}H${f(q)}`, C.soft, 5); for (let k = 0; k < 4; k++) t += p(`M${f(-q + 4 + k * q * .46)} ${y - 2}v${-18 - (k * 7 + i * 5) % 10}h${f(q * .3)}V${y - 2}Z`, [C.red, C.paperMid, C.brassDark, C.rim][(k + i) % 4], 2); }
    for (const d of [-1, 1]) for (let i = 0; i < 5; i++) t += K.feather(d * (62 - i * 2), -250 + i * 42, 62, 26, 90 + d * (14 - i * 3), [C.mid, C.soft][i % 2], { rim: d < 0 ? C.rim : null, sw: 3 });
    for (let i = 0; i < 9; i++) t += K.feather(-64 + i * 16, -276 + Math.abs(i - 4) * 5, 56, 22, 126 - i * 9, i % 2 ? C.paperMid : C.paper, { sw: 2.8 });
    // The head: a mask of an owl, and no face behind it.
    t += T(p('M-62 -40Q-74 -92 -56 -112Q-40 -92 -28 -84Q0 -94 28 -84Q40 -92 56 -112Q74 -92 62 -40Q64 28 0 44Q-64 28 -62 -40Z', C.mid, 4) + p('M-50 -36Q-52 -66 -26 -66Q-6 -66 0 -44Q6 -66 26 -66Q52 -66 50 -36Q50 -2 0 34Q-50 -2 -50 -36Z', C.paper, 3.4) + [-26, 26].map(x => `<circle cx="${x}" cy="-36" r="19" fill="${C.ink}"/>` + (dim ? ln(`M${x - 11} -34h22`, C.rim, 4) : eye(x, -36, 9, 1))).join('') + p('M-9 -20L9 -20L0 10Z', C.brass, 3) + ln('M-44 -14L-30 4M34 -6L22 10M-8 -60L4 -48', C.paperMid, 3) + p('M-34 -76Q0 -88 34 -76L25 -108H-25Z', C.red, 3) + ln('M-30 -88Q0 -98 30 -88', C.brass, 4), `translate(${f(head * 18)} ${f(-304 + Math.abs(head) * 20)}) rotate(${f(head * 16)})`);
    if (pages) for (let i = 0; i < 6; i++) { const q = i / 6 * 6.28 + pages; t += T(poly([[-12, -9], [11, -11], [13, 9], [-10, 11]], C.paper, 2.4), `translate(${f(Math.cos(q) * 158)} ${f(-190 + Math.sin(q) * 74)}) rotate(${f(q * 50)})`); }
    t += snuffer(sx, sy, staff, 330);
    for (const [x0, x, y] of [[-46, -46 - a * 60, -196 - a * 70], [46, sx, sy]]) t += K.tube([[x0, -248], [lerp(x0, x, .5) + (x0 < 0 ? -20 : 8), lerp(-248, y, .6) + 18], [x, y]], [36, 26, 12], C.mid, 3.4) + [-30, 0, 30].map(q => T(p('M-4 0Q-3 14 0 26Q4 14 4 0Z', C.brass, 2.2), `translate(${f(x)} ${f(y)}) rotate(${q + (x0 < 0 ? 130 : -60)})`)).join('');
    return T(s + t, `rotate(${f(bow)} 0 -80) translate(0 ${f(low)})`);
}
K.creature('HollowLibrarian', librarian, {
    idle: [0, 1, 2, 1].map(i => ({ sway: i, sy: -190 + i * 3, open: .25 + i * .03 })), fly: [0, 1, 2, 3].map(i => ({ sway: i * 1.57, spread: .3 + Math.sin(i * 1.57) * .12, staff: 20, bow: 5, a: .2 })),
    read: [{ a: .7, open: .5, pages: .5, spread: .25 }, { a: 1, open: .7, pages: 1, spread: .45, head: -.2 }], cast: [{ staff: -14, sx: 100, sy: -250, open: .8, spread: .6, pages: 1.6, a: .6 }, { staff: 30, sx: 136, sy: -230, open: 1, spread: .8, pages: 2.2, a: .9 }],
    raise: [{ staff: -24, sx: 74, sy: -270, bow: -5, spread: .3 }, { staff: -50, sx: 48, sy: -300, bow: -10, spread: .5, head: -.3 }], sweep: [{ staff: 62, sx: 126, sy: -190, bow: 10, spread: .4 }, { staff: 104, sx: 132, sy: -118, bow: 16, spread: .3, head: .4 }],
    spent: [0, 1, 2, 1].map(i => ({ staff: 14, sx: 100, sy: -150 + i * 3, bow: 7, head: .7, open: .5, sway: i, low: 4 })), cry: [{ spread: .7, open: .7, head: -.3, a: .8 }, { spread: 1, open: 1, head: -.5, a: 1, pages: .4 }],
    stagger: [{ open: 1, head: -.9, bow: -10, spread: .7, staff: -30, sx: 110 }, { open: 1, head: .9, bow: 12, staff: 40, sx: 112, sy: -120, dim: 1 }], dead: [{ open: 1, head: .9, bow: 10, dim: 1, sy: -130, staff: 40 }, { open: 1, head: 1, bow: 18, dim: 1, low: 20, sy: -100, staff: 66, pages: 1 }, { open: 1, head: 1.2, bow: 26, dim: 1, low: 46, sy: -80, staff: 84, pages: 2.4 }]
}, { w: 720, h: 590, x: 320, y: 520, cols: 6 }, colors, bg);

// SCENERY. 64 pixels to a unit once imported; drawn at 1.5.
const items = [], far = []; const add = (name, w, h, draw, px = .5, py = 0) => items.push({ name, w, h, draw, px, py });
const r = K.rng(77);
const spines = (x0, x1, y, hi, big = 1) => { let s = ''; for (let x = x0; x < x1 - 8;) { const w = (9 + r() * 12) * big, h = hi * (.6 + r() * .36), c = [C.red, C.soft, C.brassDark, C.mid, C.paperDark, C.rim, C.wood][Math.floor(r() * 7)]; if (x + w > x1) break; if (r() > .14) { s += p(`M${f(x)} ${y}v${f(-h)}h${f(w)}V${y}Z`, c, 2.4) + (r() > .5 ? ln(`M${f(x + 3)} ${f(y - h * .74)}h${f(w - 6)}`, C.brass, 2.6) : ''); } x += w + 1; } return s; };
function shelf(w, h, rows, broken) {
    let s = p(`M6 ${h}V16H${w - 6}V${h}Z`, C.ink, 4) + `<rect x="16" y="26" width="${w - 32}" height="${h - 26}" fill="${C.dark}"/>`; const gap = (h - 40) / rows;
    for (let i = 1; i <= rows; i++) { const y = 26 + i * gap; s += (broken && i === rows - 1 ? spines(18, w * .5, y, gap * .8) : spines(18, w - 18, y, gap * .8)) + p(broken && i === rows - 1 ? `M12 ${y}L${w - 12} ${y + 22}v10L12 ${y + 10}Z` : `M12 ${y}H${w - 12}v10H12Z`, C.woodMid, 3); }
    for (const x of [4, w - 20]) s += p(`M${x} ${h}V12h16V${h}Z`, C.wood, 3.6) + ln(`M${x + 4} 20V${h - 6}`, C.woodRim, 3);
    return s + p(`M0 16Q${w / 2} -12 ${w} 16V28H0Z`, C.woodMid, 3.6) + ln(`M10 17Q${w / 2} -4 ${w - 10} 17`, C.woodRim, 3);
}
for (const n of [4, 6, 9]) add('plat_' + n, n * 64, 96, (w, h) => { let s = p(`M4 6H${w - 4}V26H4Z`, C.woodMid, 4) + ln(`M10 11H${w - 10}`, C.woodRim, 5); for (let x = 22; x < w - 50; x += 74) s += T(spines(0, 52, 0, 34), `translate(${x + 4} ${26 + 38})`) + p(`M${x} 62h60v8h-60Z`, C.wood, 3); for (const x of [10, w - 22]) s += p(`M${x} 26h12v46h-12Z`, C.wood, 3); return s; }, .5, 1 - 7 / 96);
add('post', 40, 128, (w, h) => p(`M9 -6H31V${h + 6}H9Z`, C.wood, 4) + ln(`M15 0V${h}`, C.woodRim, 4) + ln(`M9 ${h / 2}H31`, C.brass, 5));
add('chain', 24, 128, (w, h) => [0, 1, 2, 3].map(i => `<ellipse cx="12" cy="${16 + i * 32}" rx="${i % 2 ? 3 : 7}" ry="19" fill="none" stroke="${C.ink}" stroke-width="7"/><ellipse cx="12" cy="${16 + i * 32}" rx="${i % 2 ? 3 : 7}" ry="19" fill="none" stroke="${C.brassDark}" stroke-width="3.6"/>`).join(''));
add('gate', 120, 384, (w, h) => { let s = ''; for (const x of [18, 60, 102]) s += p(`M${x - 8} 4h16V${h}h-16Z`, C.wood, 4) + ln(`M${x - 3} 8V${h - 6}`, C.woodRim, 3); for (const y of [40, 180, 320]) s += p(`M4 ${y}H${w - 4}v18H4Z`, C.brassDark, 4) + ln(`M10 ${y + 5}H${w - 10}`, C.brass, 3); return s; });
// The lamp, unlit: the flame is a second picture on top of it.
add('lamp', 120, 260, (w, h) => p(`M34 ${h}Q60 ${h - 30} 86 ${h}Z`, C.brassDark, 4) + p(`M54 ${h - 14}V130H66V${h - 14}Z`, C.brass, 3.4) + p('M38 130H82L74 112H46Z', C.brass, 3.6) + p('M40 112Q26 74 48 44H72Q94 74 80 112Z', '#4b4a78', 3.6, C.ink) + ln('M46 96Q38 72 52 52', C.edge, 4) + p('M44 44H76L68 28H52Z', C.brassDark, 3.6) + ln('M60 28V12', C.brass, 5));
add('flame', 120, 260, () => K.glow(60, 80, 56, C.hot, 1) + p('M60 48Q80 78 70 98Q60 110 50 98Q42 80 60 48Z', '#ffb14a', 0, 'none') + p('M60 68Q70 86 65 97Q60 103 55 97Q51 86 60 68Z', '#fff2c8', 0, 'none'));
add('shelf', 300, 560, (w, h) => shelf(w, h, 6)); add('shelf_low', 260, 250, (w, h) => shelf(w, h, 3)); add('shelf_broken', 300, 470, (w, h) => shelf(w, h, 5, true));
add('ladder', 100, 520, (w, h) => { let s = ''; for (let y = 30; y < h; y += 42) s += p(`M${14 + y * .04} ${y}H${w - 26 + y * .04}v9H${14 + y * .04}Z`, C.woodMid, 3); for (const x of [6, w - 34]) s += p(`M${x} 0h12l20 ${h}h-12Z`, C.wood, 3.4); return s; });
add('books', 170, 90, (w, h) => { let s = ''; let y = h - 2; for (let i = 0; i < 5; i++) { const q = 90 - i * 8 + r() * 20, x = 14 + r() * 26; s += p(`M${f(x)} ${y}v-16h${f(q)}v16Z`, [C.red, C.soft, C.brassDark, C.paperDark, C.mid][i], 3) + ln(`M${f(x + 6)} ${y - 5}h${f(q - 12)}`, C.paperMid, 2.6); y -= 16; } return s + T(p('M-12 -30H10V30H-12Z', C.soft, 3) + ln('M-6 -20H4', C.brass, 3), `translate(${w - 30} ${h - 28}) rotate(18)`); });
add('scrolls', 150, 70, (w, h) => { let s = ''; for (const [x, y] of [[30, 54], [64, 54], [98, 54], [47, 30], [82, 30]]) s += p(`M${x - 14} ${y}a15 13 0 1 0 28 0a15 13 0 1 0 -28 0Z`, C.paper, 3) + `<circle cx="${x}" cy="${y}" r="6" fill="${C.paperDark}"/>`; return s + p(`M108 62q20 -8 38 4l-2 4h-36Z`, C.paperMid, 2.8); });
add('desk', 330, 170, (w, h) => p(`M20 ${h}L30 62H50L58 ${h}Z`, C.wood, 3.6) + p(`M${w - 58} ${h}L${w - 50} 62H${w - 30}L${w - 20} ${h}Z`, C.wood, 3.6) + p(`M6 62H${w - 6}V80H6Z`, C.woodMid, 4) + ln(`M12 67H${w - 12}`, C.woodRim, 4) + T(p('M0 0Q-26 -16 -58 -8V24Q-26 14 0 30Q26 14 58 24V-8Q26 -16 0 0Z', C.paper, 3) + ln('M-44 4h28M16 4h28', C.paperMid, 3), `translate(${w * .42} 34)`) + p(`M${w - 90} 62V44h26v18Z`, C.ink, 3) + p(`M${w - 78} 46Q${w - 70} 10 ${w - 40} 2Q${w - 52} 26 ${w - 72} 46Z`, C.paper, 2.6));
add('owl', 200, 330, (w, h) => p(`M20 ${h}V${h - 40}H${w - 20}V${h}Z`, C.mid, 4) + p(`M46 ${h - 40}Q26 160 60 100H140Q174 160 154 ${h - 40}Z`, C.soft, 4) + [0, 1, 2, 3].map(y => [0, 1, 2].map(x => ln(`M${66 + x * 24 + (y % 2) * 6} ${140 + y * 34}q10 16 20 0`, C.mid, 4)).join('')).join('') + p('M50 104Q38 40 56 14Q72 34 100 36Q128 34 144 14Q162 40 150 104Q100 130 50 104Z', C.soft, 4) + [76, 124].map(x => `<circle cx="${x}" cy="72" r="18" fill="${C.dark}" stroke="${C.rim}" stroke-width="4"/>`).join('') + p('M92 84H108L100 106Z', C.mid, 3) + ln('M58 116Q44 180 58 250', C.rim, 5));
add('arch', 420, 520, (w, h) => p(`M0 ${h}V200Q10 10 ${w / 2} 6Q${w - 10} 10 ${w} 200V${h}H${w - 66}V210Q${w - 70} 80 ${w / 2} 76Q70 80 66 210V${h}Z`, C.mid, 4) + ln(`M10 ${h - 8}V200Q24 24 ${w / 2} 18`, C.rim, 5) + [150, 250, 350, 450].map(y => ln(`M2 ${y}H64M${w - 64} ${y}H${w - 2}`, C.dark, 4)).join('') + p(`M${w / 2 - 40} 4h80l-14 84h-52Z`, C.soft, 4) + `<circle cx="${w / 2}" cy="42" r="14" fill="${C.dark}" stroke="${C.brass}" stroke-width="4"/>`);
add('chandelier', 300, 200, (w, h) => ln('M150 0V60', C.brassDark, 7) + p('M30 104Q150 160 270 104L262 122Q150 176 38 122Z', C.brassDark, 3.6) + ln('M150 60L36 106M150 60L264 106M150 60V140', C.brassDark, 4) + [44, 98, 150, 202, 256].map((x, i) => { const y = 104 + [0, 20, 26, 20, 0][i]; return K.glow(x, y - 28, 24, C.hot, .7) + p(`M${x - 6} ${y}v-20h12v20Z`, C.paper, 2.6) + p(`M${x} ${y - 38}q7 10 0 17q-7 -7 0 -17Z`, C.hot, 0, 'none'); }).join(''), .5, 1);
add('banner', 90, 260, (w, h) => p(`M4 6H${w - 4}V${h - 30}L${w / 2} ${h - 6}L4 ${h - 30}Z`, C.red, 3.6) + p('M0 0H90V14H0Z', C.wood, 3.4) + `<circle cx="45" cy="96" r="24" fill="none" stroke="${C.brass}" stroke-width="5"/><circle cx="45" cy="96" r="8" fill="${C.brass}"/>` + ln('M16 150H74M16 166H64M16 182H70', C.brassDark, 4), .5, 1);
add('spikes', 256, 60, (w, h) => { let s = ''; for (let x = 0; x < w; x += 32) s += p(`M${x + 1} ${h}L${x + 14 + (x % 3) * 3} ${6 + (x * 7 % 20)}Q${x + 20} ${h * .6} ${x + 31} ${h}Z`, x % 64 ? C.dark : C.mid, 3, C.ink) + ln(`M${x + 9} ${h - 8}L${x + 14} ${22 + (x * 7 % 20)}`, C.edge, 2.6); return s; });
add('quill', 90, 26, () => T(p('M0 13L30 5Q64 -2 86 6Q74 22 34 20Z', C.paper, 2.6) + ln('M0 13H70', C.paperMid, 2.4) + p('M0 13L14 9V17Z', C.ink, 0, 'none'), 'translate(90 0) scale(-1 1)'), .5, .5);
add('book', 84, 70, () => K.glow(42, 35, 40, C.glow, .6) + p('M42 22Q24 8 4 14V52Q24 46 42 58Q60 46 80 52V14Q60 8 42 22Z', C.paper, 3) + p('M42 22Q24 8 4 14V52Q24 46 42 58Z', C.paperMid, 2.6) + ln('M52 24q12 -5 20 -3M52 34q12 -5 20 -3', C.paperDark, 2.6), .5, .5);
add('ink', 130, 250, (w, h) => p(`M8 ${h}Q26 ${h * .6} 30 ${h * .42}Q24 ${h * .2} 40 ${h * .08}Q48 ${h * .24} 54 ${h * .2}Q56 ${h * .06} 70 2Q78 ${h * .16} 80 ${h * .24}Q92 ${h * .14} 98 ${h * .12}Q104 ${h * .4} 100 ${h * .5}Q110 ${h * .8} 124 ${h}Z`, C.dark, 4) + ln(`M36 ${h * .9}Q44 ${h * .6} 42 ${h * .3}M66 ${h * .84}V${h * .24}`, C.rim, 5) + K.glow(66, h * .4, 60, C.glow, .4));
add('rubble', 190, 60, (w, h) => [[24, 22], [64, 32], [108, 26], [150, 20]].map(([x, q], i) => T(poly([[-q, 0], [-q * .8, -q * .9], [q * .3, -q * 1.2], [q, -q * .5], [q * .9, 0]], i % 2 ? C.mid : C.soft, 3), `translate(${x} ${h})`)).join('') + T(poly([[-14, -9], [13, -11], [15, 9], [-12, 11]], C.paper, 2.4), `translate(86 ${h - 8}) rotate(8)`));
add('page', 40, 34, () => T(poly([[-15, -10], [13, -12], [15, 10], [-12, 12]], C.paper, 2.4) + ln('M-8 -3h16M-7 4h14', C.paperMid, 2.2), 'translate(20 17) rotate(8)'), .5, .5);
K.pack(items, 2048, 'DimArchiveScenery', colors, bg);

// FAR SHELVES, white, tinted by the builder: rows of cases that go up out of sight.
const W = '#ffffff';
for (const [n, cols, seed] of [[1, 9, 3], [2, 6, 8], [3, 4, 15]]) far.push({ name: 'halls_' + n, w: 1200, h: 620, draw: (w, h) => { const q = K.rng(seed), k = w / cols; let s = ''; for (let i = 0; i < cols; i++) { const x = i * k + k * .1, bw = k * .8, t = 20 + q() * h * .34; s += `<path d="M${f(x)} ${h}V${f(t + 20)}Q${f(x + bw / 2)} ${f(t - 20)} ${f(x + bw)} ${f(t + 20)}V${h}Z" fill="${W}"/>`; for (let y = t + 40; y < h; y += k * .34) { s += `<rect x="${f(x + bw * .08)}" y="${f(y)}" width="${f(bw * .84)}" height="${f(k * .26)}" fill="#9a9a9a"/>`; for (let b = x + bw * .1; b < x + bw * .86; b += bw * .075) if (q() > .28) s += `<rect x="${f(b)}" y="${f(y + k * .26 * (q() * .4 + .1))}" width="${f(bw * .055)}" height="${f(k * .3)}" fill="#d6d6d6"/>`; s += `<rect x="${f(x)}" y="${f(y + k * .26)}" width="${f(bw)}" height="${f(k * .06)}" fill="${W}"/>`; } } return s; } });
K.pack(far, 1216, 'DimArchiveFar', colors, bg);
