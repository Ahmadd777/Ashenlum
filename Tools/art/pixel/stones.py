# What the ground is made of, and what grows on it. A stone gives two pictures for the whole sheet: e, light on the upper left rim of every block and dark in
# the joint, and sh, a shade of its own for every block.
from room import *
from scipy.spatial import cKDTree
def rims(i, r):                                          # i: a number for every dot, the same all over one block
    e = np.zeros(i.shape); e[:, 1:][i[:, 1:] != i[:, :-1]] = .55; e[1:][i[1:] != i[:-1]] = 1; e[:, :-1][i[:, 1:] != i[:, :-1]] = -1; e[:-1][i[1:] != i[:-1]] = -1
    return e, r.normal(0, 1, 4096)[i % 4096]
def cells(sx, sy, jit=.42, warp=0):                      # broken rock: every dot belongs to the nearest seed
    def f(m, up, dn, r):
        h, w = m.shape; gy, gx = np.mgrid[-1:h // sy + 3, -1:w // sx + 3]; p = np.stack([(gx + .5 * (gy % 2) + r.uniform(-jit, jit, gx.shape)).ravel(), (gy + r.uniform(-jit, jit, gx.shape)).ravel()], 1); yy, xx = np.mgrid[0:h, 0:w].astype('f4'); o = warp * (noise(h, w, 24, r) - .5) if warp else 0
        i = np.zeros((h, w), 'i4'); q = m.nonzero(); i[q] = cKDTree(p).query(np.stack([((xx + o) / sx)[q], ((yy + o) / sy)[q]], 1), workers=-1)[1]; return rims(i, r)
    return f
def laid(bh, bw): return lambda m, up, dn, r: bricks(m, bh, bw, r)
def layers(t, wave=14, brk=60):                          # beds of stone, lying and slightly bent
    def f(m, up, dn, r):
        h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]; y = yy + wave * 2 * (noise(1, w, 150, r)[0] - .5)[None] + 5 * (noise(h, w, 34, r) - .5); edge = np.cumsum(r.uniform(.45, 1.7, h // 2) * t); k = np.searchsorted(edge, y); o = r.uniform(0, brk, 4096)[k % 4096]; return rims((k * 131 + ((xx + o + 7 * (noise(h, w, 20, r) - .5)) // r.uniform(brk * .5, brk * 1.8, 4096)[k % 4096]).astype('i4')).astype('i4'), r)
    return f
def roots(t):                                            # thick roots grown over each other
    def f(m, up, dn, r):
        h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]; a = noise(h, w, 110, r) * 5.2 + noise(h, w, 40, r) * 1.2; v = (yy * .8 + xx * .35) / t + a * 2.; k = np.floor(v).astype('i4'); u = v - k; e, sh = rims(k, r); return np.clip(e, -1, .3) + (.75 - 1.7 * u) * .9 + .5 * (noise(h, w, 5, r) - .5), sh
    return f
def plates(bh, bw):                                      # iron, riveted
    def f(m, up, dn, r):
        h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]; ky = yy // bh; o = r.integers(0, bw, 4096)[ky % 4096]; kx = (xx + o) // bw; e, sh = rims((ky * 977 + kx).astype('i4'), r); fy, fx = yy % bh, (xx + o) % bw; riv = ((fy == 4) | (fy == bh - 5)) & (fx % 9 == 4); e = np.where(riv, 1.5, e); e = np.where(np.roll(np.roll(riv, 1, 0), 1, 1), -.9, e); return e - .8 * (noise(h, w, 9, r) > .68), sh
    return f
def shelves(bh):                                         # books: spines between boards
    def f(m, up, dn, r):
        h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]; ky = yy // bh; fy = yy % bh; i = np.zeros((h, w), 'i4'); tall = np.zeros((h, w))
        for k in range(h // bh + 1): c = np.cumsum(r.integers(3, 9, w // 3)); j = np.searchsorted(c, np.arange(w), side='right'); i[k * bh:(k + 1) * bh] = k * 1013 + j; tall[k * bh:(k + 1) * bh] = r.choice((3, 4, 5, 7, 9, 99), len(c) + 1, p=(.3, .25, .2, .1, .08, .07))[j]
        e, sh = rims(i, r); e[(fy > 4) & (e < 0) & (fy < bh - 1)] *= .8; board = fy < 3; e = np.where(board, np.where(fy == 0, 1.4, np.where(fy == 2, -1.2, .4)), e); e = np.where(~board & (fy < tall), -1.9, e); band = ~board & ((fy == bh - 6) | (fy == bh - 7)) & (sh > .3); return np.where(band, 1.2, e), np.where(board, 0, sh * 2.)
    return f

# things that grow. A garden is a list of (chance for each 16 dots, function(s, x, y, r, T)); y is the first solid row (floor) or the first row of air (roof)
def lay(s, x, y, c, k=1.):
    x, y = int(x), int(y)
    if 0 <= x < s.w and 0 <= y < s.h: s.c[y, x] = c; s.al[y, x] = max(k, s.al[y, x])
def stroke(s, pts, c, w=1):
    for (a, b), (d, e) in zip(pts[:-1], pts[1:]):
        n = max(1, int(max(abs(d - a), abs(e - b))))
        for i in range(n + 1): [lay(s, round(a + (d - a) * i / n) + j, round(b + (e - b) * i / n), c) for j in range(w)]
def grass(cols, lo=3, hi=10, n=5):
    def f(s, x, y, r, T):
        for i in range(n):
            h = int(r.integers(lo, hi)); b = r.normal(.15, .3); q = cols[r.integers(0, len(cols))]; o = int(r.integers(-7, 8))
            for j in range(h): lay(s, x + o + b * j * j / hi, y - 1 - j, q)
    return f
def hang(cols, lo=8, hi=40, n=3, leaf=0):                # roots, vines, threads from the roof
    def f(s, x, y, r, T):
        for i in range(n):
            l = int(r.integers(lo, hi)); a = r.uniform(0, 6); q = cols[r.integers(0, len(cols))]; o = int(r.integers(-8, 9)); k = r.uniform(1, 3)
            for j in range(-3, l):
                px = x + o + k * np.sin(a + j / 9.); lay(s, px, y + j, q)
                if j < l * .35: lay(s, px + 1, y + j, q * .8)
                if leaf and j > 3 and j % 5 == 0: d = r.choice((-1, 1)); [lay(s, px + d * m, y + j + m // 2, q * 1.12) for m in range(1, leaf + 1)]
    return f
def chain(c, lo=20, hi=70, end=None):
    def f(s, x, y, r, T):
        l = int(r.integers(lo, hi))
        for j in range(-4, l): k = j % 6; [lay(s, x + d, y + j, c[1] if d < 1 else c[0]) for d in ((-1, 1) if k in (1, 2, 3) else (0,))]
        if end: end(s, x, y + l, r, T)
    return f
def thing(make, mat=None, n=5, sink=2, up=False, flip=False):         # a drawing out of puppet.py: n versions are made once, then laid down in turn
    kept = {}
    def f(s, x, y, r, T):
        if not kept:
            for i in range(n): kept[i] = make(np.random.default_rng(100 + i))[::-1 if flip else 1]
        c = kept[int(r.integers(0, n))]; c = c if up or r.random() < .5 else c[:, ::-1]; h, w = c.shape; ink = np.nonzero((c >= 0).any(1))[0]
        x0 = x - w // 2; y0 = y - ink[0] - sink if up else y - ink[-1] - 1 + sink; ramp = mat if mat is None or not isinstance(mat, str) else T[mat]
        yy0, xx0 = max(0, -y0), max(0, -x0); yy1, xx1 = min(h, s.h - y0), min(w, s.w - x0)
        if yy1 <= yy0 or xx1 <= xx0: return
        s.put(c, x0, y0, ramp); q = c[yy0:yy1, xx0:xx1] >= 0; s.al[y0 + yy0:y0 + yy1, x0 + xx0:x0 + xx1][q] = 1.
    return f

# drawings
def pebble(r): d = Dots(26, 16); [d.bone((x, 13 - k * .4), (x + r.uniform(1, 4), 13 - k * .5), k, k * .9, 'stone', amb=.16) for x, k in ((7, r.uniform(2, 4.5)), (14, r.uniform(1.5, 3)), (19, r.uniform(1.2, 2.2)))]; return d.done()
def boulder(r):
    d = Dots(64, 46); p = [(8 + r.uniform(-3, 3), 44), (6 + r.uniform(-2, 5), 28), (16 + r.uniform(-4, 4), 14 + r.uniform(-4, 6)), (32 + r.uniform(-6, 6), 7 + r.uniform(-3, 6)), (48 + r.uniform(-4, 4), 15 + r.uniform(-3, 6)), (57 + r.uniform(-4, 3), 30), (56, 44)]; d.flat(p, 'stone', 7, amb=.16); d.crease([(24 + r.uniform(-4, 4), 14), (28 + r.uniform(-3, 3), 26), (22 + r.uniform(-4, 6), 40)], .9, -.3); d.crease([(40, 16 + r.uniform(-3, 3)), (44 + r.uniform(-3, 3), 34)], .8, -.22); return d.done()
def ribs(r):                                             # what is left of a big bird: ribs that stand out of the ash
    d = Dots(96, 60); n = int(r.integers(4, 7))
    for i in range(n): x = 14 + i * 12 + r.uniform(-1, 1); h = 40 * np.sin(np.pi * (i + 1) / (n + 1)) + 10; a, b = (x, 58), (x + 5, 58 - h * .55); c = (x + 13, 58 - h); d.bone(a, b, 2.2, 1.9, 'bone', amb=.12); d.bone(b, c, 1.9, .9, 'bone', amb=.12)
    return d.done()
def skull(r):                                            # a bird's skull with an empty eye
    d = Dots(40, 24); d.bone((13, 13), (17, 13), 7.5, 7, 'bone', amb=.14); d.flat([(20, 7), (28, 11), (37, 20), (28, 18), (20, 19)], 'bone', 2.2, amb=.14); d.flat([(13, 18), (24, 19), (32, 22), (14, 22)], 'bone', 1.2, amb=.05, add=-.1); [d.dot(16 + a, 11 + b, 'ink' if 'ink' in KEYS else KEYS[0], 0) for a in range(4) for b in range(4) if (a, b) not in ((0, 0), (3, 3))]; return d.done()
def swords(r):
    d = Dots(56, 46)
    for i in range(int(r.integers(1, 4))): l = r.uniform(20, 30); a = -np.pi / 2 + r.uniform(-.35, .35); o = v2(14 + 13 * i, 44); R = lambda k, m=0: step(o, a, k) + v2(-np.sin(a), np.cos(a)) * m; d.flat([R(0, -1.4), R(l - 7, -1.7), R(l - 7, 1.7), R(0, 1.4)], 'iron', 1., amb=.05, add=-.2); d.flat([R(l - 7, -5), R(l - 5, -5), R(l - 5, 5), R(l - 7, 5)], 'iron', 1., amb=.1); d.bone(R(l - 5), R(l), 1.2, 1.1, 'rag'); d.bone(R(l + 1), R(l + 1.2), 1.6, 1.6, 'iron')
    return d.done()
def stump(r):                                            # a tree that burnt down to a splinter
    d = Dots(70, 84); x, h = 34, r.uniform(34, 70); t = r.uniform(5, 9); d.flat([(x - t - 9, 82), (x - t, 70), (x - t * .8, 82 - h * .8), (x - t * .3, 82 - h), (x, 82 - h * .84), (x + t * .5, 82 - h * .95), (x + t * .8, 82 - h * .7), (x + t, 70), (x + t + 10, 82)], 'wood', 4, amb=.12)
    for s in (-1, 1):
        if r.random() < .75: a = (x + s * t * .7, 82 - h * r.uniform(.45, .7)); b = (a[0] + s * r.uniform(8, 16), a[1] - r.uniform(4, 14)); d.bone(a, b, 2.4, 1.6, 'wood'); d.bone(b, (b[0] + s * r.uniform(1, 6), b[1] - r.uniform(5, 11)), 1.6, .8, 'wood')
    [d.crease([(x + q, 78), (x + q * .8, 82 - h * r.uniform(.4, .7))], .7, -.3) for q in (-t * .4, t * .35)]; return d.done()
def nest(r):                                             # a house that hung in the tree
    d = Dots(46, 74); y = 34; [d.crease([(23, 0), (23, y)], .8, 0)]; d.bone((23, 0), (23, y - 8), .8, .8, 'rag'); d.bone((23, y + 6), (23, y + 20), 13, 10, 'wood', amb=.10); d.flat([(5, y + 4), (23, y - 13), (41, y + 4), (34, y + 6), (12, y + 6)], 'wood', 3, amb=.2); [d.crease([(10 + r.uniform(-2, 2), y + 10 + 4 * i), (23, y + 13 + 4 * i), (36, y + 9 + 4 * i)], .6, -.25 if i % 2 else .15) for i in range(5)]; [d.dot(21 + a, y + 11 + b, KEYS[0], 0) for a in range(5) for b in range(5) if not (a in (0, 4) and b in (0, 4))]; return d.done()
def banner(r):
    d = Dots(30, 74); d.bone((3, 4), (27, 4), 1.4, 1.4, 'wood'); y = r.uniform(50, 68); d.flat([(5, 5), (25, 5), (24 + r.uniform(-1, 2), y - 12), (20, y), (16, y - 7), (12, y + 3), (8, y - 5), (5, y - 8)], 'rag', 2.4, amb=.16); d.crease([(11, 8), (12, y - 12)], .8, -.25); d.crease([(19, 8), (18, y - 12)], .8, -.22); return d.done()
def fern(r):
    d = Dots(60, 46); x = 30
    for i in range(int(r.integers(4, 7))): a = -np.pi / 2 + r.uniform(-1.1, 1.1); l = r.uniform(18, 38); p = [(x + np.cos(a) * l * t + 7 * np.sign(np.cos(a)) * t * t, 45 + np.sin(a) * l * t + 9 * t * t) for t in np.linspace(0, 1, 7)]; d.flat([p[0], (p[2][0], p[2][1] - 2.6), (p[4][0], p[4][1] - 2.6), p[6], (p[4][0], p[4][1] + 2.2), (p[2][0], p[2][1] + 2.4)], 'moss', 1.6, amb=.18, add=r.uniform(-.1, .1)); d.crease(p[1:6], .5, -.25)
    return d.done()
def bloom(r):                                            # a flower with a light in it
    d = Dots(34, 44); h = r.uniform(18, 34); b = r.uniform(-5, 5); p = [(17 + b * t * t, 43 - h * t) for t in np.linspace(0, 1, 5)]; [d.bone(p[i], p[i + 1], 1., 1., 'moss', amb=.05, add=-.1) for i in range(4)]; x, y = p[4]; [d.flat([(x, y + 3), (x + q * 7, y - 2), (x + q * 9, y - 8), (x + q * 2, y - 5)], 'moss', 1.4, amb=.45, add=.1) for q in (-1, 1)]; d.bone((x, y - 2), (x, y - 5), 2.6, 2., 'moss', amb=.8); d.flat([(17, 40), (26, 32), (31, 34), (24, 40)], 'moss', 1.2, amb=.05); return d.done()
def cage(r): d = Dots(36, 84); y = r.uniform(26, 44); d.bone((18, 0), (18, y), .8, .8, 'iron'); [d.crease([(18, y), (18 + q, y + 9), (18 + q, y + 34)], .7, 0) for q in (0,)]; [d.bone((18 + q * .45, y + 2), (18 + q, y + 11), .9, .9, 'iron') or d.bone((18 + q, y + 11), (18 + q, y + 34), .9, .9, 'iron') for q in (-12, -6, 0, 6, 12)]; d.bone((5, y + 35), (31, y + 35), 1.7, 1.7, 'iron', amb=.2); d.bone((8, y + 11), (28, y + 11), 1.2, 1.2, 'iron', amb=.2); d.bone((15, y + 31), (22, y + 31), 2.6, 1.8, 'bone', amb=.1); return d.done()
def reed(r):
    d = Dots(50, 92)
    for i in range(int(r.integers(3, 6))): x = 12 + i * 6 + r.uniform(-2, 2); h = r.uniform(40, 82); b = r.uniform(-8, 10); p = [(x + b * t * t, 91 - h * t) for t in np.linspace(0, 1, 6)]; [d.bone(p[k], p[k + 1], .9, .8, 'moss', amb=.1) for k in range(5)]; d.bone((p[5][0], p[5][1]), (p[4][0], p[4][1] - 3), 2.5, 2.7, 'wood', amb=.12)
    return d.done()
def cap(r):                                              # mushrooms
    d = Dots(48, 40)
    for i in range(int(r.integers(2, 4))): x = 12 + i * 12 + r.uniform(-2, 2); h = r.uniform(8, 24); k = r.uniform(5, 9); d.bone((x, 39), (x + 1, 39 - h), 1.7, 1.4, 'flesh', amb=.3); d.flat([(x - k, 40 - h), (x - k * .7, 40 - h - k * .7), (x, 40 - h - k), (x + k * .7, 40 - h - k * .7), (x + k, 40 - h), (x, 42 - h)], 'flesh', 3, amb=.18)
    return d.done()
def sac(r): d = Dots(34, 80); y = r.uniform(16, 40); d.bone((17, 0), (17, y), 1., 1.2, 'moss'); d.bone((17, y + 7), (17, y + 17), 6, 9, 'moss', amb=.22); d.bone((17, y + 19), (17, y + 19), 3.4, 3.4, 'moss', amb=.9); [d.bone((17 + q, y + 25), (17 + q * 1.4, y + 25 + r.uniform(6, 14)), .8, .6, 'moss') for q in (-4, 0, 4)]; return d.done()
def scrap(r):                                            # what fell off the machines
    d = Dots(60, 34); k = r.uniform(9, 14); x = 20; [d.flat([(x + np.cos(a - .2) * k, 24 + np.sin(a - .2) * k), (x + np.cos(a - .14) * k * 1.3, 24 + np.sin(a - .14) * k * 1.3), (x + np.cos(a + .14) * k * 1.3, 24 + np.sin(a + .14) * k * 1.3), (x + np.cos(a + .2) * k, 24 + np.sin(a + .2) * k)], 'iron', 1., amb=.1) for a in np.arange(8) * np.pi / 4 + .3]; d.bone((x, 24), (x, 24), k, k, 'iron', amb=.02); d.bone((x, 24), (x, 24), k * .4, k * .4, 'iron', amb=.2); d.bone((34, 32), (54, 28 - r.uniform(0, 8)), 2.6, 2.6, 'iron', amb=.1); d.flat([(38, 33), (44, 22), (52, 26), (50, 33)], 'iron', 2, amb=.14); return d.done()
def hook(r): d = Dots(26, 74); y = r.uniform(30, 48); d.bone((13, 0), (13, y), 1.1, 1.1, 'iron'); d.bone((13, y), (13, y + 5), 2.4, 2.4, 'iron', amb=.2); p = [(13 + 7 * np.sin(t), y + 14 - 8 * np.cos(t)) for t in np.linspace(0, 4.4, 9)]; [d.bone(p[i], p[i + 1], 1.9 - .13 * i, 1.8 - .13 * i, 'iron', amb=.1) for i in range(8)]; return d.done()
def books(r):
    d = Dots(44, 34); y = 33
    for i in range(int(r.integers(2, 6))): w = r.uniform(18, 28); x = 22 + r.uniform(-4, 4); h = r.uniform(3, 5.4); d.flat([(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)], ('blood', 'wood', 'moss', 'rag')[i % 4], 1.4, amb=.2, add=r.uniform(-.08, .12)); d.crease([(x - w / 2 + 3, y - h * .5), (x + w / 2 - 1, y - h * .5)], .5, .2); y -= h
    return d.done()
def candles(r):
    d = Dots(40, 32)
    for i in range(int(r.integers(3, 6))): x = 7 + i * 6 + r.uniform(-1, 1); h = r.uniform(6, 18); d.bone((x, 31), (x, 31 - h), 2.2, 2., 'bone', amb=.1, add=-.12); d.bone((x, 29 - h), (x + .3, 26 - h), 1.4, .6, 'bone', amb=1.1)
    return d.done()
def pages(r): d = Dots(50, 12); [d.flat([(x, 11), (x + 3, 8 - r.uniform(0, 3)), (x + 10, 8 - r.uniform(0, 2)), (x + 9, 11)], 'bone', 1., amb=.25, add=r.uniform(-.2, .1)) for x in r.uniform(1, 38, int(r.integers(2, 6)))]; return d.done()
def crystal(r):
    d = Dots(44, 40)
    for i in range(int(r.integers(3, 6))): x = 9 + 6 * i + r.uniform(-1, 1); a = -np.pi / 2 + (i - 2) * .2 + r.uniform(-.12, .12); l = r.uniform(10, 32); w = r.uniform(2, 3.6); o = v2(x, 39); n = v2(-np.sin(a), np.cos(a)); d.flat([o - n * w, step(o, a, l * .8) - n * w, step(o, a, l), step(o, a, l * .8) + n * w, o + n * w], 'iron', 1.2, amb=.2, lean=(-.2, 0)); d.crease([tuple(o), tuple(step(o, a, l))], .5, .3)
    return d.done()
def statue(r): return saint(int(r.integers(0, 2)))
