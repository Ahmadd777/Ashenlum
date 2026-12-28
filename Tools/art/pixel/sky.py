# The tied-down sky, drawn and described in one go. Towers in pieces that would fly away if nobody had chained them. Units: 1 = 16 dots, y goes up in the world and down in a picture.
#   py -3 Tools/art/pixel/sky.py     -> Assets/Sprites/Pixel/Places/Sky, place_Sky.json, Temp/places/Sky.png       then in Unity: Ashenlum > Places > The tied-down sky
# He comes out of the engine at the lower left. Wings, a road of wind, a stone that flies up with him, the yard, the wind that turns, up, the nest, and from there down again or into the book.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import worlds as w
from worlds import Pic, noise, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Sky'); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(ROOT, 'Temp', 'places'), exist_ok=True)
D = 16; BOX = (0, 0, 236, 116); art = {}; F = 12.
LOW, MID, LIGHT, SEAM, CREAM, HOLE = '454560', '625f74', '7d7888', '2b2c44', 'e8d8b0', '10162c'; WOOD, WOODL = '4a2c28', '9c6a4a'; RED, REDD = 'a3252f', '64182a'
book = dict(box=BOX, start=[60., 14.1], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[], seeds=[], throats=[], ins=[], streams=[], tied=[])
def keep(name, a): a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def save(name, p, clear=True): keep(name, np.dstack([p.a, np.where(p.m, 255, 0).astype('u1') if clear else np.full(p.m.shape, 255, 'u1')]))
def piece(name, W, H, fn): w.size(int(W), int(H)); p = Pic(); fn(p); save(name, p)
def hang(name, x, y, order, anchor=(0, 0), follow=0.): h = art[name].height; book['pieces'].append(dict(file=name, at=[x - anchor[0] / D, y - (h - anchor[1]) / D], order=order, follow=follow))
def stand(name, pts, through=True, closed=False): book['solids'].append(dict(name=name, line=[round(float(v), 4) for q in pts for v in q], through=through, closed=closed))
def back(name, W, H, follow, fn, clear=True): w.size(W, H); p = Pic(); fn(p); save(name, p, clear); book['back'].append(dict(name=name, set='', follow=follow, w=W, h=H))
def off(m, dy, dx=0): return m & ~np.pad(m, ((max(dy, 0), max(-dy, 0)), (max(dx, 0), max(-dx, 0))))[max(-dy, 0):max(-dy, 0) + m.shape[0], max(-dx, 0):max(-dx, 0) + m.shape[1]]

# ==== THE AIR: a low sun behind everything ====
SUN = (440, 380)
def dusk(p):
    xx, yy = w.xx, w.yy; n = noise(110, 3, 6); d = np.hypot((xx - SUN[0]) / 1.3, yy - SUN[1]) / 420 + (n - .5) * .10
    [p.put(d < a, c) for a, c in ((9, '14233f'), (.95, '1b3155'), (.74, '26456f'), (.55, '3a6189'), (.38, '6289a3'), (.25, 'a3b7ae'), (.155, 'e6d9a8'))]; p.put(np.hypot(xx - SUN[0], yy - SUN[1]) < 27, 'fff3c4')
    r = np.random.default_rng(5); [p.put((np.abs(xx - a) + np.abs(yy - b) < 1.5) & (d > .8), '8fa3c0') for a, b in zip(r.integers(0, 640, 60), r.integers(0, 230, 60))]
    for y, a, b, h, c in ((120, 30, 300, 7, '1b3155'), (92, 380, 620, 5, '22395f'), (214, 0, 200, 6, '26456f'), (236, 420, 640, 5, '4d7898'), (300, 60, 320, 7, '34577f')): p.put((np.abs(yy - y + (xx - a) * .10 - 4 * np.sin(xx / 31. + y)) < h * np.clip(1 - np.abs(xx - (a + b) / 2) / ((b - a) / 2), 0, 1) ** .5), c)
back('back_0', 640, 600, 1., dusk, False)
def clouds(p, y0, amp, cs, sd, k=46, lo=14, hi=44, steps=(5, 15, 32)):            # a sea of round heads that runs on at both sides
    r = np.random.default_rng(sd); h = np.full((w.H, w.W), 1e9); X = np.arange(w.W)[None] * 1.; Y = w.yy
    for _ in range(int(k * w.W / 640)): x, q = r.integers(0, w.W), r.integers(lo, hi); y = y0 + r.integers(-amp, amp + 1) + 10; dx = np.abs(X - x); dx = np.minimum(dx, w.W - dx); h = np.minimum(h, np.hypot(dx, (Y - y) * 1.15) - q)
    m = (h < 0) | (Y > y0 + 14); t = np.concatenate([m, m, m], 1); t = np.pad(t, ((1, 0), (0, 0))); e = nd.distance_transform_edt(t)[1:, w.W:2 * w.W]; [p.put(m & (e > a), c) for a, c in zip((0,) + steps, cs)]
FARS = dict(low='294368', mid='34547c', light='41658c', seam='22395f', rim='6f91ae', hole='1b2f50')
def slab(p, cx, cy, W, H, t, sd, c, win=(), roof=0, brick=8, jag=1., door=()):    # a piece of a tower. cx, cy: the middle of its top; t: how far the wind has tipped it
    xx, yy = w.xx, w.yy; C, S = np.cos(t), np.sin(t); u = (xx - cx) * C + (yy - cy) * S; v = -(xx - cx) * S + (yy - cy) * C; k = brick / 8.; r_ = np.random.default_rng(sd)
    cut = np.repeat(r_.integers(-3, 3, 200), int(2 * brick))[np.clip(u + W, 0, 399 * brick).astype(int) % (400 * brick)]; under = H - 12 * jag + brick * cut * .8 * jag + H * .16 * jag * np.sin(u / W * 5 + sd) - np.clip(np.abs(u) / W * 2 - .62, 0, 1) * H * .5 * jag
    m = (np.abs(u) < W / 2) & (v >= 0) & (v < under); row = np.floor(v / brick); o = (row % 2) * brick; idn = r_.random((160, 200))[row.astype(int) % 160, np.floor((u + 1600 + o) / (2 * brick)).astype(int) % 200]
    p.put(m, c['mid']); p.put(m & (idn > .8), c['light']); p.put(m & (idn < .18), c['low']); s = m & (u > W * .24) & (idn < .74); p.put(s, c['low']); p.put(m & (v > H * .62) & (idn < .55), c['low']); joint = m & ((v % brick < 1) | ((u + 1600 + o) % (2 * brick) < 1)); p.put(joint, c['seam']); g = m & (idn > .8) & (v % brick >= 1) & (v % brick < 2) & ~joint & (u < W * .24); p.put(g, c['rim'] if brick < 12 else 'a09a9c')
    low = m & (v > under - 3); p.put(low, c['seam']); p.put(m & (u < -W / 2 + 3), c['rim'])
    for a, b in win: q = np.hypot(u - a, np.minimum(v - b, 0)); p.put(m & (q < 6.5 * k) & (v < b + 16 * k), c['rim']); p.put(m & (q < 4.8 * k) & (v < b + 14.5 * k), c['hole'])
    for a, b, x2, y2 in door: q = np.hypot(np.maximum(np.abs(u - a) - 0, 0), np.minimum(v - b, 0)); p.put(m & (q < x2 + 4) & (v < b + y2 + 2), c['seam']); p.put(m & (q < x2) & (v < b + y2), c['hole'])
    if roof: q = (v < -5) & (v > -5 - roof) & (np.abs(u) < (W / 2 + 6) * (1 + (v + 5) / roof)); p.put(q, '3a4a70'); p.put(q & (u > 2), '2d3d62'); p.put(q & (np.floor(v / 5) % 2 == 0) & (u < 2), '4a5a80')
    return m, u, v
def link(p, a, b, c=('2c3550', '8fa3c0'), k=1.):
    xx, yy = w.xx, w.yy; a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); d = (b - a) / L; u = (xx - a[0]) * d[0] + (yy - a[1]) * d[1]; v = -(xx - a[0]) * d[1] + (yy - a[1]) * d[0]; q = u % (12 * k); on = (u >= 0) & (u <= L); e = np.hypot((q - 4 * k) / (4.6 * k), v / (2.9 * k)); p.put(on & (e < 1.05) & (e > .45), c[0]); p.put(on & (np.abs(q - 10 * k) < 3 * k) & (np.abs(v) < 1.1 * k), c[0]); p.put(on & (e < 1.05) & (e > .62) & (v < -1), c[1])
def fars(p):
    for x, y, W, H, sd, ro in ((90, 300, 26, 60, 4, 24), (330, 210, 22, 46, 5, 0), (470, 330, 30, 66, 6, 26), (700, 250, 24, 52, 9, 0), (860, 360, 34, 80, 7, 28), (1010, 200, 26, 54, 8, 24), (1180, 300, 30, 60, 11, 0)):
        for X in (x - w.W, x, x + w.W): X > -260 and X < w.W + 260 and (link(p, (X, y + H - 8), (X - 150, y + H + 240), ('22395f', '4a6a8e'), .6), slab(p, X, y, W, H, .16, sd, FARS, roof=ro))
    clouds(p, 520, 10, ('c9b79c', '7f86a0', '56648a', '3d5078'), 3)
back('back_1', 1280, 640, .8, fars)
NEARS = dict(low='2f3f62', mid='3b4d72', light='4a5d83', seam='253456', rim='8fa0b4', hole='182644')
def nears(p):
    for x, y, W, H, sd, ro in ((160, 330, 58, 110, 14, 40), (520, 220, 44, 80, 15, 0), (900, 380, 70, 120, 16, 0), (1240, 260, 52, 104, 17, 38), (1610, 340, 60, 96, 18, 0)):
        for X in (x - w.W, x, x + w.W): X > -360 and X < w.W + 360 and (link(p, (X, y + H - 14), (X - 210, y + H + 330), ('253456', '5f7694'), 1.), slab(p, X, y, W, H, .13, sd, NEARS, win=((-W * .2, 24), (W * .12, 46)), roof=ro))
    clouds(p, 640, 12, ('b9ab9c', '646c8e', '48547a', '333f64'), 8, lo=20, hi=58)
back('back_2', 1792, 760, .6, nears)
book['drift'] = [dict(colour='e8d8b0', count=16, x=1.6, y=-.3, size=1), dict(colour='8d8796', count=12, x=1.1, y=.25, size=2)]

# ==== STONE ====
ST = dict(low=LOW, mid=MID, light=LIGHT, seam=SEAM, rim='b9ab98', hole=HOLE)
def island(name, x0, x1, top, H, sd, t=0., win=(), door=(), order=-3, solid=True, extra=None, roofed=False):       # top: how high its middle is. t: leaning, up on the left when positive
    W = (x1 - x0) * D; m_ = 34; dy = int(abs(np.tan(t)) * W / 2) + 26; P = (int(W) + 2 * m_, int(H * D) + dy + 26)
    def f(p):
        cx, cy = P[0] / 2., float(dy); m, u, v = slab(p, cx, cy, W / np.cos(t), H * D, t, sd, ST, win, 0, 12, 1., door); extra and extra(p, u, v, m)
        # what carries him: a cream edge, cracked, a little wider than the wall
        g = (np.abs(u) < W / 2 / np.cos(t) + 5) & (v >= 0) & (v < 9); r_ = np.random.default_rng(sd + 50); chip = np.repeat(r_.random(300), 9)[np.clip(u + W, 0, 2699).astype(int)]; p.put(g, LIGHT); p.put(g & (v < 3), CREAM); p.put(g & (v >= 3) & (v < 4), 'a89a86'); p.put(g & (v >= 7), SEAM); p.put(g & (v >= 3) & (((u + 1600) % 34) < 1), SEAM); p.put(g & (v < 3) & (chip < .10), 'a89a86')
    piece(name, *P, f); hang(name, (x0 + x1) / 2, top, order, (P[0] / 2., dy)); h = np.tan(t) * (x1 - x0) / 2
    if solid: stand(name, [(x0 - .25, top + h), (x1 + .25, top - h), (x1 - .6, top - h - 1.6), (x0 + .6, top + h - 1.6)], False, True)
def mast(name, W, H, foot, a, b, tip, belly):                                     # a yard full of red and cream cloth
    def f(p): p.line([foot, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 4)], WOOD, 5); p.line([(foot[0] - 2, foot[1]), ((a[0] + b[0]) / 2 - 2, (a[1] + b[1]) / 2 - 4)], WOODL); keep_ = p.m.copy(); q0 = Pic(); q0.a = p.a.copy(); w.sail(p, a, b, tip, belly); ch = (p.a != q0.a).any(2); p.m = keep_ | p.m | ch
    piece(name, W, H, f)
mast('sail_big', 230, 250, (60, 249), (72, 18), (210, 64), (98, 190), (66, 22)); mast('sail_low', 170, 190, (30, 189), (36, 14), (150, 44), (58, 138), (48, 20))
def flag(p, L, k):
    xx, yy = w.xx, w.yy; mid = 10 + 3 * np.sin(xx / 9. + k * 2.1) * np.clip(xx / 20., 0, 1) + xx * .04; h = 7 - xx / L * 4; m = (np.abs(yy - mid) < h) & (xx < L - 5 * (np.abs(yy - mid) < h * .4)); p.put(m, RED); p.put(m & (yy > mid + 1), REDD); p.put(m & (np.abs(yy - mid + h - 1) < 1), 'd0444a')
for k in range(3): piece(f'flag_{k}', 46, 26, lambda p: flag(p, 44, k))
def pole(p): xx, yy = w.xx, w.yy; p.put(np.abs(xx - 2.5) < 2, WOOD); p.put(np.abs(xx - 1.5) < 1, WOODL); p.put(np.hypot(xx - 2.5, yy - 3) < 3, CREAM)
piece('pole', 6, 110, pole)
def sea(p, y0, sd, cs): clouds(p, y0, 8, cs, sd, 40, 16, 46)
piece('sea_back', 960, 190, lambda p: sea(p, 60, 21, ('d8c6a4', '7d7c98', '565f86', '3d4870'))); piece('sea_front', 960, 130, lambda p: sea(p, 58, 22, ('b9ab9c', '4f5678', '323b5e', '1d2645')))
for i in range(-1, 5): hang('sea_back', i * 60 - 12, 7.6, -9); hang('sea_front', i * 60, 4.4, 43)
def strip(p): link(p, (7.5, -4), (7.5, w.H + 12), ('2c3550', '8fa3c0'), 1.)
w.size(16, 12); piece('strip_chain', 16, 12, lambda p: link(p, (7.5, -48), (7.5, 60), ('2c3550', '8fa3c0'), 1.))
piece('chain_long', 240, 420, lambda p: link(p, (232, 6), (6, 414), ('2c3550', '8fa3c0'), 1.5)); piece('chain_far', 170, 300, lambda p: link(p, (164, 4), (4, 296), ('3a4668', '7f93b0'), 1.))
piece('chain_high', 700, 1200, lambda p: link(p, (692, 6), (6, 1194), ('2c3550', '8fa3c0'), 1.5)); piece('chain_high_far', 560, 1000, lambda p: link(p, (554, 4), (4, 996), ('34507a', '6f91ae'), 1.))
def moored(x, y, far=False):
    if y > 34: hang('chain_high_far' if far else 'chain_high', x, y, -8 if far else -5, (554, 4) if far else (692, 6)); return
    hang('chain_far' if far else 'chain_long', x, y, -5 if not far else -6, (164, 4) if far else (232, 6))

# ==== THE PLACE ====
# the tower he comes out of. It is the only one that still has a foot
def broken(p, u, v, m):
    xx, yy = w.xx, w.yy; n = noise(20, 2, 9); q = m & (np.hypot((u - 60) / 1.4, v - 66) < 30 + 12 * n); p.put(q, SEAM); q = m & (np.hypot((u - 60) / 1.4, v - 68) < 26 + 12 * n); p.put(q, HOLE); p.put(q & (v % 34 < 4), WOOD); p.put(q & (v % 34 == 0), WOODL)
island('gate', 49, 74, F, 16, 3, win=((-120, 60), (-70, 60)), extra=broken); stand('gate tower', [(-10, 0), (52, 0), (52, F), (-10, F)], False, True)
def tower_top(p):                                         # what stands over the mouth of the passage
    xx, yy = w.xx, w.yy; r_ = np.random.default_rng(3); st = np.repeat(r_.integers(0, 7, 60), 24)[:w.W] * 12; m = (yy > 26 + st[None] * .7 + np.clip(xx - w.W + 90, 0, 90) * .8) & (yy < w.H); c = ST; row = np.floor(yy / 12.); o = (row % 2) * 12; idn = r_.random((90, 120))[row.astype(int) % 90, ((xx + o) // 24).astype(int) % 120]; p.put(m, c['mid']); p.put(m & (idn > .8), c['light']); p.put(m & (idn < .2), c['low']); p.put(m & ((yy % 12 < 1) | ((xx + o) % 24 < 1)), c['seam']); t = off(m, 4); p.put(t, 'a89a86'); p.put(off(m, 3), CREAM); p.put(off(m, 0, -3), 'b9ab98'); p.put(off(m, -4), c['seam'])
    for x in range(60, w.W - 120, 150): q = np.hypot(xx - x, np.minimum(yy - 210, 0)); p.put(m & (q < 13) & (yy < 246), 'b9ab98'); p.put(m & (q < 10) & (yy < 243), HOLE)
piece('gate_top', 62 * D, 15.5 * D, tower_top); hang('gate_top', -10, 35.5, -3)
def tower_foot(p): xx, yy = w.xx, w.yy; r_ = np.random.default_rng(13); row = np.floor(yy / 12.); o = (row % 2) * 12; idn = r_.random((90, 120))[row.astype(int) % 90, ((xx + o) // 24).astype(int) % 120]; p.put(np.ones(xx.shape, bool), MID); p.put(idn > .8, LIGHT); p.put(idn < .3, LOW); p.put((yy % 12 < 1) | ((xx + o) % 24 < 1), SEAM)
piece('gate_foot', 60 * D, 12 * D, tower_foot); hang('gate_foot', -10, 6., -4)
# the front end of the passage picture lies at x 52, its roof at y 20
stand('gate roof', [(-10, 20), (52, 20), (52, 27.2), (46, 29.6), (30, 30), (-10, 30)], False, True)
hang('sail_low', 70.6, F - .2, -7, (30, 189))
island('wing_stone', 82, 95, 14., 6.5, 5, .03, win=((10, 40),)); moored(87, 9.4); moored(92.6, 10., True)
island('landing', 123, 142, 17., 9, 6, -.05, win=((-90, 46), (-40, 46)), door=((60, 64, 17, 40),)); moored(127, 10.6); moored(137, 10.4); hang('sail_big', 126.4, 17., -7, (60, 249))
island('yard', 155, 187, 38., 11, 7, 0., win=((-190, 50), (-150, 50), (150, 50), (190, 50)), door=((-40, 74, 22, 54), (40, 74, 22, 54))); moored(160, 29.4); moored(173, 28.6); moored(184, 30, True)
island('shelf', 99, 121, 52., 7, 8, -.06, win=((-110, 44), (100, 44))); moored(104, 46.4); moored(116, 46.6, True)
island('far_stone', 208, 224, 40., 9, 9, .07, win=((-50, 44), (20, 60))); moored(212, 33); moored(220, 33.4, True)
island('high_stone', 194, 220, 66., 8, 10, 0., win=((-120, 46), (120, 46)), door=((0, 60, 18, 40),)); moored(199, 59.6); moored(214, 59.4)
island('rest', 122, 147, 76., 9, 11, 0., win=((-130, 46), (130, 46)), door=((-30, 66, 18, 44),)); moored(128, 68.6); moored(141, 68.4, True); hang('sail_big', 143., 75.8, -7, (60, 249))
island('nest', 75, 115, 76., 10, 12, 0., win=((-250, 50), (-200, 50), (200, 50), (250, 50)), door=((-110, 70, 24, 54), (110, 70, 24, 54), (0, 84, 26, 40))); moored(80, 67.6); moored(94, 66.6); moored(109, 67.8)
island('last', 46, 66, 76., 8, 13, 0., win=((-90, 44), (-50, 44)), door=((60, 60, 18, 40),)); moored(50, 69); moored(61, 68.6)
island('dome_stone', 14, 34, 50., 7, 14, .05, win=((-80, 44),)); moored(19, 44); moored(30, 43.6, True); hang('sail_low', 30., 49.4, -7, (30, 189))

# what still stands on them: a stair that ends in the air, a leaning turret with its roof, an arch without a wall
def turret(p, H, sd, t, roof):
    m, u, v = slab(p, w.W / 2. + 6, 40., 60, H, t, sd, dict(ST, mid='545670', light='6b6c84', low='3d3f5a', rim='a09a9c'), ((-10, 30), (10, 74)), 0, 12, .5); q = (v < -2) & (v > -2 - roof) & (np.abs(u) < 37 * (1 + (v + 2) / roof)); p.put(q, '5a2a44'); p.put(q & (u > 3), '43213a'); p.put(q & (np.floor(v / 6) % 2 == 0) & (u < 3), '7a3a54'); p.put(q & (np.abs(u + 37 * (1 + (v + 2) / roof)) < 2), 'b86a70'); g = (np.abs(u) < 35) & (v >= -3) & (v < 4); p.put(g, '8a8494'); p.put(g & (v < -1), CREAM)
piece('turret_a', 110, 190, lambda p: turret(p, 150, 41, .07, 38)); piece('turret_b', 110, 150, lambda p: turret(p, 108, 42, -.08, 34)); piece('turret_c', 110, 220, lambda p: turret(p, 190, 43, .05, 0))
def archway(p):
    xx, yy = w.xx, w.yy; c = dict(ST, mid='545670', light='6b6c84', low='3d3f5a'); r_ = np.hypot(xx - 66, np.minimum(yy - 66, 0) * 1.); m = (r_ > 40) & (r_ < 58) & (yy > 8) & ~((xx > 92) & (yy < 60 - (xx - 92) * .6)); row = np.floor(yy / 12.); o = (row % 2) * 12; idn = np.random.default_rng(8).random((40, 40))[row.astype(int) % 40, ((xx + o) // 24).astype(int) % 40]; p.put(m, c['mid']); p.put(m & (idn > .75), c['light']); p.put(m & (idn < .25), c['low']); p.put(m & ((yy % 12 < 1) | ((xx + o) % 24 < 1)), SEAM); p.put(off(m, 2), CREAM); p.put(off(m, 0, 2), 'a09a9c')
piece('archway', 128, 130, archway)
def stair(p):
    xx, yy = w.xx, w.yy; n_ = np.floor(xx / 14.); m = (yy > w.H - 12 - n_ * 10) & (yy < w.H + 26 - n_ * 10 + 10 * np.sin(xx / 17.)) & (xx < 112); p.put(m, '545670'); p.put(m & (((yy % 12) < 1) | ((xx + (yy // 12 % 2) * 12) % 24 < 1)), SEAM); p.put(off(m, 3), 'a89a86'); p.put(off(m, 2), CREAM); p.put(off(m, 0, 1) | off(m, 0, -2), SEAM)
piece('stair', 114, 96, stair)
for n_, x, y, o in (('turret_a', 130.5, 17., -6), ('turret_b', 91.6, 14., -6), ('turret_c', 163.4, 38., -6), ('archway', 173.6, 38., -6), ('turret_b', 104., 52., -6), ('stair', 217., 40., -6), ('turret_a', 212.4, 40., -6), ('archway', 204., 66., -6), ('turret_c', 214.6, 66., -6), ('turret_a', 129.6, 76., -6), ('turret_c', 54., 76., -6), ('archway', 61., 76., -6), ('turret_a', 23.4, 50., -6), ('turret_c', 56., F, -6)): hang(n_, x, y - .3, o, (art[n_].width / 2, art[n_].height - 1))

# ==== STONES THAT FLY: struck, they go up with him ====
def flying(name, W, H, sd, win=()):
    P = (int(W * D) + 24, int(H * D) + 30)
    def f(p):
        cx = P[0] / 2.; m, u, v = slab(p, cx, 10., W * D, H * D, 0., sd, ST, win, 0, 12, .8); g = (np.abs(u) < W * D / 2 + 5) & (v >= 0) & (v < 9); p.put(g, LIGHT); p.put(g & (v < 3), 'ffe9b8'); p.put(g & (v >= 3) & (v < 4), 'c98f4a'); p.put(g & (v >= 7), SEAM); p.put(g & (v >= 3) & (((u + 1600) % 34) < 1), SEAM); p.put(m & (np.abs(v - H * D * .5) < 5), '3a3f58'); p.put(m & (np.abs(v - H * D * .5 + 3) < 1), '8fa3c0'); [p.put(m & (np.hypot(u - k, v - H * D * .5) < 2), '10162c') for k in np.arange(-W * 8 + 8, W * 8, 22)]
    piece(name, *P, f)
flying('stone_a', 8, 4.2, 30, ((-20, 22),)); flying('stone_b', 9, 5, 31, ((30, 26),))
def peg(p, shut):                                         # an iron post with a ring. The bolt through it is red, so that it is found
    xx, yy = w.xx, w.yy; m = (np.abs(xx - 9.5) < 4) & (yy > 6); p.put(m, '3a3f58'); p.put(m & (xx < 8), '8fa3c0'); p.put((np.abs(xx - 9.5) < 7) & (yy > w.H - 5), '2c3550'); p.put((np.abs(xx - 9.5) < 7) & (yy == w.H - 5), '8fa3c0'); r = np.hypot(xx - 9.5, yy - 7); p.put((r < 7) & (r > 3.6), '2c3550'); p.put((r < 7) & (r > 5.4) & (yy < 6), 'c3d0e0')
    if shut: b = (np.abs(yy - 16) < 2.6) & (np.abs(xx - 9.5) < 9); p.put(b, 'd8323a'); p.put(b & (yy < 15), 'ff7a6a')
    else: p.line([(4, 22), (0, 30)], 'd8323a', 3); p.put((np.abs(yy - 16) < 2) & (np.abs(xx - 9.5) < 3), HOLE)
piece('peg_shut', 20, 32, lambda p: peg(p, True)); piece('peg_open', 20, 32, lambda p: peg(p, False))
book['tied'] = [dict(name='stone_a', x=148.5, y=18., rise=21., wide=8., high=4.2, peg=2.4, foot=2.), dict(name='stone_b', x=153.5, y=66., rise=10.6, wide=9., high=5., peg=2.6, foot=2.)]

# ==== ROADS OF WIND ====
def wind(i, a, b, half, speed, turns=0., count=9, offset=0.):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = np.hypot(dx, dy)
    for j, n in enumerate((34, 58, 84)):
        x, y = dx / L * n, dy / L * n; nx, ny = -dy / L, dx / L; W_, H_ = int(abs(x)) + 14, int(abs(y)) + 14; x0, y0 = (7 if x >= 0 else W_ - 7), (H_ - 7 if y >= 0 else 7); bend = lambda k, o=0.: (x0 + x * k + nx * (2.6 * np.sin(k * 4.4 + j) + o), y0 - y * k - ny * (2.6 * np.sin(k * 4.4 + j) + o))
        def gust(p): q = [bend(k) for k in np.linspace(0, 1, 30)]; p.line(q, '8fb4c8'); p.line(q[7:26], 'd4e6ea', 2); p.line(q[13:24], 'ffffff'); j and p.line([bend(k, 4) for k in np.linspace(.3, .3 + .12 * j, 8)], 'a9c8d4')
        piece(f'wind_{i}_{j}', W_, H_, gust)
    book['streams'].append(dict(name=f'wind_{i}', x=a[0], y=a[1], to=[dx, dy], half=half, speed=speed, turns=turns, count=count, offset=offset))
wind(0, (95.5, 21.), (125., 26.), 3.2, 15., count=17); wind(1, (156., 44.), (120., 57.), 3.2, 15., count=20); wind(2, (188.5, 45.), (207., 45.), 3.2, 14., 4., 13); wind(3, (228., 38.), (228., 74.), 2.6, 16., count=18); wind(4, (193., 73.), (159., 71.), 3.2, 15., count=17); wind(5, (45., 66.), (26., 55.), 3., 12., count=11)
def vane(p, k):
    xx, yy = w.xx, w.yy; p.put((np.abs(xx - 20) < 1.6) & (yy > 18), WOOD); p.put((np.abs(xx - 19) < .7) & (yy > 18), WOODL); c, l = 'c98f4a', 'ffd890'
    if k == 1: m = np.hypot((xx - 20) / 4., (yy - 12) / 8.) < 1; p.put(m, c); p.put(m & (xx < 19), l); p.put(np.hypot(xx - 20, yy - 4) < 3, c); p.put((np.abs(xx - 20) < 1) & (yy < 3), 'd8323a')
    else: s = 1 if k == 0 else -1; X = lambda v: 20 + s * v; b = p.poly(curve([(X(-14), 4), (X(-8), 14), (X(2), 17), (X(9), 11), (X(11), 3), (X(7), 2), (X(3), 9), (X(-5), 8), (X(-10), 1), (X(-14), 4)]).tolist(), c); p.put(edge(b, 1), l); p.poly([(X(11), 3), (X(16), 5), (X(11), 7)], l); p.put(np.hypot(xx - X(8), yy - 1) < 2, 'd8323a'); p.line([(X(-16), 20), (X(16), 20)], WOOD)
for k in range(3): piece(f'vane_{k}', 41, 74, lambda p: vane(p, k))
book['vanes'] = [dict(x=185.6, y=38., stream=2)]

# ==== WHAT ITS CREATURES THROW AND HANG ON (sky_foes.py, SkyAssets) ====
IK = '0b0d1a'
def ringed(p): m = p.m.copy(); r = np.zeros_like(m); [r.__ior__(off(np.pad(m, 1), dy, dx)[1:-1, 1:-1] if False else np.roll(np.roll(m, dy, 0), dx, 1)) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]; p.put(r & ~m, IK)
def ironball(p): m = np.hypot(w.xx - 12.5, w.yy - 12.5) < 9.6; p.put(m, '2a3246'); p.put(np.hypot(w.xx - 11, w.yy - 11) < 7.2, '4c5870'); p.put(np.hypot(w.xx - 9.6, w.yy - 9.2) < 3.8, '93a5b8'); p.put(np.hypot(w.xx - 8.8, w.yy - 8) < 1.5, 'eef4f4'); [p.poly([(12.5 + 9 * np.cos(a) - 2.4 * np.sin(a), 12.5 + 9 * np.sin(a) + 2.4 * np.cos(a)), (12.5 + 9 * np.cos(a) + 2.4 * np.sin(a), 12.5 + 9 * np.sin(a) - 2.4 * np.cos(a)), (12.5 + 11.4 * np.cos(a), 12.5 + 11.4 * np.sin(a))], '93a5b8') for a in np.arange(.3, 6.2, 1.05)]; ringed(p)
piece('iron_ball', 26, 26, ironball)
def onelink(p): q = np.hypot((w.xx - 4.5) / 3.4, (w.yy - 4.5) / 2.7); p.put((q < 1.05) & (q > .42), '4c5870'); p.put((q < 1.05) & (q > .5) & (w.yy < 4), 'b4c4d4'); ringed(p)
piece('iron_link', 10, 10, onelink)
def cordpeg(p, k): p.line([(8, 16), (8 - k * 5, 4 + k * 3)], WOOD, 4); p.line([(7, 16), (7 - k * 5, 4 + k * 3)], WOODL); k or (p.put((np.abs(w.xx - 8) < 4) & (np.abs(w.yy - 7) < 1.8), RED), p.put((np.abs(w.xx - 8) < 4) & (w.yy == 5), 'e0525a')); ringed(p)
for k in range(2): piece(f'cord_peg_{k}', 17, 18, lambda p: cordpeg(p, k))
def badegg(p): m = np.hypot((w.xx - 7.5) / 5.2, (w.yy - 8.5) / (6.6 - .8 * (w.yy < 8))) < 1; p.put(m, 'e6d4a8'); p.put(m & (w.xx > 9), 'b39c78'); p.put(np.hypot(w.xx - 5.6, w.yy - 5.6) < 1.7, 'fffbe8'); [p.put(np.hypot(w.xx - a, w.yy - b) < r_, '7a1c2c') for a, b, r_ in ((8.5, 10.5, 1.5), (5, 10.5, 1), (10, 6.5, 1.1))]; ringed(p)
piece('egg', 16, 18, badegg); piece('egg_mark', 32, 6, lambda p: (p.put(np.hypot((w.xx - 15.5) / 14, (w.yy - 2.5) / 2.4) < 1, 'b52a34'), p.put(np.hypot((w.xx - 15.5) / 9, (w.yy - 2.5) / 1.2) < 1, 'ff8a6a')))
def burst(p, k):
    r_ = np.random.default_rng(3); g = w.H - 1; m = np.hypot((w.xx - 20) / (9 + k * 5), (w.yy - g) / (6 - k * 1.6)) < 1; p.put(m, '7a1c2c'); p.put(np.hypot((w.xx - 19) / (5 + k * 4), (w.yy - g) / (4 - k)) < 1, 'c4695e')
    for i in range(9): a = np.pi * (i + .5) / 9; d = (7, 13, 17)[k] * r_.uniform(.8, 1.1); x, y = 20 + d * np.cos(a), g - d * np.sin(a) * (1., .95, .6)[k]; p.poly([(x - 2.4, y), (x + .5, y - 2.6), (x + 2.4, y + 1)], ('fffbe8', 'e6d4a8', 'b39c78')[i % 3])
for k in range(3): piece(f'egg_burst_{k}', 40, 22, lambda p: burst(p, k))

# ==== THOSE WHO TRIED TO FLY ====
def flyer(p):                                             # he sits against the wall, his wings of cloth beside him
    xx, yy = w.xx, w.yy; B, BL, BD = 'd8cba8', 'f4ead0', '8d8070'; p.line(curve([(26, 52), (22, 40), (26, 28)]).tolist(), BD, 6); p.line(curve([(25, 52), (21, 40), (25, 28)]).tolist(), B, 3); [p.line(curve([(22, 32 + i * 5), (32, 31 + i * 5), (34, 36 + i * 5)]).tolist(), B, 2) for i in range(4)]; m = np.hypot((xx - 29) / 8., (yy - 20) / 7.) < 1; p.put(m, B); p.put(m & (yy < 17), BL); p.poly([(35, 19), (46, 25), (34, 26)], 'c98f4a'); p.put(np.hypot(xx - 31, yy - 20) < 2.6, HOLE); p.line([(27, 52), (40, 50), (52, 56)], B, 3); p.line([(26, 53), (38, 55), (48, 57)], BD, 3)
    q = p.poly([(18, 30), (2, 14), (0, 40), (4, 57), (20, 57)], '232f55'); p.put(q & ((xx + yy // 3) % 9 < 1), '141a36'); p.put(edge(q, 1) | edge(q, 0, 1), '6f91ae'); [p.line([(18, 30), e], WOODL) for e in ((2, 14), (0, 38), (5, 56))]
piece('flyer', 56, 58, flyer); hang('flyer', 83.6, 14.16, -1)
def hanged(p, k):                                         # caught and hung up to be seen
    xx, yy = w.xx, w.yy; link(p, (16, 0), (16, 46), ('2c3550', '8fa3c0'), .8); s = '2b2c44'; b = p.poly(curve([(16, 44), (9, 54), (8, 72), (15, 88), (22, 72), (23, 54), (16, 44)]).tolist(), s); p.put(np.hypot(xx - 14 - k, yy - 88) < 6, s); p.poly([(10 + k, 90), (5 + k, 99), (15 + k, 93)], '7d5a34'); wg = [p.poly([(16 + d * 5, 54), (16 + d * 15, 70 + k * 3), (16 + d * 12, 104), (16 + d * 6, 80)], '1d2645') for d in (-1, 1)]; [p.line([(16 + d * 5, 56), (16 + d * 12, 102)], '4a5a80') for d in (-1, 1)]
piece('hanged_0', 34, 108, lambda p: hanged(p, 0)); piece('hanged_1', 34, 108, lambda p: hanged(p, 1))
for i, (x, y) in enumerate(((132, 10.4), (164.6, 29.6), (178, 29.4), (106, 47.), (201, 59.8), (208, 59.4), (87, 67.4), (102, 67.2), (56, 69.4))): hang(f'hanged_{i % 2}', x, y, -4, (16, 0))
def nestheap(p, big):
    xx, yy = w.xx, w.yy; r = np.random.default_rng(4); W_ = w.W; h = w.H
    for i in range(90): x = r.normal(W_ / 2, W_ / 5.4); y = h - 2 - r.random() ** 1.5 * (h - 8) * np.exp(-((x - W_ / 2) / (W_ / 2.6)) ** 2); a = r.normal(0, .4); L = r.uniform(8, 20); p.line([(x - L * np.cos(a), y - L * np.sin(a)), (x + L * np.cos(a), y + L * np.sin(a))], ('3a2a2c', '5a3f36', '7d5a44', '9c7a58')[r.integers(0, 4)], int(r.integers(1, 3)))
piece('heap', 130, 34, lambda p: nestheap(p, True)); hang('heap', 79, 75.9, -2, (65, 33)); hang('heap', 111, 75.9, -2, (65, 33)); hang('heap', 140, 75.9, -2, (65, 33))
for x, y in ((153, F), (124, 17.4), (158.4, 38), (183, 38), (120, 51.4), (197, 66), (218, 65.4), (124.4, 76), (145.4, 76), (47.4, 76), (15.6, 50.3), (73, F)): x != 153 and hang('pole', x, y - .1, -5, (2, 109))
book['flags'] = [dict(x=x + .1, y=y + 6.1) for x, y in ((124, 17.4), (158.4, 38), (183, 38), (120, 51.4), (197, 66), (218, 65.4), (124.4, 76), (145.4, 76), (47.4, 76), (15.6, 50.3), (73, F))]
def windwall(p): xx, yy = w.xx, w.yy; r = np.random.default_rng(6); [p.line([(x, y), (x, y + L)], c, 2 if i % 3 == 1 else 1) for i, (x, y, L, c) in enumerate(zip(r.integers(1, w.W - 2, 60), r.integers(-30, w.H, 60), r.integers(30, 110, 60), ['b9d0dc', 'f2f6ee', '8fb0c4'] * 20))]
for k in range(3): piece(f'windwall_{k}', 30, 22 * D, lambda p: (windwall(p), setattr(p, 'a', np.roll(p.a, -k * 57, 0)), setattr(p, 'm', np.roll(p.m, -k * 57, 0))))
def level(p, n): q = [(3 + k * n, 7 + 2.4 * np.sin(k * 4.6 + n)) for k in np.linspace(0, 1, 30)]; p.line(q, '8fb4c8'); p.line(q[6:27], 'd4e6ea', 2); p.line(q[12:24], 'ffffff')
for j, n in enumerate((40, 70, 104)): piece(f'level_{j}', n + 6, 14, lambda p: level(p, n))
def rises(p, n): q = [(7 + 2.4 * np.sin(k * 4.6 + n), 3 + k * n) for k in np.linspace(0, 1, 30)]; p.line(q, '8fb4c8'); p.line(q[6:27], 'd4e6ea', 2); p.line(q[12:24], 'ffffff')
for j, n in enumerate((40, 70, 104)): piece(f'rise_{j}', 14, n + 6, lambda p: rises(p, n))
def grapnel(p):                                           # bites with its points down; the ring is where the chain ends
    I0, I1, I2, I3 = '2a3246', '4c5870', '93a5b8', 'eef4f4'; xx, yy = w.xx, w.yy; q = np.hypot(xx - 20, yy - 6); p.put((q < 5.4) & (q > 2.6), I1); p.put((q < 5.4) & (q > 2.6) & (yy < 5), I2); p.line([(20, 11), (20, 40)], I1, 6); p.line([(18, 11), (18, 38)], I2, 2)
    for d in (-1, 1): c = curve([(20, 39), (20 + d * 9, 41), (20 + d * 15, 33), (20 + d * 16, 25)]).tolist(); p.line(c, I0, 7); p.line(c, I1, 5); p.line([(x - 1, y - 1) for x, y in c], I2, 2); p.poly([(20 + d * 10, 28), (20 + d * 17, 15), (20 + d * 19.5, 29)], I2); p.line([(20 + d * 10, 28), (20 + d * 17, 15)], I3)
    p.poly([(15, 38), (25, 38), (20, 50)], I2); p.line([(15, 38), (20, 50)], I3); p.line([(10, 14), (30, 14)], I1, 4); p.line([(10, 13), (30, 13)], I2); ringed(p)
piece('grapnel', 42, 52, grapnel)
def galestone(p, k): r = np.random.default_rng(20 + k); n = 9; q = [(14 + (10 + r.uniform(-2.5, 2)) * np.cos(a), 13 + (8.6 + r.uniform(-2.5, 2)) * np.sin(a)) for a in np.arange(n) * 2 * np.pi / n]; m = p.poly(q, MID); p.put(m & (w.xx - 14 + (w.yy - 13) > 5), LOW); p.put(m & (w.xx - 14 + (w.yy - 13) < -6), LIGHT); p.line([(5, 14), (22, 12)], SEAM); p.line([(13 + k * 3, 5), (13 + k * 3, 13)], SEAM); p.put(edge(m, 1), 'e6d4a8'); ringed(p)
for k in range(2): piece(f'gale_stone_{k}', 28, 26, lambda p: galestone(p, k))
# what goes past when the nest rises
def puff(p, k): r = np.random.default_rng(40 + k); xs = np.linspace(26, w.W - 26, 9); R = [10 + 13 * np.sin((i + .6) / 9.2 * np.pi) + r.uniform(-3, 3) for i in range(9)]; ms = [np.any([np.hypot(w.xx - x, (w.yy - 40 - o) / .8) < q - o * .6 for x, q in zip(xs, R)], 0) & (w.yy < 48) for o in (0, 6, 13)]; [p.put(m, c) for m, c in zip(ms, ('a9b6b8', '7f93ac', '647a9c'))]
for k in range(2): piece(f'puff_{k}', 230 - 60 * k, 60, lambda p: puff(p, k))
for k, (W_, H_, ro) in enumerate(((46, 92, 34), (38, 70, 0), (58, 104, 0))): piece(f'pass_{k}', 130, 200, lambda p: (link(p, (66, 40 + H_), (58 - k * 8, 198), ('253456', '5f7694'), 1.), slab(p, 66, 44, W_, H_, .16 - .14 * k, 50 + k, NEARS, win=((-W_ * .2, 24), (W_ * .12, 46)), roof=ro)))
piece('loose_chain', 40, 240, lambda p: [link(p, a, b, ('2c3550', '8fa3c0'), 1.) for a, b in (((20, 2), (24, 80)), ((24, 80), (17, 160)), ((17, 160), (22, 236)))])
# her nest: a ring of broken masts and stolen sails, and three eggs that were never let out of their chains
def nestback(p):
    xx, yy = w.xx, w.yy; W_, H_ = w.W, w.H; r = np.random.default_rng(9); rim = lambda x: H_ - 34 - 92 * np.abs((x - W_ / 2) / (W_ / 2)) ** 1.7
    m = yy > rim(xx) + 6 * np.sin(xx / 13.) ; p.put(m, '1f2747')
    for i in range(330):
        x = r.uniform(-10, W_ + 10); d = r.random(); y = rim(np.clip(x, 0, W_)) + d * (H_ - rim(np.clip(x, 0, W_))); a = np.arctan((rim(x + 8) - rim(x - 8)) / 16.) + r.normal(0, .34); L = r.uniform(18, 52); c = (('2a3156', '34305a', '3d3a5e') if d > .35 else ('4a4468', '5d4f66', '775e62'))[r.integers(0, 3)]; t_ = int(r.integers(2, 6)); A, B = (x - L * np.cos(a), y - L * np.sin(a)), (x + L * np.cos(a), y + L * np.sin(a)); p.line([A, B], '1a2040', t_ + 2); p.line([A, B], c, t_); t_ > 2 and d < .5 and p.line([(A[0], A[1] - t_ / 2. + 1), (B[0], B[1] - t_ / 2. + 1)], ('9b8478', '6d6078')[int(d > .2)])
    for x0, s_ in ((54, 1), (W_ - 54, -1)):               # a sail caught in it at each end
        q = p.poly(curve([(x0, 6), (x0 + s_ * 46, 40), (x0 + s_ * 84, 104), (x0 + s_ * 30, 92), (x0 - s_ * 14, 112), (x0, 6)]).tolist(), '7a2338'); u = (xx - x0) * s_ - (yy - 6) * .55; p.put(q & (np.floor(u / 17) % 2 == 0), 'a89a94'); sh = yy > 66 + (xx - x0) * s_ * .34 + 3 * np.sin(xx / 7.); p.put(q & sh, '4a1c38'); p.put(q & sh & (np.floor(u / 17) % 2 == 0), '6d6880'); [p.poly([(x0 + s_ * a, b), (x0 + s_ * (a + 9), b + 14), (x0 + s_ * (a - 3), b + 12)], '27497a') for a, b in ((14, 34), (36, 62))]; p.line([(x0 - s_ * 4, 0), (x0 - s_ * 10, H_)], '1a2040', 8); p.line([(x0 - s_ * 4, 0), (x0 - s_ * 10, H_)], '5d4f66', 5); p.line([(x0 - s_ * 4 - 2, 0), (x0 - s_ * 10 - 2, H_)], '9b8478')
    for x, k_, R in ((W_ * .33, 0, 23), (W_ * .5, 1, 28), (W_ * .665, 2, 21)):
        cy = H_ - R * 1.1; e = np.hypot((xx - x) / R, (yy - cy) / (R * (1.36 - .14 * (yy > cy)))) < 1; j = 5 * np.abs(((xx - x + 40) / 7.) % 2 - 1) - 3; op = e & (yy < cy - R * .35 + j); shell = e & ~op; p.put(e, '151b38'); p.put(shell, '7d8098'); p.put(shell & (xx > x + R * .3), '585f80'); p.put(shell & (xx < x - R * .45), 'a3a0a6'); p.put(edge(shell, 1) & (xx < x + R * .3), 'c9c0b6'); [p.put(shell & (np.hypot(xx - x - a * R, yy - cy - b * R) < q), '5f5474') for a, b, q in ((-.4, .5, 3.4), (.2, .2, 2.4), (.45, .7, 3.8), (-.1, .85, 2.6))]
        link(p, (x - R - 5, cy + R * .1), (x + R + 5, cy + R * .55), ('1a2040', '7f93b4'), .9); link(p, (x + R + 4, cy - R * .1), (x - R - 5, cy + R * .9), ('1a2040', '7f93b4'), .9)
piece('nest_back', 41 * D, 11 * D, nestback); hang('nest_back', 74.5, 76.1, -8, (0, 11 * D))
book['mother'] = dict(left=75., right=115., floor=76., at=86., x=95., y=83.6, high=104.)

# ==== WAYS, ROOMS, THINGS ====
book['deep'] = [-12.2, -6, 250, 3.]; book['deeps'] = [dict(at=[-66, -10, -35, 22]), dict(at=[-23, -10, -12.2, 22])]
piece('hauled', 110, 190, lambda p: turret(p, 150, 44, .03, 38)); hang('hauled', -21.4, 36.6, -5, (58, 184)); piece('taut', 16, 10 * D, lambda p: link(p, (8, 0), (8, w.H), ('2c3550', '9db0c6'), 1.15)); hang('taut', -21.4, 38.4, -6, (8, 0))
wind(6, (12., 56.), (-24., 52.), 3.2, 15., 4.2, 16); wind(7, (-29., -14.), (-29., 73.), 4.4, 17., count=30)
[stand(f'cloud {x}', [(x, 20.), (x, -16.)], False) for x in (-34.8, -23.2)]
piece('corner', 116, 40 * D, lambda p: slab(p, 58, 12, 96, 40 * D, 0., 77, ST, win=((-14, 60), (14, 150)))); hang('corner', -14, 37.6, -2)
book['throats'] = [dict(picture='Engine_Sky', at=[26., 16.], above=11.5, way=[-1, 0], id='Spires_1', to='Engine', target='Cinder_3', enter=[57., 14.1], reach=0.), dict(picture='Sky_Glass', at=[-29., 8.], above=22., way=[0, -1], id='Spires_3', to='Glass', target='Right_4', enter=[19., 51.4], reach=26., dark=36.), dict(picture='Sky_Book', at=[16., 80.], above=11.5, way=[-1, 0], id='Spires_2', to='Book', target='Archive_1', enter=[51., 76.1], reach=0.)]
# ==== THE HANGING SHELF ====   the way on goes through a row of books. The passage picture holds their middle, these are their tops
import tomes
piece('tome_tops', 52 * D, 6 * D, tomes.tops); hang('tome_tops', -10, 97.5, 0)
piece('shelf_chain', 26, 46 * D, lambda p: link(p, (13, -8), (13, 46 * D + 8), ('2c2434', '8f8494'), 1.4)); hang('shelf_chain', 41.5, 116, -5, (13, 0)); hang('shelf_chain', -4.6, 116, -5, (13, 0))
stand('floor of the books', [(-12, 76), (39.6, 76), (39.6, 70.8), (42.4, 70.8), (42.4, 69.2), (-12, 69.2)], False, True)
for l_, W_, t_, *_ in tomes.TOMES: stand(f'book {l_}', [(16 + l_, 80 + t_), (16 + l_ + W_, 80 + t_), (16 + l_ + W_, 83.7), (16 + l_, 83.7)], False, True)
# ==== THE NEEDLE ====   (Docs/regions/Swift.md) over the highest stone, on nobody's way: a tower that goes up out of the picture, one red feather, one sign
island('needle_stone', 202, 222, 90., 7, 14, 0., win=((-90, 44), (90, 44)), door=()); wind(8, (199.3, 67.), (199.3, 94.), 2.6, 16., count=14)
def needle(p):
    x, y = w.xx, w.yy; r = np.random.default_rng(21); half = 40 + 16 * (y / w.H) ** 2.2; c = w.W / 2; row = np.floor(y / 11.).astype(int); off = (row % 2) * 12; tone = r.random((60, 20))[np.clip(row, 0, 59), ((x + off) // 24).astype(int) % 20]; m = np.abs(x - c) < half + 2 * np.sin(y / 9.)
    p.put(m, '3d3b58'); p.put(m & (tone > .6), '4c4a68'); p.put(m & (tone < .2), '302d48'); p.put(m & ((y % 11 < 1) | ((x + off) % 24 < 1)), '221f36'); p.put(m & (x > c + half * .45), '2c2a44'); p.put(m & (x > c + half * .8), '221f36'); p.put(m & (x < c - half + 4), '7674a0')
    h = w.H; d = np.hypot((x - c) / 22., np.minimum(0, y - h + 40) / 24.) < 1; p.put(d, '8e8cae'); d = np.hypot((x - c) / 17., np.minimum(0, y - h + 40) / 19.) < 1; p.put(d, '0d0b16'); p.put(d & (y > h - 14), '3a1626'); p.put(d & (y > h - 5), '7a1c2c')
    for yy in range(30, h - 90, 46):                          # thorns out of the wall, more the higher it goes
        for s_ in (-1, 1): e = c + s_ * (40 + 16 * (yy / h) ** 2.2); p.poly([(e - s_ * 3, yy - 5), (e + s_ * 14, yy + 3), (e - s_ * 3, yy + 6)], '14101e'); p.put(np.hypot(x - e - s_ * 13, y - yy - 3) < 2.2, 'e02c34')
    for i in range(34): t = i / 33.; k = 6. * np.sin(np.pi * min(1, t * .9 + .08)); p.put((np.abs(y - (h - 122) - i) < .6) & (np.abs(x - c - 5 * np.sin(t * 2.4)) < k), 'd62430'); p.put((np.abs(y - (h - 122) - i) < .6) & (np.abs(x - c - 5 * np.sin(t * 2.4)) < .8), '5a1020')
piece('needle', 136, 26 * D, needle); hang('needle', 215.5, 90., -2, (68, 26 * D))
def sign(p):
    f = w.font('DotsSmall.ttf', 16); g = [w.words(t, f) for t in ('NOBODY', 'LANDS HERE.')]; p.put((np.abs(w.xx - w.W / 2) < 3) & (w.yy > 40), '4a3a34'); b = (w.yy > 1) & (w.yy < 42) & (w.xx > 1) & (w.xx < w.W - 2); p.put(b, '6a5444'); p.put(b & (w.yy < 4), '9a8064'); b = (w.yy > 4) & (w.yy < 39) & (w.xx > 4) & (w.xx < w.W - 5); p.put(b, '1c1622')
    for q, y0 in zip(g, (8, 24)): m = np.zeros((w.H, w.W), bool); x0 = (w.W - q.shape[1]) // 2; m[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q; p.put(m, 'f0dcc0')
piece('needle_sign', 104, 70, sign); hang('needle_sign', 209.6, 90., -1, (52, 70))
book['doors'] = [dict(name='The needle', id='Spires_4', to='Swift', target='Swift_1', at=[212., 90.9], offset=[3.5, .4], size=[.8, 2.4])]
book['rooms'] = [dict(name='The Tied Sky', at=[-52, 0, 236, 116], view=[-52, 0, 236, 116])]; book['edge'] = [-52, 0, 236, 116]
import props; props.add(piece)
book['things'] = [dict(kind='rest', id='spires_checkpoint', what='The Tied Sky', x=66., y=F), dict(kind='rest', id='spires_high_checkpoint', what='Under the Nest', x=134., y=76.), dict(kind='rest', id='spires_needle_checkpoint', what='Nobody Lands Here', x=204.6, y=90.), dict(kind='prize', id='sky_wings', what='coreAbility|Assets/Data/Abilities/Glide - Core.asset', x=89.6, y=14.), dict(kind='prize', id='spires_vault_health', what='good|Assets/Data/Talismen/MaxHealth+25.asset', x=103., y=51.9)]
for i, (what, x, y) in enumerate((('Kite', 134.5, 17.), ('Chain Walker', 172., 38.), ('Egg Nest', 115., 52.6), ('Kite', 215., 40.), ('Egg Nest', 214.5, 66.), ('Chain Walker', 211., 66.), ('Kite', 30.5, 49.7), ('Kite', 182., 38.), ('Kite', 104., 52.2), ('Egg Nest', 221., 40.6), ('Kite', 206., 66.))): book['things'].append(dict(kind='foe', id=f'sky_foe_{i}', what='Enemies/Sky/' + what, x=x, y=y))
for i, (x, y) in enumerate(((139., 16.8), (182., 38.), (118., 51.4), (218., 39.6), (198., 66.), (63., 76.), (24.6, 92.), (30., 49.8))): book['things'].append(dict(kind='money', id=f'sky_money_{i}', what='', x=x, y=y))

if __name__ == '__main__':
    json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Sky.json'), 'w'), indent=0)
    im = Image.new('RGBA', ((BOX[2] - BOX[0]) * D, (BOX[3] - BOX[1]) * D), (38, 69, 111, 255))
    def lay(q, x, y):
        x, y = int(x), int(y)
        if x >= im.width or y >= im.height or x + q.width <= 0 or y + q.height <= 0: return
        im.alpha_composite(q.crop((max(0, -x), max(0, -y), q.width, q.height)), (max(0, x), max(0, y)))
    for i in range(7): lay(art['back_0'], i * 640, im.height - 600)
    for i in range(4): lay(art['back_1'], i * 1280, im.height - 700); lay(art['back_2'], i * 1792, im.height - 760)
    todo = [(q['order'], art[q['file']], q['at'][0] * D, (BOX[3] - q['at'][1]) * D - art[q['file']].height) for q in book['pieces']]
    for t in book['tied']: a = art[t['name']]; todo += [(-3, a, t['x'] * D - a.width / 2, (BOX[3] - y) * D - 10) for y in (t['y'], t['y'] + t['rise'])]; todo.append((0, art['peg_shut'], (t['x'] + t['peg']) * D - 10, (BOX[3] - t['y']) * D - 32))
    for s in book['streams']:
        for k in range(s['count']): a = art[f"{s['name']}_{k % 3}"]; g = (k + .5) / s['count']; todo.append((3, a, (s['x'] + s['to'][0] * g) * D, (BOX[3] - s['y'] - s['to'][1] * g + ((k * 7) % 11 / 5. - 1) * s['half']) * D))
    for f in book['flags']: todo.append((-4, art['flag_0'], f['x'] * D, (BOX[3] - f['y']) * D - 6))
    for v in book['vanes']: todo.append((-1, art['vane_0'], v['x'] * D - 20, (BOX[3] - v['y']) * D - 74))
    for t in sorted(todo, key=lambda t: t[0]): lay(*t[1:])
    im.convert('RGB').save(os.path.join(ROOT, 'Temp', 'places', 'Sky.png')); im.convert('RGB').resize((im.width // 2, im.height // 2), Image.BILINEAR).save(os.path.join(ROOT, 'Temp', 'places', 'Sky_half.png'))
    print(len(art), 'pieces', len(book['pieces']), 'hung', len(book['solids']), 'solid', im.size)
