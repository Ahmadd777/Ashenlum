# THE HANGING TOWN, built from its picture (WORLDS.md). Every piece is drawn once and hung where the list says; the list also says where he can stand,
# what bends and who lives there. Units are the game's (16 dots), y goes up.      py -3 town.py      -> Assets/Sprites/Pixel/Places/Town, place_Town.json, Temp/places/Town.png
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import worlds as w
from worlds import Pic, noise, edge, basket, curve, hx
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Town'); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(ROOT, 'Temp', 'places'), exist_ok=True)
D = 16; BOX = (0, 0, 192, 72); book = dict(box=BOX, start=[16.5, 60], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[]); art = {}
FARC, MIDC, C = ('b5623c', 'bd6c3f', 'c87a45', 'a3543a'), ('7a3a35', '8d4738', 'a65a3d', '5d2a30'), ('5a3325', '8a5530', 'c08748', '2a1518'); INK = '2a1518'
def save(name, p, clear=True): a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1') if clear else np.full(p.m.shape, 255, 'u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im; return im
def piece(name, W, H, fn): w.size(W, H); p = Pic(); fn(p); return save(name, p)
def hang(name, x, y, order, anchor, follow=0.): h = art[name].height; book['pieces'].append(dict(file=name, at=[x - anchor[0] / D, y - (h - anchor[1]) / D], order=order, follow=follow))      # anchor: the dot of the piece that lies on x, y
def stand(name, pts, through=True, closed=False): book['solids'].append(dict(name=name, line=[round(float(v), 4) for q in pts for v in q], through=through, closed=closed))

# ---- the evening, and the town further off
def sky(p): n = noise(100, 3, 3); g = w.yy / w.H + (n - .5) * .20; [p.put(g > a, c) for a, c in ((-1, '6d2f38'), (.12, '8a3f3a'), (.24, 'a9503a'), (.38, 'c66a3a'), (.54, 'dd8a40'), (.72, 'eda851'), (.88, 'f6c573'))]
w.size(640, 480); p = Pic('e39a45'); sky(p); save('back_0', p, False); book['back'].append(dict(name='back_0', set='', follow=1., w=640, h=480))
def far(p, cols, n, seed, lo, hi, lit):
    r = np.random.default_rng(seed)
    for i in range(n): x = int((i + .5) * w.W / n + r.integers(-10, 11)); y = int(r.integers(90, w.H - 60)); s = r.integers(lo, hi); basket(p, x, y, s, s * 1.22, cols, 0, (0, 2, max(2.5, s * .24)), lit=r.random() < lit)
piece('back_1', 1216, 520, lambda p: far(p, FARC, 31, 12, 8, 14, 0)); book['back'].append(dict(name='back_1', set='', follow=.82, w=1216, h=520))
def mid(p):
    far(p, MIDC, 17, 5, 15, 23, .12)
    for a, b, y0, y1, sg in ((40, 300, 210, 236, 34), (330, 640, 380, 350, 40), (690, 960, 250, 280, 36), (1010, 1290, 320, 290, 38), (1330, 1560, 230, 262, 34)): q = [(a + (b - a) * t, y0 + (y1 - y0) * t + sg * 4 * t * (1 - t)) for t in np.linspace(0, 1, 30)]; p.line(q, '7a3a35', 2); p.line([(u, v - 9) for u, v in q], '7a3a35')
piece('back_2', 1600, 620, mid); book['back'].append(dict(name='back_2', set='', follow=.62, w=1600, h=620))
book['drift'] = [dict(colour='f6e0b0', count=26, x=-.5, y=.12, size=1), dict(colour='8a3f3a', count=12, x=-.8, y=-.25, size=2)]

# ---- the branch: a street that everything hangs from. A hole he falls through, and a hall at the far end
HOLE, HALL = (13.5, 19.5), (103, 128)
WINDOWS = (109.2, 115.4, 121.6)
def arch(cx, half, top, foot, grow=0.):                  # a window with a round head, in units along the branch and dots down it
    dx = (w.xx - cx * D) / (half * D + grow); return ((np.abs(dx) < 1) & (w.yy > top + half * D) & (w.yy < foot + grow)) | (np.hypot(dx, (w.yy - top - half * D) / (half * D + grow)) < 1)
def gallery(p, q, g, b):                                 # hollowed out by hand: gouge marks, windows to the sky, birds cut into the wood between them
    f = q & ((w.xx + (w.yy // 9) * 5) % 13 < 1.2) & (b > -.1); p.put(q, '2e161c'); p.put(f, '3f2026'); p.put(q & (w.yy > 160), '3a1c21')
    for c in WINDOWS:
        sl = (w.xx - c * D) + (w.yy - 150) * .55; p.put(q & (w.yy > 150) & (np.abs(sl) < 21), '7a3d33'); p.put(q & (w.yy > 150) & (np.abs(sl) < 15), 'a9583c')      # what falls in lies on the floor
        p.put(q & arch(c, 1.55, 70, 146, 5), '5d2f30'); p.put(q & arch(c, 1.55, 70, 146, 5) & (w.xx > c * D + 6), '7f4236'); p.put(q & arch(c, 1.55, 70, 146, 2), '1d0d12')
        o = arch(c, 1.55, 70, 146); p.m[q & o] = False; [p.line([(c * D + s * 9, 72 + 6), (c * D + s * 9, 146)], '1d0d12', 2) for s in (-1, 1)]; p.line([(c * D - 24, 108), (c * D + 24, 108)], '1d0d12', 2)
    for c in (106.1, 112.3, 118.5, 124.7):               # a bird, wings up, worn by hands
        X, Y = c * D, 112; [p.poly(curve([(X, Y + 12), (X + s * 5, Y - 2), (X + s * 15, Y - 19), (X + s * 13, Y - 4), (X + s * 7, Y + 12)]).tolist(), '5a3029' if s > 0 else '4a2529') for s in (-1, 1)]; p.poly([(X - 4, Y - 6), (X + 4, Y - 6), (X + 3, Y + 18), (X, Y + 26), (X - 3, Y + 18)], '5a3029'); p.put(np.hypot(w.xx - X, w.yy - Y + 10) < 4.4, '6b3b35'); p.line([(X + 2, Y - 10), (X + 8, Y - 8)], '6b3b35', 2)
    for c in (106.1, 118.5): X = c * D; p.line([(X, 40), (X, 74)], INK); p.poly([(X - 4, 74), (X + 4, 74), (X + 5, 84), (X - 5, 84)], INK); p.put((np.abs(w.xx - X) < 3) & (w.yy > 75) & (w.yy < 83), 'f2b85a'); p.put((np.abs(w.xx - X) < 1.5) & (w.yy > 77) & (w.yy < 83), 'fff0c0')
def branch(p):
    x = w.xx / D; und = 118 + 13 * np.sin(w.xx / 83. + 1) + 12 * noise(37, 2, 5)[:1] + 16 * np.sin(w.xx / 211.); d1 = np.clip(1 - np.abs(x - 16.5) / 7., 0, 1); und = und - 24 * d1 ** 2; und = np.where(x > HALL[0] - 6, und + np.clip((x - HALL[0] + 6) / 6, 0, 1) * (226 - und), und); m = w.yy < und
    hole = np.abs(x - 16.5 - .5 * np.sin(w.yy / 19.) + .3 * (noise(13, 2, 8) - .5)) < 3.; hall = (x > HALL[0]) & (w.yy > 40 + 9 * noise(29, 2, 9)[:1] + 30 * np.clip(1 - (x - HALL[0]) / 4, 0, 1) ** 2) & (w.yy < 176 + 3 * noise(17, 2, 3)[:1])
    k = noise(26, 2, 6); g = (w.yy + 10 * np.sin(w.xx / 41.) + 6 * k) % 12; p.put(m, '1d1017'); p.put(m & (g < 2.4), '35202a'); p.put(m & (g < 1.1) & (w.yy > und - 40), '6b3b35'); p.put(m & (w.yy > und - 3), 'b5623c'); p.put(m & (w.yy > und - 5) & (w.yy <= und - 3), '5d2a30')
    for cx, cy, r in ((36, 60, 13), (62, 84, 17), (88, 50, 12)): e = np.hypot((w.xx - cx * D) / 1.7, w.yy - cy); p.put(m & (e < r + 5), '4d2c30'); p.put(m & (e < r + 3), '1d1017'); p.put(m & (e < r), '0e070b'); p.put(m & (np.abs(e - r - 9) < 1), '35202a')
    for h, lit in ((hole, 1), (hall, 0)):
        q = m & h; b = noise(31, 2, 12); p.put(q, '2b141c' if lit else '3a1d22'); lit and [p.put(q & (w.yy + 26 * (b - .5) > a), c) for a, c in ((26, '3f1f24'), (52, '5d2a30'), (78, '8a3f3a'))]; lit or gallery(p, q, g, b)
        e = m & ~h & (w.xx > 3) & (w.yy > 3); p.put(e & (np.roll(h, 1, 1) | np.roll(h, -1, 1) | np.roll(h, 2, 1) | np.roll(h, -2, 1)), '8d4738'); p.put(e & (np.roll(h, 1, 0) | np.roll(h, 2, 0)), 'c87a45')
    
HATCH = (113.6, 117.4)
def hatch(p):                                            # the way up into the gallery: a hole in the floor and a woven lid on it
    x = w.xx / D; h = (x > HATCH[0]) & (x < HATCH[1]) & (w.yy > 175); n = p.m & ~h & (w.yy > 178); p.put(n & (x > HATCH[0] - .3) & (x < HATCH[1] + .3), '8d4738'); p.m[h] = False
    lid = h & (w.yy < 181); p.put(lid, '8a5530'); p.put(lid & ((w.xx // 5 + w.yy // 3) % 2 == 0), '5a3325'); p.put(lid & (w.yy < 177), 'e0a860')
w.size(2048, 256); p = Pic(); branch(p); hatch(p)
for i in range(2): q = Pic(); q.a, q.m = p.a[:, i * 1024:(i + 1) * 1024], p.m[:, i * 1024:(i + 1) * 1024]; save(f'branch_{i}', q); hang(f'branch_{i}', i * 64, 72, -8, (0, 0))
q = Pic(); q.a, q.m = p.a[:, 63::-1], p.m[:, 63::-1]; save('branch_end', q); hang('branch_end', -4, 72, -8, (0, 0))        # the camera sees a little past the end
# where the branch thins out. Here she weighed the bread: a carved door, forty steps of open air with the scales in it, and the last hall
def branch2(p):
    x = 128 + w.xx / D; n = noise(37, 2, 15)[:1]; n2 = noise(29, 2, 19)[:1]; low = 226 + 10 * n + 5 * np.sin(w.xx / 60.); thin = 34 + 12 * n + 6 * np.sin(w.xx / 47.)
    t = np.clip((x - 131.2 - .5 * noise(9, 2, 3)) / 1.0, 0, 1) - np.clip((x - 171.6 - .5 * noise(9, 2, 4)) / 1.0, 0, 1); und = low + (thin - low) * t; m = w.yy < und
    hall = ((x < 133) | (x > 171)) & (w.yy > 40 + 7 * n2) & (w.yy < 176 + 3 * noise(17, 2, 3)[:1]); k = noise(26, 2, 6); g = (w.yy + 10 * np.sin(w.xx / 41.) + 6 * k) % 12
    p.put(m, '1d1017'); p.put(m & (g < 2.4), '35202a'); p.put(m & (g < 1.1) & (w.yy > und - 40), '6b3b35'); p.put(edge(m, -3), '5d2a30'); p.put(edge(m, -2) | edge(m, 0, 2) | edge(m, 0, -2), 'b5623c')
    q = m & hall; p.put(q, '2e161c'); p.put(q & ((w.xx + (w.yy // 9) * 5) % 13 < 1.2), '3f2026'); p.put(q & (w.yy > 160), '3a1c21'); e = m & ~hall & (w.xx > 2); p.put(e & (np.roll(hall, 1, 0) | np.roll(hall, 2, 0)) & (w.yy > 100), 'c87a45'); p.put(e & (np.roll(hall, -1, 0) | np.roll(hall, -2, 0)) & (w.yy < 100), '8d4738')
    for c in (178.4, 186.):                              # the same windows as in the first hall
        o = (c - 128) * D; f = lambda grow: ((np.abs(w.xx - o) < 24.8 + grow) & (w.yy > 95) & (w.yy < 146 + grow)) | (np.hypot(w.xx - o, w.yy - 95) < 24.8 + grow)
        p.put(q & f(5), '5d2f30'); p.put(q & f(5) & (w.xx > o + 6), '7f4236'); p.put(q & f(2), '1d0d12'); p.m[q & f(0)] = False; [p.line([(o + v * 9, 78), (o + v * 9, 146)], '1d0d12', 2) for v in (-1, 1)]; p.line([(o - 24, 108), (o + 24, 108)], '1d0d12', 2)
w.size(1024, 256); p = Pic(); branch2(p); save('branch_2', p); hang('branch_2', 128, 72, -8, (0, 0))
q = Pic(); q.a, q.m = p.a[:, :959:-1], p.m[:, :959:-1]; save('branch_far', q) if q.a.shape[1] == w.W else (w.size(64, 256), save('branch_far', q)); hang('branch_far', 192, 72, -8, (0, 0))
def post_(p):                                            # the door frame, worn by hands. It also covers where the two pieces of the branch meet
    m = (w.xx >= 8) & (w.xx < 24); p.put(m, '4a2529'); p.put(m & (w.xx < 12), '7f4236'); p.put(m & (w.xx > 20), '2b141c'); [p.put(m & (np.abs((w.yy + v * (w.xx - 16) * .8) % 22 - 11) < 1), '8d4738') for v in (-1, 1)]
    for y0, y1 in ((0, 12), (128, 142)): c = (w.yy >= y0) & (w.yy < y1) & (w.xx > 2) & (w.xx < 30); p.put(c, '5a3029'); p.put(c & (w.yy < y0 + 2), 'c87a45'); p.put(c & (w.yy >= y1 - 2), '2b141c')
def flare(p):                                            # ... and behind the last hall it is the whole trunk: from here on there is no sky. The rings run on in the passage, dot for dot
    w.size(832, 448); k0 = noise(26, 2, 6)[:, :1].copy(); w.size(208, 448); xx, yy = w.xx, w.yy; q = Pic(); p.a, p.m = q.a, q.m; t = np.clip(xx / 176., 0, 1) ** 2.4; j = 5 * (noise(19, 2, 12) - .5)
    m = ((yy < 138) & (yy > 134 - 134 * t + j)) | ((yy > 292) & (yy < 338 + 110 * t + j)); g = (yy + 10 * np.sin((xx - 208) / 41.) + 6 * k0) % 12; p.put(m, '1d1017'); p.put(m & (g < 2.4), '35202a'); p.put(m & (g < 1.1) & (yy > 300) & (yy < 336), '6b3b35'); e = edge(m, 1) | edge(m, 2) | edge(m, 0, -1) | edge(m, 0, -2) | edge(m, 1, 0) | edge(m, 2, 0); e &= m & (xx < 203); p.put(e & (yy < 110), '8d4738'); p.put(e & (yy > 336), '5d2a30')
piece('flare', 208, 448, flare); hang('flare', 192, 79, -7, (208, 0))
piece('door_post', 32, 142, post_); hang('door_post', 128, 61, -7, (16, 142))
UND = 72 - 7.2
stand('branch left', [(0, 72), (0, UND), (13.5, UND + .6), (13.5, 72)], False, True); stand('branch', [(19.6, 72), (19.6, UND + .6), (97, UND - .6), (103, 58), (103, 61.2), (105.5, 61.2), (105.5, 72)], False, True); stand('hall floor', [(103, 61), (HATCH[0], 61), (HATCH[0], 57.8), (103, 57.8)], False, True); stand('hall floor 2', [(HATCH[1], 61), (132, 61), (132, 57.8), (HATCH[1], 57.8)], False, True); stand('hatch', [(HATCH[0], 61), (HATCH[1], 61)]); stand('hall roof', [(105, 69.2), (131, 69.4), (133, 70), (171, 70), (173, 69.4), (192, 69.4), (192, 72), (105, 72)], False, True)
stand('left end', [(-.5, 0), (-.5, 72)], False); stand('throat left', [(8, 114), (12.5, 114), (12.5, 82), (13.5, 72), (8, 72)], False, True); stand('throat right', [(20.5, 114), (25, 114), (25, 72), (19.6, 72), (20.5, 82)], False, True); stand('last floor', [(172, 61), (246, 61), (246, 57.8), (172, 57.8)], False, True); stand('way roof', [(192, 69.4), (222, 69.4), (246, 71.4), (246, 74), (192, 74)], False, True)

# ---- houses: a deck to walk on, a basket behind it, a roof he can run over
def deck(p, x0, x1, y, seed=1):                          # planks lashed side by side; y: the row he walks on
    r = np.random.default_rng(seed); x = x0
    while x < x1: L = int(min(r.integers(9, 15), x1 - x)); c = r.choice(('8a5530', '9a6236', '7a4a2b')); m = (w.xx >= x) & (w.xx < x + L - 1) & (w.yy >= y) & (w.yy < y + 6 + r.integers(0, 2)); p.put(m, c); p.put(m & (w.yy == y), 'e0a860'); p.put(m & (w.yy == y + 1), 'b8793f'); p.put(m & (w.yy > y + 4), '5a3325'); x += L
    b = (w.xx >= x0 + 3) & (w.xx < x1 - 3) & (w.yy >= y + 7) & (w.yy < y + 10); p.put(b, '5a3325'); p.put(b & (w.yy == y + 7), '7a4a2b'); [p.put((np.abs(w.xx - u) < 2.5) & (w.yy >= y - 1) & (w.yy < y + 11), 'c08748' ) or p.put((np.abs(w.xx - u) < 2.5) & (w.yy >= y - 1) & (w.yy < y + 11) & ((w.yy + w.xx) % 3 == 0), '8a5530') for u in range(int(x0) + 10, int(x1) - 4, 34)]
def roofline(cx, y, rx, ry): b = y - ry * .45; return [(cx - rx * 1.28, b + 3), (cx - rx * .5, y - ry * .95), (cx, y - ry - rx * .34), (cx + rx * .5, y - ry * .95), (cx + rx * 1.28, b + 3)]
def straw(p, x, y, rx, ry, c, torn=False):               # flatter than on the picture: he must be able to run over it
    r = p.poly(roofline(x, y, rx, ry), c[1]); a = np.arctan2(w.xx - x, w.yy - (y - ry - rx * .62)); q = np.floor(a * 15); b = y - ry * .45; p.put(r & (q % 2 == 0), c[0]); p.put(r & (a < -.2) & (q % 2 == 0), c[2]); fr = (w.yy >= b + 2) & (w.yy < b + 4 + 6 * np.random.default_rng(int(x)).random(w.W)[None]) & (np.abs(w.xx - x) < rx * 1.26); p.put(fr, c[0]); p.put(r & (np.abs(w.yy - (y - ry * .95)) < 1), c[3]); p.put(edge(r, 1), 'e0a860')
    if torn: t = r & (noise(17, 2, 3) > .66); p.a[t] = 0; p.m[t] = False; p.put(edge(t, -1) & r, '5a3325'); [p.line([(x - rx + k, b), (x - rx * .3 + k * .5, y - ry - 2)], '4a281f', 2) for k in (10, 34)]
def clay(p, x, y, rx, ry, door):                         # a pot, hung with its mouth down
    t = (w.yy - y) / ry; hw = rx * np.sqrt(np.clip(1 - np.clip(t, -1, 1) ** 2, 0, 1)) * (1 - .10 * t); m = (np.abs(w.xx - x) < hw) & (np.abs(t) < .97); u = (w.xx - x) / np.maximum(hw, 1); p.put(m, '9c4a34'); p.put(m & (u < -.2 + .1 * np.sin(w.yy / 9.)), 'b9603f'); p.put(m & (u < -.62), 'd07f52'); p.put(m & (u > .42), '7a3430'); p.put(m & (u > .78), '5a2529'); s = m & (np.abs(t + .28) < .09); p.put(s, 'ecd2a0'); p.put(s & (((w.xx - x) // 6 + (w.yy - y) // 4) % 2 == 0), '5a2529'); p.put(m & (np.abs(t + .40) < .02), 'ecd2a0'); p.put(m & (np.abs(t + .15) < .02), 'ecd2a0')
    cr = [(x + rx * .3, y - ry * .9), (x + rx * .16, y - ry * .5), (x + rx * .4, y - ry * .2), (x + rx * .3, y + ry * .1)]; q = p.mask(lambda d: d.line(cr, fill=1)); p.put(q & m, '3a1820')
    dx, dy, r = door; d = np.hypot(w.xx - x - dx, w.yy - y - dy); p.put(d < r + 2.5, 'd07f52'); p.put(d < r + .8, '3a1820'); p.put(d < r, '170d16')
def dweller(name, kind, rx, ry, wide, lit=False, two=False):      # the whole house; returns where its deck and its roofs are, seen from the middle of the deck
    W, up = wide + 24, 230; H = up + 60; mid_ = W // 2; xs = (mid_ - wide // 4 + 4, mid_ + wide // 4 - 2) if two else (mid_,); roofs = []
    def draw(p):
        p.line([(12, up), (mid_, 0)], INK) if not two else None; [p.line([(a, up + 2), (b, 0)], '4a281f') for a, b in ((14, xs[0]), (W - 14, xs[-1]))]
        for i, x in enumerate(xs):
            r1, r2 = (rx, ry) if i == 0 else (rx * .86, ry * .9); y = up + 14 - r2 * .55; k = kind if i == 0 else 'clay'; door = (0, r2 * .10, r1 * .33)
            p.line([(x, 0), (x, y - r2)], INK, 3); p.line([(x - 1, 0), (x - 1, y - r2)], '8a5530')
            if k == 'clay': clay(p, x, y, r1 * .92, r2, door); rl = [(x - r1 * .62, y - r2 * .70), (x - r1 * .3, y - r2 * .92), (x, y - r2 * .99), (x + r1 * .3, y - r2 * .92), (x + r1 * .62, y - r2 * .70)]; cap = p.poly([(x - 9, y - r2 - 5), (x + 9, y - r2 - 5), (x + 13, y - r2 + 5), (x - 13, y - r2 + 5)], 'c08748'); p.put(cap & ((w.xx + w.yy) % 4 < 2), '8a5530'); q = p.mask(lambda d: d.line(rl, fill=1, width=2)); p.put(q, 'ecb878')
            else: basket(p, x, y, r1, r2, C, 0, door, lit=lit, roof=False); straw(p, x, y, r1, r2, C, kind == 'torn'); rl = roofline(x, y, r1, r2)
            roofs.append([((u - mid_) / D, (up - v) / D) for u, v in rl])
        deck(p, mid_ - wide // 2, mid_ + wide // 2, up, len(name)); [(p.line([(x, up), (x, up - 15)], INK, 2)) for x in (mid_ - wide // 2 + 3, mid_ + wide // 2 - 4)]
    piece(name, W, H, draw); KIT[name] = (mid_, up, wide / 2 / D, roofs)
KIT = {}
dweller('house_wicker', 'wicker', 45, 58, 128); dweller('house_lit', 'wicker', 45, 58, 128, lit=True); dweller('house_clay', 'clay', 42, 50, 112); dweller('house_torn', 'torn', 44, 56, 120); dweller('market', 'wicker', 44, 56, 272, two=True)
def house(kind, x, y):
    ax, ay, half, roofs = KIT[kind]; hang(kind, x, y, -4, (ax, ay)); stand(f'deck {kind} {x}', [(x - half, y), (x + half, y)]); [stand(f'roof {kind} {x}', [(x + a, y + b) for a, b in r]) for r in roofs]; ROPES.append((x, y + ay / D)); return x - half, x + half
ROPES = []
def tray(p): rim = (w.yy >= 60) & (w.yy < 64) & (np.abs(w.xx - 26) < 25); m = p.poly([(3, 63), (49, 63), (40, 75), (12, 75)], '8a5530'); k = ((w.xx // 4 + w.yy // 3) % 2 == 0); p.put(m & k, '5a3325'); p.put(m & ~k & (w.xx < 18), 'c08748'); p.put(rim, 'c08748'); p.put(rim & ((w.xx + w.yy) % 5 < 2), '5a3325'); p.put(rim & (w.yy == 60), 'f0c878'); [p.line([(26, 0), (a, 60)], INK) for a in (3, 49)]
piece('tray', 52, 80, tray)
def step(x, y): hang('tray', x, y, -2, (26, 60)); stand(f'tray {x}', [(x - 1.55, y), (x + 1.55, y)]); ROPES.append((x, y + 60 / D))

# ---- rope bridges and nets: strips the game bends (SagBridge)
def plank(p):
    for i in range(4): x = i * 5; m = (w.xx >= x) & (w.xx < x + 4) & (w.yy >= 20) & (w.yy < 25); p.put(m, ('9a6236', '8a5530', '9a6236', '7a4a2b')[i]); p.put(m & (w.yy == 20), 'e0a860'); p.put(m & (w.yy == 24), '5a3325')
    p.put((w.yy == 22) & ~p.m, INK); p.put((w.yy >= 0) & (w.yy < 2), INK); p.put((w.yy == 0) & (w.xx % 3 > 0), '8a5530'); p.put((w.xx == 2) & (w.yy < 20), '4a281f')
piece('strip_bridge', 20, 25, plank)
def net(p): p.put((w.yy < 3), INK); p.put((w.yy == 0), 'e0a860'); p.put((w.yy == 1) & (w.xx % 4 < 2), '8a5530'); k = ((w.xx + w.yy) % 12 == 0) | ((w.xx - w.yy) % 12 == 0); p.put(k & (w.yy > 2), '8a5530'); p.put(k & (w.yy > 14), '5a3325'); p.put((w.yy == 26), '5a3325'); [p.put((np.abs(w.xx - a) < 1.5) & (np.abs(w.yy - b) < 1.5), 'c08748') for a, b in ((0, 12), (6, 6), (6, 18))]
piece('strip_net', 24, 27, net)
def bridge(a, b, sag, give=1.1): book['bridges'].append(dict(strip='strip_bridge', **{'from': list(map(float, a)), 'to': list(map(float, b))}, sag=sag, give=give, landing=.12, foot=5, order=4))
def safety(a, b, sag): book['bridges'].append(dict(strip='strip_net', **{'from': list(map(float, a)), 'to': list(map(float, b))}, sag=sag, give=2.2, landing=.34, foot=27, order=4))
def post(x, y, name='hook'): hang(name, x, y, 3, (5, 6))
piece('hook', 10, 14, lambda p: (p.put(np.hypot(w.xx - 4.5, w.yy - 6) < 4.6, INK), p.put(np.hypot(w.xx - 4.5, w.yy - 6) < 3.4, 'c08748'), p.put(np.hypot(w.xx - 4.5, w.yy - 6) < 1.6, INK)))

# ---- the lift
for i in range(4):
    def wheel(p, i=i): r = np.hypot(w.xx - 17.5, w.yy - 17.5); p.put(r < 17.4, INK); p.put(r < 15.4, '8a5530'); p.put((r < 11.5) & (r > 4), '4a281f'); p.put(np.abs(r - 13.4) < 1, 'c08748'); [p.line([(17.5, 17.5), (17.5 + 11 * np.cos(a), 17.5 + 11 * np.sin(a))], 'c08748', 3) for a in np.arange(3) * 2.094 + i * .5236]; p.put(r < 4, '8a5530'); p.put(r < 1.8, INK)
    piece(f'wheel_{i}', 36, 36, wheel)
def openb(p): m = p.poly([(2, 5), (37, 5), (32, 21), (7, 21)], '8a5530'); k = ((w.xx // 4 + w.yy // 3) % 2 == 0); p.put(m & k, '5a3325'); p.put(m & ~k & (w.xx < 15), 'c08748'); r = (w.yy >= 2) & (w.yy < 7); p.put(r, 'c08748'); p.put(r & ((w.xx + w.yy) % 5 < 2), '5a3325'); p.put(w.yy == 2, 'f0c878')
piece('basket_open', 40, 22, openb); piece('basket_hooks', 40, 30, lambda p: [p.line([(19.5, 0), (a, 29)], INK) for a in (2, 37)]); piece('rope', 2, 16, lambda p: (p.put(w.xx >= 0, INK), p.put((w.xx == 0) & (w.yy % 4 < 2), '8a5530')))

def knot(p, tied=True):                                  # the rope is tied to a hook: it is the one bright thing in reach
    p.line([(11, 0), (11, 12)], INK, 3); p.line([(10, 0), (10, 12)], '8a5530')
    if tied: k = np.hypot((w.xx - 11) / 1.15, w.yy - 18) < 8; p.put(k, 'e8dcc0'); p.put(k & ((w.xx + w.yy) % 5 < 2), 'b8793f'); p.put(k & (w.xx > 15), '8a5530'); p.put(np.abs(np.hypot((w.xx - 11) / 1.15, w.yy - 18) - 8.4) < .8, INK); [p.line([(11, 25), (11 + a, 34)], c, 2) for a, c in ((-4, 'e8dcc0'), (3, 'b8793f'))]; p.put((np.abs(w.xx - 11) < 9) & (np.abs(w.yy - 18) < 1.5), '7d2f35')
    else: [p.line([(11, 12), (11 + a, 12 + b)], c, 2) for a, b, c in ((-5, 9, 'e8dcc0'), (0, 12, 'b8793f'), (5, 8, 'e8dcc0'))]
piece('knot_tied', 23, 36, knot); piece('knot_loose', 23, 36, lambda p: knot(p, False))
def jar(p): m = p.poly(curve([(9, 9), (3, 17), (3, 27), (9, 34), (19, 34), (25, 27), (25, 17), (19, 9)]).tolist(), '9c4a34'); p.put(m & (w.xx < 11), 'b9603f'); p.put(m & (w.xx < 6), 'd07f52'); p.put(m & (w.xx > 19), '7a3430'); s = m & (np.abs(w.yy - 19) < 3); p.put(s, 'ecd2a0'); p.put(s & ((w.xx // 4 + w.yy // 3) % 2 == 0), '5a2529'); r = (np.abs(w.xx - 14) < 7) & (w.yy >= 5) & (w.yy < 9); p.put(r, 'd07f52'); p.put(r & (w.yy == 8), '5a2529'); p.put((np.abs(w.xx - 14) < 5) & (w.yy < 5), 'c08748'); p.put((np.abs(w.xx - 14) < 5) & (w.yy < 5) & ((w.xx + w.yy) % 3 == 0), INK)
piece('jar', 28, 36, jar); [piece(f'shard_{i}', 9, 8, lambda p, q=q: (p.poly(q, '9c4a34'), p.put(edge(p.m, 1), 'd07f52'))) for i, q in enumerate(([(1, 6), (3, 1), (8, 3), (6, 7)], [(1, 2), (7, 1), (5, 6)], [(2, 1), (6, 2), (7, 6), (1, 5)]))]
piece('thread', 1, 8, lambda p: (p.put(w.xx >= 0, 'f4e4c0'), p.put(w.yy == 5, 'c9a878')))

# ---- small things that belong to somebody
def wash(p):
    ln = [(i * 4, 3 + 14 * np.sin(np.pi * i / 40.)) for i in range(41)]; p.line(ln, INK); [(p.poly([(x, y), (x + a, y + 1), (x + a + s, y + h), (x + a * .6 + s, y + h - 4), (x + s, y + h)], c), p.line([(x + 3, y + 3), (x + 2 + s, y + h - 5)], d)) for x, y, a, h, s, c, d in ((22, 12, 15, 25, -3, 'e8dcc0', 'bfae90'), (43, 15, 11, 18, -2, '7d2f35', '5a1f2a'), (70, 17, 18, 30, -4, '3f4a62', '27304a'), (98, 15, 12, 20, -2, 'e8dcc0', 'bfae90'), (122, 11, 16, 24, -3, '8a5530', '5a3325'))]
piece('washing', 162, 52, wash)
def bell(p, L=70): p.line([(12, 0), (12, L)], INK); b = p.poly([(8, L), (16, L), (18, L + 12), (22, L + 18), (2, L + 18), (6, L + 12)], 'a8742c'); p.put(b & (w.xx < 10), 'f0c860'); p.put(b & (w.xx > 15), '5f3a1c'); p.put((np.abs(w.xx - 12) < 2) & (np.abs(w.yy - L - 19) < 2), INK)
piece('bell', 25, 94, bell)
def dark(p): [p.line([(x, 0), (x + s, L)], '150a10', k) for x, s, L, k in ((14, 2, 150, 4), (60, -3, 96, 3), (88, 1, 190, 5))]; [p.put(np.hypot((w.xx - x) / a, w.yy - y) < r, '150a10') for x, y, r, a in ((16, 166, 24, .8), (57, 108, 15, .9), (89, 200, 19, .8))]; p.poly([(-6, 158), (16, 134), (38, 158)], '150a10')
piece('near_dark', 112, 226, dark)

# ==== WHERE EVERYTHING HANGS ====
def upright(x, y0, y1): stand(f'upright {x} {y0}', [(x, y0), (x, y1)], False)     # a net that hangs upright: here the way ends, and he cannot fall off it. Picture: side_net (Art)
safety((-.5, 11.5), (33., 13.), 3.2); post(33., 13.)                           # from the wall 'left end' on: who slid down the wall fell through
[upright(*u) for u in ((34., 7.5, 13.), (97., 9., 20.), (125., 30., 57.8), (79.5, 14.5, 18.5))]
a0, a1 = house('house_clay', 36.5, 13); b0, b1 = house('market', 66.5, 14.5); bridge((a1, 13), (b0, 14.5), 3.)
# The basket is the end of the deck (كريم, round 5): he walks into it, it is tied down at his chest, he cuts it and it pulls him up. Two newcomers of two did not understand the one before.
book['lifts'].append(dict(name='Lift', wheel=[80.5, 44.], gap=1.9, high=34., low=14.5, knot=[79.9125, 16.3875])); bridge((75., 14.5), (77.3, 14.5), .1, .1); bridge((80.2, 34.), (84.5, 34.), .1, .1)
c0, c1 = house('house_wicker', 88.5, 34); d0, d1 = house('house_lit', 62., 36.); bridge((d1, 36), (c0 - 8.2, 35), 1.6, .8); bridge((c0 - 3.6, 34.6), (c0, 34), .3, .2) if False else None
e0, e1 = house('house_torn', 36., 33); bridge((e1, 33), (d0, 36), 3.); f0, f1 = house('house_clay', 113., 36.5); bridge((c1, 34), (f0, 36.5), 2.8)
for x, y in ((121.5, 40.5), (116., 45.5), (122., 50.5), (115.5, 55.5), (100.2, 57.)): step(x, y)
safety((31.6, 8.3), (76, 7.5), 3.); safety((76, 7.5), (85, 9), .8); safety((85, 9), (97, 9), 1.5); safety((94, 30.5), (125, 30), 2.2); step(76.2, 10.); step(121., 33.5); [post(x, y) for x, y in ((31.6, 8.3), (76, 7.5), (85, 9), (97, 9), (94, 30.5), (125, 30))]
step(45.5, 18.5); step(50.5, 24.2); step(46.3, 29.8); step(26.5, 38); step(22.3, 27.)
for x, y, o in ((46, 41, -6), (98, 48, -6), (18.5, 22, -6)): hang('washing', x, y, o, (0, 3))
for x, y in ((54, 52), (55.8, 55), (76, 54), (98.5, 30), (28.5, 24)): hang('bell', x, y, -5, (12, 0)); ROPES.append((x, y))
[ROPES.append((x, y)) for x, y in ((80.5, 45.), (82.4, 38.2), (76.3, 35))]; post(76.3, 35)
for x, y in ((30, 60), (72, 57), (110, 34)): hang('near_dark', x, y, 50, (56, 0), -.16)
# ==== THE SCALES ====   two pans of wicker, a net under them, a basket at either end to climb back
def pan(p):
    x = (w.xx - 110) / 104.; m = (np.abs(x) < 1) & (w.yy >= 4) & (w.yy < 9 + 26 * np.sqrt(np.clip(1 - x * x, 0, 1)) * .62); p.put(m, '8a5530'); u = (w.xx // 7 + w.yy // 4) % 2 == 0; p.put(m & u, '5a3325'); p.put(m & (w.yy > 14) & (np.abs(x) > .55) & u, '3a1f1a'); p.put(edge(m, -2), '2a1518')
    rim = (np.abs(x) < 1.03) & (w.yy >= 0) & (w.yy < 5); p.put(rim, 'c08748'); p.put(rim & (w.yy == 0), 'f0c070'); p.put(rim & ((w.xx + w.yy) % 9 < 2) & (w.yy > 0), '7a4a2b')
    for c in (30, 70, 110, 150, 190): b = (np.abs(w.xx - c) < 2.5) & (w.yy < 12) & m; p.put(b, 'e8dcc0' if c == 110 else '9a5a34')
piece('pan', 220, 28, pan)
def pan_ropes(p): [p.line([(110 + a, 97), (110 + a * .06, 0)], c, k) for a, c, k in ((-100, INK, 3), (100, INK, 3), (-100, '8a5530', 1), (100, '8a5530', 1), (-34, '4a281f', 1), (34, '4a281f', 1))]; q = np.hypot(w.xx - 110, w.yy - 4) < 5; p.put(q, 'c08748'); p.put(q & (w.yy > 5), '7a4a2b')
piece('pan_ropes', 220, 98, pan_ropes)
def iron_(p): p.line([(9, 1), (15, 1), (15, 7), (9, 7), (9, 1)], '6b6878', 2); b = p.poly([(8, 7), (16, 7), (22, 22), (2, 22)], '14121a'); p.put(edge(b, 1), '8a8fa2'); p.put(b & (w.xx < 9) & (w.yy > 9) & (w.yy < 19), '6b6878'); p.put(b & (np.abs(w.xx - 13) < 1) & (w.yy > 11) & (w.yy < 18), 'c08a62')
piece('iron', 25, 23, iron_)
def gate(p):
    m = (w.xx > 1) & (w.xx < 18); [p.put(m & ((w.xx * v + w.yy) % 12 < 1.5), c) for v, c in ((1, 'c08748'), (-1, '8a5530'))]; [p.put(np.abs(w.xx - c) < 1.5, INK) for c in (1.5, 18)]; [p.put(np.hypot(w.xx - 9.5, w.yy - y) < 4, c) for y in (3, 300) for c in ('c08748',)]
piece('gate', 20, 304, gate)
piece('her_shadow', 80, 8, lambda p: (p.put(np.hypot((w.xx - 39.5) / 40, (w.yy - 3.5) / 4) < 1, '2a1518'), p.put(np.hypot((w.xx - 39.5) / 27, (w.yy - 3.5) / 2.6) < 1, '14090e')))
safety((133., 50.5), (171., 50.5), 2.6); book['bridges'][-1]['throws'] = True; [post(x, 50.5) for x in (133., 171.)]; step(134.6, 55.8); step(169.4, 55.8)
book['scales'] = dict(left=144., right=160., level=57., top=69.6, boss=[163., 57.], trigger=[141., 57.], gates=[133.2, 170.8], gate_top=69.6)
# every one of them hangs on the branch, not on the air
und = lambda x: 69.9 if 133 < x < 171 else 60.8 if HATCH[0] < x < HATCH[1] else float(np.interp(x, (96, 104), (64.2, 58.2)))
for i, (x, y) in enumerate(ROPES):
    L = int((und(x) - y) * D)
    if L > 4: n = f'hang_{L}'; n in art or piece(n, 3, L, lambda p: (p.put(w.xx >= 0, INK), p.put((w.xx == 0) & (w.yy % 6 < 4), '8a5530'))); hang(n, x, y, -9, (1, L))
book['rooms'] = [dict(name='The Hanging Town', at=[0, 0, 246, 78])]
import props; props.add(piece)
book['doors'] = []
# A rope from the lowest deck into the haze. It is let down from below: he sees it only after he has come up it.
def wayrope(p): r = [(8 + 1.2 * np.sin(y / 19.), y) for y in range(0, w.H, 2)]; p.line(r, INK, 4); p.line([(a_ - 1, b_) for a_, b_ in r], 'c08748'); [p.put((np.abs(w.yy - y) < 2.5) & (np.abs(w.xx - 8) < 4.5), 'c08748') for y in range(26, w.H, 34)]; [p.put((np.abs(w.yy - y - 2) < 1) & (np.abs(w.xx - 8) < 4.5), INK) for y in range(26, w.H, 34)]
piece('way_rope', 17, 232, wayrope); hang('way_rope', 33.9, 13.4, -1, (8, 0))
book['ins'] = [dict(name='The rope', id='Town_2', to='Street', target='Mire_2', verb='Climb down', at=[35., 13.], remembers='town_rope', picture='way_rope')]
book['edge'] = [-4, 0, 244, 78]; book['throats'] = [dict(picture='Emberfall_Town', at=[16.5, 98.], above=36., way=[0, 1], id='Town_0', to='', target='', enter=[16.5, 60.], reach=30.), dict(picture='Town_Glass', at=[218., 65.], above=14., way=[1, 0], id='Town_1', to='Glass', target='Glass_0', enter=[188., 63.1], reach=0.)]
book['deep'] = [-20, -9, 214, 1.]
book['things'] = [dict(kind='return', id='town_market', what='', x=64.5, y=14.5, zone=[58.5, 74.5]), dict(kind='rest', id='town_hall', what='The Weighing Hall', x=107.2, y=61.), dict(kind='prize', id='town_secret', what='strength|Assets/Data/Strengths/StrengthUpgrade.asset', x=100.2, y=57.), dict(kind='rest', id='town_checkpoint', what='The Hanging Town', x=62.6, y=36., free=True), dict(kind='foe', id='town_kiwi_2', what='Enemies/Kiwi/Kiwi', x=112., y=37.7, zone=[110, 115.5]), dict(kind='foe', id='town_scav_2', what='Enemies/Scavenger/Scavenger', x=89., y=35.2, zone=[85.5, 92.3], feeds=True), dict(kind='foe', id='town_scav_4', what='Enemies/Scavenger/Scavenger', x=71., y=15.7, zone=[64, 74.5], feeds=True), dict(kind='foe', id='town_weaver_2', what='Enemies/Town/Weaver', x=52.5, y=44.), dict(kind='foe', id='town_weaver_4', what='Enemies/Town/Weaver', x=96., y=44.), dict(kind='money', id='town_money_1', what='', x=35., y=33.), dict(kind='money', id='town_money_2', what='', x=26.5, y=38.)]
json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Town.json'), 'w'), indent=0)

# ---- a look at all of it, with the lines he can stand on
W, H = BOX[2] * D, BOX[3] * D; im = Image.new('RGB', (W, H)); s = art['back_0'].resize((W, H), 0).convert('RGB'); im.paste(s)
def sagline(b): t = np.linspace(0, 1, 60); A, B = b['from'], b['to']; return [(A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u - b['sag'] * 4 * u * (1 - u)) for u in t]
def bridges():
    for b in book['bridges']:
        st = np.asarray(art[b['strip']]); A, B = b['from'], b['to']; n = int((B[0] - A[0]) * D)
        for i in range(n): u = (i + .5) / n; y = A[1] + (B[1] - A[1]) * u - b['sag'] * 4 * u * (1 - u); col = Image.fromarray(st[:, i % st.shape[1]][:, None]); im.paste(col, (int(A[0] * D) + i, H - int(round(y * D)) - (st.shape[0] - b['foot'])), col)
for q in sorted(book['pieces'], key=lambda q: q['order']):
    if q['order'] == 4: continue
    g = art[q['file']]; im.paste(g, (int(round(q['at'][0] * D)), H - int(round(q['at'][1] * D)) - g.height), g)
bridges(); im.save(os.path.join(ROOT, 'Temp', 'places', 'Town.png'))
from PIL import ImageDraw
q = im.copy(); d = ImageDraw.Draw(q); [d.line([(x * D, H - y * D) for x, y in zip(s['line'][::2], s['line'][1::2])], fill=(60, 255, 120) if s['through'] else (80, 200, 255), width=2) for s in book['solids']]; q.save(os.path.join(ROOT, 'Temp', 'places', 'Town_lines.png')); print(len(art), 'pieces', len(book['pieces']), 'hung', len(book['solids']), 'solid')
