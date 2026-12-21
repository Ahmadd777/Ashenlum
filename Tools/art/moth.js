// The Gloommoth: a moth with feathers for scales. Shut, it is a scrap of dark; open, its wings are
// two staring eyes, and the stare is the warning before the flash.
// Its question to the player: can you back off when something tells you to?
const K = require('./kit'); const { P, lerp } = K;
const CW = 560, CH = 440, GX = 280, GY = 220;

function wing(side, o, back) {
    const k = o.open, flap = o.flap, L = back ? 128 : 176, n = back ? 5 : 7; let s = '';
    const spread = lerp(.35, 1, k), base = (back ? lerp(70, 34, k) : lerp(24, -12, k)) - flap * (back ? 22 : 40);
    for (let i = n - 1; i >= 0; i--) { const t = i / (n - 1); s += K.feather(12, back ? 14 : -6, L * (1 - Math.abs(t - .35) * .32) * lerp(.8, 1, k), back ? 40 : 46, base + t * lerp(34, back ? 58 : 66, k) * spread, i % 2 ? P.mid : (back ? P.dark : P.soft), { rim: back ? P.soft : P.edge }); }
    if (!back) {
        const a = K.rad(base + 26 * spread), ex = 12 + Math.cos(a) * 96, ey = -6 + Math.sin(a) * 96, r = lerp(13, 34, k);
        if (o.stare > 0) s += K.glow(ex, ey, 60 + o.stare * 50, P.glow, .75 * o.stare);
        s += `<ellipse cx="${K.f(ex)}" cy="${K.f(ey)}" rx="${K.f(r)}" ry="${K.f(r * .82)}" fill="${P.line}"/><ellipse cx="${K.f(ex)}" cy="${K.f(ey)}" rx="${K.f(r * .74)}" ry="${K.f(r * .6)}" fill="${o.stare > .3 ? P.glow : P.glowDeep}"/><ellipse cx="${K.f(ex)}" cy="${K.f(ey)}" rx="${K.f(r * (o.stare > .8 ? .14 : .3))}" ry="${K.f(r * .5)}" fill="${P.line}"/>`;
    }
    return K.group(s, side < 0 ? 'scale(-1 1)' : '');
}
function moth(pose) {
    const o = { open: .55, flap: 0, stare: 0, bob: 0, tilt: 0, dead: 0, ...pose }; let s = '';
    if (o.burst) s += K.glow(0, 0, 210, P.glowHot, .9);
    s += wing(-1, o, true) + wing(1, o, true) + wing(-1, o, false) + wing(1, o, false);
    // Body: three tufts tapering to a hook.
    s += K.path(K.smooth([[-20, -18], [20, -18], [22, 26], [12, 66], [16, 96], [2, 84], [-12, 60], [-22, 24]], true), P.dark);
    for (const [y, w, c] of [[52, 20, P.mid], [32, 26, P.soft], [10, 32, P.mid]]) for (const a of [118, 90, 62]) s += K.feather((90 - a) * .35, y, 34, w * .7, a, c, { rim: P.rim });
    s += K.path(K.smooth([[-24, -28], [-14, -52], [14, -52], [24, -28], [12, -8], [-12, -8]], true), P.soft);
    for (const d of [-1, 1]) {
        s += K.path(`M${d * 8} -48C${d * 18} -84 ${d * 40} -96 ${d * 66} -${92 + o.open * 14}`, 'none', 4, P.line);
        for (let i = 1; i < 6; i++) { const t = i / 6, x = d * lerp(12, 64, t), y = -lerp(62, 92 + o.open * 14, Math.sqrt(t)); s += K.feather(x, y, 22 - t * 8, 7, d > 0 ? 70 : 110, P.rim, { sw: 1.4 }) + K.feather(x, y, 20 - t * 8, 7, d > 0 ? -60 : -120, P.rim, { sw: 1.4 }); }
        s += `<ellipse cx="${d * 11}" cy="-31" rx="7" ry="9" fill="${o.dead ? P.line : P.bone}" stroke="${P.line}" stroke-width="2.4"/>`;
    }
    return K.group(s, `translate(${GX} ${GY + o.bob}) rotate(${o.tilt})`);
}
const clips = {
    fly: [{ flap: .9, bob: 6 }, { flap: .3, bob: 0 }, { flap: -.7, bob: -8, open: .5 }, { flap: -.2, bob: -4 }],
    stare: [{ open: .8, flap: .2, stare: .4 }, { open: 1, flap: .15, stare: .8, bob: -4 }, { open: 1.08, flap: .1, stare: 1.2, bob: -6 }],
    burst: [{ open: 1.1, flap: -.2, stare: 1.3, burst: 1 }, { open: .9, flap: -.5, stare: .3 }],
    dive: [{ open: .12, flap: .7, tilt: 24 }],
    hit: [{ open: .3, flap: -.6, tilt: -20, dead: 1 }],
};
const order = Object.entries(clips).flatMap(([k, v]) => v.map((p, i) => [`${k}_${i}`, p]));
if (require.main === module) {
    K.sheet(process.argv[3] || 'Temp/art/moth.html', order.map(([, p]) => moth(p)), CW, CH, 4, process.argv[2] || 'transparent');
    require('fs').writeFileSync('Temp/art/moth.txt', JSON.stringify({ cw: CW, ch: CH, cols: 4, px: GX, py: GY, names: order.map(o => o[0]) }));
}