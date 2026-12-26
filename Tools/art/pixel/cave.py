# TRY-OUT, easy to take away again: a dark cave with old paintings. The fire on his head grows while he runs, and what it lights up moves with him.
#   py -3 Tools/art/pixel/cave.py     -> Assets/Sprites/Pixel/Places/Cave, place_Cave.json, Temp/places/Cave.png      then in Unity: Ashenlum > Places > The painted cave (try-out)
# To take it away: this file, place_Cave.json, Assets/Sprites/Pixel/Places/Cave, Assets/Scripts/World/Cave, PlaceBuilder.Cave.cs, Assets/Resources/Pixel/Crown.txt, Scenes/Cave.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import worlds as w
from worlds import Pic, noise, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Places', 'Cave'); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(ROOT, 'Temp', 'places'), exist_ok=True)
D = 16; BOX = (0, 0, 160, 27); art = {}; pi = np.pi
book = dict(box=BOX, start=[9., 9.1], back=[], drift=[dict(colour='c9a06a', count=14, x=.2, y=.12, size=1)], pieces=[], solids=[], bridges=[], lifts=[], rooms=[], doors=[], things=[], seeds=[], throats=[], ins=[], streams=[], tied=[])
def save(name, p): a = np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')]); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); art[name] = im
def piece(name, W, H, fn): w.size(int(W), int(H)); p = Pic(); fn(p); save(name, p)
def hang(name, x, y, order, anchor=(0, 0)): h = art[name].height; book['pieces'].append(dict(file=name, at=[x - anchor[0] / D, y - (h - anchor[1]) / D], order=order, follow=0.))
def stand(name, pts, through=False, closed=False): book['solids'].append(dict(name=name, line=[round(float(v), 4) for q in pts for v in q], through=through, closed=closed))

# ==== THE WALL: pale stone, smooth enough to paint on ====
TONES = ('5a4234', '765842', '957252', 'b28c64', 'c8a67c', 'dcc096')
def wall(p):
    yy = w.yy; h = .5 * noise(150, 3, 1) + .34 * noise(54, 3, 2) + .10 * noise(18, 2, 3); gy, gx = np.gradient(nd.gaussian_filter(h, 2.2)); s = -(gx * .8 + gy * 1.) * 34
    up = np.clip((yy - 60) / 90., 0, 1) * np.clip((372 - yy) / 70., 0, 1); t = 1.2 + 2.1 * up + s * 1.5 + (h - .5) * 1.6
    i = np.clip(np.round(t), 0, 5).astype('u1'); i = nd.median_filter(i, 7); [p.put(i == k, c) for k, c in enumerate(TONES)]
    r = np.random.default_rng(4)                                                     # cracks, few and long. Water has run down in some places
    for _ in range(26):
        x, y = r.integers(0, w.W), r.integers(30, 330); q = [(x, y)]
        for _ in range(r.integers(5, 12)): q.append((q[-1][0] + r.integers(-9, 16), q[-1][1] + r.integers(-3, 13)))
        p.line([(a + 1, b + 1) for a, b in q], TONES[4]); p.line(q, TONES[1])
    for x in r.integers(0, w.W, 16): L = r.integers(50, 170); m = (np.abs(w.xx - x - 3 * np.sin(yy / 23. + x)) < 2.5 + 2 * np.sin(yy / 31.)) & (yy < 40 + L); p.put(m, TONES[4]); p.put(m & (np.abs(w.xx - x + 1 - 3 * np.sin(yy / 23. + x)) < 1), TONES[5])
piece('wall', 160 * D, 27 * D, wall); hang('wall', 0, 27, -20)

# ==== THE ROCK he walks on, and the roof ====
FLOORS = [(0, 50, 8.), (55, 66, 9.), (72, 80, 11.), (92, 106, 9.), (112, 160, 8.)]; STONE = ('1d1722', '2c232e', '3f323c', '574650', 'f0c48c', 'a87a58')
def rocky(p, m, sd, top=True):
    n = noise(26, 3, sd); f = noise(9, 2, sd + 3); p.put(m, STONE[1]); p.put(m & (n > .52), STONE[2]); p.put(m & (n > .74), STONE[3]); p.put(m & (n < .26), STONE[0]); e = nd.distance_transform_edt(np.pad(m, 8, mode='edge'))[8:-8, 8:-8]; p.put(m & (e < 3), STONE[0])
    if top: g = m & ~np.pad(m, ((2, 0), (0, 0)))[:-2]; p.put(m & ~np.pad(m, ((6, 0), (0, 0)))[:-6] & (f > .38), STONE[3]); p.put(m & ~np.pad(m, ((3, 0), (0, 0)))[:-3], STONE[5]); p.put(g, STONE[4])
def ground(l, r_, y):
    def fn(p):
        X = w.xx; r = np.random.default_rng(int(l) + 3); H = w.H; j = nd.gaussian_filter1d(r.normal(0, 1, H), 7) * 12; k = np.arange(H); a = np.where(l <= 0, -9, 6 + np.maximum(0, j[k]) + k * .10 * (k > 12)); b = np.where(r_ >= 160, 1e5, w.W - 7 - np.maximum(0, np.roll(j, 31)[k]) - k * .13 * (k > 12))
        a = np.where(k < 5, 5 - k * .5 * (l > 0), a) if l > 0 else a; b = np.where(k < 5, w.W - 6 + k * .5, b) if r_ < 160 else b
        rocky(p, (X > a[:, None]) & (X < b[:, None]), int(l) + 5)
    return fn
for i, (l, r_, y) in enumerate(FLOORS):
    a, b = (l if l <= 0 else l - .4), (r_ if r_ >= 160 else r_ + .4); piece(f'rock_{i}', (b - a) * D, y * D, ground(l, r_, y)); hang(f'rock_{i}', a, y, -2)
    stand(f'rock {i}', [(l, y), (r_, y), (r_ - .7 * (r_ < 160), 0), (l + .7 * (l > 0), 0)], False, True)
def roof(p):
    X, Y = w.xx, w.yy; r = np.random.default_rng(12); b = 34 + 26 * noise(90, 3, 7)[0] + 8 * noise(22, 2, 8)[0]
    for _ in range(46): x, wd, L = r.integers(0, w.W), r.integers(5, 15), r.integers(14, 64); d = np.abs(np.arange(w.W) - x) / wd; b = np.maximum(b, 40 + L * np.clip(1 - d, 0, 1) ** .8)
    m = Y < b[None]; rocky(p, m, 9, False); e = m & ~np.pad(m, ((0, 2), (0, 0)))[2:]; p.put(e, STONE[3]); p.put(e & (noise(14, 1, 3) > .5), STONE[5])
piece('roof', 160 * D, 8 * D, roof); hang('roof', 0, 27, -3)
stand('left', [(0, 0), (1.2, 0), (1.2, 27), (0, 27)], False, True); stand('right', [(158.8, 0), (160, 0), (160, 27), (158.8, 27)], False, True)

# ==== PAINT ====
COAL, RUST, OCHRE, CHALK, BLOOD = '1d1416', 'a63c1e', 'e0922a', 'fff3dc', '74201a'
def limb(p, a, b, wa, wb, c):                                                          # a stroke that is thick at one end
    xx, yy = w.xx, w.yy; a, b = np.array(a, float), np.array(b, float); d = b - a; L = max(np.hypot(*d), 1e-3); u = np.clip(((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / L ** 2, 0, 1); m = np.hypot(xx - a[0] - u * d[0], yy - a[1] - u * d[1]) < (wa + (wb - wa) * u) / 2 + .2; c and p.put(m, c); return m
def stroke(p, pts, wa, wb, c): n = len(pts) - 1; m = np.zeros((w.H, w.W), bool); [m.__ior__(limb(p, pts[i], pts[i + 1], wa + (wb - wa) * i / n, wa + (wb - wa) * (i + 1) / n, None)) for i in range(n)]; c and p.put(m, c); return m
def oval(cx, cy, a, b, t=0.): X, Y = w.xx - cx, w.yy - cy; c, s = np.cos(t), np.sin(t); return ((X * c + Y * s) / a) ** 2 + ((-X * s + Y * c) / b) ** 2 < 1
def joint(hip, foot, l1, l2, back):                                                    # where the leg bends. A bird's heel points backwards
    h, f = np.array(hip, float), np.array(foot, float); d = f - h; L = min(np.hypot(*d), l1 + l2 - .2); a = np.arccos(np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1)); t = np.arctan2(d[1], d[0]) + a * back; return h + l1 * np.array([np.cos(t), np.sin(t)])
RUNNERS = dict(ochre=(OCHRE, COAL, CHALK, 1.), rust=(RUST, COAL, CHALK, 1.08), coal=(COAL, COAL, CHALK, .94), chalk=(CHALK, RUST, COAL, .9), chick=(RUST, COAL, CHALK, .5))
def runner(kind, f, n=12):                                                             # a bird that only runs. Every picture is one twelfth of a stride
    body, line, mark, k = RUNNERS[kind]
    def fn(p):
        t = f / n * 2 * pi; G = 70.; bob = 2.6 * np.cos(2 * t + .6) * k; cx, cy = 38., G - 33 * k + bob
        def foot(q): q %= 1.; return (cx + (17 - 34 * q / .45) * k, G) if q < .45 else (cx + (-17 + 34 * (1 - np.cos((q - .45) / .55 * pi)) / 2) * k, G - 15 * k * np.sin((q - .45) / .55 * pi))
        def leg(q, c): h = (cx - 1 * k, cy + 7 * k); ft = foot(q); j = joint(h, ft, 14 * k, 19 * k, 1); limb(p, h, j, 6 * k, 3 * k, c); limb(p, j, ft, 3 * k, 2.2 * k, c); limb(p, ft, (ft[0] + 5 * k, ft[1] - (0 if ft[1] > G - 1 else -2)), 2.4 * k, 1.6 * k, c)
        leg(f / n + .5, line)
        for i in range(4): a = 2.72 + .20 * i + .10 * np.sin(2 * t + i); stroke(p, [(cx - 12 * k, cy - 2 * k), (cx - 19 * k, cy - (6 - i) * k), (cx - 12 * k + 21 * k * np.cos(a), cy - 2 * k - 21 * k * np.sin(a) * .7)], 5 * k, 1.6 * k, body if i % 2 else line)
        h = (cx + 23 * k, cy - 25 * k - bob * .6); nk = curve([(cx + 9 * k, cy - 3 * k), (cx + 16 * k, cy - 8 * k), (cx + 15 * k, cy - 18 * k), h], 5)
        full = oval(cx, cy, 15.5 * k, 9.6 * k, -.16) | stroke(p, nk, 7.5 * k, 4.4 * k, None) | oval(h[0] + 1, h[1], 4.6 * k, 3.7 * k)
        p.put(nd.binary_dilation(full, iterations=1), line); p.put(full, body)
        limb(p, (h[0] + 4 * k, h[1]), (h[0] + 12 * k, h[1] + 2 * k), 3.6 * k, 1.2, line); p.put(np.hypot(w.xx - h[0] - 1.5, w.yy - h[1] + .6) < 1.3 * max(k, .8), mark)
        for i in range(5): a = 2.5 + i * .24 + .22 * np.sin(2 * t); limb(p, (cx + 2 * k, cy - 3 * k), (cx + 2 * k + 15 * k * np.cos(a), cy - 3 * k - 12 * k * np.sin(a)), 3.4 * k, 1.4 * k, line if body != COAL else mark)
        if k > .6: [p.put(np.hypot(w.xx - cx - x * k, w.yy - cy - y * k) < 1.3, mark) for x, y in ((8, 2), (4, 5), (-1, 6), (-6, 5))]
        leg(f / n, line if body != COAL else BLOOD)
    return fn
for q in RUNNERS: [piece(f'run_{q}_{f}', 80, 72, runner(q, f)) for f in range(12)]

def sunbird(p, cx, cy, op, s, rays=0., feather=9):                                     # the bird that was the sun. op: how far its wings are open, 0 to 1
    for i in range(24):
        if rays <= 0: break
        a = i / 24 * 2 * pi; r0, r1 = 74 * s, (74 + (26 if i % 2 else 16) * rays) * s; limb(p, (cx + r0 * np.cos(a), cy - 10 * s - r0 * np.sin(a) * .8), (cx + r1 * np.cos(a), cy - 10 * s - r1 * np.sin(a) * .8), 4 * s, 2 * s, OCHRE if i % 2 else RUST)
    for i in range(7): a = -pi / 2 + (i - 3) * (.10 + .10 * op); tip = (cx + 64 * s * np.cos(a), cy + 10 * s - 60 * s * np.sin(a)); q = curve([(cx, cy + 14 * s), (cx + (i - 3) * 5 * s, cy + 40 * s), tip], 6); stroke(p, q, 7 * s, 3 * s, COAL); stroke(p, q, 4.6 * s, 1.4 * s, (RUST, OCHRE)[i % 2]); p.put(np.hypot(w.xx - tip[0], w.yy - tip[1]) < 5 * s, COAL); p.put(np.hypot(w.xx - tip[0], w.yy - tip[1]) < 3.4 * s, CHALK)
    for side in (-1, 1):
        sh = (cx + side * 9 * s, cy - 8 * s)
        for row, (L, cs, n_) in enumerate(((92, (RUST, BLOOD), feather), (62, (OCHRE, RUST), feather - 1), (36, (CHALK, OCHRE), feather - 3))):
            for i in range(n_):
                u = i / (n_ - 1); a = np.interp(op, (0, 1), (-1.32 + .16 * u, -.62 + 1.66 * u)); l = L * s * (.62 + .38 * np.sin(.5 + u * 2.2)) * (.72 + .28 * op); e = (sh[0] + side * l * np.cos(a), sh[1] - l * np.sin(a)); m = ((sh[0] + e[0]) / 2 + side * 3 * s, (sh[1] + e[1]) / 2 - 5 * s * op); q = curve([sh, m, e], 6)
                stroke(p, q, 5 * s, 9 * s, COAL); stroke(p, q, 3 * s, 6.6 * s, cs[i % 2])
    full = oval(cx, cy, 11 * s, 23 * s) | stroke(p, curve([(cx, cy - 14 * s), (cx - 3 * s, cy - 28 * s), (cx + 3 * s, cy - 38 * s)], 6), 11 * s, 7 * s, None) | oval(cx + 4 * s, cy - 40 * s, 7 * s, 5.4 * s); p.put(nd.binary_dilation(full, iterations=max(1, int(1.5 * s))), COAL); p.put(full, OCHRE)
    limb(p, (cx + 9 * s, cy - 40 * s), (cx + 20 * s, cy - 37 * s), 5 * s, 1.5, COAL); p.put(np.hypot(w.xx - cx - 5 * s, w.yy - cy + 41 * s) < 1.7 * s, COAL)
    for i in range(3): limb(p, (cx + 1 * s, cy - 44 * s), (cx + (-10 + 6 * i) * s, cy - (58 + 3 * i) * s), 3 * s, 1.6 * s, RUST)
    for j in range(4): [p.put(np.hypot(w.xx - cx - i * 5 * s, w.yy - cy - (j * 7 - 8) * s) < 1.7 * s, CHALK if j % 2 else RUST) for i in (-1, 0, 1)]
for f in range(10): piece(f'sun_{f}', 384, 232, lambda p: sunbird(p, 192, 124, f / 9., 1.34, rays=max(0., f / 9. * 2 - 1.)))

def small(p, x, y, s, up, c=COAL, flame=False):                                        # one of the many. up: how high it holds its wings
    p.put(oval(x, y - 9 * s, 4.6 * s, 7.6 * s), c); p.put(oval(x + 1 * s, y - 19 * s, 3.4 * s, 3.2 * s), c); limb(p, (x + 3 * s, y - 19 * s), (x + 9 * s, y - 18 * s - 2 * up), 2.6 * s, 1.2, c); limb(p, (x - 2 * s, y - 4 * s), (x - 2 * s, y), 2, 2, c); limb(p, (x + 2 * s, y - 4 * s), (x + 2 * s, y), 2, 2, c)
    for sd in (-1, 1): a = -1.0 + 2.0 * up; limb(p, (x + sd * 3 * s, y - 12 * s), (x + sd * (3 + 11 * np.cos(a)) * s, y - (12 + 11 * np.sin(a)) * s), 3.6 * s, 1.8 * s, c)
    if flame: p.put(oval(x - 1, y - 27 * s, 3.2 * s, 6.5 * s, .2), RUST); p.put(oval(x - 1, y - 25 * s, 1.9 * s, 3.8 * s, .2), OCHRE)
TALE = 20
def tale(f):                                                                           # he walks, and it happens. He walks back, and it has not happened
    t = f / (TALE - 1.); st = lambda a, b: float(np.clip((t - a) / (b - a), 0, 1)) ** 1.
    def fn(p):
        G = 170; caught = st(.45, .62); sx, sy = 214, 92 + 18 * caught; op = 1 - .96 * caught
        for i in range(0, w.W, 7): p.put((np.abs(w.xx - i) < 3) & (np.abs(w.yy - G - 2 - 1.5 * np.sin(i)) < 1.6), RUST)
        sunbird(p, sx, sy, op, .74, rays=1.2 * (1 - st(.38, .55)) * (1. if f % 2 else .8), feather=8)
        for i, x in enumerate((118, 142, 164, 262, 284, 306, 330)): lit = 1 - st(.5 + .02 * i, .66 + .02 * i); small(p, x, G + 1, 1. if i % 2 else 1.18, (.62 + .3 * ((f + i) % 2)) * lit, RUST if i in (1, 4) else COAL)
        k = st(.10, .44); kx = -30 + 132 * k; step = np.sin(f * 1.7) * 4 * (k < 1)      # the king of magpies, and what he carries
        for sd in (-1, 1): limb(p, (kx + sd * 5, G - 20), (kx + sd * 6 + sd * step, G), 4, 3, COAL)
        limb(p, (kx - 8, G - 30), (kx - 40, G - 6), 9, 3, COAL); p.put(oval(kx, G - 38, 15, 22), COAL); p.put(oval(kx + 3, G - 32, 9, 14), CHALK); p.put(oval(kx + 5, G - 66, 10, 9), COAL); limb(p, (kx + 13, G - 66), (kx + 30, G - 62), 6, 1.6, COAL); p.put(np.hypot(w.xx - kx - 7, w.yy - G + 68) < 1.8, CHALK); [limb(p, (kx + 4, G - 73), (kx - 6 + 9 * i, G - 90 + 2 * abs(i - 1)), 3.4, 2, OCHRE) for i in range(3)]
        cage = st(.44, .60); cx, cy = (kx + 40 + (sx - kx - 40) * cage, G - 88 - 52 * np.sin(cage * pi) + (sy - (G - 88)) * cage); s = .55 + .5 * cage
        if k > .02:
            dome = lambda q: ((w.xx - cx) / (44 * q)) ** 2 + (np.minimum(w.yy - cy + 6, 0) / (54 * q)) ** 2 < 1; tall = w.yy < cy + 52 * s; o = dome(s) & tall & ~(dome(s - .06) & (w.yy < cy + 48 * s)); limb(p, (kx + 12, G - 46), (cx, cy - 58 * s) if cage < .02 else (kx + 40, G - 58), 5, 3, COAL); p.put(o, COAL); [p.put((np.abs(w.xx - cx - i * 14 * s) < 1.3) & dome(s) & tall, COAL) for i in range(-3, 4)]; p.put((np.abs(w.yy - cy - 8 * s) < 1.3) & dome(s) & tall, COAL)
        if t > .66: k2 = st(.68, .86); small(p, 44, G + 1, 1.25 * max(.2, k2), .9 * k2, COAL, flame=k2 > .5)
        for i in range(26): a = noise.__defaults__ and (i * 97 % 352, i * 53 % 60); p.put((np.abs(w.xx - a[0]) + np.abs(w.yy - a[1] - 4) < 1.6), CHALK)
    return fn
for f in range(TALE): piece(f'tale_{f}', 368, 178, tale(f))
def fly(f):
    a = (.9, .25, -.55, .1)[f]
    def fn(p): p.put(oval(16, 13, 6, 2.8), COAL); limb(p, (21, 12), (26, 11), 3, 1, COAL); limb(p, (10, 13), (4, 14), 3, 4, COAL); [limb(p, (16 + 2 * s, 12), (15 + 7 * s, 12 - 12 * a), 5, 2, c) for s, c in ((1, RUST), (-1, COAL))]
    return fn
for f in range(4): piece(f'fly_{f}', 30, 28, fly(f))
def branch(p):                                                                          # two of them hold a branch for whoever has light enough to see it
    q = curve([(4, 8), (50, 6), (92, 9), (108, 6)], 8); stroke(p, q, 6, 4, COAL); stroke(p, q, 3.4, 2, CHALK)
    for x, fl in ((26, 1), (82, -1)): p.put(oval(x, 24, 8, 5), COAL); limb(p, (x + 7 * fl, 22), (x + 13 * fl, 16), 4, 2.5, COAL); limb(p, (x + 13 * fl, 15), (x + 15 * fl, 9), 2.4, 1.4, COAL); [limb(p, (x, 22), (x - 12 * fl, 22 + d), 4, 1.6, RUST) for d in (-7, 2, 9)]
    [limb(p, (x, 8), (x + 3, 14), 2, 1.4, OCHRE) for x in (12, 48, 60, 98)]
piece('branch', 112, 36, branch)
def hand(p, x, y, s, fl, m0=None):
    m = oval(x, y, 7 * s, 8 * s); [m.__ior__(limb(p, (x + fl * (i - 1.5) * 3.4 * s, y - 5 * s), (x + fl * (i - 1.5) * 5.2 * s, y - (19 - 2.4 * abs(i - 1.4)) * s), 4.4 * s, 3.2 * s, None)) for i in range(4)]; m |= limb(p, (x - fl * 6 * s, y), (x - fl * 14 * s, y - 7 * s), 4.6 * s, 3.4 * s, None); return m
def hands(p):                                                                           # whoever was here before held a hand to the wall and blew paint over it
    r = np.random.default_rng(2)
    for x, y, s, fl, c in ((26, 40, 1., 1, RUST), (62, 30, .9, -1, COAL), (96, 48, 1.05, 1, OCHRE), (52, 68, .8, 1, RUST)): m = hand(p, x, y, s, fl); d = nd.distance_transform_edt(~m); z = noise(5, 2, int(x)); p.put((d > 0) & (d < 9) & (z + (9 - d) / 14 > .62), c)
piece('hands', 124, 90, hands); hang('hands', 3.4, 16.4, -14); hang('hands', 40.8, 17.2, -14)

book['deep'] = [0, -9, 160, 3.2]
# Nothing leads here yet. The door is only there so that he can be sent in; it lies outside, and Paint() takes its picture away.
book['doors'] = [dict(name='DoorOut', id='Cave_1', to='Emberfall', target='', at=[9., 8.85], offset=[-20., 1.5], size=[.6, 4.])]
book['rooms'] = [dict(name='The Painted Cave', at=[0, 0, 160, 27], view=[0, 0, 160, 27])]; book['edge'] = [0, 0, 160, 27]
import props; props.add(piece)
book['things'] = [dict(kind='money', id='cave_money_0', what='', x=99.4, y=15.), dict(kind='money', id='cave_money_1', what='', x=152., y=8.)]
book['cave'] = dict(tale=[13.5, 10.2, 12.5, 37.5], sun=[134., 8.9], branches=[84., 11.2, 0, 96., 14.9, 1], floors=[v for q in FLOORS for v in q])

if __name__ == '__main__':
    json.dump(book, open(os.path.join(ROOT, 'Tools', 'art', 'pixel', 'place_Cave.json'), 'w'), indent=0); im = Image.new('RGBA', (160 * D, 27 * D), (0, 0, 0, 255))
    def lay(n, x, y): q = art[n]; im.alpha_composite(q, (max(0, int(x * D)), max(0, int((27 - y) * D) - q.height)))
    lay('wall', 0, 0); [lay(q['file'], *q['at']) for q in book['pieces'] if q['file'] == 'hands']; lay('tale_6', 13.5, 10.2); lay('sun_9', 122, 8.9); lay('branch', 84, 9.4); lay('branch', 96, 13.1)
    for i, q in enumerate(RUNNERS): lay(f'run_{q}_{i * 2}', 55 + i * 5, 9.6)
    [lay(q['file'], *q['at']) for q in book['pieces'] if q['file'] not in ('hands', 'wall')]; im.convert('RGB').save(os.path.join(ROOT, 'Temp', 'places', 'Cave.png'))
    s = Image.new('RGB', (1840, 178 * 4 + 72 * 5 + 256 * 2), (178, 140, 100)); [s.paste(art[f'tale_{f}'], (f % 5 * 368, f // 5 * 178), art[f'tale_{f}']) for f in range(TALE)]; [s.paste(art[f'run_{q}_{f}'], (f * 80, 712 + i * 72), art[f'run_{q}_{f}']) for i, q in enumerate(RUNNERS) for f in range(12)]; [s.paste(art[f'sun_{f}'], (k % 4 * 416, 1072 + k // 4 * 240), art[f'sun_{f}']) for k, f in enumerate((0, 1, 2, 3, 4, 6, 8, 9))]; [s.paste(art[f'fly_{f}'], (1000 + f * 40, 720), art[f'fly_{f}']) for f in range(4)]; s.save(os.path.join(ROOT, 'Temp', 'places', 'Cave_paint.png'))
    print(len(art), 'pieces', len(book['pieces']), 'hung', len(book['solids']), 'solid')
