// The Mire's scenery. Muted on purpose: only the marsh lights and the water's edge carry colour,
// so an enemy's eyes are always the brightest thing in reach.
const K = require('./kit'); const { P, lerp, f } = K; const fs = require('fs');
const S = { ink: '#080a14', dark: '#0f1428', mid: '#18203c', soft: '#243055', rim: '#3a4a78', moss: '#33513a', mossHi: '#55793f', wood: '#1c1a2a', woodHi: '#39364d' };
const items = [];
const add = (name, w, h, draw, px = .5, py = 0) => items.push({ name, w, h, draw, px, py });

function blade(x, y, len, lean, w, c, rim) { // a reed leaf: rises, then gives up
    const tx = x + lean, ty = y - len, mx = x + lean * .15, my = y - len * .7;
    return K.path(`M${f(x - w / 2)} ${f(y)}C${f(mx - w / 2)} ${f(my)} ${f(x + lean * .5)} ${f(ty - len * .06)} ${f(tx)} ${f(ty + Math.abs(lean) * .5)}C${f(x + lean * .55)} ${f(ty + len * .05)} ${f(mx + w / 2)} ${f(my + len * .1)} ${f(x + w / 2)} ${f(y)}Z`, c, 2, S.ink) + (rim ? K.path(`M${f(x)} ${f(y - 6)}C${f(mx)} ${f(my)} ${f(x + lean * .45)} ${f(ty + len * .02)} ${f(tx * .5 + x * .5 + lean * .3)} ${f(ty + Math.abs(lean) * .22)}`, 'none', 2, rim) : '');
}
function reeds(w, h, n, seed, flat) {
    const r = K.rng(seed); let s = '';
    for (let i = 0; i < n; i++) { const x = w * (.2 + .6 * r()), l = h * (.45 + .4 * r()), lean = (r() - .5) * h * .5 * (1 - Math.abs(x / w - .5) * 1.1); s += blade(x, h, l, lean, 9 + r() * 7, flat || (i % 3 ? S.mid : S.dark), flat ? null : (i % 2 ? S.rim : null)); }
    for (let i = 0; i < n / 4; i++) { const x = w * (.2 + .6 * r()), l = h * (.72 + .2 * r()), t = (r() - .5) * 26; s += K.path(`M${f(x)} ${h}C${f(x)} ${f(h - l * .5)} ${f(x + t * .4)} ${f(h - l * .8)} ${f(x + t)} ${f(h - l)}`, 'none', 5, flat || S.ink) + K.path(`M${f(x)} ${h}C${f(x)} ${f(h - l * .5)} ${f(x + t * .4)} ${f(h - l * .8)} ${f(x + t)} ${f(h - l)}`, 'none', 2.4, flat || S.soft) + K.tube([[x + t * .75, h - l * .84], [x + t, h - l - 4]], [15, 11], flat || S.woodHi, 2.6); }
    return s;
}
function tree(w, h, seed, flat) { // a drowned tree: hooks for branches, moss for leaves
    const r = K.rng(seed), c = flat || S.wood; let s = '', moss = '';
    const trunk = K.bezier([w * .46, h], [w * .4, h * .66], [w * .6, h * .56], [w * .49, h * .36], 12);
    const limb = (p, a, len, wd, d) => {
        const e = [p[0] + Math.cos(a) * len, p[1] + Math.sin(a) * len], hook = (Math.cos(a) > 0 ? 1 : -1) * len * .25;
        const sp = K.bezier(p, [p[0] + Math.cos(a) * len * .5, p[1] + Math.sin(a) * len * .2], [e[0] - hook * .2, e[1] - len * .2], [e[0] + hook, e[1] + len * .16], 8);
        s += K.tube(sp, [wd, 3], c, flat ? 0 : 3);
        if (!flat) s += K.path(K.smooth(sp.slice(0, 7).map(q => [q[0], q[1] - wd * .22])), 'none', 2.4, S.woodHi);
        for (let i = 3; i < 9; i += 2) if (r() > .3) { const L = 26 + r() * 70; moss += K.path(`M${f(sp[i][0] - 7)} ${f(sp[i][1])}Q${f(sp[i][0] - 3 + r() * 6)} ${f(sp[i][1] + L * .7)} ${f(sp[i][0])} ${f(sp[i][1] + L)}Q${f(sp[i][0] + 6)} ${f(sp[i][1] + L * .5)} ${f(sp[i][0] + 8)} ${f(sp[i][1])}Z`, flat || (i % 4 === 1 ? S.moss : S.soft), flat ? 0 : 2, S.ink); }
        if (d > 0) for (const k of [4, 6]) limb(sp[k], a + (r() - .5) * 1.7, len * .5, wd * .45, d - 1);
    };
    for (const [i, a, l] of [[4, -2.7, .3], [6, -.5, .32], [8, -2.4, .28], [10, -.8, .27], [12, -1.95, .22], [12, -1.05, .2]]) limb(trunk[i], a, l * w, 30 - i, 1);
    for (const [x, d] of [[-1, 70], [-.4, 34], [.5, 40], [1, 84]]) s += K.tube([[w * .46 + x * 14, h - 74], [w * .46 + x * d * .7, h - 26], [w * .46 + x * d * 1.3, h + 4]], [26, 9], c, flat ? 0 : 3);
    s += K.tube(trunk, [66, 24], c, flat ? 0 : 3);
    if (!flat) { s += K.path(K.smooth(trunk.map((p, i) => [p[0] - lerp(22, 6, i / 12), p[1]])), 'none', 6, S.woodHi); s += K.path(`M${w * .47} ${h * .7}q14 -26 26 0q-8 40 -20 34q-12 -8 -6 -34Z`, S.ink, 2); }
    return s + moss;
}
function hut(w, h) { // the landmark: a crooked house on heron legs, seen from everywhere in the first cavern
    let s = '';
    for (const [x, k] of [[.18, -26], [.26, 14], [.76, -12], [.84, 26]]) s += K.tube([[w * x, h * .56], [w * x + k, h * .74], [w * x - k * .4, h]], [16, 9], S.mid, 2.5);
    s += K.path(`M${w * .22} ${h * .58}L${w * .27} ${h * .36}L${w * .74} ${h * .33}L${w * .8} ${h * .58}Z`, S.mid);
    for (let i = 0; i < 7; i++) s += K.path(`M${w * (.27 + i * .075)} ${h * .37}L${w * (.25 + i * .083)} ${h * .57}`, 'none', 2, S.dark);
    s += K.path(`M${w * .12} ${h * .42}C${w * .26} ${h * .32} ${w * .3} ${h * .2} ${w * .4} ${h * .1}C${w * .44} ${h * .03} ${w * .56} ${h * .0} ${w * .66} ${h * .05}C${w * .58} ${h * .06} ${w * .58} ${h * .12} ${w * .62} ${h * .19}C${w * .7} ${h * .29} ${w * .8} ${h * .34} ${w * .9} ${h * .37}C${w * .66} ${h * .4} ${w * .4} ${h * .4} ${w * .12} ${h * .42}Z`, S.dark);
    s += K.path(`M${w * .2} ${h * .385}C${w * .32} ${h * .3} ${w * .36} ${h * .18} ${w * .46} ${h * .08}`, 'none', 5, S.rim);
    s += K.path(`M${w * .16} ${h * .58}L${w * .86} ${h * .575}L${w * .84} ${h * .61}L${w * .18} ${h * .615}Z`, S.dark);
    // Shut and dark: it is asleep. The lit panes are pieces of their own, one for each lamp fed.
    for (const [x, y, k] of [[.38, .46, 1], [.6, .45, .8]]) s += K.path(`M${f(w * x - 17 * k)} ${f(h * y + 20 * k)}L${f(w * x - 19 * k)} ${f(h * y - 10 * k)}Q${f(w * x)} ${f(h * y - 34 * k)} ${f(w * x + 17 * k)} ${f(h * y - 11 * k)}L${f(w * x + 16 * k)} ${f(h * y + 19 * k)}Z`, S.ink) + K.path(`M${f(w * x)} ${f(h * y - 22 * k)}L${f(w * x)} ${f(h * y + 20 * k)}M${f(w * x - 18 * k)} ${f(h * y)}L${f(w * x + 17 * k)} ${f(h * y - 1)}`, 'none', 3, S.dark);
    s += K.path(`M${w * .8} ${h * .4}L${w * .8} ${h * .5}`, 'none', 2.4, S.ink) + K.path(`M${w * .8 - 7} ${h * .5}h14l3 16h-20Z`, S.soft, 2);
    return s;
}
function bog(w, h, seed) { // tileable: the ends meet
    const r = K.rng(seed), n = 8, pts = [...Array(n + 1)].map((_, i) => [i * w / n, 14 + (i % n ? (r() - .5) * 9 : 0)]);
    let s = K.path(K.smooth(pts) + `L${w} ${h}L0 ${h}Z`, '#0b1226', 0, 'none');
    s += K.path(K.smooth(pts.map(p => [p[0], p[1] + 12])) + `L${w} ${h}L0 ${h}Z`, '#0a0e1d', 0, 'none');
    s += K.path(K.smooth(pts), 'none', 5, P.glowDeep) + K.path(K.smooth(pts.map(p => [p[0], p[1] - 1.5])), 'none', 1.8, P.glow);
    for (let i = 0; i < 7; i++) { const x = w * (.08 + .84 * r()), y = 30 + r() * (h - 50), q = 3 + r() * 6; s += `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(q)}" ry="${f(q * .85)}" fill="none" stroke="${P.glowDeep}" stroke-width="1.8" opacity=".55"/>`; }
    for (let i = 0; i < 4; i++) { const x = w * (.1 + .8 * r()), y = 34 + r() * (h * .4); s += K.path(`M${f(x)} ${f(y)}q${f(20 + r() * 20)} -5 ${f(50 + r() * 30)} 0`, 'none', 2, S.rim, 'opacity=".6"'); }
    return s;
}
function lamp(w, h) {
    let s = K.tube([[w * .4, h], [w * .36, h * .6], [w * .44, h * .3], [w * .5, h * .12]], [15, 9], S.wood) + K.tube([[w * .49, h * .14], [w * .6, h * .05], [w * .74, h * .09], [w * .76, h * .17]], [10, 5], S.wood);
    s += K.path(`M${w * .76} ${h * .17}v14`, 'none', 2.4, S.ink) + K.glow(w * .76, h * .3, 70, P.glow, .75);
    s += K.path(`M${w * .76 - 13} ${h * .17 + 14}h26l5 34q-18 14 -36 0Z`, P.glowDeep) + K.path(`M${w * .76 - 6} ${h * .17 + 42}q-5 -14 6 -22q11 10 5 22Z`, P.glowHot, 0, 'none') + K.path(`M${w * .76 - 15} ${h * .17 + 14}h30l-6 -8h-18Z`, S.soft);
    return s + K.path(`M${w * .3} ${h}q${w * .1} -18 ${w * .2} 0Z`, S.moss, 2.4);
}
function platform(w, h, seed) { // a raft of roots with moss on its back
    const r = K.rng(seed), top = 20, body = 118; let s = '';
    for (let i = 0; i < w / 34; i++) { const x = 24 + r() * (w - 48), L = 30 + r() * (h - body - 34), t = (r() - .5) * 40; s += K.tube([[x, body - 16], [x + t * .4, body + L * .5], [x + t, body + L]], [13 + r() * 6, 2], i % 2 ? S.dark : S.wood, 2.4); }
    const low = []; const n = Math.max(4, Math.round(w / 60)); for (let i = n; i >= 0; i--) low.push([lerp(16, w - 16, i / n), body - 14 + Math.sin(i / n * Math.PI) * 18 + (r() - .5) * 14]);
    s += K.path(K.smooth([[8, top + 26], [22, top + 4], [w * .5, top], [w - 22, top + 4], [w - 8, top + 26], ...low], true), S.dark);
    for (let i = 0; i < w / 70; i++) { const x = 34 + r() * (w - 100), y = top + 48 + r() * 34; s += K.path(`M${f(x)} ${f(y)}q${f(20 + r() * 20)} ${f((r() - .5) * 24)} ${f(44 + r() * 30)} ${f((r() - .5) * 16)}`, 'none', 5, S.woodHi) + K.path(`M${f(x + 6)} ${f(y + 9)}q18 ${f((r() - .5) * 16)} 34 2`, 'none', 3, S.mid); }
    let d = `M2 ${top + 20}`; const m = Math.round(w / 15);
    for (let i = 0; i <= m; i++) { const x = lerp(2, w - 2, i / m); d += `L${f(x)} ${f(top - 4 + (i % 2 ? -5 - r() * 9 : 0))}`; }
    d += `L${w - 2} ${top + 20}`; for (let i = m; i >= 0; i--) { const x = lerp(2, w - 2, i / m); d += `L${f(x)} ${f(top + 18 + (i % 2 ? 6 + r() * 16 : 0))}`; }
    s += K.path(d + 'Z', S.moss, 2.8, S.ink) + K.path(`M10 ${top + 2}C${w * .3} ${top - 5} ${w * .7} ${top - 5} ${w - 10} ${top + 2}`, 'none', 6, S.mossHi);
    return s;
}
function hanging(w, h, seed) { const r = K.rng(seed); let s = ''; for (let i = 0; i < w / 20; i++) { const x = 10 + r() * (w - 20), L = h * (.25 + r() * .7), t = (r() - .5) * 50; s += K.tube([[x, -4], [x + t * .5, L * .5], [x + t, L]], [8 + r() * 9, 2], i % 3 ? S.dark : S.wood, 2.2); if (r() > .5) s += K.path(`M${f(x - 8)} -2Q${f(x)} ${f(L * .5)} ${f(x + 2)} ${f(L * .62)}Q${f(x + 8)} ${f(L * .3)} ${f(x + 10)} -2Z`, S.moss, 2, S.ink); } return s; }
function skyline(w, h, seed, c, tall) { // tileable far trees
    const r = K.rng(seed), n = Math.round(w / 46); let s = '';
    const edge = i => h * .66 + Math.sin(i / n * Math.PI * 2) * h * .05 + Math.sin(i / n * Math.PI * 6) * h * .02; let d = `M0 ${h}`; for (let i = 0; i <= n; i++) d += `L${f(i * w / n)} ${f(edge(i % n))}`;
    s += `<path d="${d}L${w} ${h}Z" fill="${c}"/>`;
    for (let i = 0; i < tall; i++) { const x = w * (.06 + .88 * (i + r() * .6) / tall), H = h * (.45 + r() * .4), W = H * .55; s += K.group(tree(W, H, seed * 7 + i, c), `translate(${f(x - W / 2)} ${f(h * .74 - H)})`); }
    for (let i = 0; i < w / 12; i++) { const x = r() * w * .96 + w * .02, L = 14 + r() * 40; s += `<path d="M${f(x)} ${f(h * .72)}q${f((r() - .5) * 8)} ${f(-L * .6)} ${f((r() - .5) * 26)} ${f(-L - h * .06)}l5 ${f(L + h * .06)}Z" fill="${c}"/>`; }
    return s;
}
function nest(w, h) { const r = K.rng(12); let s = ''; for (let i = 0; i < 46; i++) { const x = w * (.1 + .8 * r()), y = h * (.5 + .45 * r()), L = 60 + r() * 90, a = (r() - .5) * 1.1; s += K.tube([[x - Math.cos(a) * L / 2, y - Math.sin(a) * L / 2], [x, y - 6], [x + Math.cos(a) * L / 2, y + Math.sin(a) * L / 2]], [9, 4], i % 4 ? S.wood : S.soft, 2.2); if (i % 11 === 5) s += K.path(`M${f(x)} ${f(y)}q16 -26 40 -14q14 12 -2 24q-24 8 -38 -10Z`, P.boneMid, 2.6) + `<circle cx="${f(x + 26)}" cy="${f(y - 4)}" r="5" fill="${S.ink}"/>`; } return s; }
function lily(w, h) { return K.path(`M4 ${h * .5}C${w * .2} ${h * .1} ${w * .8} ${h * .1} ${w - 4} ${h * .5}C${w * .8} ${h * .92} ${w * .2} ${h * .92} 4 ${h * .5}Z`, S.moss, 2.6) + K.path(`M${w * .5} ${h * .5}L${w * .12} ${h * .36}M${w * .5} ${h * .5}L${w * .86} ${h * .34}M${w * .5} ${h * .5}L${w * .7} ${h * .8}`, 'none', 2, S.mossHi); }

add('reeds_a', 190, 240, (w, h) => reeds(w, h, 15, 3)); add('reeds_b', 280, 330, (w, h) => reeds(w, h, 22, 8)); add('reeds_c', 130, 150, (w, h) => reeds(w, h, 10, 15));
add('tree_a', 620, 760, (w, h) => tree(w, h, 4)); add('tree_b', 520, 620, (w, h) => tree(w, h, 21));
add('lamp', 230, 250, (w, h) => K.group(lamp(150, h), 'translate(40,0)')); add('nest', 620, 170, nest); add('lily', 110, 30, lily);
add('hang_a', 330, 260, (w, h) => hanging(w, h, 5), .5, 1); add('hang_b', 210, 170, (w, h) => hanging(w, h, 9), .5, 1); add('hang_c', 480, 340, (w, h) => hanging(w, h, 14), .5, 1);
for (const n of [5, 6, 7, 8, 10]) add(`platform_${n}`, n * 64 + 16, 230, (w, h) => platform(w, h, n * 3), .5, 1 - 20 / 230);
add('fore_reeds', 560, 520, (w, h) => reeds(w, h, 26, 31, '#04050b')); add('fore_tree', 700, 860, (w, h) => tree(w, h, 13, '#04050b'));
add('hut', 620, 720, hut); add('bog', 512, 128, (w, h) => bog(w, h, 6), .5, 1 - 14 / 128);

// The boss's own pieces: everything she throws is made of what she wears.
function quill(w, h) { return K.feather(6, h / 2, w - 14, h * .7, 0, P.soft, { rim: P.edge, sw: 3 }) + K.path(`M8 ${h / 2}L${w - 12} ${h / 2}`, 'none', 2.6, P.bone) + K.path(`M${w - 30} ${h / 2 - 5}L${w - 2} ${h / 2}L${w - 30} ${h / 2 + 5}Z`, P.bone, 2.4); }
function spear(w, h, seed) { const r = K.rng(seed); let s = ''; for (const [x, l, k] of [[.3, .72, -14], [.7, .8, 12], [.5, 1, 0]]) { const T = h * (1 - l) + 8; s += K.path(`M${f(w * x - 13)} ${h}C${f(w * x - 15)} ${f(h * .6)} ${f(w * x + k - 6)} ${f(lerp(T, h, .3))} ${f(w * x + k)} ${f(T)}C${f(w * x + k + 7)} ${f(lerp(T, h, .3))} ${f(w * x + 15)} ${f(h * .6)} ${f(w * x + 13)} ${h}Z`, x === .5 ? S.moss : S.dark, 3, S.ink) + K.path(`M${f(w * x + k)} ${f(T + 4)}L${f(w * x + k * .8 - 5)} ${f(T + 46)}L${f(w * x + k * .8 + 6)} ${f(T + 46)}Z`, P.glow, 0, 'none'); for (let i = 0; i < 4; i++) { const y = lerp(T + 70, h - 20, i / 4), d = i % 2 ? 1 : -1; s += K.path(`M${f(w * x + d * 6)} ${f(y)}l${d * 18} -12l${-d * 10} 22Z`, S.mossHi, 2.2, S.ink); } } return s; }
function wisp(w, h, k) { const c = w / 2, y = h * .62; return K.glow(c, y, w * .48, P.glow, .8) + K.path(`M${c - 24} ${y}C${c - 26} ${y - 22} ${c - 12 + k * 4} ${y - 30} ${c - 4 + k * 8} ${y - 58}C${c + 8 + k * 3} ${y - 36} ${c + 26} ${y - 22} ${c + 24} ${y}C${c + 22} ${y + 28} ${c - 22} ${y + 28} ${c - 24} ${y}Z`, P.glow, 3, P.glowDeep) + K.path(`M${c - 12} ${y + 4}C${c - 12} ${y - 10} ${c - 2} ${y - 14} ${c + k * 3} ${y - 28}C${c + 6} ${y - 14} ${c + 13} ${y - 8} ${c + 12} ${y + 4}C${c + 10} ${y + 16} ${c - 10} ${y + 16} ${c - 12} ${y + 4}Z`, P.glowHot, 0, 'none') + `<ellipse cx="${c - 8}" cy="${y - 1}" rx="3.4" ry="6" fill="${S.ink}"/><ellipse cx="${c + 8}" cy="${y - 1}" rx="3.4" ry="6" fill="${S.ink}"/>`; }
function gate(w, h, seed) { const r = K.rng(seed); let s = ''; for (let i = 0; i < 9; i++) { const x0 = w * r(), x1 = w * r(), sp = K.bezier([x0, -6], [w * r(), h * .3], [w * r(), h * .7], [x1, h + 6], 10); s += K.tube(sp, [18, 13], i % 3 ? S.wood : S.moss, 3); for (let j = 1; j < 10; j++) { const d = j % 2 ? 1 : -1; s += K.path(`M${f(sp[j][0] + d * 6)} ${f(sp[j][1] - 6)}l${d * 17} -5l${-d * 13} 15Z`, S.woodHi, 2.2, S.ink); } } return s; }
function bubbles(w, h, k) { const r = K.rng(40 + k); let s = K.path(`M4 ${h - 8}C${w * .25} ${h - 26} ${w * .75} ${h - 26} ${w - 4} ${h - 8}C${w * .75} ${h} ${w * .25} ${h} 4 ${h - 8}Z`, '#0b1226', 3, P.glowDeep); for (let i = 0; i < 8; i++) { const x = w * (.16 + .68 * r()), y = h - 18 - r() * (h - 44), q = 4 + r() * 10; s += `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(q)}" ry="${f(q * .9)}" fill="${P.glowDeep}" fill-opacity=".35" stroke="${P.glow}" stroke-width="2.4"/>`; } return s; }
add('quill', 150, 44, quill); add('spear', 120, 300, (w, h) => spear(w, h, 2)); add('wisp_0', 150, 150, (w, h) => wisp(w, h, -1), .5, .38); add('wisp_1', 150, 150, (w, h) => wisp(w, h, 1), .5, .38);
add('gate', 150, 420, (w, h) => gate(w, h, 7)); add('bubbles_0', 170, 90, (w, h) => bubbles(w, h, 0)); add('bubbles_1', 170, 90, (w, h) => bubbles(w, h, 1));
items.find(i => i.name === 'quill').py = .5;

function door(w, h) { // planks lashed with root: the latch and the light are both on the far side
    let s = ''; for (let i = 0; i < 4; i++) s += K.path(`M${f(8 + i * (w - 16) / 4)} ${10 + (i * 7) % 16}L${f(6 + (i + 1) * (w - 16) / 4)} ${14 + (i * 11) % 13}L${f(8 + (i + 1) * (w - 16) / 4)} ${h}L${f(8 + i * (w - 16) / 4)} ${h}Z`, i % 2 ? S.wood : S.woodHi, 3, S.ink);
    for (const y of [.22, .52, .8]) s += K.tube([[0, h * y + 6], [w * .5, h * y - 5], [w, h * y + 4]], [15, 13], S.moss, 3);
    return s + K.path(`M${w * .62} ${h * .4}h16v26h-16Z`, P.boneMid, 3) + K.path(`M${w * .3} ${h * .3}q14 -20 26 0q-4 18 -13 24q-11 -8 -13 -24Z`, P.glowDeep, 3);
}
add('door', 110, 390, door);
// What holds things up. Nothing in the Mire floats: a ledge stands on posts or hangs on ropes.
function post(w, h) { return K.path(`M${w * .28} -4C${w * .2} ${h * .3} ${w * .36} ${h * .6} ${w * .24} ${h + 4}L${w * .74} ${h + 4}C${w * .84} ${h * .6} ${w * .66} ${h * .3} ${w * .76} -4Z`, S.wood, 2.6, S.ink) + K.path(`M${w * .42} 0C${w * .36} ${h * .3} ${w * .48} ${h * .6} ${w * .4} ${h}`, 'none', 3, S.woodHi) + K.path(`M${w * .2} ${h * .3}q${w * .3} 9 ${w * .62} 0l0 12q${-w * .3} 9 ${-w * .62} 0Z`, S.moss, 2.2, S.ink); }
function rope(w, h) { let s = K.path(`M${w / 2} -4L${w / 2} ${h + 4}`, 'none', 9, S.ink) + K.path(`M${w / 2} -4L${w / 2} ${h + 4}`, 'none', 5, S.woodHi); for (let y = 6; y < h; y += 16) s += K.path(`M${w / 2 - 3} ${y + 6}l6 -7`, 'none', 2, S.ink); return s; }
function trunk(w, h, seed) { // a dead giant, too big to see the top of
    const r = K.rng(seed), L = [], R = []; for (let i = 0; i <= 8; i++) { const y = lerp(-6, h + 6, i / 8), k = 1 + Math.pow(Math.abs(i / 8 - .45) * 1.7, 3) * .5; L.push([w / 2 - w * .27 * k + (r() - .5) * 18, y]); R.unshift([w / 2 + w * .27 * k + (r() - .5) * 18, y]); }
    let s = K.path(K.smooth([...L, ...R], true), S.dark, 4, S.ink);
    for (let i = 0; i < 9; i++) { const x = w * (.3 + .4 * r()), y = h * r() * .7, l = h * (.12 + r() * .2); s += K.path(`M${f(x)} ${f(y)}q${f((r() - .5) * 30)} ${f(l / 2)} ${f((r() - .5) * 16)} ${f(l)}`, 'none', 4, S.mid); }
    s += K.path(`M${w * .44} ${h * .5}q24 -46 54 0q-6 66 -30 58q-24 -10 -24 -58Z`, S.ink, 3) + K.path(`M${w * .3} ${h * .78}q${w * .2} -34 ${w * .42} 4q-4 20 -${w * .21} 16q-${w * .19} 2 -${w * .21} -20Z`, S.moss, 3, S.ink);
    return s;
}
function lilypad(w, h) { // a leaf broad enough to stand on, and the stem it rose on
    return K.tube([[w * .5, 44], [w * .44, h * .4], [w * .55, h * .7], [w * .5, h + 6]], [26, 15], S.moss, 3) + K.path(`M6 26C${w * .2} 4 ${w * .8} 4 ${w - 6} 26C${w * .82} 66 ${w * .6} 74 ${w * .5} 76C${w * .4} 74 ${w * .18} 66 6 26Z`, S.moss, 3.4, S.ink)
        + [.2, .35, .65, .8].map(k => K.path(`M${w * .5} 70Q${w * (k * .6 + .2)} 46 ${w * k} 22`, 'none', 2.6, S.mossHi)).join('') + K.path(`M10 25C${w * .2} 6 ${w * .8} 6 ${w - 10} 25`, 'none', 6, P.glowDeep) + K.path(`M22 21C${w * .24} 8 ${w * .76} 8 ${w - 22} 21`, 'none', 2.4, P.glow);
}
function house(w, h, seed) { // a drowned house: only the windows still remember
    const r = K.rng(seed); let s = K.path(`M${w * .1} 0L${w * .9} 0L${w * .94} ${h}L${w * .05} ${h}Z`, S.mid, 3.4, S.ink);
    for (let y = 24; y < h; y += 34) s += K.path(`M${w * .1} ${f(y + r() * 8)}L${w * .9} ${f(y + r() * 8)}`, 'none', 2, S.dark);
    for (const x of [.13, .5, .87]) if (w > 300 || x !== .5) s += K.path(`M${w * x - 8} 0h16L${w * x + 10} ${h}h-20Z`, S.wood, 2.6, S.ink);
    const cols = w > 300 ? [.31, .69] : [.5]; let n = 0;
    for (let y = 92; y < h - 130; y += 170) for (const x of cols) { const on = (n++ + seed) % 3 === 0, X = w * x; s += (on ? K.glow(X, y, 82, P.glow, .5) : '') + K.path(`M${X - 27} ${y + 38}L${X - 29} ${y - 18}Q${X} ${y - 52} ${X + 28} ${y - 20}L${X + 26} ${y + 37}Z`, on ? '#cfe86a' : S.ink, 3.2, S.ink) + K.path(`M${X} ${y - 34}V${y + 36}M${X - 27} ${y + 4}H${X + 27}`, 'none', 4, S.dark); if (!on && n % 2) s += K.path(`M${X - 34} ${y - 14}L${X + 34} ${y + 20}`, 'none', 9, S.woodHi); }
    return s + K.path(`M0 ${h}C${w * .1} ${h - 66} ${w * .3} ${h - 30} ${w * .5} ${h - 58}C${w * .7} ${h - 84} ${w * .9} ${h - 30} ${w} ${h}Z`, S.moss, 3, S.ink);
}
function roof(w, h) { // flat along the ridge, because someone has to run on it
    let s = K.path(`M${w * .06} 14L${w * .94} 14L${w - 4} ${h - 10}L4 ${h - 10}Z`, S.dark, 3.4, S.ink); const n = Math.round(w / 34);
    for (let row = 0; row < 3; row++) for (let i = 0; i <= n; i++) { const y = 30 + row * (h - 44) / 3, x = 8 + (i + (row % 2) * .5) * (w - 40) / n; s += K.path(`M${f(x)} ${f(y)}h30v18q-15 13 -30 0Z`, (i * 7 + row * 3) % 5 ? S.soft : S.moss, 2.4, S.ink); }
    return s + K.path(`M${w * .04} 9H${w * .96}V24H${w * .04}Z`, S.woodHi, 3, S.ink) + K.path(`M${w * .06} 11H${w * .94}`, 'none', 3, S.rim);
}
function planks(w, h) { let s = ''; const n = Math.round(w / 60); for (let i = 0; i < n; i++) s += K.path(`M${f(4 + i * (w - 8) / n)} ${10 + (i * 5) % 7}H${f(1 + (i + 1) * (w - 8) / n)}V${44 + (i * 7) % 11}H${f(5 + i * (w - 8) / n)}Z`, i % 2 ? S.wood : S.woodHi, 3, S.ink); return s + K.path(`M2 52H${w - 2}V68H2Z`, S.wood, 3, S.ink) + K.path(`M14 12H${w - 14}`, 'none', 3, S.rim); }
function cage(w, h) { let s = K.path(`M${w / 2} 0V${h * .3}`, 'none', 5, S.woodHi) + K.path(`M${w * .12} ${h * .5}Q${w * .5} ${h * .16} ${w * .88} ${h * .5}Z`, S.wood, 3, S.ink); for (const x of [.16, .33, .5, .67, .84]) s += K.path(`M${w * x} ${h * .48}Q${w * (x + (x - .5) * .2)} ${h * .72} ${w * x} ${h * .94}`, 'none', 5, S.woodHi); return s + K.path(`M${w * .1} ${h * .92}H${w * .9}V${h - 3}H${w * .1}Z`, S.wood, 3, S.ink) + K.path(`M${w * .4} ${h * .92}q12 -30 26 0Z`, P.boneMid, 2.4); }
function sign(w, h) { let s = K.tube([[w * .5, h], [w * .47, h * .5], [w * .5, 6]], [20, 13], S.wood); for (const [y, d, l] of [[.16, 1, .44], [.32, -1, .4], [.48, 1, .36], [.64, -1, .42]]) s += K.path(`M${w * .5} ${h * y - 15}L${w * (.5 + d * l)} ${h * y - 12}L${w * (.5 + d * (l + .06))} ${h * y + 2}L${w * (.5 + d * l)} ${h * y + 15}L${w * .5} ${h * y + 13}Z`, S.woodHi, 3, S.ink); const g = (x, y, d) => K.path(d, 'none', 3.4, P.boneMid, `transform="translate(${f(w * x)} ${f(h * y)})"`); return s + g(.7, .16, 'M4 -7a7 7 0 1 0 5 11a8 8 0 0 1 -5 -11') + g(.32, .32, 'M-8 5q8 -16 16 0ZM-5 -5v0M5 -5v0') + g(.68, .48, 'M-8 6V-2L0 -8L8 -2V6Z') + g(.3, .64, 'M-8 -6L8 6M-8 6L8 -6M-9 0H9'); }
function shells(w, h) { let s = ''; for (const [x, k, a] of [[.2, 1, -14], [.5, 1.3, 8], [.8, .9, 20]]) s += K.path(`M-22 0C-26 -22 -20 -34 -14 -38L-6 -28L2 -42L9 -29L17 -36C24 -22 24 -12 20 0Z`, P.boneMid, 3, S.ink, `transform="translate(${w * x} ${h}) rotate(${a}) scale(${k})"`); return s; }
function eyes(w, h) { return [.28, .72].map(x => K.glow(w * x, h / 2, 26, P.glow, .7) + `<ellipse cx="${w * x}" cy="${h / 2}" rx="13" ry="10" fill="${P.glow}"/><ellipse cx="${w * x}" cy="${h / 2}" rx="3.6" ry="9" fill="${S.ink}"/>`).join(''); }
add('post', 40, 256, post, .5, .5); add('rope', 20, 256, rope, .5, .5); add('trunk', 420, 1000, (w, h) => trunk(w, h, 5));
add('lilypad', 400, 380, lilypad, .5, 1 - 16 / 380);
add('house_7', 448, 460, (w, h) => house(w, h, 3), .5, 1); add('house_10', 448, 650, (w, h) => house(w, h, 5), .5, 1); add('house_14', 256, 900, (w, h) => house(w, h, 6), .5, 1); add('house_4', 256, 460, (w, h) => house(w, h, 7), .5, 1);
add('roof_7', 500, 120, roof, .5, 1 - 10 / 120); add('roof_4', 300, 120, roof, .5, 1 - 10 / 120); add('plank_4', 264, 74, planks, .5, 1 - 11 / 74);
add('pane', 150, 150, (w, h) => { const x = w / 2, y = h / 2; return K.glow(x, y, 74, P.glow, .7) + K.path(`M${x - 17} ${y + 20}L${x - 19} ${y - 10}Q${x} ${y - 34} ${x + 17} ${y - 11}L${x + 16} ${y + 19}Z`, '#cfe86a') + K.path(`M${x} ${y - 22}V${y + 20}M${x - 18} ${y}H${x + 17}`, 'none', 3, S.dark); }, .5, .5); add('cage', 130, 230, cage, .5, 1); add('sign', 230, 270, sign); add('shells', 210, 66, shells); add('eyes', 110, 60, eyes, .5, .5);

// A slab that light has already found the way through. 5 x 1.75 units: only a Light Dive breaks it.
function cracked(w, h) {
    let s = K.path(`M2 14Q${w * .25} 6 ${w * .5} 11T${w - 2} 13L${w - 6} ${h - 26}L${w * .8} ${h - 8}L${w * .62} ${h - 22}L${w * .42} ${h - 4}L${w * .2} ${h - 20}L6 ${h - 12}Z`, S.soft, 4, S.ink);
    s += K.path(`M6 17Q${w * .25} 9 ${w * .5} 14T${w - 6} 16`, 'none', 5, S.rim);
    const cracks = [`M${w * .5} 14L${w * .46} 40L${w * .54} 62L${w * .49} ${h - 10}`, `M${w * .47} 42L${w * .34} 52L${w * .28} 80L${w * .2} 88`, `M${w * .53} 60L${w * .68} 48L${w * .74} 74L${w * .84} 84`, `M${w * .2} 14L${w * .24} 36L${w * .16} 56`, `M${w * .8} 14L${w * .77} 34L${w * .86} 50`];
    for (const c of cracks) s += K.path(c, 'none', 11, '#8f6bd6', 'opacity=".4"') + K.path(c, 'none', 4.5, '#ead9ff');
    return s;
}
add('cracked', 320, 112, cracked, .5, 1 - 12 / 112);

function pack(list, W, file, bg) { // rows, tallest first
    let x = 0, y = 0, row = 0, s = ''; const out = [];
    for (const it of [...list].sort((a, b) => b.h - a.h)) { if (x + it.w + 4 > W) { x = 0; y += row + 4; row = 0; } s += `<svg x="${x}" y="${y}" width="${it.w}" height="${it.h}" viewBox="0 0 ${it.w} ${it.h}" overflow="hidden">${it.draw(it.w, it.h)}</svg>`; out.push({ name: it.name, x, y, w: it.w, h: it.h, px: it.px, py: it.py }); x += it.w + 4; row = Math.max(row, it.h); }
    const H = Math.ceil((y + row) / 4) * 4, G = c => `<radialGradient id="g${c.slice(1)}"><stop offset="0" stop-color="${c}"/><stop offset=".35" stop-color="${c}" stop-opacity=".45"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`;
    fs.writeFileSync(file, `<!doctype html><style>html,body{margin:0;background:${bg};overflow:hidden}</style><svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><defs>${G(P.glow)}${G('#dfe9ff')}</defs>${s}</svg>`);
    fs.writeFileSync(file.replace(/\.html$/, '.txt'), JSON.stringify({ w: W, h: H, items: out })); console.log(file, W, H);
}
const bg = process.argv[2] || 'transparent', tag = process.argv[3] || '';
fs.mkdirSync('Temp/art', { recursive: true });
pack(items, 3000, `Temp/art/mire${tag}.html`, bg);
const far = [];
const addFar = (name, w, h, draw) => far.push({ name, w, h, draw, px: .5, py: .5 });
addFar('far_1', 2000, 700, (w, h) => skyline(w, h, 3, '#ffffff', 6)); addFar('far_2', 2000, 700, (w, h) => skyline(w, h, 9, '#ffffff', 5)); addFar('far_3', 2000, 700, (w, h) => skyline(w, h, 17, '#ffffff', 4));
addFar('moon', 420, 420, (w, h) => K.glow(w / 2, h / 2, 205, '#dfe9ff', .55) + `<circle cx="${w / 2}" cy="${h / 2}" r="74" fill="#cfdcff"/><circle cx="${w / 2 + 26}" cy="${h / 2 - 14}" r="13" fill="#b4c4ee"/><circle cx="${w / 2 - 24}" cy="${h / 2 + 20}" r="20" fill="#b9c8f0"/>`);
pack(far, 2000, `Temp/art/mire_far${tag}.html`, bg);