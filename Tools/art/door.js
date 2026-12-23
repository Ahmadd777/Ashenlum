// The doorway between two regions: a stone arch, and the light that stands in it. The light is
// drawn white, because each door is tinted with the colour of the place behind it.
//   node Tools/art/door.js   then render.ps1 for each line it prints
const fs = require('fs'), K = require('./kit.js');
const S = { ink: '#0b0b12', dark: '#2a2b38', mid: '#3d3f50', soft: '#555870', edge: '#8c90ad' };
const W = 480, H = 620, cx = W / 2, spring = 250, inner = 138, outer = 208;

function arch() {
    const r = K.rng(5); let s = '';
    // Pillars, stone by stone, a little uneven.
    for (const side of [-1, 1]) {
        let y = H - 40;
        for (let i = 0; i < 5; i++) {
            const h = 62 + r() * 12, a = inner - r() * 6, b = outer + r() * 8, top = Math.max(spring - 6, y - h);
            const X = v => cx + side * v;
            s += K.path(K.poly([[X(a), y], [X(b), y], [X(b - 3), top], [X(a + 2), top]]), i % 2 ? S.mid : S.dark, 5, S.ink);
            s += K.path(`M${X(a + 9)} ${y - 9}L${X(a + 10)} ${top + 9}`, 'none', 4, S.edge);
            y = top;
        }
        s += K.path(K.poly([[X0(side, inner - 18), H - 4], [X0(side, outer + 24), H - 4], [X0(side, outer + 14), H - 42], [X0(side, inner - 10), H - 42]]), S.soft, 5, S.ink);
        s += K.path(K.poly([[X0(side, inner - 14), spring + 12], [X0(side, outer + 16), spring + 12], [X0(side, outer + 20), spring - 18], [X0(side, inner - 16), spring - 18]]), S.soft, 5, S.ink);
    }
    // The curve: nine stones and a taller one in the middle.
    const n = 9;
    for (let i = 0; i < n; i++) {
        const a0 = Math.PI * (1 + i / n), a1 = Math.PI * (1 + (i + 1) / n), key = i === 4, R = outer + (key ? 24 : r() * 7), q = inner - (key ? 14 : 0), y0 = spring - 16;
        const p = (a, d) => [cx + Math.cos(a) * d, y0 + Math.sin(a) * d];
        s += K.path(K.poly([p(a0, q), p(a0, R), p((a0 + a1) / 2, R + 3), p(a1, R), p(a1, q), p((a0 + a1) / 2, q - 2)]), key ? S.soft : i % 2 ? S.dark : S.mid, 5, S.ink);
        const c = p(a0 + .05, q + 9), d = p(a1 - .05, q + 9); s += K.path(`M${c[0]} ${c[1]}L${d[0]} ${d[1]}`, 'none', 4, S.edge);
    }
    // A feather cut into the keystone: the mark of a way through.
    s += K.path(`M${cx} ${spring - 16 - 128}L${cx} ${spring - 16 - 218}`, 'none', 4, S.ink) + K.path(`M${cx} ${spring - 224}Q${cx + 20} ${spring - 196} ${cx} ${spring - 158}Q${cx - 20} ${spring - 196} ${cx} ${spring - 224}Z`, S.edge, 4, S.ink);
    return s;
}
function X0(side, v) { return cx + side * v; }

function light() {
    const w = inner - 2, y0 = spring - 16;
    return `<defs><linearGradient id="v" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".55" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity=".22"/></linearGradient>
<radialGradient id="c" cx=".5" cy=".62" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>
<path id="o" d="M${cx - w} ${H - 6}V${y0}A${w} ${w} 0 0 1 ${cx + w} ${y0}V${H - 6}Z" fill="url(#v)"/><path d="M${cx - w} ${H - 6}V${y0}A${w} ${w} 0 0 1 ${cx + w} ${y0}V${H - 6}Z" fill="url(#c)"/>`;
}

fs.mkdirSync('Temp/art', { recursive: true });
for (const [name, body] of [['DoorArch', arch()], ['DoorLight', light()]]) {
    fs.writeFileSync(`Temp/art/${name}.html`, `<!doctype html><style>html,body{margin:0;background:transparent;overflow:hidden}</style><svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${body}</svg>`);
    console.log(`Temp/art/${name}.html`, W, H);
}
