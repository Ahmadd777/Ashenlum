// The creatures of the Cinder Works. Iron outside, fire inside, ash for feathers.
//   Furnace Grub: do you keep hitting what is in front of you?
//   Spark Bat: can you wait for the one whose turn it is?
//   Bellows Golem: do you know when to stop pushing?
const K = require('./kit'); const { lerp, f } = K;
const C = {
    line: '#0b0709', dark: '#1d1419', mid: '#30202a', soft: '#4a3038', rim: '#87503f', edge: '#c9855a',
    ironDark: '#262b3a', iron: '#3d4459', ironRim: '#6c7694', ironEdge: '#a4aecb',
    glow: '#ffb347', hot: '#fff0c2', deep: '#e0561f',
};
const path = (d, fill, sw = 3, stroke = C.line, extra = '') => K.path(d, fill, sw, stroke, extra);
const feather = (x, y, l, w, a, fill, rim) => K.feather(x, y, l, w, a, fill, { rim });
// Fire is a row of licks that lean with the breath, longest in the middle, hottest at the mouth.
function flame(x, y, len, tall, seed) {
    const r = K.rng(seed); let s = '';
    for (const [k, c, n] of [[1, C.deep, 9], [.8, C.glow, 7], [.5, C.hot, 5]]) {
        s += path(K.smooth([[x, y - tall * .14 * k], [x + len * k * .5, y - tall * .3 * k], [x + len * k * .92, y - tall * .16 * k], [x + len * k * .9, y + tall * .1 * k], [x + len * k * .4, y + tall * .2 * k], [x, y + tall * .12 * k]], true), c, 0, 'none');
        for (let i = 0; i < n; i++) {
            const t = (i + .4) / n, l = tall * k * (.45 + Math.sin(t * 3.1) * .75) * (.75 + r() * .5), a = -58 + t * 46 + r() * 12;
            s += K.feather(x + len * k * t * .92, y - tall * .08 * k, l, l * .42, a, c, { sw: 0, hook: -l * .16 });
        }
    }
    return s;
}

// FURNACE GRUB
const GR = { w: 880, h: 480, x: 330, y: 370 };
function grub(pose) {
    const o = { wave: 0, plate: 0, fire: 0, heat: .35, sq: 0, dead: 0, turn: 0, ...pose }; let s = '';
    const N = 5, seg = [];
    for (let i = 0; i < N; i++) {
        const t = i / (N - 1), lift = Math.max(0, Math.sin(o.wave * Math.PI * 2 - i * 1.25)) * 15;
        seg.push([-170 + t * 262 + lift * .5, lift, lerp(58, 100, Math.sin((t * .82 + .12) * Math.PI)) * (1 - o.sq * .22)]);
    }
    // The open furnace at its back: the one place that is never armoured.
    s += K.glow(-196, -58, 84 + o.heat * 60, C.glow, .3 + o.heat * .55);
    for (let i = 0; i < N; i++) {
        const [x, up, r] = seg[i];
        for (const d of [-16, 14]) s += path(`M${f(x + d - 9)} -26L${f(x + d - 12)} -${f(up * .8)}L${f(x + d)} ${f(7 - up * .8)}L${f(x + d + 10)} -${f(up * .8)}L${f(x + d + 9)} -26Z`, C.ironDark);
        s += path(K.smooth([[x - r * .74, -10 - up], [x - r * .86, -r * .9 - up], [x - r * .2, -r * 1.62 - up], [x + r * .6, -r * 1.3 - up], [x + r * .84, -r * .55 - up], [x + r * .62, -9 - up]], true), i % 2 ? C.mid : C.dark);
        // Heat between the rings, brighter toward the tail.
        if (i < N - 1) s += path(`M${f(x + r * .56)} ${f(-20 - up)}Q${f(x + r * .86)} ${f(-r * .8 - up)} ${f(x + r * .44)} ${f(-r * 1.34 - up)}`, 'none', 5 + o.heat * 4, i < 2 ? C.glow : C.deep);
        for (let k = 0; k < 4; k++) s += feather(x - r * .5 + k * r * .34, -r * (1.34 + Math.sin(k * 1.1) * .16) - up, r * .72, 22, 196 - k * 9, k % 2 ? C.soft : C.mid, C.rim);
    }
    const [tx, tu, tr] = seg[0];
    s += path(K.smooth([[tx - tr * .5, -14 - tu], [tx - tr * 1.05, -tr * .55 - tu], [tx - tr * .8, -tr * 1.25 - tu], [tx - tr * .2, -tr * .9 - tu], [tx - tr * .16, -tr * .34 - tu]], true), C.ironDark);
    s += path(K.smooth([[tx - tr * .5, -22 - tu], [tx - tr * .88, -tr * .58 - tu], [tx - tr * .68, -tr * 1.04 - tu], [tx - tr * .3, -tr * .8 - tu]], true), o.heat > .7 ? C.hot : C.glow, 2, C.deep);
    for (const k of [.2, .5, .8]) s += path(`M${f(tx - tr * lerp(.4, .72, k))} ${f(-24 - tu - k * 6)}L${f(tx - tr * lerp(.3, .66, k))} ${f(-tr * lerp(.8, 1.08, k) - tu)}`, 'none', 5, C.ironDark);
    // Head: a soft hot face, and the visor that hides it.
    const [hx, hu] = [seg[N - 1][0] + 26, seg[N - 1][1]];
    s += path(K.smooth([[hx - 40, -14 - hu], [hx - 46, -112 - hu], [hx + 14, -128 - hu], [hx + 70, -84 - hu], [hx + 72, -30 - hu], [hx + 34, -8 - hu]], true), C.soft);
    if (o.plate > .15) {
        s += K.glow(hx + 58, -58 - hu, 60 + o.heat * 60, C.glow, .75 * o.plate);
        s += path(K.smooth([[hx + 14, -60 - hu], [hx + 40, -92 - hu * .5 - o.plate * 6], [hx + 82, -76 - hu], [hx + 84, -34 - hu], [hx + 40, -18 - hu]], true), C.deep) + path(K.smooth([[hx + 34, -58 - hu], [hx + 52, -76 - hu], [hx + 76, -64 - hu], [hx + 74, -42 - hu], [hx + 50, -34 - hu]], true), C.hot, 0, 'none');
        for (const k of [0, 1, 2]) s += path(`M${hx + 36 + k * 16} ${f(-88 - hu + k * 4)}l5 15l7 -13Z`, C.ironEdge, 2) + path(`M${hx + 34 + k * 16} ${f(-22 - hu - k * 3)}l6 -14l7 13Z`, C.ironEdge, 2);
    }
    if (o.fire > 0) s += K.glow(hx + 190, -50, 210, C.glow, .5 * o.fire) + flame(hx + 70, -44 - hu, 310 * o.fire, 122 * o.fire, 7 + Math.round(o.fire * 10));
    let v = '';
    for (const [y, l, a, c, r] of [[-116, 132, 62, C.ironDark, C.ironRim], [-120, 142, 76, C.iron, C.ironEdge], [-112, 128, 92, C.ironDark, C.ironRim], [-122, 122, 48, C.iron, C.ironEdge]]) v += feather(4, y + 6, l, 46, a, c, r);
    v += path(K.smooth([[-34, -96], [-20, -136], [18, -142], [40, -116], [16, -96]], true), C.iron) + path('M-20 -122Q2 -138 24 -124', 'none', 4, C.ironEdge);
    v += o.dead ? path('M26 -92l16 14m0 -14l-16 14', 'none', 4, C.line) : path('M22 -88L56 -74L26 -76Z', C.glow, 2.4);
    s += K.group(v, `translate(${f(hx + 6)} ${f(-hu + 4)}) rotate(${f(-o.plate * 78)} -8 -118)`);
    return K.group(s, `translate(${GR.x} ${GR.y}) scale(${f(1 - o.turn * .62)} 1)`);
}
const grubClips = {
    walk: [0, .17, .34, .5, .67, .84].map(w => ({ wave: w })),
    turn: [{ turn: .5, sq: .2, heat: .5 }, { turn: 1, sq: .3, heat: .6 }],
    open: [{ sq: .2, plate: .25, heat: .5 }, { sq: .34, plate: .6, heat: .8 }, { sq: .4, plate: .9, heat: 1.1 }, { sq: .28, plate: 1.05, heat: 1.4 }],
    fire: [{ sq: -.08, plate: 1.1, heat: 1.2, fire: .8 }, { sq: -.04, plate: 1.05, heat: 1.1, fire: 1 }, { sq: -.06, plate: 1.1, heat: 1.2, fire: .9 }],
    pant: [{ plate: .9, heat: .15, sq: .25 }, { plate: .8, heat: .1, sq: .1 }],
    clang: [{ sq: .16, heat: .5 }, { sq: .05 }],
};

// SPARK BAT
const BT = { w: 440, h: 380, x: 220, y: 190 };
function bat(pose) {
    const o = { flap: 0, spark: .3, tilt: 0, fold: 0, dead: 0, ...pose }; let s = '';
    s += K.glow(0, 4, 70 + o.spark * 90, C.glow, .35 + o.spark * .5);
    const wing = d => {
        let w = '';
        const lift = o.flap * 62, reach = lerp(138, 66, o.fold), tip = [reach, -44 - lift + o.fold * 96], el = [reach * .5, -54 - lift * .5 + o.fold * 34];
        // Fingers of ash with embers at their ends, and skin stretched between them.
        const ends = [[reach * 1.02, 26 - lift * .3 + o.fold * 92], [reach * .72, 50 - lift * .1 + o.fold * 72], [reach * .38, 52 + o.fold * 34]];
        w += path(`M10 -18Q${f(el[0] * .6)} ${f(el[1] - 6)} ${f(el[0])} ${f(el[1])}L${f(tip[0])} ${f(tip[1])}Q${f(tip[0] - 8)} ${f((tip[1] + ends[0][1]) / 2)} ${f(ends[0][0])} ${f(ends[0][1])}Q${f(ends[0][0] - 24)} ${f(ends[0][1] - 14)} ${f(ends[1][0])} ${f(ends[1][1])}Q${f(ends[1][0] - 22)} ${f(ends[1][1] - 18)} ${f(ends[2][0])} ${f(ends[2][1])}Q${f(ends[2][0] - 12)} 26 8 22Z`, d < 0 ? C.dark : C.mid);
        for (const e of ends) w += path(`M${f(el[0])} ${f(el[1])}Q${f((el[0] + e[0]) / 2 + 8)} ${f((el[1] + e[1]) / 2)} ${f(e[0])} ${f(e[1])}`, 'none', 4, C.rim);
        w += path(`M10 -18Q${f(el[0] * .6)} ${f(el[1] - 6)} ${f(el[0])} ${f(el[1])}L${f(tip[0])} ${f(tip[1])}`, 'none', 7, C.line) + path(`M12 -19Q${f(el[0] * .6)} ${f(el[1] - 7)} ${f(el[0])} ${f(el[1] - 1)}L${f(tip[0])} ${f(tip[1])}`, 'none', 3, C.edge);
        for (const e of [tip, ...ends]) w += `<circle cx="${f(e[0])}" cy="${f(e[1])}" r="${f(4 + o.spark * 3)}" fill="${o.spark > .8 ? C.hot : C.glow}"/>`;
        return K.group(w, d < 0 ? 'scale(-1 1)' : '');
    };
    s += wing(-1) + wing(1);
    for (const [a, l] of [[112, 58], [90, 70], [68, 58]]) s += feather((90 - a) * .3, 22, l, 20, a, C.soft, C.rim);
    s += path(K.smooth([[-30, -6], [-26, -36], [0, -44], [26, -36], [30, -6], [18, 28], [0, 38], [-18, 28]], true), C.dark);
    // A coal for a heart, showing through the ribs.
    s += path(K.smooth([[-16, 2], [0, -8], [16, 2], [10, 24], [0, 30], [-10, 24]], true), o.spark > .8 ? C.hot : C.glow, 2, C.deep);
    for (const y of [4, 13, 21]) s += path(`M-${20 - (y - 4) * .5} ${y}Q0 ${y + 7} ${20 - (y - 4) * .5} ${y}`, 'none', 4, C.dark);
    for (const d of [-1, 1]) {
        s += path(`M${d * 8} -38L${d * 34} -${88 - o.fold * 22}L${d * 27} -30Z`, C.mid) + path(`M${d * 15} -40L${d * 30} -${76 - o.fold * 18}L${d * 25} -36Z`, C.rim, 0, 'none');
        s += o.dead ? path(`M${d * 13 - 5} -26l10 9m0 -9l-10 9`, 'none', 3, C.edge) : path(`M${d * 5} -18L${d * 22} -28L${d * 19} -14Z`, C.hot, 2);
    }
    s += path('M-7 -9L-3 1L0 -7L3 1L7 -9Z', C.ironEdge, 1.6);
    if (o.spark > .9) { const r = K.rng(Math.round(o.spark * 50)); for (let i = 0; i < 7; i++) { const a = r() * 6.28, q = 64 + r() * 66; s += path(`M${f(Math.cos(a) * q)} ${f(Math.sin(a) * q)}l${f(Math.cos(a + .5) * 14)} ${f(Math.sin(a + .5) * 14)}l${f(Math.cos(a - .6) * 14)} ${f(Math.sin(a - .6) * 14)}`, 'none', 3.4, C.hot); } }
    return K.group(s, `translate(${BT.x} ${BT.y}) rotate(${o.tilt})`);
}
const batClips = {
    fly: [{ flap: .8 }, { flap: .2 }, { flap: -.7 }, { flap: -.2 }],
    spark: [{ flap: 1, spark: .7, tilt: -8 }, { flap: 1.15, spark: 1, tilt: 6 }, { flap: 1.25, spark: 1.3, tilt: -6 }],
    dive: [{ fold: .9, spark: 1.1, flap: .3 }, { fold: 1, spark: .95, flap: .4 }],
    tired: [{ flap: .4, spark: .05, tilt: 10 }, { flap: -.4, spark: .05, tilt: -8 }],
};

// BELLOWS GOLEM
const GO = { w: 760, h: 620, x: 330, y: 560 };
function golem(pose) {
    const o = { fill: .6, arm: 0, mouth: 0, head: 0, blow: 0, step: 0, lean: 0, dead: 0, ...pose }; let s = '';
    const W = lerp(96, 172, o.fill), H = lerp(150, 268, Math.min(1, o.fill * .9 + .1)), base = -92, top = base - H;
    const leg = (x, up, c) => path(K.smooth([[x - 30, base + 14], [x - 40, -46 - up], [x - 34, -14 - up], [x + 32, -14 - up], [x + 38, -46 - up], [x + 28, base + 14]], true), c) + path(`M${x - 48} ${-up}L${x - 42} ${-26 - up}L${x + 44} ${-26 - up}L${x + 62} ${-up}Z`, C.iron) + path(`M${x - 36} ${-21 - up}L${x + 40} ${-21 - up}`, 'none', 4, C.ironEdge);
    const arm = (x, a, c, rim) => { const q = K.rad(90 - a), ex = x + Math.cos(q) * 96 * (a > 90 ? .8 : 1), ey = top + 66 + Math.sin(q) * 96, hx = ex + Math.cos(q - .5) * 84, hy = ey + Math.sin(q - .5) * 84;
        return K.tube([[x, top + 60], [ex, ey], [hx, hy]], [44, 34, 40], c) + K.group(path('M-44 -32L36 -40L52 -8L46 34L-40 38L-54 4Z', C.iron) + path('M-36 -24L30 -31L41 -8', 'none', 5, rim) + path('M-30 12L30 6M-26 24L28 20', 'none', 4, C.ironDark), `translate(${f(hx)} ${f(hy)}) rotate(${f(-a * .7)})`); };
    s += arm(-W * .35, o.arm * .7 + 8, C.dark, C.ironRim) + leg(-52, o.step > 0 ? o.step * 26 : 0, C.dark);
    // The bag: pleats that open as it fills, with the fire showing where they part.
    s += K.glow(0, base - H * .45, 150 + o.fill * 70, C.glow, .1 + Math.max(0, o.fill - .5) * .75);
    const n = 5, L = [], R = [];
    for (let i = 0; i <= n * 2; i++) { const t = i / (n * 2), y = base - H * t, b = Math.sin((t * .86 + .1) * Math.PI), w = W * (.52 + b * .5) - (i % 2 ? 0 : 20 + 8 * (1 - o.fill)); L.push([-w, y]); R.unshift([w, y]); }
    s += path(K.poly([...L, ...R]), C.soft);
    for (let i = 1; i < n * 2; i++) { const l = L[i][0], y = L[i][1]; s += i % 2 ? path(`M${f(l + 5)} ${f(y)}Q0 ${f(y + 16)} ${f(-l - 5)} ${f(y)}`, 'none', 9, C.iron) + path(`M${f(l + 14)} ${f(y)}Q0 ${f(y + 13)} ${f(-l - 40)} ${f(y - 1)}`, 'none', 3, C.ironEdge) : path(`M${f(l + 8)} ${f(y)}Q0 ${f(y + 16)} ${f(-l - 8)} ${f(y)}`, 'none', 4 + Math.max(0, o.fill - .45) * 13, o.fill > .85 ? C.glow : o.fill > .5 ? C.deep : C.dark); }
    s += leg(46, o.step < 0 ? -o.step * 26 : 0, C.mid);
    // Shoulders: ash feathers over an iron yoke, then the face.
    const yk = W * .5 + 46;
    s += K.cloak([[-yk, top + 24], [-yk * .4, top - 12], [yk * .4, top - 12], [yk, top + 24]], [{ n: 9, len: 92, w: 40, a0: 128, a1: 52, fill: C.mid, rim: C.rim, rimTo: 1 }, { n: 8, len: 62, w: 34, a0: 132, a1: 48, fill: C.soft, rim: C.edge, rimTo: 1, dy: -8 }], 5);
    s += path(K.smooth([[-yk * .8, top + 12], [-yk * .5, top - 24], [yk * .5, top - 24], [yk * .8, top + 12], [0, top + 6]], true), C.iron) + path(`M${f(-yk * .5)} ${f(top - 14)}Q0 ${f(top - 24)} ${f(yk * .5)} ${f(top - 14)}`, 'none', 4, C.ironEdge);
    let h = path(K.smooth([[-46, 6], [-52, -52], [-14, -84], [34, -74], [52, -36], [40, 8]], true), C.ironDark) + path(K.smooth([[-34, -54], [-10, -74], [28, -66], [16, -54]], true), C.ironRim, 0, 'none');
    for (const [a, l] of [[222, 70], [244, 82], [266, 66]]) h = feather(-20 + (a - 240) * .5, -62, l, 26, a, C.soft, C.edge) + h;
    // Its mouth is the nozzle of the bellows.
    const m = 15 + o.mouth * 17;
    if (o.mouth > .1) h += K.glow(112, -26, 58 + o.mouth * 50, C.glow, .7 * o.mouth);
    h += path(`M30 ${-26 - 24}L92 ${f(-26 - m * .8)}L112 ${f(-26 - m)}L112 ${f(-26 + m)}L92 ${f(-26 + m * .8)}L30 0Z`, C.iron) + path(`M36 -44L92 ${f(-26 - m * .6)}`, 'none', 4, C.ironEdge) + `<ellipse cx="112" cy="-26" rx="9" ry="${f(m)}" fill="${o.mouth > .3 ? C.hot : C.dark}" stroke="${C.line}" stroke-width="3"/>`;
    h += o.dead ? path('M0 -50l18 14m0 -14l-18 14', 'none', 4, C.edge) : path(`M-4 -46L26 -40L4 -${32 - (o.fill < .3 ? 5 : 0)}Z`, o.fill < .3 ? C.deep : C.glow, 2.4);
    s += K.group(h, `translate(14 ${f(top - 14)}) rotate(${o.head})`);
    s += arm(W * .35, o.arm, C.mid, C.ironEdge);
    return K.group(s, `translate(${GO.x} ${GO.y}) rotate(${o.lean})`);
}
const golemClips = {
    idle: [{ fill: .58 }, { fill: .63, head: -2 }, { fill: .68, head: -3 }, { fill: .63, head: -1 }],
    walk: [{ step: 1, lean: 2 }, { step: .3, lean: 0 }, { step: -1, lean: -2 }, { step: -.3, lean: 0 }],
    inhale: [{ fill: .75, mouth: .4, head: -8, lean: -2 }, { fill: .95, mouth: .7, head: -14, lean: -4 }, { fill: 1.12, mouth: .9, head: -18, lean: -7 }, { fill: 1.22, mouth: 1, head: -20, lean: -8 }],
    blow: [{ fill: 1, mouth: 1.1, head: 2, lean: 5 }, { fill: .82, mouth: 1, head: 3, lean: 6 }, { fill: .62, mouth: 1.1, head: 2, lean: 6 }, { fill: .4, mouth: .9, head: 4, lean: 5 }],
    empty: [{ fill: .06, head: 24, lean: 4 }, { fill: .12, head: 20, lean: 3 }],
    raise: [{ fill: .7, arm: 80, lean: -4 }, { fill: .75, arm: 150, lean: -8, head: -8 }],
    slam: [{ fill: .5, arm: 28, lean: 9, head: 8 }, { fill: .45, arm: 18, lean: 7, head: 8 }],
};

const all = { FurnaceGrub: [grub, grubClips, GR, 5], SparkBat: [bat, batClips, BT, 6], BellowsGolem: [golem, golemClips, GO, 6] };
for (const [name, [draw, clips, c, cols]] of Object.entries(all)) {
    const order = Object.entries(clips).flatMap(([k, v]) => v.map((p, i) => [`${k}_${i}`, p]));
    K.sheet(`Temp/art/${name}.html`, order.map(([, p]) => draw(p)), c.w, c.h, cols, process.argv[2] || 'transparent');
    require('fs').writeFileSync(`Tools/art/${name}.json`, JSON.stringify({ cw: c.w, ch: c.h, cols, px: c.x, py: c.y, names: order.map(o => o[0]) }));
}
