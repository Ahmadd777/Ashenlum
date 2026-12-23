// His arm and his fist, apart from the drawings of the body, so that they can follow the weapon.
// The arm points right and starts at the shoulder; it has no line there, so it melts into the cloak.
const fs = require('fs'), K = require('./kit.js');
const C = { ink: '#050609', cloak: '#1c1e27', arm: '#2b2f3d', fist: '#8d93a8', rim: '#c9cede' };
const arm = K.path('M2 26C40 18 100 20 172 27L172 53C110 62 40 62 2 58Z', C.arm, 0, 'none')
    + K.path('M2 26C40 18 100 20 172 27M172 53C110 62 40 62 2 58', 'none', 6, C.ink)
    // The edge of the cloak falls over the upper arm, torn like the hem.
    + K.path('M0 14C28 10 62 14 84 20L70 32L92 42L68 50L82 64C54 70 24 72 0 70Z', C.cloak, 0, 'none')
    + K.path('M0 14C28 10 62 14 84 20L70 32L92 42L68 50L82 64C54 70 24 72 0 70', 'none', 6, C.ink)
    // Pale wraps from the elbow to the wrist: black on a black body would not read as an arm.
    + [104, 122, 140, 158].map((x, i) => K.path(`M${x} ${24 + i}L${x + 15} ${25 + i}L${x + 10} ${56 - i}L${x - 5} ${58 - i}Z`, i % 2 ? '#7f859a' : C.fist, 4, C.ink)).join('');
const fist = K.path('M10 34C8 16 24 7 42 8C62 8 74 18 73 36C73 56 60 66 40 65C20 65 11 54 10 34Z', C.fist, 6, C.ink)
    + K.path('M28 14C26 28 27 44 31 60M44 11C43 26 44 46 47 62M59 16C59 30 60 44 60 57', 'none', 4.5, C.ink)
    + K.path('M20 20C28 12 48 11 60 17', 'none', 4, C.rim);
const cell = (x, w, h, s) => `<svg x="${x}" y="0" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" overflow="hidden">${s}</svg>`;
fs.mkdirSync('Temp/art', { recursive: true });
fs.writeFileSync('Temp/art/Arms.html', `<!doctype html><style>html,body{margin:0;background:transparent;overflow:hidden}</style><svg xmlns="http://www.w3.org/2000/svg" width="280" height="84">${cell(4, 176, 80, arm)}${cell(192, 84, 74, fist)}</svg>`);
fs.writeFileSync('Tools/art/Arms.json', JSON.stringify({ items: [{ name: 'arm', x: 4, y: 0, w: 176, h: 80, px: 0.02, py: 0.5 }, { name: 'fist', x: 192, y: 0, w: 84, h: 74, px: 0.5, py: 0.5 }] }));
