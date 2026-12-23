// Drawing kit for Ashenlum's flat, cel-shaded look. Every creature is a function of a pose, so a
// clip is a list of poses, and every frame shares one ground line and one scale.
//   node Tools/art/<creature>.js   writes an .html sheet; render.ps1 turns it into a .png
const fs = require('fs');

const P = {
    line: '#07080f', dark: '#121529', mid: '#1d2342', soft: '#2b3560', rim: '#4b5b94', edge: '#7d8fc7',
    bone: '#d9d0bd', boneMid: '#a89d8c', boneDark: '#6d6459',
    glow: '#d9f56b', glowHot: '#f7ffd0', glowDeep: '#7fae2c',
};

// Seeded, so a frame looks the same every time it is drawn.
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const f = n => (Math.round(n * 10) / 10);
const lerp = (a, b, t) => a + (b - a) * t;
const rad = d => d * Math.PI / 180;

// Smooth line through points (Catmull-Rom).
function smooth(pts, closed) {
    const n = pts.length, at = i => closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))];
    let d = `M${f(pts[0][0])} ${f(pts[0][1])}`;
    for (let i = 0; i < (closed ? n : n - 1); i++) {
        const [a, b, c, e] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
        d += `C${f(b[0] + (c[0] - a[0]) / 6)} ${f(b[1] + (c[1] - a[1]) / 6)} ${f(c[0] - (e[0] - b[0]) / 6)} ${f(c[1] - (e[1] - b[1]) / 6)} ${f(c[0])} ${f(c[1])}`;
    }
    return d + (closed ? 'Z' : '');
}
const poly = pts => 'M' + pts.map(p => `${f(p[0])} ${f(p[1])}`).join('L') + 'Z';
const path = (d, fill, sw = 3, stroke = P.line, extra = '') => `<path d="${d}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
const group = (inner, tf = '', extra = '') => `<g ${tf ? `transform="${tf}"` : ''} ${extra}>${inner}</g>`;

// One feather hanging from (x,y): angle 90 points straight down.
function feather(x, y, len, w, ang, fill, opt = {}) {
    const a = rad(ang), c = Math.cos(a), s = Math.sin(a), hook = opt.hook || 0;
    const T = (u, v) => [x + c * u - s * v, y + s * u + c * v];
    const pts = [T(0, -w * .35), T(len * .45, -w * .55), T(len * .8, -w * .32 + hook * .5), T(len, hook), T(len * .72, w * .3 + hook * .4), T(len * .4, w * .5), T(0, w * .35)];
    let o = path(smooth(pts.slice(0, 4)) + smooth(pts.slice(3)).replace('M', 'L') + 'Z', fill, opt.sw ?? 2.6);
    if (opt.rim) {
        const r = [T(len * .08, -w * .3), T(len * .45, -w * .46), T(len * .8, -w * .24 + hook * .5), T(len * .93, hook * .9), T(len * .75, -w * .08 + hook * .45), T(len * .42, -w * .2)];
        o += path(smooth(r, true), opt.rim, 0, 'none');
    }
    return o;
}

// Rows of feathers hanging off a curve, back row first.
function cloak(curve, rows, seed, o = {}) {
    const r = rng(seed); let out = '';
    rows.forEach((row, ri) => {
        const n = row.n;
        for (let i = 0; i < n; i++) {
            const t = (i + .5 * (ri % 2)) / (n - 1 + .5 * (ri % 2 ? 1 : 0)), k = Math.min(.999, t) * (curve.length - 1), j = Math.floor(k), u = k - j;
            const x = lerp(curve[j][0], curve[j + 1][0], u), y = lerp(curve[j][1], curve[j + 1][1], u) + (row.dy || 0);
            const ang = lerp(row.a0, row.a1, t) + (r() - .5) * 10;
            out += feather(x, y, row.len * (.85 + r() * .35), row.w, ang, row.fill, { rim: t < (row.rimTo ?? .4) ? row.rim : null, hook: (r() - .5) * 8, sw: o.sw });
        }
    });
    return out;
}

// A tapering tube along a spine, for necks, legs and tails.
function tube(spine, widths, fill, sw = 3) {
    const L = [], R = [];
    spine.forEach((p, i) => {
        const a = spine[Math.max(0, i - 1)], b = spine[Math.min(spine.length - 1, i + 1)];
        const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d, ny = (b[0] - a[0]) / d;
        const w = widths.length === spine.length ? widths[i] : lerp(widths[0], widths[1], i / (spine.length - 1));
        L.push([p[0] + nx * w / 2, p[1] + ny * w / 2]); R.unshift([p[0] - nx * w / 2, p[1] - ny * w / 2]);
    });
    return path(smooth(L) + smooth(R).replace('M', 'L') + 'Z', fill, sw);
}
function bezier(p0, p1, p2, p3, n = 14) {
    const out = [];
    for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; out.push([0, 1].map(k => u * u * u * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t * t * t * p3[k])); }
    return out;
}
// Light is a soft disc: the only blur allowed, because it is light and not a thing.
const glow = (x, y, r, color = P.glow, a = .55) => `<circle cx="${f(x)}" cy="${f(y)}" r="${r}" fill="url(#g${color.slice(1)})" opacity="${a}"/>`;
const defs = colors => '<defs>' + colors.map(c => `<radialGradient id="g${c.slice(1)}"><stop offset="0" stop-color="${c}" stop-opacity="1"/><stop offset=".35" stop-color="${c}" stop-opacity=".45"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`).join('') + '</defs>';

function sheet(file, cells, cw, ch, cols, bg = 'transparent') {
    const rows = Math.ceil(cells.length / cols), W = cw * cols, H = ch * rows;
    let s = '';
    cells.forEach((c, i) => { const x = (i % cols) * cw, y = Math.floor(i / cols) * ch; s += `<svg x="${x}" y="${y}" width="${cw}" height="${ch}" viewBox="0 0 ${cw} ${ch}" overflow="hidden">${c}</svg>`; });
    fs.mkdirSync(require('path').dirname(file), { recursive: true });
    fs.writeFileSync(file, `<!doctype html><style>html,body{margin:0;background:${bg};overflow:hidden}</style><svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${defs([P.glow, P.glowDeep, '#8fb7ff', '#ffffff', '#ffb347', '#e0561f'])}${s}</svg>`);
    console.log(`${file} ${W} ${H}`);
}

// A sheet of loose pieces. list: { name, w, h, draw(w, h), px, py }, pivots in Unity's sense (0,0 is bottom left).
function pack(list, W, name, colors, bg = 'transparent') {
    let x = 4, y = 4, row = 0, s = ''; const out = [];
    for (const it of [...list].sort((a, b) => b.h - a.h)) {
        if (x + it.w + 4 > W) { x = 4; y += row + 8; row = 0; }
        s += `<svg x="${x}" y="${y}" width="${it.w}" height="${it.h}" viewBox="0 0 ${it.w} ${it.h}" overflow="hidden">${it.draw(it.w, it.h)}</svg>`;
        out.push({ name: it.name, x, y, w: it.w, h: it.h, px: it.px ?? .5, py: it.py ?? 0 }); x += it.w + 8; row = Math.max(row, it.h);
    }
    const H = Math.ceil((y + row + 4) / 4) * 4;
    fs.mkdirSync('Temp/art', { recursive: true });
    fs.writeFileSync(`Temp/art/${name}.html`, `<!doctype html><style>html,body{margin:0;background:${bg};overflow:hidden}</style><svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${defs(colors)}${s}</svg>`);
    fs.writeFileSync(`Tools/art/${name}.json`, JSON.stringify({ items: out })); console.log(`Temp/art/${name}.html ${W} ${H}`);
}

// A creature: draw(pose) for every pose of every clip, all on one ground line. c: { w, h, x, y, cols }.
function creature(name, draw, clips, c, colors, bg = 'transparent') {
    const order = Object.entries(clips).flatMap(([k, v]) => v.map((p, i) => [`${k}_${i}`, p])), cols = c.cols || 6, rows = Math.ceil(order.length / cols), W = c.w * cols, H = c.h * rows;
    let s = ''; order.forEach(([, p], i) => { s += `<svg x="${i % cols * c.w}" y="${Math.floor(i / cols) * c.h}" width="${c.w}" height="${c.h}" viewBox="0 0 ${c.w} ${c.h}" overflow="hidden">${group(draw(p), `translate(${c.x} ${c.y})`)}</svg>`; });
    fs.mkdirSync('Temp/art', { recursive: true });
    fs.writeFileSync(`Temp/art/${name}.html`, `<!doctype html><style>html,body{margin:0;background:${bg};overflow:hidden}</style><svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${defs(colors)}${s}</svg>`);
    fs.writeFileSync(`Tools/art/${name}.json`, JSON.stringify({ cw: c.w, ch: c.h, cols, px: c.x, py: c.y, names: order.map(o => o[0]) })); console.log(`Temp/art/${name}.html ${W} ${H}`);
}
module.exports = { P, rng, f, lerp, rad, smooth, poly, path, group, feather, cloak, tube, bezier, glow, defs, sheet, pack, creature };