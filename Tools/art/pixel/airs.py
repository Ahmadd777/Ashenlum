# The air behind the rooms: sheets that repeat sideways. Far sheets have two or three colours and no single lonely dots, so that whoever fights in front of them
# is always seen (pixel_picture.md 7). Every region has its own shape word here.
from world import *
HB = 440                                                 # a sheet is 80 dots higher than the screen: it also slides a little up and down
def P2(pts, dx): return [(2 * (x + dx), 2 * y) for x, y in pts]
def sky(cols, sun=None, low=300, cloud=.16, w=640, seed=1, squash=5, dirn=1):
    r = np.random.default_rng(seed); s = Sheet(w, HB); yy, xx = np.mgrid[0:HB, 0:w]; f = np.clip(yy / low, 0, 1.15) ** 1.2 * .72; f = f if dirn > 0 else .8 - f; st = nd.zoom(wrapnoise(HB // squash + 2, w, 90, r, 2), (squash, 1), order=1)[:HB]; f = f + cloud * 2 * (st - .5)
    if sun: x, y, k, glow = sun[:4]; d = np.hypot((abs((xx - x + w / 2) % w - w / 2)) * .85, yy - y); f = f + glow * np.exp(-(d / (k * 4.)) ** 1.3)
    e = wrapnoise(HB, w, 4, r, 2); n = len(cols); s.c = cols[np.clip(np.floor(np.clip(f, 0, .9999) * n + (e - .5) * .8), 0, n - 1).astype('i4')]; s.a[:] = True      # ragged borders, but the same on both edges
    if sun and not (sun[4] == cols[-1]).all(): s.c[np.hypot(xx - x, yy - y) < k] = sun[4]      # under the earth there is a glow, but no sun
    return s
def ragged(m, k, r):                                     # an edge of leaves instead of a line
    h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]; a, b = (wrapnoise(h, w, 9, r, 2) - .5) * 4 * k, (wrapnoise(h, w, 9, r, 2) - .5) * 4 * k; return m[np.clip(np.round(yy + a), 0, h - 1).astype('i4'), np.round(xx + b).astype('i4') % w]
def sheet(w, draw, cols, fog=None, up=180, down=400, most=.9, n=9, edge=2, side=.72, seed=1, wob=34, rough=0):      # one cut-out: a lit left rim, a flat middle, a dark right side, sunk in fog in flat waves
    s = Sheet(w, HB); r = np.random.default_rng(seed); m = wrapmask(w, HB, lambda d, dx: draw(d, dx, np.random.default_rng(seed))); m = ragged(m, rough, r) if rough else m; u, wd = wacross(m); i = np.ones((HB, w), 'i4'); i[u > side] = 0
    if len(cols) > 2: i[m & ~np.roll(m, edge, 1)] = 2; i[m & ~np.roll(m, edge, 0)] = 2
    s.c[m] = cols[np.minimum(i, len(cols) - 1)][m]; s.a |= m
    if fog is not None: yy = np.arange(HB)[:, None] + wob * 2 * (wrapnoise(HB, w, 120, r, 2) - .5); f = np.clip((yy - up) / (down - up), 0, 1) * most; f = np.floor(f * n + .5) / n; s.c = s.c * (1 - f[..., None]) + fog * f[..., None]
    return s
def over(a, b): q = b.a; a.c[q] = b.c[q]; a.a |= b.a; return a
def ridge(w, y, amp, step=0, seed=1, size=160):           # a horizon
    r = np.random.default_rng(seed); p = y - amp * (wrapnoise(1, w, size, r)[0] - .4) * 2; p = np.round(p / step) * step if step else p
    return lambda d, dx, r: [d.polygon([(0, 2 * HB)] + [(2 * x, 2 * p[(x - dx) % w]) for x in range(w + 2 * dx)] + [(2 * (w + 2 * dx), 2 * HB)], fill=255)]
def trunk(d, dx, x, w, r, top=-10, branches=3, root=1.8, lean=.1, ends=None):
    L, R = [], []; o0 = r.uniform(0, 6)
    for y in range(top, HB + 8, 8): u = (y - top) / (HB - top); k = w / 2 * (.72 + .3 * u + root * max(0, u - .72) ** 2 * 4); o = np.sin(y / 80. + o0) * w * lean + r.normal(0, w * .03); L.append((x + o - k, y)); R.append((x + o + k, y))
    d.polygon(P2(L + R[::-1], dx), fill=255); out = [] if ends is None else ends
    for i in range(branches): q = r.choice((-1, 1)); y = max(top, 0) + r.uniform(20, 210); limbs(d, x + dx, y, -np.pi / 2 + q * r.uniform(.8, 1.35), w * r.uniform(2., 4.), w * r.uniform(.2, .38), r, out, 1, .28)
def pillar(d, dx, x, w, top, cap=6, base=10, broken=0, r=None):
    t = [(x - w / 2, top), (x + w / 2, top)] if not broken else [(x - w / 2, top + broken * .4), (x - w * .15, top), (x + w * .1, top + broken), (x + w / 2, top + broken * .5)]
    d.polygon(P2(t + [(x + w / 2, HB), (x - w / 2, HB)], dx), fill=255)
    if not broken and cap: d.polygon(P2([(x - w / 2 - cap, top), (x + w / 2 + cap, top), (x + w / 2, top + cap * 1.6), (x - w / 2, top + cap * 1.6)], dx), fill=255)
def bough(d, dx, x, y, a, l, w, r, depth=0, bend=.16, keep=2):     # a far branch: few, thick, no hair
    n = 9; w0 = w; pts = [(x, y)]
    for i in range(n): a += r.normal(0, bend) - .03 * np.sign(np.cos(a)) * (i > 4); x, y = x + np.cos(a) * l / n, y + np.sin(a) * l / n; pts.append((x, y))
    for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])): k = w0 * (1 - .85 * (i + .5) / n); d.line(P2([p, q], dx), fill=255, width=max(2, int(2 * k))); d.ellipse([2 * (q[0] + dx) - k, 2 * q[1] - k, 2 * (q[0] + dx) + k, 2 * q[1] + k], fill=255)
    if depth < keep:
        for i in (3, 5, 7): bough(d, dx, *pts[i], a + (-1) ** i * r.uniform(.45, .9), l * r.uniform(.32, .5), w0 * (1 - .85 * i / n) * .75, r, depth + 1, bend, keep)
def glow(s, x, y, c, k=2):                               # a small lit window
    s.c[y - k:y + k, x - k + 1:x + k] = c; s.a[y - k:y + k, x - k + 1:x + k] = True

# shapes. d draws on a picture twice as fine; on=0 cuts a hole
def poly(d, dx, pts, on=255): d.polygon(P2(pts, dx), fill=on)
def box(d, dx, x0, y0, x1, y1, on=255): d.rectangle([2 * (x0 + dx), 2 * y0, 2 * (x1 + dx), 2 * y1], fill=on)
def disc(d, dx, x, y, k, on=255, ky=None): ky = ky or k; d.ellipse([2 * (x - k + dx), 2 * (y - ky), 2 * (x + k + dx), 2 * (y + ky)], fill=on)
def line(d, dx, pts, w=1., on=255): d.line(P2(pts, dx), fill=on, width=max(1, int(2 * w)), joint='curve')
def house(d, dx, x, y, k, hole=True):                    # a bird's house: a pot under a pointed roof
    disc(d, dx, x, y + k * .7, k, 255, k * 1.05); poly(d, dx, [(x - k * 1.4, y + k * .25), (x, y - k * 1.25), (x + k * 1.4, y + k * .25)])
    if hole: disc(d, dx, x, y + k * .75, k * .28, 0)
def arch(d, dx, x, y0, w, on=0, y1=HB): gothic(d, x + dx, y0, y1, w, on)
def cog(d, dx, x, y, k, n=12, on=255):
    disc(d, dx, x, y, k)
    for i in range(n): a = 2 * np.pi * i / n; q = 2 * np.pi / n * .26; poly(d, dx, [(x + np.cos(a + u) * v, y + np.sin(a + u) * v) for u, v in ((-q * 1.3, k * .96), (-q, k * 1.16), (q, k * 1.16), (q * 1.3, k * .96))])
    disc(d, dx, x, y, k * .74, 0)
    for i in range(3): a = np.pi * i / 3 + .3; line(d, dx, [(x - np.cos(a) * k * .8, y - np.sin(a) * k * .8), (x + np.cos(a) * k * .8, y + np.sin(a) * k * .8)], k * .13)
    disc(d, dx, x, y, k * .22)
def needle(d, dx, x, w, top, r, steps=5):                 # a spire: ledges that get narrower
    y = HB; pts_l, pts_r = [], []; hs = np.linspace(HB, top + w * 2.4, steps + 1)
    for i in range(steps): k = w / 2 * (1 - .13 * i); pts_l += [(x - k, hs[i]), (x - k, hs[i + 1] + 4), (x - k - 3, hs[i + 1] + 4), (x - k - 3, hs[i + 1])]; pts_r += [(x + k, hs[i]), (x + k, hs[i + 1] + 4), (x + k + 3, hs[i + 1] + 4), (x + k + 3, hs[i + 1])]
    poly(d, dx, pts_l + [(x, top)] + pts_r[::-1])
def ladder(d, dx, x, y0, y1, w=9, lean=0): line(d, dx, [(x, y1), (x + lean, y0)], 1.2); line(d, dx, [(x + w, y1), (x + w + lean, y0)], 1.2); [line(d, dx, [(x + lean * (y1 - y) / (y1 - y0), y), (x + w + lean * (y1 - y) / (y1 - y0), y)], 1) for y in range(int(y0) + 6, int(y1), 9)]
def crown(d, dx, x, y, k, r, n=9):                        # leaves as one round mass
    [disc(d, dx, x + k * r.uniform(-.75, .75), y + k * r.uniform(-.42, .42), k * r.uniform(.34, .6)) for _ in range(n)]; disc(d, dx, x, y, k * .7)
def legs(d, dx, x, y, k, r, n=5):                         # a tree that stands on its roots, out of the water
    for i in range(n): q = (i / (n - 1) - .5) * 2; line(d, dx, [(x + q * k * (1.1 * np.sin(t * 1.45)), y + (HB - y) * t) for t in np.linspace(0, 1, 9)], max(1.5, k * .10))
def trunk_up(d, dx, x, y, w, r):                          # the part of a stilt tree over its roots
    line(d, dx, [(x + 10 * np.sin(t * 3), y + 6 - t * (y + 16)) for t in np.linspace(0, 1, 10)], w * .8); [bough(d, dx, x, y * u, -np.pi / 2 + q * 1.1, 110, w * .5, r, 1) for u, q in ((.35, -1), (.5, 1))]
