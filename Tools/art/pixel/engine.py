# THE ENGINE, built from its picture (WORLDS.md). One machine, and he is inside it. Everything moves on one beat (Beat.cs), 72 to the minute.
# He comes out of the drowned street at the lower right and goes left: press hall, great wheel, boiler room, shaft of rams, gallery, the Waker's loft, and up into the sky.
#   py -3 engine.py  -> Assets/Sprites/Pixel/Places/Engine, place_Engine.json, Temp/places/Engine.png
# Rule of the picture: whatever carries him has a brass edge. Nothing else has one.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import worlds as w
from worlds import Pic, noise, edge, curve, gear
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Engine'); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(ROOT, 'Temp', 'places'), exist_ok=True)
D = 16; BOX = (0, 0, 240, 96); art = {}; F = 7.
IRON, DARK, SEAM, LINE = '2b171b', '1f1014', '140a0e', '4d2c2c'; BRASS, SHINE, UNDER = 'b07a48', 'f0c07c', '6b4030'; HOT = 'e8772c'
book = dict(box=BOX, start=[206., 9.1], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[], seeds=[], throats=[], ins=[], wheels=[], hammers=[], rams=[], belts=[], fires=[])
def keep(name, a): a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def save(name, p, clear=True): keep(name, np.dstack([p.a, np.where(p.m, 255, 0).astype('u1') if clear else np.full(p.m.shape, 255, 'u1')]))
def piece(name, W, H, fn): w.size(int(W), int(H)); p = Pic(); fn(p); save(name, p)
def hang(name, x, y, order, anchor=(0, 0), follow=0.): h = art[name].height; book['pieces'].append(dict(file=name, at=[x - anchor[0] / D, y - (h - anchor[1]) / D], order=order, follow=follow))
def stand(name, pts, through=True, closed=False): book['solids'].append(dict(name=name, line=[round(float(v), 4) for q in pts for v in q], through=through, closed=closed))
def back(name, W, H, follow, fn, clear=True): w.size(W, H); p = Pic(); fn(p); save(name, p, clear); book['back'].append(dict(name=name, set='', follow=follow, w=W, h=H))

# ==== WHAT IS FAR: smoke with fire under it, then boilers and chimneys, then nearer machines. The further, the lighter ====
def smoke(p):
    xx, yy = w.xx, w.yy; a, b = noise(120, 3, 5), noise(120, 3, 5, w.W, w.H); n = np.minimum(a, np.roll(a, w.W // 2, 1)); g = yy / 480. + (n - .4) * .5
    [p.put(g > v, c) for v, c in ((-9, '3a181b'), (.24, '481d1c'), (.42, '5a241d'), (.60, '70301f'), (.76, '8c4022'), (.90, 'ab5526'))]
back('back_0', 640, 480, 1., smoke, False)
def works(p, base, body, dark, rim, glow, n_, seed, lo, hi):
    r = np.random.default_rng(seed); xx, yy = w.xx, w.yy
    for i in range(n_):
        x0 = (i + .5) * w.W / n_ + r.integers(-10, 11); wd = r.integers(lo, hi); kind = (i * 5 + seed) % 4; top = base - r.integers(60, 230)
        for x in (x0 - w.W, x0, x0 + w.W):
            if x + wd < -30 or x - wd > w.W + 30: continue
            if kind == 0:                                 # a boiler with a round head
                m = ((np.abs(xx - x) < wd / 2) & (yy > top + wd / 2)) | (np.hypot(xx - x, yy - top - wd / 2) < wd / 2); p.put(m, body); p.put(m & (xx > x + wd * .22), dark); p.put(edge(m, 0, 1) | edge(m, 1), rim); [p.put(m & (np.abs(yy - v) < 1.5), dark) for v in range(int(top + wd * .6), w.H, 46)]; e = np.hypot(xx - x, yy - top - wd * .9) < wd * .15; p.put(np.hypot(xx - x, yy - top - wd * .9) < wd * .19, dark); p.put(e, glow)
            elif kind == 1:                               # chimneys
                for k, o in enumerate((-wd * .3, 0, wd * .3)): t = top - 40 + 34 * k; m = (np.abs(xx - x - o) < wd * .11) & (yy > t); p.put(m, body); p.put(m & (xx > x + o + wd * .04), dark); p.put(edge(m, 0, 1), rim); p.put((np.abs(xx - x - o) < wd * .16) & (yy >= t) & (yy < t + 7), rim if k == 0 else body)
            elif kind == 2:                               # a wall of plates with a row of small windows
                m = (np.abs(xx - x) < wd * .6) & (yy > top + 50); p.put(m, body); p.put(m & (((yy - top) % 40 < 2) | ((xx - x) % 34 < 1)), dark); p.put(edge(m, 0, 1) | edge(m, 1), rim); [p.put((np.abs(xx - x - u) < 4) & (np.abs(yy - top - 78) < 7), glow if (i + j) % 3 else dark) for j, u in enumerate((-wd * .36, -wd * .12, wd * .12, wd * .36))]
            else:                                         # a crane arm with a hook
                m = p.poly([(x - 7, w.H), (x + 7, w.H), (x + 5, top), (x - 5, top)], body); p.poly([(x - 8, top - 4), (x + wd * 1.5, top - 26), (x + wd * 1.5, top - 20), (x - 8, top + 9)], body); p.line([(x - 8, top - 5), (x + wd * 1.5, top - 27)], rim); p.line([(x + wd * 1.4, top - 20), (x + wd * 1.4, top + 40)], dark, 2); p.line(curve([(x + wd * 1.4, top + 40), (x + wd * 1.4 + 7, top + 47), (x + wd * 1.4, top + 54), (x + wd * 1.4 - 6, top + 49)]).tolist(), dark, 3)
back('back_1', 1280, 560, .8, lambda p: works(p, 420, '63291f', '55221c', '8c4628', 'f0a24a', 15, 3, 60, 104))
back('back_2', 1792, 640, .58, lambda p: works(p, 500, '431b1c', '371619', '6e3122', 'e8872c', 14, 8, 90, 160))
book['drift'] = [dict(colour='ffb05a', count=26, x=.15, y=.9, size=1), dict(colour='c4502a', count=18, x=-.2, y=.5, size=2)]

# ==== IRON ====
COLS = np.cumsum(np.random.default_rng(12).integers(60, 190, 60)) - 100; ROWS = np.cumsum(np.random.default_rng(31).integers(48, 120, 40)) - 60
def iron(p, m, ox, oy, hot=0.):                           # big plates of every size, bolted on, some with ribs. ox, oy: the lower left corner of the picture in the world, so that plates run on from piece to piece
    xx, yy = w.xx, w.yy; X = xx + int(ox * D); Y = (w.H - 1 - yy) + int(oy * D); i = np.searchsorted(COLS, X, 'right'); j = np.searchsorted(ROWS, Y, 'right'); R = lambda s_: np.random.default_rng(s_).random((62, 42))[i, j]; k, g = R(4), R(5)
    u = X - COLS[i - 1]; v = Y - ROWS[j - 1]; U = COLS[np.minimum(i, 59)] - X - 1; V = ROWS[np.minimum(j, 39)] - Y - 1; n = np.minimum(np.minimum(u, U), np.minimum(v, V))
    p.put(m, IRON); p.put(m & (k > .66), '301a1e'); p.put(m & (k < .3), '25131a'); p.put(m & (n > 9) & (g > .80) & (u % 12 < 2), SEAM); p.put(m & (n > 9) & (g > .80) & (u % 12 == 2), '3f2326'); p.put(m & (n > 14) & (g < .16) & (np.abs(np.abs(u - U) * 1. * (v + V) / np.maximum(u + U, 1) - np.abs(v - V)) < 5), '351d21')
    ring = m & (g > .52) & (g < .60) & (np.hypot(u - U, v - V) / 2 < 17); p.put(ring, SEAM); p.put(ring & (np.hypot(u - U, v - V) / 2 < 14), DARK); p.put(ring & (np.hypot(u - U, v - V) / 2 < 14) & (v % 7 < 3), '6a2a1c'); p.put(ring & (np.hypot(u - U, v - V) / 2 < 14) & (v % 7 == 0), HOT)
    p.put(m & (n < 1), SEAM); p.put(m & (V == 1), LINE); p.put(m & (u == 1), '3a2023'); rv = (n >= 4) & (n < 7) & (((u % 22 > 8) & (u % 22 < 12) & (np.minimum(v, V) < 7)) | ((v % 22 > 8) & (v % 22 < 12) & (np.minimum(u, U) < 7))); p.put(m & rv, '583430'); p.put(m & rv & ~np.roll(rv, 1, 0), '7a4c40'); p.put(m & np.roll(rv, 1, 0) & ~rv, SEAM)
def grate(p, m):                                          # the light comes through under his feet
    xx, yy = w.xx, w.yy; d = np.cumsum(m, 0) * m; q = m & (d > 6) & (d < 15) & (xx % 18 < 12); p.put(m & (d > 4) & (d < 17), '1a0c10'); p.put(q, 'c4502a'); p.put(q & (d > 9), 'e8772c'); p.put(q & (d > 12), 'ffb347')
def off(m, dy, dx=0): return m & ~np.pad(m, ((max(dy, 0), max(-dy, 0)), (max(dx, 0), max(-dx, 0))))[max(-dy, 0):max(-dy, 0) + m.shape[0], max(-dx, 0):max(-dx, 0) + m.shape[1]]      # like edge, but the rim of the picture is an edge too
def brass(p, m, k=1): p.put(off(m, 4), UNDER); p.put(off(m, 3), BRASS); p.put(off(m, 1), SHINE)
def rim(p, m): p.put(off(m, 0, 1), LINE); p.put(off(m, 0, -1), LINE); p.put(off(m, -2), '8a3a20'); p.put(off(m, -1), HOT)
def mass(name, box, order=-3, line=True, top=True, shape=None, lit=False):       # a block of the machine: [left, bottom, right, top]
    l, b, r, t = box
    def f(p): xx, yy = w.xx, w.yy; m = np.ones((w.H, w.W), bool) if shape is None else shape(xx / D + l, t - yy / D); iron(p, m, l, b); line and rim(p, m); top and brass(p, m); lit and grate(p, m)
    piece(name, (r - l) * D, (t - b) * D, f); hang(name, l, t, order)

# ==== THE FLOORS. Belts lie in the floor, flush with it ====
BELTS = [(148., F, 10., 5.), (168., F, 10., 5.), (58., 39., 14., -5.5), (120., 39., 16., 4.5)]                       # left end, top, length, speed
def notch(x, y): return ~np.logical_or.reduce([(x > a) & (x < a + L) & (y > t - 1.1) & (y < t + .5) for a, t, L, _ in BELTS])
def ground(l, r, t, b=-1.):                               # the outline of a floor, with the beds of its belts
    q = [(l, t)]
    for a, y, L, _ in sorted(BELTS):
        if y == t and l < a < r: q += [(a, t), (a, t - 1.1), (a + L, t - 1.1), (a + L, t)]
    return q + [(r, t), (r, b), (l, b)]
mass('floor_right', (118, -2, 214, F), shape=notch, lit=True); stand('floor right', ground(118, 274, F), False, True)
mass('floor_left', (12, -2, 88, F), shape=notch, lit=True); stand('floor left', ground(12, 88, F), False, True)
mass('wall_left', (-2, -2, 12, 96), top=False); stand('wall left', [(12, -2), (12, 96)], False)
# the wall he comes out of: the way through it is at y 7 to 16.5, the way to the sky at 78 to 86
mass('wall_right', (213.7, 16.5, 242, 78), top=True); stand('wall right', [(213.7, 16.5), (232, 16.5), (244, 14), (296, 14), (296, 78), (205.6, 78), (205.6, 26), (213.7, 26)], False, True)
mass('shaft_right', (205.6, 26, 213.7, 78), top=True)
mass('roof_right', (205.6, 86, 242, 96), top=False); stand('roof right', [(205.6, 86), (296, 86), (296, 96), (205.6, 96)], False, True)
mass('wall_shaft', (190, 45.5, 197, 96), top=False); stand('wall shaft', [(190, 45.5), (197, 45.5), (197, 96), (190, 96)], False, True)
# the pit under the wheel: fire
def coals(p):
    xx, yy = w.xx, w.yy; n = noise(16, 3, 9); t = 26 + 10 * (noise(30, 2, 3)[0] - .5) + 3 * np.sin(xx[0] / 5.); m = yy > t[None]; p.put(m, '8a2f18'); g = (yy - t[None]) / 60. + (n - .5) * .7; [p.put(m & (g > a), c) for a, c in ((.12, 'c4502a'), (.34, 'e8772c'), (.58, 'ffb347'), (.82, 'ffe09a'))]; p.put(m & (noise(9, 2, 21) > .70), '3a1518'); p.put(edge(m, 1), 'ffc45a')
piece('coals', 30 * D, 5.2 * D, coals); hang('coals', 88, 3.2, -2); book['deep'] = [88, -3, 118, 2.2]
mass('pit_wall', (87, -2, 88.6, F), -1, top=True); mass('pit_wall_2', (117.4, -2, 119, F), -1, top=True)

# ==== CATWALKS: grates of iron one can look through ====
def walk(name, l, r, y, post=(), through=True, tall=1.):
    def f(p):
        xx, yy = w.xx, w.yy; m = yy < 8; p.put(m, DARK); p.put(m & (yy > 2) & ((xx + yy) % 8 < 3), '5a2a22'); p.put(yy == 7, HOT); p.put(yy == 0, SHINE); p.put((yy > 0) & (yy < 3), BRASS); p.put(yy == 3, UNDER)
        for e in (0, w.W - 5): p.put((xx >= e) & (xx < e + 5) & (yy < 12), IRON); p.put((xx >= e) & (xx < e + 5) & (yy == 0), SHINE)
        for u in range(int(1.2 * D), w.W - 8, int(5 * D)): p.poly([(u - 9, 8), (u + 9, 8), (u + 2, 15), (u - 2, 15)], IRON)
    piece(name, (r - l) * D, D, f); hang(name, l, y, -2); stand(name, [(l, y), (r, y)], through)
H1, H2, H3 = 143., 163., 183.; HW = 5.
for i, (a, b) in enumerate(((124, H1 - 3.4), (H1 + 3.4, H2 - 3.4), (H2 + 3.4, H3 - 3.4), (H3 + 3.4, 205.6))): walk(f'catwalk_{i}', a, b, 22.)
walk('balcony', 66, 84, 22.); walk('ledge_up', 46.2, 58, 23.)
mass('gallery_left', (46.2, 37, 94, 39), shape=notch, lit=True); stand('gallery left', ground(46, 94, 39, 37), False, True)
mass('gallery_right', (112, 37, 150, 39), shape=notch, lit=True); stand('gallery right', ground(112, 150, 39, 37), False, True)
mass('loft', (150, 36, 197, 42), lit=True); stand('loft', [(150, 36), (150, 42), (197, 42), (197, 36)], False, True)
mass('shaft_wall', (36, 14, 46.2, 39)); stand('shaft wall', [(36, 14), (46.2, 14), (46.2, 39), (36, 39)], False, True)
mass('loft_roof', (150, 65, 190, 96), top=False); stand('loft roof', [(150, 65), (190, 65), (190, 96), (150, 96)], False, True); stand('roof', [(-2, 90), (150, 90)], False)
mass('roof_piece', (-2, 61, 150, 96), top=False, shape=lambda x, y: y > 63.2 + 1.6 * np.floor(1.5 * np.sin(x / 9.))); stand('roof low', [(12, 64), (150, 64)], False)

# ==== PIPES, POSTS, RODS: what holds it all up ====
def pipe(name, W, H, up=False):
    def f(p):
        xx, yy = w.xx, w.yy; u, L = (xx, w.W) if up else (yy, w.H); v = yy if up else xx; m = np.ones((w.H, w.W), bool); p.put(m, '3d2020'); p.put(u < L * .3, '6a3a30'); p.put((u >= L * .16) & (u < L * .24), 'a5644a'); p.put(u > L * .68, '27131a'); p.put(u >= L - 1, HOT if not up else '27131a'); s = v % 96; p.put(s < 8, '4d2a28'); p.put((s < 8) & (u < L * .3), '7d4a3a'); p.put(s == 8, SEAM); p.put(s == 0, SEAM)
    piece(name, W * D, H * D, f)
pipe('pipe_long', 60, 1.5); pipe('pipe_thin', 60, .75); pipe('pipe_up', 1.5, 26, True); pipe('pipe_up_thin', .75, 26, True)
for x, y in ((92, 63.2), (30, 63.2)): hang('pipe_long', x, y, -7)
for x, y in ((40, 60.4), (88, 60.9)): hang('pipe_thin', x, y, -8)
# thick pipes he can walk on, over the gallery: bats live in them
def bigpipe(p):
    xx, yy = w.xx, w.yy; m = np.ones((w.H, w.W), bool); p.put(m, '3d2020'); p.put((yy > 5) & (yy < 9), '6a3a30'); p.put(yy > 21, '27131a'); s = xx % 112; p.put((s < 9) | (xx > w.W - 10), '4d2a28'); p.put(((s < 9) | (xx > w.W - 10)) & (yy > 5) & (yy < 9), '7d4a3a'); p.put((s == 9), SEAM); e = (xx < 5) | (xx > w.W - 6); p.put(e, '0d070a'); p.put(yy == w.H - 1, HOT); brass(p, m)
piece('pipe_walk', 18 * D, 30, bigpipe)
for x, y in ((44, 45.), (69, 50.), (94, 45.5), (119, 50.5)): hang('pipe_walk', x, y, -4); stand(f'pipe {x}', [(x, y), (x + 18, y)])
for x, y in ((126, 48), (131.5, 48), (50, 22.), (200.5, 21.5), (28, 90), (86, 64)): hang('pipe_up', x, y, -8)
for x, y in ((152.8, 21.5), (173, 21.5), (69, 21.4), (80.5, 21.4), (47, 36.5), (141, 64)): hang('pipe_up_thin', x, y, -7)
def girder(p):                                            # a post of crossed iron, to be looked through
    xx, yy = w.xx, w.yy; p.put((xx < 5) | (xx >= w.W - 5), DARK); p.put((xx == 0) | (xx == w.W - 5), LINE)
    for y in range(0, w.H, 40): p.line([(4, y), (w.W - 5, y + 40)], DARK, 3); p.line([(w.W - 5, y), (4, y + 40)], DARK, 3); p.put((np.abs(yy - y) < 2), IRON)
piece('girder', 40, 30 * D, girder)
for x, y in ((133, 37), (155, 36), (190, 36), (60, 37), (90.5, 37)): hang('girder', x - 1.2, y, -5)

# ==== THE GREAT WHEEL, and all the others behind it ====
def frames(name, n, W, H, fn):
    for k in range(n): piece(f'{name}_{k}', W, H, lambda p: fn(p, k / n))
def great(p, f):
    s = w.W / 2 - .5; B = ('4a2a2a', '33191d', SEAM, HOT, '8d5c48'); rot = f * np.pi / 4; gear(p, s, s, 204, 32, 12, 8, rot, B, hub=.16, rim=.80); xx, yy = w.xx, w.yy
    for i in range(16): a = i * np.pi / 8 - rot; c, d = s + 217 * np.cos(a), s + 217 * np.sin(a); p.put(np.hypot(xx - c, yy - d) < 6, UNDER); p.put(np.hypot(xx - c, yy - d) < 3, 'd09a60')
    p.put(np.hypot(xx - s, yy - s) < 12, UNDER); p.put(np.hypot(xx - s, yy - s) < 8, BRASS); p.put(np.hypot(xx - s + 2, yy - s + 2) < 3, SHINE)
frames('great', 12, 456, 456, great)
def step(p):                                              # it hangs from its pin and never leans
    xx, yy = w.xx, w.yy; s = w.W / 2 - .5; m = (yy >= 0) & (yy < 7); p.put(m, IRON); p.put(yy == 0, SHINE); p.put((yy == 1) | (yy == 2), BRASS); p.put(yy == 3, UNDER); p.put(yy == 6, HOT); p.poly([(s - 14, 7), (s + 14, 7), (s + 4, 15), (s - 4, 15)], IRON); [p.put((np.abs(xx - u) < 1.2) & (np.abs(yy - 5) < 1.2), '8d5c48') for u in (6, w.W - 7)]
piece('step', 58, 16, step)
WHEEL = (103., 20.5); book['wheels'].append(dict(name='great', count=12, every=2, x=WHEEL[0], y=WHEEL[1], radius=14., turns=1, steps=16, order=-4, follow=0.))
def far(R, n, sp, cols): return lambda p, f: gear(p, w.W / 2 - .5, w.H / 2 - .5, R, n, R * .11, sp, f * 2 * np.pi / sp, cols, hub=.24, rim=.78)
NEAR, MID, FAR = ('35191c', '2a1418', '1f0f13', '8a3a20', '5e3430'), ('42201f', '361a1b', '2c1416', 'a5482a', '6e3a2e'), ('5c2a22', '4d221e', '431c1b', 'b8562c', '86442f')
frames('wheel_a', 8, 236, 236, far(104, 20, 5, NEAR)); frames('wheel_b', 6, 160, 160, far(70, 14, 7, MID)); frames('wheel_c', 8, 330, 330, far(148, 30, 6, FAR)); frames('wheel_d', 4, 84, 84, far(36, 9, 3, NEAR))
for n, c, e, x, y, t, o, fo in (('wheel_a', 8, 4, 78.5, 34, -1, -9, 0), ('wheel_a', 8, 4, 130, 30, -1, -9, 0), ('wheel_d', 4, 3, 121.6, 38.6, 1, -8, 0), ('wheel_b', 6, 2, 22, 48, 1, -9, 0), ('wheel_a', 8, 4, 31.5, 56, -1, -10, 0), ('wheel_b', 6, 2, 196, 32, 1, -9, 0), ('wheel_c', 8, 5, 160, 34, 1, -12, .35), ('wheel_c', 8, 5, 60, 48, -1, -12, .35), ('wheel_c', 8, 5, 112, 62, 1, -12, .35), ('wheel_b', 6, 2, 204, 58, -1, -12, .2), ('wheel_d', 4, 3, 173, 58.5, 1, -8, 0), ('wheel_b', 6, 2, 166.5, 55, -1, -9, 0)): book['wheels'].append(dict(name=n, count=c, every=e, x=x, y=y, radius=0., turns=t, steps=0, order=o, follow=fo))

# ==== HAMMERS, RAMS, BELTS ====
def hammer(p):                                            # head and rod. The middle of the head is the middle of the thing itself
    xx, yy = w.xx, w.yy; s = w.W / 2 - .5; top = w.H - 48; rod = (np.abs(xx - s) < 9) & (yy < top); p.put(rod, '6f7684'); p.put(rod & (xx < s - 5), 'c3cad2'); p.put(rod & (xx > s + 5), '3f4350'); p.put(rod & (yy % 48 < 3), '4b505e'); m = yy >= top; p.put(m, '3a2226'); p.put(m & (xx > w.W * .72), IRON); p.put(m & (yy > w.H - 14), '4f4a55'); p.put(m & (yy == w.H - 14), SEAM); p.put(m & (yy >= w.H - 2), HOT); brass(p, m & (np.abs(xx - s) > -1)); p.put(edge(m, 0, 1), '7a5148'); [p.put(np.hypot(xx - u, yy - v) < 2.4, '7d5a50') for u in (8, w.W - 9) for v in (top + 12, w.H - 22)]; v = np.abs(xx - s) + np.abs(yy - top - 20); p.put(m & (v < 12), 'c9a23a'); p.put(m & (v < 9), '1c1014')
piece('hammer', HW * D, 24 * D, hammer)
def plate(p): xx, yy = w.xx, w.yy; m = yy >= 2; p.put(m, 'ffb347'); p.put(m & (yy > 5), 'e8772c'); p.put(yy < 2, 'ffe09a')
piece('hammer_plate', HW * D, 8, plate)
def anvil(p): xx, yy = w.xx, w.yy; m = (yy >= 0); p.put(m, '4f4a55'); p.put(yy == 0, 'a9afba'); p.put((xx // 8 + yy // 8) % 2 == 0, '3a3540'); p.put(yy == 0, SHINE); p.put((yy > 0) & (yy < 3), BRASS)
piece('anvil', HW * D, 16, anvil)
for x, f in ((H1, 3), (H2, 1), (H3, 3)): hang('anvil', x - HW / 2, F, -1); book['hammers'].append(dict(x=x, low=F + 1.5, lift=10., falls=f, w=HW, h=3.))
def side(p):                                              # comes out of the wall on the left. The rod is as long as it goes out
    xx, yy = w.xx, w.yy; h = w.W - 36; rod = (xx < h) & (yy > 5) & (yy < 17); p.put(rod, '6f7684'); p.put(rod & (yy < 8), 'c3cad2'); p.put(rod & (yy > 13), '3f4350'); m = xx >= h; p.put(m, '4f4a55'); p.put(m & (yy > 14), '3a3540'); p.put(m & (yy >= w.H - 1), HOT); brass(p, m); p.put(edge(m, 0, 1), 'a9afba'); [p.put(np.hypot(xx - u, yy - 11) < 2, '1f1a22') for u in (h + 7, w.W - 8)]
piece('ram_side', 8 * D + 36, 22, side)
def ram_up(p):
    xx, yy = w.xx, w.yy; s = w.W / 2 - .5; rod = (np.abs(xx - s) < 7) & (yy > 12); p.put(rod, '6f7684'); p.put(rod & (xx < s - 3), 'c3cad2'); p.put(rod & (xx > s + 3), '3f4350'); m = yy < 14; p.put(m, '4f4a55'); p.put(m & (xx > w.W * .7), '3a3540'); p.put(yy == 13, HOT); brass(p, m); [p.put(np.hypot(xx - u, yy - 8) < 2, '1f1a22') for u in (6, w.W - 7)]
piece('ram_up', 60, 6.5 * D, ram_up)
def mouth(p): xx, yy = w.xx, w.yy; p.put(np.ones((w.H, w.W), bool), '4d2a28'); p.put((xx < 2) | (yy < 2), '8d5c48'); p.put((yy >= w.H - 2), SEAM); m = (xx > 5) & (yy > 4) & (yy < w.H - 5); p.put(m, '0d070a')
piece('ram_mouth', 12, 34, mouth)
def foot(p): xx, yy = w.xx, w.yy; p.put(np.ones((w.H, w.W), bool), '4d2a28'); p.put(yy == 0, SHINE); p.put((yy > 0) & (yy < 3), BRASS); p.put((np.abs(xx - w.W / 2) < 9) & (yy < 9), '0d070a')
piece('ram_foot', 72, 12, foot)
for i, y in enumerate((12.4, 17.4, 22.4, 27.4, 32.4, 37.2)): left = i % 2 == 0; book['rams'].append(dict(x=12. if left else 36., y=y, way=[1. if left else -1., 0.], far=7., pattern='1110' if left else '1011', throws=False, wide=2.25)); hang('ram_mouth', 12. if left else 36. - .75, y + .5, -1)
for x, p_ in ((51., '0100'), (61.5, '0001')): book['rams'].append(dict(x=x, y=F + .3, way=[0., 1.], far=5., pattern=p_, throws=True, wide=3.75)); hang('ram_foot', x - 2.25, F, -1)
def belt(p, f):
    xx, yy = w.xx, w.yy; m = yy < 18; p.put(m, DARK); u = (xx - f * 16) % 16; p.put((yy < 5), '5a3a30'); p.put((yy < 5) & (u < 3), 'b07a48'); p.put(yy == 0, SHINE); p.put((yy == 0) & (u < 3), 'fff0c0'); p.put(yy == 5, SEAM); p.put((yy > 12) & (yy < 17), '40272a'); p.put((yy > 12) & (yy < 17) & ((xx + f * 16) % 16 < 3), '7d5238'); p.put(yy == 17, HOT); r = np.hypot((xx % 32) - 15.5, yy - 9); p.put(r < 3.6, '5e3834'); p.put(r < 1.5, SEAM)
for k in range(4): piece(f'strip_belt_{k}', 32, 18, lambda p: belt(p, k / 4))
# ==== THE LOFT: what he wakes when he crows, what he spits, and the two gates ====
for x, f in ((159., 3), (170., 1), (181., 3)): hang('anvil', x - HW / 2, 42, -1); book['hammers'].append(dict(x=x, low=43.5, lift=15., falls=f, w=HW, h=3., sleeps=True))
def shutter(p): xx, yy = w.xx, w.yy; m = np.ones((w.H, w.W), bool); iron(p, m, 3, 7); p.put(m & (yy % 40 < 4), '4f4a55'); p.put(m & (yy % 40 == 0), 'a9afba'); p.put(m & (xx < 4), '4f4a55'); p.put(m & (xx == 0), 'a9afba'); p.put(m & (xx > w.W - 4), DARK); [p.put(np.hypot(xx - u, yy % 40 - 20) < 2.2, '8d5c48') for u in (8, w.W - 9)]; t = yy >= w.H - 8; p.put(t, '1c1014'); p.put(t & ((xx + yy) % 12 < 6), 'c9a23a'); p.put(yy == w.H - 1, HOT)
piece('shutter', 28, 23 * D, shutter); piece('shutter_low', 28, int(3.5 * D), shutter)
def ember(p): xx, yy = w.xx, w.yy; [p.put(np.hypot(xx - 7.5 + a, yy - 7.5 + a) < r_, c) for r_, a, c in ((7.4, 0, '1c1014'), (6.4, 0, 'c4401c'), (5, .3, 'f08a2c'), (3.2, .8, 'ffc45a'), (1.6, 1, 'fff3cc'))]; p.put((np.hypot(xx - 7.5, yy - 7.5) < 6.4) & (noise(5, 2, 4) > .66), '5a1c14')
piece('ember', 16, 16, ember)
def flame(p, k, hs):                                      # a small fire on iron: white inside, dark red outside, never without its rim
    g = (.86, 1., .92)[k]
    for a, h, c in hs: h_ = h * g; z = (k - 1) * 2.5; p.poly(curve([(w.W / 2 + a - 5, w.H - 1), (w.W / 2 + a - 4, w.H - 1 - h_ * .5), (w.W / 2 + a + z, w.H - 1 - h_), (w.W / 2 + a + 4, w.H - 1 - h_ * .45), (w.W / 2 + a + 5, w.H - 1)]).tolist(), c)
    m = p.m.copy(); p.put((off(~m, 1) | off(~m, -1) | off(~m, 0, 1) | off(~m, 0, -1)) & False, '1c1014'); r_ = m & (off(m, 1) | off(m, 0, 1) | off(m, 0, -1)); p.put(r_, '6a1c12')
for k in range(3): piece(f'floor_fire_{k}', 40, 34, lambda p: flame(p, k, ((-11, 15, 'c4401c'), (-5, 25, 'c4401c'), (2, 31, 'c4401c'), (9, 21, 'c4401c'), (-4, 18, 'f08a2c'), (3, 24, 'f08a2c'), (8, 13, 'f08a2c'), (-1, 13, 'ffc45a'), (4, 15, 'ffc45a'), (2, 9, 'fff3cc'))))
for k in range(3): piece(f'floor_burn_{k}', 48, 30, lambda p: flame(p, k, ((-15, 11, 'c4401c'), (-8, 20, 'c4401c'), (0, 27, 'c4401c'), (8, 19, 'c4401c'), (15, 12, 'c4401c'), (-6, 13, 'f08a2c'), (2, 19, 'f08a2c'), (9, 12, 'f08a2c'), (-2, 11, 'ffc45a'), (4, 11, 'ffc45a'), (1, 7, 'fff3cc'))))
book['waker'] = dict(left=151.2, right=191.4, floor=42., at=178., x=170., y=49.5)
for a, y, L, v in BELTS: book['belts'].append(dict(x=a, y=y, wide=L, speed=v))

# ==== FIRE: the great furnace in the boiler room and the small one in the loft. He is always seen against it ====
def furnace(R):
    def f(p, t):
        xx, yy = w.xx, w.yy; s = w.W / 2 - .5; r = np.hypot(xx - s, yy - s); p.put(r < R + 13, IRON); p.put(r < R + 9, '4d2a28'); p.put(np.abs(r - R - 12) < 1.2, LINE); p.put((np.abs(r - R - 11) < 1.4) & (yy > s + 6), HOT); q = r < R; n = noise(26, 2, 7, w.W, w.H * 2); n = np.roll(n, -int(t * w.H * 2), 0)[:w.H] if t else n[:w.H]; n2 = noise(26, 2, 7, w.W, w.H * 2); h = np.clip((yy - s + R) / (2. * R) + (n - .5) * .55, 0, 1)
        [p.put(q & (h >= a), c) for a, c in ((0, '7a2416'), (.24, 'a83a18'), (.46, 'd8601e'), (.68, 'f08a2c'), (.88, 'ffc45a'))]; b = int(R / 3.2); k = (xx - s + b / 2) % b; p.put(q & (k < 6), '1f0e11'); p.put(q & (k == 5), 'c4502a'); p.put(q & (np.abs(yy - s) < 4), '1f0e11'); [p.put(np.hypot(xx - s - (R + 6) * np.cos(j), yy - s - (R + 6) * np.sin(j)) < 2.6, '8d5c48') for j in np.arange(0, 6.28, .393)]
    return f
frames('furnace', 6, 300, 300, furnace(132)); book['fires'].append(dict(name='furnace', count=6, x=64.5, y=13.6, order=-6)); frames('oven', 6, 170, 170, furnace(68)); book['fires'].append(dict(name='oven', count=6, x=170., y=53., order=-7)); book['fires'].append(dict(name='oven', count=6, x=66., y=50., order=-8))
def shine(p):                                             # what the fire throws on the floor in front of it
    xx, yy = w.xx, w.yy; [p.put(np.abs(xx - w.W / 2) < a - yy * b, c) for a, b, c in ((w.W / 2, 3., '5a2a1c'), (w.W / 2 - 30, 5., '8a4522'), (w.W / 2 - 66, 8., 'c4702e'))]
piece('fire_floor', 300, 6, shine); hang('fire_floor', 64.5 - 150 / D, F - .25, -2)
# a lamp over the way in, chains, a sign with a hand on it, valves
def valve(p): xx, yy = w.xx, w.yy; v = np.hypot(xx - 14, yy - 14); p.put((v < 14) & (v > 10), 'a8402c'); p.put((v < 14) & (v > 12.4) & (yy < 12), 'e0785a'); p.put((v < 11) & ((np.abs(xx - 14) < 1.6) | (np.abs(yy - 14) < 1.6)), '8a3324'); p.put(v < 3, 'e0785a')
piece('valve', 29, 29, valve)
for x, y in ((201.6, 12.6), (127.2, 30), (86.8, 50), (51, 30.8), (132.4, 44.6)): hang('valve', x, y, -6)
def chain(p): xx, yy = w.xx, w.yy; m = (np.abs(xx - 3) < 3) & (yy % 9 < 7) & ~((np.abs(xx - 3) < 1.2) & (yy % 9 > 1) & (yy % 9 < 5)); p.put(m, '5a3834'); p.put(m & (xx < 2), '8d5c48')
piece('chain', 7, 16 * D, chain)
for x, y in ((139, 37), (147, 37), (188.4, 36), (72, 37), (84.4, 37), (18, 64), (30, 64), (98, 64), (107, 64)): hang('chain', x, y, -5)
def steamer(p): xx, yy = w.xx, w.yy; m = p.poly([(2, w.H), (4, 10), (0, 0), (27, 0), (23, 10), (25, w.H)], '4d2a28'); p.put(m & (xx > 18), IRON); p.put(yy < 3, '8d5c48')
piece('vent', 28, 26, steamer)
for x, y in ((190.4, F + 1.6), (122.6, F + 1.6), (24, F + 1.6), (100.6, 40.6)): y < 30 and hang('vent', x, y, -2)

# ==== WAYS, ROOMS, THINGS ====
book['throats'] = [dict(picture='Street_Engine', at=[240., 11.], above=11.5, way=[1, 0], id='Cinder_1', to='Street', target='Mire_3', enter=[209., 9.1], reach=0.),
    dict(picture='Engine_Sky', at=[258., 82.], above=11.5, way=[1, 0], id='Cinder_3', to='Sky', target='Spires_1', enter=[224., 80.1], reach=0.)]
book['doors'] = []
book['rooms'] = [dict(name='The Engine', at=[0, 0, 240, 96], view=[2, -.5, 240, 94]), dict(name='Out of the harbour', at=[240, -2, 274, 24], view=[2, -.5, 274, 94]), dict(name='Up to the sky', at=[240, 70, 296, 96], view=[2, -.5, 292, 94])]; book['edge'] = [2, -.5, 292, 94]
import props; props.add(piece)
book['things'] = [dict(kind='rest', id='engine_gate', what='The Engine', x=202., y=F), dict(kind='rest', id='engine_boiler', what='The Boilers', x=78., y=22.), dict(kind='prize', id='cinder_vault_strength', what='strength|Assets/Data/Strengths/StrengthUpgrade.asset', x=49.5, y=23.)]
book['things'] += [dict(kind='smith', id='smith', x=70.2, y=22.), dict(kind='prize', id='engine_fists', what='good|Assets/Data/Weapons/Cinder Fists.asset', x=129., y=50.5)]
for i, (what, x, y) in enumerate((('Press', 133., F), ('Stoker', 146.5, 22.), ('Press', 173., 22.), ('Stoker', 72., F), ('Pipe Bat', 55., 42.1), ('Pipe Bat', 78., 47.1), ('Pipe Bat', 104., 42.6), ('Pipe Bat', 130., 47.6), ('Stoker', 84., 39.), ('Stoker', 140., 39.), ('Press', 173., F), ('Stoker', 153., F), ('Press', 41., F), ('Pipe Bat', 48.5, 42.1), ('Pipe Bat', 98., 42.6), ('Stoker', 52., 39.))): book['things'].append(dict(kind='foe', id=f'engine_foe_{i}', what='Enemies/Engine/' + what, x=x, y=y))
for i, (x, y) in enumerate(((171., 22.), (200., 22.), (30., F), (103., 23.4), (90., 39.), (145., 39.), (222., 78.))): book['things'].append(dict(kind='money', id=f'engine_money_{i}', what='', x=x, y=y))
def axle(p): xx, yy = w.xx, w.yy; m = np.ones((w.H, w.W), bool); p.put(m, '3a2226'); rim(p, m); brass(p, m); [p.put(np.hypot(xx - u, yy - v) < 2.4, '8d5c48') for u in (7, w.W - 8) for v in (12, w.H - 9)]
piece('axle', 72, 46, axle); hang('axle', WHEEL[0] - 2.25, 23.4, -3); stand('axle', [(WHEEL[0] - 2.25, 23.4), (WHEEL[0] + 2.25, 23.4)])

if __name__ == '__main__':
    json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Engine.json'), 'w'), indent=0)
    im = Image.new('RGBA', ((BOX[2] - BOX[0]) * D, (BOX[3] - BOX[1]) * D), (58, 24, 27, 255))
    def lay(q, x, y): q = q.crop((max(0, -int(x)), max(0, -int(y)), q.width, q.height)); im.alpha_composite(q, (max(0, int(x)), max(0, int(y)))) if x < im.width and y < im.height and q.width > 0 and q.height > 0 else None
    for i in range(7):
        for r in range(4): lay(art['back_0'], i * 640, r * 480)
    for i in range(4): lay(art['back_1'], i * 1280, im.height - 700); lay(art['back_2'], i * 1792, im.height - 640)
    todo = [(q['order'], art[q['file']], q['at'][0] * D, (BOX[3] - q['at'][1]) * D - art[q['file']].height) for q in book['pieces']]
    for g in book['wheels'] + book['fires']: a = art[g['name'] + '_0']; todo.append((g['order'], a, g['x'] * D - a.width / 2, (BOX[3] - g['y']) * D - a.height / 2))
    for i in range(16): a = (i + .3) * np.pi / 8; todo.append((-3, art['step'], (WHEEL[0] + 14 * np.cos(a)) * D - 29, (BOX[3] - WHEEL[1] - 14 * np.sin(a)) * D))
    for i, h in enumerate(book['hammers']): todo.append((0, art['hammer'], h['x'] * D - 40, (BOX[3] - h['low'] + 1.5 - (0, 6, 10, 15., 15., 0)[i]) * D - art['hammer'].height))
    for i, r in enumerate(book['rams']):
        if r['throws']: todo.append((-2, art['ram_up'], r['x'] * D - 30, (BOX[3] - r['y'] - 2.5) * D))
        else: a = art['ram_side'] if r['way'][0] > 0 else art['ram_side'].transpose(Image.FLIP_LEFT_RIGHT); o = 6.3 if i % 4 < 2 else -.7; todo.append((-4, a, (r['x'] + o) * D - a.width + 36 if r['way'][0] > 0 else (r['x'] - o) * D - 36, (BOX[3] - r['y']) * D))
    for b in book['belts']:
        for k in range(int(b['wide'] / 2)): todo.append((-2, art['strip_belt_0'], (b['x'] + k * 2) * D, (BOX[3] - b['y']) * D))
    for t in sorted(todo, key=lambda t: t[0]): lay(*t[1:])
    im.convert('RGB').save(os.path.join(ROOT, 'Temp', 'places', 'Engine.png')); im.convert('RGB').resize((im.width // 2, im.height // 2), Image.BILINEAR).save(os.path.join(ROOT, 'Temp', 'places', 'Engine_half.png'))
    print(len(art), 'pieces', len(book['pieces']), 'hung', len(book['solids']), 'solid', im.size)
