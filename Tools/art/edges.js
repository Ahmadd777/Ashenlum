// The floors, walls and roofs of the later regions: the edges of ground.js in other stone.
//   node Tools/art/edges.js, then render each html it names into Assets/Sprites/World/Skin
const fs = require('fs');
require('child_process').execSync('node Tools/art/ground.js');
const moss = ['#1d3a36', '#16302f', '#1f423a', '#2f6149', '#3b7552', '#7fbf6e', '#5fa062', '#8fcf78', '#2f5f4c', '#24423f', '#1b2b40', '#2c4560', '#273d57', '#223550', '#152339', '#2a4358', '#1a2b42', '#5f86a6'];
const to = {
    // Frost and pale lichen on bare stone.
    EdgesFrost: ['#33424f', '#293643', '#3a4b59', '#5c7384', '#7f9aab', '#dcecf2', '#93aebd', '#bcd4de', '#4c6272', '#33434f', '#24303d', '#465b6c', '#3a4d5d', '#2f3f4d', '#1c2733', '#3d5060', '#212d39', '#9dbccb'],
    // Paper dust, old varnish, ink.
    EdgesInk: ['#1b1a30', '#151428', '#211f3a', '#383459', '#4d4877', '#a9a3d6', '#5f5990', '#8c86bd', '#2e2a4c', '#201e38', '#17172b', '#322f52', '#292645', '#201e38', '#121222', '#2d2a4a', '#171629', '#7b75ad'],
    // Silver sand and wet glass.
    EdgesSilver: ['#2a3a44', '#21303a', '#30434e', '#4c6873', '#6c8d97', '#cfeef0', '#83a9b0', '#a9d3d6', '#3f5964', '#2a3c46', '#1c2a36', '#3b5462', '#304552', '#263744', '#16222d', '#34495a', '#1a2833', '#8fc0c8'],
};
const e = fs.readFileSync('Temp/art/edges.html', 'utf8');
for (const [name, list] of Object.entries(to)) {
    let s = e; moss.forEach((c, i) => { s = s.split(c).join('@' + i + '@'); }); list.forEach((c, i) => { s = s.split('@' + i + '@').join(c); });
    fs.writeFileSync(`Temp/art/${name}.html`, s); console.log(`Temp/art/${name}.html 1024 768`);
}
