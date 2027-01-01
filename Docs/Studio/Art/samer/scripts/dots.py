# A sheet of numbered colours that runs round: whatever leaves on the right comes in on the left. Every shape is a hard mask, nothing is ever mixed.
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)); lum = lambda c: .299 * c[0] + .587 * c[1] + .114 * c[2]; A = np.array; PAD = 500
def sp(p, n=10, closed=False):                           # a soft line through points
    p = [A(q, float) for q in p]; q = [p[-1]] + p + [p[0], p[1]] if closed else [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n): t = i / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o if closed else o + [p[-1]]
def along(p, step=1.):                                   # the same line in even steps
    p = A(p, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.linspace(0, d[-1], max(2, int(d[-1] / step) + 1)); return np.c_[np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])]
class Dots:
    def __init__(s, w, h, pal, fill=None, wrap=True): s.w, s.h, s.pal, s.wrap = w, h, list(pal), wrap; s.a = np.full((h, w), -1 if fill is None else fill, 'i2'); s.yy, s.xx = np.mgrid[0:h, 0:w]; s.clip = None
    def mask(s, f):                                      # f(d, X): X moves points onto the wide paper
        im = Image.new('1', (s.w + 2 * PAD, s.h)); f(ImageDraw.Draw(im), lambda p: [(float(x) + PAD, float(y)) for x, y in p]); m = np.asarray(im); o = m[:, PAD:PAD + s.w].copy()
        if s.wrap: o[:, s.w - PAD:] |= m[:, :PAD]; o[:, :PAD] |= m[:, PAD + s.w:]
        return o
    def put(s, m, c, clip=None):
        m = m if s.clip is None else m & s.clip; m = m if clip is None else m & clip; s.a[m] = c; return m
    def M(s, p): return s.mask(lambda d, X: d.polygon(X(p), fill=1))
    def poly(s, p, c, clip=None): return s.put(s.M(p), c, clip)
    def S(s, p, w):                                      # a stroke; w: one width or widths along it
        q = along(p); w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(np.atleast_1d(w))), np.atleast_1d(w))
        def f(d, X):
            Q = X(q)
            for (x, y), k in zip(Q, w):
                if k < 1.6: d.point((round(x), round(y)), fill=1)
                else: d.ellipse([x - k / 2, y - k / 2, x + k / 2 - .01, y + k / 2 - .01], fill=1)
            thin = [(round(x), round(y)) for (x, y), k in zip(Q, w) if k < 2.2]; len(thin) > 1 and w.max() < 2.2 and d.line(thin, fill=1)
        return s.mask(f)
    def stroke(s, p, w, c, clip=None): return s.put(s.S(p, w), c, clip)
    def line(s, p, c, w=1, clip=None): return s.put(s.mask(lambda d, X: d.line([(round(x), round(y)) for x, y in X(p)], fill=1, width=w)), c, clip)
    def oval(s, x, y, rx, ry, c, clip=None): return s.put(s.O(x, y, rx, ry), c, clip)
    def O(s, x, y, rx, ry): dx = np.abs(s.xx + .5 - x); dx = np.minimum(dx, s.w - dx) if s.wrap else dx; return (dx / rx) ** 2 + ((s.yy + .5 - y) / ry) ** 2 <= 1
    def move(s, m, dx, dy):
        m = np.roll(m, (dy, dx), (0, 1)); 
        if dy > 0: m[:dy] = 0
        if dy < 0: m[dy:] = 0
        if not s.wrap and dx > 0: m[:, :dx] = 0
        if not s.wrap and dx < 0: m[:, dx:] = 0
        return m
    def rim(s, m, dx, dy, c, clip=None): return s.put(m & ~s.move(m, dx, dy), c, clip)       # the side away from dx, dy
    def swap(s, m, table, only=None):                    # fog: every colour becomes its paler neighbour
        b = s.a.copy()
        for k, v in table.items(): b[m & (s.a == k)] = v
        s.a = b
    def clean(s, least=5, rounds=3):                     # no lonely dots: small patches take the colour round them
        for _ in range(rounds):
            big = np.concatenate([s.a] * 3, 1) if s.wrap else s.a; bad = np.zeros(big.shape, bool)
            for c in np.unique(big):
                l, n = nd.label(big == c, np.ones((3, 3))); z = np.bincount(l.ravel()); k = z < least; k[0] = False; bad |= k[l]
            if s.wrap: bad = bad[:, s.w:2 * s.w]
            if not bad.any(): return
            i = nd.distance_transform_edt(np.concatenate([bad] * 3, 1) if s.wrap else bad, return_distances=False, return_indices=True); g = big[i[0], i[1]]; s.a = np.where(bad, g[:, s.w:2 * s.w] if s.wrap else g, s.a)
    def image(s): P = A([hx(c) + (255,) for c in s.pal] + [(0, 0, 0, 0)], 'u1'); return Image.fromarray(P[s.a])
    def save(s, p): im = s.image(); im.save(p, optimize=True); print(p.split('/')[-1], im.size, len(np.unique(s.a[s.a >= 0])), 'colours', 'open' if (s.a < 0).any() else 'opaque'); return im
def bank(s, y, seed, n=7, lo=60, hi=220, rise=14, step=4):     # a bank of fog: long flat tongues with round ends, lying on each other. Everything under y is fog
    r = np.random.default_rng(seed); m = s.yy >= y
    for i in range(n):
        x = r.uniform(0, s.w); l = r.uniform(lo, hi); h = step * int(r.integers(1, max(2, rise // step + 1))); k = h
        while k > 0: m |= s.mask(lambda d, X: d.rounded_rectangle([*X([(x - l / 2, y - k)])[0], *X([(x + l / 2, y + 8)])[0]], radius=step, fill=1)); k -= step; l += r.uniform(14, 50); x += r.uniform(-20, 20)
    return m
def blade(s, a, b, w, bend, c, light=None, dark=None, broken=0, clip=None):       # one feather: shaft, two vanes, a tip that may be gone
    a, b = A(a, float), A(b, float); v = b - a; n = A([-v[1], v[0]]) / max(1, np.hypot(*v)); L = np.hypot(*v); q = along(sp([a, a + v * .5 + n * bend, b], 12), 1.); t = np.linspace(0, 1, len(q)); g = np.gradient(q, axis=0); g /= np.maximum(1e-6, np.hypot(*g.T))[:, None]; nn = np.c_[-g[:, 1], g[:, 0]]
    wd = w * np.minimum(1, .45 + t * 2.2) * np.sqrt(np.clip((1 - t) / .22, 0, 1)) / 2; P = np.r_[q + nn * wd[:, None], (q - nn * wd[:, None])[::-1]]; m = s.M(P)
    if broken: e = q[int(len(q) * (1 - broken))]; g0 = g[int(len(q) * (1 - broken))]; cut = (s.xx - e[0]) * g0[0] + (s.yy - e[1]) * g0[1] + np.abs(((s.xx * (-g0[1]) + s.yy * g0[0]) % 9) - 4.5) * 1.5 > 0
    else: cut = np.zeros_like(m)
    lit = s.move(m, 1, 0); back = s.move(m, -2 if w > 8 else -1, 0); whole = m; m = s.put(m & ~cut, c, clip)
    if light is not None: s.put(m & ~lit, light, clip)
    if dark is not None: s.put(m & ~back, dark, clip)
    return m
def limb(s, p, w, r, c, deep=2, spread=.9, out=None, up=-.02, least=1., n=None):       # a bough that grows on by itself: crooked, thinner at every fork
    out = [] if out is None else out; (x, y), an, L = p; pts = [A((x, y))]; k = max(3, int(L / 16)); a = an
    for i in range(k): a += r.uniform(-.34, .34) + up * np.sign(np.cos(a)); pts.append(pts[-1] + A([np.cos(a), np.sin(a)]) * L / k)
    out.append((pts, w, max(least, w * .45)))
    if deep > 0:
        side = r.choice((-1, 1))
        for i in range(1, k + 1):
            if r.random() < (.75 if i < k else 1): limb(s, (pts[i], an + side * spread * r.uniform(.6, 1.1), L * r.uniform(.38, .6) * (1 - .3 * i / k)), max(least, w * (.55 - .2 * i / k)), r, c, deep - 1, spread, out, up, least); side = -side
    return out
def grow(s, limbs, c): m = np.zeros((s.h, s.w), bool); [m.__ior__(s.S(p, (a, b))) for p, a, b in limbs]; s.put(m, c); return m
def chain(s, x, y0, y1, c, c2=None):
    for y in range(int(y0), int(y1), 5): s.line([(x, y), (x, y + 3)], c); s.line([(x - 1, y + 1), (x - 1, y + 2)], c); s.line([(x + 1, y + 1), (x + 1, y + 2)], c); c2 is not None and s.put(s.mask(lambda d, X: d.point(X([(x, y + 1)]), fill=1)), c2)
def cage(s, x, y, w, h, c, bird=None):                   # x, y: where it hangs. An open cage of bent rods
    if bird is not None: s.oval(x, y + h * .78, w * .28, h * .16, bird); s.oval(x - w * .2, y + h * .6, w * .15, h * .1, bird)
    t = [(x - w / 2, y + h * .42), (x - w * .36, y + h * .16), (x, y), (x + w * .36, y + h * .16), (x + w / 2, y + h * .42)]; s.line(t, c); s.line([(x - w / 2, y + h * .42), (x - w / 2, y + h)], c); s.line([(x + w / 2, y + h * .42), (x + w / 2, y + h)], c); s.line([(x - w / 2, y + h * .42), (x + w / 2, y + h * .42)], c); s.line([(x - w / 2 - 1, y + h), (x + w / 2 + 1, y + h)], c, 2)
    for k in np.arange(-w / 2 + 3, w / 2 - 1, 3): s.line([(x + k, y + h * (.10 + .55 * abs(k) / w)), (x + k, y + h)], c)
