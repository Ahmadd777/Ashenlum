// The Forge Warden: a shoebill smith who swallowed his own forge. Its door is in his breast.
// He asks what the Works taught: jump what runs along the floor, and put light where the fire is.
//   node Tools/art/warden.js [background]
const K = require('./kit'); const { lerp, f } = K;
const C = { line: '#0b0709', dark: '#1d1419', mid: '#30202a', soft: '#4a3038', rim: '#87503f', edge: '#c9855a', ironDark: '#262b3a', iron: '#3d4459', ironRim: '#6c7694', ironEdge: '#a4aecb', brass: '#8a6434', brassEdge: '#d9a45c', glow: '#ffb347', hot: '#fff0c2', deep: '#e0561f' };
const path = (d, fill, sw = 3.4, stroke = C.line, extra = '') => K.path(d, fill, sw, stroke, extra);
const WD = { w: 960, h: 880, x: 420, y: 830 };
const at = (p, len, a) => [p[0] + Math.sin(K.rad(a)) * len, p[1] + Math.cos(K.rad(a)) * len]; // 0 is down, 90 forward

function warden(pose) {
    const o = { sink: 0, arm: 40, wrist: -22, open: 0, heat: .3, head: 0, lean: 0, step: 0, back: 0, dead: 0, lift: 0, ...pose };
    const y = k => k + o.sink * (k / -430); let s = '';
    const leg = (x, up, c) => K.tube([[x, y(-150)], [x - 16, -92 - up * .6], [x + 6, -36 - up]], [62, 40, 36], c, 3.4) + path(`M${x - 40} ${-up}L${x - 30} ${-44 - up}L${x + 34} ${-44 - up}L${x + 84} ${-10 - up}L${x + 84} ${-up}Z`, C.iron) + path(`M${x - 25} ${-38 - up}L${x + 32} ${-38 - up}L${x + 70} ${-14 - up}`, 'none', 5, C.ironEdge) + [0, 26, 52].map(d => path(`M${x + 22 + d} ${-up}l10 -15l10 15Z`, C.ironRim, 2)).join('');
    const hammer = (hand, a) => { const h = at(hand, 186, a), tail = at(hand, -52, a), q = f(-a);
        return K.tube([tail, hand, h], [20, 22, 22], C.brass, 3.4) + K.group(path('M-84 -52L70 -58L92 -30L92 34L70 60L-84 54L-98 30L-98 -30Z', C.iron) + path('M-80 -44L66 -49L82 -28', 'none', 7, C.ironEdge) + path('M-46 -54V54M44 -56V57', 'none', 9, C.ironDark) + path('M-20 -14L0 14L20 -14Z', o.heat > .6 ? C.glow : C.brassEdge, 2.4), `translate(${f(h[0])} ${f(h[1])}) rotate(${q})`); };
    const arm = (sh, a, w, c, tool) => { const el = at(sh, 92, a - 24), hand = at(el, 84, a + 22);
        const upper = K.tube([sh, el, hand], [74, 54, 46], c, 3.4) + [0, 1, 2].map(i => K.feather(lerp(sh[0], el[0], i * .4), lerp(sh[1], el[1], i * .4), 88 - i * 12, 34, 100 - a * .35 + i * 6, i % 2 ? C.mid : C.soft, { rim: C.rim })).join('');
        return (tool ? hammer(hand, a + w) : '') + upper + `<circle cx="${f(hand[0])}" cy="${f(hand[1])}" r="31" fill="${C.ironDark}" stroke="${C.line}" stroke-width="3.4"/>` + path(`M${f(hand[0] - 18)} ${f(hand[1] - 12)}Q${f(hand[0])} ${f(hand[1] - 28)} ${f(hand[0] + 18)} ${f(hand[1] - 10)}`, 'none', 5, C.ironRim); };

    // Smoke stacks grow out of his back: the forge has to breathe somewhere.
    for (const [x, h, w, c] of [[-128, 118, 46, C.ironDark], [-74, 158, 40, C.iron]]) s += path(`M${x - w * .5} ${f(y(-330))}L${x - w * .42 - 12} ${f(y(-420) - h)}H${x + w * .42 - 12}L${x + w * .5} ${f(y(-330))}Z`, c) + path(`M${x - w * .6 - 12} ${f(y(-420) - h - 4)}H${x + w * .6 - 12}v22H${x - w * .6 - 12}Z`, C.ironRim) + (o.heat > .7 ? K.glow(x - 12, y(-420) - h - 16, 74, C.glow, o.heat * .55) : '');
    for (let i = 0; i < 6; i++) s += K.feather(-104 + i * 12, y(-196 + i * 8), 170 - i * 12, 46, 142 - i * 11, i % 2 ? C.mid : C.dark, { rim: i % 2 ? C.rim : null, sw: 3.4 });
    s += arm([-66, y(-372)], o.back, 0, C.dark, false) + leg(-62, Math.max(0, o.step) * 34, C.dark) + leg(52, Math.max(0, -o.step) * 34, C.mid);
    s += path(K.smooth([[-120, y(-120)], [-166, y(-236)], [-142, y(-366)], [-58, y(-438)], [62, y(-430)], [138, y(-346)], [154, y(-226)], [112, y(-118)], [0, y(-98)]], true), C.mid, 4);
    // The iron front, riveted round a door.
    s += path(K.smooth([[-58, y(-116)], [-76, y(-240)], [-46, y(-352)], [48, y(-366)], [126, y(-316)], [142, y(-222)], [106, y(-122)], [24, y(-104)]], true), C.iron, 4) + path(`M-60 ${f(y(-250))}Q-54 ${f(y(-330))} -30 ${f(y(-344))}L46 ${f(y(-357))}`, 'none', 6, C.ironEdge);
    const cx = 40, cy = y(-226), hot = o.open > .15; if (hot) s += K.glow(cx, cy, 130 + o.heat * 90, C.glow, .35 + o.open * .5);
    const arch = (k, c, w = 3.4) => path(`M${f(cx - 58 * k)} ${f(cy + 66 * k)}V${f(cy - 14 * k)}Q${f(cx - 54 * k)} ${f(cy - 72 * k)} ${cx} ${f(cy - 74 * k)}Q${f(cx + 54 * k)} ${f(cy - 72 * k)} ${f(cx + 58 * k)} ${f(cy - 14 * k)}V${f(cy + 66 * k)}Z`, c, w);
    s += arch(1.22, C.brass) + arch(1, hot ? C.deep : C.line);
    if (hot) s += arch(.76, C.glow, 0) + arch(.46, C.hot, 0);
    else s += K.glow(cx, cy, 60, C.deep, .3 + o.heat * .5) + [-34, -11, 12, 35].map(d => path(`M${cx + d} ${f(cy + 58)}V${f(cy - 44)}`, 'none', 7, o.heat > .5 ? C.deep : '#6d2a16')).join('');
    // Door leaves, folding back as they open.
    for (const d of [-1, 1]) { const x0 = cx + d * 58, w = lerp(50, -34, Math.min(1, o.open)) * d; s += path(`M${x0} ${f(cy + 66)}V${f(cy - 34)}L${f(x0 - w)} ${f(cy - 50 + o.open * 22)}V${f(cy + 66 - o.open * 12)}Z`, C.ironDark) + path(`M${f(x0 - w * .5)} ${f(cy + 44)}V${f(cy - 26)}`, 'none', 5, C.ironRim); }
    for (let i = 0; i < 9; i++) { const a = Math.PI * (1 + i / 8); s += `<circle cx="${f(cx + Math.cos(a) * 64)}" cy="${f(cy - 10 + Math.sin(a) * 74)}" r="4.5" fill="${C.brassEdge}" stroke="${C.line}" stroke-width="2"/>`; }
    // Shoulders, then the head: all beak.
    s += K.cloak([[-158, y(-352)], [-92, y(-436)], [66, y(-438)], [146, y(-352)]], [{ n: 10, len: 124, w: 48, a0: 132, a1: 48, fill: C.mid, rim: C.rim, rimTo: .7 }, { n: 9, len: 86, w: 42, a0: 138, a1: 42, fill: C.soft, rim: C.edge, rimTo: .7, dy: -12 }], 12, { sw: 3.4 });
    let h = ''; for (const [a, l] of [[206, 92], [226, 112], [246, 84]]) h += K.feather(-34, -52, l, 30, a, C.soft, { rim: C.edge, sw: 3.4 });
    h += path(K.smooth([[-66, 28], [-74, -44], [-26, -92], [36, -84], [62, -36], [44, 30]], true), C.ironDark, 4) + path(K.smooth([[-52, -46], [-20, -80], [28, -74], [12, -58]], true), C.ironRim, 0, 'none');
    const jaw = o.open * 16 + (o.dead ? 22 : 0);
    h += path(K.smooth([[20, 4 + jaw * .3], [96, 26 + jaw], [158, 22 + jaw], [110, 50 + jaw], [36, 40]], true), C.soft, 3.4) + path(K.smooth([[18, -44], [92, -54], [164, -26], [184, 20], [166, 42], [156, 14], [92, 12], [22, 12]], true), C.brass, 4) + path(K.smooth([[34, -36], [92, -45], [150, -23], [166, 0], [90, -26]], true), C.brassEdge, 0, 'none');
    h += o.dead ? path('M4 -48l22 18m0 -18l-22 18', 'none', 5, C.edge) : path('M-6 -46L40 -40L10 -24Z', o.heat > .7 ? C.hot : C.glow, 2.6) + path('M-14 -56L46 -46', 'none', 9, C.iron);
    s += K.group(h, `translate(38 ${f(y(-446))}) rotate(${o.head})`) + arm([78, y(-368)], o.arm, o.wrist, C.mid, true);
    return K.group(s, `translate(${WD.x} ${WD.y - o.lift}) rotate(${o.lean})`);
}
const clips = {
    idle: [{}, { sink: 5, head: 1 }, { sink: 10, head: 3 }, { sink: 5, head: 1 }],
    walk: [{ step: 1, lean: 2, arm: 52, wrist: -8 }, { step: .3, arm: 48 }, { step: -1, lean: -2, arm: 44, wrist: -14 }, { step: -.3, arm: 48 }],
    raise: [{ arm: 92, wrist: 20, lean: -3, head: -4 }, { arm: 140, wrist: 34, lean: -7, head: -8, heat: .6 }, { arm: 166, wrist: 40, lean: -10, head: -10, heat: .8 }],
    slam: [{ arm: 84, wrist: -16, sink: 50, lean: 9, head: 10 }, { arm: 62, wrist: -29, sink: 58, lean: 5, head: 14 }],
    stuck: [{ arm: 62, wrist: -29, sink: 54, lean: 5, head: 16 }, { arm: 60, wrist: -29, sink: 46, lean: 4, head: 10 }],
    stoke: [{ open: .2, heat: .6, lean: -2, back: -20, arm: 50 }, { open: .6, heat: .9, lean: -5, head: -6, back: -40, arm: 58, wrist: -8 }, { open: 1, heat: 1.2, lean: -7, head: -10, back: -54, arm: 64, wrist: -4 }],
    blast: [{ open: 1.1, heat: 1.5, lean: 5, head: 4, back: -30, arm: 58 }, { open: 1, heat: .9, lean: 2, back: -20, arm: 50 }],
    crouch: [{ sink: 70, arm: 60, wrist: 20, head: 8 }, { sink: 118, arm: 78, wrist: 50, head: 14, heat: .8 }],
    air: [{ sink: -14, arm: 150, wrist: 40, lean: 6, head: 12, step: .8, back: -70, heat: .9 }],
    land: [{ sink: 124, arm: 62, wrist: -8, lean: 6, head: 18 }, { sink: 60, arm: 52, wrist: -20, head: 8 }],
    roar: [{ arm: 70, wrist: 10, head: -14, open: .3, heat: 1 }, { arm: 84, wrist: 24, head: -24, lean: -5, open: .5, heat: 1.4, back: -60 }],
    stagger: [{ open: 1, heat: 1.6, lean: -12, head: -26, arm: 16, wrist: 30, back: -70 }, { open: .9, heat: .1, sink: 104, lean: 8, head: 34, arm: 22, wrist: 60, back: 10 }],
    dead: [{ open: 1, heat: 1.6, lean: -10, head: -30, arm: 20, wrist: 30, dead: 1 }, { open: .8, heat: .4, sink: 120, lean: 8, head: 36, arm: 24, wrist: 62, dead: 1 }, { open: .7, heat: 0, sink: 190, lean: 14, head: 44, arm: 34, wrist: 56, dead: 1 }],
};
const order = Object.entries(clips).flatMap(([k, v]) => v.map((p, i) => [`${k}_${i}`, p])), cols = 6;
K.sheet('Temp/art/ForgeWarden.html', order.map(([, p]) => warden(p)), WD.w, WD.h, cols, process.argv[2] || 'transparent');
require('fs').writeFileSync('Tools/art/ForgeWarden.json', JSON.stringify({ cw: WD.w, ch: WD.h, cols, px: WD.x, py: WD.y, names: order.map(o => o[0]) }));
