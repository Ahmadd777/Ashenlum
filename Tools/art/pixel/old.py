# The old painted pictures still in use (Temp/left.txt), side by side, with their size in dots and their foot point.   py -3 old.py -> Temp/shots/old.png
import json, glob, os
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None; need = {}
for l in open('Temp/left.txt', encoding='utf8').read().splitlines():
    p = l.split(' | ')
    if '#' in p[1]: f, n = p[1].split('#'); need.setdefault(f, set()).add(n)
cells = []
for f, ns in need.items():
    j = 'Tools/art/' + ('GroundDepth' if f == 'Depth.png' else f[:-4]) + '.json'
    if not os.path.exists(j) or json.load(open(j)).get('names'): continue
    d = json.load(open(j)); im = Image.open([p for p in glob.glob('Assets/**/*.png', recursive=True) if os.path.basename(p) == f][0]).convert('RGBA'); k = im.width / (d.get('w') or max(i['x'] + i['w'] for i in d['items']))
    if not d.get('w'): k = 1.5
    for i in d['items']:
        if i['name'] in ns: c = im.crop([int(v * k) for v in (i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])]).resize((max(1, i['w'] // 2), max(1, i['h'] // 2)), Image.LANCZOS); bb = c.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox() or (0, 0, 1, 1); cells.append((f[:-4] + '/' + i['name'], c, i, [round(v / 2) for v in bb]))
W = 1900; x = y = rh = 0; o = Image.new('RGB', (W, 3000), (120, 125, 130)); dr = ImageDraw.Draw(o)
for n, c, i, bb in sorted(cells, key=lambda q: q[1].height):
    w = max(c.width, 80) + 8
    if x + w > W: x = 0; y += rh + 16; rh = 0
    o.paste(c, (x, y + 12), c); dr.text((x, y), n.split('/')[1], fill=(255, 255, 0)); rh = max(rh, c.height); x += w; print(n, 'dots', i['w'] / 4, i['h'] / 4, 'pivot', round(i['px'], 3), round(i['py'], 3), 'ink', bb)
o.crop((0, 0, W, min(3000, y + rh + 20))).save('Temp/shots/old.png')
