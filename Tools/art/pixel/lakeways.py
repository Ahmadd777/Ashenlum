# The three passages of the lake (throat.py hangs them): out of the glass house onto the ice, out of the drowned street into the night under it,
# and onto a page that froze into it. Ground 4 units under the middle, the same picture in both scenes, nothing see-through within 20 of the middle.
import numpy as np
from scipy import ndimage as nd
import worlds as w; from worlds import Pic, noise, curve, edge
import greenhouse as gh
D = 16
DAY = ((99, '9fb2c4'), (15, 'adbecd'), (11.6, 'bac8d4'), (8.4, 'c7d1da'), (5.8, 'd3d8dc'), (3.7, 'dfdcda'), (2., 'ebe0d5'), (.7, 'f4e4d0'))
NIGHT = ((99, '101d46'), (15, '16275a'), (9, '1d336e'), (4, '274384'))
def rise(v, a, b): return np.clip((v - a) / (b - a), 0, 1)
def big(m, least=90):
    for v in (True, False): l, k = nd.label(m == v); s = nd.sum(np.ones(m.shape), l, np.arange(k + 1)); m = np.where((l > 0) & (s[l] < least), not v, m)
    return m
def begin(half, high, more=0):
    w.size(int((half * 2 + more) * D), int(high * 2 * D)); half += more; p = Pic(); x = (w.xx + .5) / D - half; y = high - (w.yy + .5) / D
    n = .55 * noise(23, 2, 81) + .3 * noise(9, 2, 82) + .15 * noise(4, 1, 83); n = (n - n.min()) / (n.max() - n.min())
    return p, x, y, n, (lambda v: (v + half) * D), (lambda v: (high - v) * D)
def bands(p, m, h, cs, seed=5):                          # the air of one of the two sides. h: units over (or under) the ice
    q = h + (noise(110, 3, seed) - .5) * 3.4; [p.put(m & (q < a), c) for a, c in cs]
def slab(p, X, Y, a, b, sd, ends):
    from lake import slab as s; s(p, X, lambda h: Y(-4 + h), a, b, sd, ends)
def done(p, on): p.m = on; return np.dstack([p.a, np.where(on, 255, 0).astype('u1')])

def town_below(p, x, y, m, X, Y, sd=4):                  # the city as it hangs under the ice, seen from the day
    bands(p, m, -5.5 - y, NIGHT); r = np.random.default_rng(sd)
    for v in np.arange(-26, 27, 3.7):
        v += r.uniform(-.7, .7); h, b = r.uniform(1.6, 4.6), r.uniform(.8, 1.5); k = m & (np.abs(x - v) < b) & (y > -5.5 - h); p.put(k, '121f48'); p.put(k & (x > v + b * .5), '0c1636'); p.put(k & (x < v - b + .13), '3b5a9c')
        q = m & (y <= -5.5 - h) & (np.abs(x - v) < (b + .25) * (1 - (-5.5 - h - y) / 1.6)) & (y > -7.1 - h); p.put(q, '18264f'); p.put(q & (x > v), '0c1636')
        for i in range(int(b * 2 / .75)):
            for j in range(int((h - .5) / .95)):
                if r.random() < .5: c = v - b + .5 + i * .72; p.put(k & (np.abs(x - c) < .16) & (np.abs(y + 6.2 + j * .95) < .25), 'ffd98a' if r.random() < .8 else 'fff0bc')
def day_below(p, x, y, m, X, Y):                         # the day as it hangs under the night
    bands(p, m, -5.5 - y, DAY)
    for v, h, b in ((-20, 3., 6), (-9, 4.2, 7), (3, 2.6, 6), (13, 4.6, 8), (24, 3.2, 6)): d = -5.5 - y; k = m & (d < h * (1 - np.abs(x - v) / b)); p.put(k, 'b4c1d0'); k &= (d > h * .34 + .3 * np.sin(x * 2.6)) & (x < v + (d - h) * -.5 + .2 * np.sin(y * 6)); p.put(k, 'd9e0e6'); p.put(k & (d > h * .72), 'eef1f2')

def icicle(p, a, b, L, wd=3): m = p.poly([(a - wd, b), (a + wd, b), (a + .6, b + L)], 'a9d0e0'); p.put(m & (w.xx < a), 'e8f6fa'); p.put(m & (w.xx > a + wd * .4), '7eacc8')
def fern(p, on, x0, y0, a, L, c, d=0):                   # frost on glass grows like a feather
    t = np.linspace(0, 1, 18); q = [(x0 + np.cos(a + .35 * v) * L * v, y0 - np.sin(a + .35 * v) * L * v) for v in t]; keep = p.a.copy(); p.line(q, c, 2 if L > 34 else 1)
    p.a[~on] = keep[~on]
    if d < 2 and L > 8: [fern(p, on, *q[i], a + .35 * t[i] + s * .85, L * .42 * (1 - t[i] * .75), c, d + 1) for i in range(3, 17, 3) for s in (1, -1)]

def glass_lake(half=26, high=11.5):                      # the end of the glass house. The green stops, pane by pane, and the winter stands in it
    import lake  # noqa: its colours, and the size is set again below
    p, x, y, n, X, Y = begin(half, high); xx, yy = w.xx, w.yy
    # outside, where a pane is gone: the day over the ice
    bands(p, np.ones(x.shape, bool), y + 4, DAY); far = y + 4 < 1.1 + 1.3 * np.abs(np.sin(x * .33 + 1)) + .7 * np.abs(np.sin(x * .81)); p.put(far, 'b4c1d0'); p.put(far & ~np.roll(far, 5, 0), 'e6ecef')
    # the panes. Every one makes up its own mind
    u = (x - .13 * (y + 4) + .010 * (y + 4) ** 2) / 4.3; v = (y + 4 + .012 * (x + 26) ** 1.4 * .4) / 4.9; cu, cv = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - cu, v - cv; rnd = np.random.default_rng(12).random((40, 20))[(cu + 20) % 40, (cv + 8) % 20]; rn2 = np.random.default_rng(13).random((40, 20))[(cu + 20) % 40, (cv + 8) % 20]
    cold = rise(cu * 4.3, -17, 15) + (rnd - .5) * .55; green, white = cold < .34, (cold >= .34) & (cold < .80); gone = ~green & ~white
    for a, c in ((-1, '6f8a55'), (.3, '7f9a5c'), (.6, '93aa66'), (.85, '5f7a4e')): p.put(green & (rn2 > a), c)
    p.put(green & (np.abs((xx * .5 + yy) % 74 - 8) < 5) & (rn2 > .4), 'b3c47e'); g2 = green & (cold > .1); p.put(g2 & (np.minimum(np.minimum(fu, 1 - fu) * 1.1, np.minimum(fv, 1 - fv)) + .16 * (n - .5) < .09 + .35 * np.clip(cold - .1, 0, 1)), 'a9c4b4')
    for a, c in ((-1, '8fb2ba'), (.35, '9cc0c8'), (.7, '86a8b4')): p.put(white & (rn2 > a), c)
    rim = np.minimum(np.minimum(fu, 1 - fu) * 1.1, np.minimum(fv, 1 - fv)) + .2 * (n - .5); p.put(white & (rim < .24), 'b4d4dc'); p.put(white & (rim < .13), 'd6eaef'); p.put(white & (np.abs((xx * .5 + yy) % 74 - 8) < 4) & (rim > .24), 'aed0d8')
    r = np.random.default_rng(3)
    for a in range(-8, 9):
        for b in range(-2, 4):
            on = (cu == a) & (cv == b) & white
            if on.sum() < 1500: continue
            ys, xs = np.where(on); [fern(p, on, *q, an, r.integers(34, 60), c) for q, an, c in (((xs.min() + 3, ys.max() - 2), .75, 'eef8fb'), ((xs.max() - 3, ys.min() + 2), 3.8, 'dff0f5'), ((xs.max() - 4, ys.max() - 3), 2.2, 'c8e2ea'))]
    jag = gone & (rim < .10 + .12 * (rnd > .5)) & (cv > -1); p.put(jag, 'b4d4dc'); p.put(jag & (rim < .05), 'eef8fb')         # what is left in the frame
    # the iron that holds them, white on every upper side
    bar = (np.minimum(fv, 1 - fv) * 4.9 < .14) & (y > -4); p.put(bar, gh.BAR); p.put(bar & (fv > .5), gh.IRON); rib = np.minimum(fu, 1 - fu) * 4.3 < .26; p.put(rib, gh.IRON); p.put(rib & (fu < .5) & (fu * 4.3 > .1), gh.IRONLIT)
    snow = bar & ~np.roll(bar, 1, 0) | bar & ~np.roll(bar, 2, 0); p.put(snow & (n < rise(x, -14, 4) * 1.05), 'f4fafc'); p.put(rib & (fu > .5) & (fu < .965) & (n < rise(x, -8, 14)), 'cfe3ec')
    top = bar & ~np.roll(bar, -1, 0) & ~rib; ys, xs = np.where(top[:-40]); keep = xs[(xs % 11 == 4) & (xs > X(-11))]
    for a in range(int(X(-11)), w.W - 8, 11):
        for b in ys[xs == a][:3]: L = r.integers(5, 30) * rise(a / D - half, -13, 6) * (r.random() > .3); L > 5 and icicle(p, a + int(r.integers(-3, 4)), b, L)
    # what grows here, and what grew here
    gr = Y(-4)
    for v, k, c, lit in ((-22.6, 26, '3f5e34', '6f8f50'), (-20.4, 38, '35522c', '7fa048'), (-15.8, 30, '4a6a48', '8fae74'), (-9.2, 34, '6a8a80', 'b4d0c4'), (-3.4, 26, '8fb0b4', 'dcecf0')): gh.bush(p, X(v), gr - k * .4, k, c, lit)
    for v, h, c, f, l in ((-24.4, 58, '35522c', 'd8737a', 'f0b0a0'), (-17.8, 74, '35522c', 'd8737a', 'f0b0a0'), (-13., 62, '4a6a50', 'c98a98', 'e8bcc0'), (-11.2, 40, '4a6a50', 'c98a98', 'e8bcc0'), (-6.4, 66, '6a8a88', 'b4b4c8', 'dcdce8'), (-1.2, 48, '7fa0a8', 'c0d0dc', 'f0f6fa')):      # the same flower, six times
        p.line(curve([(X(v), gr), (X(v) + 4, gr - h * .5), (X(v) + 1, gr - h)]).tolist(), c, 3); [gh.fan and p.poly([(X(v) + 1, gr - h + 4), (X(v) + 1 + 13 * np.cos(a) - 4 * np.sin(a), gr - h - 13 * np.sin(a) - 4 * np.cos(a)), (X(v) + 1 + 13 * np.cos(a) + 4 * np.sin(a), gr - h - 13 * np.sin(a) + 4 * np.cos(a))], f if i % 2 else l) for i, a in enumerate(np.linspace(.2, 2.94, 6))]; p.put(np.hypot(xx - X(v) - 1, yy - gr + h) < 4, l); p.poly([(X(v) + 3, gr - h * .45), (X(v) + 17, gr - h * .60), (X(v) + 12, gr - h * .42)], c)
    [gh.ivy(p, X(v), Y(11.5), L, 40 + i, c) for i, (v, L, c) in enumerate(((-24, 90, ('2f4a2a', '4d6b40', '7f9a5c')), (-19.4, 130, ('2f4a2a', '4d6b40', '7f9a5c')), (-14.6, 70, ('3f5a44', '6d8b70', '9fba9c')), (-8.8, 110, ('5a7a80', '9cbcc4', 'dcecf0')), (-2.6, 60, ('6a8a98', 'b4d0dc', 'f0f6fa'))))]
    # the ground: feathers, snow on feathers, ice, and under the ice somebody has the light on
    fl = yy >= gr; end = 3.4 - .9 * np.abs(y + 4) ** .8 + .5 * np.sin(y * 2.); town_below(p, x, y, fl & (y < -5.4), X, Y); m = fl & (x < end); gh.feathers(p, m, X(-40), Y(-44), 24, 34); p.put(m & ~np.roll(m, 4, 1) if 0 else m & (x > end - .22), '2f2015')
    sn = np.maximum(rise(x, -15, 1) * .75 + .22 * np.sin(x * 1.3) * rise(x, -15, -6) + .1 * np.sin(x * 4.1), 0); gh.moss(p, m & (x < -8), np.full(w.W, gr), 14, -1); q = m & (-4 - y < sn); p.put(q, 'dfeaf0'); p.put(q & (-4 - y < sn - .22), 'f4fafc'); p.put(q & (-4 - y > sn - .12), 'a9c4d4'); p.put(fl & (yy < gr + 1) & (x > -10), 'ffffff')
    slab(p, X, Y, 1.6, 30, 24, (True, False)); a = (y + 4 > 0) & (y + 4 < .42 * np.sin(np.clip((x - 1.) / 5., 0, 1) * np.pi) + .1 * np.sin(x * 3)); p.put(a, 'f4fafc'); p.put(a & (y + 4 < .12), 'cfe3ec')
    # the last rib: as thick as he is tall, and nothing behind it any more
    s = rise(y, -4, 11.5); out = 25.4 - 4.4 * s ** 1.5; d = out - x; m = (d >= 0) & (d < 1.5) & (y > -4); p.put(m, gh.IRON); p.put(m & (d > 1.15), gh.IRONLIT); p.put(m & (np.abs(d - .75) < .12), gh.BAR); p.put(m & ((yy % 46) < 3), '0e1a14'); p.put(m & (d < .3) & (n > .3), 'cfe3ec'); p.put(m & (d < .14), 'ffffff'); p.put(m & (np.hypot(d * D - 12, (yy % 46) - 24) < 2.4), gh.IRONLIT)
    ft = (y > -4) & (y < -3.1) & (np.abs(x - 24.7) < 1.1); p.put(ft, gh.IRON); p.put(ft & (y > -3.24), 'f4fafc')
    # ... and the first one, seen from the garden
    d2 = x + 21.5 + .9 * s; m = (d2 >= 0) & (d2 < 1.2) & (y > -4); p.put(m, gh.IRON); p.put(m & (d2 < .3), gh.IRONLIT); p.put(m & ((yy % 46) < 3), '0e1a14')
    return done(p, (x < np.where(y > -4, out, 25.4)) & (x > np.where(y > -4, -21.5 - .9 * s, -21.1 + .3 * np.sin(y * 2))))

MORE = 22                                                # so much of the drain lies before the picture. The street hangs it up as a piece of its own
def drain():                                             # its mouth is a ring of iron
    a = street_lake(whole=True)[:, :MORE * D + 8].copy(); a[:, :20, :3] = w.hx('141c22'); a[:, :3, :3] = w.hx('5f7d63'); a[:, 17:20, :3] = w.hx('05090c'); a[::30, 3:17, :3] = w.hx('3d5058'); return a
def bird_edge():                                         # over the drain lies the belly of the bird. Here her feathers stop, and not along a ruler
    w.size(66 * D, 368); p = Pic(); e = 53.2 + 1.6 * noise(31, 2, 5) + .7 * noise(9, 2, 6); m = (w.xx / D < e) & (w.yy > 290); gh.feathers(p, m, (162 - 76) * D, (23.5 - 60) * D, 24, 34, ('3a2316', '4a2e1b', '5c3b22', '1c110c', '7d5830')); p.put(m & (w.xx / D > e - .2), '0e1417'); a = np.dstack([p.a, np.where(m, 255, 0).astype('u1')]); return a[290:, 47 * D:58 * D]
def street_lake(half=26, high=11.5, whole=False):                     # a drain. Somewhere in it down stops being down: the water on its floor climbs the wall and goes on along the ceiling
    import lake  # noqa
    p, x, y, n, X, Y = begin(half, high, MORE); xx, yy = w.xx, w.yy; gr = Y(-4)
    t = big(n * .5 + .25 < rise(x, -10, 12), 160)                                                                   # the stone of the street, and the stone of the night
    def stones(m, dark):                                  # laid level at first. Then somebody turned the whole wall while it was being built
        k = rise(x, -13, 13); k = k * k * (3 - 2 * k); a = k * np.pi; cx, cy = xx - X(0), yy - Y(0); R = 14
        u, v = cx, cy * np.cos(a) + 0 * cx; v = cy + 26 * np.sin(a) * np.sin(cx / 58.) ; row = np.floor((v + 400) / R); st = np.floor((u + 900 + 17 * (row % 2)) / 34).astype(int); q = np.random.default_rng(9).random((120, 80))[np.clip(row, 0, 119).astype(int), st % 80]
        A, B = (('2d3a42', '3a4a52', '222d34', '141c22'), ('1a2854', '24386e', '121d42', '0a1129')); f = 1. if not dark else .56
        for s_, c in ((~t, A), (t, B)): on = m & s_; p.put(on, c[0]); p.put(on & (q > .7), c[1]); p.put(on & (q < .28), c[2]); p.put(on & (((v + 400) % R < 1) | ((u + 900 + 17 * (row % 2)) % 34 < 1)), c[3])
        dark and p.shade(m, (f, f, f * 1.04))
    stones(np.ones(x.shape, bool), False); wet = ~t & (y < -5.4 + .6 * np.sin(x * .7)); p.put(wet & (n > .55), '223c36')
    # the pipe
    ro = 5.2 + .25 * np.sin(x * .5); inside = (y < ro) & (y > -4); stones(inside, True)
    for v in np.arange(-44.8, 26, 5.2): d = np.abs(x - v - .5 * np.cos((y - .6) / 4.8 * 1.5)); m = inside & (d < .42); c = ('1f2b32', '3d5058', '0d1418') if v < 0 else ('16234c', '3b5a9c', '080f28'); p.put(m, c[0]); p.put(m & (x - v - .5 * np.cos((y - .6) / 4.8 * 1.5) < -.26), c[1]); p.put(m & (x - v - .5 * np.cos((y - .6) / 4.8 * 1.5) > .3), c[2])
    # light at both ends: green of the lamps in the street, blue of the moon
    for v, k in ((.25, 1.16), (.5, 1.16), (.75, 1.2)): p.shade(inside & (np.maximum(np.minimum(rise(-x, 8, 27), rise(x, -44, -30)), rise(-x, 41, 50)) + .2 * (n - .5) > v), (k * .96, k * 1.03, k * .98)); p.shade(inside & (rise(x, 6, 25) + .2 * (n - .5) > v), (k, k * 1.03, k * 1.1))
    # the water
    c = np.array(curve([(-49, -3.9), (-27, -3.9), (-17, -3.88), (-12.5, -3.7), (-8, -2.6), (-3.6, -.2), (.6, 2.8), (4.4, 4.6), (9, 5.1), (16, 5.12), (27, 5.2)])); g = np.interp(x[0], c[:, 0], c[:, 1]); th = .55 + .5 * np.exp(-((x[0] + 1.6) / 7.) ** 2); lo, hi = g - th * .5, g + th * .5
    m = inside & (y > lo[None]) & (y < hi[None]) & (x < 30); m |= inside & (x < -11) & (y < -3.62); p.put(m, '1f4f58'); p.put(m & t, '274384'); f = (y - g[None]) / th[None] * 5 + .8 * np.sin(x * 1.1); p.put(m & (np.abs(f - .9) < .34) & (np.sin(x * 2.3) > -.4), '3f8a88'); p.put(m & (np.abs(f + .6) < .3) & (np.sin(x * 1.7 + 2) > -.1), '5fb0a8'); p.put(m & t & (np.abs(f - .9) < .34) & (np.sin(x * 2.3) > -.4), '4f86d0'); p.put(m & t & (np.abs(f + .6) < .3) & (np.sin(x * 1.7 + 2) > -.1), '8fc4f4')
    e = edge(m, 1) & (x > -12); p.put(e & ~t, '9fd8cc'); p.put(e & t, 'cfe6ff'); r = np.random.default_rng(5)
    for i in range(34):                                   # what drips: down on the left, up on the right
        v = r.uniform(-9, 24); a = g[int(X(v))] if v < 5 else 4.9; k = r.uniform(.5, 6.5) * (1 if v < 2 else .9); b = a - k if v < -1 else a - k; -3.8 < b < 5 and p.put(inside & (np.abs(x - v) < .07) & (np.abs(y - b) < (.12 if i % 3 else .24)), '9fd8cc' if v < 2 else 'cfe6ff')
    # two lamps on chains. The second one hangs as well
    for v, up, c, gl in ((-39.4, False, 'c8e08a', 0), (-18., False, 'ffd37a', ('26383a', '37483f', '55563f')), (13.4, True, 'dff0ff', ('22386e', '2f4f94', '4672b8'))):
        yl = 1.4 if not up else -.5; d = np.hypot((x - v) / 1.2, y - yl) + .6 * (n - .5); [p.shade(inside & (d < rr), k) for rr, k in ((6.2, (1.12, 1.12, 1.08)), (4.2, (1.2, 1.18, 1.06)), (2.4, (1.3, 1.24, 1.08)))] if not up else [p.shade(inside & (d < rr), k) for rr, k in ((6.2, (1.08, 1.12, 1.16)), (4.2, (1.1, 1.16, 1.22)), (2.4, (1.14, 1.2, 1.26)))]
        s = -1 if up else 1; e0 = -4 if up else 5.2; ys = np.arange(min(e0, yl + s * .9), max(e0, yl + s * .9), .42); [p.put((np.hypot((x - v) * 1.5, y - q) < .2), '0a1114') for q in ys]; [p.put((np.hypot((x - v) * 1.5, y - q) < .1), '4d5a55' if not up else '6f8ac4') for q in ys[::2]]
        tri = lambda a, b, q0, q1: p.poly([(X(v - a), Y(yl + s * q0)), (X(v + a), Y(yl + s * q0)), (X(v + b), Y(yl + s * q1)), (X(v - b), Y(yl + s * q1))], None); m = tri(.35, .62, .95, .6); p.put(m, '0a1114'); m = tri(.46, .34, .6, -.5); p.put(m, c); p.put(m & (np.abs(x - v) < .14), 'fffbe8'); m = tri(.42, .3, -.5, -.74); p.put(m, '0a1114')
    # moss turns to frost
    m = inside & (ro - y < .5 * noise(13, 2, 6)) & ~t; p.put(m, '3f6b4a'); p.put(m & (ro - y < .16), '55875a'); [icicle(p, X(v), Y(ro[0, int(X(v))]), L) for v, L in zip(np.arange(6.6, 25, 1.1), r.integers(6, 30, 20))]
    [p.poly([(X(v) - 3, gr), (X(v) + 3, gr), (X(v) + .5, gr - L)], 'a9d0e0') for v, L in ((7.4, 9), (10.6, 15), (11.3, 8), (16.2, 12), (19.5, 18), (20.3, 9))]
    lp = ~inside & np.roll(inside, 2, 0) & (y > 0); p.put(~inside & (y > ro) & (y < ro + .2), '05090c'); p.put(~inside & (y > ro) & (y < ro + .2) & t, '3b5a9c'); del lp
    # the floor: slabs of the street, then the ice of the other side, and under it the day
    fl = yy >= gr; dp = yy - gr; row = np.floor(dp / 9.); st = ((xx + 9 * (row % 2)) // 18).astype(int); q = np.random.default_rng(8).random((40, 400))[np.clip(row, 0, 39).astype(int), st]; m = fl & (dp < 40); p.put(fl, '15211f'); p.put(m, '34463f'); p.put(m & (q > .7), '455b4e'); p.put(m & (q < .25), '28382f'); p.put(m & ((dp % 9 == 8) | ((xx + 9 * (row % 2)) % 18 == 0)), '141f1e'); p.put(fl & (dp < 2), 'a8c79a'); p.put(fl & (dp == 2), '5f7d63'); p.put(fl & (dp > 40 + 14 * n), '0d1615')
    e = 5.6 - .5 * np.abs(y + 4) + .4 * np.sin(y * 2.4); m = fl & (x > e); day_below(p, x, y, m, X, Y); slab(p, X, Y, 4.2, 30, 26, (True, False)); p.put(fl & (y < -5.6) & (np.abs(x - e) < .16), '0d1615'); p.put(fl & (dp < 1) & (x > -4) & (n < rise(x, -5, 5)), 'e8f6fa')
    # where it ends: broken blocks. Under the ice its foot hangs in the day, so nobody sees where the picture stops
    foot = fl & (y < -5.5) & (x > 21.4 + .9 * (np.floor((y + 12) * D / 14) % 2) + .5 * (np.floor((y + 12) * D / 14) % 3 == 0)) & (x < 25.6); keep = p.a.copy(); stones(foot, False); del keep; p.put(foot & (np.roll(foot, 2, 1) == 0), '6fa4e4'); p.put(foot & (y > -6.1), '16234c'); p.put(foot & (x > 24.9), '0a1129')
    o = 21.8 + 1.1 * np.floor(2.4 * np.random.default_rng(4).random(40)[np.clip((y + 12) * D / 14, 0, 39).astype(int)]) * .8; body = (x < o) | (fl & (x < 25.6)); r_ = body & ~np.roll(body, -2, 1) & ~fl; p.put(r_, '6fa4e4'); p.put(body & ~np.roll(body, 1, 0) & (x > 19) & ~fl, 'cfe6ff'); hole = (x > 21.6 - .5 * np.cos(y)) & inside
    a = done(p, body & ~hole); return a if whole else a[:, MORE * D:]

def book_lake(half=26, high=11.5):                       # one leaf of the book stands in the ice, frozen in. On it somebody has painted the lake, and the paint is still wet
    import lake, book as bk  # noqa
    p, x, y, n, X, Y = begin(half, high); xx, yy = w.xx, w.yy; gr = Y(-4); all_ = np.ones(x.shape, bool)
    bk.paper(p)
    # the picture of the month: gold frame, painted sky, hills, a house with somebody in it
    L, R, T, B = int(X(-15.4)), int(X(17.6)), int(Y(10.4)), int(Y(-2.6)); m = bk.frame(p, L, T, R, B, 11); m &= (xx > L) & (xx < R) & (yy > T) & (yy < B); bk.diaper(p, m, bk.BLUE, '3f70b4', bk.BLUED, 30)
    for v, h, b, c, l in ((-9, 7.6, 8, '8fb0d0', 'd6e6f0'), (3, 5.8, 9, 'a5c0d8', 'e4eef4'), (13, 7.2, 8, '8fb0d0', 'd6e6f0')): k = m & (y + 2.6 < h * np.clip(1 - np.abs(x - v) / b, 0, 1) ** .8); p.put(k, c); p.put(k & (x < v + .4 * np.sin(y * 3)), l); p.put(k & ~np.roll(k, 2, 0), bk.INKD)
    s = np.hypot(x - 7.6, y - 7.4); p.put(m & (s < 1.5), bk.GOLD); p.put(m & (s < 1.2), bk.GOLDL); p.put(m & (s > 1.75) & (s < 2.7) & (np.abs(np.sin(np.arctan2(y - 7.4, x - 7.6) * 6)) > .72), bk.GOLD); [p.put((np.abs(np.hypot(x - 7.6 - a, y - 7.75) - .26) < .07) & (y < 7.7), bk.INKD) for a in (-.52, .52)]; p.put((np.abs(y - 6.82) < .05) & (np.abs(x - 7.6) < .3), bk.INKD); p.put((np.abs(x - 7.55) < .05) & (y < 7.5) & (y > 7.12), bk.INKD)      # the sun has a face, and it is asleep
    k = m & (y < -1.1 + .5 * np.sin(x * .45) + .2 * np.sin(x * 1.3)); p.put(k, 'eef4f6'); p.put(k & ~np.roll(k, 2, 0), bk.INKD); p.put(k & (y < -1.9 + .3 * np.sin(x * .6 + 1)), 'cddfea')
    hx, hy = 13.2, -1.2; q = m & (np.abs(x - hx) < 1.9) & (y > hy) & (y < hy + 2.7); p.put(q, bk.ROSE); p.put(q & (x > hx + .7), bk.ROSED); a = np.clip((hy + 5.2 - y) / 2.5, 0, 1); q2 = m & (y > hy + 2.6) & (y < hy + 5.2) & (np.abs(x - hx) < 2.5 * a); p.put(q2, 'eef4f6'); p.put(q2 & (x > hx + .3), 'cddfea'); p.put(edge(q | q2, 1) | edge(q | q2, 0, 1) | edge(q | q2, 0, -1), bk.INKD); q = np.maximum(np.abs(x - hx + .7) / .42, np.abs(y - hy - 1.5) / .55) < 1; p.put(q, bk.GOLDL); p.put(q & (np.abs(x - hx + .7) < .06), bk.INKD); q = (np.abs(x - hx - .75) < .42) & (y > hy) & (y < hy + 1.5); p.put(q, bk.INKD)
    p.line(curve([(X(hx + 1), Y(hy + 4.4)), (X(hx + 1.6), Y(hy + 5.8)), (X(hx + .6), Y(hy + 7)), (X(hx + 1.8), Y(hy + 8.4))]).tolist(), 'e4eef4', 4)
    for v, h, sd in ((9.6, 4.4, 1), (4.2, 5.4, 2), (-1.6, 4.8, 3)):                                               # bare trees with one golden leaf each
        r = np.random.default_rng(sd); x0, y0 = X(v), Y(-1.4)
        def limb(x_, y_, a, L_, k):
            q = [(x_, y_), (x_ + np.cos(a + .1) * L_ * .5, y_ - np.sin(a + .1) * L_ * .5), (x_ + np.cos(a) * L_, y_ - np.sin(a) * L_)]; p.line(q, bk.INKD, max(1, 6 - 2 * k)); k < 3 and p.line([(u_ - 1, v_) for u_, v_ in q], 'eef4f6', 1)
            if k < 4: [limb(*q[-1], a + s_ * r.uniform(.3, .75), L_ * r.uniform(.6, .78), k + 1) for s_ in (-1, 1)]
        limb(x0, y0, np.pi / 2 + r.uniform(-.12, .12), h * D * .36, 0); bk.leaf(p, x0 + 10, y0 - h * D * .7, .9, 12, bk.GOLD, bk.GOLDD, bk.GOLDL)
    bk.small(p, X(1.1), Y(-1.5), 34, -1)                                                                          # and he, on his way there
    # the wave of the painter. It leaves the frame, and out there it is no longer paint
    O = [(-5.2, -4), (-6.6, -1.4), (-7.3, 1.4), (-8.8, 4.2), (-11.8, 7.4), (-15.6, 8.6), (-19.4, 7.3), (-21., 4.4)]; I = [(-21., 4.4), (-18.8, 5.8), (-16.2, 5.6), (-14.6, 3.4), (-15.2, .2), (-17.4, -2.), (-20.4, -3.2), (-21, -4)]
    wv = p.poly([(X(a), Y(b)) for a, b in curve(O).tolist() + curve(I).tolist()] , None) & (y > -4); di = nd.distance_transform_edt(wv | (y <= -4)) / D; paint = wv & big(n < rise(x, -17, -9.5), 200)
    for a, c, c2 in ((0, 'a3c9da', '6a9ed0'), (.35, '7eacc8', '2d5ca4'), (.8, '9cc4d6', 'dfeaf4'), (1.3, '6f9fc0', '2d5ca4'), (1.9, '8fb9d0', '6a9ed0'), (2.6, '5b8bb2', '1b3670')): p.put(wv & (di > a), c); p.put(paint & (di > a), c2)
    p.put(wv & (di < .16), 'ffffff'); p.put(paint & (di < .16), bk.INKD)
    for a, b, k in ((-20.4, 4.3, .8), (-19.6, 5., .7), (-18.6, 5.6, .8), (-17.4, 5.7, .7), (-16.4, 5.3, .6)): icicle(p, X(a), Y(b), k * 22, 3)
    # frost eats the paper from that side: gold leaf, letters, everything
    f = rise(-x, -2, 19) + .5 * (n - .5); on = big(f > .62, 200) & ~wv; hue = p.a.copy(); p.put(on, 'c2dcf0'); p.a[on] = (p.a[on] * .80 + hue[on] * .20).astype('u1'); r = np.random.default_rng(2)
    for a, b, an, L_ in ((-20, 11, -.9, 70), (-20, 1, .2, 80), (-13, 11.4, -1.4, 66), (-17, -3.6, .9, 64), (-11, -3.8, 1.2, 60), (-7, 11.4, -1.2, 46), (-4, -3.8, 1.7, 40), (-20, 7.6, -.2, 40)): fern(p, ~wv & (y > -4), X(a), Y(b), an, L_, 'f4fafc')
    # the ground: ice, and the line of a golden rule that grows out of it. What it says is what is painted over it
    fl = yy >= gr; p.put(fl, bk.PAPER); p.put(fl & (n > .62), 'e2cd9c'); g = p.a.copy(); q = w.words('WINTER CAME', bk.cinzel(47)); m = np.zeros(x.shape, bool); a, b = int(X(-6.4)), int(gr + 10); m[b:b + q.shape[0], a:a + q.shape[1]] = q; p.put(bk.moved(m, 2, 2) & ~m, bk.STAIN); p.put(m, bk.INK); p.put(bk.off(m, 1), bk.INKL); p.put(m & (x < -2.6), bk.BLUE); q = fl & (yy < gr + 5) & (x > -8); p.put(q, bk.GOLD); p.put(q & (yy < gr + 1), bk.GOLDW); p.put(q & (yy == gr + 1), bk.GOLDL); p.put(q & (yy >= gr + 4), bk.GOLDD); p.put(fl & (yy == gr + 5) & (x > -8), bk.INKD)
    e = -8.4 + .8 * np.abs(y + 4) ** .7 + .5 * np.sin(y * 2.2); m = fl & (x < e); town_below(p, x, y, m & (y < -5.4), X, Y, 9); q = fl & (np.abs(x - e) < .2) & (y < -5.5); p.put(q, 'fbf3dc'); p.put(fl & (x > e + .2) & (x < e + .45) & (y < -5.5), bk.STAIN); slab(p, X, Y, -30, -6.8, 28, (False, True)); p.put(fl & (yy < gr + 1) & (x < 0) & (n < rise(-x, -1, 7)), 'ffffff')
    del g, all_
    # its two edges: torn on the side of the book, frozen on the side of the lake
    j = noise(9, 2, 3)[:, :1] * .8 + noise(31, 2, 4)[:, :1] * .9; right = 20.05 + .2 * j; left = -20.5 - .8 * noise(23, 2, 6)[:, :1] - .3 * noise(5, 1, 7)[:, :1]; body = (x < right) & (x > left) | fl & (x < right) & (x > -25.6)
    q = body & (x > right - .3); p.put(q, 'fbf3dc'); p.put(body & (x > right - .5) & (x <= right - .3), bk.STAIN); q = body & (x < left + .3) & ~fl; p.put(q, 'ffffff'); p.put(body & (x >= left + .3) & (x < left + .55) & ~fl, 'a3c9da')
    return done(p, body)
