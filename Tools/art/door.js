// The gate between two regions: a monument, not a hole in a wall. Drawn once in neutral stone; the
// light in it is drawn white, because each gate is tinted with the colour of the place behind it.
//   node Tools/art/door.js   then render.ps1 for each line it prints
const fs = require('fs'), K = require('./kit.js');
const S = { ink: '#0b0b12', black: '#15151e', dark: '#272835', mid: '#383a4a', soft: '#4d5067', pale: '#666a86', edge: '#969bb9' };
const W = 1100, H = 1300, cx = W / 2, floor = H - 6, spring = 760, inner = 250;
const X = (side, v) => cx + side * v;
const r = K.rng(11);
const block = (side, a, b, y0, y1, fill, sw = 6) => K.path(K.poly([[X(side, a), y1], [X(side, b), y1], [X(side, b), y0], [X(side, a), y0]]), fill, sw, S.ink);
const line = (x0, y0, x1, y1, w = 5, c = S.edge) => K.path(`M${x0} ${y0}L${x1} ${y1}`, 'none', w, c);

// A guardian: a hooded bird of stone, looking in at whoever comes.
function guardian(side) {
    const g = (d, fill, sw = 5) => K.path(d, fill, sw, S.ink);
    let s = '';
    s += g('M-52 0C-66 -70 -60 -150 -30 -186C-10 -206 22 -204 36 -180C58 -140 60 -60 50 0Z', S.mid);
    for (let row = 0; row < 3; row++) for (let i = 0; i < 4 - (row > 1); i++) { const x = -34 + i * 24 + row * 7, y = -112 + row * 38; s += g(`M${x - 13} ${y}Q${x - 12} ${y + 34} ${x} ${y + 48}Q${x + 12} ${y + 34} ${x + 13} ${y}Z`, row % 2 ? S.dark : S.soft, 4); }
    s += g('M-40 -150C-46 -206 -14 -236 16 -230C44 -224 52 -196 46 -168C30 -150 -10 -140 -40 -150Z', S.soft);
    s += g('M42 -204L88 -178L44 -168Z', S.pale) + `<ellipse cx="20" cy="-192" rx="8" ry="10" fill="#fff"/>`;
    s += K.path('M-34 -178C-30 -208 -10 -222 14 -220', 'none', 5, S.edge);
    return K.group(s, `translate(${X(side, 400)},352) scale(${-side * 1.15},1.15)`);
}

function gate() {
    let s = '';
    // The wall the arch is cut from, with a stepped top.
    s += K.path(K.poly([[X(-1, 330), floor], [X(-1, 330), 330], [X(-1, 270), 330], [X(-1, 270), 200], [X(-1, 150), 200], [X(-1, 118), 120], [X(1, 118), 120], [X(1, 150), 200], [X(1, 270), 200], [X(1, 270), 330], [X(1, 330), 330], [X(1, 330), floor], [X(1, inner), floor], [X(1, inner), spring]]) .replace('Z', '') + `A${inner} ${inner} 0 0 0 ${cx - inner} ${spring}V${floor}Z`, S.dark, 7, S.ink);
    // Courses of stone in it, broken here and there.
    for (let y = 380; y < 1240; y += 74) for (const side of [-1, 1]) { const from = y < spring ? Math.sqrt(Math.max(0, 330 * 330 - (spring - y) ** 2)) : 330; if (from < 324) s += line(X(side, from), y, X(side, 326), y, 4, S.ink); }
    for (let i = 0; i < 7; i++) s += line(cx - 230 + i * 74 + r() * 16, 214, cx - 230 + i * 74 + r() * 16, 270 + r() * 30, 4, S.ink);
    // Outer columns, tall, with rings, carrying the guardians.
    for (const side of [-1, 1]) {
        s += block(side, 330, 480, 470, floor - 90, S.mid);
        for (const v of [362, 405, 448]) s += line(X(side, v), 480, X(side, v), floor - 100, 5, S.ink) + line(X(side, v - 12), 486, X(side, v - 12), floor - 108, 4, S.pale);
        for (const y of [620, 890]) s += block(side, 320, 492, y, y + 34, S.soft) + line(X(side, 330), y + 9, X(side, 482), y + 9, 4);
        s += block(side, 316, 498, 428, 474, S.soft) + block(side, 302, 512, 392, 430, S.pale) + line(X(side, 312), 402, X(side, 502), 402);
        s += block(side, 316, 500, floor - 92, floor - 50, S.soft) + block(side, 298, 520, floor - 52, floor, S.mid) + line(X(side, 308), floor - 42, X(side, 512), floor - 42);
        s += block(side, 340, 470, 350, 394, S.mid) + guardian(side);
        // The inner jamb steps in twice, so the opening looks deep.
        s += block(side, inner - 6, inner + 34, spring, floor, S.soft) + line(X(side, inner + 6), spring + 6, X(side, inner + 6), floor - 8);
        s += block(side, inner - 14, inner + 50, spring - 22, spring + 22, S.pale) + line(X(side, inner - 6), spring - 12, X(side, inner + 42), spring - 12);
        s += block(side, inner - 14, inner + 56, floor - 60, floor, S.pale);
    }
    // The arch stones, in two rings.
    for (const [q, R, n, a, b] of [[inner + 38, inner + 78, 15, S.mid, S.dark], [inner - 6, inner + 40, 13, S.soft, S.mid]])
        for (let i = 0; i < n; i++) {
            const a0 = Math.PI * (1 + i / n), a1 = Math.PI * (1 + (i + 1) / n), y0 = spring - 22, p = (t, d) => [cx + Math.cos(t) * d, y0 + Math.sin(t) * d], m = (a0 + a1) / 2;
            s += K.path(K.poly([p(a0, q), p(a0, R), p(m, R + 3), p(a1, R), p(a1, q), p(m, q + 1)]), i % 2 ? a : b, 5, S.ink);
            const c = p(a0 + .04, q + 9), d = p(a1 - .04, q + 9); s += line(c[0], c[1], d[0], d[1], 4);
        }
    // The board the region's name is written on.
    s += K.path(K.poly([[cx - 372, 300], [cx + 372, 300], [cx + 392, 352], [cx + 372, 404], [cx - 372, 404], [cx - 392, 352]]), S.soft, 7, S.ink) + K.path(K.poly([[cx - 350, 316], [cx + 350, 316], [cx + 350, 388], [cx - 350, 388]]), S.black, 5, S.ink) + line(cx - 366, 308, cx + 366, 308);
    // A round window with a feather in it, under a pointed cap.
    s += K.path(K.poly([[cx - 172, 208], [cx, 14], [cx + 172, 208]]), S.mid, 7, S.ink) + line(cx - 146, 194, cx - 6, 36) + K.path(K.poly([[cx - 290, 190], [cx + 290, 190], [cx + 290, 224], [cx - 290, 224]]), S.pale, 6, S.ink) + line(cx - 280, 199, cx + 280, 199);
    s += `<circle cx="${cx}" cy="136" r="46" fill="${S.black}" stroke="${S.ink}" stroke-width="6"/><circle cx="${cx}" cy="136" r="38" fill="none" stroke="${S.edge}" stroke-width="4"/>`;
    s += K.path(`M${cx} 100Q${cx + 20} 128 ${cx} 170Q${cx - 20} 128 ${cx} 100Z`, '#ffffff', 3, S.ink) + line(cx, 108, cx, 176, 3, S.ink);
    // Cracks: it has stood here a long time.
    for (const [x, y] of [[X(-1, 420), 700], [X(1, 440), 1010], [X(1, 296), 560]]) s += K.path(`M${x} ${y}l14 26l-10 22l20 34`, 'none', 5, S.ink);
    return s;
}

const hole = `M${cx - inner} ${floor}V${spring - 22}A${inner} ${inner} 0 0 1 ${cx + inner} ${spring - 22}V${floor}Z`;
function light() {
    let rays = '';
    for (const [x, w, a] of [[-150, 50, .16], [-60, 80, .2], [50, 56, .16], [140, 40, .14]]) rays += `<path d="M${cx + x * .5} ${spring - 260}L${cx + x - w} ${floor}H${cx + x + w}Z" fill="#fff" opacity="${a}"/>`;
    return `<defs><linearGradient id="v" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity=".2"/></linearGradient>
<radialGradient id="c" cx=".5" cy=".7" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><clipPath id="k"><path d="${hole}"/></clipPath></defs>
<g clip-path="url(#k)"><path d="${hole}" fill="url(#v)"/><path d="${hole}" fill="url(#c)"/>${rays}</g>`;
}

fs.mkdirSync('Temp/art', { recursive: true });
for (const [name, body] of [['DoorArch', gate()], ['DoorLight', light()], ['DoorDeep', `<path d="${hole}" fill="#fff"/>`]]) {
    fs.writeFileSync(`Temp/art/${name}.html`, `<!doctype html><style>html,body{margin:0;background:transparent;overflow:hidden}</style><svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${body}</svg>`);
    console.log(`Temp/art/${name}.html`, W, H);
}
