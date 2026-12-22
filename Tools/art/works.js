// The Cinder Works' scenery: iron, rust and soot. Only what burns carries colour.
//   node Tools/art/works.js [background]     then render each html it names with render.ps1
const K = require('./kit'); const { f, lerp } = K; const fs = require('fs');
const S = { ink: '#0b0709', dark: '#1d1517', mid: '#2e2224', soft: '#453331', rim: '#7a5a4c', edge: '#a87d62', rust: '#5e3426', brass: '#8a6434', hot: '#ffb347', hotter: '#ffe6a8', fire: '#e0561f' };
const items = [], far = [];
const add = (name, w, h, draw, px = .5, py = 0) => items.push({ name, w, h, draw, px, py });
const rivets = (list, c = S.rim) => list.map(([x, y]) => `<circle cx="${f(x)}" cy="${f(y)}" r="4" fill="${c}" stroke="${S.ink}" stroke-width="2"/>`).join('');
const flame = (x, y, w, h, c) => K.path(`M${f(x - w / 2)} ${f(y)}C${f(x - w * .6)} ${f(y - h * .4)} ${f(x - w * .15)} ${f(y - h * .5)} ${f(x - w * .1)} ${f(y - h)}C${f(x + w * .2)} ${f(y - h * .6)} ${f(x + w * .6)} ${f(y - h * .45)} ${f(x + w / 2)} ${f(y)}Z`, c, 0, 'none');

function pipe(w, h) { return K.path(`M${w * .16} -4H${w * .84}V${h + 4}H${w * .16}Z`, S.mid, 4, S.ink) + K.path(`M${w * .3} -2V${h + 2}`, 'none', 9, S.rim) + K.path(`M${w * .7} -2V${h + 2}`, 'none', 12, S.dark) + K.path(`M${w * .05} ${h * .42}H${w * .95}V${h * .56}H${w * .05}Z`, S.soft, 4, S.ink) + rivets([[w * .16, h * .49], [w * .5, h * .49], [w * .84, h * .49]]); }
function girder(w, h) { let s = K.path(`M3 -4H11V${h + 4}H3ZM${w - 11} -4H${w - 3}V${h + 4}H${w - 11}Z`, S.soft, 2.6, S.ink); for (let y = 0; y < h; y += 64) s = K.path(`M9 ${y}L${w - 9} ${y + 32}L9 ${y + 64}`, 'none', 7, S.ink) + K.path(`M9 ${y}L${w - 9} ${y + 32}L9 ${y + 64}`, 'none', 3.6, S.mid) + s; return s; }
function chain(w, h) { let s = ''; for (let y = 0; y < h; y += 32) s += `<ellipse cx="${w / 2}" cy="${y + 9}" rx="6" ry="11" fill="none" stroke="${S.ink}" stroke-width="7"/><ellipse cx="${w / 2}" cy="${y + 9}" rx="6" ry="11" fill="none" stroke="${S.rim}" stroke-width="3"/>` + K.path(`M${w / 2} ${y + 19}V${y + 32}`, 'none', 7, S.ink) + K.path(`M${w / 2} ${y + 19}V${y + 32}`, 'none', 3.4, S.soft); return s; }
function gear(w, h, n) { const c = w / 2, R = w * .47, p = []; for (let i = 0; i < n * 4; i++) { const a = (i + .5) / (n * 4) * Math.PI * 2, q = i % 4 < 2 ? R : R * .82; p.push([c + Math.cos(a) * q, c + Math.sin(a) * q]); }
    let s = K.path(K.poly(p), S.mid, 5, S.ink) + `<circle cx="${c}" cy="${c}" r="${R * .7}" fill="${S.dark}" stroke="${S.ink}" stroke-width="4"/>`;
    for (let i = 0; i < 5; i++) { const a = i / 5 * 6.283 + .3; s += K.tube([[c, c], [c + Math.cos(a) * R * .74, c + Math.sin(a) * R * .74]], [R * .2, R * .14], S.soft, 4); }
    return s + `<circle cx="${c}" cy="${c}" r="${R * .22}" fill="${S.rust}" stroke="${S.ink}" stroke-width="4"/>` + K.path(`M${c - R * .74} ${c - R * .3}A${R * .8} ${R * .8} 0 0 1 ${c - R * .1} ${c - R * .79}`, 'none', 7, S.rim); }
function iron(w, h, seed) { // a walkway: plate, lip and teeth of slag under it
    const r = K.rng(seed); let s = ''; for (let i = 0; i < w / 40; i++) { const x = 20 + r() * (w - 40), l = 14 + r() * 44; s += K.path(`M${f(x - 9)} 74Q${f(x)} ${f(74 + l * 1.4)} ${f(x + 9)} 74Z`, S.dark, 2.4, S.ink); }
    s += K.path(`M14 30H${w - 14}L${w - 30} 88H30Z`, S.mid, 4, S.ink); for (let x = 30; x < w - 60; x += 64) s += K.path(`M${x} 84L${x + 32} 36L${x + 62} 84`, 'none', 6, S.dark);
    s += K.path(`M4 10H${w - 4}V34H4Z`, S.soft, 4, S.ink) + K.path(`M8 13H${w - 8}`, 'none', 6, S.edge); const v = []; for (let x = 22; x < w - 10; x += 42) v.push([x, 25]); return s + rivets(v); }
function lamp(w, h) { return K.path(`M${w * .44} ${h}L${w * .46} 92H${w * .54}L${w * .56} ${h}Z`, S.mid, 3.4, S.ink) + K.path(`M${w * .24} ${h}Q${w * .5} ${h - 26} ${w * .76} ${h}Z`, S.soft, 3.4, S.ink) + K.glow(w / 2, 60, 62, S.hot, .8) + flame(w / 2, 76, 46, 68, S.fire) + flame(w / 2 + 1, 76, 30, 46, S.hot) + flame(w / 2, 76, 14, 24, S.hotter) + K.path(`M${w * .2} 68H${w * .8}L${w * .66} 98H${w * .34}Z`, S.soft, 3.6, S.ink) + K.path(`M${w * .24} 73H${w * .5}`, 'none', 4, S.edge); }
function igniter(w, h, lit) { // a furnace eye, lidded in iron
    const c = w / 2; let s = lit ? K.glow(c, c, c, S.hot, .9) : ''; const p = []; for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283 + .39; p.push([c + Math.cos(a) * w * .36, c + Math.sin(a) * w * .36]); }
    s += K.path(`M${c - 15} ${c}V${h}H${c + 15}V${c}Z`, S.mid, 4, S.ink) + K.path(K.poly(p), S.soft, 5, S.ink) + `<circle cx="${c}" cy="${c}" r="${w * .25}" fill="${lit ? S.fire : S.ink}" stroke="${S.ink}" stroke-width="5"/>`;
    s += lit ? `<circle cx="${c}" cy="${c}" r="${w * .18}" fill="${S.hot}"/><circle cx="${c}" cy="${c}" r="${w * .1}" fill="#fff6d8"/>` : `<circle cx="${c}" cy="${c}" r="${w * .1}" fill="none" stroke="#c9b6ff" stroke-width="4"/><circle cx="${c}" cy="${c}" r="3.5" fill="#c9b6ff"/>`;
    s += K.path(`M${c - w * .25} ${c - 3}A${w * .25} ${w * .25} 0 0 1 ${c + w * .25} ${c - 3}${lit ? `Q${c} ${c - w * .3} ${c - w * .25} ${c - 3}` : `Q${c} ${c - w * .1} ${c - w * .25} ${c - 3}`}Z`, S.rust, 4, S.ink);
    return s + rivets(p.map(q => [lerp(q[0], c, .13), lerp(q[1], c, .13)])) + K.path(`M${p[4][0] + 6} ${p[4][1] - 4}L${p[5][0] + 1} ${p[5][1] + 7}`, 'none', 5, S.edge); }
function vent(w, h) { let s = K.path(`M4 10H${w - 4}L${w - 18} ${h}H18Z`, S.soft, 4, S.ink) + K.path(`M8 13H${w - 8}`, 'none', 5, S.edge); for (let x = 26; x < w - 24; x += 22) s += K.path(`M${x} 22h11v${h - 32}h-11Z`, S.ink, 0, 'none'); return s; }
function hot(w, h, on) { // tiles sideways, four units long
    let s = K.path(`M-4 5H${w + 4}V${h - 6}H-4Z`, on ? S.fire : S.dark, 4, S.ink); for (let x = 0; x < w; x += 32) s += K.path(`M${x + 5} 10H${x + 27}V${h - 14}H${x + 5}Z`, on ? S.hot : S.mid, 0, 'none') + (on ? K.path(`M${x + 9} 13H${x + 23}V${h * .5}H${x + 9}Z`, S.hotter, 0, 'none') : K.path(`M${x + 6} 11H${x + 26}`, 'none', 3, S.rim)); return s; }
function slag(w, h, seed) { const r = K.rng(seed), n = 8, p = [...Array(n + 1)].map((_, i) => [i * w / n, 14 + (i % n ? (r() - .5) * 8 : 0)]), low = p.map(q => [q[0], q[1] + 16]);
    let s = K.path(K.smooth(p) + `L${w} ${h}L0 ${h}Z`, '#a8330f', 0, 'none') + K.path(K.smooth(low) + `L${w} ${h}L0 ${h}Z`, '#6d1d0c', 0, 'none'); for (let i = 0; i < 9; i++) { const x = 20 + r() * (w - 110), y = 22 + r() * h * .5; s += K.path(`M${f(x)} ${f(y)}q${f(24 + r() * 20)} -9 ${f(50 + r() * 30)} 2q-24 13 -60 -2Z`, '#2a0f0c', 0, 'none'); }
    return s + K.path(K.smooth(p), 'none', 7, S.fire) + K.path(K.smooth(p.map(q => [q[0], q[1] - 1.5])), 'none', 3, S.hotter); }
function plate(w, h) { return K.path(`M3 8H${w - 3}V${h - 6}H3Z`, S.soft, 4, S.ink) + K.path(`M7 12H${w - 7}`, 'none', 5, S.edge) + rivets([...Array(6)].map((_, i) => [22 + i * (w - 44) / 5, h * .6])); }
function furnace(w, h) { // the landmark: a brooding iron bird, its open breast the fire door
    const X = k => w * k, Y = k => h * k; let s = '';
    for (const [x, t, k] of [[.2, .0, .085], [.8, .06, .075], [.66, -.02, .05]]) s += K.path(`M${X(x - k)} ${Y(.5)}L${X(x - k * .8)} ${Y(t + .05)}H${X(x + k * .8)}L${X(x + k)} ${Y(.5)}Z`, S.dark, 6, S.ink) + K.path(`M${X(x - k * 1.1)} ${Y(t + .03)}H${X(x + k * 1.1)}V${Y(t + .07)}H${X(x - k * 1.1)}Z`, S.mid, 5, S.ink) + K.path(`M${X(x - k * .55)} ${Y(t + .1)}L${X(x - k * .7)} ${Y(.42)}`, 'none', 8, S.soft);
    s += K.path(`M${X(.04)} ${h}C${X(.0)} ${Y(.66)} ${X(.1)} ${Y(.42)} ${X(.3)} ${Y(.33)}C${X(.36)} ${Y(.2)} ${X(.44)} ${Y(.16)} ${X(.52)} ${Y(.17)}C${X(.62)} ${Y(.18)} ${X(.68)} ${Y(.25)} ${X(.71)} ${Y(.33)}C${X(.9)} ${Y(.42)} ${X(1)} ${Y(.66)} ${X(.96)} ${h}Z`, S.mid, 7, S.ink);
    for (const m of [0, 1]) for (let row = 2; row >= 0; row--) for (let i = 0; i < 6; i++) { const a = i / 5, x = lerp(.29, .07, a), y = .37 + row * .13 + a * .17; s += K.feather(m ? w - X(x) : X(x), Y(y), h * .17, 46, m ? 78 - a * 8 : 102 + a * 8, [S.soft, S.rust, S.dark][row], { rim: m ? null : S.rim, sw: 4 }); }
    s += K.path(`M${X(.4)} ${Y(.27)}L${X(.5)} ${Y(.4)}L${X(.6)} ${Y(.27)}Q${X(.5)} ${Y(.23)} ${X(.4)} ${Y(.27)}Z`, S.brass, 5, S.ink) + [.4, .6].map(x => `<ellipse cx="${X(x)}" cy="${Y(.235)}" rx="20" ry="13" fill="${S.ink}"/>`).join('');
    s += K.path(`M${X(.3)} ${Y(.93)}V${Y(.62)}Q${X(.32)} ${Y(.46)} ${X(.5)} ${Y(.45)}Q${X(.68)} ${Y(.46)} ${X(.7)} ${Y(.62)}V${Y(.93)}Z`, S.soft, 7, S.ink) + K.path(`M${X(.35)} ${Y(.9)}V${Y(.63)}Q${X(.37)} ${Y(.51)} ${X(.5)} ${Y(.5)}Q${X(.63)} ${Y(.51)} ${X(.65)} ${Y(.63)}V${Y(.9)}Z`, S.ink, 5, S.ink);
    for (let i = 0; i < 4; i++) s += K.path(`M${X(.395 + i * .07)} ${Y(.53)}V${Y(.9)}`, 'none', 13, S.mid);
    return s + K.path(`M${X(.09)} ${Y(.62)}Q${X(.13)} ${Y(.43)} ${X(.3)} ${Y(.36)}`, 'none', 9, S.edge) + rivets([...Array(9)].map((_, i) => { const a = Math.PI * (1 + i / 8); return [X(.5 + Math.cos(a) * .175), Y(.64 + Math.sin(a) * .165)]; }), S.edge); }
function fire(w, h) { // laid over the furnace once it burns: same cell, same places
    const X = k => w * k, Y = k => h * k; let s = K.glow(X(.5), Y(.7), w * .42, S.hot, .8) + [.4, .6].map(x => K.glow(X(x), Y(.235), 60, S.hot, .9) + `<ellipse cx="${X(x)}" cy="${Y(.235)}" rx="17" ry="10" fill="${S.hotter}"/>`).join(''), body = K.path(`M${X(.35)} ${Y(.9)}V${Y(.63)}Q${X(.37)} ${Y(.51)} ${X(.5)} ${Y(.5)}Q${X(.63)} ${Y(.51)} ${X(.65)} ${Y(.63)}V${Y(.9)}Z`, '#8f2a10', 0, 'none');
    for (const [x, k, c] of [[.4, .3, S.fire], [.52, .37, S.fire], [.61, .27, S.fire], [.43, .2, S.hot], [.54, .26, S.hot], [.6, .16, S.hot], [.48, .13, S.hotter], [.55, .15, S.hotter]]) body += flame(X(x), Y(.9), w * .15, h * k, c);
    for (let i = 0; i < 4; i++) body += K.path(`M${X(.395 + i * .07)} ${Y(.53)}V${Y(.9)}`, 'none', 13, S.dark);
    return s + `<clipPath id="fd"><path d="M${X(.35)} ${Y(.9)}V${Y(.63)}Q${X(.37)} ${Y(.51)} ${X(.5)} ${Y(.5)}Q${X(.63)} ${Y(.51)} ${X(.65)} ${Y(.63)}V${Y(.9)}Z"/></clipPath>` + K.group(body, '', 'clip-path="url(#fd)"'); }
function warden(w, h) { let s = K.path(`M8 ${h}V${h * .3}Q${w * .1} 10 ${w / 2} 8Q${w * .9} 10 ${w - 8} ${h * .3}V${h}Z`, S.soft, 6, S.ink) + K.path(`M34 ${h}V${h * .34}Q${w * .2} 40 ${w / 2} 38Q${w * .8} 40 ${w - 34} ${h * .34}V${h}Z`, S.dark, 5, S.ink) + K.path(`M${w / 2} 40V${h}`, 'none', 6, S.ink);
    for (const y of [.45, .65, .85]) s += K.path(`M34 ${h * y}H${w - 34}V${h * (y + .06)}H34Z`, S.rust, 4, S.ink); return s + K.path(`M${w / 2 - 34} ${h * .26}L${w / 2} ${h * .4}L${w / 2 + 34} ${h * .26}Q${w / 2} ${h * .19} ${w / 2 - 34} ${h * .26}Z`, S.brass, 5, S.ink) + [-26, 26].map(d => K.glow(w / 2 + d, h * .22, 26, S.hot, .8) + `<ellipse cx="${w / 2 + d}" cy="${h * .22}" rx="9" ry="6" fill="${S.hotter}"/>`).join('') + K.path(`M16 ${h * .9}V${h * .32}`, 'none', 5, S.edge); }
function heap(w, h, seed) { const r = K.rng(seed); let s = ''; for (let i = 0; i < 13; i++) { const x = w * (.12 + .76 * r()), y = h - r() * h * .55 * (1 - Math.abs(x / w - .5) * 1.7), q = 14 + r() * 20, p = [...Array(6)].map((_, j) => [x + Math.cos(j + r() * .6) * q * 1.15, y + Math.sin(j + r() * .6) * q * .8]); s += K.path(K.poly(p), i % 5 === 2 ? '#8c3416' : i % 2 ? S.mid : S.dark, 3, S.ink); } return s; }
function anvil(w, h) { return K.path(`M${w * .3} ${h}L${w * .4} ${h * .5}H${w * .66}L${w * .76} ${h}Z`, S.dark, 4, S.ink) + K.path(`M4 ${h * .2}Q${w * .2} ${h * .16} ${w * .28} ${h * .12}H${w - 6}V${h * .42}Q${w * .8} ${h * .56} ${w * .34} ${h * .56}Q${w * .26} ${h * .3} 4 ${h * .2}Z`, S.soft, 4, S.ink) + K.path(`M${w * .3} ${h * .17}H${w - 12}`, 'none', 5, S.edge); }
function hook(w, h) { return K.path(`M${w * .5} 0V${h * .4}`, 'none', 12, S.ink) + K.path(`M${w * .5} 0V${h * .4}`, 'none', 7, S.rim) + K.path(`M${w * .5} ${h * .38}Q${w * .95} ${h * .55} ${w * .74} ${h * .84}Q${w * .46} ${h * 1.04} ${w * .14} ${h * .78}Q${w * .44} ${h * .86} ${w * .56} ${h * .74}Q${w * .68} ${h * .58} ${w * .38} ${h * .5}Z`, S.soft, 4, S.ink); }
function stacks(w, h, seed, n) { // chimneys and roofs, ends meeting
    const r = K.rng(seed), c = '#ffffff'; let s = `<rect y="${h * .74}" width="${w}" height="${h}" fill="${c}"/>`; const B = (x, y, a, b) => `<rect x="${f(x)}" y="${f(y)}" width="${f(a)}" height="${f(b)}" fill="${c}"/>`;
    for (let i = 0; i < n; i++) { const x = w * (.03 + .9 * (i + r() * .5) / n), t = h * (.08 + r() * .4), k = 26 + r() * 40; s += `<path d="M${f(x - k)} ${h}L${f(x - k * .62)} ${f(t)}H${f(x + k * .62)}L${f(x + k)} ${h}Z" fill="${c}"/>` + B(x - k * .85, t - 8, k * 1.7, 22); if (r() > .4) { const q = 120 + r() * 160, y = h * (.5 + r() * .16); s += `<path d="M${f(x)} ${f(y)}L${f(x + q / 2)} ${f(y - 50 * r() - 20)}L${f(Math.min(w - 6, x + q))} ${f(y)}V${h}H${f(x)}Z" fill="${c}"/>` + (r() > .5 ? B(x, y - 60, q * .7, 13) : ''); } } return s; }

add('pipe', 90, 256, pipe, .5, .5); add('girder', 44, 256, girder, .5, .5); add('chain', 26, 256, chain, .5, .5); add('gear', 380, 380, (w, h) => gear(w, h, 12), .5, .5);
for (const n of [4, 6, 9]) add('iron_' + n, n * 64 + 8, 150, (w, h) => iron(w, h, n), .5, 1 - 10 / 150);
add('lamp', 130, 250, lamp); add('igniter_cold', 190, 220, (w, h) => igniter(w, h, false), .5, 1 - 95 / 220); add('igniter_lit', 190, 220, (w, h) => igniter(w, h, true), .5, 1 - 95 / 220);
add('vent', 230, 48, vent, .5, 1 - 10 / 48); add('hot_off', 256, 52, (w, h) => hot(w, h, false), .5, 1 - 5 / 52); add('hot_on', 256, 52, (w, h) => hot(w, h, true), .5, 1 - 5 / 52);
add('slag', 512, 128, (w, h) => slag(w, h, 6), .5, 1 - 14 / 128); add('plate', 330, 56, plate, .5, 1 - 8 / 56); for (const [n, d] of [['furnace', furnace], ['fire', fire]]) add(n, 1020, 1080, (w, h) => K.group(d(900, h), 'translate(60,0)'));
add('puff', 128, 128, () => '<radialGradient id="pf"><stop offset="0" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><circle cx="64" cy="64" r="64" fill="url(#pf)"/>', .5, .5);
add('warden', 300, 460, warden); add('heap_a', 240, 90, (w, h) => heap(w, h, 3)); add('heap_b', 330, 130, (w, h) => heap(w, h, 8)); add('anvil', 170, 100, anvil); add('hook', 90, 150, hook, .5, 1);
for (const [i, n] of [[1, 11], [2, 8], [3, 6]]) far.push({ name: 'stacks_' + i, w: 2000, h: 700, draw: (w, h) => stacks(w, h, i * 7, n), px: .5, py: .5 });

function pack(list, W, name, bg) {
    let x = 4, y = 4, row = 0, s = ''; const out = [];
    for (const it of [...list].sort((a, b) => b.h - a.h)) { if (x + it.w + 4 > W) { x = 4; y += row + 8; row = 0; } s += `<svg x="${x}" y="${y}" width="${it.w}" height="${it.h}" viewBox="0 0 ${it.w} ${it.h}" overflow="hidden">${it.draw(it.w, it.h)}</svg>`; out.push({ name: it.name, x, y, w: it.w, h: it.h, px: it.px, py: it.py }); x += it.w + 8; row = Math.max(row, it.h); }
    const H = Math.ceil((y + row + 4) / 4) * 4, c = S.hot;
    fs.writeFileSync(`Temp/art/${name}.html`, `<!doctype html><style>html,body{margin:0;background:${bg};overflow:hidden}</style><svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><defs><radialGradient id="g${c.slice(1)}"><stop offset="0" stop-color="${c}"/><stop offset=".35" stop-color="${c}" stop-opacity=".45"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient></defs>${s}</svg>`);
    fs.writeFileSync(`Tools/art/${name}.json`, JSON.stringify({ items: out })); console.log(`Temp/art/${name}.html`, W, H);
}
fs.mkdirSync('Temp/art', { recursive: true });
pack(items, 2400, 'WorksScenery', process.argv[2] || 'transparent'); pack(far, 2016, 'WorksFar', process.argv[2] || 'transparent');

// The same edges as everywhere, with ash and rust where the moss was.
require('child_process').execSync('node Tools/art/ground.js');
const swap = { '#1d3a36': '#33211d', '#16302f': '#281a19', '#1f423a': '#3a2621', '#2f6149': '#5a382b', '#3b7552': '#80503a', '#7fbf6e': '#d99a5b', '#5fa062': '#8d5a3e', '#8fcf78': '#c98a55', '#2f5f4c': '#4f3329', '#24423f': '#33231f', '#1b2b40': '#2c1f22', '#2c4560': '#523a38', '#273d57': '#4a3433', '#223550': '#3b2a2c', '#152339': '#231819', '#2a4358': '#4b3432', '#1a2b42': '#2a1d1e', '#5f86a6': '#a87d62' };
let e = fs.readFileSync('Temp/art/edges.html', 'utf8'); for (const k in swap) e = e.split(k).join(swap[k]);
fs.writeFileSync('Temp/art/works_edges.html', e); console.log('Temp/art/works_edges.html 1024 768');
