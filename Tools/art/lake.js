// The Mirror Lake: silver sand, still water, glass and drowned steel. Creatures, scenery, far things.
//   bash Tools/art/draw.sh Tools/art/lake.js Assets/Sprites/MirrorLake
//   Glass Crane: how long is its neck?   Drowned Knight: can you get him to drop the shield?
const K = require('./kit'); const { f, lerp, rad } = K, bg = process.argv[2] || 'transparent';
const C = { ink: '#0a1118', dark: '#18252f', mid: '#2a3d4a', soft: '#456070', rim: '#7fa3b0', edge: '#bfe2e6', white: '#eefafa', glass: '#9fd0d6', glassMid: '#5f929e', glassDark: '#34596a', steel: '#6f8593', steelDark: '#40525f', weed: '#2f5a50', weedRim: '#5d917c', rust: '#7a5140', gold: '#c9b27a', red: '#7c3349', glow: '#c9f7f9' };
const p = (d, fill, sw = 3.2, st = C.ink) => K.path(d, fill, sw, st), ln = (d, c = C.rim, w = 3) => K.path(d, 'none', w, c), colors = Object.values(C), poly = (pts, c, sw = 3.4) => p(K.poly(pts), c, sw), T = (s, tf) => K.group(s, tf);
const at = (x, y, a, l) => [x + Math.cos(rad(a)) * l, y + Math.sin(rad(a)) * l];

// GLASS CRANE. Feet at the origin. neck: list of three angles, long: how far it goes.
function crane(o) {
    const { step = 0, body = 0, neck = [-70, -110, -40], long = 1, beak = 0, wing = 0, legs = 1, tilt = 0, shine = .4 } = o; let s = ''; const y = -132 * lerp(.72, 1, legs) + body;
    for (const d of [-1, 1]) { const hip = [d * 9 - 8, y + 18], foot = [d * 9 + d * step * 26 - 4, legs < .9 ? -20 : 0], knee = [lerp(hip[0], foot[0], .5) - 12 - d * step * 6, lerp(hip[1], foot[1], .5)]; s += ln(`M${f(hip[0])} ${f(hip[1])}L${f(knee[0])} ${f(knee[1])}L${f(foot[0])} ${f(foot[1] - 3)}M${f(foot[0] - 8)} ${f(foot[1] - 2)}h26`, C.ink, 9) + ln(`M${f(hip[0])} ${f(hip[1])}L${f(knee[0])} ${f(knee[1])}L${f(foot[0])} ${f(foot[1] - 3)}M${f(foot[0] - 8)} ${f(foot[1] - 2)}h26`, d < 0 ? C.glassDark : C.glassMid, 4.4); }
    let t = K.glow(0, y, 80, C.glow, shine * .6);
    const wingAt = (k, c1, c2) => [0, 1, 2, 3].map(i => T(poly([[0, -8], [84 - i * 10, -4 + i * 4], [98 - i * 12, 6 + i * 3], [60 - i * 6, 14 + i * 4], [0, 12]], i % 2 ? c1 : c2, 2.8), `translate(8 ${f(y - 14)}) rotate(${f(172 - i * 9 + wing * (58 + i * 14) * k)})`)).join('');
    t += wingAt(1.15, C.glassDark, C.mid);
    t += poly([[-66, y + 4], [-34, y - 26], [14, y - 34], [44, y - 18], [40, y + 8], [8, y + 26], [-34, y + 20]], C.glassMid) + poly([[-34, y - 26], [14, y - 34], [4, y - 6]], C.glass, 2.2) + poly([[14, y - 34], [44, y - 18], [40, y + 8], [4, y - 6]], C.edge, 2.2) + poly([[-34, y + 20], [4, y - 6], [8, y + 26]], C.glassDark, 2.2);
    let q = [34, y - 14]; const pts = [q], L = [52, 50, 44]; neck.forEach((a, i) => { q = at(q[0], q[1], a, L[i] * long); pts.push(q); });
    t += K.tube(pts, [22, 14, 11, 12], C.glass, 3) + ln('M' + pts.map(v => `${f(v[0] - 2)} ${f(v[1] - 3)}`).join('L'), C.white, 3);
    const h = (o.look ?? 6);
    t += T(poly([[-18, -2], [-8, -17], [14, -15], [24, -3], [12, 10], [-10, 9]], C.edge, 3) + poly([[-8, -17], [14, -15], [0, -4]], C.white, 1.8) + poly([[-14, -10], [-46, -20], [-24, -2]], C.red, 2.6) + poly([[20, -9], [96, 3], [22, 2]], C.gold, 2.8) + (beak ? poly([[20, 2], [84, 8 + beak * 16], [16, 9]], C.gold, 2.6) : '') + `<circle cx="8" cy="-5" r="4" fill="${C.ink}"/>`, `translate(${f(q[0])} ${f(q[1])}) rotate(${h})`);
    t += wingAt(1, C.glassMid, C.glass);
    return T(s + t, `rotate(${tilt})`);
}
K.creature('GlassCrane', crane, {
    idle: [0, 1, 2, 1].map(i => ({ body: i * 1.5, neck: [-72 - i, -108, -44 + i] })), walk: [0, 1, 2, 3].map(i => ({ step: Math.sin(i * 1.571), body: Math.abs(i - 2) * 2, neck: [-66 + (i % 2) * 6, -100, -36] })),
    hop: [{ legs: .6, wing: .5, neck: [-80, -120, -50] }, { legs: .75, wing: 1, neck: [-60, -100, -30] }], draw: [{ neck: [-104, -168, -128], look: 10, body: 4, shine: .8 }, { neck: [-126, 172, -150], look: 14, body: 8, tilt: -4, shine: 1.2 }],
    stab: [{ neck: [-6, 8, 14], long: 1.7, look: 12, beak: .6, tilt: 3, shine: 1 }, { neck: [2, 16, 22], long: 2.05, look: 20, tilt: 5, shine: 1 }], stuck: [0, 1].map(i => ({ neck: [8, 22, 30], long: 2.0, look: 30 + i * 3, tilt: 5, wing: i * .12, body: i * 2 }))
}, { w: 720, h: 400, x: 190, y: 340, cols: 4 }, colors, bg);

// A body in a coat, used by both knights. Faces right, feet at the origin.
const limb = (a, b, c, w, col) => K.tube([a, b, c], w, col, 3.2);
function legs(hy, a, b, c1, c2) { return [[-10, a, c1], [10, b, c2]].map(([x, d, c]) => { const foot = [x + d * 40, -Math.max(0, Math.abs(d) - .5) * 16 - 4], knee = [lerp(x, foot[0], .5) + 9, lerp(hy, foot[1], .5)]; return limb([x, hy], knee, foot, [24, 20, 15], c) + p(`M${f(foot[0] - 11)} ${f(foot[1] + 4)}q0 -14 13 -13q15 3 21 13Z`, c, 3); }).join(''); }

// DROWNED KNIGHT.
function drowned(o) {
    const { a = 0, b = 0, lean = 0, shield = 1, sx = 46, sy = -112, sa = 0, lance = -12, lx = 20, ly = -120, head = 0, squeeze = 1, body = 0, drip = 0 } = o, hy = -74 + body; let t = '';
    const shaft = T(p('M-104 -4L150 -5L228 0L150 5L-104 4Z', C.steel, 3) + poly([[118, -13], [138, -6], [138, 6], [118, 13]], C.steelDark, 2.8) + ln('M-96 -1H146', C.edge, 2.4) + ln('M-60 5q-6 20 2 32M-38 5q4 14 -2 24', C.weed, 5), `translate(${lx} ${ly + body}) rotate(${lance})`);
    t += p(`M-34 -196Q-72 -130 ${f(-78 - drip * 5)} -26L-58 -40L-46 -16L-26 -40L-4 -26L6 -70Z`, C.weed, 3.4) + ln(`M-42 -170Q-62 -110 -62 -56`, C.weedRim, 4);
    t += limb([-18, -174], [-2, -140], [lx, ly], [30, 24, 18], C.steelDark) + shaft;
    t += p(K.smooth([[-36, hy + 14], [-42, -132], [-34, -184], [0, -198], [34, -184], [40, -132], [34, hy + 14], [0, hy + 22]], true), C.steelDark, 3.6) + p(K.smooth([[-28, -130], [-26, -178], [2, -190], [30, -176], [32, -130], [2, -118]], true), C.steel, 3) + ln('M-20 -174Q-24 -150 -18 -134', C.edge, 5) + ln('M-30 -112H34M-28 -98H33', C.ink, 3.4);
    for (let i = 0; i < 4; i++) t += poly([[-34 + i * 17, hy - 8], [-17 + i * 17, hy - 8], [-18 + i * 17, hy + 24], [-27 + i * 17, hy + 32], [-36 + i * 17, hy + 22]], i % 2 ? C.steel : C.steelDark, 2.8);
    t += T(p(K.smooth([[-28, 12], [-32, -24], [-6, -50], [24, -42], [36, -14], [28, 14], [0, 20]], true), C.steel, 3.6) + p('M20 -26L78 -4L30 10Z', C.steelDark, 3.2) + p('M4 -20L40 -14L38 -8L4 -11Z', C.ink, 0, 'none') + K.glow(24, -14, 20, C.glow, .9) + ln('M14 -15h16', C.white, 4) + ln('M-22 -14Q-20 -34 -2 -42', C.edge, 5) + p('M-8 -46Q-44 -84 -74 -52Q-46 -56 -26 -28Z', C.weed, 3) + p('M-4 18q-6 20 2 34q6 -14 6 -34Z', C.weed, 2.4), `translate(${f(6 + head * 10)} ${f(-206 + Math.abs(head) * 8)}) rotate(${f(head * 22)})`);
    const sh = T(p(K.smooth([[-34, -66], [0, -78], [34, -66], [36, 0], [18, 48], [0, 70], [-18, 48], [-36, 0]], true), C.steelDark, 4) + p(K.smooth([[-23, -52], [0, -61], [23, -52], [24, 0], [12, 36], [0, 52], [-12, 36], [-24, 0]], true), C.soft, 3) + p('M0 -40Q20 -14 6 4L16 22L0 40L-14 18L-4 2Q-18 -16 0 -40Z', C.edge, 2.6) + `<circle cx="-17" cy="-34" r="7" fill="${C.weedRim}"/><circle cx="18" cy="20" r="9" fill="${C.rust}"/><circle cx="12" cy="29" r="6" fill="${C.weedRim}"/>`, `translate(${sx} ${sy + body}) rotate(${sa})`);
    t += limb([20, -172], [lerp(20, sx, .4) + 8, lerp(-172, sy, .6) + 12], [sx, sy + body], [30, 24, 16], C.steel) + sh;
    return legs(hy, a, b, C.steelDark, C.steel) + T(t, `rotate(${lean} 0 ${hy}) scale(${squeeze} 1)`);
}
K.creature('DrownedKnight', drowned, {
    walk: [0, 1, 2, 3].map(i => ({ a: Math.sin(i * 1.571) * .7, b: -Math.sin(i * 1.571) * .7, body: (i % 2) * 3, drip: i, lance: -14 })), turn: [{ squeeze: .7, sa: 6 }, { squeeze: .35, sa: 10 }],
    draw: [{ a: -.5, b: .3, lean: -6, lance: -4, lx: -14, ly: -130 }, { a: -.9, b: .5, lean: -12, lance: 2, lx: -44, ly: -132, body: 8, sx: 50 }], charge: [{ a: -1.1, b: 1, lean: 16, lance: -14, lx: 40, ly: -132, sx: 40, body: 8 }, { a: -.8, b: 1.2, lean: 18, lance: -16, lx: 44, ly: -130, sx: 42, body: 10 }],
    spent: [0, 1, 2, 1].map(i => ({ a: -.4, b: .7, lean: 20 + i, lance: 34, lx: 34, ly: -88, sx: -46, sy: -92, sa: -36, head: .7, body: 12 + i }))
}, { w: 560, h: 360, x: 220, y: 335, cols: 4 }, colors, bg);

// THE MIRROR KNIGHT: the player's own shape, silver where he is black, twice as tall. Feet at the origin.
function mirror(o) {
    const { a = 0, b = 0, lean = 0, arm = [40, -120], blade = -40, off = [-40, -120], cape = 0, head = 0, hy = -84, lift = 0, glow = .5, crack = 0, low = 0 } = o; let t = '';
    const sword = T(p('M-26 -5H0V5H-26Z', C.dark, 2.6) + p('M-2 -17Q10 0 -2 17L8 12L10 -12Z', C.steel, 2.8) + p('M8 -10L120 -11Q168 -8 204 8Q150 12 8 9Z', C.white, 3.2) + ln('M14 2L150 3', C.rim, 3) + K.glow(100, 0, 60, C.glow, glow * .5), `translate(${arm[0]} ${arm[1]}) rotate(${blade})`);
    for (let i = 0; i < 6; i++) t += K.feather(-26 + i * 7, -196 + i * 8, 176 - i * 8, 34, 116 - i * 7 + cape * (58 - i * 5), i % 2 ? C.edge : C.rim, { rim: i % 2 ? C.white : null, sw: 3 });
    t += limb([-20, -188], [lerp(-20, off[0], .5) - 10, lerp(-188, off[1], .5) + 6], off, [26, 20, 12], C.rim);
    t += p(K.smooth([[-30, hy + 10], [-36, -140], [-28, -194], [0, -206], [30, -194], [34, -140], [28, hy + 10], [0, hy + 16]], true), C.edge, 3.6) + p(K.smooth([[-20, -140], [-18, -184], [6, -194], [26, -180], [26, -136], [6, -124]], true), C.white, 2.6) + ln('M-26 -116H31M-24 -104H30', C.rim, 4);
    for (let i = 0; i < 5; i++) t += K.feather(-26 + i * 13, hy - 4, 52, 20, 108 - i * 9, i % 2 ? C.edge : C.glass, { sw: 2.8 });
    t += K.glow(8, -238, 78, C.glow, glow * .7);
    t += T(p(K.smooth([[-34, 16], [-42, -22], [-16, -56], [24, -52], [42, -20], [34, 14], [0, 26]], true), C.white, 3.6) + p('M-24 -44Q-58 -66 -78 -48Q-54 -44 -36 -20Z', C.edge, 3) + p('M-10 -54Q-30 -90 -60 -92Q-40 -70 -28 -44Z', C.white, 3) + p('M6 -54Q2 -88 -20 -104Q-14 -76 -12 -54Z', C.edge, 3) + p(K.smooth([[-8, 8], [-6, -26], [20, -34], [38, -14], [32, 10], [10, 16]], true), C.dark, 3) + p('M32 -12L74 2L32 12Z', C.steel, 3) + [4, 24].map(x => `<ellipse cx="${x}" cy="-9" rx="6" ry="9" fill="${C.white}"/>`).join('') + (crack ? ln('M-30 -36L-14 -16L-24 2L-10 16M8 -50L2 -34', C.glassDark, 4) : ''), `translate(${f(4 + head * 14)} ${f(-222 + Math.abs(head) * 12)}) rotate(${f(head * 24)})`);
    for (let i = 0; i < 6; i++) t += K.feather(-28 + i * 11, -204 + Math.abs(i - 2.5) * 2, 40, 18, 124 - i * 13, i % 2 ? C.white : C.edge, { sw: 2.8 });
    if (crack) t += ln('M-14 -184L4 -160L-8 -140L12 -118M20 -176L10 -160', C.glassDark, 4.4);
    t += sword + limb([22, -186], [lerp(22, arm[0], .5) + 4, lerp(-186, arm[1], .5) + 12], arm, [28, 22, 13], C.edge);
    return T(legs(hy, a, b, C.rim, C.glass) + T(t, `rotate(${lean} 0 ${hy})`), `translate(0 ${f(low - lift)})`);
}
const down = { arm: [46, -112], blade: 52 };
K.creature('MirrorKnight', mirror, {
    idle: [0, 1, 2, 1].map(i => ({ ...down, blade: 52 + i, cape: i * .03, arm: [46, -112 + i * 2] })), run: [0, 1, 2, 3, 4, 5].map(i => ({ a: Math.sin(i * 1.047) * 1.1, b: -Math.sin(i * 1.047) * 1.1, lean: 12, arm: [30, -118], blade: 156, cape: .6 + (i % 2) * .08, off: [-34 + Math.sin(i) * 20, -128] })),
    draw: [{ a: -.4, b: .4, lean: -4, arm: [-10, -196], blade: -120, cape: .1 }, { a: -.6, b: .6, lean: -10, arm: [-26, -204], blade: -150, cape: .2, glow: 1 }], cut: [{ a: -.8, b: 1, lean: 12, arm: [74, -160], blade: -14, cape: .7, glow: 1 }, { a: -.8, b: 1.1, lean: 20, arm: [70, -110], blade: 44, cape: .8, glow: .8 }],
    spent: [0, 1, 2, 1].map(i => ({ a: -.5, b: .7, lean: 18 + i, arm: [54, -82 + i], blade: 64, head: .7, cape: .05, hy: -74 })), aim: [{ a: -.6, b: .6, lean: 4, arm: [-8, -150], blade: 0, cape: .3, glow: .8, hy: -76 }, { a: -1, b: .8, lean: 12, arm: [-24, -140], blade: 2, cape: .5, glow: 1.3, hy: -66 }],
    dash: [0, 1].map(i => ({ a: -1.4, b: .9, lean: 40, arm: [72, -164], blade: -40, cape: 1 + i * .08, glow: 1.4, off: [-60, -150], hy: -70 })), crouch: [{ a: -.5, b: .5, hy: -58, lean: 16, arm: [20, -90], blade: 150, cape: .1, low: 0 }, { a: -.7, b: .7, hy: -46, lean: 24, arm: [10, -80], blade: 160, cape: .1 }],
    air: [0, 1].map(i => ({ a: -.6, b: .3, lean: -4, arm: [56, -176], blade: 70, cape: .95 + i * .1, glow: 1.1, lift: 12 })), land: [{ a: -1, b: .9, hy: -52, lean: 26, arm: [58, -100], blade: 80, cape: .9, glow: 1.4 }, { a: -.9, b: .8, hy: -56, lean: 22, arm: [56, -96], blade: 78, cape: .4 }],
    cry: [{ ...down, lean: -6, head: -.4, cape: .5, off: [-70, -170], glow: 1 }, { arm: [70, -200], blade: -60, off: [-78, -190], lean: -8, head: -.7, cape: .8, glow: 1.4 }], stagger: [{ a: -.6, b: .3, lean: -16, head: -.8, arm: [60, -170], blade: -10, cape: .5, crack: 1 }, { a: -.4, b: .7, lean: 26, head: .9, arm: [56, -76], blade: 70, hy: -60, crack: 1 }],
    dead: [{ a: -.5, b: .7, lean: 28, head: .9, arm: [56, -70], blade: 72, hy: -56, crack: 1 }, { a: -.9, b: .7, lean: 40, head: 1, arm: [50, -60], blade: 80, hy: -40, crack: 1, glow: 1 }, { a: -1, b: .8, lean: 62, head: 1.2, arm: [40, -56], blade: 20, hy: -30, crack: 1, glow: .2 }]
}, { w: 620, h: 520, x: 270, y: 440, cols: 6 }, colors, bg);

const items = [], far = [], add = (name, w, h, draw, px = .5, py = 0) => items.push({ name, w, h, draw, px, py }), r = K.rng(31);
const reed = (x, h, y, c = C.soft, k = 1) => ln(`M${f(x)} ${y}Q${f(x + 6 * k)} ${f(y - h * .6)} ${f(x + 18 * k)} ${f(y - h)}`, C.ink, 8) + ln(`M${f(x)} ${y}Q${f(x + 6 * k)} ${f(y - h * .6)} ${f(x + 18 * k)} ${f(y - h)}`, c, 4);
for (const n of [4, 6, 9]) {
    add('plat_' + n, n * 64, 96, (w, h) => { let s = ''; for (let x = 14; x < w - 40; x += 52) s += p(`M${x} 26l${8 + r() * 8} ${26 + r() * 34}l${18 + r() * 8} ${-(20 + r() * 30)}Z`, C.steelDark, 3); s += poly([[4, 8], [w - 4, 6], [w - 12, 30], [w * .6, 38], [w * .3, 34], [14, 30]], C.soft, 4) + ln(`M8 11H${w - 8}`, C.edge, 6); for (let x = 40; x < w - 20; x += 84) s += ln(`M${x} 18l12 14`, C.steelDark, 3); return s; }, .5, 1 - 7 / 96);
    add('mirror_' + n, n * 64, 70, (w, h) => K.glow(w / 2, 20, 60, C.glow, .5) + poly([[2, 6], [w - 2, 6], [w - 26, 30], [w * .62, 44], [w * .4, 32], [w * .22, 46], [24, 28]], C.glass, 3, C.white) + poly([[2, 6], [w * .3, 6], [w * .22, 46], [24, 28]], C.edge, 2) + poly([[w * .5, 6], [w * .74, 6], [w * .62, 44]], C.white, 2) + ln(`M4 7H${w - 4}`, C.white, 6), .5, 1 - 6 / 70);
}
add('post', 40, 128, (w, h) => p(`M10 -6L13 ${h + 6}H27L30 -6Z`, C.steelDark, 4) + ln(`M16 0L17 ${h}`, C.rim, 4) + p(`M6 58h28v10h-28Z`, C.weed, 2.6));
add('chain', 24, 128, () => [0, 1, 2, 3].map(i => `<ellipse cx="12" cy="${16 + i * 32}" rx="${i % 2 ? 3 : 7}" ry="19" fill="none" stroke="${C.ink}" stroke-width="7"/><ellipse cx="12" cy="${16 + i * 32}" rx="${i % 2 ? 3 : 7}" ry="19" fill="none" stroke="${C.steel}" stroke-width="3.6"/>`).join(''));
add('gate', 120, 384, (w, h) => { let s = ''; for (const x of [20, 60, 100]) s += poly([[x - 12, h], [x - 14, 60], [x, 6], [x + 14, 50], [x + 12, h]], C.glassMid, 4) + poly([[x - 12, h], [x - 14, 60], [x, 6], [x - 2, h]], C.glass, 2.4); return s + p(`M4 220H${w - 4}v16H4Z`, C.steelDark, 3.4); });
add('lamp', 110, 260, (w, h) => p(`M50 ${h}V96H60V${h}Z`, C.steelDark, 3.4) + p(`M30 ${h}Q55 ${h - 24} 80 ${h}Z`, C.steelDark, 3.4) + ln('M55 96V52Q55 20 82 22', C.ink, 10) + ln('M55 96V52Q55 20 82 22', C.steel, 5) + K.glow(82, 56, 50, C.glow, 1) + poly([[82, 26], [98, 50], [82, 82], [66, 50]], C.white, 3.2) + poly([[82, 26], [98, 50], [82, 54]], C.edge, 1.6));
add('reeds', 190, 210, (w, h) => { let s = ''; for (let i = 0; i < 13; i++) { const x = 14 + i * 12 + r() * 6, l = 80 + r() * 110; s += reed(x, l, h, [C.soft, C.weed, C.rim][i % 3]); if (i % 4 === 1) s += T(p('M-5 0Q-6 -16 0 -30Q7 -16 5 0Z', C.mid, 2.8), `translate(${f(x + 17)} ${f(h - l + 6)}) rotate(12)`); } return s; });
add('sword', 90, 220, (w, h) => T(p('M-9 0L-7 -150H7L9 0Z', C.steel, 3.4) + ln('M-2 -10V-140', C.edge, 3) + p('M-30 -160H30V-148H-30Z', C.steelDark, 3.2) + p('M-6 -200H6V-160H-6Z', C.rust, 3) + ln('M10 -152q16 24 4 52', C.weedRim, 5), `translate(${w * .44} ${h + 6}) rotate(9)`));
add('knight', 190, 260, (w, h) => p(`M20 ${h}Q26 ${h - 46} 60 ${h - 54}H130Q168 ${h - 44} 172 ${h}Z`, C.steelDark, 4) + p(K.smooth([[56, h - 40], [50, 130], [72, 84], [112, 84], [136, 132], [130, h - 40]], true), C.soft, 4) + p(K.smooth([[70, 78], [66, 44], [92, 18], [122, 28], [130, 60], [116, 84]], true), C.steel, 4) + p('M120 44L168 60L124 76Z', C.steelDark, 3.4) + ln('M94 54H128', C.ink, 7) + ln('M74 60Q74 38 94 28', C.edge, 5) + p(`M50 130Q28 170 44 ${h - 30}L64 ${h - 50}Z`, C.weed, 3) + ln(`M96 120V${h - 62}M74 ${h - 76}h48`, C.steelDark, 5));
add('boat', 420, 150, (w, h) => p(`M10 40Q40 ${h - 4} 130 ${h}H290Q380 ${h - 6} 412 26L380 44Q210 74 40 52Z`, C.steelDark, 4) + p('M10 40Q210 78 412 26L402 44Q210 98 20 58Z', C.soft, 3.6) + ln('M40 88Q210 122 376 80M70 118Q210 138 340 112', C.ink, 4) + p('M150 66L262 8L270 18L166 76Z', C.steel, 3.4) + ln('M34 50Q50 80 44 104M62 60Q74 84 66 112', C.weedRim, 6));
add('column', 150, 420, (w, h) => p(`M34 ${h}V60L52 30L70 52L92 14L116 44V${h}Z`, C.soft, 4) + [58, 78, 98].map(x => ln(`M${x} 74V${h - 40}`, C.steelDark, 5)).join('') + ln(`M42 70V${h - 30}`, C.edge, 5) + p(`M18 ${h}V${h - 30}H132V${h}Z`, C.steelDark, 4) + p(`M34 ${h * .5}q30 26 82 8v26q-46 14 -82 -8Z`, C.weed, 3));
add('column_low', 170, 150, (w, h) => p(`M34 ${h}V62L66 40L92 66L116 30L130 48V${h}Z`, C.soft, 4) + ln(`M44 72V${h - 30}`, C.edge, 5) + p(`M16 ${h}V${h - 28}H146V${h}Z`, C.steelDark, 4));
add('arch', 460, 500, (w, h) => p(`M0 ${h}V190Q20 8 ${w / 2 - 20} 6L${w / 2 + 6} 40L${w / 2 + 26} 8Q${w - 20} 14 ${w} 200V${h}H${w - 66}V210Q${w - 76} 84 ${w / 2} 80Q76 84 66 210V${h}Z`, C.mid, 4) + ln(`M10 ${h - 8}V194Q30 22 ${w / 2 - 26} 18`, C.rim, 5) + [170, 270, 370].map(y => ln(`M2 ${y}H64M${w - 64} ${y}H${w - 2}`, C.dark, 4)).join('') + ln(`M20 ${h}Q30 330 12 250M${w - 24} ${h}Q${w - 30} 380 ${w - 12} 300`, C.weedRim, 6));
add('mirror', 230, 420, (w, h) => p(`M20 ${h}V${h - 30}H${w - 20}V${h}Z`, C.steelDark, 4) + p(`M${w / 2} 8Q${w - 14} 40 ${w - 20} 220Q${w - 26} ${h - 40} ${w / 2} ${h - 26}Q26 ${h - 40} 20 220Q14 40 ${w / 2} 8Z`, C.steel, 4.4) + p(`M${w / 2} 34Q${w - 38} 62 ${w - 42} 220Q${w - 48} ${h - 62} ${w / 2} ${h - 50}Q48 ${h - 62} 42 220Q38 62 ${w / 2} 34Z`, C.glassDark, 3) + K.glow(w / 2, 190, 100, C.glow, .5) + ln(`M66 300L150 90M88 330L160 150`, C.edge, 5) + ln('M150 60L128 120L156 160L120 214', C.white, 3.4), .5, 0);
add('spikes', 256, 60, (w, h) => { let s = ''; for (let x = 0; x < w; x += 32) s += poly([[x + 1, h], [x + 12 + (x % 3) * 4, 5 + (x * 7 % 22)], [x + 31, h]], C.glassMid, 3) + poly([[x + 1, h], [x + 12 + (x % 3) * 4, 5 + (x * 7 % 22)], [x + 14, h]], C.edge, 1.6); return s; });
add('splinter', 92, 28, () => K.glow(46, 14, 28, C.glow, .7) + poly([[2, 15], [30, 4], [90, 14], [34, 24]], C.white, 2.6) + poly([[2, 15], [90, 14], [34, 24]], C.glass, 1.4), .5, .5);
add('piece', 44, 44, () => poly([[6, 24], [20, 4], [40, 16], [28, 40]], C.edge, 2.8) + poly([[6, 24], [40, 16], [28, 40]], C.glassMid, 1.4), .5, .5);
add('glass', 130, 250, (w, h) => poly([[10, h], [26, h * .4], [40, h * .52], [58, 6], [80, h * .46], [98, h * .24], [120, h]], C.glassMid, 4) + poly([[10, h], [26, h * .4], [34, h]], C.edge, 2) + poly([[40, h * .52], [58, 6], [60, h], [36, h]], C.white, 2) + poly([[80, h * .46], [98, h * .24], [96, h], [74, h]], C.glass, 2) + K.glow(60, h * .5, 60, C.glow, .5));
add('rubble', 190, 60, (w, h) => [[24, 22], [64, 32], [108, 26], [150, 20]].map(([x, q], i) => T(poly([[-q, 0], [-q * .8, -q * .9], [q * .3, -q * 1.2], [q, -q * .5], [q * .9, 0]], i % 2 ? C.steelDark : C.soft, 3), `translate(${x} ${h})`)).join(''));
add('ripple', 240, 26, () => ln('M10 14Q60 4 120 13T230 12', C.edge, 3) + ln('M60 21Q110 14 176 20', C.rim, 2.6), .5, .5);
K.pack(items, 2048, 'MirrorLakeScenery', colors, bg);

// FAR: broken towers and drowned masts, each with its own reflection fainter below. White, tinted by the builder.
const W = '#ffffff';
for (const [n, count, seed] of [[1, 8, 4], [2, 6, 12], [3, 9, 23]]) far.push({ name: 'shore_' + n, w: 1200, h: 560, draw: (w, h) => { const q = K.rng(seed), mid = h * .72, k = w / count; let s = ''; for (let i = 0; i < count; i++) { const x = i * k + k * (.2 + q() * .3), t = (n === 3 ? 90 : 160) + q() * (n === 3 ? 170 : 220), b = n === 3 ? 7 : 24 + q() * 34, d = g => n === 3 ? `M${f(x)} ${mid}L${f(x + 5)} ${f(mid - t * g)}h7L${f(x + 14)} ${mid}ZM${f(x - 40)} ${f(mid - t * .7 * g)}h96v${5 * g}h-96Z` : `M${f(x)} ${mid}V${f(mid - t * .8 * g)}L${f(x + b * .3)} ${f(mid - t * g)}L${f(x + b * .55)} ${f(mid - t * .76 * g)}L${f(x + b)} ${f(mid - t * .9 * g)}V${mid}Z`; s += `<path d="${d(1)}" fill="${W}"/><path d="${d(-.55)}" fill="${W}" opacity=".35"/>`; } s += `<rect x="0" y="${mid - 3}" width="${w}" height="8" fill="${W}"/>`; for (let i = 0; i < 12; i++) s += `<rect x="${f(q() * w * .88)}" y="${f(mid + 14 + q() * 90)}" width="${f(50 + q() * 90)}" height="3" fill="${W}" opacity=".7"/>`; return s; } });
K.pack(far, 1216, 'MirrorLakeFar', colors, bg);
