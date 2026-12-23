// The Shattered Spires: bone-white stone, slate feathers, cold sky. Creatures, scenery and far things.
//   bash Tools/art/draw.sh Tools/art/spires.js Assets/Sprites/Spires
//   Gale Kite: do you run from a thing that swings?   Stone Sentinel: do you dare stand close?
const K = require('./kit'); const { f, lerp, rad } = K, bg = process.argv[2] || 'transparent';
const C = { ink: '#0b1016', dark: '#1c2733', mid: '#2f4152', soft: '#4a6276', rim: '#7d9bb0', edge: '#b9d2df', stone: '#8d9aa3', stoneMid: '#66737d', stoneDark: '#434e58', pale: '#d5e0e4', horn: '#c9a45c', hornDark: '#8a6a35', glow: '#8fe9ff', hot: '#eafcff', red: '#a8434a' };
const p = (d, fill, sw = 3.2, st = C.ink) => K.path(d, fill, sw, st);
const ln = (d, c = C.rim, w = 3) => K.path(d, 'none', w, c);
const colors = Object.values(C);

// A wing: an arm of two bones and the feathers that hang from it. a1, a2 in degrees, 0 is level, negative is up.
function wing(x, y, len, a1, a2, o = {}) {
    const e = [x + Math.cos(rad(a1)) * len * .42, y + Math.sin(rad(a1)) * len * .42], h = [e[0] + Math.cos(rad(a2)) * len * .36, e[1] + Math.sin(rad(a2)) * len * .36];
    const at = t => t < .5 ? [lerp(x, e[0], t * 2), lerp(y, e[1], t * 2)] : [lerp(e[0], h[0], t * 2 - 1), lerp(e[1], h[1], t * 2 - 1)];
    const hang = o.hang ?? 86, out = a2 + (o.out ?? 8); let s = '';
    for (const [n, l, w, c, r] of [[10, .62, .13, o.back || C.dark, null], [8, .42, .13, o.mid || C.mid, null], [7, .24, .12, o.front || C.soft, C.rim]])
        for (let i = 0; i < n; i++) { const t = i / (n - 1), q = at(t), a = lerp(hang, out, Math.pow(t, 1.25)); s += K.feather(q[0], q[1], len * l * (.72 + .34 * Math.sin(t * 2.6)), len * w, a, c, { rim: r, sw: 2.8 }); }
    return s + K.tube([[x, y], e, h], [len * .12, len * .09, len * .05], o.front || C.soft, 3) + (o.claw ? p(`M${f(h[0] - 5)} ${f(h[1])}q14 -20 22 -4q-8 2 -12 12Z`, C.horn, 2.6) : '');
}
const talon = (x, y, a, k = 1) => K.group([-24, 0, 24].map(d => K.group(p('M-5 0Q-7 18 0 32Q8 18 5 0Z', C.horn, 2.4), `rotate(${d})`)).join(''), `translate(${f(x)} ${f(y)}) rotate(${a}) scale(${k})`);

// GALE KITE, facing right. Its pivot is its middle: it never lands.
function kite(o) {
    const { a1 = -20, a2 = 8, tilt = 0, beak = 0, legs = 0, body = 0, glow = .3 } = o; let s = '';
    s += K.group(wing(-6, -10, 170, 180 - a1 - 8, 180 - a2 - 6, { hang: 94, out: -8, back: C.ink, mid: C.dark, front: C.mid }), '');
    for (const [d, l, c] of [[14, 120, C.dark], [-2, 138, C.mid], [-16, 118, C.dark]]) s += K.feather(-34, 6, l, 26, 172 + d + body, c, { rim: c === C.mid ? C.rim : null });
    s += ln(`M-150 ${f(-6 + body)}Q-186 ${f(10 + body)} -214 ${f(-8 + body * 2)}`, C.red, 7) + ln(`M-150 ${f(6 + body)}Q-180 ${f(26 + body)} -202 ${f(14 + body * 2)}`, C.red, 5);
    for (const d of [-9, 10]) s += K.tube([[d, 20], [d + 6 + legs * 16, 38 + legs * 14]], [9, 7], C.hornDark, 2.4) + talon(d + 6 + legs * 16, 38 + legs * 14, -10 - legs * 20, .6 + legs * .35);
    s += p(K.smooth([[-50, 0], [-26, -24], [16, -26], [46, -12], [40, 14], [4, 28], [-34, 20]], true), C.mid) + p(K.smooth([[-8, 24], [22, 14], [42, 2], [44, 12], [22, 28]], true), C.pale, 2.4);
    for (let i = 0; i < 4; i++) s += K.feather(-14 + i * 13, -14 + i * 2, 30, 14, 150, i % 2 ? C.soft : C.mid, { rim: C.rim, sw: 2.2 });
    s += wing(4, -14, 184, a1, a2, { claw: true, hang: 98, out: 6 });
    s += K.glow(62, -22, 30, C.glow, glow) + p(K.smooth([[34, -14], [40, -40], [64, -48], [84, -34], [82, -14], [58, -4]], true), C.soft) + K.feather(50, -42, 44, 13, 200, C.red, { sw: 2.4 }) + K.feather(58, -44, 34, 11, 214, C.red, { sw: 2.4 });
    s += p(`M78 -34Q104 -34 112 ${f(-14 - beak * 6)}Q96 -20 80 -20Z`, C.horn, 2.8) + (beak ? p(`M78 -18Q94 -12 98 ${f(-2 + beak * 8)}Q82 -6 74 -12Z`, C.hornDark, 2.6) : '') + p('M58 -32L76 -26L62 -22Z', C.hot, 2.2);
    return K.group(s, `rotate(${tilt})`);
}
const flap = (n, a, b, x = {}) => [...Array(n)].map((_, i) => { const t = Math.sin(i / n * 6.283); return { a1: lerp(a, b, (t + 1) / 2), a2: lerp(a, b, (Math.sin(i / n * 6.283 - .9) + 1) / 2) + 14, body: t * 4, ...x }; });
K.creature('GaleKite', kite, { glide: flap(6, -38, 18), call: [{ a1: -50, a2: -60, beak: .5, tilt: -14, glow: .6 }, { a1: -64, a2: -76, beak: 1, tilt: -20, glow: 1 }], swoop: [{ a1: 158, a2: 172, legs: 1, tilt: 8, glow: .8 }, { a1: 152, a2: 166, legs: 1, tilt: 8, glow: .8 }], tired: flap(4, -10, 40, { beak: .6, glow: .1 }) }, { w: 510, h: 460, x: 250, y: 240, cols: 6 }, colors, bg);

// STONE SENTINEL: a kneeling statue of a bird knight. Feet at the origin.
const slab = (pts, c = C.stone, sw = 3.6) => p(K.poly(pts), c, sw);
const arm = (x, y, a, b, k, c) => { const e = [x + Math.cos(rad(a)) * 62, y + Math.sin(rad(a)) * 62], h = [e[0] + Math.cos(rad(b)) * 58, e[1] + Math.sin(rad(b)) * 58]; return K.tube([[x, y], e], [40, 32], c, 3.6) + K.tube([e, h], [34, 44], c, 3.6) + slab([[h[0] - 26, h[1] - 20], [h[0] + 20, h[1] - 26], [h[0] + 30, h[1] + 14], [h[0] - 6, h[1] + 28], [h[0] - 30, h[1] + 12]], k); };
function sentinel(o) {
    const { up = 0, lean = 0, aL = 100, bL = 80, aR = 80, bR = 70, open = 0, eye = 0, head = 0, crack = 0 } = o, y = -lerp(70, 96, up); let s = '';
    s += slab([[-66, 0], [-58, -34], [-20, -40], [-14, 0]], C.stoneMid) + slab([[14, 0], [18, -44], [62, -36], [72, 0]], C.stoneMid);
    s += slab([[-52, -30], [-46, y], [-6, y - 8], [-12, -30]], C.stoneDark) + slab([[10, -30], [8, y - 8], [48, y], [60, -30]], C.stoneDark);
    let t = arm(-44, y - 92, aL + 90 - 90, bL, C.stoneMid, C.stoneDark);
    // The broken cape: slabs like feathers down its back.
    for (let i = 0; i < 5; i++) t += slab([[-74 - i * 5, y - 118 + i * 30], [-40, y - 128 + i * 30], [-44, y - 78 + i * 30], [-92 - i * 6, y - 62 + i * 30]], i % 2 ? C.stoneMid : C.stoneDark, 3.2);
    t += slab([[-58, y - 6], [-66, y - 100], [-34, y - 134], [34, y - 134], [66, y - 100], [54, y - 4], [0, y + 12]], C.stone) + ln(`M-54 ${y - 98}L-28 ${y - 126}L26 ${y - 126}`, C.pale, 6);
    for (let i = 0; i < 4; i++) t += ln(`M${-40 + i * 24} ${y - 26}l10 16l12 -16`, C.stoneDark, 4);
    if (open || crack) { const w = 6 + open * 30; t += K.glow(4, y - 74, 40 + open * 74, C.glow, .5 + open * .5) + p(`M4 ${y - 116}L${4 + w} ${y - 74}L4 ${y - 32}L${4 - w} ${y - 74}Z`, C.glow, 3.4) + p(`M4 ${y - 98}L${4 + w * .5} ${y - 74}L4 ${y - 50}L${4 - w * .5} ${y - 74}Z`, C.hot, 0, 'none'); }
    else t += ln(`M4 ${y - 112}l-7 24l10 20l-8 26`, C.stoneDark, 4);
    t += K.group(slab([[-34, 8], [-42, -34], [-16, -66], [22, -64], [42, -34], [36, 4]], C.stone) + slab([[16, -38], [82, -16], [30, 2]], C.stoneMid) + slab([[-20, -62], [-34, -112], [-2, -84], [8, -118], [24, -64]], C.stoneMid) + ln('M-34 -34L-13 -58L12 -58', C.pale, 5) + (eye ? K.glow(16, -36, 26, C.glow, eye) + p('M4 -42L28 -34L8 -29Z', C.hot, 2.4) : ln('M2 -36L28 -31', C.ink, 5)), `translate(8 ${f(y - 134)}) rotate(${head})`);
    t += arm(46, y - 96, aR, bR, C.stone, C.stoneMid);
    return s + K.group(t, `rotate(${lean} 0 ${f(y)})`);
}
const kneel = { up: 0, lean: 8, aL: 110, bL: 40, aR: 74, bR: 100, head: 16 };
K.creature('StoneSentinel', sentinel, {
    sleep: [kneel], wake: [{ ...kneel, eye: .3 }, { ...kneel, up: .4, eye: .7, head: 4, lean: 2, crack: 1 }, { up: 1, eye: 1, head: -8, lean: -4, crack: 1, aL: 130, aR: 50, bR: 60 }],
    idle: [0, 1, 2, 1].map(i => ({ up: 1 - i * .06, eye: .9, crack: 1, head: i, aR: 82 + i * 2 })), lift: [{ up: .8, eye: 1, crack: 1, aR: 40, bR: 20, lean: 6 }, { up: 1, eye: 1, crack: 1, aR: -20, bR: -50, aL: 200, bL: 250, lean: -4 }, { up: 1, eye: 1, crack: 1, aR: -62, bR: -84, aL: 240, bL: 268, lean: -10, head: -8 }],
    throw: [{ up: 1, eye: 1, crack: 1, aR: -10, bR: 10, lean: 12 }, { up: .8, eye: 1, crack: 1, aR: 50, bR: 60, lean: 18, head: 6 }], open: [{ up: .7, eye: .6, open: .5, lean: 4, aL: 140, aR: 40, bR: 60 }, { up: .6, eye: .4, open: 1, lean: -4, aL: 156, bL: 110, aR: 24, bR: 66, head: 14 }],
    raise: [{ up: 1, eye: 1, crack: 1, aR: -60, bR: -70, aL: 236, bL: 250 }, { up: 1.1, eye: 1, crack: 1, aR: -78, bR: -90, aL: 256, bL: 270, lean: -8 }], stamp: [{ up: .4, eye: 1, crack: 1, aR: 60, bR: 80, aL: 120, bL: 100, lean: 12 }, { up: .3, eye: 1, crack: 1, aR: 66, bR: 88, aL: 114, bL: 92, lean: 16, head: 6 }],
}, { w: 440, h: 440, x: 210, y: 420, cols: 6 }, colors, bg);

// HARPY MATRIARCH: crowned, bone-masked, wings far too large for any room. Feet at the origin.
function matriarch(o) {
    const { a1 = 60, a2 = 100, b1 = a1, b2 = a2, lean = 0, squat = 0, beak = 0, legs = 0, air = 0, neck = 0, eye = .7, tilt = 0, fall = 0 } = o, y = -112 + squat * 30 - air * 10; let s = '';
    s += wing(-20, y - 96, 330, 180 - b1, 180 - b2, { hang: 100, out: -10, back: C.ink, mid: C.dark, front: C.mid });
    for (const [d, l, c] of [[22, 170, C.ink], [8, 196, C.dark], [-8, 178, C.mid]]) s += K.feather(-34, y - 4, l, 40, 136 + d + air * 24, c, { rim: c === C.mid ? C.soft : null });
    for (const [d, c] of [[-22, C.hornDark], [20, C.horn]]) { const kx = d + 18 - legs * 6, ky = lerp((y - 10) * .5, y + 50, air), fx = d + legs * 36, fy = lerp(-6, y + 104, air); s += K.tube([[d, y - 14], [kx, ky], [fx, fy]], [36, 20, 13], c, 3.2) + talon(fx + 4, fy - 6, air ? -12 - legs * 30 : 0, air ? 1.35 : .8); }
    s += p(K.smooth([[-52, y + 8], [-62, y - 60], [-34, y - 124], [22, y - 132], [54, y - 88], [44, y - 20], [6, y + 24]], true), C.mid, 3.8);
    for (let r = 0; r < 4; r++) for (let i = 0; i < 4 - (r > 2); i++) s += K.feather(-28 + i * 22 + (r % 2) * 9, y - 104 + r * 26, 46, 24, 84 + i * 4, (r + i) % 2 ? C.soft : C.mid, { rim: r < 2 ? C.rim : null, sw: 2.6 });
    s += wing(14, y - 100, 350, a1, a2, { claw: true, hang: 84, out: 6 });
    // A collar of pale plumes, and the neck that comes out of it.
    const hx = 58 + neck * 60, hy = y - 196 + neck * 60;
    s += K.tube(K.bezier([6, y - 100], [12, y - 158], [hx - 44, hy + 40], [hx - 10, hy + 8]), [58, 34], C.soft, 3.6);
    for (let i = 0; i < 9; i++) s += K.feather(-34 + i * 11, y - 120 + Math.sin(i * .5) * 6, 62, 22, 128 - i * 13, i % 2 ? C.pale : C.edge, { sw: 2.6 });
    let h = ''; for (let i = 0; i < 6; i++) h += K.feather(-8 + i * 5, -34, 84 - Math.abs(i - 2) * 10, 17, 236 + i * 11, i % 2 ? C.red : C.mid, { rim: i % 2 ? null : C.rim, sw: 2.6 });
    h += p(K.smooth([[-34, 8], [-32, -28], [0, -46], [34, -32], [40, -4], [16, 20]], true), C.pale, 3.6) + p(`M28 -26Q80 -22 96 ${f(18 - beak * 6)}Q62 4 30 6Z`, C.horn, 3.4) + (beak ? p(`M22 8Q58 14 66 ${f(26 + beak * 18)}Q36 26 14 18Z`, C.hornDark, 3) : '');
    h += K.glow(14, -14, 34, C.glow, eye) + p('M0 -22L32 -12L6 -5Z', C.ink, 2.4) + p('M8 -17L25 -12L10 -9Z', C.hot, 0, 'none') + ln('M-26 -22Q-10 -38 14 -36', '#ffffff', 4) + ln('M-14 6l8 -14M-4 12l5 -12', C.stoneMid, 3);
    s += K.group(h, `translate(${f(hx)} ${f(hy)}) rotate(${tilt})`);
    return K.group(K.group(s, `rotate(${lean} 0 ${f(y)}) translate(0 ${f(fall)})`), 'scale(.8)');
}
const up = { a1: -58, a2: -78, b1: -50, b2: -70 }, fly = i => { const t = Math.sin(i / 6 * 6.283), u = Math.sin(i / 6 * 6.283 - .9); return { a1: -12 + t * 34, a2: 6 + u * 44, b1: -10 + t * 32, b2: 8 + u * 42, air: 1, fall: -t * 6 }; };
K.creature('HarpyMatriarch', matriarch, {
    idle: [0, 1, 2, 1].map(i => ({ a1: 118 + i * 2, a2: 152 + i * 2, b1: 70, b2: 34, squat: i * .05, neck: i * .02 })), fly: [0, 1, 2, 3, 4, 5].map(fly), tell: [{ ...up, air: 1, beak: .5, tilt: -10 }, { a1: -66, a2: -86, b1: -58, b2: -78, air: 1, beak: 1, eye: 1, tilt: -18 }],
    dive: [{ a1: 168, a2: 176, b1: 6, b2: 0, air: 1, legs: 1, lean: 22, neck: .7, eye: 1 }, { a1: 160, a2: 170, b1: 12, b2: 4, air: 1, legs: 1, lean: 22, neck: .7, eye: 1 }], tired: [0, 1, 2, 1].map(i => ({ a1: 126 + i * 2, a2: 146 + i * 2, b1: 40 + i * 2, b2: 34, squat: .8 + i * .1, neck: .7 + i * .05, beak: .5, eye: .2, tilt: 14 })),
    throw: [{ a1: -20, a2: 10, b1: -30, b2: -10, air: 1, beak: .4, eye: 1 }, { a1: 40, a2: 60, b1: 30, b2: 50, air: 1, lean: 8, eye: 1 }], beat: [0, 1, 2, 3].map(i => ({ a1: [-40, -10, 30, 0][i], a2: [-60, 0, 44, -20][i], b1: [-40, -10, 30, 0][i], b2: [-60, 0, 44, -20][i], squat: .4, neck: .3, beak: .6, eye: 1 })),
    fall: [{ ...up, a1: -76, a2: -88, b1: -72, b2: -84, air: 1, legs: 0, neck: .5, eye: 1, tilt: 30 }], cry: [{ a1: 10, a2: -20, b1: 10, b2: -20, beak: .5, eye: 1 }, { a1: -14, a2: -46, b1: -14, b2: -46, beak: 1, eye: 1, tilt: -22 }], stagger: [{ a1: 20, a2: 30, squat: .8, lean: -12, eye: .1, beak: 1 }, { a1: 134, a2: 150, b1: 36, b2: 28, squat: 1.2, neck: .9, tilt: 30, eye: 0, lean: 4 }],
    dead: [{ a1: 10, a2: 30, squat: .8, lean: -14, eye: .4, beak: 1, tilt: -20 }, { a1: 30, a2: 26, squat: 1.5, neck: .8, tilt: 34, eye: .1 }, { a1: 20, a2: 8, b1: 20, b2: 8, squat: 2.3, neck: 1.2, tilt: 44, eye: 0 }],
}, { w: 800, h: 620, x: 400, y: 560, cols: 5 }, colors, bg);

// SCENERY
const items = [], far = [], add = (name, w, h, draw, px = .5, py = 0) => items.push({ name, w, h, draw, px, py });
function plat(w, h, seed) { const r = K.rng(seed * 7 + 3); let s = ''; for (let i = 0; i < w / 34; i++) { const x = 22 + r() * (w - 44), l = 24 + r() * 60; s += slab([[x - 13, 50], [x + 13, 50], [x + 4 + r() * 6, 60 + l], [x - 5, 56 + l * .8]], i % 2 ? C.stoneDark : C.dark, 2.8); }
    s += slab([[4, 12], [w - 4, 12], [w - 14, 44], [w - 34, 66], [30, 66], [12, 42]], C.stoneMid, 4) + slab([[2, 6], [w - 2, 6], [w - 6, 30], [6, 30]], C.stone, 4) + ln(`M8 11H${w - 8}`, C.pale, 5); for (let x = 50; x < w - 24; x += 62) s += ln(`M${f(x + r() * 14)} 32l-6 26`, C.ink, 3); return s; }
for (const n of [4, 6, 9]) add('plat_' + n, n * 64 + 8, 150, (w, h) => plat(w, h, n), .5, 1 - 8 / 150);
add('post', 44, 256, (w, h) => p(`M8 -4H36V${h + 4}H8Z`, C.stoneMid, 3.4) + ln(`M14 -2V${h}`, C.stone, 5) + [0, 128].map(y => p(`M3 ${y + 40}H41V${y + 58}H3Z`, C.stoneDark, 3)).join(''), .5, .5);
add('chain', 26, 256, (w, h) => { let s = ''; for (let y = 0; y < h; y += 16) s += p(`M7 ${y}L19 ${y + 16}M19 ${y}L7 ${y + 16}`, 'none', 7) + ln(`M7 ${y}L19 ${y + 16}`, C.horn, 3.4) + ln(`M19 ${y}L7 ${y + 16}`, C.hornDark, 3.4); return s; }, .5, .5);
add('gate', 120, 400, (w, h) => { let s = ''; for (const x of [22, 60, 98]) s += p(`M${x - 11} ${h}V44L${x} 6L${x + 11} 44V${h}Z`, C.stoneMid, 4) + ln(`M${x - 5} ${h}V48`, C.pale, 4); for (const y of [90, 220, 350]) s += p(`M4 ${y}H${w - 4}V${y + 22}H4Z`, C.hornDark, 4); return s; });
add('lamp', 120, 280, (w, h) => p(`M54 ${h}L57 84H63L66 ${h}Z`, C.stoneMid, 3.4) + p(`M28 ${h}Q60 ${h - 30} 92 ${h}Z`, C.stoneDark, 3.4) + K.glow(60, 52, 56, C.glow, .9) + p('M60 12L82 52L60 92L38 52Z', C.glow, 3.6) + p('M60 28L70 52L60 76L50 52Z', C.hot, 0, 'none') + p('M36 62Q60 102 84 62L76 88Q60 104 44 88Z', C.hornDark, 3.2));
add('banner', 130, 340, (w, h) => p(`M4 6H${w - 4}V20H4Z`, C.hornDark, 3.4) + p(`M16 18H${w - 16}Q${w - 8} 160 ${w - 22} 300L${w * .62} 262L${w * .48} 330L${w * .34} 256L20 288Q6 150 16 18Z`, C.red, 3.6) + ln('M28 30Q22 150 30 250', '#c96a6c', 5) + p('M65 76L88 120L65 164L42 120Z', C.pale, 3) + ln('M65 100V140M52 120H78', C.red, 5), .5, 1);
add('column', 170, 620, (w, h) => { const s = slab([[30, h], [34, 60], [70, 26], [96, 74], [134, 40], [142, h]], C.stoneMid, 4) + slab([[10, h], [14, h - 46], [158, h - 46], [164, h]], C.stone, 4); return s + [56, 84, 112].map(x => ln(`M${x} 100V${h - 50}`, C.stoneDark, 7)).join('') + ln(`M40 96V${h - 52}`, C.pale, 5) + ln('M120 210l-22 40l14 30l-26 44', C.ink, 4); });
add('column_low', 200, 230, (w, h) => slab([[36, h], [40, 70], [80, 96], [104, 40], [150, 84], [154, h]], C.stoneMid, 4) + slab([[14, h], [18, h - 40], [178, h - 40], [184, h]], C.stone, 4) + ln(`M48 90V${h - 44}`, C.pale, 5) + [74, 100, 126].map(x => ln(`M${x} 120V${h - 44}`, C.stoneDark, 7)).join(''));
add('arch', 620, 520, (w, h) => p(`M20 ${h}V210Q30 20 310 14Q590 20 600 210V${h}H520V230Q510 100 310 96Q110 100 100 230V${h}Z`, C.stoneMid, 5) + ln(`M34 ${h}V210Q46 40 300 28`, C.pale, 6) + [...Array(9)].map((_, i) => { const a = Math.PI * (1 + (i + .5) / 9), x = 310 + Math.cos(a) * 250, y = 226 + Math.sin(a) * 172; return ln(`M${f(x)} ${f(y)}L${f(310 + Math.cos(a) * 208)} ${f(230 + Math.sin(a) * 134)}`, C.ink, 4); }).join('') + slab([[280, 6], [340, 6], [330, 108], [290, 108]], C.stone, 4));
add('knight', 260, 460, (w, h) => K.group(sentinel({ ...kneel, up: .7, lean: 2 }), 'translate(120 446) scale(1.05)') + p(`M12 ${h}V${h - 22}H${w - 12}V${h}Z`, C.stoneDark, 4));
add('vane', 200, 420, (w, h) => p(`M94 ${h}V60H106V${h}Z`, C.stoneMid, 3.4) + p('M20 92L150 78L186 96L150 112L20 104L40 98Z', C.hornDark, 3.4) + p('M86 74Q70 30 112 18Q140 22 134 48L160 56L132 64Q124 84 98 80Z', C.horn, 3.4) + p('M20 98L-2 70L46 88Z', C.red, 3));
add('nest', 320, 130, (w, h) => { const r = K.rng(5); let s = ''; for (let i = 0; i < 46; i++) { const x = 20 + r() * 240, y = h - 12 - r() * 60 * Math.sin(x / 300 * 3.1); s += ln(`M${f(x)} ${f(y)}l${f(30 + r() * 44)} ${f((r() - .5) * 34)}`, C.ink, 9) + ln(`M${f(x)} ${f(y)}l${f(30 + r() * 44)} ${f((r() - .5) * 34)}`, i % 3 ? '#5b5247' : '#8b7d68', 5); } return `<ellipse cx="130" cy="46" rx="26" ry="34" fill="${C.pale}" stroke="${C.ink}" stroke-width="3.4"/><ellipse cx="186" cy="50" rx="25" ry="32" fill="${C.edge}" stroke="${C.ink}" stroke-width="3.4"/>` + s; });
add('spikes', 256, 90, (w, h) => { const r = K.rng(9); let s = ''; for (let x = 6; x < w; x += 25) { const l = 40 + r() * 40; s += slab([[x - 4, h], [x + 8 + r() * 6, h - l], [x + 22, h]], x % 2 ? C.pale : C.stone, 3); } return s; });
add('feather', 130, 44, (w, h) => K.glow(70, 22, 40, C.glow, .5) + K.feather(4, 22, 122, 24, 0, C.pale, { rim: C.glow, sw: 3 }), .5, .5);
add('stone', 120, 110, (w, h) => slab([[14, 50], [36, 12], [80, 8], [110, 44], [96, 90], [44, 102]], C.stone, 4) + ln('M30 48L46 24L78 20', C.pale, 5) + ln('M62 34l10 24l-16 20', C.ink, 3.4), .5, .5);
add('shock', 150, 110, (w, h) => K.glow(76, 66, 44, C.glow, .7) + [[36, 40, -60], [62, 74, -70], [92, 90, -80], [118, 54, -58]].map(([x, l, a]) => K.feather(x, h, l, 24, a, C.edge, { rim: C.hot, sw: 3 })).join(''));
add('puff', 128, 128, (w, h) => K.glow(64, 64, 62, '#ffffff', .9), .5, .5);
add('rubble', 260, 100, (w, h) => { const r = K.rng(4); let s = ''; for (let i = 0; i < 9; i++) { const x = 34 + i * 24, q = 14 + r() * 26; s += slab([[x - q, h], [x - q * .8, h - q], [x, h - q * 1.6], [x + q * .8, h - q * .9], [x + q, h]], i % 2 ? C.stone : C.stoneMid, 3.4); } return s; });
K.pack(items, 2040, 'SpiresScenery', colors, bg);
// Far towers, broken at the top, their bridges ending in air. White: the builder gives the colour.
function towers(w, h, seed, n) { const r = K.rng(seed), q = d => `<path d="${d}" fill="#fff"/>`; let s = '';
    for (let i = 0; i < n; i++) { const x = w * (.05 + .88 * (i + r() * .5) / n), t = h * (.04 + r() * .42), k = 26 + r() * 46; s += q(`M${f(x - k)} ${h}L${f(x - k * .7)} ${f(t + 60)}L${f(x - k * .8)} ${f(t + 20)}L${f(x - k * .2)} ${f(t + 46 * r())}L${f(x + k * .1)} ${f(t)}L${f(x + k * .4)} ${f(t + 50)}L${f(x + k * .75)} ${f(t + 34)}L${f(x + k)} ${h}Z`); if (r() > .45) { const y = t + 90 + r() * 200, l = 70 + r() * 130, d = r() > .5 ? 1 : -1; s += q(`M${f(x)} ${f(y)}H${f(Math.max(4, Math.min(w - 4, x + d * l)))}l${d * -14} 14l${d * -30} 4L${f(x)} ${f(y + 60)}Z`); } } return s + q(`M0 ${h}V${h * .86}Q${w * .25} ${h * .8} ${w * .5} ${h * .86}T${w} ${h * .86}V${h}Z`); }
[[1, 9], [2, 7], [3, 5]].forEach(([i, n]) => far.push({ name: 'towers_' + i, w: 1400, h: 760, draw: (w, h) => towers(w, h, i * 31, n), px: .5, py: .5 }));
K.pack(far, 1440, 'SpiresFar', [], bg);
