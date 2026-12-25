# One room of the ash country, in dots: five sheets that slide past each other. Far things are pale and flat, near things dark and full of detail, and
# behind the floor hangs light fog, so that whoever walks there is always seen.   py -3 room.py outfolder
import sys, os
from puppet import *
VW, VH, GW, FLOOR = 640, 360, 1280, 296
rng = np.random.default_rng(11)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16. + 1 / 32
C = lambda s: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()], 'f4')
SKY = C('1b2430 232f3b 2e3d48 3d4f57 52655f 6c7a69 8d9276 b2aa82 d6c594 f0dfae'); FOG = C('7d8874')[0]
def bay(h, w): return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
JAG = {}
def jag(h, w):                                           # small clumps instead of a checker weave: nobody lays a weave over large areas (pixel_picture.md 5)
    if (h, w) not in JAG: q = np.random.default_rng(77); g = nd.zoom(q.random((h // 3 + 2, w // 4 + 2)), (3, 4), order=1)[:h, :w]; JAG[h, w] = (g - g.min()) / (np.ptp(g) + 1e-6)
    return JAG[h, w]
def bands(f, n, mix=.8): h, w = f.shape; return np.clip(np.floor(np.clip(f, 0, .9999) * n + (jag(h, w) - .5) * mix * .55), 0, n - 1).astype('i4')      # a smooth field in n flat steps, whose borders are ragged by two dots
def noise(h, w, s, r=rng, oct=3):
    o = np.zeros((h, w)); a = 1.; t = 0
    for i in range(oct): g = r.random((int(h / s) + 3, int(w / s) + 3)); o += a * nd.zoom(g, s, order=1)[:h, :w]; t += a; a *= .5; s = max(1, s // 2)
    return o / t
class Sheet:
    def __init__(s, w, h=VH): s.w, s.h = w, h; s.c = np.zeros((h, w, 3), 'f4'); s.a = np.zeros((h, w), bool)
    def mask(s, f):                                      # f draws on a picture twice as fine
        im = Image.new('L', (s.w * 2, s.h * 2)); f(ImageDraw.Draw(im)); m = np.asarray(im.resize((s.w, s.h), Image.BOX)) > 120; return m
    def fill(s, m, ramp, tone, mix=.7): i = bands(tone, len(ramp), mix); s.c[m] = ramp[i][m]; s.a |= m
    def fog(s, top, bottom, most, n=6, col=FOG): f = np.clip((np.arange(s.h) - top) / (bottom - top), 0, 1)[:, None] * most * np.ones((1, s.w)); f = bands(f, n + 1, 1.) / n; s.c = s.c * (1 - f[..., None]) + col * f[..., None]
    def put(s, c, x, y, ramp=None, k=1.): h, w = c.shape; R = rgba(c); q = c >= 0; y0, x0 = max(0, -y), max(0, -x); y1, x1 = min(h, s.h - y), min(w, s.w - x); q = q[y0:y1, x0:x1]; s.c[y + y0:y + y1, x + x0:x + x1][q] = (R[y0:y1, x0:x1, :3][q] if ramp is None else ramp[(c[y0:y1, x0:x1][q] % N) * len(ramp) // N]) * k; s.a[y + y0:y + y1, x + x0:x + x1] |= q
    def save(s, p): Image.fromarray(np.dstack([np.clip(np.round(s.c), 0, 255), s.a * 255]).astype('u1')).save(p)
def across(m):                                           # for every dot: how far across its own piece of the row it is, 0 left 1 right, and how wide the piece is
    w = m.shape[1]; i = np.arange(w)[None] * np.ones((m.shape[0], 1)); l = np.maximum.accumulate(np.where(m, -1, i), 1); r = np.minimum.accumulate(np.where(m, w, i)[:, ::-1], 1)[:, ::-1]; return (i - l) / np.maximum(r - l, 1), r - l
def limbs(d, x, y, a, l, w, r, out, depth=0, bend=.35):  # a dead branch that splits
    n = max(3, int(l / 7)); w0 = w
    for i in range(n):
        a += r.normal(0, bend * .5); nx, ny = x + np.cos(a) * l / n, y + np.sin(a) * l / n; w1 = w0 * (1 - .55 * (i + 1) / n); d.line([(x * 2, y * 2), (nx * 2, ny * 2)], fill=255, width=max(1, int(w * 2))); d.ellipse([(nx - w1 / 2) * 2, (ny - w1 / 2) * 2, (nx + w1 / 2) * 2, (ny + w1 / 2) * 2], fill=255); x, y, w = nx, ny, w1
        if depth < 4 and i > 0 and r.random() < .55: limbs(d, x, y, a + r.choice((-1, 1)) * r.uniform(.5, 1.0), l * r.uniform(.35, .6), w * .6, r, out, depth + 1, bend)
    out.append((x, y))

def sky():
    s = Sheet(VW); yy, xx = np.mgrid[0:VH, 0:VW]; sx, sy = 452, 118; r = np.hypot((xx - sx) * .8, yy - sy); f = .06 + .60 * (yy / 300.) ** 1.25 + .46 * np.exp(-(r / 120.) ** 1.3) + .10 * (noise(VH, VW, 64) - .5); st = noise(VH // 5 + 1, VW, 40); st = np.repeat(st, 5, 0)[:VH]; f += .16 * (st - .5) * np.clip(1 - np.abs(yy - 170) / 170., 0, 1)
    i = bands(f, len(SKY), .9); s.c = SKY[i]; s.a[:] = True; disc = np.hypot(xx - sx, yy - sy); s.c[disc < 27] = SKY[9]; s.c[(disc < 27) & (disc > 24.5) & (xx > sx)] = SKY[8]; k = np.hypot(xx - sx - 6, yy - sy + 3) < 21; s.c[k] = SKY[2]; s.c[k & (np.hypot(xx - sx - 6, yy - sy + 3) > 19) & (xx < sx)] = SKY[6]         # the sun, with something before it
    return s

def far():                                               # the dead tree the birds lived in: nests like houses, a few still lit
    w = 760; s = Sheet(w); r = np.random.default_rng(5); ends = []; yy, xx = np.mgrid[0:VH, 0:w]
    def trunk(d):
        for cx, hw, y0, sd in ((250, 40, -10, 1), (640, 22, 30, 2), (30, 26, 10, 3)):
            q = np.random.default_rng(sd); pts_l, pts_r = [], []
            for y in range(y0, VH + 8, 8): u = (y - y0) / (VH - y0); k = hw * (.72 + .55 * max(0, u - .35) ** 2 * 3) + q.normal(0, hw * .05); o = np.sin(y / 60. + sd) * hw * .22; pts_l.append((2 * (cx + o - k), 2 * y)); pts_r.append((2 * (cx + o + k), 2 * y))
            d.polygon(pts_l + pts_r[::-1], fill=255)
            for y, a, l, t in ((70, -2.75, 170, .42), (120, -.35, 190, .45), (40, -.8, 130, .4), (165, 3.0, 120, .32), (205, -.15, 120, .26)): limbs(d, cx, y0 + y, a, l * hw / 34, hw * t, q, ends, 1, .30)
    m = s.mask(trunk); u, wd = across(m); bark = noise(VH, w, 6, r) * .5 + np.repeat(noise(VH // 16 + 1, w, 5, r), 16, 0)[:VH] * .5; s.fill(m, C('3c4e55 465a5e 526765 60756c 73846f'), .92 - .85 * u + .34 * (bark - .5), .8)
    nests = [(x, y) for x, y in ends if 30 < y < 210 and 10 < x < w - 10]; r.shuffle(nests); done = []
    for x, y in nests:
        if len(done) > 15 or any(abs(x - a) < 34 and abs(y - b) < 26 for a, b in done): continue
        done.append((x, y)); k = r.uniform(7, 12); n = s.mask(lambda d: (d.line([(2 * x, 2 * y), (2 * x, 2 * y + 8)], fill=255, width=3), d.ellipse([2 * (x - k), 2 * (y + 3), 2 * (x + k), 2 * (y + 3 + k * 1.7)], fill=255), d.polygon([(2 * (x - k * 1.25), 2 * (y + 5 + k * .5)), (2 * x, 2 * (y - 2)), (2 * (x + k * 1.25), 2 * (y + 5 + k * .5))], fill=255))); u, _ = across(n); s.fill(n, C('394a52 465a5e 556a66 697d6e'), .95 - .9 * u + .3 * ((yy % 3 == 0) - .5), .6); q = (np.abs(xx - x) < 2) & (np.abs(yy - y - 5 - k * .9) < 2.5); s.c[q] = C('2b3942' if len(done) % 3 else 'f0b860')[0]
    s.fog(40, 300, .62); return s

def gothic(d, x, y0, y1, w, on):                         # a pointed opening: two arcs that meet
    h = w * 1.05; pts = [(x - w / 2, y1)]
    for i in range(13): t = i / 12; a = np.pi - t * np.arccos(-.0) * .0 - t * 1.047; pts.append((x + w / 2 + w * np.cos(a), y0 + h * .9 - w * np.sin(a)))
    for i in range(13): t = 1 - i / 12; a = t * 1.047; pts.append((x - w / 2 + w * np.cos(a), y0 + h * .9 - w * np.sin(a)))
    d.polygon([(2 * a, 2 * b) for a, b in pts + [(x + w / 2, y1)]], fill=on)
def bricks(m, bh=9, bw=20, r=rng):                       # laid stone: 1 on the light edge of a block, -1 in the joint, and a shade for every block
    h, w = m.shape; e = np.zeros((h, w)); sh = np.zeros((h, w)); y = 0
    while y < h:
        k = int(bh + r.integers(-2, 3)); x = -int(r.integers(0, bw))
        while x < w:
            q = int(bw * r.uniform(.6, 1.5)); a, b = max(0, x), min(w, x + q); v = r.normal(0, 1); sh[y:y + k, a:b] = v; e[y:y + 1, a:b] = 1; 
            if a < w: e[y:y + k, a:a + 1] = np.maximum(e[y:y + k, a:a + 1], .6)
            if b > 0: e[y:y + k, b - 1:b] = -1
            e[y + k - 1:y + k, a:b] = -1; x += q
        y += k
    return e, sh
def mid():                                               # the hall that burnt: a row of pointed arches, broken at the top, cages still hanging in them
    w = 860; s = Sheet(w); r = np.random.default_rng(8); xs = [70 + 124 * i for i in range(7)]; prof = 62 + 60 * noise(1, w, 90, r)[0] + 26 * (noise(1, w, 14, r)[0] - .5); prof[300:470] += 60 * np.clip(1 - np.abs(np.arange(170) - 85) / 85., 0, 1) + 20; prof = np.round(prof / 5) * 5
    def f(d):
        d.polygon([(0, 2 * VH)] + [(2 * x, 2 * prof[x]) for x in range(w)] + [(2 * w, 2 * VH)], fill=255)
        for i, x in enumerate(xs): gothic(d, x, 128 + 4 * (i % 2), 330, 82, 0)
        for i, x in enumerate(xs[:-1]): d.ellipse([2 * (x + 62 - 10), 2 * 118, 2 * (x + 62 + 10), 2 * 138], fill=0)
    m = s.mask(f); e, sh = bricks(m, 9, 19, r); lit = m & ~np.roll(m, 3, 1); drk = m & ~np.roll(m, -4, 1); top = m & ~np.roll(m, 2, 0); yy, xx = np.mgrid[0:VH, 0:w]; t = .40 + .10 * sh + .10 * e + .30 * lit - .22 * drk + .30 * top + .16 * (noise(VH, w, 20, r) - .5); s.fill(m, C('26333b 303f46 3b4c50 4a5c5b 5f7067'), t, .45)
    c = s.mask(lambda d: [(d.line([(2 * x, 2 * 150), (2 * x, 2 * (y - 13))], fill=255, width=2), d.arc([2 * (x - 9), 2 * (y - 14), 2 * (x + 9), 2 * (y + 6)], 180, 360, fill=255, width=3), *[d.line([(2 * (x + o), 2 * (y - 5)), (2 * (x + o * .9), 2 * (y + 17))], fill=255, width=2) for o in (-9, -4.5, 0, 4.5, 9)], d.line([(2 * (x - 10), 2 * (y + 17)), (2 * (x + 10), 2 * (y + 17))], fill=255, width=5), d.ellipse([2 * (x - 4), 2 * (y + 9), 2 * (x + 3), 2 * (y + 16)], fill=255)) for x, y in ((xs[1] + 8, 200), (xs[4] - 10, 186), (xs[5] + 14, 214))]); s.c[c] = C('1f2a32')[0]; s.a |= c
    s.fog(110, 292, .82, 7, C('8b9379')[0]); return s

def saint(kind=0):                                       # a stone bird that prays with its wings shut before it
    d = Dots(76, 150); cx = 38; d.flat([(12, 150), (14, 132), (62, 132), (64, 150)], 'stone', 4, amb=.2); d.flat([(17, 132), (19, 124), (57, 124), (59, 132)], 'stone', 3, amb=.22); d.bone((cx, 58), (cx, 112), 13, 17, 'stone', amb=.10); d.bone((cx + 1, 42), (cx + 1, 56), 6, 9, 'stone', amb=.12)
    if kind == 0: d.bone((cx + 2, 30), (cx + 3, 36), 8, 8, 'stone', amb=.14); d.flat([(44, 28), (52, 33), (56, 46), (49, 41), (43, 41)], 'stone', 2.5, amb=.12)
    d.flat([(cx - 13, 44), (cx - 4, 36), (cx + 8, 38), (cx + 13, 50), (cx + 9, 56), (cx - 10, 58)], 'stone', 4, amb=.12)
    for s, add in ((-1, .06), (1, -.10)):
        for i in range(7): u = i / 6; d.flat([(cx + s * (15 - 2 * u), 50 + 6 * i), (cx + s * (20 - 3 * u), 60 + 6 * i), (cx + s * (13 - 9 * u), 104 + 3.4 * i), (cx + s * (5 - 4 * u), 96 + 3.6 * i), (cx + s * (6 - 3 * u), 56 + 6 * i)], 'stone', 2.4, amb=.12, add=add, shade=.16)
    for a in (((26, 60), (31, 70), (28, 82)), ((47, 88), (43, 97), (46, 108))): d.crease(a, .8, -.3)
    return d.done()

SOLID = [(0, 0, FLOOR, VH), (0, 0, 0, 0)]
FLOORS = [(0, 470, FLOOR), (470, 640, FLOOR - 32), (640, 1280, FLOOR)]                       # left, right, height of the ground
LEDGES = [(300, 396, 226), (700, 812, 218)]                                                  # wooden ledges, jumped through from below
def game():
    s = Sheet(GW); r = np.random.default_rng(21); yy, xx = np.mgrid[0:VH, 0:GW]; m = np.zeros((VH, GW), bool)
    for a, b, y in FLOORS: m[y:, a:b] = True
    wall = 1172 + np.round(10 * noise(VH, 1, 40, r)[:, 0] / 4) * 4; m |= xx > (wall[:, None] + np.where(yy < 150, -70 + yy * .30, 0)) ; m |= (xx < (30 + np.round(8 * noise(VH, 1, 30, r)[:, 0] / 4) * 4)[:, None]) & (yy < 175); ceil = 14 + 22 * noise(1, GW, 60, r)[0] + 34 * np.clip((np.arange(GW) - 900) / 300., 0, 1); m |= yy < np.round(ceil / 4) * 4
    e, sh = bricks(m, 14, 27, r); D = nd.distance_transform_edt(m); t = .60 + .045 * sh + .13 * e - np.clip(D / 46., 0, 1) * .62 + .16 * (noise(VH, GW, 12, r) - .5); top = m & ~np.roll(m, 1, 0); top[0] = False; dn = nd.distance_transform_edt(np.pad(m, ((0, 1), (0, 0)), constant_values=True))[:VH]; col = np.zeros((VH, GW))
    run = np.zeros(GW); air = np.where(m, 0, 1); below = np.zeros((VH, GW)); cnt = np.full(GW, 99.)
    for y in range(VH): cnt = np.where(m[y], cnt + 1, -1); below[y] = cnt
    below[:, :] = np.where(yy < ceil[None], 99, below); lefts = m & ~np.roll(m, 2, 1) & (below > 1); t += .24 * lefts; und = m & ~np.roll(m, -3, 0); t -= .22 * und; s.fill(m, C('0a0b11 11131b 1a1e27 262c35 363f46 4b5659 67736f'), t, .5)
    lip = 3 + np.round(2.4 * noise(1, GW, 7, r)[0]); g = m & (below >= 0) & (below < lip[None]) & (yy > 60); s.fill(g, C('4b5659 6f7b72 98a08a c2c3a2'), 1.02 - below / 5.2 + .25 * (noise(VH, GW, 4, r) - .5), .3)      # ash and old light lie on every top
    for x in range(8, GW - 130):                         # dry grass, bones, roots
        y = next(f for a, b, f in FLOORS if a <= x < b)
        if noise(1, GW, 30, np.random.default_rng(4))[0][x] > .52 and r.random() < .55: h = int(r.integers(3, 10)); b = r.normal(.15, .25); q = C('39443f 56635a 7f8a71')[r.integers(0, 3)]; [s.c.__setitem__((y - j, int(x + b * j * j / 8)), q) or s.a.__setitem__((y - j, int(x + b * j * j / 8)), True) for j in range(h)]
    for a, b, y in LEDGES:
        d = Dots(b - a + 24, 46)
        x = 6
        while x < b - a + 16: q = int(r.integers(17, 27)); d.flat([(x, 6 + r.integers(0, 2)), (min(x + q, b - a + 18), 6 + r.integers(0, 2)), (min(x + q, b - a + 18) - 1, 13), (x + 1, 13)], 'wood', 1.8, amb=.24, add=.06); x += q
        for i in range(6): x = int(r.integers(10, b - a + 14)); d.flat([(x - 1.2, 13), (x + 1.2, 13), (x + r.normal(0, 1.5), 13 + r.integers(6, 20))], 'rag', 1., amb=.15, add=-.05)
        s.put(d.done(), a - 12, y - 6)
        for x in (a + 6, b - 6):                         # it hangs from the roof on chains
            for yc in range(int(ceil[x]) - 4, y, 5): s.c[yc:yc + 3, x] = C('1a1e27')[0]; s.a[yc:yc + 3, x] = True; s.c[yc + 3:yc + 5, x - 1:x + 2] = C('363f46')[0]; s.a[yc + 3:yc + 5, x - 1:x + 2] = True
    for x, l, a in ((566, 30, -1.45), (590, 25, -1.72), (548, 21, -1.30)):       # swords of those who came before, stuck in the ground
        y = next(f for p, q, f in FLOORS if p <= x < q); d = Dots(40, 44); o = v2(20, 42); R = lambda k, m_=0: step(o, a, k) + v2(-np.sin(a), np.cos(a)) * m_; d.flat([R(0, -1.4), R(l - 7, -1.7), R(l - 7, 1.7), R(0, 1.4)], 'iron', 1., amb=.05, add=-.25); d.crease([R(1, -.9), R(l - 7, -1.1)], .8, .55); d.flat([R(l - 7, -5), R(l - 5, -5), R(l - 5, 5), R(l - 7, 5)], 'iron', 1., amb=.1, add=-.05); d.bone(R(l - 5), R(l), 1.2, 1.1, 'rag'); d.bone(R(l + 1), R(l + 1.2), 1.6, 1.6, 'iron', add=-.05); s.put(d.done(), x - 20, y - 41)
    d = Dots(120, 70); cx = 60                           # the hearth: a bowl between two stone wings
    for q in (-1, 1):
        for i in range(6): u = i / 5; a = -np.pi / 2 + q * (1.12 - .80 * u); b = v2(cx + q * (15 + 9 * (1 - u)), 60 - 8 * u); l = 24 + 24 * u; n = v2(-np.sin(a), np.cos(a)); d.flat([b - n * 3.2, step(b, a, l * .7) - n * 3.6, step(b, a, l) + n * q * 1.2, step(b, a, l * .7) + n * 3.2, b + n * 3.2], 'stone', 2.4, amb=.2, add=.06 * (q < 0), shade=.2)
    d.flat([(cx - 25, 54), (cx + 25, 54), (cx + 17, 66), (cx + 21, 70), (cx - 21, 70), (cx - 17, 66)], 'stone', 4, amb=.22); d.flat([(cx - 27, 51), (cx + 27, 51), (cx + 25, 56), (cx - 25, 56)], 'stone', 1.8, amb=.34); d.flat([(cx - 19, 51), (cx - 9, 48), (cx + 10, 48.5), (cx + 20, 51)], 'ash', 2, amb=.2); s.put(d.done(), HEARTH - 60, FLOOR - 69, C('0f1118 1f242b 333c40 4c5856 6c7970 96a08a'))
    return s
HEARTH = 1040
def near():                                              # pillars and saints a little behind him
    w = 1120; s = Sheet(w); r = np.random.default_rng(31); P = C('1d272f 27333b 334147 425253 566661')
    def col(d, x, k, y0): d.polygon([(2 * (x - k), 2 * y0), (2 * (x + k), 2 * (y0 + 9)), (2 * (x + k), 2 * VH), (2 * (x - k), 2 * VH)], fill=255); d.rectangle([2 * (x - k - 6), 2 * 282, 2 * (x + k + 6), 2 * VH], fill=255); d.rectangle([2 * (x - k - 3), 2 * 274, 2 * (x + k + 3), 2 * 283], fill=255)
    m = s.mask(lambda d: [col(d, *q) for q in ((36, 15, -10), (238, 16, 92), (640, 17, -10), (880, 15, 40), (1090, 18, -10))]); u, _ = across(m); e, sh = bricks(m, 16, 60, r); flute = (np.floor(u * 6) % 2 == 0) * .10; s.fill(m, P, .96 - .86 * u + flute + .10 * e + .05 * sh, .5)
    for x, k in ((420, 0), (770, 1), (985, 0)): s.put(saint(k), x - 38, 158, P)
    s.fog(170, 300, .55, 6, C('8b9379')[0]); return s
def front():                                             # black, between him and the player, only at the rims of the picture
    w = 1700; s = Sheet(w); r = np.random.default_rng(41); out = []
    def f(d):
        for x, a, l, k in ((-10, .22, 150, 14), (700, 2.5, 100, 9), (1180, .55, 110, 10), (1690, 2.9, 170, 15)): limbs(d, x, -6, a, l, k, r, out, 2, .30)
        x = 0
        while x < w:
            if noise(1, w, 90, np.random.default_rng(9))[0][int(x)] > .54: h = r.uniform(8, 25); b = r.normal(2, 5); d.polygon([(2 * x - 3, 2 * VH), (2 * x + 3, 2 * VH), (2 * (x + b), 2 * (VH - h))], fill=255)
            x += r.uniform(2, 5)
    m = s.mask(f); s.c[m] = C('07080d')[0]; s.a |= m; return s
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n, f in (('sky', sky), ('far', far), ('mid', mid), ('near', near), ('game', game), ('front', front)):
        if len(sys.argv) < 3 or n in sys.argv[2:]: f().save(f'{o}/{n}.png'); print(n, flush=True)
