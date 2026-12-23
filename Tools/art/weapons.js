// The weapons as they look in his hand. Every one points right, and the grip is the pivot.
//   node Tools/art/weapons.js, then render.ps1 at 1280 x 960 into Assets/Sprites/Player/Weapons.png
const K = require('./kit'); const fs = require('fs');
// All black, no colour: what tells one from another is the outline, so each has a pale rim that shows on dark ground.
const I = '#050506', ST = '#17181b', HI = '#7d8086', SH = '#0a0a0c', V = '#24262a', VD = '#4a4d53', D = '#0f1012', DH = '#3a3d42', B = '#24262a', O = '#1d1f22', RIM = '#c9ccd2';
const W = 640, H = 240, G = 200, Y = 120; // grip at (200,120); 128 pixels to a unit
const p = (d, c, w = 5, s = I) => K.path(d, c, w, s);
const wrap = (x0, x1, c = VD) => { let s = p(`M${x0} ${Y - 9}L${x1} ${Y - 9}L${x1} ${Y + 9}L${x0} ${Y + 9}Z`, D); for (let x = x0 + 8; x < x1 - 6; x += 14) s += p(`M${x} ${Y - 7}L${x + 9} ${Y + 7}`, 'none', 4, c); return s; };
const art = {
    // A flight feather gone hard as steel: this is a world of birds.
    blade: p(`M236 ${Y - 12}C300 ${Y - 40} 420 ${Y - 40} 528 ${Y + 6}C470 ${Y + 22} 452 ${Y + 20} 438 ${Y + 17}L424 ${Y + 30}L404 ${Y + 20}C370 ${Y + 28} 340 ${Y + 27} 322 ${Y + 23}L306 ${Y + 34}L290 ${Y + 20}C268 ${Y + 20} 250 ${Y + 16} 236 ${Y + 10}Z`, ST)
        + p(`M244 ${Y + 5}C320 ${Y + 14} 420 ${Y + 14} 512 ${Y + 6}C452 ${Y + 18} 300 ${Y + 22} 244 ${Y + 8}Z`, SH, 0, 'none') + p(`M240 ${Y - 1}C330 ${Y - 8} 430 ${Y - 6} 518 ${Y + 5}`, 'none', 4, VD)
        + p(`M256 ${Y - 14}C320 ${Y - 32} 410 ${Y - 32} 494 ${Y - 8}`, 'none', 5, HI)
        + p(`M226 ${Y - 32}Q246 ${Y - 14} 238 ${Y}Q246 ${Y + 14} 226 ${Y + 32}Q220 ${Y} 226 ${Y - 32}Z`, V) + wrap(160, 228) + p(`M160 ${Y - 11}L142 ${Y}L160 ${Y + 11}Z`, V),
    katana: p(`M248 ${Y - 9}C360 ${Y - 14} 490 ${Y - 26} 606 ${Y - 62}C596 ${Y - 44} 588 ${Y - 38} 580 ${Y - 34}C480 ${Y + 4} 360 ${Y + 10} 248 ${Y + 9}Z`, ST)
        + p(`M252 ${Y - 5}C360 ${Y - 9} 480 ${Y - 20} 584 ${Y - 50}`, 'none', 5, SH) + p(`M252 ${Y + 5}C300 ${Y + 1} 330 ${Y + 6} 366 ${Y}S430 ${Y - 4} 466 ${Y - 11}S530 ${Y - 24} 578 ${Y - 39}`, 'none', 4, HI)
        + p(`M240 ${Y - 24}Q254 ${Y} 240 ${Y + 24}Q230 ${Y} 240 ${Y - 24}Z`, V) + wrap(140, 238, VD) + p(`M140 ${Y - 10}Q126 ${Y} 140 ${Y + 10}Z`, V) + p(`M146 ${Y + 8}Q128 ${Y + 36} 142 ${Y + 58}M150 ${Y + 8}Q142 ${Y + 32} 158 ${Y + 48}`, 'none', 5, V),
    spear: p(`M24 ${Y - 6}L470 ${Y - 6}L470 ${Y + 6}L24 ${Y + 6}Z`, ST) + p(`M30 ${Y - 2}L466 ${Y - 2}`, 'none', 3, VD) + wrap(166, 240, VD) + p(`M24 ${Y - 9}L6 ${Y}L24 ${Y + 9}Z`, B)
        + p(`M462 ${Y - 10}Q480 ${Y - 40} 520 ${Y - 34}Q500 ${Y - 22} 502 ${Y - 14}ZM462 ${Y + 10}Q480 ${Y + 40} 520 ${Y + 34}Q500 ${Y + 22} 502 ${Y + 14}Z`, D)
        + p(`M470 ${Y}Q508 ${Y - 24} 628 ${Y}Q508 ${Y + 24} 470 ${Y}Z`, ST) + p(`M486 ${Y}Q530 ${Y - 9} 606 ${Y}`, 'none', 4, HI) + `<circle cx="478" cy="${Y}" r="11" fill="${VD}" stroke="${I}" stroke-width="4"/>`,
    fists: p(`M154 ${Y - 20}L206 ${Y - 30}L206 ${Y + 30}L154 ${Y + 20}Z`, D) + p(`M166 ${Y - 12}L200 ${Y - 18}`, 'none', 5, DH)
        + p(`M200 ${Y - 34}Q240 ${Y - 48} 262 ${Y - 30}Q276 ${Y - 4} 262 ${Y + 26}Q236 ${Y + 44} 200 ${Y + 34}Z`, ST)
        + [-24, -5, 14].map(d => p(`M252 ${Y + d - 8}Q292 ${Y + d - 14} 318 ${Y + d + 4}Q286 ${Y + d + 9} 252 ${Y + d + 8}Z`, O)).join('') + [-24, -5, 14].map(d => p(`M260 ${Y + d - 3}Q284 ${Y + d - 6} 300 ${Y + d + 1}`, 'none', 3.5, HI)).join('')
        + p(`M212 ${Y - 14}L238 ${Y - 18}M212 ${Y + 2}L240 ${Y}M212 ${Y + 18}L238 ${Y + 18}`, 'none', 5, O),
};
// The same drawing underneath, fatter and pale, makes the rim.
const rim = a => a.replace(/fill="(?!none)[^"]*"/g, `fill="${RIM}"`).replace(/stroke="(?!none)[^"]*"/g, `stroke="${RIM}"`).replace(/stroke-width="([\d.]+)"/g, (m, w) => +w ? `stroke-width="${+w + 7}"` : m);
const names = Object.keys(art);
K.sheet('Temp/art/weapons.html', names.map(n => rim(art[n]) + art[n]), W, H, 2);
fs.writeFileSync('Tools/art/Weapons.json', JSON.stringify({ cw: W, ch: H, cols: 2, px: G, py: Y, names }));
