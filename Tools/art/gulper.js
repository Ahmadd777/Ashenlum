// The Gulper: half toad, half owl, mostly mouth. It waits in the bog with only its eyes out.
// Its question to the player: do you look where you are about to land?
const K = require('./kit'); const { P, lerp } = K;
const CW = 660, CH = 560, GX = 230, GY = 490;
const REST = { sq: 0, up: 0, sac: 0, jaw: 0, tongue: 0, eye: 1, lid: 0, legs: 0, tilt: 0, hide: 0, ruff: 0 };

function gulper(pose) {
    const o = { ...REST, ...pose }; let s = '';
    const W = 132 * (1 + o.sq * .28), H = 150 * (1 - o.sq * .34), top = -H - 18;
    // Back leg: a folded Z on the ground, a long kick in the air.
    const leg = (dx, c, r) => o.legs > .3
        ? K.tube([[dx, -40], [dx - 44, 6 + o.legs * 10], [dx - 30, 60 * o.legs + 14], [dx - 74, 92 * o.legs + 14]], [44, 14], c) + K.path(`M${dx - 66} ${92 * o.legs + 6}l-44 6l18 6l-16 14l26 -6l4 16l18 -22Z`, P.boneMid, 2.6)
        : K.path(K.smooth([[dx - 6, -66], [dx - 62, -74], [dx - 84, -34], [dx - 58, -4], [dx - 6, -8]], true), c) + K.path(`M${dx - 74} -10l-20 12l24 -4l8 6l10 -6l22 4l-14 -14Z`, P.boneMid, 2.6);
    s += leg(-60, P.dark);
    // Tail tuft and ruff behind the head.
    for (const [a, l] of [[172, 92], [190, 84], [156, 80]]) s += K.feather(-W * .8, -H * .5, l, 28, a, P.dark, { rim: P.soft });
    s += K.path(K.smooth([[-W, -H * .36], [-W * .86, -H * .84], [-W * .3, top], [W * .42, top + 4], [W * .98, -H * .66], [W * 1.02, -H * .28], [W * .6, -6], [-W * .5, -4]], true), P.dark);
    s += K.cloak([[-W * .92, -H * .62], [-W * .5, -H * .96], [0, -H * 1.02]], [{ n: 6, len: 74, w: 32, a0: 150, a1: 108, fill: P.mid, rim: P.rim, rimTo: 1 }], 3);
    s += K.cloak([[-W * .96, -H * .4], [-W * .6, -H * .66], [-W * .08, -H * .7]], [{ n: 6, len: 66, w: 30, a0: 142, a1: 100, fill: P.soft, rim: P.edge, rimTo: .7 }], 17);
    // Throat: pale skin that fills with light before it jumps.
    const sac = 34 + o.sac * 62;
    if (o.sac > .2) s += K.glow(W * .5, -H * .24 + 10, 110 + o.sac * 60, P.glow, .5 * o.sac);
    s += K.path(K.smooth([[W * .02, -H * .42], [W * .98, -H * .4], [W * .84, -H * .2 + sac * .55], [W * .4, -H * .24 + sac * .72], [W * .04, -H * .2 + sac * .3]], true), o.sac > .5 ? P.glowDeep : P.rim);
    if (o.sac > .5) s += K.path(K.smooth([[W * .3, -H * .32], [W * .74, -H * .3], [W * .62, -H * .2 + sac * .3], [W * .4, -H * .2 + sac * .34]], true), P.glow, 0, 'none');
    // Mouth: a line from ear to ear that opens like a trap.
    const jaw = `rotate(${o.jaw} ${K.f(-W * .06)} ${K.f(-H * .5)})`;
    if (o.jaw > 4) {
        s += K.path(`M${K.f(-W * .06)} ${K.f(-H * .5)}L${K.f(W * 1.0)} ${K.f(-H * .52 - o.jaw * 1.4)}L${K.f(W * .98)} ${K.f(-H * .34)}Z`, '#3a0f22');
        if (o.tongue > 0) { const L = 60 + o.tongue * 230; s += K.path(`M${K.f(W * .3)} ${K.f(-H * .46)}C${K.f(W * .7)} ${K.f(-H * .5)} ${K.f(W * .5 + L * .6)} ${K.f(-H * .3)} ${K.f(W * .4 + L)} ${K.f(-H * .4)}`, 'none', 22, P.line) + K.path(`M${K.f(W * .3)} ${K.f(-H * .46)}C${K.f(W * .7)} ${K.f(-H * .5)} ${K.f(W * .5 + L * .6)} ${K.f(-H * .3)} ${K.f(W * .4 + L)} ${K.f(-H * .4)}`, 'none', 14, '#c2456b') + `<circle cx="${K.f(W * .4 + L)}" cy="${K.f(-H * .4)}" r="17" fill="#e0668a" stroke="${P.line}" stroke-width="3"/>`; }
    }
    s += K.path(`M${K.f(-W * .04)} ${K.f(-H * .46)}C${K.f(W * .3)} ${K.f(-H * .36)} ${K.f(W * .8)} ${K.f(-H * .34)} ${K.f(W * 1.0)} ${K.f(-H * .44)}`, 'none', 4, P.line);
    let h = '';
    // Upper head: brow feathers like an owl's, two bulging eyes, a hooked nose.
    h += K.path(K.smooth([[-W * .1, -H * .52], [-W * .02, -H * .98], [W * .4, top - 4], [W * .84, -H * .9], [W * 1.12, -H * .6], [W * 1.02, -H * .42], [W * .5, -H * .4]], true), P.mid);
    h += K.path(K.smooth([[W * .02, -H * .84], [W * .4, top + 6], [W * .78, -H * .88], [W * .4, -H * .92]], true), P.rim, 0, 'none');
    h += K.path(`M${K.f(W * .92)} ${K.f(-H * .74)}C${K.f(W * 1.12)} ${K.f(-H * .78)} ${K.f(W * 1.3)} ${K.f(-H * .6)} ${K.f(W * 1.24)} ${K.f(-H * .36)}C${K.f(W * 1.16)} ${K.f(-H * .5)} ${K.f(W * 1.04)} ${K.f(-H * .52)} ${K.f(W * .94)} ${K.f(-H * .54)}Z`, P.bone, 3) + K.path(`M${K.f(W * .98)} ${K.f(-H * .57)}C${K.f(W * 1.1)} ${K.f(-H * .57)} ${K.f(W * 1.18)} ${K.f(-H * .52)} ${K.f(W * 1.23)} ${K.f(-H * .4)}`, "none", 3, P.boneMid);
    for (const [x, a, l] of [[.02, 214, 74], [.12, 236, 60], [.86, 318, 62]]) h += K.feather(W * x, top + 10, l * (1 + o.ruff * .5), 22, a - o.ruff * 12, P.dark, { rim: P.edge });
    for (const [ex, ey, r] of [[W * .2, top + 2, 25], [W * .68, top + 10, 28]]) {
        h += `<circle cx="${K.f(ex)}" cy="${K.f(ey)}" r="${r}" fill="${P.soft}" stroke="${P.line}" stroke-width="3"/>`;
        if (o.eye > 0) { h += K.glow(ex + 4, ey, 50, P.glow, .45 * o.eye) + `<ellipse cx="${K.f(ex + 4)}" cy="${K.f(ey)}" rx="${r - 8}" ry="${K.f((r - 8) * (1 - o.lid))}" fill="${P.glow}"/><ellipse cx="${K.f(ex + 8)}" cy="${K.f(ey)}" rx="4" ry="${K.f((r - 11) * (1 - o.lid))}" fill="${P.line}"/>`; }
        else h += K.path(`M${ex - 14} ${ey - 10}l24 20m0 -20l-24 20`, 'none', 4, P.line);
    }
    s += K.group(h, o.jaw > 4 ? `rotate(${-o.jaw * .55} ${K.f(-W * .06)} ${K.f(-H * .5)})` : '');
    s += leg(-18, P.mid);
    // Front foot.
    s += o.legs > .3 ? K.tube([[W * .62, -30], [W * .9, 6], [W * 1.1, -8]], [30, 14], P.soft) : K.tube([[W * .56, -44], [W * .7, -18], [W * .66, -4]], [32, 20], P.soft) + K.path(`M${K.f(W * .5)} -6l-8 8l20 -2l12 4l12 -4l20 2l-14 -12Z`, P.boneMid, 2.6);
    s = K.group(s, `translate(${GX} ${GY - o.up + o.hide * 132}) rotate(${o.tilt} 0 -60)`);
    if (o.hide > 0) s = `<clipPath id="g1"><rect width="${CW}" height="${GY}"/></clipPath><g clip-path="url(#g1)">${s}</g>` + K.path(`M${GX - 150} ${GY}C${GX - 70} ${GY - 12} ${GX + 110} ${GY - 12} ${GX + 190} ${GY}C${GX + 100} ${GY + 12} ${GX - 70} ${GY + 12} ${GX - 150} ${GY}Z`, '#0b1020', 3) + K.path(`M${GX - 100} ${GY - 2}C${GX - 40} ${GY - 9} ${GX + 80} ${GY - 9} ${GX + 140} ${GY - 2}`, 'none', 3, P.glowDeep);
    return s;
}
const clips = {
    hide: [{ hide: 1, lid: .3 }, { hide: 1.05, lid: .75 }],
    emerge: [{ hide: .6, ruff: .4 }, { hide: .2, sq: -.1, ruff: .8 }],
    idle: [{}, { sq: .08, sac: .12 }, { sq: .14, sac: .22 }, { sq: .06, sac: .1 }],
    puff: [{ sq: .3, sac: .5 }, { sq: .5, sac: .85, ruff: .6 }, { sq: .62, sac: 1.1, ruff: 1, eye: 1.6 }],
    leap: [{ sq: -.34, up: 96, legs: 1, tilt: -24 }, { sq: -.12, up: 96, legs: .7, tilt: 4 }, { sq: -.2, up: 96, legs: .5, tilt: 22 }],
    land: [{ sq: .8, ruff: 1 }, { sq: .4, ruff: .4 }],
    gape: [{ jaw: 12, sq: .1 }, { jaw: 34, sq: -.05, ruff: 1, eye: 1.5, tilt: -6 }],
    lash: [{ jaw: 30, tongue: 1, sq: .1, tilt: 3 }, { jaw: 26, tongue: .55, sq: .1 }],
    hit: [{ sq: .35, eye: 0, tilt: -12, jaw: 14 }],
};
const order = Object.entries(clips).flatMap(([k, v]) => v.map((p, i) => [`${k}_${i}`, p]));
if (require.main === module) {
    K.sheet(process.argv[3] || 'Temp/art/gulper.html', order.map(([, p]) => gulper(p)), CW, CH, 6, process.argv[2] || 'transparent');
    require('fs').writeFileSync('Temp/art/gulper.txt', JSON.stringify({ cw: CW, ch: CH, cols: 6, px: GX, py: GY, names: order.map(o => o[0]) }));
}