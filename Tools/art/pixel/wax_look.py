# How the house of wax looks (after wax() in worlds.py, the picture he liked): an amber hall, candles without number behind, those who came before him caught in the pillars.
import numpy as np; import worlds as w; from worlds import noise, curve, edge
from scipy import ndimage as nd
FAR, MID, RED = ('b4681f', 'cc822c', 'de983e', 'f0b45a'), ('8a5832', 'b07a46', 'cc9a5c', 'ecc68a'), ('541620', '78202a', '98343a', 'c2584c')
NEAR, LINE = ('b98a50', 'e2bd80', 'f8e4b4', 'fff6d8'), '43201c'
def amber(p):
    d = np.hypot((w.xx - 330) / 1.5, w.yy - 250) / 330 + (noise(90, 3, 8) - .5) * .16; p.put(d > -9, '7a3a16'); [p.put(d < a, c) for a, c in ((.95, '94481b'), (.76, 'b2601f'), (.58, 'cc7a28'), (.40, 'e0983a'), (.22, 'f0b458'))]
def fire(p, x, y, s=1.): e = np.hypot((w.xx - x) / (2.6 * s), (w.yy - y + 4 * s) / np.where(w.yy < y - 4 * s, 6.5 * s, 3.4 * s)); p.put(e < 1, 'ff9a2a'); p.put(e < .68, 'ffd860'); p.put(e < .36, 'fffbe0')
def candle(p, x, y, r, c, sd, base=9999, lit=True):       # its top has run, its sides have run over that; what leaves the sheet at one end comes in at the other
    for X in ((x, x - w.W, x + w.W) if x < 40 or x > w.W - 40 else (x,)):
        q = np.random.default_rng(sd); m = (np.abs(w.xx - X) < r / 2) & (w.yy > y + 2 * np.sin(w.xx * .9 + sd)) & (w.yy < base); p.put(m, c[1]); p.put(m & (w.xx < X - r * .22), c[2]); p.put(m & (w.xx > X + r * .2), c[0]); p.put(m & (w.yy < y + 7), c[3])
        for k in range(int(r // 5) + 1): dx = X - r / 2 + k * 5 + 1; L = q.integers(8, 60); g = ((np.abs(w.xx - dx) < 2) & (w.yy > y) & (w.yy < y + L) | (np.hypot(w.xx - dx, w.yy - y - L) < 2.7)) & (w.yy < base); p.put(g, c[2]); p.put(g & (w.xx > dx), c[1])
        if lit: p.put((np.abs(w.xx - X) < 1) & (w.yy > y - 4) & (w.yy < y + 2), '3a1a10'); fire(p, X, y - 3, .8 + r / 44)
def crowd(p):                                            # the thousands
    g = np.random.default_rng(3)
    for x in g.permutation(np.arange(6, w.W, 15)): candle(p, int(x), int(110 + 440 * abs(np.sin(x / 113. + .4)) ** .8 + g.integers(-60, 80)), int(g.integers(8, 13)), FAR, int(x))
def caught(p, x, y, f, s=1.6):                           # a wing, a beak, and the wax over them
    P = lambda a, b: (x + f * a * s, y + b * s); C, S, L = MID[2], MID[0], MID[3]
    m = p.poly(curve([P(0, 0), P(20, -30), P(44, -40), P(40, -16), P(28, 6), P(12, 16)]).tolist(), C); [p.line([P(5, 1), P(a, b)], S, 2) for a, b in ((40, -34), (40, -18), (30, 1))]; p.put(edge(m, 1) | edge(m, 2), L)
    X, Y = P(-3, -20); h = np.hypot(w.xx - X, w.yy - Y) < 9 * s; p.put(h, C); p.put(edge(h, 1) | edge(h, 2), L); p.poly([P(3, -26), P(26, -13), P(3, -14)], L); p.put(np.hypot(w.xx - P(0, 0)[0], w.yy - P(0, -21)[1]) < 2.6 * s, '4a2416')
    for a, b, k in ((14, -18, 22), (30, 2, 30), (39, -18, 24), (-6, -12, 26)): X, Y = P(a, b); q = (np.abs(w.xx - X) < 2) & (w.yy > Y) & (w.yy < Y + k * s) | (np.hypot(w.xx - X, w.yy - Y - k * s) < 3); p.put(q, C); p.put(q & (w.xx < X), L)
def pillars(p):                                          # candles that have grown together until they carry the roof
    for i, (cx, wd, top, n) in enumerate(((150, 110, 560, 8), (480, 70, 760, 5), (760, 96, -60, 7), (1090, 130, 660, 9), (1420, 110, 300, 8), (1660, 60, 780, 4))):
        q = np.random.default_rng(40 + i); xs = np.linspace(cx - wd / 2, cx + wd / 2, n)
        for k in q.permutation(n): candle(p, int(xs[k]), int(top + abs(xs[k] - cx) * 1.3 + q.integers(0, 40)), int(q.integers(14, 21)), RED if q.random() < .26 else MID, 100 * i + int(k))
    for x, y, f in ((790, 250, 1), (724, 560, -1), (796, 790, 1), (1456, 470, 1), (1384, 740, -1), (180, 760, 1)): caught(p, x, y, f)
def body(seed, left=True, right=True, under=False, gaps=()):     # a floor of wax: soft and light on top, old and dark below
    def fn(p):
        f = 3 + 1.6 * np.sin(w.xx / 23.) + 2 * noise(16, 2, seed)[:1]; n = (noise(60, 2, seed + 1) - .5) * 26; m = w.yy > f; p.put(m, 'e2bd80')
        for a, c in ((10, 'cfa264'), (26, 'b98a50'), (48, '96662f'), (84, '744426'), (140, '56301f'), (230, '40221b')): p.put(m & (w.yy + n * min(1, a / 60.) > a), c)
        g = np.random.default_rng(seed)
        for x in range(int(g.integers(20, 90)), w.W - 12, 110):                             # what ran down and set, now and then red
            k = int(g.integers(26, 80)); red = g.random() < .34; hw = int(g.integers(16, 34)); z = m & (np.abs(w.xx - x) < hw) & (w.yy < f + 4 + k * np.exp(-((w.xx - x) / (hw * .5)) ** 2) * (.55 + .45 * np.sin(w.xx * .8)))
            p.put(z, '8f1f22' if red else 'e2bd80'); p.put(z & (np.sin(w.xx * .8) > .5) & (w.yy > f + 3), 'b8332e' if red else 'f0d49c'); red and p.put(z & (w.yy < f + 3), 'dc6a4a')
        if under: t = w.H - 16 + 26 * np.maximum(0, noise(7, 1, seed + 5)[:1] - .45); cut = w.yy > t; p.put((w.yy > t - 3) & m, 'd8a868'); p.m[cut] = False
        for on, x, s in ((left, 0, 1), (right, w.W - 1, -1)):
            if on: q = m & ((w.xx - x) * s < 9 + 5 * np.sin(w.yy / 17. + seed)); p.put(q, '96662f'); p.put(q & ((w.xx - x) * s < 5), 'cfa264' if s > 0 else '744426'); p.put(q & ((w.xx - x) * s < 2), 'f8e4b4' if s > 0 else '9a6a3a')
        p.put(m & ~np.roll(m, 2, 0) & (w.yy < 12), 'fff6d8')
    return fn
def shelf(p):                                            # a board of wax with drops under it
    t = 11 + 13 * np.maximum(0, noise(7, 1, 4)[:1] - .45) * 2; m = (w.yy < t) & (np.minimum(w.xx, w.W - 1 - w.xx) > 2 - w.yy * .3); p.put(m, NEAR[1]); p.put(m & (w.yy > 6), NEAR[0]); p.put(m & (w.yy < 2), NEAR[3]); p.put(nd.binary_dilation(m) & ~m & (w.yy > 2), LINE)
def trunk(p):                                            # repeats downwards
    X = w.xx; p.put(X >= 0, NEAR[1]); p.put(X < 9, NEAR[2]); p.put(X > 32, NEAR[0]); p.put(X > 41, '96662f')
    for x, c, d in ((6, NEAR[3], 0), (15, NEAR[2], 1), (24, NEAR[0], 2), (36, '96662f', 3)): s = np.round(1.2 * np.sin(w.yy / w.H * 2 * np.pi + d)); p.put(np.abs(X - x - s) < 1.2, c)
    p.put((X < 1) | (X > w.W - 2), LINE)
def cap(p):                                              # the rim of a candle, run over; its upper edge is where he stands
    g = np.random.default_rng(6); m = (w.yy < 8) & (w.xx > 1) & (w.xx < w.W - 2)
    for x, k in ((5, 26), (12, 15), (20, 34), (29, 18), (37, 40), (45, 22), (51, 30)): m |= (np.abs(w.xx - x) < 3.4) & (w.yy < k) | (np.hypot(w.xx - x, w.yy - k) < 3.8)
    p.put(m, NEAR[2]); p.put(m & (w.xx > 36), NEAR[1]); p.put(m & ~np.roll(m, -2, 1), NEAR[0]); p.put(m & (w.yy < 3), NEAR[3]); p.put(nd.binary_dilation(m) & ~m & (w.yy > 1), LINE)
def roof(p):
    X = w.xx[0]; f = 34 + 22 * noise(70, 2, 3)[0] + 60 * np.maximum(0, noise(12, 1, 4)[0] - .55) * 2.2; r = w.yy < f; p.put(r, 'b98a50'); p.put(r & (w.yy < f - 8), '84522c'); p.put(r & (w.yy < f - 24), '56301f'); p.put(edge(r, -1) | edge(r, -2), 'f8dca0')
def chair(p):                                            # far away and small: the only thing in here that has not melted
    cx, by = w.W // 2, w.H - 2; D, E = '2a1216', '6a3024'; ha = np.hypot(w.xx - cx, w.yy - by + 82); p.put((ha < 62) & (ha > 58), 'fff0c0'); p.put((ha < 72) & (ha > 70), 'fbdc90')
    for r, y, c in ((44, 9, 'b98a50'), (33, 18, 'cfa264'), (22, 27, 'e2bd80')): m = (np.abs(w.xx - cx) < r) & (w.yy >= by - y) & (w.yy < by - y + 9); p.put(m, c); p.put(m & (w.yy < by - y + 2), 'fff6d8')
    o = by - 292; p.put((np.abs(w.xx - cx) < 12) & (w.yy > 212 + o) & (w.yy < 246 + o), D); p.poly([(cx - 12, 213 + o), (cx - 12, 204 + o), (cx - 6, 210 + o), (cx, 198 + o), (cx + 6, 210 + o), (cx + 12, 204 + o), (cx + 12, 213 + o)], D); p.put((np.abs(w.xx - cx) < 14) & (w.yy > 243 + o) & (w.yy < 249 + o), D)
    for a in (-12, 12): p.put((np.abs(w.xx - cx - a) < 1.6) & (w.yy > 230 + o) & (w.yy < 265 + o), D)
    p.put((np.abs(w.xx - cx) < 8) & (w.yy > 216 + o) & (w.yy < 240 + o), '8f1f22'); p.put((np.abs(w.xx - cx) < 8) & (w.yy > 216 + o) & (w.yy < 219 + o), 'c23a30'); p.put((np.abs(w.xx - cx) < 14) & (w.yy == 244 + o), E)
def molten(p):                                           # soft and hot: he sinks where he stands still
    f = 3 + 1.6 * np.sin(w.xx / 11.) + np.sin(w.xx / 4.3); m = w.yy > f; p.put(m, 'f2b44a'); p.put(m & (w.yy > 13 + 2 * np.sin(w.xx / 17.)), 'e0912e'); p.put(m & (w.yy > 24 + 2 * np.sin(w.xx / 13. + 2)), 'b9611f'); p.put(m & (w.yy < f + 3), 'fff6d8'); p.put(m & (w.yy >= f + 3) & (w.yy < f + 5), 'ffd98a')
    for x, y, r in ((22, 9, 3), (61, 12, 4), (104, 8, 3), (139, 13, 5), (187, 9, 3), (208, 15, 3)): e = np.hypot(w.xx - x, w.yy - y); p.put(e < r, 'ffd98a'); p.put(e < r - 1.5, 'f2b44a'); p.put(np.hypot(w.xx - x + 1, w.yy - y + 1) < 1, 'fffbe0')
def well(p):                                             # what is under the hall: old wax, and in it more of those who came before
    p.put((w.yy > 1 + 2 * np.sin(w.xx / 19.)) & (w.yy < 9), 'cfa264')
    n = (noise(70, 3, 12) - .5) * 60; p.put(w.yy > 4 + 2 * np.sin(w.xx / 19.), '744426'); [p.put(w.yy + n > a, c) for a, c in ((120, '5e3420'), (300, '47261c'), (520, '331a1a'), (760, '241218'))]
    for x, y, c in ((60, 60, '8a5432'), (190, 200, '744426'), (330, 90, '8a5432'), (480, 260, '6a3c24'), (120, 420, '56301f'), (400, 520, '43241d'), (260, 700, '331c1c')):          # runs down the wall
        L = 150; m = np.hypot(w.xx - x, (w.yy - y) * .5) < 9; p.put(m & (w.yy <= y), c); m = (np.abs(w.xx - x) < 9) & (w.yy > y) & (w.yy < y + L) | (np.hypot(w.xx - x, w.yy - y - L) < 11); p.put(m, c)
    keep = MID[:]
    for x, y, f, t in ((110, 250, 1, ('4a2a1e', '5e3622', '744830', '8c5c3a')), (420, 420, -1, ('3a201c', '4a2a20', '5c382a', '704834')), (180, 620, 1, ('2c181a', '38201e', '462a24', '563630'))):
        globals()['MID'] = t; caught(p, x, y, f, 2.2)
    globals()['MID'] = keep
