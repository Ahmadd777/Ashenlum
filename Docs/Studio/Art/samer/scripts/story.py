# Pieces for the story.   python3 story.py   -> ../story/*.png, story.json
import json, os
from dots import *
import town as T
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'story'); os.makedirs(OUT, exist_ok=True); PIECES = []
def new(w, h, pal): return Dots(w, h, pal, None, False)
def place(f, scene, x, y, size, order, **k): PIECES.append(dict(file=f, scene=scene, at=[round(x, 4), round(y, 4)], size=size, order=order, **k))       # x, y: lower left corner
KL = 'ffffff ffe08a ff9a2e f0641a b8321c 54424f 655360 7a6670'.split()
def king_light():                                        # far off, a fire on the point of a tower as thin as a needle: no disc, no beams. The anchor is the middle of its core, dot (16, 15)
    for i, (h, lean, g) in enumerate(((10, 0, 3), (12, 1, 5), (11, -1, 4))):
        s = new(32, 88, KL); c = 15.5; d = np.abs(s.xx - c)
        for y0, y1, w in ((19, 24, 1), (24, 27, 2.6), (27, 42, 1.6), (42, 45, 3.6), (45, 62, 2.6), (62, 65, 5.6), (65, 88, 3.6)): s.put((s.yy >= y0) & (s.yy < y1) & (d < w), 5)
        for x0, t0 in ((-7, 54), (7, 58)): s.put((np.abs(s.xx - c - x0) < 1) & (s.yy >= t0), 5); s.line([(c + x0, t0 + 9), (c + x0 * .3, t0 + 4)], 5)        # two lesser points lean on it
        s.put((s.xx == 14) & (s.yy >= 27) & (s.yy < 60) & (s.a >= 0), 6); s.put((d < 1) & ((s.yy == 50) | (s.yy == 51)), 2)
        for y0, c_ in ((62, 6), (76, 7)): s.put((s.yy >= y0) & (s.a >= 0) & (s.a != 2), c_)           # its foot goes into the mist
        s.a[(s.yy >= 82) & (d > 2)] = -1; s.a[(s.yy >= 78) & (d > 5)] = -1; s.a[(s.yy >= 85) & (s.xx > 15)] = -1
        q = lambda w, t, b: s.M(sp([(c - w, b - 4), (c - w * .62, (t + b) / 2 - 1), (c + lean, t), (c + w * .66, (t + b) / 2), (c + w, b - 4), (c + w * .5, b), (c - w * .5, b)], 8, True))
        s.put(q(5.2, 19 - h, 20), 3); s.put(q(4, 21 - h, 19), 2); s.put(q(3., 23 - h, 18.6), 1); s.put((d < 2) & (s.yy >= 13) & (s.yy < 18), 0); s.put((d < 1) & (s.yy >= 12) & (s.yy < 18), 0)
        if i == 1: s.put((s.xx >= 17) & (s.xx < 19) & (s.yy >= 2) & (s.yy < 4), 3)
        for sx in (-1, 1): s.put((s.yy == 15) & (sx * (s.xx - c) > 6) & (sx * (s.xx - c) < 6 + g), 2)
        s.save(f'{OUT}/king_light_{i}.png')
    for sc, x, y, f, an, o in (('Emberfall', 76.15, 17.75, [.8, .959], [64, 12.75], -59), ('Town', 95.64, 46.8, [.881, .770], [79.6, 39.8], -57)): place('king_light_0', sc, x - 1, y - (88 - 15.5) / 16, [2, 5.5], o, follow=f, anchor=an, frames=['king_light_0', 'king_light_1', 'king_light_2'], seconds=.45, centre=[x, y])
H_ = T.HOUSE + '5b5156 7f7473 a79b92 cfc3b2 4f3c4c 6b5260 fff3d0'.split()     # 16-19 stone, 20 21 a dusty violet, 22 the heart of a flame
PL = '2a1518 4a281f 5a3325 7a4a2b 9a6236 c48a50 e0a860'.split()
WX = '24070f 4c101c 7d1a27 ab2a31 d4503f f08a58 ffd28a'.split()
def keep(s, n, least=2): s.clean(least, 1); s.save(f'{OUT}/{n}.png')
def knob(s, x, y, rx, ry, c, lit, dark, seed, clip=None):        # a stone: eight corners, light from the left above
    r = np.random.default_rng(seed); m = s.M([(x + rx * np.cos(a) * r.uniform(.86, 1.04), y + ry * np.sin(a) * r.uniform(.86, 1.04)) for a in np.arange(.2, 6.3, .785)]); s.put(s.move(m, 1, 1) | s.move(m, -1, 0) | s.move(m, 1, 0) | s.move(m, 0, -1), 0); s.put(m, c); s.put(m & ~s.move(m, -3, -3), dark); s.put(m & s.move(m, -3, -2) & ~s.move(m, 3, 2), lit); return m
def lamps():                                             # the lamp: a cage of iron round one flame, on its rope. The middle of its light is dot (8, 23)
    for lit in (1, 0):
        s = new(16, 34, H_); [s.put((s.yy == y) & (s.xx >= 7) & (s.xx < 9), 0) for y in range(13)]; [s.put((s.yy == y) & (s.xx == 7 + (y // 2) % 2), 3) for y in range(13)]; x = s.xx - 7.5
        cap = s.M([(7, 11), (8, 11), (13, 16), (2, 16)]); s.put(cap, 2); s.put(cap & (x < -1), 4); s.put((np.abs(x) < 6) & (s.yy == 16), 0); g = (np.abs(x) < 5) & (s.yy > 16) & (s.yy < 29); s.put(g, 10 if lit else 1)
        if lit: s.put(s.O(8, 23, 3.6, 5.2), 11); s.put(s.O(8, 24, 1.6, 2.6), 22)
        else: s.put((np.abs(x) < 1) & (s.yy > 23) & (s.yy < 29), 9); s.put((s.xx == 7) & (s.yy == 22), 0); s.put(g & (s.xx == 4) & (s.yy > 18) & (s.yy < 25), 2)
        for a in (-4.5, 4.5): s.put((x == a) & (s.yy > 15) & (s.yy < 30), 0)
        s.put(g & ((s.yy == 20)) & (np.abs(x) > 2), 0); foot = (np.abs(x) < 6) & (s.yy >= 29) & (s.yy < 31); s.put(foot, 2); s.put(foot & (s.yy == 29), 4 if lit else 3); s.put((np.abs(x) < 1) & (s.yy >= 31) & (s.yy < 34), 0); keep(s, 'lamp_lit' if lit else 'lamp_dark')
    for n, x, y, top in (('L0', 49.5, 16, 0), ('L1', 75.5, 18, 0), ('L2', 84.8, 37, 0), ('L3', 109.7, 39.5, 0), ('L4', 113, 56.5, 60)):
        place('lamp_lit', 'Town', x - .5, y - 11 / 16, [1, 34 / 16], -2, off='lamp_dark', name=n, light=[x, y])
        top or place('rope', 'Town', x - 1 / 16, y + 23 / 16, [.125, 12], -5, tiled=True)
def pane(name, r, deck, kind):                           # a window that turns on: laid over the shut one. Its middle is dot (24, 20); deck: dots down to the boards
    s = new(48, 20 + deck + 2, H_); d = np.hypot(s.xx + .5 - 24, s.yy + .5 - 20); x = s.xx - 24; y = s.yy - 20; up = s.yy < 20 + deck; h = (d < r) & up; s.put((d < r + 2.4) & up, 5); s.put((d < r + 2.4) & up & (x + y > 6), 3); s.put((d >= r + 1.4) & (d < r + 2.4) & up, 1); s.put(h, 10); s.put(h & (np.hypot(x - 1, y + 2) < r * .66), 11); b = deck - 1
    P = lambda p, c=1: s.put(s.M([(24 + a, 20 + deck + q) for a, q in p]), c, h)          # points from the boards up
    E = lambda a, q, rx, ry, c=1: s.put(s.O(24 + a, 20 + deck + q, rx, ry) & h, c)        # they stand outside themselves: in the rooms is what they live with
    if kind == 'boy': [E(*k) for k in ((-6, -2, 4.6, 3.4), (3, -2, 4.4, 3.2), (-1, -6.6, 3.8, 3.))]; [s.put((s.xx == 24 + a) & (s.yy >= 20 + deck + q) & (s.yy < 20 + deck + q + 3) & h, 5) for a, q in ((-7, -4), (3, -4), (-2, -9))]; s.line([(33, 0), (33, 14)], 1, 1, h); P([(6, -13), (11, -15), (10, -12), (14, -11), (10, -9), (7, -10)])      # stones, and a wooden bird on a thread
    if kind == 'baker': P([(-11, 0), (-11, -4), (11, -4), (11, 0)]); [E(a, -6, 3.6, 2.8) for a in (-7, 1)]; [s.put((s.xx >= 24 + a - 1) & (s.xx < 24 + a + 2) & (s.yy == 20 + deck - 8), 5) for a in (-7, 1)]; s.line([(33, 20 + deck - 4), (33, 20 + deck - 15)], 1, 2, h); P([(5, -14), (13, -16), (13, -14), (5, -12)]); P([(4, -10), (10, -10), (7, -7)])           # loaves, a scale
    if kind == 'rope': s.put((np.hypot(s.xx - 19, s.yy - 20 + 2) < 6) & (np.hypot(s.xx - 19, s.yy - 20 + 2) > 2.6) & h, 1); s.line([(19, 0), (19, 13)], 1, 2, h); P([(3, 0), (3, -7), (5, -7), (5, -4), (9, -4), (9, 0), (8, 0), (8, -2), (4, -2), (4, 0)]); P([(-11, 0), (-11, -2), (12, -2), (12, 0)])       # a coil on its hook, his brother's chair
    if kind == 'two': P([(-9, 0), (-9, -7), (-5, -11), (-1, -7), (-1, 0)]); s.put(s.O(20, 20 + deck - 13, 3.4, 3.4) & h, 1); P([(-2, -15), (2, -13), (-2, -12)]); P([(2, 0), (2, -5), (5, -8), (8, -5), (8, 0)]); s.put(s.O(28, 20 + deck - 10, 2.8, 2.8) & h, 1); P([(3, -11), (0, -9), (3, -8)])
    if kind == 'bell': s.line([(24, 0), (24, 15)], 1, 2, h); m = s.M([(21, 14), (26, 14), (28, 21), (31, 26), (17, 26), (20, 21)]) & h; s.put(m, 1); s.put(m & (s.xx < 21), 3); s.put(s.O(24, 27.5, 2, 2) & h, 1)
    if kind in ('baker', 'two'): [s.put(s.M([(24 + q * r, 20 - 9), (24 + q * (r - 9), 20 - 9), (24 + q * (r - 5), 20), (24 + q * (r - 3), 20 + deck), (24 + q * (r + 2), 20 + deck)]) & h, c) for q, c in ((-1, 8), (1, 7))]; s.put((y >= -10) & (y < -8) & (d < r + 1), 2)      # the cloth is drawn aside
    if kind in ('boy', 'rope'): [(s.put(k, 3), s.put(k & (s.yy == y0), 5)) for y0 in (11,) for k in [(s.yy >= y0) & (s.yy < y0 + 3) & (x < -r + 7) & (d < r + 2)]]           # a rest of a board
    s.put((s.yy == 20 + deck) & (np.abs(x) < 22), 11); s.put((s.yy == 21 + deck) & (np.abs(x) < 16), 10); keep(s, name)
def windows():
    for n, r, deck, kind, cx, y0, when in (('win_boy', 14.7, 8, 'boy', 33, 13, 'start'), ('win_baker', 15.3, 11, 'baker', 62.5, 14.5, '10 sparks'), ('win_rope_man', 13.3, 9, 'rope', 70.625, 14.5, 'after the Weigher'), ('win_house_8', 15.7, 12, 'two', 8, 19.5, 'birds_3'), ('win_torn', 15.3, 11, 'bell', 36, 33, 'after the Bell Line, over wax_gone')): pane(n, r, deck, kind); place(n, 'Town', cx - 1.5, y0 - 2 / 16, [3, (22 + deck) / 16], -3, when=when, centre=[cx, y0 + deck / 16], light=3)
def ring(s, x, y, w, c, lit, dark):                      # x, y: the nail. A ring hangs from it
    a, b = x - (w - 1) // 2, y + 1; k = (s.xx >= a) & (s.xx < a + w) & (s.yy >= b) & (s.yy < b + w); q = (s.xx > a) & (s.xx < a + w - 1) & (s.yy > b) & (s.yy < b + w - 1); co = ((s.xx == a) | (s.xx == a + w - 1)) & ((s.yy == b) | (s.yy == b + w - 1)) if w > 3 else k & False; e = k & ~q & ~co; s.put(e, c); s.put(e & (s.xx == a), lit); s.put(e & (s.yy == b + w - 1), dark)
GONE = ((1, 4), (4, 2), (2, 7), (5, 8))                  # column, row: a nail without a ring
def hall():
    R = np.random.default_rng(4)
    # the counter: bread was cut and weighed here until the wood was hollow
    s = new(46, 42, H_); top = np.round(20 + 5 * np.exp(-((s.xx - 27) / 9.) ** 2)); b = (s.xx >= 2) & (s.xx < 44) & (s.yy > top + 4); s.put(b, 2); [s.put(b & (s.xx >= a) & (s.xx < a + 9), c) for a, c in ((2, 4), (11, 3), (20, 3), (29, 2), (38, 2))]; [s.put(b & (s.xx == a), 0) for a in (10, 19, 28, 37)]; s.put(b & (s.yy == np.round(top + 5)), 0); k = (s.xx >= 2) & (s.xx < 44) & (s.yy >= 38); s.put(k, 1); s.put(k & (s.yy == 38), 4); s.put(k & (s.yy == 41), 0); [s.put(b & (s.xx == a) & (s.yy == 34), 0) for a in (5, 14, 23, 32, 40)]
    t = (s.yy >= top) & (s.yy < top + 5); s.put(t, 4); s.put(t & (s.yy == top), 6); s.put(t & (s.yy == top + 1), 5); s.put(t & (s.yy == top + 4), 1); s.put((s.xx >= 20) & (s.xx < 35) & (s.yy == top), 19); s.put(t & ((s.xx == 0) | (s.xx == 45)), 1)
    k = s.O(7.5, 18, 5.4, 3.4) & (s.yy < 20); s.put(k, 3); s.put(k & (s.yy < 17), 5); s.put(k & (s.yy == 19), 2); s.put(k & ((s.xx == 5) | (s.xx == 8)) & (s.yy < 18), 2)                                          # one loaf
    s.put((np.abs(s.xx - 27) < 5) & (s.yy >= 23) & (s.yy < 25), 0); s.put((np.abs(s.xx - 27) < 1) & (s.yy >= 3) & (s.yy < 24), 10); s.put((s.xx == 28) & (s.yy >= 3) & (s.yy < 24), 2); s.line([(16, 9), (27, 6), (39, 3)], 10, 2); s.put(s.O(27.5, 4, 2, 2), 11)
    for x, y, c in ((16, 9, 1), (39, 3, 0)): yy = y + 8; s.line([(x, y + 1), (x - 4, yy)], 3); s.line([(x, y + 1), (x + 4, yy)], 3); s.put((np.abs(s.xx - x) < 6) & (s.yy == yy), 10); s.put((np.abs(s.xx - x) < 4) & (s.yy == yy + 1), 4)
    s.put((np.abs(s.xx - 16) < 2) & (s.yy >= 14) & (s.yy < 17), 17); s.put((s.xx == 15) & (s.yy == 14), 18); s.put(s.O(39.5, 9.6, 3.4, 2.2) & (s.yy < 11), 3); s.put((s.xx >= 38) & (s.xx < 41) & (s.yy == 8), 5); keep(s, 'counter')       # an iron is heavier than a bread
    # the nails: small in the room, and the same wall close by
    def wall(w, h, x0, y0, dx, dy, sizes, big):
        s = new(w, h, H_); n = 3
        for j in range(n): a, b_ = j * w // n, (j + 1) * w // n; k = (s.xx >= a) & (s.xx < b_) & (s.yy >= (j * 2 % 3) * (1 + big)) & (s.yy < h - (j * 5 % 3) * (1 + big)); s.put(k, 1); s.put(k & (s.xx == a), 2); s.put(k & (s.xx == b_ - 1), 0); s.put(k & ~s.move(k, 0, 1), 3); s.put(k & ~s.move(k, 0, -1), 0)
        if big:
            for x, y, l in ((9, 20, 30), (22, 90, 40), (40, 52, 26), (52, 120, 30), (70, 14, 34), (88, 84, 44)): s.line([(x, y), (x + 1, y + l // 2), (x, y + l)], 0)
        for r_ in range(10):
            for c in range(6):
                x, y = x0 + c * dx, y0 + r_ * dy; z = sizes[0 if r_ < 4 else 1 if r_ < 7 else 2]; tone = ((10, 11, 3), (5, 6, 2), (17, 18, 16))[(c * 2 + r_ * 5 + c * r_) % 3]
                if (c, r_) in GONE:
                    if big: k = (np.hypot(s.xx - x, s.yy - y - z / 2) < z / 2 + .5) & (np.hypot(s.xx - x, s.yy - y - z / 2) > z / 2 - 1.5); s.put(k, 2); s.put((np.abs(s.xx - x) < 2) & (np.abs(s.yy - y) < 2), 19); s.put((s.xx == x + 2) & (np.abs(s.yy - y) < 2), 0)
                    else: s.put((np.abs(s.xx - x) < 3) & (s.yy >= y) & (s.yy < y + 5), 0); s.put((s.xx == x) & (s.yy >= y) & (s.yy < y + 2), 19)
                    continue
                if big:
                    q = np.hypot(s.xx - x, s.yy - y - z / 2); k = (q < z / 2 + .6) & (q > z / 2 - 1.9); s.put(s.move(k, 1, 1) & ~k, 0); s.put(k, tone[0]); s.put(k & (s.xx - x + s.yy - y - z / 2 < -z * .35), tone[1]); s.put(k & (s.xx - x + s.yy - y - z / 2 > z * .35), tone[2]); s.put((np.abs(s.xx - x) < 2) & (np.abs(s.yy - y) < 2), 9); s.put((s.xx == x + 1) & (s.yy == y + 1), 4)
                else: ring(s, x, y, z, *tone); s.put((s.xx == x) & (s.yy == y), 9)
        return s
    wall(36, 66, 3, 3, 6, 6, (5, 4, 3), 0).save(f'{OUT}/nails.png'); wall(96, 160, 8, 7, 16, 15, (12, 9, 7), 1).save(f'{OUT}/nails_close.png')
    # stones that were tied to legs, and did not help
    s = new(38, 24, H_)
    for i, (x, y, a, b, c) in enumerate(((14, 8, 6.4, 5, 17), (8, 14, 6, 5, 16), (20, 14, 6.2, 5, 17), (13, 16, 4.6, 4, 17), (5, 20, 4.4, 3.4, 17), (14, 20, 5.6, 3.6, 16), (24, 20, 4.8, 3.4, 17), (34, 20.4, 3.4, 2.8, 17))):
        m = knob(s, x, y, a, b, c, 18, 16 if c == 17 else 20, 20 + i); s.put(m & (np.abs(s.xx - x - (i % 3) + 1) < 1), 9 if i % 2 else 6); i % 2 == 0 and s.put(m & (s.yy == int(y)), 6)
        i in (0, 1, 2) and s.put((np.abs(s.xx - x) < 2) & (s.yy == int(y - b)), 19)
    for p in ([(14, 3), (18, 1), (22, 3), (23, 7), (20, 9)], [(24, 16), (28, 15), (30, 18), (28, 21), (31, 22)], [(7, 9), (3, 8), (1, 12), (3, 15)]): s.line(sp(p, 6), 9)
    s.a[23] = np.where(s.a[22] >= 0, 0, s.a[23]); keep(s, 'stones')
    # coats, the biggest first. The little one between the two smallest is not here
    s = new(50, 44, H_); r_ = s.yy < 4; s.put(r_ & (s.yy > 0), 2); s.put(s.yy == 1, 4); s.put(s.yy == 3, 0); [s.put(r_ & (np.abs(s.xx - a) < 1.6), 4) for a in (2, 22, 47)]; hooks = (6, 17, 27, 36, 44)
    for i, (x, w, h, c, l, d) in enumerate(((6, 6., 38, 20, 21, 1), (17, 5.6, 33, 7, 8, 1), (27, 5., 27, 3, 5, 1), (None,) * 6, (44, 3.8, 16, 9, 19, 3))):
        if x is None: continue
        m = s.M([(x - 1.5, 6), (x + 1.5, 6), (x + w * .8, 9), (x + w, 13), (x + w * .86, 5 + h * .55), (x + w, 4 + h), (x + w * .3, 3 + h), (x - w * .4, 5 + h), (x - w, 3.4 + h), (x - w * .86, 5 + h * .55), (x - w, 13), (x - w * .8, 9)]); s.put(s.move(m, 1, 0) | s.move(m, -1, 0) | s.move(m, 0, 1), 0); s.put(m, c); s.put(m & (s.xx < x - w * .45), l); s.put(m & (s.xx > x + w * .5), d); s.put(m & (s.xx == x) & (s.yy > 10), 0 if i == 0 else d); s.put(m & (s.xx == int(x + w * .3)) & (s.yy > 8 + h * .5), d)
        sl = m & (s.yy > 11) & (s.yy < 5 + h * .62); s.put(sl & (s.xx == int(x - w * .5)), d); s.put(s.M([(x - 2.5, 7), (x + 2.5, 7), (x, 12)]) & m, 0); s.put((s.yy == 7) & (np.abs(s.xx - x) < 3), l)
        if i == 0: k = m & (s.xx >= x + 1) & (s.xx < x + 5) & (s.yy >= 30) & (s.yy < 35); s.put(k, 3); s.put(k & (s.yy == 30), 5)
        if i == 2: s.put(m & (s.yy > 2 + h) , 7)
    for i, x in enumerate(hooks): s.put((s.xx == x) & (s.yy >= 3) & (s.yy < 7), 10); i == 3 and (s.put((s.xx == x) & (s.yy >= 3) & (s.yy < 9), 11), s.put((s.yy == 9) & (s.xx > x - 3) & (s.xx < x), 11), s.put((s.xx == x - 3) & (s.yy > 6) & (s.yy < 9), 11))
    s.save(f'{OUT}/coats.png')
    s = new(20, 18, H_); [s.line([(a, 5), (b, 17)], 1, 2) for a, b in ((10, 10),)]; [s.line([(a, 5), (b, 17)], c, 2) for a, b, c in ((5, 2, 3), (14, 17, 4))]; s.put((s.yy == 12) & (s.xx >= 4) & (s.xx < 16), 2); t = (s.yy >= 2) & (s.yy < 6) & (s.xx >= 1) & (s.xx < 19); s.put(t, 3); s.put(t & (s.yy == 2), 6); s.put(t & (s.yy == 5), 1); s.put((s.yy == 2) & (s.xx > 6) & (s.xx < 13), -1); s.put((s.yy == 3) & (s.xx > 5) & (s.xx < 14), 6); s.put(t & (s.xx == 18) & (s.yy > 2), 5); keep(s, 'stool')
    for n, x, y, w, h, o in (('counter', 110.4, 61, 46, 42, -5), ('nails', 117.375, 62.6, 36, 66, -5), ('stones', 120.4, 61, 38, 24, -5), ('coats', 123.8, 62.1, 50, 44, -5), ('stool', 184.5 - .625, 61, 20, 18, -5)): place(n, 'Town', x, y, [w / 16, h / 16], o)
    place('nails_close', 'Town', 0, 0, [6, 10], 0, show=False, use='only for a near picture; too big for the 39 dots between two windows')
def bridge():
    for n, sx in (('bridge_end_left', 1), ('bridge_end_right', -1)):          # dot row 6 is where he walks; dot 0 (or the last) is the end of the strip
        s = new(26, 40, PL); X = lambda a: a if sx > 0 else 25 - a; L = lambda p, c, w=1: s.line([(X(a), b) for a, b in p], c, w); Q = lambda p, c: s.poly([(X(a), b) for a, b in p], c)
        m = Q([(0, 6), (7, 6), (10, 7), (6, 8), (9, 10), (4, 9), (0, 10)], 4); s.put(m & (s.yy == 6), 6); s.put(m & (s.yy == 9), 1)            # a split board
        if sx > 0:
            L(sp([(0, 9), (7, 12), (12, 18), (13, 24)], 8), 0, 3); L(sp([(0, 9), (7, 12), (12, 18), (13, 24)], 8), 4); m = Q([(10, 22), (15, 20), (21, 35), (16, 37)], 3); s.put(m & ~s.move(m, 1, 0), 5); s.put(m & ~s.move(m, -1, 0), 1); L([(12, 21), (14, 25)], 0, 2); L([(17, 35), (18, 39)], 3); L([(20, 34), (21, 37)], 3)
            L(sp([(0, 1), (6, 3), (9, 8), (16, 11)], 8), 2); L([(16, 11), (19, 11)], 5); L([(16, 11), (18, 14)], 5)
        else: L(sp([(0, 9), (4, 13), (6, 20), (5, 28)], 8), 0, 3); L(sp([(0, 9), (4, 13), (6, 20), (5, 28)], 8), 4); L([(5, 28), (3, 33)], 5); L([(5, 28), (7, 34)], 5); L([(5, 28), (5, 31)], 4); L(sp([(0, 1), (4, 4), (5, 10)], 6), 2); L([(5, 10), (7, 13)], 5); L([(5, 10), (4, 13)], 5)
        keep(s, n); place(n, 'Town', 70.1 if sx > 0 else 72.9 - 26 / 16, 35.5 - 33 / 16, [26 / 16, 2.5], 4)
    s = new(72, 7, H_); m = s.M(sp([(13, 7), (20, 5), (30, 3), (42, 2.4), (52, 4), (62, 5.4), (72, 6.8)], 6) + [(72, 7)]); s.put(m, 5); s.put(m & (s.yy == 6), 2); s.put(m & ~s.move(m, 0, 1), 11)           # the grain that was left: in a market with nobody in it
    for i, (x, y) in enumerate(((22, 5), (27, 4), (31, 5), (36, 4), (41, 5), (40, 3), (46, 4), (51, 5), (56, 6), (34, 6), (47, 6), (25, 6))): s.put(m & (s.yy == y) & (s.xx >= x) & (s.xx < x + 2), (11, 3, 22)[i % 3])
    for x in (61, 66, 70, 57): s.put((s.yy == 6) & (s.xx >= x) & (s.xx < x + 2), 11)
    k = s.M([(0, 6.9), (1, 3), (5, 1), (11, 0), (15, 2), (19, 1), (20, 4), (17, 6.9)]); s.put(k, 9); s.put(k & (s.yy > 4), 3); s.put(k & ((s.xx == 6) | (s.xx == 11)) & (s.yy > 1), 4); s.put(k & (s.xx > 15), 2); s.put(k & (s.yy == 6), 1); keep(s, 'grain'); place('grain', 'Town', 96.9, 34, [4.5, 7 / 16], -3)
def seal(s, x, y, squash=0):                             # a crown, and the one fire over it
    r = 8.4; d = np.hypot(s.xx + .5 - x, (s.yy + .5 - y) * (1 + squash)); k = d < r; s.put(k, 2); s.put(k & (d > r - 1.4), 4); s.put(k & (d > r - 1.4) & (s.xx + s.yy > x + y + 2), 1); s.put(k & (d > r - 2.4) & (d <= r - 1.4), 1)
    for p in ([(-5, 5), (-5, -1), (-2.6, 2), (0, -1), (2.6, 2), (5, -1), (5, 5)],): s.put(s.M([(x - .5 + a, y - .5 + b * (1 - squash * .6)) for a, b in p]) & k, 5)
    s.put(s.O(x, y - 3.4 * (1 - squash * .6), 1.6, 2.6) & k, 6)
def wax():                                               # the middle of the hole is dot (22, 19), the deck is row 30
    for n in ('wax_shut', 'wax_melt_1', 'wax_melt_2', 'wax_melt_3', 'wax_gone'):
        i = ('wax_shut', 'wax_melt_1', 'wax_melt_2', 'wax_melt_3', 'wax_gone').index(n); s = new(44, 42, WX); d = np.hypot(s.xx + .5 - 22, s.yy + .5 - 19); wob = 16.8 + np.sin(np.arctan2(s.yy - 19, s.xx - 22) * 5 + 1) * .6
        full = (d < wob) & (s.yy < 30); line = {0: -99, 1: 4, 2: 15, 3: 23, 4: 27}[i] + 2.4 * np.sin(s.xx * .55 + i) + 2. * np.sin(s.xx * .23 + 2 * i); ringm = (d > 14.6) & full; m = full & (s.yy > line) | ringm & (s.yy > line - (14 if i < 4 else 0)) ; pool = {0: 0, 1: 15, 2: 18, 3: 20, 4: 20}[i]
        for a, l in ((9, 4), (15, 7), (23, 5), (30, 8), (35, 3)): l += i if i < 4 else 2; m |= (np.abs(s.xx - a) < 1.6) & (s.yy >= 27) & (s.yy < 30 + l) & ((i > 0) | (a in (15, 30))); m |= s.O(a + .5, 30 + l, 2, 1.8) & ((i > 0) | (a in (15, 30)))
        if pool: m |= (np.abs(s.xx - 22) < pool) & (s.yy >= 28) & (s.yy < 31)
        s.put(s.move(m, 1, 0) | s.move(m, -1, 0) | s.move(m, 0, 1), 0); s.put(m, 3); s.put(m & (s.xx - 22 + s.yy - 19 > 11), 2); s.put(m & ~s.move(m, 1, 2), 4); s.put(m & ~s.move(m, -1, -2), 1)
        if i == 0: [s.put(s.S(sp(p, 6), 2.) & m, 4) for p in ([(11, 9), (9, 15), (10, 23)], [(32, 8), (35, 14), (34, 20)])]; [s.put(s.S(sp(p, 6), 1.) & m, 2) for p in ([(13, 9), (11, 16), (12, 24)],)]
        if i in (1, 2, 3): hot = m & ~s.move(m, 0, 2) & (s.yy > 3) & (s.yy < 27) & (np.abs(s.xx - 22) < 17); s.put(hot, 5); s.put(m & ~s.move(m, 0, 1) & (np.abs(s.xx - 22) < 13) & (s.yy > 3) & (s.yy < 30), 6)
        if i == 0: seal(s, 22, 18)
        if i == 1: seal(s, 22, 20, .15)
        if i == 2: seal(s, 21, 24, .8)
        keep(s, n, 3)
    place('wax_shut', 'Town', 36 - 22 / 16, 33.7 - 23 / 16, [44 / 16, 42 / 16], -3, melts=['wax_melt_1', 'wax_melt_2', 'wax_melt_3', 'wax_gone'], seconds=.25, centre=[36, 33.7])
def shadow():
    s = new(80, 8, '5c3830 1b0a10 2e131a 8e2f33'.split()); s.put(s.O(40, 4, 31, 2.9), 0); s.save(f'{OUT}/her_shadow_follow.png'); s.a[:] = -1; s.put(s.O(40, 4, 40, 4), 3); s.put(s.O(40, 4, 38, 3.1), 2); s.put(s.O(40, 4, 32, 2.2), 1); s.save(f'{OUT}/her_shadow_still.png')
    for n in ('follow', 'still'): place(f'her_shadow_{n}', 'Town', 0, 0, [5, .5], 4, show=False, use='in place of her_shadow, same middle')
def main():
    king_light()
    for n in ('lamps', 'windows', 'hall', 'bridge', 'wax', 'shadow'): n in globals() and globals()[n]()
    json.dump(dict(units='16 dots = 1 unit', at='lower left corner of the picture', pieces=PIECES), open(f'{OUT}/story.json', 'w'), indent=1); print('story.json', len(PIECES))
if __name__ == '__main__': main()
