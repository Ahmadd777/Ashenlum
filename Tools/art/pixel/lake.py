# The lake with two sides, drawn and described in one go. Above: day, ice, waves that froze as they broke. Under it, hanging from the same ice: a town at night.
#   py -3 Tools/art/pixel/lake.py    -> Assets/Sprites/Pixel/Places/MirrorLake, place_MirrorLake.json, Temp/places/Lake.png     then in Unity: Ashenlum > Places > The lake with two sides
# Units: 1 = 16 dots. Every height here is counted from the ice he stands on. The day lies at y 100, the night at y 0 and stands upright there too: only the picture hangs it
# under the day, and turns over when he falls through a hole (Assets/Scripts/World/Lake). The ice is 1.5 thick; its middle is the line everything is mirrored on.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import worlds as w
from worlds import Pic, noise, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'MirrorLake'); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(ROOT, 'Temp', 'places'), exist_ok=True)
D = 16; BASE = dict(day=100., night=0.); THICK = 1.5; W_ = 256; BOX = (0, -44, W_, 142); art = {}
HOLES = [(67., 72.), (104., 109.), (134., 139.), (162., 167.)]
book = dict(box=BOX, start=[50., 101.], back=[], drift=[], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[], seeds=[], throats=[], ins=[])
lake = book['lake'] = dict(day=100., night=0., thick=THICK, holes=[dict(left=a, right=b) for a, b in HOLES], sheets=[], windows=[], ledges=[])
def keep(name, a): a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def save(name, p, clear=True): keep(name, np.dstack([p.a, np.where(p.m, 255, 0).astype('u1') if clear else np.full(p.m.shape, 255, 'u1')]))
def piece(name, W, H, fn): w.size(int(W), int(H)); p = Pic(); fn(p); save(name, p)
def hang(name, x, y, order): book['pieces'].append(dict(file=name, at=[x, y - art[name].height / D], order=order, follow=0.))
def scene(name, side, x0, x1, h0, h1, order, fn):         # a picture that is drawn in units. fn(p, X, Y): X and Y turn units into dots
    w.size(int((x1 - x0) * D), int((h1 - h0) * D)); p = Pic(); fn(p, lambda x: (x - x0) * D, lambda h: (h1 - h) * D); save(name, p); hang(name, x0, BASE[side] + h1, order)
def solid(side, name, pts, through=False, closed=True): book['solids'].append(dict(name=f'{side} {name}', line=[round(float(v), 3) for x, h in pts for v in (x, BASE[side] + h)], through=through, closed=closed))
def step(side, name, x0, x1, h): solid(side, name, [(x0, h), (x1, h)], True, False)
def dots(pts, X, Y): return [(X(x), Y(h)) for x, h in pts]

# ==== THE AIR ====   every sheet stands on the middle of the ice and is drawn twice: upright on its own side, hanging on the other
SKY = 42 * D
def sheet(name, side, W, H, follow, fn, clear=True, drift=0.): w.size(W, H); p = Pic(); fn(p); save('back_' + name, p, clear); lake['sheets'].append(dict(name='back_' + name, day=side == 'day', follow=follow, width=W / D, height=H / D, drift=drift))
def daysky(p):
    xx, yy = w.xx, w.yy; u = w.H - yy; n = noise(110, 3, 5); n = n * (1 - w.xx / 640.) + np.roll(n, 320, 1) * w.xx / 640. if 0 else n; q = u + (n - .5) * 60
    [p.put(q < a, c) for a, c in ((9999, '9fb2c4'), (520, 'adbecd'), (390, 'bac8d4'), (285, 'c7d1da'), (205, 'd3d8dc'), (140, 'dfdcda'), (86, 'ebe0d5'), (40, 'f4e4d0'))]
    d = np.hypot(xx - 168, u - 92); p.put(d < 26, 'f8ead2'); p.put(d < 19, 'fff8e6')
    for y, a, b, h in ((300, 60, 420, 7), (330, 360, 630, 5), (236, 20, 250, 4), (190, 330, 600, 5), (430, 120, 560, 9), (520, 0, 300, 8)): p.put(np.abs(u - y - 5 * np.sin(xx / 47. + y)) < h * np.clip(1 - np.abs(xx - (a + b) / 2) / ((b - a) / 2.), 0, 1) ** .6, 'dfe3e4' if y > 240 else 'f3e8da')
    k = np.hypot(xx - 455, u - 372); m = k < 34; p.put(m, 'c4ced8'); p.put(m & (np.hypot(xx - 443, u - 380) < 33), 'd6dde2'); p.put(m & (np.hypot(xx - 440, u - 383) < 28) & (noise(17, 2, 9) > .5), 'cdd6dd')     # the moon of the other side, seen by day
    for x0, y0, n_, s_ in ((60, 420, 9, 1.), (300, 560, 7, .8), (520, 250, 6, .7)):                                        # clouds that froze too: flat below, heads above
        r = np.random.default_rng(int(x0)); bx = x0 + np.cumsum(r.integers(12, 26, n_)) * s_; br = r.integers(9, 24, n_) * s_ * np.sin(np.linspace(.5, np.pi - .5, n_)); m = np.zeros(xx.shape, bool)
        for a, b in zip(bx, br): m |= np.hypot((xx - a) / 1.25, u - y0 - b * .3) < b
        m &= u > y0 + 2 * np.sin(xx / 13.); p.put(m, 'd9dfe4'); lit = m & ~(np.roll(np.roll(m, 5, 1), 4, 0)); p.put(m & (u < y0 + 5 + 3 * np.sin(xx / 9.)), 'b3c1cf'); p.put(lit, 'f6eee6')
def ridge(W, pts): h = np.zeros(W); X = np.arange(W); [np.maximum(h, H * np.clip(1 - np.abs((X - x + W / 2) % W - W / 2) / L, 0, 1), out=h) for x, H, L in pts]; return h
def dayfar(p):
    xx, u = w.xx, w.H - w.yy; W = w.W; r = np.random.default_rng(3); pts = [(x + r.integers(-20, 20), r.integers(20, 74), r.integers(60, 130)) for x in range(20, W, 92)]; h = ridge(W, pts) + 5 * np.sin(np.arange(W) / W * 2 * np.pi * 23) ** 2; m = u < h[None]; p.put(m, 'b4c1d0')
    for x, H, L in pts: k = m & (np.abs(xx - x) < L) & (xx < x + (u - H) * -.16) & (u > H * .30 + 6 * np.sin(xx / 7.)) & (u < H - (x - xx) * H / L + 1); p.put(k, 'd9e0e6'); p.put(k & (u > H * .72), 'eef1f2')
    p.put(m & (u < 7), 'c6cfd9')
def daynear(p):                                           # waves that stand far out, and the masts of those who were in them
    xx, u = w.xx, w.H - w.yy; W = w.W; H = w.H
    for x, h, s, f in ((150, 118, 1., 1), (520, 74, .7, -1), (820, 150, 1.15, 1), (1180, 88, .8, -1), (1490, 126, 1., -1)):
        o = [(-150, 0), (-96, .30), (-52, .78), (-10, .98), (34, 1.), (66, .84), (84, .56)]; i = [(84, .56), (62, .66), (40, .62), (32, .40), (44, .14), (64, 0)]; q = curve([(x + f * a * s, H - b * h) for a, b in o]).tolist() + curve([(x + f * a * s, H - b * h) for a, b in i]).tolist(); m = p.poly(q, '9cb4c8'); d = nd.distance_transform_edt(np.pad(m, ((0, 1), (0, 0)), constant_values=True))[:-1]; [p.put(m & (d > a), c) for a, c in ((5, '8ba7be'), (12, '94afc4'), (24, '7f9db7'), (38, '8aa6bd'))]; p.put(m & (d < 2.2), 'dbe6ec')
    for x, h, t in ((330, 92, .16), (380, 70, .22), (1010, 104, -.12), (1340, 64, .1)): p.line([(x, H), (x + t * h, H - h)], '7f93aa', 3); p.line([(x + t * h * .7 - 17, H - h * .72), (x + t * h * .7 + 17, H - h * .66)], '7f93aa', 2)
    p.put((u < 5 + 3 * np.sin(xx / W * 2 * np.pi * 9)), 'c2d2de')
def nightsky(p):
    xx, u = w.xx, w.H - w.yy; q = u + (noise(100, 3, 6) - .5) * 70; [p.put(q < a, c) for a, c in ((9999, '080f28'), (520, '0b1534'), (360, '101d46'), (240, '16275a'), (140, '1d336e'), (64, '274384'))]
    k = np.hypot(xx - 455, u - 372); p.put((k < 74) & (k > 71), '1d336e'); p.put(k < 46, '1b2f68'); m = k < 34; p.put(m, 'dfeaff'); p.put(m & (np.hypot(xx - 447, u - 380) > 33), 'a9bfe8'); n2 = noise(15, 2, 9); p.put(m & (n2 > .6), 'bccff2'); p.put(m & (k > 32), 'f4f8ff')
    r = np.random.default_rng(8)
    for x, y in zip(r.integers(2, 638, 150), r.integers(90, 660, 150)): k = r.random(); p.put((np.abs(xx - x) + np.abs(u - y)) < (1.6 if k > .86 else .8), 'dbe8ff' if k > .7 else '6f8ac4')
def aurora(p):
    W = w.W; xx, u = w.xx, w.H - w.yy; X = np.arange(W)
    for x0, L, base, hi, cs in ((190, 330, 96, 190, ('1f5a6c', '2f8f8a', '4fc4a0', 'a6f0c4')), (640, 380, 130, 230, ('38306e', '5a3f9a', '8f5fc0', 'e09ad8')), (1080, 340, 84, 170, ('1f5a6c', '2f8f8a', '4fc4a0', 'a6f0c4'))):
        k = (X - x0 + W / 2) % W - W / 2; a = np.clip(1 - (np.abs(k) / (L / 2.)) ** 2.4, 0, 1); foot = base + 26 * np.sin(k / 41.) + 9 * np.sin(k / 13.); ray = (.42 + .30 * np.sin(k / 9.) ** 2 + .28 * np.sin(k / 3.7 + 1) ** 2) * hi * a ** .7; on = (a > 0) & (X % 3 > 0)
        for f, c in ((1., cs[0]), (.62, cs[1]), (.30, cs[2]), (.09, cs[3])): p.put(on[None] & (u > foot[None]) & (u < (foot + ray * f)[None]), c)
def tower(p, x, h, wd, top, c, sd, lit=.5, y0=None, win=True):   # x: its middle, in dots. top: how its roof looks
    yy, xx = w.yy, w.xx; y0 = w.H if y0 is None else y0; T = y0 - h; m = (np.abs(xx - x) < wd / 2) & (yy >= T) & (yy < y0); r = np.random.default_rng(sd)
    if top == 'spire': m |= p.mask(lambda d: d.polygon([(x - wd / 2 - 3, T), (x + wd / 2 + 3, T), (x, T - wd * 1.35)], fill=1))
    elif top == 'gable': m |= p.mask(lambda d: d.polygon([(x - wd / 2 - 3, T), (x + wd / 2 + 3, T), (x + wd * .2, T - wd * .42), (x - wd * .2, T - wd * .42)], fill=1))
    elif top == 'onion': m |= (np.hypot((xx - x) / 1.1, yy - T + wd * .30) < wd * .5) & (yy < T + 2) | (np.abs(xx - x) < np.clip((yy - T + wd * 1.5) / 6., 0, 3)) & (yy < T)
    p.put(m, c[0]); p.put(m & (xx > x + wd * .22), c[1]); p.put(edge(m, 1) & (yy < y0 - 1), c[2]); p.put(edge(m, 0, 1), c[2]); r2 = np.random.default_rng(sd)
    if win: [p.put(m & (np.abs(xx - x - a) < 1.6) & (np.abs(yy - T - b) < 3.2), 'ffd98a' if r2.random() < lit else c[3]) for b in range(12, int(h) - 10, 15) for a in np.arange(-wd / 2 + 6, wd / 2 - 4, 9)]
    return m
def nightfar(p):
    C_ = ('14244f', '101d43', '2b4682', '1c3163'); r = np.random.default_rng(14)
    for x in range(0, w.W, 52): x += int(r.integers(-10, 10)); h, wd, t, s = int(r.integers(26, 104)), int(r.integers(20, 40)), ('spire', 'gable', 'flat', 'onion')[r.integers(0, 4)], int(r.integers(0, 999)); [tower(p, X, h, wd, t, C_, s, .34) for X in (x, x - w.W, x + w.W) if -80 < X < w.W + 80]
def nightnear(p):
    C_ = ('0e1a3e', '0b1533', '34549a', '182a58'); r = np.random.default_rng(23)
    for x in range(40, w.W, 168): x += int(r.integers(-34, 34)); h, wd, t, s = int(r.integers(52, 150)), int(r.integers(34, 58)), ('spire', 'gable', 'onion', 'spire')[r.integers(0, 4)], int(r.integers(0, 999)); [tower(p, X, h, wd, t, C_, s, .42) for X in (x, x - w.W, x + w.W) if -90 < X < w.W + 90]
sheet('day_0', 'day', 640, SKY, 1., daysky, False); sheet('day_1', 'day', 1280, 96, .88, dayfar); sheet('day_2', 'day', 1792, 176, .62, daynear)
sheet('night_0', 'night', 640, SKY, 1., nightsky, False); sheet('night_1', 'night', 1280, 380, .94, aurora, drift=.35); sheet('night_2', 'night', 1280, 190, .82, nightfar); sheet('night_3', 'night', 1792, 260, .6, nightnear)

# ==== THE ICE ====   as thick as he is high, clear, cracked. Its upper edge has snow on it, its under edge is the floor of the other side
def slab(p, X, Y, a, b, sd, ends):
    xx, yy = w.xx, w.yy; r = np.random.default_rng(sd); W = w.W; T, B = Y(0), Y(-THICK); L, R = X(a), X(b); j = lambda k: 3 * np.sin(yy / 3. + k) + 2 * np.sin(yy / 1.7 + 2 * k); m = (yy >= T) & (yy < B) & (xx >= L + (j(sd) + 3 if ends[0] else 0)) & (xx < R - (j(sd + 4) + 3 if ends[1] else 0)); q = yy - T + 3 * np.sin(xx / 37. + sd) * np.clip((yy - T) / 9., 0, 1)
    p.put(m, 'a3c9da'); [p.put(m & (q >= k), c) for k, c in ((6, '7eacc8'), (11, '5b8bb2'), (16, '41699a'), (20, '2f5080'))]; n = noise(26, 2, sd); p.put(m & (q > 7) & (q < 16) & (n > .66), '8fbcd4'); p.put(m & (q >= 12) & (n < .26), '3a5f92')
    for x in range(int(L) - 10, int(R), 41): x += int(r.integers(0, 24)); k = r.integers(3, 9); c = [(x, T + 2), (x + k, T + 8), (x + k - 3, T + 15), (x + k + 2, B)]; keep_ = p.m.copy(); p.line(c, 'd3ebf2'); p.line([(x + k, T + 8), (x + k + 11, T + 12), (x + k + 15, T + 11)], 'b2d5e2'); p.m = keep_
    p.put(m & (yy < T + 2), 'ffffff'); p.put(m & (yy == T + 2) & (n > .4), 'dcecf2'); p.put(m & (yy >= B - 2), '6d9fd2'); p.put(m & (yy >= B - 1), 'b7dcf7')
    for s, on in ((1, ends[0]), (-1, ends[1])): on and p.put(m & (nd.shift(m.astype(int), (0, -2 * s), order=0) == 1) & (nd.shift(m.astype(int), (0, 3 * s), order=0) == 0) & (yy > T + 1) & (yy < B - 1), 'dff1f6')
cuts = [30.] + [v for h in HOLES for v in h] + [226.]
for i in range(0, len(cuts), 2):
    a, b = cuts[i], cuts[i + 1]; scene(f'ice_{i // 2}', 'day', a - .5, b + .5, -THICK - .25, .25, 0, lambda p, X, Y: slab(p, X, Y, a, b, 20 + i, (i > 0, i < len(cuts) - 2)))
    A, B = -22. if i == 0 else a, 278. if i == len(cuts) - 2 else b                                             # under the ways to the other places it goes on
    for side in ('day', 'night'): solid(side, f'ice {i // 2}', [(A, 0), (B, 0), (B - .1, -THICK), (A + .1, -THICK)])
def film(p, k):                                          # what closes a hole: a skin of water as thin as breath. The other side shines through it, and pieces of the ice hang in it
    xx, yy = w.xx, w.yy; W, H = w.W, w.H; m = H / 2 - .5; a = 2 * np.pi * k / 8; h = m + 1.6 * np.sin(xx / 6.1 + a) + 1.1 * np.sin(xx / 3.3 - 2 * a); q = yy - np.round(h); p.put(np.abs(q) <= 2, '4f86bd'); p.put(np.abs(q) <= 1, 'a8d8ee'); p.put((q == 0) & (np.sin(xx / 5. + a) > -.3), 'ffffff')
    for x, b, c, t in ((10, 8, 5, 0), (33, 11, 6, 2), (58, 9, 5, 4), (72, 5, 3, 1)): y = m + 1.5 * np.sin(a + t); x += 1.5 * np.sin(a * 1 + t * 2); p.poly([(x - b, y), (x - b + 4, y - c), (x + b - 3, y - c + 1), (x + b, y), (x + b - 4, y + c - 1), (x - b + 5, y + c)], 'e6f3f8'); p.poly([(x - b, y), (x + b, y), (x + b - 4, y + c - 1), (x - b + 5, y + c)], '8fbcd4')
    r = np.random.default_rng(4)
    for i in range(9): x, y = r.integers(4, W - 4), (r.integers(0, H) - k * H / 8 * (1 + i % 2)) % H; f = 1 - abs(y - m) / m; f > .25 and p.put((np.abs(xx - x) + np.abs(yy - y)) < (1.6 if f > .7 else .9), 'dff4ff' if i % 2 else '9cc8ea')
for k in range(8): piece(f'film_{k}', 5 * D, 44, lambda p: film(p, k))
# Where a crane, or he himself from below, breaks it. The gap is a shape that is cut out of the ice; cracks and broken plates lie over it. Middle of the ice = middle of the picture
def ragged(s, half): yy = w.yy; k = yy / 5.; return half + 2.6 * np.sin(k * 1.9 + s * 2) + 1.7 * np.sin(k * 4.3 + s) - 2.5 * np.abs((yy - w.H / 2) / 16.)
def gap(p, half): x = w.xx - w.W / 2; p.put((x > -ragged(1, half)) & (x < ragged(2, half)) & (np.abs(w.yy - w.H / 2) < 17), 'ffffff')
for k, half in enumerate((9, 20, 30, 39)): piece(f'gap_{k}', 96, 56, lambda p: gap(p, half))
def crack(p, k):
    r = np.random.default_rng(6); M = w.H / 2; T = M - 12; c = 48
    for i, (dx, L) in enumerate(((-1, 13), (1, 15), (-1, 26), (1, 27), (-1, 39), (1, 38), (0, 5))):
        if i // 2 > k and i < 6: continue
        x, y = c + dx * 2, T; q = [(x, y)]
        while abs(q[-1][0] - c) < L and q[-1][1] < M + 11: q.append((q[-1][0] + dx * r.integers(2, 6) + r.integers(-1, 2), q[-1][1] + r.integers(1, 6 if i > 1 else 8)))
        q = [(float(a), float(min(b, M + 11))) for a, b in q]; p.line([(a + 1, b + 1) for a, b in q], '27497c'); p.line(q, 'ffffff', 2 if k > 1 and i < 4 else 1)
    p.put((np.abs(w.xx - c) < (10, 24, 38)[k]) & (np.abs(w.yy - T) < 1) & (np.sin(w.xx * 1.7) > -.2), 'ffffff')
for k in range(3): piece(f'crack_{k}', 96, 56, lambda p: crack(p, k))
def rim(p):                                              # plates that were pushed up when it broke
    xx, yy = w.xx, w.yy; M = w.H / 2; T = M - 12
    for s, a in ((-1, 1), (1, 2)): e = 48 + s * ragged(a, 39); m = (np.abs(yy - M) < 11.5) & (s * (xx - e) >= 0) & (s * (xx - e) < 2.4); p.put(m, 'dff1f6'); p.put(m & (yy > M + 4), '8fbcd4')
    for x, d, h, wd in ((7, -1, 13, 7), (15, 1, 9, 6), (88, 1, 14, 7), (80, -1, 8, 6)): p.poly([(x - wd, T + 3), (x + d * 5 - 2, T - h), (x + d * 5 + 2, T - h + 2), (x + wd, T + 3)], '8fbcd4'); p.poly([(x - wd, T + 3), (x + d * 5 - 2, T - h), (x - 1, T + 3)], 'e6f3f8'); p.line([(x + d * 5 - 2, T - h), (x + d * 5 + 2, T - h + 2)], 'ffffff')
piece('rim', 96, 56, rim)
lake['thin'] = [dict(left=43., right=66.6), dict(left=167.4, right=210.8)]              # only here is there nothing on either side
# The small wave that runs over the ice when the anchor comes down, and freezes as it goes
def ripple(p, k):
    xx, yy = w.xx, w.yy; H = w.H - 4; h = (16, 24, 20)[k]; o = [(5, 0), (12, h * .5), (20, h * .95), (28, h * .96), (33, h * .62)]; i = [(33, h * .62), (26, h * .66), (23, h * .4), (28, 0)]; q = curve([(x, H - y) for x, y in o]).tolist() + curve([(x, H - y) for x, y in i]).tolist(); m = p.poly(q, '7eacc8'); d = nd.distance_transform_edt(np.pad(m, ((0, 1), (0, 0)), constant_values=True))[:-1]; p.put(m & (d > 3), '5b8bb2'); p.put(m & (d > 5), '8fbcd4'); p.put(m & (d < 1.8), 'ffffff'); e = nd.binary_dilation(m) & ~m & (yy < H); p.put(e, '2f5080')
    for a, b in ((36, 6), (39, 13), (34, 24 - k * 2)): p.put(np.hypot(xx - a - k, yy - H + b) < 1.5, 'ffffff')
for k in range(3): piece(f'ripple_{k}', 48, 34, lambda p: ripple(p, k))
# What he sends up from below, the mark it leaves before, and the walls that grow when the two of them meet
def spear(p):
    xx, yy = w.xx, w.yy; H = w.H
    for x, h, wd, l in ((9, 34, 8, -2), (25, 40, 9, 2), (17, 62, 13, 0)): p.poly([(x - wd / 2 - 1, H), (x + l - 1, H - h - 1), (x + l + 1, H - h - 1), (x + wd / 2 + 1, H)], '27497c'); p.poly([(x - wd / 2, H), (x + l, H - h), (x + wd / 2, H)], '7eacc8'); p.poly([(x - wd / 2, H), (x + l, H - h), (x - 1, H)], 'dff1f6'); p.line([(x + l, H - h), (x - wd / 2, H)], 'ffffff')
piece('spear', 34, 66, spear)
piece('knock_mark', 40, 8, lambda p: (p.put(np.hypot((w.xx - 20) / 19., (w.yy - 4) / 3.4) < 1, '58b4ff'), p.put(np.hypot((w.xx - 20) / 15., (w.yy - 4) / 2.) < 1, 'eefaff')) and None)
def icewall(p):
    xx, yy = w.xx, w.yy; H, W = w.H, w.W; r = np.random.default_rng(3)
    for i, (x, h, wd, l) in enumerate(((9, 190, 17, 3), (31, 228, 16, -3), (20, 276, 22, 1), (5, 84, 12, -2), (36, 116, 12, 2), (14, 128, 13, 0), (28, 66, 14, 1))):
        a, b, c, d = (x - wd / 2, H), (x - wd / 2 + l * .6, H - h * .86), (x + l, H - h), (x + wd / 2 + l * .6, H - h * .82); q = [a, b, c, d, (x + wd / 2, H)]; p.poly([(u + (-1 if u < x else 1), v - 1) for u, v in q], '2f5080'); p.poly(q, '7eacc8'); p.poly([a, b, c, (x + l * .5, H - h * .8), (x - 1, H)], 'c4e2ec'); p.poly([(x + wd * .2, H), (x + wd * .2 + l * .6, H - h * .8), d, (x + wd / 2, H)], '5b8bb2'); p.line([a, b, c], 'ffffff')
        for k in range(3): y = H - h * r.uniform(.15, .75); p.line([(x - wd * .3, y), (x + wd * .2, y - 6)], 'eefaff')
piece('icewall', 44, 280, icewall)
lake['meet'] = dict(left=174., right=210., at=192., walls=[172.9, 211.1])
piece('ice_piece', 24, 20, lambda p: (p.poly([(3, 8), (9, 3), (18, 5), (21, 11), (15, 17), (5, 15)], 'a3c9da'), p.poly([(9, 3), (18, 5), (14, 10), (6, 9)], 'dff1f6'), p.poly([(14, 10), (21, 11), (15, 17)], '5b8bb2'), p.line([(3, 8), (9, 3), (18, 5)], 'ffffff')) and None)

# ==== WHAT STANDS ON THE DAY SIDE ====
def wave(p, X, Y, outer, inner, sd, drips=()):           # a wave that stopped. outer and inner run from the foot to the tip and back
    xx, yy = w.xx, w.yy; o, i = curve(dots(outer, X, Y)), curve(dots(inner, X, Y)); m = p.poly(o.tolist() + i.tolist(), '8fb4c8'); lines = ~p.mask(lambda q: q.line([tuple(v) for v in np.concatenate([o, i])], fill=1)); d = nd.distance_transform_edt(lines) + 6 * (noise(26, 2, sd) - .5)
    [p.put(m & (d > a), c) for a, c in ((7, 'aacbd9'), (15, '7fa6be'), (25, '98bdce'), (38, '6b93b0'), (55, '7fa7be'), (76, '587f9f'), (100, '6c93ad'), (128, '4f7496'))]
    di = nd.distance_transform_edt(~p.mask(lambda q: q.line([tuple(v) for v in i], fill=1))); p.put(m & (di < 9) & (d > 3), 'b9d8e4'); p.put(m & (d < 3.4), 'eef7fa'); p.put(edge(m, 1) | edge(m, 0, 1), 'ffffff'); p.put(m & edge(m, -1), 'cfe3ec')
    r = np.random.default_rng(sd)
    for x, h, k in drips: a, b = X(x), Y(h); q = p.poly([(a - 3.5, b - 3), (a + 3.5, b - 3), (a, b + k * D)], 'b3d3e1'); p.put(q & (xx < a), 'f4fbfd'); p.put(q & (xx > a + 1), '8fb4c8')
    return m
A_OUT = [(103.4, -.2), (98, 3.4), (92, 8.6), (86.5, 13.2), (82, 16.2), (77.8, 17.2), (73.6, 16.2), (70.6, 13.4), (69.4, 9.6)]; A_IN = [(69.4, 9.6), (71.6, 11.9), (74.6, 12.3), (77.2, 10.6), (78.3, 7.2), (77.6, 3.6), (75.2, 1.2), (73., -.2)]
scene('wave_a', 'day', 68, 105, -.3, 18, 2, lambda p, X, Y: wave(p, X, Y, A_OUT, A_IN, 11, ((70.4, 11.2, 2.4), (71.3, 11.9, 1.2), (72.4, 12.2, 3.1), (73.5, 12.4, 1.4), (74.5, 12.3, 2.3), (75.7, 11.9, 1.1), (76.5, 11.3, 1.7))))
solid('day', 'wave a', [tuple(v) for v in curve(A_OUT, 3)] + [tuple(v) for v in curve(A_IN, 3)][1:])
C_OUT = [(159.4, -.2), (160.2, 7), (161., 15), (160.6, 21), (158, 25.4), (153.6, 27.9), (148.6, 28.2), (143.8, 26.6), (140, 23.6), (138.4, 20.4), (139.6, 17.)]; C_IN = [(139.6, 17.), (141.4, 19.6), (144, 20.4), (146.4, 18.9), (147.4, 15.6), (146.8, 11.6), (145., 8.4), (142.8, 6.6), (141.2, 5.6), (141.4, 4.6), (142.6, 3.2), (142.2, 1.2), (141.2, -.2)]
def spire(p, X, Y):
    m = wave(p, X, Y, C_OUT, C_IN, 19, ((140.4, 18.1, 1.8), (141.4, 19.5, 3.), (142.6, 20.1, 1.6), (143.8, 20.3, 2.6), (145., 20., 1.2), (145.9, 19.3, 1.7))); xx, yy = w.xx, w.yy
    hole = (yy > Y(5.4) - 10 * np.sin(np.clip((xx - X(141)) / (18.5 * D), 0, 1) * np.pi) + 3 * np.sin(xx / 9.)) & (xx > X(140.8)) & (xx < X(160.2)); rim = hole & (nd.distance_transform_edt(hole) < 3); p.a[hole] = 0; p.m[hole] = False      # a tunnel right through it, shut until somebody thaws it
scene('wave_c', 'day', 137.6, 162.4, -.3, 29.2, 2, spire)
solid('day', 'wave c', [(159.9, 5.6)] + [tuple(v) for v in curve(C_OUT[2:], 3)] + [tuple(v) for v in curve(C_IN[:9], 3)][1:])
def plug(p, X, Y):                                        # the ice in the tunnel, with somebody's lamp frozen in the middle of it
    xx, yy = w.xx, w.yy; m = (yy > Y(5.4) - 10 * np.sin(np.clip((xx - X(141)) / (18.5 * D), 0, 1) * np.pi) + 3 * np.sin(xx / 9.) - 2) & (xx > X(141.3) + 5 * np.sin(yy / 11.)) & (xx < X(159.6) + 4 * np.sin(yy / 9.)) & (yy < Y(0)); d = nd.distance_transform_edt(m) + 7 * (noise(20, 2, 31) - .5); [p.put(m & (d > a), c) for a, c in ((-9, 'cfe6ee'), (4, 'b3d5e2'), (12, '9cc6d8'), (24, '86b4cc'), (38, '74a4c0'))]
    r = np.random.default_rng(6)
    for _ in range(26): x, y = r.integers(10, w.W - 10), r.integers(6, w.H - 6); k = r.integers(8, 26); q = p.m.copy(); p.line([(x, y), (x + k, y + r.integers(-9, 9))], 'e8f5f9'); p.a[~q] = 0; p.m = q
scene('plug', 'day', 141, 160, 0, 7, 1, plug); book['pieces'].pop(); lake['thaw'] = dict(file='plug', x=141., y=100., box=[141.6, 100., 159.6, 105.4])
# the ship that stopped in the middle of going under
HULL = [(111.6, -.2), (112.2, 4.3), (120.6, 5.5), (120.9, 7.2), (126.2, 8.3), (126.5, 10.9), (133.8, 12.1), (132.2, 7.4), (128.6, 2.2), (127.2, -.2)]
def ship(p, X, Y):
    xx, yy = w.xx, w.yy; m = p.poly(dots(HULL, X, Y), '3d4c64'); u = (yy - Y(4.3)) + (xx - X(112.2)) * .165; n = noise(14, 2, 3); [p.put(m & (u % 11 < 1), '26324a'), p.put(m & (u % 11 >= 1) & (u % 11 < 2) & (n > .35), '5b6d88')]; p.put(m & (((xx + 37 * np.floor(u / 11)) % 131) < 1), '26324a'); p.put(m & (yy > Y(2.2) + 5 * np.sin(xx / 15.)), '2f3d56'); p.put(m & (n < .16), '32415a')
    for x, h in ((116.4, 2.8), (120.4, 3.4), (124.4, 4.2), (128.2, 6.2)): q = (np.abs(xx - X(x)) < 5) & (np.abs(yy - Y(h)) < 4.5); p.put(q, '1a2338'); p.put(q & (yy < Y(h) - 3), '6f86a0')
    for a, b in ((0, 1), (1, 2), (3, 4), (5, 6)): (x0, h0), (x1, h1) = HULL[a], HULL[b]; a_ = a > 0; a_ and p.poly([(X(x0) - 4, Y(h0) - 3), (X(x1) + 4, Y(h1) - 3), (X(x1) + 4, Y(h1) + 4), (X(x0) - 4, Y(h0) + 4)], '6d7f98'); a_ and p.poly([(X(x0) - 4, Y(h0) - 4), (X(x1) + 4, Y(h1) - 4), (X(x1) + 4, Y(h1) + .5), (X(x0) - 4, Y(h0) + .5)], 'f1f7fa')
    for x in np.arange(113, 133.6, 1.7): h = float(np.interp(x, [v[0] for v in HULL[1:7]], [v[1] for v in HULL[1:7]])); k = 6 + (x * 7 % 5) * 2; q = p.poly([(X(x) - 2.5, Y(h) + 4), (X(x) + 2.5, Y(h) + 4), (X(x), Y(h) + 4 + k)], 'b9d8e4')
    p.put(m & (yy > Y(.9) + 4 * np.sin(xx / 13.) + 3 * np.sin(xx / 5.)), 'a9cad8'); p.put(m & (yy > Y(.5) + 4 * np.sin(xx / 13.) + 3 * np.sin(xx / 5.)), 'dcecf2')
def masts(p, X, Y):                                       # behind the deck: two masts, what is left of the cloth, ropes with ice on them
    xx, yy = w.xx, w.yy
    for (x0, h0), (x1, h1), k in (((117, 4), (114.6, 19.6), 7), ((123.6, 7), (121.4, 23.4), 8)): p.line([(X(x0), Y(h0)), (X(x1), Y(h1))], '2c3246', k); p.line([(X(x0) - 2, Y(h0)), (X(x1) - 2, Y(h1))], '59627a', 2)
    for (x0, h0), (x1, h1), cl in (((110.4, 14.6), (119.4, 16.2), 1), ((116.4, 19.2), (127.8, 21.2), 2), ((118.6, 13.), (127.4, 14.5), 0)):
        if cl: a = [(X(x0) + 6, Y(h0) + 1), (X(x1) - 6, Y(h1) + 1)]; n = 9; b = [(a[1][0] + (a[0][0] - a[1][0]) * t, a[1][1] + (a[0][1] - a[1][1]) * t + (64 if cl == 2 else 46) * (.55 + .45 * np.sin(t * 9 + cl))) for t in np.linspace(0, 1, n)]; s = p.poly(a + b, '7b889e'); v = (xx - a[0][0]) % 26; p.put(s & (v < 8), '67748c'); p.put(s & (v >= 8) & (v < 10), '93a0b2'); p.put(edge(s, -1) | edge(s, -2), 'dfeaf0')
        p.line([(X(x0), Y(h0)), (X(x1), Y(h1))], '2c3246', 5); p.line([(X(x0), Y(h0) - 2), (X(x1), Y(h1) - 2)], 'eaf2f6', 2)
    for a, b in (((114.6, 19.4), (112.6, 4.6)), ((121.4, 23), (133.4, 12.4)), ((121.4, 23), (114.6, 19)), ((121.6, 21), (112.4, 4.6))): p.line([(X(a[0]), Y(a[1])), (X(b[0]), Y(b[1]))], '5b6880')
    q = (np.abs(xx - X(121.5)) < 15) & (yy > Y(22.4)) & (yy < Y(21.4)); p.put(q, '3d4c64'); p.put(q & (yy < Y(22.4) + 3), 'eaf2f6')
scene('masts', 'day', 109, 135, 3, 24, -4, masts); scene('ship', 'day', 111, 134.6, -.2, 13, 2, ship); solid('day', 'ship', [(112., 0), (112.2, 4.45), (120.7, 5.7), (120.9, 7.4), (126.3, 8.5), (126.5, 11.1), (133.8, 12.3), (132., 7.4), (128.4, 2.2), (127., 0)])
def drift(p, k):                                          # snow the wind laid down
    xx, u = w.xx, w.H - w.yy; W = w.W; h = (w.H - 3) * np.clip(1 - ((xx - W * (.42 + .1 * k)) / (W * (.42 if k else .5))) ** 2, 0, 1) * (.86 + .14 * np.sin(xx / 11. + k)); m = u < h; p.put(m, 'c3d5e0'); p.put(m & (u > h * .45 + 2 * np.sin(xx / 6.)), 'e3edf2'); p.put(m & (u > h - 2), 'ffffff')
for k, (W, H) in enumerate(((96, 17), (64, 12), (140, 22))): piece(f'drift_{k}', W, H, lambda p: drift(p, k))
for k, x in ((0, 43.4), (1, 62.2), (2, 84 + 78), (1, 109.4), (0, 168.6), (2, 180), (1, 197), (0, 206.4)): x < 160 and hang(f'drift_{k}', x, 100 + art[f'drift_{k}'].height / D, -1); x >= 167 and hang(f'drift_{k}', x, 100 + art[f'drift_{k}'].height / D, -1)
def shards(p, k):                                         # ice pushed up where two plates met
    r = np.random.default_rng(60 + k); W, H = w.W, w.H
    for x in np.linspace(12, W - 12, 5 + 2 * k): h = r.uniform(.35, 1) * (H - 4) * (1 - abs(x / W - .5) * .9); a = r.uniform(5, 10); t = r.uniform(-9, 14); q = p.poly([(x - a, H), (x + a, H), (x + t + 2, H - h), (x + t - 1, H - h)], '8fb8cd'); p.put(q & (w.xx < x + t * (H - w.yy) / h), 'cfe6ee'); p.put(edge(q, 0, 1), 'ffffff')
for k in range(3): piece(f'shards_{k}', 70 + 30 * k, 40 + 12 * k, lambda p: shards(p, k))
for k, x in ((0, 57.6), (1, 189.), (2, 200.5)): hang(f'shards_{k}', x, 100 + art[f'shards_{k}'].height / D, -2)

# ==== THOSE WHO LOOKED ====   birds that knelt down to see themselves, and stayed. Under every one of them stands the other one, and it is awake
def gazer(p, k, other):
    xx, yy = w.xx, w.yy; W, H = w.W, w.H; B = ('66788f', '4f6079', '8ea1b5', 'e6eff4') if not other else ('0a1230', '070c22', '3b62ae', '0a1230'); r = np.random.default_rng(k)
    if k == 0: body, head, beak = [(6, H), (4, H - 14), (10, H - 30), (22, H - 40), (34, H - 38), (40, H - 26), (40, H - 10), (36, H)], (43, H - 37, 7), [(48, H - 38), (62, H - 24), (47, H - 32)]
    elif k == 1: body, head, beak = [(4, H), (3, H - 18), (10, H - 34), (24, H - 39), (36, H - 31), (38, H - 12), (36, H)], (36, H - 36, 10), [(44, H - 36), (51, H - 29), (43, H - 30)]
    else: body, head, beak = [(5, H), (2, H - 12), (12, H - 25), (28, H - 31), (40, H - 25), (42, H - 8), (38, H)], (45, H - 27, 6), [(50, H - 28), (60, H - 20), (49, H - 23)]
    m = p.poly(body, B[0]); n = p.poly([body[3], body[4], (head[0] + 4, head[1] + 4), (head[0] - 3, head[1] - 5)], B[0]); h = np.hypot(xx - head[0], yy - head[1]) < head[2]; p.put(h, B[0]); b = p.poly(beak, B[1]); a = m | n | h; p.put(a & (((xx * 1.4 + yy * .9) % 13) < 2) & (yy > H - 30), B[1]); p.put(a & (xx < 16) & (((xx * 1.4 + yy * .9) % 13) >= 2), B[1]); a |= b
    k == 0 and p.line([(40, H - 41), (30, H - 47)], B[1], 2); a |= p.m
    if other: p.put(edge(a, 1) | edge(a, 0, -1), B[2]); p.put(np.hypot(xx - head[0] - 2, yy - head[1]) < 2.1, 'bfe8ff')
    else: s = (edge(a, 1) | edge(np.roll(a, 0), 2) | edge(a, 3)) & a; p.put(s, 'eef5f8'); p.put(a & (yy > H - 5 + 2 * np.sin(xx / 5.)), 'dfeaf0'); p.put((np.abs(xx - head[0] - 2) < 2.4) & (np.abs(yy - head[1]) < .8), '2a364c')
for k in range(3): piece(f'gazer_{k}', 66, 50, lambda p: gazer(p, k, False)); piece(f'other_{k}', 66, 50, lambda p: gazer(p, k, True))
for i, (k, x) in enumerate(((0, 47.4), (2, 59.6), (1, 169.6), (0, 178.2), (2, 184.5), (1, 194), (0, 203.4), (2, 209.6))):
    hang(f'gazer_{k}', x, 100 + 50 / D, -1)
    if x < 171 or x > 211: hang(f'other_{k}', x, 50 / D, -1)
    else: lake.setdefault('others', []).append(dict(file=f'other_{k}', x=x, y=0.))

# ==== WHAT STANDS ON THE NIGHT SIDE ====   the town that drowned. It went on living under there
N = dict(body='101a3c', side='0a1129', line='1b2a58', rim='6fa4e4', top='cfe6ff', pane='1d2f62')
def windows(x, h): lake['windows'].append(dict(x=round(float(x), 3), y=round(float(h), 3)))
def house(p, X, Y, x0, x1, h, roof='flat', sd=1, lit=.5, door=None, ledge=True):    # one that he climbs. Its top edge is the brightest line in it
    xx, yy = w.xx, w.yy; r = np.random.default_rng(sd); L, R, T, B = X(x0), X(x1), Y(h), Y(0); m = (xx >= L) & (xx < R) & (yy >= T) & (yy < B); p.put(m, N['body']); p.put(m & (xx > R - (R - L) * .24), N['side']); n = noise(18, 2, sd); row = np.floor((yy - T) / 8); p.put(m & ((yy - T) % 8 < 1) & (n > .46), N['line']); p.put(m & (((xx + row % 2 * 9) % 18) < 1) & (n > .52), N['line']); p.put(m & (xx < L + 2), N['rim'][:2] + '6fa4'[2:] + 'b0' if 0 else '4672b8')
    cols = max(1, int((R - L - 14) // 24)); rows = int((B - T - 30) // 30)
    for a in range(cols):
        for b in range(rows):
            x, y = L + (R - L) * (a + .5) / cols, T + 24 + b * 30
            if door and abs(x - X(door)) < 20 and y > B - 44: continue
            q = (np.abs(xx - x) < 5) & (np.abs(yy - y) < 7) & (np.hypot(xx - x, np.minimum(yy - y + 2, 0)) < 5); p.put(m & (np.abs(xx - x) < 7) & (yy > y - 9) & (yy < y + 9) & (np.hypot(xx - x, np.minimum(yy - y + 2, 0)) < 7), '26396e'); p.put(q, N['pane']); p.put(m & (np.abs(xx - x) < 8) & (yy >= y + 8) & (yy < y + 10), '3b5a9c')
            if r.random() < lit: windows((x / D) + x0 - L / D, (B - y) / D)
    if door: q = (np.abs(xx - X(door)) < 10) & (yy > B - 30) & (np.hypot(xx - X(door), np.minimum(yy - B + 22, 0)) < 10) & m; p.put(q, '060a1c'); p.put(edge(q, 1) | edge(q, 0, 1) | edge(q, 0, -1), '3b5a9c')
    if roof == 'flat': t = (xx >= L - 5) & (xx < R + 5) & (yy >= T) & (yy < T + 6); p.put(t, '24386e'); p.put(t & (yy < T + 2), N['top']); p.put(t & (yy == T + 2), N['rim']); p.put(t & (yy == T + 5), N['side'])
def balcony(p, X, Y, x0, x1, h):
    xx, yy = w.xx, w.yy; L, R, T = X(x0), X(x1), Y(h); t = (xx >= L) & (xx < R) & (yy >= T) & (yy < T + 5); p.put(t, '24386e'); p.put(t & (yy < T + 2), N['top']); p.put(t & (yy == T + 2), N['rim']); [p.line([(x, T + 5), (x + s * 7, T + 13)], '24386e', 2) for x, s in ((L + 5, 1), (R - 6, -1))]
def cap(p, x, T, wd, k):                                  # a roof that nobody stands on
    xx, yy = w.xx, w.yy; m = p.mask(lambda d: d.polygon([(x - wd / 2 - 4, T), (x + wd / 2 + 4, T), (x, T - k)], fill=1)); p.put(m, '18264f'); p.put(m & (xx > x + 1), N['side']); p.put(m & (((yy - T) % 7) < 1), N['line']); p.put(edge(m, 1) & (xx <= x), N['rim']); p.put(edge(m, 1) & (xx > x), '3b5a9c')
def lamp(p, X, Y, x):
    xx, yy = w.xx, w.yy; a, B = X(x), Y(0); p.put((np.abs(xx - a) < 1.5) & (yy > B - 44) & (yy < B), '24386e'); p.put((np.abs(xx - a) < 4) & (yy > B - 4) & (yy < B), '24386e'); q = (np.abs(xx - a) < 4) & (yy > B - 54) & (yy < B - 44); p.put(q, 'ffd98a'); p.put((np.abs(xx - a) < 5.5) & (yy > B - 57) & (yy <= B - 54), '3b5a9c')
def town_1(p, X, Y):                                      # over the wave there is a street, and it is free
    house(p, X, Y, 77, 83.4, 5.2, sd=3, lit=.7, door=80.4); house(p, X, Y, 86, 93, 9.8, sd=5, lit=.6, door=91); house(p, X, Y, 94.6, 100.4, 5., sd=8, lit=.6); [lamp(p, X, Y, x) for x in (74.8, 102.2)]
scene('town_1', 'night', 73, 103.6, 0, 10.2, -5, town_1); [step('night', n, a, b, h) for n, a, b, h in (('roof 1', 76.7, 83.7, 5.2), ('roof 2', 85.7, 93.3, 9.8), ('roof 3', 94.3, 100.7, 5.))]
def back_1(p, X, Y): C_ = ('0d1738', '0a1230', '2f4d90', '16264f'); [tower(p, X(x), h * D, wd * D, t, C_, s, .5) for x, h, wd, t, s in ((45.5, 8.4, 3.4, 'spire', 1), (52, 5., 4.4, 'gable', 2), (58.6, 10.8, 3., 'onion', 3), (65, 6.4, 3.6, 'spire', 4), (84.8, 12.6, 3., 'spire', 5), (97.4, 11., 3.4, 'onion', 6))]
scene('behind_1', 'night', 42, 104, 0, 20, -8, back_1)
def quay(p, X, Y): [lamp(p, X, Y, x) for x in (45, 55.4, 64.6)]
scene('quay', 'night', 42, 66, 0, 4, -4, quay)
def block(p, X, Y):                                       # the house without a door: nobody gets past it on this side
    house(p, X, Y, 111, 119, 19, sd=12, lit=.62); xx, yy = w.xx, w.yy; T = Y(14.6); q = (xx > X(109.4)) & (xx < X(120.6)) & (yy >= T) & (yy < T + 14 - 4 * (np.abs(xx - X(115)) > 78)); p.put(q, '18264f'); p.put(q & (yy < T + 2), N['top']); p.put(q & (yy == T + 2), N['rim']); p.put(edge(q, -1), N['side']); cap(p, X(115), Y(19), 8 * D, 74)
scene('block', 'night', 109, 121, 0, 24, 2, block); solid('night', 'block', [(111, 0), (111, 13.8), (109.4, 13.9), (109.4, 14.6), (111, 14.7), (111, 19), (115, 23.4), (119, 19), (119, 14.7), (120.6, 14.6), (120.6, 13.9), (119, 13.8), (119, 0)])
def yard(p, X, Y):                                        # the well in the yard behind it, and the washing somebody forgot
    xx, yy = w.xx, w.yy; tower(p, X(123.5), 6.4 * D, 5 * D, 'gable', ('0d1738', '0a1230', '2f4d90', '16264f'), 31, .6); tower(p, X(129.6), 9.6 * D, 4 * D, 'spire', ('0d1738', '0a1230', '2f4d90', '16264f'), 32, .5); a = curve([(X(119.4), Y(6.4)), (X(124), Y(5.)), (X(130), Y(5.7))]); p.line(a.tolist(), '4672b8')
    for i, (t, c, k) in enumerate(((.18, '5a3f9a', 17), (.36, '34549a', 22), (.52, '8f5fc0', 14), (.7, '2f8f8a', 20), (.86, '34549a', 16))): x, y = a[int(t * (len(a) - 1))]; q = (np.abs(xx - x) < 7) & (yy >= y) & (yy < y + k + 2 * np.sin(xx / 3.)); p.put(q, c); p.put(q & (xx > x + 3), '24386e')
scene('yard', 'night', 119, 134, 0, 17, -6, yard)
def longhouse(p, X, Y):
    house(p, X, Y, 140.4, 157.6, 10, sd=21, lit=.55, door=152.); [balcony(p, X, Y, *b) for b in ((157.2, 161., 5.), )]
scene('longhouse', 'night', 139.8, 161.4, 0, 10.3, 2, longhouse); solid('night', 'long house', [(140.4, 0), (140.1, 10), (157.9, 10), (157.6, 0)]); step('night', 'balcony', 157.7, 161., 5.)
def belltower(p, X, Y):                                  # the highest place of the night. Who lets himself fall from up here comes out on top of the wave
    xx, yy = w.xx, w.yy; m = (xx > X(146.6)) & (xx < X(151.4)) & (yy > Y(34)); p.put(m, '0d1738'); p.put(m & (xx > X(150)), '0a1230'); p.put(m & (xx < X(146.6) + 3), '34549a'); n = noise(16, 2, 9); p.put(m & ((yy % 8) < 1) & (n > .5), N['line']); q = m & ((np.abs(yy - Y(24)) < 3) | (np.abs(yy - Y(13)) < 3)); p.put(q, '1b2a58'); p.put(q & edge(q, 1), '4672b8')
    o = (np.hypot(xx - X(149), np.minimum(yy - Y(32.4), 0)) < 20) & (yy < Y(29.6)) & m; p.put(o, '223d7c'); p.put(edge(o, 1), '6fa4e4'); b = np.hypot((xx - X(149)) / 1., (yy - Y(31.2))) < 11; p.put(b & (yy < Y(31.2) + 8), '0a1230'); p.put((np.abs(xx - X(149)) < 14) & (yy >= Y(31.2) + 7) & (yy < Y(31.2) + 10), '0a1230'); p.put(edge(b, 1), 'cfe6ff'); p.put(np.hypot(xx - X(149), yy - Y(31.2) - 12) < 3, '6fa4e4'); cap(p, X(149), Y(34), 5 * D, 66)
    for x, h in ((148.2, 12.6), (149.8, 17.4), (148.2, 22), (149.8, 27)): q = (np.abs(xx - X(x)) < 4) & (np.abs(yy - Y(h)) < 7); p.put(q, N['pane']); p.put(edge(q, -1), '3b5a9c')
    [balcony(p, X, Y, *b) for b in STEPS]
STEPS = ((151., 155., 15.), (143., 147.4, 20.4), (151., 155., 25.8), (143., 147.4, 31.2))
scene('belltower', 'night', 142.6, 155.4, 10, 38.6, -5, belltower); [step('night', f'bell step {i}', *b) for i, b in enumerate(STEPS)]
def end(p, X, Y): house(p, X, Y, 211.6, 226, 30, sd=41, lit=.55)
scene('end_house', 'night', 211, 226, 0, 30.4, 2, end); solid('night', 'end house', [(211.6, 0), (211.6, 40), (215, 40), (215, 0)])
def back_2(p, X, Y): C_ = ('0d1738', '0a1230', '2f4d90', '16264f'); [tower(p, X(x), h * D, wd * D, t, C_, s, .5) for x, h, wd, t, s in ((169, 7.6, 3.2, 'onion', 51), (176, 12.4, 3.6, 'spire', 52), (183.4, 6.2, 5., 'gable', 53), (190.8, 9.6, 3., 'spire', 54), (199, 14., 3.8, 'onion', 55), (206.6, 7.8, 4.4, 'gable', 56))]
scene('behind_2', 'night', 166, 211, 0, 21, -8, back_2)
piece('pane_lit', 11, 15, lambda p: (p.put((np.abs(w.xx - 5) < 5) & (np.hypot(w.xx - 5, np.minimum(w.yy - 5, 0)) < 5) & (w.yy < 14), 'ffc861'), p.put((np.abs(w.xx - 5) < 4) & (np.hypot(w.xx - 5, np.minimum(w.yy - 5, 0)) < 4) & (w.yy < 13) & (w.yy > 2), 'ffe6a8'), p.put((w.xx == 5) | (w.yy == 7), 'c98a3a')) and None or p.m.__iand__((np.abs(w.xx - 5) < 5.5) & (w.yy < 14)))
piece('pane_bird', 11, 15, lambda p: (p.put((np.abs(w.xx - 5) < 5) & (np.hypot(w.xx - 5, np.minimum(w.yy - 5, 0)) < 5) & (w.yy < 14), 'ffc861'), p.put((np.abs(w.xx - 5) < 4) & (np.hypot(w.xx - 5, np.minimum(w.yy - 5, 0)) < 4) & (w.yy < 13) & (w.yy > 2), 'ffe6a8'), p.put((np.hypot(w.xx - 5, w.yy - 6) < 2.3) | (np.hypot((w.xx - 5) / 1.2, w.yy - 12) < 3.4) & (w.yy < 14), '1b2a58'), p.put((np.abs(w.yy - 6) < 1) & (w.xx > 6) & (w.xx < 9), '1b2a58')) and None or p.m.__iand__((np.abs(w.xx - 5) < 5.5) & (w.yy < 14)))

# ==== WAYS, ROOMS, THINGS ====
book['throats'] = [dict(picture='Glass_Lake', at=[16., 104.], above=11.5, way=[-1, 0], id='Lake_2', to='Glass', target='Right_5', enter=[47., 101.], reach=0.), dict(picture='Street_Lake', at=[16., 4.], above=11.5, way=[-1, 0], id='Lake_3', to='Street', target='Mire_4', enter=[47., 1.], reach=0.), dict(picture='Book_Lake', at=[240., 104.], above=11.5, way=[1, 0], id='Lake_1', to='Book', target='Archive_2', enter=[208., 101.], reach=0.)] if '--ways' in sys.argv or os.path.exists(os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Throats', 'Glass_Lake.png')) else []
if not book['throats']: book['doors'] = [dict(name='In', id='Lake_2', to='Glass', target='Right_5', at=[47., 101.], offset=[-20., 1.5], size=[.6, 4.])]
book['rooms'] = [dict(name='Mirror Lake', at=[-20, 90, 276, 142], view=[-20, 92, 276, 142]), dict(name='The Other Side', at=[-20, -9, 276, 42], view=[-20, -8, 226, 42])]; book['edge'] = [-20, -9, 276, 142]
def lantern(p):                                          # it went out a long time ago. The light it had is frozen into the wave over there
    xx, yy = w.xx, w.yy; m = (np.abs(xx - 13.5) < 1.6) & (yy > 18); p.put(m, '7d8fb8'); p.put(m & (xx > 13.5), '4a5a86'); p.put((np.abs(xx - 13.5) < 6) & (yy > 56), '7d8fb8'); p.put((np.abs(xx - 13.5) < 8) & (yy > 59), '5a6b98'); q = p.poly([(6, 7), (21, 7), (19, 20), (8, 20)], 'dfeefc'); p.put(q & (xx > 14), 'b4cbe6'); p.put(edge(q, 0, 1) | edge(q, 0, -1), '5a6b98'); p.poly([(4, 7), (23, 7), (17, 1), (10, 1)], '7d8fb8'); p.put((yy > 19) & (yy < 23) & (np.abs(xx - 13.5) < 7), '5a6b98'); p.put(np.hypot(xx - 13.5, yy - 15) < 3, 'ffffff')
piece('lantern', 27, 62, lantern); lake['lamp'] = dict(id='lake_lamp', x=147., y=10.)
import props; props.add(piece)
book['things'] = [dict(kind='rest', id='lake_checkpoint', what='Mirror Lake', x=46., y=100.), dict(kind='rest', id='lake_mirror_checkpoint', what='The Other Side', x=170., y=0.), dict(kind='prize', id='lake_hold_slot', what='good|Assets/Data/Talismen/Talisman Slot.asset', x=150., y=128.2)]
for i, (x, y) in enumerate(((75.4, 101.2), (90., 9.8), (123.6, 107.8), (129., 0.), (153., 25.8), (184., 100.))): book['things'].append(dict(kind='money', id=f'lake_money_{i + 1}', what='', x=x, y=y))
FOES = (('Ice Crane', 62., 100.), ('Slider', 90., 0.), ('Slider', 125., 0.), ('Anchor Man', 123.4, 107.6), ('Anchor Man', 151., 10.), ('Slider', 94., 100.), ('Slider', 149., 100.), ('Slider', 236., 0.), ('Anchor Man', 116., 0.))

if __name__ == '__main__':
    for i, (what, x, y) in enumerate(FOES): book['things'].append(dict(kind='foe', id=f'lake_foe_{i}', what='Enemies/Lake/' + what, x=x, y=y))
    json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_MirrorLake.json'), 'w'), indent=0)
    im = Image.new('RGBA', (W_ * D, 84 * D), (0, 0, 0, 255)); mid = 42 * D        # as he sees it: day above, night hanging
    def lay(q, x, y):
        x, y = int(round(x)), int(round(y))
        if x >= im.width or y >= im.height or x + q.width <= 0 or y + q.height <= 0: return
        im.alpha_composite(q.crop((max(0, -x), max(0, -y), q.width, q.height)), (max(0, x), max(0, y)))
    for s in lake['sheets']:
        a = art[s['name']]
        for i in range(im.width // a.width + 1): lay(a, i * a.width, mid - a.height) if s['day'] else lay(a.transpose(Image.FLIP_TOP_BOTTOM), i * a.width, mid)
    todo = [(q['order'], q['file'], q['at'][0], q['at'][1]) for q in book['pieces']] + [(q['order'] if 'order' in q else -1, q['file'], q['x'], q['y']) for q in lake['others']] + [(1, 'plug', 141, 100)] + [(-1, 'film_0', a, 99.25 - 22 / D) for a, b in HOLES] + [(3 if v['y'] < 20 else -4, 'pane_bird' if i % 5 == 2 else 'pane_lit', v['x'] - 5.5 / D, v['y'] - 7.5 / D) for i, v in enumerate(lake['windows'])]
    for o, f, x, y in sorted(todo, key=lambda t: t[0]):
        a = art[f]
        if y > 60: lay(a, x * D, mid - (y - 99.25) * D - a.height)
        else: lay(a.transpose(Image.FLIP_TOP_BOTTOM), x * D, mid + (y + .75) * D)
    im = im.convert('RGB'); im.save(os.path.join(ROOT, 'Temp', 'places', 'Lake.png')); im.resize((im.width // 2, im.height // 2), Image.BILINEAR).save(os.path.join(ROOT, 'Temp', 'places', 'Lake_half.png'))
    print(len(art), 'pieces', len(book['pieces']), 'hung', len(book['solids']), 'solid', len(lake['windows']), 'windows')
