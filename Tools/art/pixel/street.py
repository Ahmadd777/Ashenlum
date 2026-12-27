# THE DROWNED STREET, built from its picture (WORLDS.md). The water stands up to the roofs (HIGH). A bell is struck and it sinks to LOW: the street comes up.
# High water: roofs, boats, the way to the glass house. Low water: the street itself, the ways to the engine and to the lake.
#   py -3 street.py  -> Assets/Sprites/Pixel/Places/Street, place_Street.json, Temp/places/Street.png (high) and Street_low.png
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import worlds as w
from worlds import Pic, noise, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Street'); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(ROOT, 'Temp', 'places'), exist_ok=True)
D = 16; BOX = (0, 0, 300, 78); art = {}; HIGH, LOW, FLOOR = 24., 5.4, 7.
book = dict(box=BOX, start=[18., 34.], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[], seeds=[], throats=[], ins=[], bells=[], boats=[], glows=[], perches=[])
def keep(name, a): a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def save(name, p, clear=True): keep(name, np.dstack([p.a, np.where(p.m, 255, 0).astype('u1') if clear else np.full(p.m.shape, 255, 'u1')]))
def piece(name, W, H, fn): w.size(int(W), int(H)); p = Pic(); fn(p); save(name, p)
def hang(name, x, y, order, anchor, follow=0.): h = art[name].height; book['pieces'].append(dict(file=name, at=[x - anchor[0] / D, y - (h - anchor[1]) / D], order=order, follow=follow))
def stand(name, pts, through=True, closed=False): book['solids'].append(dict(name=name, line=[round(float(v), 4) for q in pts for v in q], through=through, closed=closed))
def back(name, W, H, follow, fn, clear=True): w.size(W, H); p = Pic(); fn(p); save(name, p, clear); book['back'].append(dict(name=name, set='', follow=follow, w=W, h=H))

# ==== NIGHT ====
def night(p):
    xx, yy = w.xx, w.yy; n = noise(110, 3, 2); g = yy / 400. + (n - .5) * .26; [p.put(g > a, c) for a, c in ((-9, '101e2c'), (.26, '15283a'), (.46, '1c3547'), (.64, '264857'), (.80, '356064'), (.93, '4a7a74'))]
    m = np.hypot(xx - 470, yy - 122); [p.put(m < a, c) for a, c in ((62, '1c3547'), (46, '264857'), (34, '7f9f86'), (31, 'c2d2a6'))]; p.put((m < 31) & (noise(10, 2, 4) > .62), 'a3b792'); p.put((m < 31) & (np.hypot(xx - 482, yy - 110) < 7), 'a3b792')
    for y, a, b, h, c in ((136, 400, 560, 6, '264857'), (108, 440, 540, 3, '264857'), (170, 60, 330, 7, '1c3547'), (80, 120, 260, 4, '15283a'), (214, 300, 620, 6, '264857')): p.put((np.abs(yy - y - 5 * np.sin(xx / 37. + y)) < h * np.clip(1 - np.abs(xx - (a + b) / 2) / ((b - a) / 2), 0, 1) ** .5), c)
back('back_0', 640, 480, 1., night, False)
def town(p, base, cols, n_, seed, lo, hi, lit, haze):                                                             # crooked houses, one behind the other, and spires
    r = np.random.default_rng(seed); xx, yy = w.xx, w.yy; wall, dark, rim, glow = cols
    for i in range(n_):
        x = (i + .5) * w.W / n_ + r.integers(-8, 9); wd = r.integers(lo, hi); h = wd * r.uniform(1., 2.); top = base - h - r.integers(0, 50); ln = r.integers(-9, 10); rh = wd * r.uniform(.45, .8); spire = r.random() < .16
        if spire: wd *= .5; rh *= 3.2
        for ox in (-w.W, 0, w.W):
            X = x + ox
            if X + wd < -20 or X - wd > w.W + 20: continue
            p.poly([(X - wd / 2 + ln, top), (X + wd / 2 + ln, top), (X + wd / 2, w.H), (X - wd / 2, w.H)], wall); rf = p.poly([(X + ln * 1.5, top - rh), (X + wd / 2 + 5 + ln, top + 3), (X - wd / 2 - 5 + ln, top + 3)], dark); p.line([(X + ln * 1.5, top - rh), (X - wd / 2 - 5 + ln, top + 3)], rim)
            for k in range(3):
                u, v = X + (k - 1) * wd * .27 + ln * .7, top + 14 + 22 * ((k * 7 + i) % 3); on = ((i * 5 + k * 3) % 11) < lit; p.put((np.abs(xx - u) < 2.5) & (np.abs(yy - v) < 4), glow if on else dark)
    m = p.m.copy(); [p.put(m & (yy > base + a + 22 * (noise(40, 2, seed + 3) - .5)), c) for a, c in haze]
back('back_1', 1280, 560, .8, lambda p: town(p, 420, ('2a4c5a', '234253', '3f6a70', 'c9a05a'), 22, 3, 40, 74, 1, ((-30, '2f5560'), (20, '38626a'))))
back('back_2', 1792, 640, .58, lambda p: town(p, 470, ('1c3441', '172c39', '40666c', 'e0a04a'), 20, 9, 66, 112, 2, ((-10, '1f3a46'), (50, '24434d'))))
book['drift'] = [dict(colour='9fc8b0', count=22, x=-.35, y=.05, size=1), dict(colour='4a7a74', count=16, x=-.7, y=-.1, size=2)]

# ==== HOUSES ====   what he walks on is slate with a pale rim; under the old water line everything is green and rotten
KIT = dict(plum=(('3b3446', '2a2433', '4d4459'), '1a1520', 'b9a7bd', '6a5b74'), slate=(('31424d', '233039', '43586a'), '141d24', 'a9c6c8', '58757e'), rust=(('4a3431', '352423', '614540'), '1c1212', 'd3a184', '805547'), moss=(('35473c', '26342c', '4a6150'), '14201a', 'b3cf9c', '5f7d58'))
WALL, WET = ('4b4a48', '3a393a', '5c5a54'), ('24403a', '1b322f', '31544a')
def window(p, x, y, W, H, lit, broken=False):
    xx, yy = w.xx, w.yy; m = (xx >= x - W / 2) & (xx < x + W / 2) & (yy >= y) & (yy < y + H); f = (xx >= x - W / 2 - 3) & (xx < x + W / 2 + 3) & (yy >= y - 3) & (yy < y + H + 3); p.put(f, '171517'); p.put(f & (yy == y - 3), '6b6253'); p.put((xx >= x - W / 2 - 5) & (xx < x + W / 2 + 5) & (yy >= y + H + 2) & (yy < y + H + 5), '2a2526')
    if lit: p.put(m, 'e39a3c'); p.put(m & (yy < y + H * .45), 'f6c86a'); p.put(m & (np.hypot(xx - x, yy - y - H * .7) < W * .28), 'c06a28')
    else: p.put(m, '0c1318'); p.put(m & ((xx - yy * .8 + x) % 26 < 5), '1b2c34')
    p.put(m & ((np.abs(xx - x) < 1) | (np.abs(yy - y - H * .45) < 1)), '171517')
    if broken: p.poly([(x - W / 2 - 4, y + 4), (x + W / 2 + 3, y + H - 8), (x + W / 2 + 4, y + H - 3), (x - W / 2 - 3, y + 9)], '3a332c'); p.line([(x - W / 2 - 4, y + 4), (x + W / 2 + 3, y + H - 8)], '6b6253')
def bend(name, x, eave, over, tip):                      # nothing here stands straight: the house leans (over, units at the eave) and its beams run downhill (tip, units up at the right edge)
    q = np.array(art[name]); H, W = q.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; up = np.clip((H - yy) / D / (eave - FLOOR), 0, 1.6); sx = xx - over * D * up; sy = yy + tip * D * np.clip(up, 0, 1) * (sx - W / 2) / (W / 2)
    sx, sy = np.round(sx).astype(int), np.round(sy).astype(int); ok = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H); o = np.zeros_like(q); o[ok] = q[sy[ok], sx[ok]]; keep(name, o); half = W / 2 / D
    def at(u, y): k = min(1.6, (y - FLOOR) / (eave - FLOOR)); return (u + over * k, y + tip * min(k, 1.) * (u - x) / half)
    return at
def house(name, x, half, eave, ridge, kind, seed, lit=(), lean=0., door=None, inside=False, chimney=(), over=0., tip=0.):
    tile, line, rim, rim2 = KIT[kind]; ov = 1.1; W = int((half + ov + abs(over) * 1.6) * 2 * D) + 8; top = ridge + 5.5; H = int((top - FLOOR) * D); cx = W / 2; Y = lambda y: (top - y) * D; X = lambda u: cx + (u - x) * D; r = np.random.default_rng(seed)
    def draw(p):
        xx, yy = w.xx, w.yy; e = Y(eave); L, R = X(x - half), X(x + half); wall = (xx >= L) & (xx < R) & (yy >= e - 6)
        n = noise(17, 2, seed); p.put(wall, WALL[0]); p.put(wall & (n > .60), WALL[2]); p.put(wall & (n < .38), WALL[1]); wl = Y(HIGH) + 5 * (noise(21, 2, seed + 1) - .5) + 3; wet = wall & (yy > wl); p.put(wet, WET[0]); p.put(wet & (n > .58), WET[2]); p.put(wet & (n < .40), WET[1]); p.put(wet & (yy < wl + 3), '6f9a72'); [p.put(wet & (np.abs(xx - a) < 1.2) & (yy < wl + b), '6f9a72') for a, b in zip(r.integers(int(L), int(R), 9), r.integers(8, 34, 9))]
        beams = np.zeros_like(wall); fl = [eave - .2] + [f for f in (22., 17.4, 12.6) if f < eave - 2.5]
        for f in fl: beams |= np.abs(yy - Y(f)) < 4
        cols = np.linspace(L + 4, R - 5, max(3, int(half / 2.4)))
        for c in cols: beams |= np.abs(xx - c) < 3.5
        for a, b, f0, f1 in zip(cols[:-1], cols[1:], np.tile((1, 0), 9), r.random(18)):
            if f1 < .45: y0, y1 = Y(fl[0]), Y(fl[min(1, len(fl) - 1)]); beams |= p.mask(lambda d: d.line([(a, y1 if f0 else y0), (b, y0 if f0 else y1)], fill=1, width=5))
        beams &= wall; p.put(beams, '2b2524'); p.put(beams & (yy > wl), '1b2623'); p.put(beams & edge(beams, 1), '5d5145'); p.put(beams & edge(beams, 1) & (yy > wl), '3d5c4c')
        k = 0
        for i, f in enumerate(fl):
            for a, b in zip(cols[:-1], cols[1:]):
                c = (a + b) / 2; y = Y(f) + 20; k += 1
                if door is not None and f < 13 and abs(c - X(door)) < 40: continue
                if y + 34 > Y(FLOOR) - 4 or r.random() < .14: continue
                window(p, c, y if i else Y(f) + 12, 22, 30 if i else 24, (i, k) in lit or (i == 0 and k in lit), broken=i > 0 and r.random() < .4)
        if door is not None: c = X(door); m = (np.abs(xx - c) < 26) & (yy > Y(FLOOR + 5.2)); p.put((np.abs(xx - c) < 31) & (yy > Y(FLOOR + 5.6)), '2b2524'); p.put(m, '0b1412'); p.put(m & (xx < c - 14) & (yy > Y(FLOOR + 4.8)), '2f3a30'); p.put((np.abs(xx - c) < 31) & (np.abs(yy - Y(FLOOR + 5.6)) < 1.5), '7a8f6c')
        if inside: rooms(p, X, Y, L, R)
        for a, h, t in chimney:                                                                                  # they lean the other way
            m = p.poly([(X(a) - 13 + t, Y(h)), (X(a) + 13 + t, Y(h)), (X(a) + 13, Y(eave)), (X(a) - 13, Y(eave))], '4a4648'); q = (yy - Y(h)) // 7; p.put(m & ((yy - Y(h)) % 7 < 1), '2a2729'); p.put(m & ((xx + 6 * (q % 2)) % 13 < 1), '2a2729'); p.put(m & (xx > X(a) + 4 + t * .5), '353234'); p.put(m & edge(m, 0, 1), '8f8a80'); p.poly([(X(a) - 18 + t, Y(h) - 7), (X(a) + 18 + t, Y(h) - 7), (X(a) + 18 + t, Y(h) + 2), (X(a) - 18 + t, Y(h) + 2)], '5c575a'); p.line([(X(a) - 18 + t, Y(h) - 7), (X(a) + 18 + t, Y(h) - 7)], 'c9c2b2', 2)
        rx = X(x + lean); el, er = X(x - half - ov), X(x + half + ov); ry = Y(ridge)
        rf = p.poly([(rx - 3, ry), (rx + 3, ry), (er, e), (er - 3, e + 7), (el + 3, e + 7), (el, e)], tile[0]); q = np.floor((yy - ry) / 8.); s = (yy - ry) % 8; i_ = ((xx + 6 * (q % 2)) // 12).astype(int); t = np.random.default_rng(seed + 2).random((120, 120))[np.clip(q, 0, 119).astype(int), np.clip(i_, 0, 119)]
        p.put(rf & (t > .74), tile[2]); p.put(rf & (t < .20), tile[1]); p.put(rf & (s >= 7), line); p.put(rf & ((xx + 6 * (q % 2)) % 12 == 0), line); p.put(rf & (s == 0) & (t > .35), rim2); p.put(rf & (t < .035) & (yy > ry + 24), '0b0f14'); p.put(rf & (yy > e + 2), line)
        u = edge(rf, 1) & (yy < e + 1); p.put(u | (np.roll(u, 1, 0) & rf), rim); p.put(np.roll(u, 2, 0) & rf, rim2)
        g = rf & (noise(26, 2, seed + 5) > .70) & (xx > cx); p.put(g & (s < 5), '4f6b48')
    piece(name, W, H, draw); at = bend(name, x, eave, over, tip); hang(name, x, FLOOR, -4, (cx, H)); a, b = x - half - ov, x + half + ov; stand('roof ' + name, [at(a, eave), at(x + lean, ridge), at(b, eave)])
    [(stand(f'chimney {name} {a_}', [at(a_ - 1.1 + t / D, h + .4), at(a_ + 1.1 + t / D, h + .4)]), book['perches'].append(dict(zip('xy', at(a_ + t / D, h + .45))))) for a_, h, t in chimney]
def rooms(p, X, Y, L, R):                                                                                      # the front has fallen out: he sees into it, floor over floor
    xx, yy = w.xx, w.yy; n = noise(23, 2, 77); m = (xx > L + 12 + 9 * n) & (xx < R - 12 - 9 * n) & (yy > Y(25.2) + 12 * n) & (yy < Y(FLOOR)); p.put(m, '14211f'); p.put(m & ((xx + 3 * (yy // 40)) % 26 < 2), '1c2f2b'); g = np.hypot((xx - X(150)) / 1.2, yy - Y(21.4)); [p.put(m & (g < a), c) for a, c in ((110, '1d3631'), (74, '2a4c40'), (40, '3f6d52'))]; p.put(m & (edge(m, 1) | edge(m, 0, 1)), '0b1412')
    for f, a, b in ((13., 133., 149.5), (19., 138.5, 155.)): q = m & (yy >= Y(f)) & (yy < Y(f) + 9) & (xx > X(a)) & (xx < X(b)); p.put(q, '3a3128'); p.put(q & (yy < Y(f) + 2), 'c2b083'); p.put(q & ((xx % 34) < 1), '1b1613'); [p.line([(c, Y(f) + 9), (c, Y(f) + 26)], '2b2524', 4) for c in range(int(X(a)) + 14, int(X(b)), 82)]
    bed = lambda x, y: (p.poly([(X(x) - 34, Y(y) - 14), (X(x) + 34, Y(y) - 11), (X(x) + 34, Y(y)), (X(x) - 34, Y(y))], '3b4f4a'), p.poly([(X(x) - 34, Y(y) - 26), (X(x) - 29, Y(y) - 26), (X(x) - 29, Y(y)), (X(x) - 34, Y(y))], '2b2524'), p.poly([(X(x) - 28, Y(y) - 19), (X(x) - 12, Y(y) - 18), (X(x) - 12, Y(y) - 12), (X(x) - 28, Y(y) - 13)], '8fa898'))
    bed(143, 13); p.poly([(X(146), Y(19) - 22), (X(149.4), Y(19) - 22), (X(149.4), Y(19) - 18), (X(146), Y(19) - 18)], '4a3d30'); [p.line([(X(c), Y(19) - 18), (X(c), Y(19))], '2b2524', 3) for c in (146.3, 149.1)]; p.put(np.hypot(xx - X(147.4), yy - Y(19) + 27) < 4, '9fd2a0'); p.put(np.hypot(xx - X(147.4), yy - Y(19) + 27) < 2, 'eaffd0')
    [p.poly([(X(a), Y(7) - h), (X(a) + wd, Y(7) - h - 2), (X(a) + wd, Y(7)), (X(a), Y(7))], c) for a, wd, h, c in ((135.6, 26, 22, '37403a'), (151, 34, 16, '2f3a34'), (152.4, 20, 34, '37403a'))]
house('house_1', 18, 11, 27, 33.5, 'plum', 11, (2, 3), .8, chimney=((23.4, 36.2, -5),), over=1.1, tip=-.7); house('house_2', 56, 12, 27.5, 34., 'slate', 12, (4,), -1., door=60.5, chimney=((49.6, 36.6, 6),), over=-1., tip=.7); house('house_3', 90, 10, 26.5, 32., 'rust', 13, (1,), .6, door=86, over=1.3, tip=-.9)
house('house_4', 144, 13, 28, 35, 'moss', 14, (), -1.2, inside=True, chimney=((151.6, 37.2, -4),)); house('house_5', 178, 8, 27, 31.2, 'plum', 15, (1,), 0., door=176, over=-1.2, tip=.8); house('house_6', 220, 8, 27, 31.2, 'slate', 16, (2,), 0., door=222, over=1.2, tip=-.8)
stand('house_4 floor 1', [(133.4, 13), (149.3, 13)]); stand('house_4 floor 2', [(138.7, 19), (154.8, 19)])

# ==== THE TOWER ====   tipped over, its front fallen in: landings left and right, the great bell on top
TX, TILT = lambda u, y: 108 + u * 16 + (y - FLOOR) * .11, .11
def tower(p):
    xx, yy = w.xx, w.yy; top = 77.; Y = lambda y: (top - y) * D; X = lambda x: (x - 104) * D; q = lambda u, y: (X(TX(u, y)), Y(y)); y_ = top - yy / D; u = ((xx / D + 104) - 108 - (y_ - FLOOR) * TILT) / 16
    body = (u >= 0) & (u < 1) & (y_ < 57); n = noise(19, 2, 5); row = np.floor(yy / 11.); st = ((xx + 13 * (row % 2) + yy * TILT) // 26).astype(int); t = np.random.default_rng(3).random((140, 60))[np.clip(row, 0, 139).astype(int), np.clip(st, 0, 59)]
    p.put(body, '35454c'); p.put(body & (t > .7), '43565c'); p.put(body & (t < .25), '29373d'); p.put(body & (u > .8), '26333a'); wl = HIGH + .5 * (n - .5); wet = body & (y_ < wl); p.put(wet, '27443c'); p.put(wet & (t > .7), '345a4b'); p.put(wet & (t < .25), '1c332e'); p.put(wet & (y_ > wl - .2), '7aa57b'); p.put(body & ((yy % 11 < 1) | ((xx + 13 * (row % 2) + yy * TILT) % 26 < 1)), '18242a'); p.put(body & (np.abs(u - .006) < .008), '9dbcb8')
    hole = (u > .13 + .05 * noise(15, 2, 8)) & (u < .87 - .05 * noise(15, 2, 9)) & (y_ < 55.5) & (y_ > FLOOR); p.put(hole, '101c22'); p.put(hole & ((yy + 5 * np.sin(xx / 23.)) % 22 < 1), '182a31'); g = np.hypot((xx - X(TX(.5, 58))) / 1.5, yy - Y(58)); [p.put(hole & (g < a), c) for a, c in ((330, '14252c'), (230, '1b333a'), (140, '28484c'))]; p.put(edge(~hole & body, -1) & (y_ < 55), '0a1216'); p.put(hole & edge(hole, 0, 1), '0a1216')
    p.line([q(.5, 55), q(.5, 12)], '4a3d30', 3); [p.line([q(.5, y), q(.5, y - .5)], '8d7350', 3) for y in np.arange(13, 55, 2.2)]                     # the rope of the bell
    for i, (y, s) in enumerate(LAND):
        a, b = (.10, .46) if s < 0 else (.54, .90); m = p.poly([q(a, y), q(b, y), q(b, y - .55), q(a, y - .55)], '4a3d30'); p.line([q(a, y), q(b, y)], 'd0bc8c', 2); [p.line([q(c, y - .1), q(c, y - .5)], '1f1813') for c in np.linspace(a, b, 6)[1:-1]]; c = a if s < 0 else b; p.line([q(c, y - 2.2), q((a + b) / 2, y - .5)], '2b2524', 4)
    m = p.poly([q(-.09, 57), q(1.09, 57), q(1.09, 55.7), q(-.09, 55.7)], '4b6067'); p.line([q(-.09, 57), q(1.09, 57)], 'c3dcd4', 2); p.put(m & (yy > Y(56.)), '2b3b42'); p.poly([q(.40, 57.1), q(.60, 57.1), q(.60, 55.6), q(.40, 55.6)], '14212a')
    for a in (.03, .90): m = p.poly([q(a, 57), q(a + .08, 57), q(a + .08, 65.5), q(a, 65.5)], '3b4d54'); p.put(m & edge(m, 0, 1), '9dbcb8')
    m = p.poly([q(-.02, 65.2), q(1.02, 65.2), q(1.02, 66.4), q(-.02, 66.4)], '2f3f46'); p.line([q(-.02, 66.4), q(1.02, 66.4)], '7fa09c', 2); s = p.poly([q(-.10, 66.4), q(1.10, 66.4), q(.56, 77), q(.46, 77)], '2b3442'); k = np.floor(yy / 8.); p.put(s & (yy % 8 >= 7), '161c26'); p.put(s & ((xx + 6 * (k % 2)) % 12 == 0), '161c26'); p.line([q(-.10, 66.4), q(.46, 77)], 'a3b4c4', 2)
    d = q(.5, 0)[0]; m = (np.abs(xx - X(TX(.0, 10)) - 6) < 26) & (y_ < FLOOR + 5.4) & (y_ > FLOOR); p.put(m, '0a1412')
LAND = [(12., 1), (17., -1), (22., 1), (27., -1), (32., 1), (37., -1), (42., 1), (47., -1), (52., 1)]
piece('tower', 26 * D, 70 * D, tower); hang('tower', 104, FLOOR, -5, (0, 70 * D))
for y, s in LAND: a, b = (.10, .46) if s < 0 else (.54, .90); stand(f'landing {y}', [(TX(a, y), y), (TX(b, y), y)])
stand('belfry', [(TX(-.09, 57), 57), (TX(1.09, 57), 57)]); stand('tower ledge', [(105.4, 26.6), (109.6, 26.6)])
piece('ledge', 72, 20, lambda p: (p.poly([(0, 0), (71, 0), (68, 8), (3, 8)], '4a3d30'), p.line([(0, 0), (71, 0)], 'd0bc8c', 2), p.line([(8, 19), (26, 8)], '2b2524', 4), p.line([(62, 19), (46, 8)], '2b2524', 4))); hang('ledge', 105.3, 26.6, -3, (0, 0))

# ==== BELLS, BOATS, LAMPS ====
def bell(s, big):                                                                                             # s: 0 hangs, -1 and 1 swings
    def f(p):
        k = 2.1 if big else 1.; W, H = w.W, w.H; cx = W / 2; an = s * .42; c, si = np.cos(an), np.sin(an); q = lambda a, b: (cx + (a * c - b * si) * k, 3 + (a * si + b * c) * k); prof = [(-5, 6), (-7, 12), (-9, 22), (-14, 30), (14, 30), (9, 22), (7, 12), (5, 6)]; m = p.poly([q(*v) for v in prof], '9a6f2c'); p.poly([q(-5, 6), q(-7, 12), q(-9, 22), q(-14, 30), q(-7, 30), q(-4, 20), q(-2, 6)], 'd8a64a'); p.poly([q(6, 8), q(9, 22), q(14, 30), q(8, 30), q(4, 20)], '5d3f1c'); p.line([q(-5, 9), q(-8, 24)], 'fbe6a0', 2 if big else 1); p.line([q(-13, 27), q(13, 27)], '5d3f1c', 2 if big else 1); p.line([q(-6, 13), q(6, 13)], '5d3f1c')
        p.poly([q(-3, 0), q(3, 0), q(3, 6), q(-3, 6)], '2b2524'); a = np.hypot(w.xx - q(s * -5, 33)[0], w.yy - q(s * -5, 33)[1]) < 3.2 * k; p.put(a, '2b2524'); p.put(edge(m, 1), 'fbe6a0')
    return f
for n_, s in (('0', 0), ('1', -1), ('2', 1)): piece('bell_' + n_, 44, 42, bell(s, False)); piece('great_' + n_, 92, 84, bell(s, True))
def pole(p): p.line([(6, 0), (6, 600)], '2b2524', 5); p.line([(4, 0), (4, 600)], '6b6253'); [p.put((np.abs(w.yy - y) < 2) & (w.xx < 11), '1b1613') for y in range(60, w.H, 70)]; p.line([(6, 8), (46, 8)], '2b2524', 4); p.line([(6, 7), (46, 7)], '6b6253'); p.line([(8, 30), (30, 10)], '2b2524', 3); p.put((w.yy > 70) & p.m & (w.xx > 4), '2a4438')
PH = 20.6                                               # so high that he reaches the bell from the water
piece('pole', 50, PH * D, pole)
def toll(x, y, great=False): book['bells'].append(dict(x=x, y=y, great=great))                                    # y: where it hangs from
for x in (33.4, 128.4, 246.): hang('pole', x - 2.6, FLOOR, -3, (6, int(PH * D))); toll(x, FLOOR + PH - .55)
toll(TX(.5, 64.2), 64.2, True); piece('pull', 7, 40, lambda p: (p.line([(3, 0), (3, 34)], '6d5434', 3), p.line([(2, 0), (2, 34)], 'b08d58', 1), p.poly([(1, 31), (6, 31), (6, 39), (1, 39)], 'b08d58'))); hang('pull', TX(.5, 64.2), 59.6, 0, (3, 0))
def boat(p):
    xx, yy = w.xx, w.yy; m = p.poly(curve([(2, 6), (10, 20), (28, 27), (62, 27), (80, 20), (90, 3), (84, 8), (8, 9), (2, 6)]).tolist(), '4a3a2e'); p.put(m & (yy > 14) & (yy < 16), '2c211b'); p.put(m & (yy > 20) & (yy < 22), '2c211b'); p.put(m & (yy > 22), '2f4a3c'); p.put((np.abs(xx - 45) < 38) & (yy >= 8) & (yy < 11), '6b5641'); p.put((np.abs(xx - 45) < 39) & (yy == 8), 'e0c690'); p.put(edge(m, 1) & ((xx < 8) | (xx > 82)), 'e0c690')
piece('boat', 92, 30, boat)
def sails(p): m = p.poly(curve([(24, 14), (40, 30), (42, 62), (30, 92), (24, 96)]).tolist() + [(24, 14)], '6f7f78'); p.put(m & (noise(9, 2, 3) > .6), '5a6963'); p.put(m & (np.hypot(w.xx - 32, w.yy - 58) < 7), '0e1a20'); p.line([(22, 0), (22, 130)], '2b2524', 4); p.line([(20, 0), (20, 130)], '7d6a52'); p.line([(22, 96), (44, 92)], '2b2524', 3); p.line([(22, 4), (4, 128)], '1b1613')
piece('mast', 50, 131, sails)
for i, (x, m) in enumerate(((74.4, 0), (163.2, 1), (235.6, 1), (244.6, 0), (254.6, 1))): book['boats'].append(dict(x=x, half=2.4, lies=8.6, mast=bool(m)))
def lamppost(p):
    xx, yy = w.xx, w.yy; p.line([(16, 26), (16, 208)], '0f1a1a', 5); p.line([(14, 30), (14, 208)], '3d5c4c'); [p.put((np.abs(xx - 16) < b) & (np.abs(yy - y) < 2.5), '0f1a1a') for y, b in ((44, 5), (120, 5), (180, 7), (205, 9))]; p.line([(5, 40), (27, 40)], '0f1a1a', 3); m = p.poly([(7, 8), (25, 8), (22, 26), (10, 26)], 'cfe89a'); p.put(m & (np.hypot(xx - 16, yy - 18) < 6), 'fbffe0'); [p.line(q, '0f1a1a', 2) for q in ([(7, 8), (10, 26)], [(25, 8), (22, 26)], [(16, 8), (16, 26)])]; p.poly([(4, 8), (28, 8), (16, 0)], '0f1a1a'); p.line([(8, 27), (24, 27)], '0f1a1a', 3)
piece('lamppost', 32, 208, lamppost)
_q = np.array(art['lamppost']); _b = (_q[..., :3].astype(int).sum(2) > 420) & (_q[..., 3] > 0) & (np.arange(208)[:, None] < 40); _q[_b] = (22, 34, 38, 255); keep('lamppost_out', _q)   # she has its lamp
W_ = 208; w.size(W_, W_); d = np.hypot(w.xx - W_ / 2 + .5, w.yy - W_ / 2 + .5) / (W_ / 2) + .07 * (noise(17, 2, 6) - .5); a = np.zeros((W_, W_, 4), 'u1')
for lim, al, c in ((1., 22, (120, 220, 150)), (.76, 34, (140, 230, 150)), (.54, 48, (170, 240, 160)), (.32, 64, (210, 250, 180))): a[d < lim] = (*c, al)
keep('lamp_glow', a)
for x in (12., 38., 53., 72.5, 97., 103.5, 129.5, 160., 171., 192., 207., 231., 249.6, 262.): hang('lamppost', x, FLOOR, -2, (16, 208)) if x not in (192., 207.) else 0; book['glows'].append(dict(x=x, y=FLOOR + 208 / D - 17 / D))

# ==== THE GROUND, THE WALLS AT BOTH ENDS ====
def ground(a):
    def f(p):
        xx, yy = w.xx, w.yy; X = xx + a * D; t0 = 24; n = noise(31, 2, 4 + a); m = yy >= t0; p.put(m, '1b2b2a'); row = np.floor((yy - t0) / 9.); st = ((X + 9 * (row % 2)) // 18).astype(int); t = np.random.default_rng(8).random((40, 400))[np.clip(row, 0, 39).astype(int), st % 400]; c = m & (yy < t0 + 40); p.put(c, '34463f'); p.put(c & (t > .7), '455b4e'); p.put(c & (t < .25), '28382f'); p.put(c & (((yy - t0) % 9 == 8) | ((X + 9 * (row % 2)) % 18 == 0)), '141f1e'); p.put(m & (yy >= t0 + 27 + 14 * n) , '15211f'); p.put(m & (yy >= t0 + 52 + 14 * n), '0d1615'); p.put((yy == t0) | (yy == t0 + 1), 'a8c79a'); p.put(yy == t0 + 2, '5f7d63')
        r = np.random.default_rng(20 + a)
        for x in range(20, w.W, 57):                                                                             # weed, bones of fish, bottles, a shoe: what a street keeps when it drowns
            x += int(r.integers(-20, 20)); k = r.integers(0, 6)
            if k < 3: [p.line(curve([(x + i * 4, t0), (x + i * 4 + r.integers(-3, 4), t0 - h * .6), (x + i * 4 + r.integers(-5, 6), t0 - h)]).tolist(), c_, 2) for i, (h, c_) in enumerate(((12, '3f6b4a'), (19, '55875a'), (9, '3f6b4a')))]
            elif k == 3: p.line([(x, t0 - 2), (x + 16, t0 - 3)], 'b8c4a8'); [p.line([(x + 3 * i, t0 - 5), (x + 3 * i + 1, t0)], 'b8c4a8') for i in range(1, 5)]; p.poly([(x - 5, t0 - 2), (x, t0 - 5), (x + 1, t0 + 1)], 'b8c4a8')
            elif k == 4: p.put((np.hypot(xx - x, (yy - t0 + 1) * 3) < 22) & (yy >= t0), '1f3f42'); p.put((np.hypot(xx - x, (yy - t0 + 1) * 3) < 20) & (yy == t0), '7fb09c')
            else: p.poly([(x, t0 - 9), (x + 12, t0 - 10), (x + 13, t0), (x + 1, t0)], '3b3128'); p.line([(x, t0 - 9), (x + 12, t0 - 10)], '7d6a52')
    return f
for i in range(2): piece(f'ground_{i}', 2400, 152, ground(i * 150)); hang(f'ground_{i}', i * 150, FLOOR, -1, (0, 24))
stand('street', [(-60, FLOOR), (384, FLOOR), (384, -1), (-60, -1)], False, True); stand('left end', [(4.3, 14), (4.3, 90), (-60, 90), (-60, 16.5), (-29.7, 16.5), (-17.7, 14)], False, True); stand('right end up', [(299.6, 35), (299.6, 90)], False)
def stones(p, m, seed, wl=None):
    xx, yy = w.xx, w.yy; row = np.floor(yy / 14.); st = ((xx + 17 * (row % 2)) // 34).astype(int); t = np.random.default_rng(seed).random((120, 60))[np.clip(row, 0, 119).astype(int), np.clip(st, 0, 59)]; p.put(m, '2d3a42'); p.put(m & (t > .7), '3a4a52'); p.put(m & (t < .28), '222d34'); g = m & ((yy % 14 < 1) | ((xx + 17 * (row % 2)) % 34 < 1)); p.put(g, '141c22'); q = m & (yy > wl + 5 * (noise(23, 2, seed) - .5)); p.put(q, '223c36'); p.put(q & (t > .7), '2e5046'); p.put(q & (t < .28), '182c28'); p.put(q & g, '101c1a'); p.put(q & (yy < wl + 4), '6f9a72')
def leftwall(p):                                          # the way through it is in the picture of the passage. Its face stands further out than the water begins (4.25)
    xx, yy = w.xx, w.yy; Y = lambda y: (52 - y) * D; m = (xx < 75 + 4 * np.sin(yy / 60.)) & (yy > 10 * noise(9, 1, 3)[:1]); stones(p, m, 6, Y(HIGH)); p.put(edge(m, 0, -1) & m, '7f9f9a'); p.put(edge(m, 1), '7f9f9a')
piece('wall_left', 90, 45 * D, leftwall); hang('wall_left', 0, FLOOR, -3, (0, 45 * D))
def seawall(p):                                                                                              # two ways through it: one for boats, one that only the low water opens
    xx, yy = w.xx, w.yy; T = 46; Y = lambda y: (T - y) * D; m = (xx > 10 + 5 * np.sin(yy / 47.)) & (yy > 14); stones(p, m, 9, Y(HIGH)); p.put(edge(m, 0, 1) & m, 'a3c2bc'); [p.put((xx > 6 + i * 52) & (xx < 38 + i * 52) & (yy < 30), '2d3a42') or p.put((xx > 6 + i * 52) & (xx < 38 + i * 52) & (yy < 2), 'a3c2bc') for i in range(8)]
    up = (yy < Y(25.5)) & (yy > Y(35) + 26 * (1 - np.sqrt(np.clip(1 - ((xx - 40) / 40.) ** 2, 0, 1))) * (xx < 40)); p.put(up, '101a20'); [p.put(up & (xx > a), c) for a, c in ((120, '162a26'), (210, '1f3d2c'), (290, '31572f'), (350, '5a8038'))]; p.put(up & (yy > Y(25.5) - 2), 'c3dcd4'); lo = (yy < Y(FLOOR)) & (yy > Y(14) + 26 * (1 - np.sqrt(np.clip(1 - ((xx - 40) / 40.) ** 2, 0, 1))) * (xx < 40)); stones(p, lo, 6, Y(FLOOR) - 30); p.shade(lo, (.56, .60, .58))
    for q in (up, lo): p.put(edge(~q & m, -1) & m, '7f9f9a'); p.put(q & edge(q, 1), '05090c'); p.put(np.roll(q, -3, 0) & ~q & m, '141c22')
    [p.line([(x, Y(35)), (x, Y(32.6))], '0c1216', 4) for x in range(46, 400, 26)]; p.line([(40, Y(32.6)), (412, Y(32.6))], '0c1216', 3)
piece('wall_right', 27 * D, 39 * D, seawall); hang('wall_right', 273, FLOOR, -3, (0, 39 * D)); stand('sea wall', [(273.7, 25.5), (334, 25.5), (334, 16.2), (299, 16.2), (299, 14), (276.4, 14), (274, 15.6)], False, True); stand('drain', [(334, 25.5), (384, 25.5), (384, 16.2), (334, 16.2)], False, True); stand('sea wall top', [(276, 35), (288, 34.8), (300, 33.9), (334, 33.9), (334, 60), (273.8, 60), (273.8, 36.6)], False, True)
book['throats'] = [dict(picture='Street_Glass', at=[300., 29.5], above=11.5, way=[1, 0], id='Mire_1', to='Glass', target='Right_3', enter=[270., 27.6], reach=0.), dict(picture='Street_Engine', at=[-21.75, 11.], above=11.5, way=[-1, 0], id='Mire_3', to='Engine', target='Cinder_1', enter=[9., 9.1], reach=0.), dict(picture='Street_Lake', at=[346., 11.], above=11.5, way=[1, 0], id='Mire_4', to='MirrorLake', target='Lake_3', enter=[290., 8.1], reach=0.)]
import lakeways as lw; keep('drain', lw.drain()); hang('drain', 298, 22.5, -2, (0, 0)); keep('bird_edge', lw.bird_edge()); hang('bird_edge', 321, 23.5 - 290 / D + 18 - .5, 1, (0, 0))     # the low way out on the right: a drain, and it does not end where one thinks
def sill(p):                                             # the stone under the way through the wall. It lies before the water, or the wall would be full of it
    from PIL import Image; a = np.asarray(Image.open(f'{w.sm.ROOT}/Assets/Sprites/Pixel/Places/Throats/Street_Glass.png').convert('RGB')); cut = a[int(15.5 * D):]; p.m[:] = False; xx, yy = w.xx, w.yy
    low = (xx < 26 * D) & (yy >= len(cut)) & (yy < int(11.5 * D) - 26 * (1 - np.sqrt(np.clip(1 - ((xx - 24) / 40.) ** 2, 0, 1))) * (xx < 24) - 2); yy0 = w.yy.copy(); w.xx, w.yy = xx + 16, yy + int(20.5 * D); stones(p, low, 9, 1e9); w.xx, w.yy = xx, yy0; p.a[:len(cut)] = cut; p.m[:len(cut)] = True; p.put(low & (yy >= int(11.5 * D) - 5), '7f9f9a')
piece('sill', 52 * D, 12 * D, sill); hang('sill', 274, 25.5, 43, (0, 0))
def pier(p): p.put((w.yy < 9), '4a3d30'); p.put(w.yy < 2, 'e0c690'); p.put((w.yy < 9) & (w.xx % 21 == 0), '1b1613'); [(p.line([(x, 9), (x + 2, w.H)], '2b2524', 7), p.line([(x - 3, 9), (x - 1, w.H)], '5d5145'), p.put((w.yy > 40) & (np.abs(w.xx - x - 1) < 4), '27443c')) for x in (14, 98, 172)]
piece('pier', 188, 300, pier); hang('pier', 262.2, 25.5, -3, (0, 0)); stand('pier', [(262.2, 25.5), (274, 25.5)])
# a statue nobody remembers, and it still holds up its lantern: the only dry place in the middle of the square
def statue(p):
    xx, yy = w.xx, w.yy; b = p.poly([(8, 60), (56, 60), (60, 296), (4, 296)], '34444a'); p.put(b & (noise(13, 2, 5) > .58), '40535a'); p.put(b & (yy % 34 < 2), '1c272c'); wet = b & (yy > 28 + 58); p.put(wet, '27443c'); p.put(wet & (noise(13, 2, 5) > .58), '345a4b'); p.put(b & (xx < 9 + yy * .0), '9dbcb8'); p.poly([(2, 50), (62, 50), (62, 60), (2, 60)], '4b6067'); p.line([(2, 50), (62, 50)], 'c3dcd4', 2)
piece('plinth', 64, 296, statue); hang('plinth', 199, FLOOR, -2, (32, 296)); stand('plinth', [(197.1, FLOOR + 246 / D), (200.9, FLOOR + 246 / D)])
def line_(p, a, b, sag, cloth=(), c='0f1a1e'): q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sg) for t, sg in ((t, 4 * sag * t * (1 - t)) for t in np.linspace(0, 1, 40))]; p.line(q, c, 2); [p.poly([(q[i][0], q[i][1]), (q[i][0] + wd, q[i][1] + 1), (q[i][0] + wd - 2, q[i][1] + h), (q[i][0] + wd * .5, q[i][1] + h - 4), (q[i][0] + 1, q[i][1] + h)], k) for i, wd, h, k in cloth]
piece('wash_1', 24 * D, 90, lambda p: line_(p, (0, 4), (383, 20), 22, ((6, 15, 26, '7a8f86'), (11, 10, 17, '9a4a40'), (17, 18, 30, '5c6f70'), (24, 9, 15, '8a8468'), (29, 15, 24, '7a8f86')))); hang('wash_1', 62, 33.6, -5, (0, 4))
piece('wash_2', 26 * D, 60, lambda p: line_(p, (0, 4), (415, 4), 30)); hang('wash_2', 186, 34.4, -4, (0, 4)); piece('hook', 10, 40, lambda p: (p.line([(5, 0), (5, 40)], '0f1a1e', 2))); hang('hook', 199., 32.5, -4, (5, 0)); toll(199, 30.1)
def awning(p): m = p.poly([(4, 4), (60, 4), (63, 16), (1, 16)], '7a3a34'); p.put(m & ((w.xx // 8) % 2 == 0), 'a8a084'); p.put(m & (w.yy < 6), 'e0d6b0'); [p.put((w.yy >= 16) & (w.yy < 16 + 3 * np.sin((w.xx % 8) / 8 * np.pi)) & ((w.xx // 8) % 2 == k) & (w.xx < 63), c) for k, c in ((0, '8a8468'), (1, '5c2a28'))]; p.line([(6, 28), (14, 16)], '1b1613', 2); p.line([(58, 28), (50, 16)], '1b1613', 2)
piece('awning', 64, 30, awning)
for x, y in ((47, 12.4), (51.5, 17.2), (47, 22.), (80.5, 12.), (84.6, 16.8), (81, 21.6), (100.3, 12.4), (169.8, 12.), (173, 17.), (170, 22.), (227.6, 12.), (224, 17.), (228, 22.), (30, 12.), (26.6, 17.), (30.4, 22.), (263, 12.4), (267, 17.4), (264, 21.6)): hang('awning', x, y, -3, (32, 5)); stand(f'awning {x} {y}', [(x - 1.85, y), (x + 1.85, y)])
def deckroof(p): p.put(w.yy < 8, '4a3d30'); p.put(w.yy < 2, 'e0c690'); p.put((w.yy < 8) & (w.xx % 19 == 0), '1b1613'); [p.line([(x, 8), (x, 30)], '2b2524', 5) for x in (8, 62, 134)]
piece('roof_deck', 144, 26, deckroof); hang('roof_deck', 52.6, 35., -3, (0, 0)); stand('roof deck', [(52.6, 35.), (61.6, 35.)])

# ==== WATER ====   it lies in front of everything, him too: he stands in it up to his chest
w.size(256, 30 * D); a = np.zeros((w.H, w.W, 4), 'u1'); n = noise(37, 2, 3); n = np.minimum(n, np.roll(n, 128, 1)); dp = w.yy + 18 * (n - .5)
for lim, al, c in ((-99, 96, (30, 78, 76)), (24, 150, (24, 64, 66)), (44, 186, (16, 48, 52)), (96, 202, (12, 38, 44)), (170, 216, (8, 28, 35)), (270, 228, (6, 20, 27))): a[dp > lim] = (*c, al)
r = np.random.default_rng(4)
for i in range(46): y = int(6 + 260 * r.random() ** 1.6); x = int(r.integers(0, 256)); L = int(r.integers(6, 34)); q = (np.arange(L) + x) % 256; a[y, q] = (64, 120, 110, 190) if y < 60 else (28, 70, 70, 215)
a[0], a[1] = (178, 224, 196, 255), (96, 150, 136, 240); keep('water_body', a)
for i, (dens, c) in enumerate((((.52, 9), (206, 240, 212, 255)), ((.60, 13), (120, 178, 160, 255)), ((.66, 17), (70, 128, 120, 235)))):
    w.size(128, 4); v = np.random.default_rng(30 + i).random(128 // 4).repeat(4); a = np.zeros((4, 128, 4), 'u1'); a[0, v > dens[0]] = c; a[1, np.roll(v, 5) > .8] = c; keep(f'water_line_{i}', a)
book['tide'] = dict(left=4.25, right=277.4, high=HIGH, low=LOW, stays=15., body='water_body', lines=[dict(name=f'water_line_{i}', down=dn, speed=s) for i, (dn, s) in enumerate(((0., .5), (.42, -.7), (1.05, .35)))])

# ==== WAYS ====
def rope(p): r_ = [(8 + 1.2 * np.sin(y / 19.), y) for y in range(0, w.H, 2)]; p.line(r_, '0f1a1e', 4); p.line([(a_ - 1, b_) for a_, b_ in r_], 'c08748'); [p.put((np.abs(w.yy - y) < 2.5) & (np.abs(w.xx - 8) < 4.5), 'c08748') for y in range(26, w.H, 34)]
piece('way_rope', 17, 46 * D, rope); hang('way_rope', 14.4, 32.6, -1, (8, 46 * D)); book['ins'] = [dict(name='The rope', id='Mire_2', to='Town', target='Town_2', verb='Climb up', at=[14.4, 31.6], remembers='', picture='')]
book['rooms'] = [dict(name='The Drowned Street', at=[0, 0, 300, 78], view=[0, -.5, 300, 78]), dict(name='Into the wall', at=[300, 20, 334, 40], view=[0, -.5, 334, 78]), dict(name='Down the drain', at=[299, -2, 384, 19], view=[0, -.5, 380, 78]), dict(name='To the pumps', at=[-55.75, -2, 0, 24], view=[-55.75, -.5, 300, 78])]; book['edge'] = [-55.75, -.5, 380, 78]
book['things'] = [dict(kind='rest', id='street_rest', what='The Drowned Street', x=57., y=35.), dict(kind='rest', id='street_pier', what='The Quay', x=268., y=25.5), dict(kind='prize', id='street_light_dive', what='coreAbility|Assets/Data/Abilities/Dive - Core.asset', x=119., y=FLOOR)] + [dict(kind='money', id=f'street_money_{i}', x=x, y=y) for i, (x, y) in enumerate(((36., 7.), (67., 7.), (88., 7.), (146.4, 13.), (152.4, 19.), (166., 7.), (240., 7.), (258., 7.), (282., 7.), (112., 57.), (122.4, 57.)))]
import props; props.add(piece)
book['things'].append(dict(kind='prize', id='street_katana', what='good|Assets/Data/Weapons/Moonless Katana.asset', x=149.4, y=19.))   # upstairs in the open house, under water until a bell is struck
book['perches'] += [dict(x=110.5, y=57.1), dict(x=276.5, y=35.05), dict(x=178., y=31.3)]
for i, (what, x, y) in enumerate((('Two Eyes', 37.5, FLOOR), ('Lamp Thief', 92.2, 31.96), ('Two Eyes', 122., FLOOR), ('Lamp Thief', 147., 34.4), ('Stilt Priest', 163.4, 22.4), ('Two Eyes', 163., FLOOR), ('Lamp Thief', 226., 29.4), ('Stilt Priest', 241., 22.4), ('Two Eyes', 254., FLOOR), ('Stilt Priest', 36.5, 22.4), ('Two Eyes', 88., FLOOR), ('Stilt Priest', 106., 22.4), ('Lamp Thief', 123., 42.4))): book['things'].append(dict(kind='foe', id=f'street_foe_{i}', what='Enemies/Street/' + what, x=x, y=y))
# The square: she who swallowed its two lamps lives in it. Two lock gates shut it, and the bell over the plinth is the only thing that helps.
# She has six lamps in her, and each has a post here. At both walls a wheel over a drain calls the water back.
HERS = (188.6, 192.1, 195.4, 202.6, 205.9, 209.4)
def drain_post(p):
    xx, yy = w.xx, w.yy; p.put((np.abs(xx - 24) < 5) & (yy > 14) & (yy < 50), '1b2624'); p.put((np.abs(xx - 22) < 1.5) & (yy > 14) & (yy < 50), '5f7d63'); m = p.poly([(12, 46), (36, 46), (40, 55), (8, 55)], '2f443f'); p.put(m & edge(m, 0, 1), '7fa09c')
    g = (yy >= 53); p.put(g, '101a18'); p.put(g & (xx % 6 < 3), '455b4e'); p.put(yy == 53, '7fa09c')
piece('drain_post', 48, 56, drain_post)
def drain_wheel(p):
    r = np.hypot(w.xx - 17.5, w.yy - 17.5); a = np.arctan2(w.yy - 17.5, w.xx - 17.5); p.put(r < 17, '2a0f0c'); p.put((r < 16) & (r > 11.5), 'b5432a'); p.put((r < 15) & (r > 13.2) & (a < -.4) & (a > -2.8), 'f08a4a')
    for q in (0, 1, 2): c, s = np.cos(q * np.pi / 3 + .3), np.sin(q * np.pi / 3 + .3); p.line([(17.5 - 12 * c, 17.5 - 12 * s), (17.5 + 12 * c, 17.5 + 12 * s)], '8a2f20', 3)
    q = np.array(p.a) if hasattr(p, 'a') else None; p.put(r < 4, 'f08a4a'); p.put(r < 2, '2a0f0c')
piece('drain_wheel', 36, 36, drain_wheel)
book['eater'] = dict(left=180.6, right=217.4, street=FLOOR, at=199., y=27.6, low=15.6, bell='Bell 199', drains=[182.9, 215.1], lamps=[dict(x=x, y=FLOOR + 208 / D - 17 / D) for x in HERS]); [hang('lamppost_out', x, FLOOR, -2, (16, 208)) for x in HERS]; book['glows'] = [g for g in book['glows'] if g['x'] not in (192., 207.)]
# The low way out on the left stays dry: an iron gate runs down in its grooves before the water is back. A bell hangs inside for whoever stands behind it.
def lowgate(p):
    xx, yy = w.xx, w.yy; p.put(np.ones((w.H, w.W), bool), '1b2624'); [p.put((xx >= u) & (xx < u + 3), '2f443f') for u in (1, 7, 13)]; [p.put((xx == u), '5f7d63') for u in (1, 7, 13)]; [p.put((yy >= v) & (yy < v + 4), '26352f') or p.put(yy == v, '5f7d63') for v in range(6, w.H, 26)]; p.put(yy > w.H - 5, '101a18'); p.put(yy == w.H - 5, '5f7d63')
piece('gate_low', 17, 116, lowgate); book['sluices'] = [dict(x=x, y=FLOOR, high=7.2, lift=7.4) for x in (5.05, 278.1)]
def groove(p): xx, yy = w.xx, w.yy; m = (xx < 3) | (xx >= w.W - 3); p.put(m, '1b2624'); p.put((xx == 0) | (xx == w.W - 3), '455b4e'); [p.put(m & (yy % 40 < 2), '5f7d63')]
def foot(p): m = (w.xx > 4 + 6 * (np.floor(w.yy / 14.) % 2)) & (w.xx < w.W - 2 - 7 * (np.floor(w.yy / 14.) % 2)); stones(p, m, 6, 0); p.shade(m, (.62, .66, .64)); p.put(edge(m, 0, 1) & m, '455b4e')
piece('wall_foot', 76, 118, foot); hang('wall_foot', 275., FLOOR - .2, 43, (0, 0))       # the water ends in here
piece('gate_groove', 24, 15 * D, groove); [hang('gate_groove', x - .75, 22., -2, (0, 0)) for x in (5.05, 278.1)]
[book['bells'].append(dict(x=x, y=13.4, great=False, over=2)) for x in (.6, 283.)]
if __name__ == '__main__':
    json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Street.json'), 'w'), indent=0)
    for tag, lv in (('', HIGH), ('_low', LOW)):
        im = Image.new('RGBA', ((BOX[2] - BOX[0]) * D, (BOX[3] - BOX[1]) * D), (21, 40, 58, 255))
        def lay(q, x, y): q = q.crop((max(0, -int(x)), max(0, -int(y)), q.width, q.height)); im.alpha_composite(q, (max(0, int(x)), max(0, int(y)))) if x < im.width and y < im.height else None
        for i in range(8): lay(art['back_0'], i * 640, 400); lay(art['back_1'], i * 1280, 330); lay(art['back_2'], i * 1792, 400)
        for q in sorted(book['pieces'], key=lambda q: q['order']): lay(art[q['file']], q['at'][0] * D, (BOX[3] - q['at'][1]) * D - art[q['file']].height)
        for b in book['bells']: n_ = 'great_0' if b['great'] else 'bell_0'; lay(art[n_], b['x'] * D - art[n_].width / 2, (BOX[3] - b['y']) * D)
        for b in book['boats']: y = max(lv + .6, b['lies']); b['mast'] and lay(art['mast'], b['x'] * D - 22, (BOX[3] - y) * D - 131); lay(art['boat'], b['x'] * D - 46, (BOX[3] - y) * D - 8)
        for i in range(19): lay(art['water_body'], i * 256, (BOX[3] - lv) * D)
        for x, y in ((g['x'], g['y']) for g in book['glows']): lay(art['lamp_glow'], x * D - 104, (BOX[3] - y) * D - 104)
        im.convert('RGB').save(os.path.join(ROOT, 'Temp', 'places', f'Street{tag}.png'))
    print(len(art), 'pieces', len(book['pieces']), 'hung', len(book['solids']), 'solid', im.size)
