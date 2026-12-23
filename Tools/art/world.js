// Things that belong to no single region: the graves that hold the weapons, the smith, and the
// gate of the five seals.   node Tools/art/world.js [background]
const K = require('./kit'); const { f, lerp, path, smooth, feather } = K;
const S = { ink: '#08080c', a: '#6e7078', b: '#8c8f99', c: '#54565e', d: '#3e4047', e: '#b4b7c2' }, items = [];
const add = (name, w, h, draw, px = .5, py = 0) => items.push({ name, w, h, draw, px, py });
const st = (d, c, w = 5) => path(d, c, w, S.ink), ln = (d, w = 5, c = S.e) => path(d, 'none', w, c);

// A bird in armour, on one knee, that died holding what it guards. Its hands meet at (210, 268).
function grave(w, h) {
    let s = '';
    // the mound, with older swords nobody came for
    for (const [x, a, l] of [[52, -14, 120], [96, 9, 150], [352, 12, 135], [392, -7, 100]]) s += K.group(st(`M-5 0L-6 ${-l}L0 ${-l - 14}L6 ${-l}L5 0Z`, S.d, 4) + st(`M-22 ${-l * .62}H22V${-l * .62 + 9}H-22Z`, S.d, 4), `translate(${x} ${h - 22}) rotate(${a}) scale(1 -1) translate(0 ${l})`);
    s += st(`M8 ${h}Q40 ${h - 46} 120 ${h - 54}Q210 ${h - 74} 310 ${h - 52}Q396 ${h - 40} 428 ${h}Z`, S.d);
    s += st(`M70 ${h - 30}L84 ${h - 66}L346 ${h - 66}L362 ${h - 30}Z`, S.c) + ln(`M92 ${h - 59}H338`, 5);
    // folded wings behind him
    for (const m of [0, 1]) { let g = ''; for (let i = 0; i < 6; i++) g += feather(150 - i * 9, 176 + i * 12, 250 - i * 16, 40, 112 - i * 5, [S.c, S.d][i % 2], { rim: m ? null : S.a, sw: 4 }); s += K.group(g, m ? 'translate(420 0) scale(-1 1)' : ''); }
    // body, one knee up
    s += st(K.smooth([[132, h - 66], [122, 300], [146, 214], [210, 190], [274, 214], [298, 300], [288, h - 66]], true), S.a);
    s += st(`M124 ${h - 66}L132 ${h - 150}Q176 ${h - 196} 214 ${h - 160}L206 ${h - 66}Z`, S.b) + ln(`M136 ${h - 138}Q172 ${h - 178} 200 ${h - 158}`, 5);
    s += st(`M226 ${h - 66}L236 ${h - 104}Q290 ${h - 134} 330 ${h - 96}L334 ${h - 66}Z`, S.c);
    for (let r = 0; r < 3; r++) for (let i = 0; i < 5 - r; i++) { const x = 166 + r * 11 + i * 22, y = 226 + r * 28; s += st(`M${x - 12} ${y}Q${x - 11} ${y + 26} ${x} ${y + 36}Q${x + 11} ${y + 26} ${x + 12} ${y}Z`, r % 2 ? S.b : S.a, 3.4); }
    // arms down to the grip
    s += K.tube([[136, 222], [128, 262], [160, 286], [204, 272]], [48, 40, 34, 26], S.b, 5) + K.tube([[284, 222], [292, 262], [260, 286], [216, 272]], [48, 40, 34, 26], S.a, 5) + ln('M120 226Q116 262 150 284', 5);
    for (const [x, m] of [[136, 1], [284, -1]]) s += st(`M${x - 40 * m} 232Q${x - 34 * m} 186 ${x + 6 * m} 182Q${x + 34 * m} 190 ${x + 32 * m} 226Z`, m > 0 ? S.b : S.a) + ln(`M${x - 32 * m} 222Q${x - 26 * m} 194 ${x + 4 * m} 190`, 4);
    // the head, bowed, hood and beak
    s += st(K.smooth([[154, 176], [146, 120], [176, 74], [224, 70], [262, 104], [262, 160], [214, 196]], true), S.b) + st('M190 142Q214 128 244 142L224 206Q212 226 200 204Z', S.a) + ln('M200 150Q206 180 210 204', 4) + ln('M158 150Q152 102 188 82', 5);
    s += st('M176 76Q170 38 200 16Q196 44 216 70Z', S.c) + st('M208 70Q212 36 242 26Q232 48 240 78Z', S.c);
    s += ln('M176 134L196 142M238 142L254 132', 6, S.ink);
    // age
    s += ln('M236 296l16 34l-14 26l22 40M160 244l-14 24M262 112l-18 14l8 18', 5, S.ink);
    for (const [x, q] of [[22, 20], [400, 26], [366, 15]]) s += st(`M${x - q} ${h}L${x - q * .7} ${h - q * .8}L${x + q * .2} ${h - q}L${x + q} ${h}Z`, S.c, 4);
    return s;
}
// The empty hands' own light: a soft halo laid behind the weapon while it still stands there.
add('grave', 436, 520, grave, 210 / 436, 0);
add('halo', 300, 420, (w, h) => `<radialGradient id="hl"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".45" stop-color="#fff" stop-opacity=".28"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><ellipse cx="${w / 2}" cy="${h / 2}" rx="${w / 2}" ry="${h / 2}" fill="url(#hl)"/>`, .5, .5);

// THE SMITH: a big old owl who stayed when the forge went cold. Four breaths and a hammer blow.
const Q = { ink: '#0b0709', dark: '#241a1b', mid: '#392a2a', soft: '#5a4139', rim: '#8d6a58', edge: '#c39a7b', apron: '#5e3426', brass: '#a8763a', hot: '#ffb347', iron: '#4a4a55', ironE: '#9a9aa8' };
function smith(o) {
    let s = ''; const up = o.up || 0, b = o.b || 0;
    s += path(`M60 392Q200 372 350 392Z`, Q.ink, 0, 'none');
    for (const x of [128, 196]) s += path(`M${x - 26} 372q8 -26 26 -26q22 0 34 26l-10 12h-44Z`, Q.brass, 4, Q.ink);
    s += path(smooth([[78, 356], [62, 262], [84, 170 - b], [160, 132 - b], [238, 168 - b], [260, 262], [246, 356], [160, 372]], true), Q.mid, 5, Q.ink);
    for (let r = 0; r < 4; r++) for (let i = 0; i < 6; i++) s += feather(92 + i * 27 + (r % 2) * 12, 176 + r * 40 - b, 56, 30, 92, r % 2 ? Q.mid : Q.soft, { rim: i < 2 ? Q.rim : null, sw: 3 });
    s += path(`M104 ${218 - b}Q160 ${240 - b} 218 ${218 - b}L230 352Q160 374 92 352Z`, Q.apron, 5, Q.ink) + path(`M112 ${226 - b}Q160 ${246 - b} 210 ${226 - b}`, 'none', 5, Q.edge) + path('M130 292H190V322Q160 332 130 322Z', Q.dark, 4, Q.ink);
    // far wing on the anvil
    s += K.tube([[92, 196 - b], [56, 254], [96, 300]], [56, 48, 30], Q.dark, 5);
    // the head: round, tufted, tired eyes
    const H = 104 - b * 1.4;
    s += path(smooth([[88, H + 24], [80, H - 36], [120, H - 78], [204, H - 78], [242, H - 34], [234, H + 26], [162, H + 54]], true), Q.soft, 5, Q.ink);
    for (const m of [-1, 1]) s += feather(162 + m * 58, H - 58, 62, 26, m < 0 ? 238 : 302, Q.mid, { rim: Q.rim, sw: 4 });
    for (const m of [-1, 1]) { const x = 162 + m * 36; s += `<circle cx="${x}" cy="${f(H - 14)}" r="33" fill="${Q.rim}" stroke="${Q.ink}" stroke-width="4"/><circle cx="${x}" cy="${f(H - 12)}" r="17" fill="${Q.hot}" stroke="${Q.ink}" stroke-width="3.4"/><circle cx="${x + 4}" cy="${f(H - 11)}" r="7" fill="${Q.ink}"/>` + path(`M${x - 32} ${f(H - 24 + (o.blink ? 20 : 0))}Q${x} ${f(H - 46 + (o.blink ? 20 : 0))} ${x + 32} ${f(H - 24 + (o.blink ? 20 : 0))}L${x + 30} ${f(H - 40)}Q${x} ${f(H - 56)} ${x - 30} ${f(H - 40)}Z`, Q.soft, 3.4, Q.ink); }
    s += path(`M150 ${f(H - 4)}L174 ${f(H - 4)}L163 ${f(H + 32)}Z`, Q.brass, 4, Q.ink) + path(`M112 ${f(H + 34)}Q162 ${f(H + 78)} 214 ${f(H + 32)}Q190 ${f(H + 84)} 162 ${f(H + 88)}Q130 ${f(H + 82)} 112 ${f(H + 34)}Z`, Q.edge, 4, Q.ink);
    // anvil, and on it something still glowing
    s += path('M288 392L306 330H372L392 392Z', Q.dark, 5, Q.ink) + path('M232 296Q262 292 276 286H408V318Q376 336 312 336Q284 312 232 296Z', Q.iron, 5, Q.ink) + path('M280 292H400', 'none', 5, Q.ironE);
    s += K.glow(340, 284, o.hit ? 74 : 44, Q.hot, o.hit ? .95 : .6) + path('M298 278H392L400 286H298Z', o.hit ? '#fff0c0' : Q.hot, 3, Q.ink);
    // near wing with the hammer
    const a = K.rad(lerp(38, -74, up)), ex = 270 + 22 * up, ey = 226 - 40 * up - b, hx = ex + Math.cos(a) * 42, hy = ey + Math.sin(a) * 42;
    s += K.tube([[222, 190 - b], [ex, ey], [hx, hy]], [60, 46, 26], Q.soft, 5) + K.group(path('M-7 -64H7V22H-7Z', Q.brass, 4, Q.ink) + path('M-34 -92H34V-54H-34Z', Q.iron, 5, Q.ink) + path('M-27 -84H27', 'none', 5, Q.ironE), `translate(${f(hx)} ${f(hy)}) rotate(${f(lerp(96, 8, up))})`);
    if (o.hit) for (let i = 0; i < 9; i++) { const t = -2.9 + i * .33; s += path(`M${f(340 + Math.cos(t) * 40)} ${f(276 + Math.sin(t) * 34)}L${f(340 + Math.cos(t) * (70 + i % 3 * 16))} ${f(276 + Math.sin(t) * (62 + i % 3 * 14))}`, 'none', 4, Q.hot); }
    return s;
}
[['idle_0', { up: .1 }], ['idle_1', { up: .13, b: 3 }], ['idle_2', { up: .15, b: 5 }], ['idle_3', { up: .13, b: 3, blink: 1 }], ['work_0', { up: .55, b: 3 }], ['work_1', { up: 1, b: 6 }], ['work_2', { up: 0, b: -2, hit: 1 }], ['work_3', { up: .06, b: 0 }]]
    .forEach(([n, o]) => add('smith_' + n, 480, 440, () => K.group(smith(o), 'translate(0 40)'), 160 / 480, 8 / 440));

// THE SEALED DOOR: five sockets in a ring around a shut sun.
const sock = [...Array(5)].map((_, i) => { const a = -Math.PI / 2 + i * Math.PI * 2 / 5; return [260 + Math.cos(a) * 150, 330 + Math.sin(a) * 150]; });
add('seal_gate', 520, 660, (w, h) => {
    let s = st(`M14 ${h}V250Q20 30 260 14Q500 30 506 250V${h}Z`, S.c, 7) + st(`M44 ${h}V256Q52 62 260 46Q468 62 476 256V${h}Z`, S.d, 6) + ln('M28 560V252Q36 48 246 30', 6) + st(`M256 48H264V${h}H256Z`, S.ink, 0);
    for (let i = 0; i < 20; i++) { const a = i / 20 * 6.283; s += st(`M${f(260 + Math.cos(a - .1) * 82)} ${f(330 + Math.sin(a - .1) * 82)}L${f(260 + Math.cos(a) * (i % 2 ? 118 : 104))} ${f(330 + Math.sin(a) * (i % 2 ? 118 : 104))}L${f(260 + Math.cos(a + .1) * 82)} ${f(330 + Math.sin(a + .1) * 82)}Z`, S.a, 3.4); }
    s += `<circle cx="260" cy="330" r="84" fill="${S.a}" stroke="${S.ink}" stroke-width="6"/>` + st('M186 330Q260 270 334 330Q260 344 186 330Z', S.b) + ln('M196 332Q260 346 324 332M214 344l-8 16M244 350l-4 18M276 350l4 18M306 344l8 16', 6, S.ink);
    for (const [x, y] of sock) s += `<circle cx="${f(x)}" cy="${f(y)}" r="42" fill="${S.b}" stroke="${S.ink}" stroke-width="6"/><circle cx="${f(x)}" cy="${f(y)}" r="28" fill="#15161b" stroke="${S.ink}" stroke-width="5"/>`;
    return s + ln('M90 600l30 -40l-14 -34l26 -30M430 620l-20 -48l16 -28', 5, S.ink);
});
add('seal', 140, 140, w => K.glow(70, 70, 68, '#ffb347', .9) + '<circle cx="70" cy="70" r="27" fill="#e0561f" stroke="#2a0f0c" stroke-width="4"/>' + path('M70 48Q84 64 82 78Q78 92 70 92Q60 92 58 78Q58 68 66 64Q66 56 70 48Z', '#ffe6a8', 0, 'none'), .5, .5);
K.pack(items, 1900, 'World', ['#ffb347'], process.argv[2]);
