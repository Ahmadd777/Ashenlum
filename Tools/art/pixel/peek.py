# Looks at the pictures of a sheet, twice as big, on the colour of their region.   py -3 peek.py ledges | <Sheet.png> <Sheet.json> [colour] [scale] [names...]
import sys, json
from PIL import Image, ImageDraw
BG = dict(Emberfall=(163, 167, 143), Start=(98, 84, 120), Right=(70, 110, 90), Mire=(120, 124, 80), CinderWorks=(120, 50, 40), Spires=(150, 180, 200), DimArchive=(80, 60, 62), MirrorLake=(100, 140, 180), Ascent=(100, 45, 45), Finish=(200, 150, 90))
if sys.argv[1] == 'ledges':
    o = Image.new('RGB', (1900, 1300)); y = 0
    for n, c in BG.items():
        d = json.load(open(f'Tools/art/pixel/Ledges{n}.json'))['items']; im = Image.open(f'Assets/Sprites/Pixel/Things/Ledges{n}.png'); x = 10; o.paste(c, (0, y, 1900, y + 128))
        for k in sorted({i['name'].split('_')[0] for i in d}):
            for w in (3, 5, 7):
                i = next(q for q in d if q['name'] == f'{k}_{w}'); p = im.crop((i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])).resize((i['w'] * 2, i['h'] * 2), 0)
                if x + p.width < 1900: o.paste(p, (x, y + 30 - int((1 - i['py']) * i['h'] * 2)), p); x += p.width + 12
        y += 130
    o.save('Temp/shots/peek.png')
else:
    im = Image.open(sys.argv[1]).convert('RGBA'); d = json.load(open(sys.argv[2])); c = BG.get(sys.argv[3], (110, 114, 120)) if len(sys.argv) > 3 else (110, 114, 120); k = int(sys.argv[4]) if len(sys.argv) > 4 else 2; want = sys.argv[5:]
    o = Image.new('RGB', (1900, 4000), c); dr = ImageDraw.Draw(o); x = y = rh = 0
    for i in d['items']:
        if want and not any(i['name'].startswith(w) for w in want): continue
        p = im.crop((i['x'], i['y'], i['x'] + i['w'], i['y'] + i['h'])).resize((i['w'] * k, i['h'] * k), 0); w = max(p.width, 50) + 10
        if x + w > 1900: x = 0; y += rh + 16; rh = 0
        o.paste(p, (x, y + 12), p); dr.text((x, y), i['name'], fill=(255, 255, 0)); x += w; rh = max(rh, p.height)
    o.crop((0, 0, 1900, min(4000, y + rh + 14))).save('Temp/shots/peek.png')
