# The real screens again, put together with the new pictures at the places of today.
import sys; sys.dont_write_bytecode = True
from view import *
import json
TOWN = f'{ART}/Town'; CUR = json.load(open('/root/real/cur/Tools/art/pixel/place_Town.json')); THINGS = f'{ROOT}/Assets/Sprites/Pixel/Things/One/'
def pick(n): return load(next(p for p in (f'{TOWN}/{n}.png', f'/root/real/Assets/Sprites/Pixel/Places/Town/{n}.png', f'{ROOT}/Assets/Sprites/Pixel/Places/Town/{n}.png') if os.path.exists(p)))
def flame(v, x, y):                                      # a stand-in for the fire of the hearth, as high as in the game
    from PIL import ImageDraw
    d = ImageDraw.Draw(v)
    for dx, h, w_ in ((-11, 15, 4), (11, 17, 5), (0, 28, 7)):
        for k, c in ((1, 'c23c16'), (.75, 'f0802c'), (.45, 'ffd37a')): a, b = w_ * k, h * k; d.polygon([(x + dx - a, y - b * .25), (x + dx - a * .5, y), (x + dx + a * .5, y), (x + dx + a, y - b * .25), (x + dx + a * .3, y - b * .6), (x + dx + 1, y - b)], fill=tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,))
def scene(eye, hero=None, lit=False, washer=None, frame='idle_0', flip=False):
    b = CUR; v = Image.new('RGBA', (W, H), (0, 0, 0, 255)); air(v, b['back'], pick, eye, b['box'], ''); R = json.load(open(f'{TOWN}/ropes.json')); P = [p for p in b['pieces'] if not p['file'].startswith(('hang_', 'near_dark'))] + R['ropes'] + R['near']
    T = [(p['order'], 0, p) for p in P] + [(g['order'], 1, g) for g in b['bridges']] + [(2, 2, None), (-1, 3, None), (4.5, 4, None)]
    for o, k, p in sorted(T, key=lambda q: q[:2]):
        if k == 0: f = p['follow']; at(v, pick(p['file']), eye, p['at'][0] + (eye[0] - p['at'][0]) * f, p['at'][1] + (eye[1] - p['at'][1]) * f)
        elif k == 1:
            s = pick(p['strip']); A, B = p['from'], p['to']; n = int((B[0] - A[0]) * D); foot = s.height - p['foot']
            for i in range(n): u = i / n; x = A[0] + i / D; y = A[1] + (B[1] - A[1]) * u - p['sag'] * 4 * u * (1 - u); c = s.crop((i % s.width, 0, i % s.width + 1, s.height)); v.paste(c, (round((x - eye[0]) * D) + 320, round((eye[1] - y) * D) + 180 - foot), c)
        elif k == 2:
            l = b['lifts'][0]; wh = l['wheel']; rope = pick('rope')
            for s_, y in ((-1, l['low']), (1, l['high'])): x = wh[0] + s_ * l['gap']; [at(v, rope, eye, x - .06, yy) for yy in np.arange(y + 1.8, wh[1], 1)]; at(v, pick('basket_open'), eye, x - 1.25, y - 1.3); at(v, pick('basket_hooks'), eye, x - 1.25, y)
            at(v, pick('wheel_0'), eye, wh[0] - 1.1, wh[1] - 1.1); at(v, pick('knot_tied'), eye, 80.5 - 11 / D, 17.8 - 36 / D + .6)
            at(v, pick('jar'), eye, 82.4 - 14 / D, 39.1)
        elif k == 3: at(v, load(f'{THINGS}hearth_{9 if lit else 0}.png'), eye, 58.75, 35.875); lit and flame(v, round((62.6 - eye[0]) * D) + 320, round((eye[1] - 36) * D) + 180 - 19)
        elif k == 4:
            if washer: w_ = load(f'{ROOT}/Docs/Studio/Art/dima/people/Washer.png').crop((0, 0, 42, 36)); at(v, w_, eye, washer[0] - 17 / D, washer[1] - 1 / D)
            if hero: figure(v, 'Hero', frame, eye, *hero, flip=flip)
    return v.convert('RGB')
def fallview(d, hero=True):                              # the passage, he at depth d
    v = Image.new('RGBA', (W, H), (7, 6, 10, 255)); im = load(f'{TOWN}/throats/Emberfall_Town.png'); v.paste(im, (320 - im.width // 2, round(180 - (d + 36) * D)), im); hero and figure(v, 'Hero', 'jump_4', (0, 0), 0, 0); return v.convert('RGB')
V = dict(lit=((62, 39.87), (60, 36)), lift=((75.28, 38.9), (74.3, 35.3)), market=((66.97, 18.37), (66, 14.5)), torn=((36.94, 36.87), (36, 33)))
def sheet():
    from PIL import ImageDraw
    R = '/root/real/'; cw, ch = 800, 540; rows = []; way = Image.open(R + 'Docs/Studio/Test/real_screens_1/way.png').convert('RGB')
    def real(n, c): return Image.open(R + n).convert('RGB').crop((*c, c[0] + cw, c[1] + ch))
    def new(v, c): return v.resize((1280, 720), 0).crop((*c, c[0] + cw, c[1] + ch))
    rows.append(('1  Hearth and lit house', real('s_6_house_lit.png', (240, 110)), new(scene((62, 39.87), (64.4, 36), lit=False, washer=(58.9, 36), flip=True), (240, 110))))
    rows.append(('1  The same, fire burning (flame: stand-in)', real('s_5_lift_top.png', (0, 110)), new(scene((75.28, 38.9), (74.3, 35.1), lit=True), (0, 110))))
    rows.append(('3  Market: ropes end in the air', real('s_8_market.png', (300, 0)), new(scene(*V['market']), (300, 0))))
    rows.append(('4  Decoration ropes against used ropes', real('s_7_house_torn.png', (120, 60)), new(scene(*V['torn']), (120, 60))))
    for n, (c, r), d in (('2  The fall: roots', (1, 0), -27.5), ('2  The fall: first wood', (2, 1), 6), ('2  The fall: the way down', (0, 2), 13)): rows.append((n, way.crop((c * 600, r * 338, c * 600 + 600, r * 338 + 338)).resize((800, 450), 0), fallview(d).resize((800, 450), 0)))
    o = Image.new('RGB', (1620, sum(a.height + 34 for _, a, _ in rows)), (18, 16, 20)); g = ImageDraw.Draw(o); y = 0
    for n, a, b in rows: g.text((6, y + 6), n + '   REAL', fill=(240, 226, 190), font_size=19); g.text((826, y + 6), 'NEW, composed', fill=(240, 226, 190), font_size=19); o.paste(a, (0, y + 32)); o.paste(b, (820, y + 32)); y += a.height + 34
    o.save(f'{ART}/real_fixes_before_after.png')
if __name__ == '__main__': sheet()
