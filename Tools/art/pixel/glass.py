# THE GLASS HOUSE ON THE SLEEPER, built from its picture (WORLDS.md). Her back is the ground: one curve (TOP), and how far it swells when she breathes in
# (SWELL). Everything that is iron stands still, everything that grows goes with her.   py -3 glass.py  -> Assets/Sprites/Pixel/Places/Glass, place_Glass.json, Temp/places/Glass.png
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
import worlds as w, greenhouse as gh, props
from worlds import Pic, noise, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Glass'); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(ROOT, 'Temp', 'places'), exist_ok=True)
D = 16; BOX = (0, 0, 184, 84); art = {}
book = dict(box=BOX, start=[56., 39.], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[], seeds=[], throats=[])
def save(name, p, clear=True): a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1') if clear else np.full(p.m.shape, 255, 'u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def piece(name, W, H, fn): w.size(W, H); p = Pic(); fn(p); save(name, p)
def hang(name, x, y, order, anchor, follow=0.): h = art[name].height; book['pieces'].append(dict(file=name, at=[x - anchor[0] / D, y - (h - anchor[1]) / D], order=order, follow=follow))
def stand(name, pts, through=True, closed=False): book['solids'].append(dict(name=name, line=[round(float(v), 4) for q in pts for v in q], through=through, closed=closed))
def back(name, W, H, follow, fn, clear=True): w.size(W, H); p = Pic(); fn(p); save(name, p, clear); book['back'].append(dict(name=name, set='', follow=follow, w=W, h=H))

# ==== HER ====   left end of the curve, and the points it goes through
L, R = 52, 184
TOP = PchipInterpolator(*zip((50, 36), (58, 36), (66, 34.4), (76, 32.2), (84, 31.6), (90, 32.4), (97, 32.2), (106, 35.4), (118, 41.4), (130, 45.4), (142, 47.4), (152, 47.6), (164, 45.6), (174, 42.6), (180, 41.6), (186, 41.6)))
SWELL = PchipInterpolator(*zip((50, 0), (68, 0), (84, .35), (97, .5), (108, 1.2), (120, 2.1), (134, 2.9), (146, 3.1), (156, 2.8), (168, 1.4), (178, .3), (186, 0)))
xs = np.arange(L, R + 1); book['sleeper'] = dict(left=L, bottom=0., top=[round(float(v), 4) for v in TOP(xs)], swell=[round(float(v), 4) for v in SWELL(xs)], chest=146.)
HIGH = 54
def body(p):
    xx, yy = w.xx, w.yy; X = L + (xx[0] + .5) / D; g = (HIGH - TOP(X)) * D; m = yy >= g[None]; q = lambda x, y: ((x - L) * D, (HIGH - y) * D)
    gh.feathers(p, m, *q(150, 8), 26, 38); gh.feathers(p, m & (X[None] < 116 - (yy - g[None]) * .02), *q(118, 6), 24, 34, ('4f371f', '67491f', '7e5c2d', '2a1c12', 'b58b44'))
    gh.feathers(p, m & (X[None] < 60 + 3 * noise(24, 2, 8) + (yy - g[None]) * .02), *q(66, -6), 24, 34)                # the same rows, dot for dot, as in the passage
    far = np.clip((yy - g[None] - 60) / 260., 0, 1)                                                                  # it gets dark under the wings
    for a, k in ((.25, .86), (.45, .84), (.65, .80), (.85, .74)): p.shade(m & (far + .10 * (noise(31, 2, 7) - .5) > a), (k * .98, k * .96, k))
    # her head lies on her own breast, the bill under the left end of the hall. She has not opened that eye for a hundred years
    cx, cy = q(88.5, 27.7); H = lambda pts: [(cx + a * 1.35, cy + b * 1.2) for a, b in pts]
    hd = p.poly(curve(H([(-94, 40), (-84, -6), (-50, -40), (2, -54), (52, -42), (84, -6), (92, 40), (74, 70), (40, 84), (0, 88), (-44, 84), (-78, 66), (-94, 40)])).tolist()) & m; gh.feathers(p, hd, cx + 176, cy + 34, 18, 24, gh.DOWN); p.put(hd & (edge(hd, 1) | edge(hd, 2) | edge(hd, 3)), 'f7dd8c'); p.put(edge(~hd & m, -2) & hd, '3a2816')
    bk = p.poly(curve(H([(-76, 4), (-114, 6), (-170, 24), (-206, 48), (-198, 55), (-150, 52), (-84, 56)])).tolist(), '6d6a5a') ; p.put(bk & (yy < cy + 36 + (cx - 90 - xx) * .15), '8f8b74'); p.put(edge(bk, 1) | edge(bk, 2), 'd8d4b0'); p.line(curve(H([(-194, 51), (-150, 42), (-80, 36), (-54, 40)])).tolist(), '3a3428', 3)
    e = np.hypot((xx - cx + 150) / 2.4, yy - cy - 26); p.put(e < 3.4, '3a3428')
    lid = p.poly(curve(H([(-38, 8), (-22, -8), (4, -12), (28, -4), (38, 12), (2, 20), (-28, 16)])).tolist(), '8a6430'); p.put(edge(lid, 1) | edge(lid, 2), 'ecc86c'); p.line(curve(H([(-42, 8), (-22, 19), (8, 23), (42, 12)])).tolist(), '2a1a10', 4)
    [p.line(H([(x, y), (x + dx, y + 9)]), '2a1a10', 2) for x, y, dx in ((-28, 17, -5), (-14, 21, -3), (0, 23, 0), (14, 22, 3), (28, 18, 5))]
    gh.moss(p, m, g[None], 14, -1, 14); n = noise(44, 2, 71)[:1]; gh.moss(p, m, g[None], 24, .62, 44)
    # grass on the moss, and small round flowers
    r = np.random.default_rng(5)
    for x in range(6, w.W - 6, 3):
        if r.random() < .34: h = int(r.integers(2, 7)); y = int(g[x]); p.line([(x, y + 1), (x + int(r.integers(-1, 2)), y - h)], ('5f7f3a', '7fa048', 'c4dc6c')[int(r.integers(0, 3))])
    for x in range(30, w.W - 20, 71): x += int(r.integers(-24, 25)); y = int(g[min(x, w.W - 1)]); p.line([(x, y), (x, y - 8)], gh.STALK); p.put(np.hypot(xx - x, yy - y + 10) < 2.6, 'f0e6b0'); p.put(np.hypot(xx - x, yy - y + 10) < 1.2, 'c79a4e')
piece('body', (R - L) * D, HIGH * D, body)

# ==== THE HOUSE ====   sky, the great fan of panes, and the iron that is nearer
def sky(p): n = noise(120, 3, 4); d = np.hypot((w.xx - 360) / 1.5, w.yy - 40) / 420 + (n - .5) * .16; [p.put(d < a, c) for a, c in ((9, 'b9cc84'), (.90, 'c9d88a'), (.66, 'd9de94'), (.42, 'e6dd9c'), (.22, 'f3ecb4'))]; [gh.bush(p, x, y, r, 'a4bd78', 'b3c47e') for x, y, r in ((40, 330, 70), (190, 380, 80), (330, 350, 60), (470, 372, 84), (610, 330, 66))]
back('back_0', 640, 480, 1., sky, False)
def dome(p): gone = gh.fan(p, np.ones(p.m.shape, bool), 830, -240, 15., 62, 60, 21, .12, 3.4); p.m[gone & (noise(7, 1, 3) > .2)] = False; [p.shade((w.xx > x0 - (w.yy - 300) * .34) & (w.xx < x0 + wd - (w.yy - 300) * .20), (k, k, 1.0)) for x0, wd, k in ((420, 80, 1.13), (700, 50, 1.10), (900, 120, 1.14), (1240, 70, 1.12), (1560, 110, 1.13))]
back('back_1', 1920, 720, .5, dome)
def near(p):                                             # great arches of iron, with whatever has climbed them
    xx, yy = w.xx, w.yy
    for i, c in enumerate(range(120, 2700, 460)):
        for s in (-1, 1): r = curve([(c, 60 + i % 2 * 40), (c + s * 90, 130 + i % 2 * 40), (c + s * 176, 330), (c + s * 206, 620), (c + s * 210, 960)]).tolist(); p.line(r, '3b5a3c', 11); p.line([(a - 3, b) for a, b in r], '64854f', 2); [gh.ivy(p, *r[int(len(r) * v)], L_, i * 7 + int(v * 50), ('3b5a3c', '4d6b40', '587847')) for v, L_ in ((.10, 70), (.19, 44), (.27, 90), (.34, 60))]
        # Nothing here lies level: what lies level is a floor, and this is only a picture of one.
        x, y = c + (60 if i % 2 else -70), 200 + i % 2 * 40; p.line([(x, y), (x, 92 + i % 2 * 40)], '3b5a3c'); [p.line([(x - 12, y), (x - 9, y + 40)], '2f4a34'), p.line([(x + 12, y), (x + 9, y + 40)], '2f4a34')]; gh.bush(p, x, y + 36, 21, '3f5a36', '587847'); p.poly([(x - 14, y + 42), (x + 14, y + 42), (x + 10, y + 60), (x - 10, y + 60)], '6d4e2a')
back('back_2', 2800, 960, .25, near)
book['drift'] = [dict(colour='f3ecb4', count=34, x=.25, y=.22, size=1), dict(colour='c4dc6c', count=12, x=-.4, y=-.3, size=2)]

# ==== IRON HE CAN STAND ON ====
def deck(units):                                         # a gallery: grating, a rail behind him, two brackets
    W = int(units * D) + 12
    def f(p):
        xx, yy = w.xx, w.yy; y = 40
        for x in range(8, W - 6, 22): p.line([(x, y), (x, y - 26)], '2f4a34', 2)
        p.line([(6, y - 27), (W - 7, y - 27)], '2f4a34', 3); p.line([(6, y - 28), (W - 7, y - 28)], '587847'); p.line([(6, y - 13), (W - 7, y - 13)], '2f4a34')
        for x in range(8, W - 20, 22): c = np.hypot(xx - x - 11, yy - y + 13); p.put((np.abs(c - 7) < 1), '2f4a34')
        m = (yy >= y) & (yy < y + 9) & (xx >= 2) & (xx < W - 2); p.put(m, gh.IRON); p.put(m & (yy < y + 2), 'd2e08c'); p.put(m & (yy == y + 2), gh.IRONLIT); p.put(m & (yy > y + 3) & (yy < y + 7) & (xx % 6 < 3), '0e1a14')
        for x, s in ((10, 1), (W - 11, -1)): r = curve([(x, y + 9), (x + s * 4, y + 22), (x + s * 18, y + 9)]).tolist(); p.line(r, gh.IRON, 3)
        r = np.random.default_rng(int(units * 10)); [gh.ivy(p, int(x), y + 7, int(r.integers(14, 38)), int(x)) for x in r.integers(8, W - 8, max(2, int(units / 2.4)))]
    return W, 84, f
def rod(p): p.put((w.xx > 2) & (w.xx < 6), gh.IRON); p.put(w.xx == 3, gh.IRONLIT); [p.put((np.abs(w.yy - y) < 3), gh.IRON) for y in range(20, w.H, 90)]
piece('rod', 9, 480, rod)
def gallery(x, y, units):                                # x: its middle
    n = f'deck_{str(units).replace(".", "_")}'
    if n not in art: piece(n, *deck(units))
    hang(n, x, y, -4, (art[n].width / 2, 40)); stand(f'deck {x}', [(x - units / 2, y), (x + units / 2, y)]); [hang('rod', x + s * (units / 2 - .5), y + 30, -5, (4, 0)) for s in (-1, 1)]
gallery(84.5, 41.0, 8); gallery(115., 46.9, 7); gallery(145.5, 50.3, 9); gallery(131.5, 57.4, 7); gallery(121., 62.0, 6)          # the first of these two takes a seed AND her breath: 56.1 without it, 58.5 with it

# ==== SEEDS ====
def seed(p): x, y = 15, 30; b = np.hypot((w.xx - x) / .8, w.yy - y + 12) < 11; p.put(b, gh.POD); p.put(b & (np.hypot(w.xx - x + 3, w.yy - y + 15) < 5), gh.PODLIT); p.put(edge(b, -1) | edge(b, 0, -1), '5f2632'); p.line([(x, y), (x, y - 3)], gh.STALK, 3); p.poly([(x - 3, y - 22), (x, y - 29), (x + 3, y - 22)], gh.PODTIP); [p.poly([(x, y), (x + s * 9, y - 5), (x + s * 13, y - 1), (x + s * 6, y)], c) for s, c in ((-1, gh.STALKLIT), (1, gh.STALK))]
piece('seed', 31, 31, seed)
def cap(dry):                                            # red like the seed it comes from: what is red here can be stood on
    def f(p):
        x, y = 22, 3; c = p.poly([(x - 21, y), (x + 21, y), (x + 15, y + 7), (x, y + 11), (x - 15, y + 7)], '6b4a3a' if dry else gh.POD); p.put(c & (w.xx > x + 6), '4a3228' if dry else '5f2632'); p.put(c & (w.yy < y + 5) & (np.abs((w.xx - x + 40) % 8 - 4) < 1.2), '86604a' if dry else gh.PODLIT); p.put(edge(c, 1) | edge(c, 2), 'b08a68' if dry else 'ffd0bc')
        for s_ in (-1, 1): p.poly([(x + s_ * 3, y + 9), (x + s_ * 9, y + 8), (x + s_ * 12, y + 12), (x + s_ * 4, y + 12)], '6d6a34' if dry else gh.STALKLIT); dry and p.poly([(x + s_ * 21, y), (x + s_ * 13, y + 1), (x + s_ * 17, y + 8)], '6b4a3a')
    return f
piece('cap', 45, 16, cap(False)); piece('cap_dry', 45, 16, cap(True))
def stalk(p): r = [(7 + 2.4 * np.sin(y / 15.), y) for y in range(0, w.H + 2, 2)]; p.line(r, gh.STALK, 5); p.line([(a - 1, b) for a, b in r], gh.STALKLIT, 1); [p.poly([(7, y), (7 + s * 6, y - 4), (7 + s * 7, y + 1)], '4f7434') for y, s in ((22, 1), (46, -1), (70, 1))]
piece('stalk', 15, 96, stalk)
for x in (75.4, 126.8, 160.): book['seeds'].append(dict(x=x, y=round(float(TOP(x)), 4), height=4.6))

props.add(piece)

# ==== WAYS ====
stand('floor in', [(0, 36), (52.5, 36), (52.5, 32), (0, 32)], False, True); stand('roof in', [(0, 44.4), (28, 44.4), (52, 46.3), (52, 84), (0, 84)], False, True); stand('right end', [(184.4, 0), (184.4, 84)], False)
def pillar(p): xx, yy = w.xx, w.yy; m = (xx > 6) & (xx < 26); p.put(m, gh.IRON); p.put(m & (xx < 11), gh.IRONLIT); p.put(m & (xx > 21), '0e1a14'); [p.put(np.hypot(xx - 16, yy - y) < 2.4, '0e1a14') for y in range(12, w.H, 26)]; [(p.put((yy >= y) & (yy < y + 9) & (xx > 1) & (xx < 31), gh.IRON), p.put((yy >= y) & (yy < y + 2) & (xx > 1) & (xx < 31), gh.IRONLIT)) for y in (0, w.H - 9)]
piece('pillar', 32, 190, pillar); hang('pillar', 52., 36., 1, (16, 166))
def front(p): xx, yy = w.xx, w.yy; p.put(xx < 1e9, gh.IRON); c = (xx * .9 + yy * .35) % 58; p.put(c < 3, gh.IRONLIT); p.put((c >= 3) & (c < 5), '0e1a14'); p.put(np.hypot(c - 14, (yy % 26) - 13) < 2.2, gh.BAR); p.put(xx > w.W - 4, '0e1a14')
piece('porch', 832, 480, front); hang('porch', 52., 54., -3, (832, 480))
under = lambda p: (gh.feathers(p, w.xx < 1e9, 1056, 512, 24, 34))
piece('porch_low', 832, 416, under); hang('porch_low', 52., 0., -7, (832, 416))
book['throats'] = [dict(picture='Town_Glass', at=[26., 40.], above=14., way=[-1, 0], id='Glass_0', to='Town', target='Town_1', enter=[56., 38.1], reach=0.)]
book['doors'] = [dict(name='Way on, for now', id='Glass_9', to='Right', target='Right_1', at=[181., 43.7], offset=[-3., 0], size=[2., 6.])]
book['rooms'] = [dict(name='The Glass House', at=[0, 0, 184, 84])]; book['edge'] = [0, 8, 184, 84]; book['deep'] = [-20, -9, 200, 3.5]
book['things'] = [dict(kind='rest', id='glass_chest', what='The Sleeper', x=145.5, y=50.3)] + [dict(kind='money', id=f'glass_money_{i}', x=x, y=y) for i, (x, y) in enumerate(((86.5, 41.), (117., 46.9), (121., 62.)))]
if __name__ == '__main__':
    json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Glass.json'), 'w'), indent=0)
    im = Image.new('RGBA', ((BOX[2] - BOX[0]) * D, (BOX[3] - BOX[1]) * D), (185, 204, 132, 255)); b1 = art['back_1']; im.alpha_composite(b1.resize((b1.width * 2, b1.height * 2), 0).crop((0, 0, *im.size)))
    def lay(q, x, y): q = q.crop((max(0, -int(x)), max(0, -int(y)), q.width, q.height)); im.alpha_composite(q, (max(0, int(x)), max(0, int(y))))
    for k in sorted(book['pieces'] + [dict(file='body', at=[L, 0], order=-6)], key=lambda k: k['order']): q = art[k['file']]; lay(q, k['at'][0] * D, (BOX[3] - k['at'][1]) * D - q.height)
    for s in book['seeds']: lay(art['seed'], s['x'] * D - 15, (BOX[3] - s['y']) * D - 30); lay(art['cap'], (s['x'] + 5) * D - 22, (BOX[3] - s['y'] - s['height']) * D)
    im.convert('RGB').save(os.path.join(ROOT, 'Temp', 'places', 'Glass.png')); print(len(art), 'pieces', len(book['pieces']), 'hung', len(book['solids']), 'solid', im.size)
