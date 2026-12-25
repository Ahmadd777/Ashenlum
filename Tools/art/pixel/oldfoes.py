# The painted enemies at the size the new ones have to have (16 dots a unit, shown 2x), every frame with its box: what has to be redrawn.   py -3 oldfoes.py out.png Name ...
import sys, json, glob, re
from PIL import Image, ImageDraw
rows = []
for n in sys.argv[2:]:
    p = [q for q in glob.glob(f'Tools/art/painted/{n}.png') + glob.glob(f'Assets/Sprites/**/{n}.png', recursive=True) if 'Pixel' not in q][0]; j = json.load(open(f'Tools/art/{n}.json')); im = Image.open(p).convert('RGBA'); m = glob.glob(f'Tools/art/painted/{n}.ppu'); q = int(open(m[0]).read()) if m else int(re.search(r'spritePixelsToUnits: (\d+)', open(p + '.meta').read()).group(1)); f = 32 / q; cs = []
    for i, nm in enumerate(j['names']):
        c = im.crop((i % j['cols'] * j['cw'], i // j['cols'] * j['ch'], (i % j['cols'] + 1) * j['cw'], (i // j['cols'] + 1) * j['ch'])); b = c.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox() or (0, 0, 9, 9); t = [round((b[k] - (j['px'], j['py'])[k % 2]) * f / 2) for k in range(4)]; c = c.crop(b); cs.append((c.resize((max(1, int(c.width * f)), max(1, int(c.height * f))), 1), f'{nm} {t[0]},{t[1]} {t[2]},{t[3]}'))
    rows.append((n, cs))
W = 1900; o = Image.new('RGB', (W, 4000), (120, 122, 128)); d = ImageDraw.Draw(o); y = 0
for n, cs in rows:
    x = h = 0
    for c, t in cs:
        w = max(c.width, 118)
        if x + w > W: x = 0; y += h + 14; h = 0
        d.text((x, y), t, fill=(255, 255, 0)); o.paste(c, (x, y + 12), c); x += w + 4; h = max(h, c.height)
    y += h + 16
o.crop((0, 0, W, min(y, 4000))).save(sys.argv[1])
