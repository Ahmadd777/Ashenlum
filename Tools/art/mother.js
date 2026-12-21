// The Mire Mother: a marsh heron grown into a witch. Hooked neck, bone beak, a hat made of crest
// feathers and a lantern of marsh light. The beak and the lantern are the only bright things on her,
// because one is the danger and the other is the way to beat her.
const K = require('./kit'); const { P, lerp } = K;
const CW = 960, CH = 880, GX = 330, GY = 850, LIFT = 74;

const REST = { hip: 0, lean: 0, hx: 175, hy: -455, ha: 12, jaw: 0, c1x: 90, c1y: -60, c2x: -150, c2y: -30, wing: 0, wingReach: 0, crest: 0, lx: 0, sink: 0, eye: 1, lamp: 1, legs: 1, stagger: 0 };

function head(o) { // origin: where the neck meets the skull, facing right
    let s = '';
    const cr = o.crest;
    // The hat: a wide brim of feathers, then a tall cone that has given up standing straight.
    for (const [a, l, w, c] of [[196, 120, 26, P.dark], [178, 128, 26, P.mid], [214, 92, 24, P.dark]]) s += K.feather(-20, -8, l, w, a - cr * 14, c, { rim: P.rim });
    s += K.path(K.smooth([[44, -40], [18, -70], [-4, -128], [-30, -176 - cr * 10], [-78, -204 - cr * 26], [-140, -192 - cr * 48], [-196, -150 - cr * 52], [-132, -172 - cr * 36], [-104, -150 - cr * 18], [-92, -104], [-78, -44], [-52, -4], [0, -22]], true), P.dark);
    s += K.path(K.smooth([[-58, -30], [-74, -100], [-88, -152 - cr * 16], [-120, -180 - cr * 36], [-84, -190 - cr * 24], [-52, -164 - cr * 8], [-44, -110], [-34, -40]], true), P.soft, 0, 'none');
    s += K.path('M-58 -30C-30 -44 6 -58 30 -62L36 -46C8 -42 -26 -26 -52 -12Z', P.glowDeep, 2.6);
    s += K.path('M-14 -50L2 -58L8 -44L-8 -36Z', P.boneMid, 2.4);
    for (const [a, l, w, c] of [[-6, 104, 24, P.mid], [-22, 84, 20, P.dark]]) s += K.feather(14, -36, l, w, a - cr * 8, c, { rim: P.rim });
    // Skull and beak: one hooked spear.
    const beakLow = `M34 14C80 20 150 26 214 34C150 40 84 40 30 32Z`;
    s += K.group(K.path(beakLow, P.boneMid) + K.path('M44 26C90 32 140 33 190 34C140 38 90 37 40 32Z', P.boneDark, 0, 'none'), `rotate(${o.jaw} 26 20)`);
    s += K.path('M-34 4C-34 -34 2 -46 36 -34C96 -22 172 4 236 34C170 26 96 20 44 22C24 36 -22 36 -34 4Z', P.bone);
    s += K.path('M-30 8C-20 30 22 30 42 22C96 20 170 26 236 34C164 16 98 10 48 10C22 18 -10 18 -30 8Z', P.boneMid, 0, 'none');
    s += K.path('M58 -14C100 -4 140 10 176 22', 'none', 2.2, P.boneDark);
    s += K.path('M-6 -8C2 -24 28 -22 38 -8C28 4 6 6 -6 -8Z', P.line, 2);
    if (o.eye > 0) { s += K.glow(18, -8, 46, P.glow, .5 * o.eye); s += K.path('M8 -9C14 -17 26 -15 31 -8C25 -3 14 -2 8 -9Z', o.eye > 1.2 ? P.glowHot : P.glow, 0, 'none'); }
    else s += K.path('M4 -10L30 -4', 'none', 3, P.boneDark);
    return s;
}

function lantern(x, y, sw, on) {
    let s = K.path(`M0 0L${sw * .4} 34`, 'none', 3, P.line);
    s += K.group((on > 0 ? K.glow(0, 28, 120, P.glow, .5 * on) : '') + K.path('M-20 8L20 8L15 0L-15 0Z', P.soft) + K.path('M-22 10C-32 30 -26 52 -14 60L14 60C26 52 32 30 22 10Z', on > 0 ? P.glowDeep : P.dark) +
        (on > 0 ? K.path('M-10 50C-20 34 -4 30 0 14C6 30 20 34 10 50C4 56 -4 56 -10 50Z', P.glowHot, 0, 'none') : '') + K.path('M-8 10L-11 60M8 10L11 60', 'none', 3) + K.path('M-16 60L16 60L10 70L-10 70Z', P.soft), `translate(${sw * .4} 34) rotate(${-sw * .5})`);
    return K.group(s, `translate(${x} ${y})`);
}

function mother(pose) {
    const o = { ...REST, ...pose };
    const hip = o.hip - LIFT; // the body rides on long legs
    let s = '';
    // Legs: thin and knotted, so all the weight is in the cloak.
    if (o.legs) for (const [x, c, k] of [[-34, P.dark, -14], [38, P.soft, 16]]) {
        s += K.tube([[x, -170 + hip], [x + k, -118 + hip * .4], [x - k * .5, -18]], [22, 19, 13], c);
        s += K.path(`M${x - k * .5 - 6} -22L${x - k * .5 - 34} 0L${x - k * .5 - 8} -6L${x - k * .5 + 6} 2L${x - k * .5 + 14} -6L${x - k * .5 + 48} 0L${x - k * .5 + 8} -22Z`, P.boneMid);
    }
    let b = '';
    // Tail and the far wing.
    b += K.cloak([[-120, -250], [-96, -190], [-60, -150]], [{ n: 4, len: 150, w: 34, a0: 158, a1: 118, fill: P.dark, rim: P.soft, rimTo: 1 }], 5);
    if (o.wing > .05) b += wing(o.wing, o.wingReach || o.wide, true);
    // The hump: one heavy drop leaning over the legs.
    b += K.path(K.smooth([[60, -372], [6, -408], [-64, -392], [-122, -330], [-146, -250], [-128, -170], [-70, -128], [10, -122], [74, -150], [102, -220], [98, -310]], true), P.dark);
    b += K.cloak([[-112, -236], [-60, -186], [10, -170], [80, -206]], [{ n: 9, len: 138, w: 38, a0: 116, a1: 72, fill: P.dark, rim: P.mid, rimTo: .5 }, { n: 8, len: 108, w: 36, a0: 118, a1: 74, fill: P.mid, rim: P.rim, rimTo: .45, dy: -26 }], 11);
    b += K.cloak([[-124, -296], [-70, -262], [0, -250], [84, -282]], [{ n: 8, len: 100, w: 36, a0: 124, a1: 70, fill: P.mid, rim: P.rim, rimTo: .5 }], 23);
    b += K.cloak([[-96, -362], [-44, -340], [20, -336], [76, -346]], [{ n: 7, len: 96, w: 36, a0: 136, a1: 66, fill: P.soft, rim: P.edge, rimTo: .45 }], 31);
    // Neck, from the hump to the skull.
    const base = [44, -352], hd = [o.hx, o.hy - o.hip];
    const sp = K.bezier(base, [base[0] + o.c1x, base[1] + o.c1y], [hd[0] + o.c2x, hd[1] + o.c2y], hd);
    const under = []; const r = K.rng(9);
    for (let i = 2; i < sp.length - 1; i++) { const a = sp[i - 1], c = sp[i + 1], ang = Math.atan2(c[1] - a[1], c[0] - a[0]) * 180 / Math.PI; under.push(K.feather(sp[i][0], sp[i][1], 46 - i * 1.4, 18, ang + 118 + r() * 20, P.dark, { sw: 2 })); }
    b += under.join('');
    b += K.tube(sp, [86, 34], P.mid);
    b += K.path(K.smooth(sp.map((p, i) => { const a = sp[Math.max(0, i - 1)], c = sp[Math.min(sp.length - 1, i + 1)], d = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, w = lerp(30, 10, i / (sp.length - 1)); return [p[0] + (c[1] - a[1]) / d * w, p[1] - (c[0] - a[0]) / d * w]; })), 'none', 7, P.rim);
    // Ruff where the neck leaves the cloak.
    b += K.cloak([[-14, -384], [40, -372], [92, -336]], [{ n: 7, len: 78, w: 30, a0: 128, a1: 58, fill: P.soft, rim: P.edge, rimTo: .6 }], 41);
    b += lantern(104, -306, o.lx, o.lamp);
    if (o.wing > .05) b += wing(o.wing, o.wingReach, false);
    b += K.group(head(o), `translate(${K.f(hd[0])} ${K.f(hd[1])}) rotate(${o.ha})`);
    s += K.group(b, `translate(0 ${hip}) rotate(${o.lean} 0 -120)`);
    s = K.group(s, `translate(${GX} ${GY + o.sink * 560})`);
    // While sinking, the bog hides whatever is under its surface.
    return o.sink > 0 || o.dig ? `<clipPath id="c${CW}"><rect x="0" y="0" width="${CW}" height="${GY}"/></clipPath><g clip-path="url(#c${CW})">${s}</g>` + (o.sink > 0 ? pool(o.sink) : '') : s;
}
function pool(k) { const w = lerp(130, 190, Math.min(1, k * 2)); return K.path(`M${GX - w} ${GY}C${GX - w * .5} ${GY - 16} ${GX + w * .5} ${GY - 16} ${GX + w} ${GY}C${GX + w * .5} ${GY + 14} ${GX - w * .5} ${GY + 14} ${GX - w} ${GY}Z`, '#0b1020', 3) + K.path(`M${GX - w * .7} ${GY - 3}C${GX - w * .3} ${GY - 11} ${GX + w * .3} ${GY - 11} ${GX + w * .7} ${GY - 3}`, 'none', 3, P.glowDeep); }

// The wing opens like a cloak thrown wide: an arm, then long fingers.
function wing(k, reach, far) {
    const a0 = lerp(80, -58, k), A = K.rad(a0), L = 170, ex = Math.cos(A) * L * (reach ? 1 : -.55), ey = Math.sin(A) * L, x = far ? 30 : -22, y = -330;
    let s = '';
    const tip = [x + ex, y + ey], n = 7, c = far ? P.dark : P.mid;
    for (let i = 0; i < n; i++) { const t = i / (n - 1), px = lerp(x, tip[0], .25 + t * .75), py = lerp(y, tip[1], .25 + t * .75); s += K.feather(px, py, lerp(120, 210, t), 38, lerp(112, reach ? a0 + 10 : 180 - a0 - 10, t * k), i % 2 ? c : (far ? P.dark : P.soft), { rim: far ? P.mid : P.rim }); }
    s += K.tube([[x, y], [lerp(x, tip[0], .5), lerp(y, tip[1], .5) - 18 * k], tip], [52, 20], far ? P.dark : P.soft);
    return s;
}

const F = {
    idle: [{}, { hip: 4, hy: -450, lx: 4 }, { hip: 8, hy: -444, hx: 178, lx: 7, ha: 14 }, { hip: 4, hy: -450, lx: 3 }],
    // Neck drawn back like a bow: nothing else she does pulls the head behind the body.
    coil: [{ hx: 70, hy: -430, ha: -6, c1x: 130, c1y: -10, c2x: 60, c2y: 60, lean: -4, crest: .4, lx: -8 }, { hx: 6, hy: -400, ha: -2, c1x: 170, c1y: 10, c2x: 110, c2y: 70, lean: -9, crest: 1, hip: 12, eye: 1.6, lx: -14 }],
    thrust: [{ hx: 330, hy: -190, ha: 4, c1x: 130, c1y: -40, c2x: -120, c2y: -60, lean: 8, crest: -.3, lx: 16 }, { hx: 400, hy: -92, ha: 4, c1x: 150, c1y: -10, c2x: -120, c2y: -90, lean: 13, hip: 26, crest: -.5, lx: 22 }],
    stuck: [{ hx: 372, hy: -96, ha: 14, c1x: 130, c1y: -40, c2x: -70, c2y: -120, lean: 13, hip: 30, crest: -.2, lx: 6, eye: .7, dig: 1 }, { hx: 366, hy: -104, ha: 11, c1x: 130, c1y: -60, c2x: -80, c2y: -120, lean: 11, hip: 24, lx: -6, eye: .7, dig: 1 }],
    // Both wings thrown up: the floor is about to answer.
    call: [{ wide: 1, wing: .45, hy: -480, ha: -8, lx: -5 }, { wide: 1, wing: 1, hy: -500, hx: 120, ha: -34, jaw: 16, crest: 1, eye: 1.6, lamp: 1.6, hip: -6 }, { wide: 1, wing: .9, hy: -494, hx: 124, ha: -30, jaw: 20, crest: .8, eye: 1.6, lamp: 1.8, lx: 5 }],
    // One wing swept forward: feathers leave from the fingers.
    fan: [{ wing: .75, hx: 120, hy: -440, ha: 2, lean: -8, crest: .5, lx: -10 }, { wing: .55, wingReach: 1, hx: 196, hy: -420, ha: 12, lean: 8, lx: 14 }],
    sink: [{ sink: .3, hy: -430, ha: 26, wing: .3 }, { sink: .62, hy: -440, ha: 40, wing: .5 }, { sink: .9, hy: -440, ha: 40 }],
    // Beak first, straight up.
    surge: [{ sink: .5, hx: 92, hy: -560, ha: -78, c1x: 40, c1y: -90, c2x: 10, c2y: 90, crest: -.6, eye: 1.6, wing: .2 }, { sink: .12, hx: 100, hy: -480, ha: -70, c1x: 50, c1y: -60, c2x: 0, c2y: 90, crest: -.4, wing: .5, jaw: 8 }],
    stagger: [{ hx: 120, hy: -300, ha: 62, c1x: 130, c1y: -90, c2x: 30, c2y: -80, lean: -12, hip: 34, lamp: 0, eye: 0, crest: -.8, lx: 20 }, { hx: 150, hy: -278, ha: 70, c1x: 130, c1y: -90, c2x: 10, c2y: -90, lean: -9, hip: 42, lamp: 0, eye: 0, crest: -1, lx: -14 }],
    dead: [{ hx: 210, hy: -190, ha: 58, c1x: 130, c1y: -60, c2x: -20, c2y: -90, lean: 6, hip: 80, lamp: 0, eye: 0, crest: -1, sink: .1, jaw: 14 }, { hx: 270, hy: -120, ha: 34, c1x: 130, c1y: -60, c2x: -80, c2y: -60, lean: 14, hip: 120, lamp: 0, eye: 0, crest: -1, sink: .34, jaw: 22 }],
};
// Poses are numbers, so the frames between two drawings can be worked out instead of drawn.
function mix(a, b, t) { const A = { ...REST, ...a }, B = { ...REST, ...b }, o = {}; for (const k of new Set([...Object.keys(A), ...Object.keys(B)])) o[k] = k === 'wide' || k === 'wingReach' || k === 'dig' ? (t < .5 ? A[k] : B[k]) : lerp(A[k] ?? 0, B[k] ?? 0, t); return o; }
const I = F.idle[0];
const clips = {
    idle: [I, mix(I, F.idle[2], .5), F.idle[2], mix(F.idle[2], I, .35), mix(F.idle[2], I, .75)],
    coil: [mix(I, F.coil[0], .6), F.coil[0], mix(F.coil[0], F.coil[1], .6), F.coil[1]],
    thrust: [F.thrust[0], F.thrust[1]],
    stuck: [F.stuck[0], F.stuck[1]],
    free: [mix(F.stuck[1], I, .4), mix(F.stuck[1], I, .8)],
    call: [mix(I, F.call[0], .7), F.call[0], F.call[1], F.call[2]],
    fan: [mix(I, F.fan[0], .6), F.fan[0], F.fan[1], mix(F.fan[1], I, .5)],
    sink: [mix(I, F.sink[0], .5), F.sink[0], F.sink[1], F.sink[2]],
    surge: [F.surge[0], mix(F.surge[0], F.surge[1], .6), F.surge[1], mix(F.surge[1], I, .6)],
    stagger: [mix(I, F.stagger[0], .6), F.stagger[0], F.stagger[1]],
    dead: [F.dead[0], mix(F.dead[0], F.dead[1], .5), F.dead[1]],
};
const order = Object.entries(clips).flatMap(([k, v]) => v.map((p, i) => [`${k}_${i}`, p]));
module.exports = { mother, clips, order, CW, CH, GX, GY };
if (require.main === module) {
    K.sheet(process.argv[3] || 'Temp/art/mother.html', order.map(([, p]) => mother(p)), CW, CH, 7, process.argv[2] || 'transparent');
    require('fs').writeFileSync('Temp/art/mother.txt', JSON.stringify({ cw: CW, ch: CH, cols: 7, px: GX, py: GY, names: order.map(o => o[0]) }));
}