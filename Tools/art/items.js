// Icons for everything that can be owned: white drawing on a dark disc, like the first ones.
//   node Tools/art/items.js, then render.ps1 at 1024 x 768 into Assets/Sprites/Icons/Items.png
const K = require('./kit'); const fs = require('fs');
const W = '#ffffff', D = '#1e1e1e', G = '#9a9a9a';
const line = (d, w = 5, c = W) => K.path(d, 'none', w, c);
const solid = (d, c = W) => K.path(d, c, 0, 'none');
const flame = (x, y, s) => `M${x} ${y - 62 * s}C${x + 8 * s} ${y - 34 * s} ${x + 40 * s} ${y - 20 * s} ${x + 38 * s} ${y + 16 * s}C${x + 36 * s} ${y + 44 * s} ${x + 16 * s} ${y + 54 * s} ${x} ${y + 54 * s}C${x - 20 * s} ${y + 54 * s} ${x - 38 * s} ${y + 40 * s} ${x - 38 * s} ${y + 14 * s}C${x - 38 * s} ${y - 8 * s} ${x - 22 * s} ${y - 14 * s} ${x - 20 * s} ${y - 34 * s}C${x - 8 * s} ${y - 26 * s} ${x - 4 * s} ${y - 40 * s} ${x} ${y - 62 * s}Z`;
const star = (x, y, r) => `M${x} ${y - r}Q${x + r * .14} ${y - r * .14} ${x + r} ${y}Q${x + r * .14} ${y + r * .14} ${x} ${y + r}Q${x - r * .14} ${y + r * .14} ${x - r} ${y}Q${x - r * .14} ${y - r * .14} ${x} ${y - r}Z`;
const speed = (ys, x0, x1) => ys.map((y, i) => line(`M${x0 + (i % 2) * 14} ${y}L${x1 - (i % 3) * 9} ${y - 3}`, 3, G)).join('');

const icons = {
    chart: line('M58 84L104 68L152 86L198 70L198 172L152 188L104 170L58 186Z', 5) + line('M104 68L104 170M152 86L152 188', 2.5, G) + line('M74 158Q92 130 116 142T160 118', 3.5) + solid(star(172, 104, 17)),
    socket: `<circle cx="128" cy="128" r="58" fill="none" stroke="${W}" stroke-width="5" stroke-dasharray="26 10"/>` + line('M128 98L128 158M98 128L158 128', 9),
    emberheart: line('M128 190C66 148 56 108 78 84C98 64 120 76 128 96C136 76 158 64 178 84C200 108 190 148 128 190Z', 5.5) + solid(flame(128, 134, .56)),
    lastlight: solid('M108 126L148 126L146 196L110 196Z', '#d8d8d8') + line('M128 126L128 112', 4) + solid(flame(128, 88, .44)) + `<circle cx="128" cy="90" r="50" fill="none" stroke="${G}" stroke-width="2.5" stroke-dasharray="5 11"/>`,
    greedy: solid(flame(128, 122, 1.12)) + solid(star(128, 142, 34), D),
    swift: solid(flame(152, 128, .8)) + speed([88, 108, 128, 148, 168], 46, 112),
    kindling: line('M74 184L182 150M74 150L182 184', 11, '#d8d8d8') + solid(flame(128, 112, .82)) + solid(flame(128, 126, .4), D),
    blade: K.group(solid('M120 48L136 48L138 150L118 150Z') + solid('M120 48L128 32L136 48Z') + line('M96 154L160 154', 9) + line('M128 158L128 200', 10, '#d8d8d8') + `<circle cx="128" cy="208" r="8" fill="${W}"/>`, 'rotate(38 128 128)'),
    katana: K.group(solid('M121 158C116 110 122 66 146 28C150 40 150 50 147 58C134 92 134 124 136 158Z') + line('M106 162L152 162', 8) + line('M129 166L132 214', 11, '#d8d8d8') + line('M126 178L136 184M127 194L137 200', 3, D), 'rotate(34 128 128)') + line('M52 92Q96 60 140 62', 3.5, G),
    spear: K.group(line('M128 98L128 226', 6, '#d8d8d8') + solid('M128 22Q148 62 142 92L128 106L114 92Q108 62 128 22Z') + line('M108 110L148 110', 5) + line('M92 60L92 104M164 60L164 104', 3, G), 'rotate(52 128 128)'),
    fists: solid('M84 104Q84 90 98 90L104 90Q108 82 118 86L126 86Q134 82 140 90L150 90Q162 90 162 104L162 134Q160 160 134 164L106 164Q84 158 84 134Z') + line('M104 92L104 116M124 90L124 116M143 92L143 116M88 134L122 134', 4.5, D) + line('M176 84L194 70M182 110L206 106M180 138L202 148', 5) + solid(flame(66, 162, .34)),
    glide: solid('M128 64Q140 64 140 84L142 104Q190 74 232 112Q204 112 194 128Q180 122 168 138Q154 134 142 150L138 196L128 210L118 196L114 150Q102 134 88 138Q76 122 62 128Q52 112 24 112Q66 74 114 104L116 84Q116 64 128 64Z') + line('M76 172Q100 160 104 186M180 172Q156 160 152 186', 4, G),
    lantern: line('M104 74Q128 38 152 74', 8) + solid('M92 78L164 78L156 94L100 94Z') + line('M102 96L96 178M154 96L160 178', 8) + solid('M88 178L168 178L176 198L80 198Z') + solid(flame(128, 142, .56)) + line('M66 110L46 100M62 140L40 140M190 110L210 100M194 140L216 140', 5, G),
    dive: K.group(solid('M128 158L104 118L118 122L116 58Q128 46 140 58L138 122L152 118Z')) + line('M58 186Q128 164 198 186', 6) + line('M80 170L64 150M104 160L96 144M152 160L160 144M176 170L192 150', 4, G) + line('M100 60L100 92M156 60L156 92', 3, G),
};
const names = Object.keys(icons);
K.sheet('Temp/art/items.html', names.map(n => `<circle cx="128" cy="128" r="113" fill="${D}" stroke="${W}" stroke-width="3"/>` + icons[n]), 256, 256, 4);
fs.writeFileSync('Tools/art/Items.json', JSON.stringify({ cw: 256, ch: 256, cols: 4, px: 128, py: 128, names }));
