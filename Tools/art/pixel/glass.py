# THE GLASS HOUSE ON THE SLEEPER, built from its picture (WORLDS.md). Her back is the ground: one curve (TOP), and how far it swells when she breathes in
# (SWELL). Everything that is iron stands still, everything that grows goes with her.   py -3 glass.py  -> Assets/Sprites/Pixel/Places/Glass, place_Glass.json, Temp/places/Glass.png
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
import worlds as w, greenhouse as gh, props
from worlds import Pic, noise, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Glass'); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(ROOT, 'Temp', 'places'), exist_ok=True)
D = 16; BOX = (0, 0, 312, 116); art = {}
book = dict(box=BOX, start=[56., 39.], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[], seeds=[], throats=[])
def save(name, p, clear=True): a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1') if clear else np.full(p.m.shape, 255, 'u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def piece(name, W, H, fn): w.size(W, H); p = Pic(); fn(p); save(name, p)
def hang(name, x, y, order, anchor, follow=0.): h = art[name].height; book['pieces'].append(dict(file=name, at=[x - anchor[0] / D, y - (h - anchor[1]) / D], order=order, follow=follow))
def stand(name, pts, through=True, closed=False): book['solids'].append(dict(name=name, line=[round(float(v), 4) for q in pts for v in q], through=through, closed=closed))
def back(name, W, H, follow, fn, clear=True): w.size(W, H); p = Pic(); fn(p); save(name, p, clear); book['back'].append(dict(name=name, set='', follow=follow, w=W, h=H))

# ==== HER ====   left end of the curve, and the points it goes through
L, R = 52, 188
TOP = PchipInterpolator(*zip((50, 36), (58, 36), (66, 34.4), (76, 32.2), (84, 31.6), (90, 32.4), (97, 32.2), (106, 35.4), (118, 41.4), (130, 45.4), (142, 47.4), (152, 47.6), (164, 45.6), (174, 42.6), (181, 40.9), (186, 40.), (190, 40.)))
SWELL = PchipInterpolator(*zip((50, 0), (68, 0), (84, .35), (97, .5), (108, 1.2), (120, 2.1), (134, 2.9), (146, 3.1), (156, 2.8), (168, 1.4), (178, .3), (185, 0), (190, 0)))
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
FAR = dict(iron='48694a', lit='66895a', bar='5d7f50')     # the air lies in front of it: only what he can stand on is as dark as iron
def dome(p):                                             # two fans: one over her head, one over her tail, and a great arch of iron where they meet
    xx, yy = w.xx, w.yy; seam = 1610 + (yy - 720) ** 2 / 2600.; one = xx < seam; gone = gh.fan(p, one, 830, -240, 15., 62, 60, 21, .12, 3.4, **FAR); gone = gone | gh.fan(p, ~one, 2380, -330, 13., 74, 60, 33, .15, 3.4, **FAR); p.m[gone & (noise(7, 1, 3) > .2)] = False
    [p.shade((xx > x0 - (yy - 300) * .34) & (xx < x0 + wd - (yy - 300) * .20), (k, k, 1.0)) for x0, wd, k in ((420, 80, 1.13), (700, 50, 1.10), (900, 120, 1.14), (1240, 70, 1.12), (1560, 110, 1.13), (1980, 90, 1.13), (2300, 60, 1.11), (2620, 130, 1.13))]
    d = xx - seam; m = np.abs(d) < 9; p.m[m] = True; p.put(m, '48694a'); p.put(m & (d < -5), '66895a'); p.put(m & (d > -3) & (d < 5) & (yy % 26 < 3), '5d7f50')
back('back_1', 3008, 720, .5, dome)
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
def rod(p): p.put((w.xx > 2) & (w.xx < 5), '35543a'); p.put(w.xx == 3, '587847'); [p.put((np.abs(w.yy - y) < 2) & (w.xx > 1) & (w.xx < 7), '35543a') for y in range(20, w.H, 90)]
def rods(y, *at, up=30):                                        # they end where the roof is
    for x in at:
        h = round(min(up, (89.4 if 95 < x < 191 else 116) - y) * 2) / 2; n = f'rod_{int(h * 2)}'
        if n not in art: piece(n, 9, int(h * D), rod)
        hang(n, x, y + h, -5, (4, 0))
def gallery(x, y, units, up=30):                                # x: its middle
    n = f'deck_{str(units).replace(".", "_")}'
    if n not in art: piece(n, *deck(units))
    hang(n, x, y, -4, (art[n].width / 2, 40)); stand(f'deck {x}', [(x - units / 2, y), (x + units / 2, y)]); rods(y, *[x + s * (units / 2 - .5) for s in (-1, 1)], up=up)
gallery(84.5, 41.0, 8); gallery(115., 46.9, 9); gallery(131.5, 57.4, 7); gallery(121., 62.0, 6)          # the first of these two takes a seed AND her breath: 56.1 without it, 58.5 with it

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
for x in (75.4, 125.2, 136., 160.): book['seeds'].append(dict(x=x, y=round(float(TOP(x)), 4), height=4.6))

props.add(piece)

# ==== THE SPEAR IN HER BACK ====   and the brambles that shut the chest while the first gardener is up
def spear(p):                                            # black iron, no colour: it does not belong to anything that grows here
    xx, yy = w.xx, w.yy; q = lambda t: (52 - 26 * t, 5 + 92 * t); n = noise(7, 2, 3); m = np.hypot((xx - 26) / 27., (yy - 99) / 7.) < .8 + .5 * n; p.put(m & (yy > 92), '4a4632'); p.put(m & (yy > 92) & (n > .5), '6d6a4a'); p.put(np.hypot((xx - 26) / 9., (yy - 98) / 3.4) < 1, '4a1a20'); p.put(np.hypot((xx - 25) / 5., (yy - 98) / 1.8) < 1, '7a2a2a')
    p.line([q(.02), q(.8)], '0c0a12', 5); p.line([q(.02), q(.8)], '2c2834', 3); p.line([(q(.03)[0] - 2, q(.03)[1]), (q(.78)[0] - 2, q(.78)[1])], '6d6878', 1); a, b_ = q(.76); h = p.poly([(a + 5, b_ - 5), (a + 9, b_ + 5), (a + 3, b_ + 19), (a - 9, b_ + 25), (a - 9, b_ + 6), (a - 4, b_ - 6)], '14111c'); p.put(edge(h, 0, 1), 'c8c4d0'); p.put(edge(h, 1), '8a8696')
    for t in (.60, .64, .68): x, y = q(t); p.line([(x - 4, y - 2), (x + 4, y + 2)], 'b09c84', 2)
    x, y = q(.02); p.put(np.hypot(xx - x, yy - y) < 4, '14111c'); p.put(np.hypot(xx - x + 1, yy - y + 1) < 1.6, '8a8696')
    for i, L_ in enumerate((22, 15, 27)): x, y = q(.6); t = curve([(x, y), (x - 6 - i * 3, y + L_ * .4), (x - 4 - i * 5, y + L_)]).tolist(); p.line(t, '3a3644', 2); p.line([(a_ - 1, b__) for a_, b__ in t[:len(t) // 2]], '6d6878')
    p.put(p.m & (yy > 101), '4a4632')
piece('spear', 64, 104, spear)
def bramble(tall):
    def f(p):
        xx, yy = w.xx, w.yy; r = np.random.default_rng(12); long_ = w.H if tall else w.W; mid = (w.W if tall else w.H) / 2; pt = (lambda u, v: (mid + v, w.H - u)) if tall else (lambda u, v: (u, mid + v))
        for k, (c, l, wd) in enumerate((('1f1428', '2c1c36', 8), ('1f1428', '432b4e', 7), ('2c1c36', '5a3f66', 6), ('432b4e', '7b5a86', 5))):
            t = [pt(u, (mid - 9) * np.sin(u / (31 + 7 * k) + k * 1.9)) for u in range(-2, long_ + 4, 2)]; p.line(t, c, wd); p.line([(a - 1, b - 1) for a, b in t], l, 1)
            for i in range(6 + k * 3, len(t) - 6, 11): a, b = t[i]; s = 1 if (i + k) % 2 else -1; e = (a + 9 * s, b - 5) if tall else (a - 5, b + 9 * s); p.poly([(a - 2, b - 2), e, (a + 2, b + 2)], l); p.line([(e[0] - s, e[1]), e] if tall else [(e[0], e[1] - s), e], 'f0b0a0')
    return f
piece('hedge', 44, 384, bramble(True)); piece('hedge_top', 640, 40, bramble(False))
book['keeper'] = dict(at=151.5, spear=145.8, left=129.6, right=164.4, gates=[128.2, 165.8], top=65.4, middle=[147., 54.6])

# ==== WAYS ====
stand('floor in', [(0, 36), (52.5, 36), (52.5, 32), (0, 32)], False, True); stand('roof in', [(0, 44.4), (28, 44.4), (52, 46.3), (52, 116), (0, 116)], False, True); stand('right end', [(312.4, 57.5), (312.4, 116)], False); stand('end of the house', [(310, 42), (368, 42), (368, 38), (310, 38)], False, True); stand('end of the house up', [(312.4, 57.5), (368, 57.5)], False)
def pillar(p): xx, yy = w.xx, w.yy; m = (xx > 6) & (xx < 26); p.put(m, gh.IRON); p.put(m & (xx < 11), gh.IRONLIT); p.put(m & (xx > 21), '0e1a14'); [p.put(np.hypot(xx - 16, yy - y) < 2.4, '0e1a14') for y in range(12, w.H, 26)]; [(p.put((yy >= y) & (yy < y + 9) & (xx > 1) & (xx < 31), gh.IRON), p.put((yy >= y) & (yy < y + 2) & (xx > 1) & (xx < 31), gh.IRONLIT)) for y in (0, w.H - 9)]
piece('pillar', 32, 190, pillar); hang('pillar', 52., 36., 1, (16, 166))
def front(p): xx, yy = w.xx, w.yy - w.H + 480; p.put(xx < 1e9, gh.IRON); c = (xx * .9 + yy * .35) % 58; p.put(c < 3, gh.IRONLIT); p.put((c >= 3) & (c < 5), '0e1a14'); p.put(np.hypot(c - 14, (yy % 26) - 13) < 2.2, gh.BAR); p.put(xx > w.W - 4, '0e1a14')
piece('porch', 832, 992, front); hang('porch', 52., 54., -3, (832, 992))
under = lambda p: (gh.feathers(p, w.xx < 1e9, 1056, 512, 24, 34))
piece('porch_low', 832, 416, under); hang('porch_low', 52., 0., -7, (832, 416))
book['throats'] = [dict(picture='Town_Glass', at=[26., 40.], above=14., way=[-1, 0], id='Glass_0', to='Town', target='Town_1', enter=[56., 38.1], reach=0.), dict(picture='Street_Glass', at=[102., 12.], above=11.5, way=[-1, 0], id='Right_3', to='Street', target='Mire_1', enter=[139., 16.1], reach=0.)]

# ==== UNDER THE WING ====   a still picture in front of her body: the mass above it swells, the room in it does not. Her heart is the lamp
def bands(p, m, cx, cy, sq, cols, wob=17):               # light in rings with a living edge, nearest first
    d = np.hypot((w.xx - cx) / sq, w.yy - cy) + wob * (noise(34, 2, 31) - .5)
    for rad, c in cols: p.put(m & (d < rad), c)
def cave(p):
    xx, yy = w.xx, w.yy; q = lambda x, y: ((x - 124) * D, (40 - y) * D); n = noise(21, 2, 9); X = 124 + xx / D; Y = 40 - yy / D
    top = np.interp(X[0], (124, 128, 131, 136, 146, 158, 172, 186, 187.8, 188, 194, 194.2, 197, 199), (26, 27.6, 30, 32.6, 34.4, 35.2, 34.8, 35.8, 37, 40.2, 40.2, 37, 33, 29)); room = (Y < top[None] - .5 * noise(15, 2, 4)[:1] * (np.abs(X[0] - 191) > 3)) & (Y > 14) & (X > 127.6 + .9 * noise(17, 2, 6)[:, :1] + np.clip((20 - Y) / 6., 0, 1) ** 2 * 1.2) & (X < 198 - .6 * noise(17, 2, 8)[:, :1])
    room |= (Y > 8) & (Y < 16.4 + .3 * np.sin(X[0] * 2.)[None]) & (X < 134.4 + .5 * noise(13, 2, 6)[:, :1] + np.clip(9.5 - Y, 0, 1) * .6)                                              # ... and the hole he crawls in through
    p.m[:] = False; rim = np.zeros_like(room); [rim.__ior__(np.roll(np.roll(room, dy, 0), dx, 1)) for dy, dx in ((26, 0), (-26, 0), (0, 40), (0, -40), (20, 26), (-20, 26), (20, -26), (-20, -26))]; rim &= (Y < 37) & (yy > 40)
    gh.feathers(p, (rim | room | (Y < 14)), *q(162, 60), 24, 34, ('3a2316', '4a2e1b', '5c3b22', '1c110c', '7d5830'))
    p.put(room, '241014'); bands(p, room, *q(160, 23), 1.5, ((330, '30141a'), (236, '431b1f'), (160, '5f2624'), (96, '85352a'), (52, 'b14c30')))
    r = np.random.default_rng(8)                         # the roots of her feathers hang through the roof, near ones dark
    for k in range(44): x = r.uniform(130, 186); L_ = r.uniform(1.2, 5.2); x0, y0 = q(x, np.interp(x, (128, 136, 158, 172, 186, 200), (28, 32.6, 35.2, 34.8, 35.8, 36)) + .5); c = ('5a2a22', '3a1a1a', '1c0c10')[k % 3]; t = curve([(x0, y0), (x0 + r.integers(-6, 7), y0 + L_ * 9), (x0 + r.integers(-12, 13), y0 + L_ * D)]).tolist(); p.line(t, c, 5 - k % 3); p.line([(a_ - 1, b_) for a_, b_ in t[:len(t) * 2 // 3]], '8a4a34' if k % 3 == 0 else '4a2220', 1)
    for x, h in ((133, 13), (143, 9), (177, 10), (188, 14)): x0, y0 = q(x, 14); t = curve([(x0, y0), (x0 - 10, y0 - h * 6), (x0 + 12, y0 - h * 11), (x0 + 4, y0 - h * D)]).tolist(); p.line(t, '1c0c10', 9); p.line([(a_ + 3, b_) for a_, b_ in t], '5a2a22', 1)
    [(p.put((Y <= f_) & (Y > f_ - .12) & (X > a_) & (X < b_), 'e08a4a'), p.put((Y <= f_ - .12) & (Y > f_ - .4) & (X > a_) & (X < b_), '7d4a2a')) for f_, a_, b_ in ((14, 134.6, 199), (8, 124, 134.8))]
    m = (Y < 24) & (Y > 21.4 + .8 * n) & (X > 127) & (X < 134.6 - 1.4 * (24 - Y) / 2.6); gh.feathers(p, m, *q(131, 40), 16, 22, ('3a2316', '4a2e1b', '5c3b22', '1c110c', '9a6c3a')); p.put(m & (Y > 23.88), 'e08a4a')
def flare(p): xx, yy = w.xx, w.yy; m = xx > 40 * noise(25, 2, 3) + (np.abs(yy - 150) / 150.) ** 2 * 60; m &= 40 - yy / D < np.minimum(TOP(104 + xx / D) - 6 + 1.2 * noise(25, 2, 5), 40); p.m[:] = False; gh.feathers(p, m, (162 - 104) * D, (40 - 60) * D, 24, 34, ('3a2316', '4a2e1b', '5c3b22', '1c110c', '7d5830'))
piece('flare', 24 * D, 300, flare); hang('flare', 104, 40, -6, (0, 0)); piece('cave', 1216, 640, cave); hang('cave', 124, 40, -5, (0, 0))
def down(p):                                             # the soft feathers that lie about in there, edges lit by the heart
    r = np.random.default_rng(4)
    for i in range(7): x = 12 + i * 11 + int(r.integers(-3, 4)); h = int(r.integers(12, 26)); s_ = (-1) ** i; t = curve([(x, 30), (x + s_ * 3, 30 - h * .6), (x + s_ * 9, 30 - h)]).tolist(); [p.line([(a_, b_), (a_ + s_ * 5 * np.sin(k / len(t) * 3.1), b_ + 4)], '4a2220') for k, (a_, b_) in enumerate(t)]; p.line(t, '8a4a34')
piece('down', 96, 32, down); [hang('down', x, 14, -3, (48, 31)) for x in (140., 151., 169.5, 180., 195.)]
def heart(k):                                            # five pictures between out and in
    def f(p):
        xx, yy = w.xx, w.yy; x, y, g = 48, 50, 1 + .055 * k; e = lambda a_, b_, ra, rb: np.hypot((xx - x - a_ * g) / (ra * g), (yy - y - b_ * g) / (rb * g)) < 1
        for a_, b_, c_ in ((-8, -30, 6), (6, -34, 7), (16, -26, 5)): p.line(curve([(x + a_ * .6, y - 10), (x + a_, y + b_ * .6), (x + a_ * 1.6, y - 49)]).tolist(), '7a2a2a', c_)
        m = e(-9, -6, 17, 18) | e(9, -5, 16, 17) | e(0, 8, 17, 19) | e(2, 20, 9, 12); p.put(m, ('a8402e', 'b84a30', 'c85a34', 'd86c3a', 'e87e42')[k]); p.put(m & (e(-9, -8, 11, 11) | e(0, 6, 9, 12)), ('d06a3c', 'e07c44', 'f0924e', 'ffaa5e', 'ffc474')[k]); p.put(m & e(-11, -12, 5, 4), 'ffe9b0'); p.put(m & ~e(-3, 0, 21, 25), '7a2a2a'); [p.line(curve([(x + a_, y - 12), (x + a_ * 1.5, y + 2), (x + a_ * .7, y + 17)]).tolist(), '7a2a2a') for a_ in (-6, 7)]
    return f
[piece(f'heart_{k}', 96, 96, heart(k)) for k in range(5)]; book['heart'] = dict(x=160., y=23.)
stand('cave roof', [(70, 24), (70, 16.3), (128, 16.3), (128, 27.4), (131, 30), (136, 32.4), (146, 34.2), (158, 35), (172, 34.6), (186, 35.6), (188, 37), (188, 39.8), (182, 39.8), (126, 38)], False, True); stand('cave floor', [(70, 8), (134.8, 8), (134.8, 14), (199, 14), (199, 4), (70, 4)], False, True); stand('cave ledge', [(128, 24), (134.4, 24)])
def perch(wall):                                         # one of her own feathers for a step: out of the wall, or held by two roots
    def f(p):
        xx, yy = w.xx, w.yy; W_ = w.W - 4; v = np.clip((W_ - xx) / W_, 0, 1); e = 11 * np.clip(np.sin((.25 + .75 * v) * np.pi), 0, 1) ** .6 if wall else 9 * np.sin(np.clip(xx / W_, 0, 1) * np.pi) ** .5; m = (yy >= 5) & (yy < 7 + e) & (xx > 1) & (xx < W_ + (4 if wall else 0)); k = (xx + yy * 1.4) % 10
        p.put(m, '7a4a2a'); p.put(m & (k < 5), '935c34'); p.put(m & (yy > 4 + e), '4a2a1c'); p.put(m & (yy < 7), 'ffc474'); p.put(m & (yy == 7), 'b9773e'); p.put(m & (k < 1.2) & (yy > 7), '5a3420')
    return f
piece('step_up', 58, 24, perch(False)); hang('step_up', 131.6, 11, -4, (29, 5)); stand('step up', [(129.9, 11), (133.3, 11)]); piece('perch_wall', 124, 24, perch(True)); piece('perch', 84, 24, perch(False)); [(hang('perch_wall', 191., y, -4, (0, 5)), stand(f'perch {y}', [(191., y), (198.2, y)])) for y in (24., 34.)]
def root(p): t = curve([(8, 0), (4, w.H * .3), (12, w.H * .7), (8, w.H - 1)]).tolist(); p.line(t, '3a1a1a', 5); p.line([(a_ - 1, b_) for a_, b_ in t], '8a4a34')
for y in (19., 29.): h = 36.4 - y; piece(f'root_{int(h)}', 17, int(h * D), root); [hang(f'root_{int(h)}', 186. + v, 36.4, -5, (8, 0)) for v in (-1.9, 1.9)]; hang('perch', 186., y, -4, (42, 5)); stand(f'perch {y}', [(183.5, y), (188.5, y)])
def fold(k):                                             # her feathers over the crease: shut, trembling, drawn back
    def f(p):
        for i in range(9): x = 6 + i * 14; back_ = k == 2; s_ = -1 if i < 4.5 else 1; tip = (x + (s_ * 10 if back_ else -s_ * 9), 10 + (30 if back_ else 13 + 3 * (i % 2)) + (3 if k == 1 else 0)); c = curve([(x - 9, 9), (x - 8 + (tip[0] - x) * .5, 18), tip]).tolist() + curve([tip, (x + 8 + (tip[0] - x) * .5, 18), (x + 9, 9)]).tolist(); (back_ and 2 < i < 6) or (p.poly(c, gh.GOLD[1 + i % 2]), p.line(c, '2f2015'), p.line([(x, 10), tip], gh.GOLD[4]))
        m = p.m & (w.yy < 12); m & (w.xx > -1); g = (w.yy >= 8) & (w.yy < 12) & ((w.xx < 34) | (w.xx > 92) if k == 2 else w.xx >= 0); p.put(g, gh.MOSS); p.put(g & (w.yy < 10), gh.MOSSRIM)
    return f
[piece(f'fold_{k}', 128, 48, fold(k)) for k in range(3)]; book['crease'] = dict(x=191., y=40., wide=6.)

# ==== THE TAIL ====   it does not breathe. Long feathers over a low place, and nobody dies who misses one
def tail(p):
    xx, yy = w.xx, w.yy; X = 186 + xx / D; Y = 44 - yy / D; c_ = X[0]; g = np.where(c_ < 212, 40., np.where(c_ < 283.5, 31., 42.)); g = np.where((c_ >= 212) & (c_ < 214), 40 - (c_ - 212) * 4.5, g); g = np.where((c_ >= 283.5) & (c_ < 286), 31 + (c_ - 283.5) * 4.4, g); m = Y <= g[None]
    gh.feathers(p, m, (250 - 186) * D, 60 * D, 26, 38); f_ = np.clip((g[None] - Y - 3) / 16., 0, 1); [p.shade(m & (f_ + .1 * (noise(31, 2, 7) - .5) > a_), (k_ * .98, k_ * .96, k_)) for a_, k_ in ((.3, .86), (.55, .82), (.8, .76))]
    top = (44 - g) * D; gh.moss(p, m, top[None], 19, -1, 13); r = np.random.default_rng(6)
    for x in range(8, w.W - 6, 4):
        if r.random() < .4: y = int(top[x]); p.line([(x, y + 1), (x + int(r.integers(-1, 2)), y - int(r.integers(2, 8)))], ('5f7f3a', '7fa048', 'c4dc6c')[int(r.integers(0, 3))])
piece('tail', 2016, 704, tail); hang('tail', 186, 44, -6, (0, 0))
def quill(drop):                                         # one feather of her tail. It stands in the ground and bows, and he runs over the bow
    def f(p):
        xx, yy = w.xx, w.yy; u = np.clip((xx - 44) / 240., 0, 1); mid = 40 + 4 * np.sin(u * np.pi); up = 19 * np.clip(np.sin(np.clip(u * 1.02 + .02, 0, 1) * np.pi), 0, 1) ** .55; m = (yy >= mid - 1) & (yy < mid + up) & (xx > 46) & (xx < 284); b_ = xx + (yy - mid) * 1.5; k = b_ % 12
        for x0 in (92, 151, 176, 238): m &= ~((np.abs(b_ - x0 - 14) < (yy - mid - 5) * .34) & (yy > mid + 5))
        p.put(m, gh.GOLD[1]); p.put(m & (k < 6), gh.GOLD[2]); p.put(m & (k < 1.2), gh.GOLD[3]); p.put(m & (yy > mid + up * .72), gh.GOLD[0]); p.put(edge(m, -1), gh.GOLD[3])
        t = curve([(16, w.H - 1), (18, w.H * .62), (26, 54), (52, 41)]).tolist(); p.line(t, '8a6a3a', 7); p.line(t, 'c79a4e', 4); p.line([(a_ - 1, b__) for a_, b__ in t], 'f0d078', 1); q_ = (yy >= mid - 1) & (yy < mid + 3) & (xx >= 48) & (xx < 285 - 0 * xx); p.put(q_, 'c79a4e'); p.put(q_ & (yy < mid + 1), 'ffe9a0')
        for v in (.35, .5, .64): x_, y_ = t[int(len(t) * v)]; [p.line([(x_, y_), (x_ + s_ * 13, y_ - 9 + 3 * s_)], gh.GOLD[2], 2) for s_ in (-1, 1)]
        [p.line([(16 + i * 3, w.H - 1), (16 + i * 5, w.H - 5 - abs(i * 3) % 5)], '7fa048') for i in (-3, -2, -1, 1, 2, 3)]
    return f
for i, (x, y) in enumerate(((216., 40.6), (238., 41.6), (263., 42.6))): piece(f'quill_{i}', 300, int((y - 31) * D) + 42, quill(y - 31)); hang(f'quill_{i}', x, y, -4, (44, 39)); stand(f'quill {x}', [(x + v * 15, y - .25 * np.sin(v * np.pi)) for v in np.linspace(0, 1, 9)])
stand('tail', [(194, 40), (212, 40), (214, 31), (283.5, 31), (286, 42), (312, 42), (312, 6), (198, 6), (198, 34), (194, 37)], False, True)

# ==== THE GALLERIES ====   back to the left along the ribs, over the fan
gallery(107., 66., 6); gallery(78., 72., 8); gallery(64., 74., 8); gallery(141., 60., 6); gallery(151.5, 59.5, 7, up=6)
def loose(k):                                            # a pane that lies in its frame: whole, cracked, gone
    def f(p):
        xx, yy = w.xx, w.yy; m = (xx >= 3) & (xx < 85) & (yy >= 3) & (yy < 10)
        if k < 2: p.put(m, '93aa66'); p.put(m & (yy < 5), 'eef4c0'); p.put(m & ((xx - yy * 2) % 27 < 6), 'b3c47e')
        if k == 1: [p.line(t, '39543a') for t in (((20, 3), (26, 6), (24, 10)), ((44, 3), (40, 6), (47, 10)), ((44, 4), (60, 7), (66, 10)), ((70, 3), (66, 7)))]
        for x in (0, 84): p.put((xx >= x) & (xx < x + 4) & (yy < 13), gh.IRON); p.put((xx == x) & (yy < 13), gh.IRONLIT)
        p.put((yy >= 10) & (yy < 12) & (xx < 88), gh.IRON) if k < 2 else p.put((yy >= 10) & (yy < 12) & ((xx < 9) | (xx > 78)) & (xx < 88), gh.IRON)
    return f
[piece(f'pane_{k}', 88, 14, loose(k)) for k in range(3)]; piece('shard', 7, 7, lambda p: (p.poly([(1, 5), (4, 0), (6, 5)], 'b3c47e'), p.line([(1, 5), (4, 0)], 'eef4c0'))); book['panes'] = [dict(x=97., y=69., wide=5.), dict(x=89., y=70., wide=5.)]
rods(69., 94.7, 99.3); rods(70., 86.7, 91.3)

# ==== UP AND OUT ====   between two iron pillars, and then on the glass, under the sky
def shaft(h):
    def f(p): xx, yy = w.xx, w.yy; m = xx < 32; p.put(m, gh.IRON); p.put(m & (xx < 4), gh.IRONLIT); p.put(m & (xx > 27), '0e1a14'); p.put(m & (xx >= 4) & (xx < 27) & ((xx + yy) % 40 < 3), '24402e'); p.put(m & (xx >= 4) & (xx < 27) & ((xx - yy) % 40 < 3), '24402e'); [(p.put(m & (yy >= y) & (yy < y + 6), '0e1a14'), p.put(m & (yy >= y) & (yy < y + 1), gh.IRONLIT)) for y in range(0, w.H, 80)]
    return f
# The right one comes down to the gallery: he walks into a wall, jumps, and knows.
piece('shaft', 32, 376, shaft(376)); piece('shaft_long', 32, 480, shaft(480)); hang('shaft', 147, 89, -3, (0, 0)); hang('shaft_long', 155, 89, -3, (0, 0)); stand('shaft left', [(147, 89), (149, 89), (149, 65.5), (147, 65.5)], False, True); stand('shaft right', [(155, 89), (157, 89), (157, 59), (155, 59)], False, True)
UP = 352                                                  # so much sky over the old edge: whoever comes down through the clouds sees no line
def outside(p):
    xx, yy = w.xx, w.yy - UP; W_, H_ = w.W, w.H - UP; d = np.hypot((xx - 1010) / 1.7, np.where(yy < 250, (yy - 250) * np.where(yy < 60, .62, 1) - np.where(yy < 60, 72, 0), yy - 250)) / 520 + .10 * (noise(130, 3, 4) - .5); [p.put(d < a_, c) for a_, c in ((9, '8fb08a'), (1.05, 'a9c290'), (.80, 'c4d295'), (.58, 'dcdc98'), (.38, 'eee3a2'), (.20, 'fbf1bd'))]; p.put(np.hypot(xx - 1010, yy - 236) < 34, 'fffbe0')
    for y, a_, c, sd in ((300, 34, 'c9cf8e', 3), (352, 30, 'b4c084', 5)): n = noise(70, 3, sd); p.put((yy > y - a_ * n[:1] * 2) & (yy < y + 60), c)
    for cx, rr, c, l in ((190, 170, '93a873', 'b4c084'), (560, 120, 'a4b57c', 'c4d295'), (1290, 210, '8a9f6e', 'b4c084')):    # the other houses of the garden, each with its own sleeper under it, or none
        e = np.hypot(xx - cx, (yy - H_) * .92); m = e < rr; p.put(m, c); p.put(m & (np.abs(((np.arctan2(xx - cx, H_ - yy) * 9) % 1) - .5) > .46), l); p.put(m & (np.abs((e % 44) - 22) > 20.6), l); p.put(edge(m, 1) | edge(m, 2), 'e8eab0'); p.line([(cx, UP + H_ - rr / .92), (cx, UP + H_ - rr / .92 - 26)], l, 3)
piece('outside', 1664, 416 + UP, outside); hang('outside', 96, 116 + UP / D, -45, (0, 0))
def ridge(p):                                            # iron with panes in it. Whoever looks down sees where he was
    xx, yy = w.xx, w.yy; m = (yy >= 6) & (yy < 30) & ~((xx > 53 * D) & (xx < 59 * D)); c = xx % 64; p.put(m, gh.IRON); g = m & (yy > 11) & (yy < 24) & (c > 5) & (c < 59); p.put(g, '7f9a5c'); p.put(g & ((xx + yy) % 41 < 9), 'b3c47e'); p.put(g & (yy < 13), 'c4dc6c'); p.put(m & (yy < 8), 'e6ecb0'); p.put(m & (yy >= 8) & (yy < 10), gh.IRONLIT); p.put(m & (yy >= 28), '0e1a14'); r = np.random.default_rng(3)
    for x in range(14, w.W - 10, 23): x += int(r.integers(-6, 7)); (850 < x < 942) or gh.ivy(p, x, 26, int(r.integers(12, 34)), x)
    for x in range(20, w.W - 10, 9):
        if r.random() < .5 and not 848 < x < 946: p.line([(x, 7), (x + int(r.integers(-2, 3)), 7 - int(r.integers(2, 6)))], '7fa048')
piece('ridge', 1504, 64, ridge); hang('ridge', 96, 90, -2, (0, 6)); stand('ridge left', [(96, 90), (149, 90), (149, 88.6), (96, 88.6)], False, True); stand('ridge right', [(155, 90), (190, 90), (190, 88.6), (155, 88.6)], False, True); [stand(f'outside {x}', [(x, 88), (x, 116)], False) for x in (96.4,)]

for x, y in ((138.5, 14.), (227., 31.), (268., 31.)): book['seeds'].append(dict(x=x, y=y, height=4.6, still=True))
book['throats'].append(dict(picture='Glass_Lake', at=[332., 46.], above=11.5, way=[1, 0], id='Right_5', to='MirrorLake', target='Lake_2', enter=[300., 43.1], reach=0.))
book['doors'] = []
# The merchant hangs his lantern where only those come by who can climb: at the end of the galleries, in the iron of the porch.
gallery(56.4, 74., 7)
def shopdoor(p):
    xx, yy = w.xx, w.yy; x, y = 44, 91; d = np.where(yy < y - 40, np.hypot(xx - x, yy - y + 40), np.abs(xx - x)); m = (d < 30) & (yy < y + 1); p.put(m, '14100c'); p.put(m & (d < 26), 'b98a45'); p.put(m & (d < 24), '3a2216'); c = np.hypot((xx - x) / 1.1, yy - y + 34) + 7 * (noise(12, 2, 5) - .5); [p.put(m & (d < 24) & (c < a), k) for a, k in ((44, '6d3a1c'), (33, 'a85f26'), (22, 'd98f3a'), (12, 'f4c768'))]
    for a, h, k in ((-15, 30, 'f6dc8c'), (-4, 44, 'ffe9b0'), (9, 36, 'f6dc8c'), (17, 26, 'e8a03c')): p.line([(x + a, y - 66 + abs(a) * .5), (x + a, y - h - 6)], '14100c'); q = np.hypot(xx - x - a, (yy - y + h) * .8) < 4.2; p.put(q, k); p.put(q & (yy > y - h + 1), 'c07a30'); p.put((np.abs(xx - x - a) < 4) & (np.abs(yy - y + h + 5) < 1.2), '14100c')
    p.poly([(x - 24, y), (x - 24, y - 15), (x + 24, y - 15), (x + 24, y)], '2a1812'); p.line([(x - 24, y - 15), (x + 24, y - 15)], 'b98a45', 2); [p.put((np.abs(xx - x - a) < 3) & (yy > y - 20 - b) & (yy < y - 15), k) for a, b, k in ((-14, 3, '7a4a34'), (-5, 0, '5f7f3a'), (8, 5, '6b5a86'))]
    p.put(edge(m, 1), 'f6dc8c'); p.put((yy >= y - 1) & (yy < y + 3) & (np.abs(xx - x) < 32), 'b98a45')
piece('shop_door', 88, 96, shopdoor); hang('shop_door', 55.5, 74., -2, (44, 92))
def lamp(p):                                             # the sign: a lantern as big as he is
    x = 28; p.line([(x, 0), (x, 40)], '14100c', 2); p.line([(x - 14, 40), (x, 30), (x + 14, 40)], '14100c', 3); m = p.poly([(x - 15, 42), (x + 15, 42), (x + 20, 62), (x + 13, 86), (x - 13, 86), (x - 20, 62)], 'd98f3a'); c = np.hypot(w.xx - x, w.yy - 65); [p.put(m & (c < a), k) for a, k in ((19, 'f0b24e'), (13, 'f8d680'), (7, 'fff4cc'))]; [p.line(t, '14100c', 2) for t in ([(x - 15, 42), (x - 20, 62), (x - 13, 86)], [(x + 15, 42), (x + 20, 62), (x + 13, 86)], [(x, 42), (x, 86)], [(x - 20, 62), (x + 20, 62)])]; p.put((np.abs(w.xx - x) < 17) & (np.abs(w.yy - 41) < 2.4), '14100c'); p.put((np.abs(w.xx - x) < 15) & (np.abs(w.yy - 87) < 2.4), '14100c'); [p.line([(x + a, 89), (x + a, 96 + b)], 'a8505a') for a, b in ((-8, 3), (0, 9), (8, 4))]
piece('shop_lamp', 56, 108, lamp); hang('shop_lamp', 59.6, 82.6, -2, (28, 0))
# The door with five eyes. Behind it the evening burns, and the iron of the roof goes over into bone.
def gate5(p):
    xx, yy = w.xx, w.yy; x, H_ = 44, w.H; d = np.where(yy < 46, np.hypot(xx - x, yy - 46), np.abs(xx - x)); m = d < 42; n = noise(9, 2, 4); p.put(m, '1a1620'); p.put(m & (d < 37), '3a3442'); p.put(m & (d < 37) & (n > .55), '433c4e'); p.put(m & (d < 37) & (n < .36), '2e2836'); p.put(m & (d >= 37) & (d < 39), '6d6478'); p.put(edge(m, 1), 'b0a8b8'); [p.put(m & (d < 37) & (np.abs((yy - 88 - k * 22) - .02 * (xx - x) ** 2) < 1), '1a1620') for k in range(0, 5)]; p.line([(x, 88), (x, H_)], '14101a', 3); p.line([(x - 2, 88), (x - 2, H_)], '6d6478')
    c = np.hypot(xx - x, yy - 62); p.put(np.abs(c - 26) < 7.4, '14101a'); p.put(np.abs(c - 26) < 6, '4e465a'); p.put(np.abs(c - 32.6) < .8, 'b0a8b8')
    for i in range(5): a = np.deg2rad(90 - i * 72); q = np.hypot((xx - x - 26 * np.cos(a)), (yy - 62 + 26 * np.sin(a)) * 1.25); p.put(q < 8.6, '14101a'); p.put(q < 7, '2a2432'); p.line([(x + 26 * np.cos(a) - 6, 62 - 26 * np.sin(a)), (x + 26 * np.cos(a) + 6, 62 - 26 * np.sin(a))], '6d6478')
    c = np.hypot(xx - x, yy - 62); p.put(c < 11, '14101a'); p.put(c < 8.4, 'c8c0b4'); p.put((c < 8.4) & (yy > 64), '8a8278'); [p.put(np.hypot(xx - x - a, yy - 61) < 2.1, '14101a') for a in (-3.4, 3.4)]
piece('seal_gate', 88, 168, gate5); piece('seal_eye', 17, 15, lambda p: (p.put(np.hypot(w.xx - 8, (w.yy - 7) * 1.25) < 7, 'e8702c'), p.put(np.hypot(w.xx - 8, (w.yy - 7) * 1.25) < 5, 'ffb84a'), p.put((np.abs(w.xx - 8) < 1.6) & (np.abs(w.yy - 7) < 4.6), '3a1010')))
def stair(p):
    for i in range(9):
        x, y = 128 - i * 15, 150 - i * 14; v = curve([(x - 13, y - 2), (x - 6, y - 6), (x + 6, y - 6), (x + 13, y - 2), (x + 10, y + 5), (x - 10, y + 5), (x - 13, y - 2)]).tolist(); c = p.poly(v, 'd8d0b0' if i < 6 else 'dcdcae'); p.put(c & (w.yy > y + 1), 'a8a080' if i < 6 else 'c4cc98'); p.put(edge(c, 1), 'f8f4dc'); p.line([(x - 2, y + 5), (x - 9, y + 15)], '8a8468' if i < 6 else 'b0ba8a', 3)
book['throats'].append(dict(picture='Glass_Bones', at=[216., 94.], above=11.5, way=[1, 0], id='Right_2', to='Bones', target='Ascent_1', enter=[186.8, 90.1], reach=0.)); stand('into the evening', [(189, 90), (252, 90)], False); stand('evening end', [(252, 88), (252, 112)], False)
book['ins'] = [dict(name='The lantern', id='shop0', to='Shop', target='shop1', verb='Enter', at=[55.5, 74.], remembers='', picture='')]; book['seal'] = dict(x=183.5, y=90., high=10.5, eyes=6.625, ring=1.625)
IN, OVER = [0, 5, 312, 88], [96, 82, 190, 116]           # what the picture may show from there: inside never the sky's edge, outside never the inside's
book['rooms'] = [dict(name='The Glass House', at=[0, 28, 124, 86], view=IN), dict(name='The chest', at=[124, 38, 200, 66], view=IN), dict(name='The galleries', at=[124, 66, 143, 86], view=IN), dict(name='The shaft', at=[143, 66, 161, 86], view=[96, 28, 190, 108]), dict(name='Under the ribs', at=[161, 66, 200, 86], view=IN),
    dict(name='Out of the wall', at=[70, .5, 124, 20], view=[70, .5, 200, 41]), dict(name='Under the wing', at=[124, 4, 200, 38], view=[116, .5, 200, 41]), dict(name='The tail', at=[200, 28, 368, 86], view=[0, 5, 366, 88]), dict(name='The top of the dome', at=[96, 86, 178, 116], view=OVER), dict(name='Where the evening burns', at=[178, 86, 250, 116], view=[96, 82.5, 242, 105.5])]; book['edge'] = [0, 5, 366, 116]; book['deep'] = [-20, -9, 330, 2.]
book['things'] = [dict(kind='rest', id='glass_chest', what='The Sleeper', x=115., y=46.9), dict(kind='prize', id='glass_wall', what='coreAbility|Assets/Data/Abilities/WallJump - Core.asset', x=62.5, y=74.), dict(kind='prize', id='glass_double', what='coreAbility|Assets/Data/Abilities/DoubleJump - Core.asset', x=131., y=24.)] + [dict(kind='money', id=f'glass_money_{i}', x=x, y=y) for i, (x, y) in enumerate(((86.5, 41.), (131.5, 57.4), (118.6, 62.), (79., 72.), (184.5, 29.), (171., 14.), (297., 42.), (251., 31.), (114., 90.)))]
# First one alone with room to run, then two that need each other. Nobody at the fan, nobody by her heart.
for i, (what, x, y) in enumerate((('Gardener', 178., 43.6), ('Glass Moth', 101., 73.), ('Glass Moth', 83., 77.), ('Glass Moth', 71., 80.), ('Spitter', 246., 31.), ('Glass Moth', 233., 47.), ('Gardener', 266., 31.), ('Gardener', 205., 40.), ('Spitter', 138., 90.), ('Gardener', 122., 90.), ('Spitter', 122., 62.), ('Spitter', 279., 31.), ('Glass Moth', 130., 65.), ('Gardener', 165., 14.), ('Glass Moth', 176., 21.5), ('Spitter', 194.5, 24.), ('Glass Moth', 256., 40.), ('Glass Moth', 130., 99.))):
    book['things'].append(dict(kind='foe', id=f'glass_foe_{i}', what='Enemies/Glass/' + what, x=x, y=y))
# Up into the tied-down sky: a chain of it is nailed into this roof, and warm air rises along it. Only wings can use that.
def gust(p, n, j): q = [(8 + 2.6 * np.sin(k * 4.4 + j), 3 + k * n) for k in np.linspace(0, 1, 30)]; p.line(q, 'c9d8a0'); p.line(q[4:23], 'f6f6d8', 2); p.line(q[6:17], 'ffffff')
for j, n in enumerate((34, 58, 84)): piece(f'wind_0_{j}', 18, n + 8, lambda p: gust(p, n, j))
book['streams'] = [dict(name='wind_0', x=166., y=90.4, to=[0., 71.], half=4.4, speed=17., turns=0., count=26, offset=0.)]
def nailed(p):                                            # the last links, and the iron they end in
    L = w.H - 46; k = 1.15; xx, yy = w.xx, w.yy; q = (yy + 4) % (12 * k); e = np.hypot((q - 4 * k) / (4.6 * k), (xx - 24) / (2.9 * k)); on = yy < L + 12; p.put(on & (np.abs(q - 10 * k) < 3 * k) & (np.abs(xx - 24) < 1.1 * k), '3c5044'); p.put(on & (e < 1.05) & (e > .45), '3c5044'); p.put(on & (e < 1.05) & (e > .55) & (xx < 23), 'c9d8b0')
    y = w.H; p.poly([(8, y), (13, y - 13), (35, y - 13), (40, y)], '182820'); p.poly([(10, y), (15, y - 11), (33, y - 11), (38, y)], '33503c'); p.line([(15, y - 11), (33, y - 11)], 'c9d8b0'); r = np.hypot(xx - 24, yy - y + 22); p.put((r < 11) & (r > 5), '182820'); p.put((r < 9.6) & (r > 6.4), '5a7a5a'); p.put((r < 9.6) & (r > 6.4) & (yy < y - 24), 'c9d8b0'); [p.put(np.hypot(xx - a, yy - y + 5) < 2, 'c9d8b0') for a in (15, 33)]
piece('sky_chain', 48, 30 * D, nailed); hang('sky_chain', 166. + 7.6 - 1.5, 120., -1, (0, 0))
[stand(f'cloud {x}', [(x, 158.), (x, 124.)], False) for x in (160.2, 171.8)]
book['throats'].append(dict(picture='Sky_Glass', at=[166., 138.], above=22., way=[0, 1], id='Right_4', to='Sky', target='Spires_3', enter=[176., 91.1], reach=26., dark=36.))
if __name__ == '__main__':
    json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Glass.json'), 'w'), indent=0)
    im = Image.new('RGBA', ((BOX[2] - BOX[0]) * D, (BOX[3] - BOX[1]) * D), (185, 204, 132, 255)); b1 = art['back_1']; im.alpha_composite(b1.resize((b1.width * 2, b1.height * 2), 0).crop((0, 0, *im.size)))
    def lay(q, x, y): q = q.crop((max(0, -int(x)), max(0, -int(y)), q.width, q.height)); im.alpha_composite(q, (max(0, int(x)), max(0, int(y))))
    for k in sorted(book['pieces'] + [dict(file='body', at=[L, 0], order=-6)], key=lambda k: k['order']): q = art[k['file']]; lay(q, k['at'][0] * D, (BOX[3] - k['at'][1]) * D - q.height)
    for s in book['seeds']: lay(art['seed'], s['x'] * D - 15, (BOX[3] - s['y']) * D - 30); lay(art['cap'], (s['x'] + 5) * D - 22, (BOX[3] - s['y'] - s['height']) * D)
    im.convert('RGB').save(os.path.join(ROOT, 'Temp', 'places', 'Glass.png')); print(len(art), 'pieces', len(book['pieces']), 'hung', len(book['solids']), 'solid', im.size)
