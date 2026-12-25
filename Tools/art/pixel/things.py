# Everything he touches, in dots. Each picture has the name, the size in units and the foot point of the painted one it replaces, so no scene and no script has to know.
#   py -3 things.py [Sheet ...]  -> Assets/Sprites/Pixel/Things/<Sheet>.png + Tools/art/pixel/sheets/<Sheet>.json;  Unity: PixelThings.Import() lays them over the old files.
import sys, os, json
from ledges import *
OLD = {}
def old(sheet, n):                                       # size in dots and the foot point, from the list of the painted sheet
    if sheet not in OLD: OLD[sheet] = {i['name']: i for i in json.load(open(f'Tools/art/{sheet}.json'))['items']}
    i = OLD[sheet][n]; return i['w'] / 4, i['h'] / 4, i['px'] * i['w'] / 4, (1 - i['py']) * i['h'] / 4
def tint(c, **m):                                        # the colours of a region instead of the common ones
    a = rgba(c)
    for k, cols in m.items():
        for n in range(6): a[c == KEYS.index(k) * N + n, :3] = np.clip(np.round(np.asarray(cols[n], 'f4')), 0, 255)
    return a
rk = lambda T: T['rock'][1:7]
def D(w, h): return Dots(int(np.ceil(w)), int(np.ceil(h)))
def light(a, x, y, R, col, k=.5, steps=5):               # flat rings of light that are part of the picture itself
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; f = np.floor(np.clip(1 - np.hypot(xx - x, yy - y) / R, 0, 1) * steps) / steps * k; al = a[..., 3] / 255.; o = a.copy(); e = al < .5; o[e, :3] = col; o[e, 3] = np.round(f[e] * 255); return o
fire6 = RAMP['fire']; pale = C('8a7a5a b8a070 dcc58c f2e2ae fdf4d0 ffffff'); green6 = C('1a2c14 32521e 5f8a2a 9cc23c d6ee7a f8ffd0')

def jar(tall, look, r):
    w, h = (14, 24) if tall else (16, 18); d = Dots(w, h); x = w / 2
    if tall: d.bone((x, 11.5), (x, 17), 4.6, 4.4, 'rag', amb=.12); d.flat([(x - 2.6, 19.6), (x + 2.6, 19.6), (x + 3.4, 24), (x - 3.4, 24)], 'rag', 1, amb=.02); d.flat([(x - 2.2, 4), (x + 2.2, 4), (x + 2.6, 8), (x - 2.6, 8)], 'rag', 1.2, amb=.1); d.flat([(x - 3.6, 2), (x + 3.6, 2), (x + 3.2, 4.4), (x - 3.2, 4.4)], 'rag', 1, amb=.35); d.crease([(x - 5, 12), (x, 13.4), (x + 5, 12)], .7, -.3); d.crease([(x - 5, 14.6), (x, 16), (x + 5, 14.6)], .7, .22); d.crease([(x + 1, 13), (x + 2.6, 16), (x + 1.6, 19)], .5, -.35)
    else: d.bone((x - .4, 11.4), (x + .4, 12), 5.6, 5.5, 'rag', amb=.12); d.flat([(x - 3, 3.6), (x + 3, 3.6), (x + 3.2, 7), (x - 3.2, 7)], 'rag', 1.2, amb=.1); d.flat([(x - 4.4, 1.8), (x + 4.4, 1.8), (x + 4, 4), (x - 4, 4)], 'rag', 1, amb=.35); d.crease([(x - 6, 10), (x, 11.6), (x + 6, 10)], .7, -.3); d.crease([(x - 6, 12.6), (x, 14.2), (x + 6, 12.6)], .7, .22); d.crease([(x - 2, 6), (x - 3, 9), (x - 1.4, 12)], .5, -.35)
    if look == 'moss': d.flat([(x - 5, 9), (x - 3, 5), (x + 1, 4.4), (x + 2, 6.4), (x - 1, 8), (x - 2.4, 11)], 'moss', 1.4, amb=.3)
    c = d.done(); return tint(c, rag=dict(ash=C('17141a 2e2830 4d434a 756866 a3937f d2c3a0'), moss=C('14140f 2a2a1c 47442c 6a633e 948a58 c4b981'), sky=C('151823 262d3f 3f4a61 61708a 8c9db2 c3d0da'))[look], moss=C('16211f 25402c 3d6238 63864a 93ab5a c4cf7c'))

def shards(k, r):                                        # the rock that holds his money: whole, struck, broken, empty
    w, h = 48, 43; d = Dots(w, h); [d.bone((x, 38 - q), (x + l, 38.5), a, b, 'ash', amb=.04, add=-.12) for x, l, q, a, b in ((6, 8, 0, 4.2, 3.4), (17, 9, 1, 5, 5), (31, 7, 0, 4.6, 3.6), (41, 2, -1, 3, 2))]
    S6 = [(24, -1.57, 31, 5.2), (16, -1.92, 24, 4.4), (32, -1.22, 25, 4.4), (10, -2.3, 16, 3.4), (38, -.82, 17, 3.4), (27, -1.38, 20, 3.6), (20, -1.72, 17, 3.2)]; cut = [(1, 1, 1, 1, 1, 1, 1), (.62, 1, .78, 1, .8, 1, 1), (.34, .55, .4, .7, .5, .6, .9), (.13, .2, .14, .25, .2, .16, .2)][k]
    for (x, a, l, b), q in sorted(zip(S6, cut), key=lambda z: -z[0][2]):
        o = v2(x, 38); n = v2(-np.sin(a), np.cos(a)); l2 = l * q; tip = [step(o, a, l2 - b * 1.4) - n * b * .9, step(o, a, l2), step(o, a, l2 - b * 1.4) + n * b * .9] if q > .9 else [step(o, a, l2) - n * b, step(o, a, l2 - 2.4) - n * b * .2, step(o, a, l2 + 1) + n * b * .3, step(o, a, l2 - 1.6) + n * b]
        d.flat([o - n * b * .8] + tip + [o + n * b * .8], 'fire', .8, amb=-.12, add=-.08 * (l < 20), shade=.2); top = step(o, a, l2 if q > .9 else l2 - 2); d.flat([o - n * b * .8, tip[0], top, step(o, a, l2 * .5) + n * b * .1, o + n * b * .15], 'fire', .8, amb=.16, add=-.06 * (l < 20), shade=0)
    [d.bone((x, 41), (x + 2, 41), 2.6, 2, 'ash', amb=.08) for x in (12, 24, 35)]
    return tint(d.done(), fire=C('5a2410 9a4312 d9711c f7a238 ffd070 fff3c0'))

def hooklantern(w, h):
    d = D(w, h); x, y = 20, 29; p = [(x + 5 * np.sin(t), 6 - 5 * np.cos(t)) for t in np.linspace(-1.2, 3.1, 8)]; d.tube(p, 1.1, 'iron', amb=.2); d.bone((x, 11), (x, 18), 1, 1, 'iron', amb=.2); d.bone((x, y), (x, y), 10, 10, 'bone', amb=.70)
    d.flat([(x - 6, 21), (x - 3, 17), (x + 3, 17), (x + 6, 21), (x + 4, 22), (x - 4, 22)], 'iron', 1.4, amb=.2); [d.dot(x + q * np.sqrt(max(0, 1 - ((y0 - 29) / 10.5) ** 2)), y0, 'iron', 1) for q in (-9.6, -3.6, 3.4, 9.4) for y0 in range(20, 39)]; [d.dot(x0, 29, 'iron', 2) for x0 in range(10, 30)]; d.flat([(x - 5, 37), (x + 5, 37), (x + 2, 41), (x, 46), (x - 2, 41)], 'iron', 1.4, amb=.2); return tint(d.done(), bone=pale)
def sporecap(w, h):                                      # it throws him up: a wide soft cap with light under it
    d = D(w, h); d.flat([(53, 22), (73, 22), (70, 30), (76, 38), (50, 38), (56, 30)], 'bone', 4, amb=.02); d.flat([(4, 20), (24, 25), (62, 27), (102, 25), (121, 20), (100, 18), (24, 18)], 'moss', 1.6, amb=.55); [d.crease([(q, 19), (62 + (q - 62) * .6, 27)], .5, -.4, 'moss') for q in range(12, 118, 7)]
    d.flat([(1, 20), (4, 12), (18, 5), (40, 1.4), (64, .6), (88, 1.6), (108, 5), (121, 12), (124, 20), (108, 21.4), (84, 18.6), (62, 18), (40, 18.8), (16, 21.4)], 'blood', 8, amb=.12); [d.bone((x, y), (x + l, y), a, a, 'bone', amb=.34, shade=0) for x, y, l, a in ((22, 10, 5, 2.2), (44, 6, 6, 2.6), (70, 8, 9, 2.4), (92, 6.4, 3, 1.8), (106, 12, 3, 1.8), (57, 13, 3, 1.4), (33, 15, 2, 1.2), (84, 13.4, 2, 1.3))]
    return tint(d.done(), blood=C('1c0f16 3a1a22 63302c 91503a bd7a4c e2ab6c'), moss=C('3c3a1a 5c5a24 88862f b8b444 e2dd74 fbf7c0'), bone=C('2c2420 54453a 86705a b89f7c e0cba0 faf0d0'))
def plinth(w, h):                                        # the bowl a gift lies in
    d = D(w, h); x = 16; d.flat([(7, 35), (10, 30), (13, 28), (13, 19), (19, 19), (19, 28), (22, 30), (25, 35)], 'stone', 3, amb=.1); d.flat([(1, 9), (4, 17), (11, 21), (21, 21), (28, 17), (31, 9), (22, 11), (10, 11)], 'stone', 4, amb=.12); d.flat([(1, 9), (8, 6), (24, 6), (31, 9), (24, 12), (8, 12)], 'stone', 1.4, amb=.42); d.flat([(5, 9), (10, 7.4), (22, 7.4), (27, 9), (22, 10.8), (10, 10.8)], 'fire', 1.6, amb=.6, shade=0); d.crease([(10, 13), (12, 20)], .6, -.3); d.crease([(21, 12), (19, 18)], .6, -.3); return tint(d.done())

def thorns(n, w, h, key, r, lo, hi, lean=.25, wide=2.4, amb=.12):                     # a bed of points that repeats sideways: what sticks out on the right comes in on the left
    d = Dots(w * 3, h); q = [(w * (i + r.uniform(.1, .9)) / n, r.uniform(lo, hi), r.uniform(-lean, lean), r.uniform(.75, 1.2)) for i in range(n)]
    for x, l, a, k in sorted(q, key=lambda z: -z[1]):
        for o in (0, w, 2 * w): b = v2(x + o, h); t = v2(x + o + np.sin(a) * l, h - np.cos(a) * l); m = (b + t) / 2 + v2(np.sin(a * 2) * 2, 0); d.flat([b - v2(wide * k, 0), m - v2(wide * k * .62, 0), t, m + v2(wide * k * .62, 0), b + v2(wide * k, 0)], key, 1.6, amb=amb)
    return d.done()[:, w:2 * w]
def gate(w, h, T, r, n=3, top='point', bar=None, bands=(.12, .5, .86)):
    d = D(w, h); ow = w / n; bar = bar or 'iron'
    for i in range(n): x = ow * (i + .5); d.flat([(x - 2.6, 9), (x, 0 if top == 'point' else 7), (x + 2.6, 9), (x + 2.6, h - 6), (x, h), (x - 2.6, h - 6)], bar, 2, amb=.12); d.crease([(x + 1.4, 10), (x + 1.4, h - 6)], .6, -.2)
    for b in bands: y = h * b; d.flat([(0, y - 2.6), (w, y - 2.6), (w, y + 2.6), (0, y + 2.6)], 'stone', 1.6, amb=.22); [d.bone((ow * (i + .5), y), (ow * (i + .5), y), 1.1, 1.1, 'stone', amb=.4) for i in range(n)]
    return d.done()
def vines(w, h, r):                                      # a gate that grew
    d = D(w, h); y = np.linspace(-4, h + 4, 24)
    for i in range(5):
        a, p, k = r.uniform(5, 11), r.uniform(0, 6), r.uniform(12, 19); x = 19 + (i - 2) * 4 + a * np.sin(y / k + p); th = r.uniform(1.6, 3.2); key = 'wood' if i % 2 == 0 else 'moss'
        d.tube(list(zip(x, y)), th, key, amb=.1, shade=.16)
        for j in range(1, 22, 2): s = r.choice((-1, 1)); d.flat([(x[j], y[j] - 1.6), (x[j] + s * (th + 5), y[j] - 3), (x[j], y[j] + 1.6)], key, 1, amb=.2, shade=0)
    return d.done()
def woodendoor(w, h):
    d = D(w, h); [d.flat([(x, 5 + (i % 2) * 3), (x + 3, 2 + (i % 3)), (x + 6.6, 4), (x + 6.6, h), (x, h)], 'wood', 1.6, amb=.12, add=(-.05, .05, 0, -.03)[i]) for i, x in enumerate((.4, 7, 13.6, 20.2))]; [d.flat([(0, y), (27, y + 1), (27, y + 5), (0, y + 4)], 'iron', 1.6, amb=.12) for y in (17, 48, 78)]; d.bone((20, 40), (20, 40), 2, 2, 'iron', amb=.4); [d.dot(12 + i, 28 + j, 'moss', 5) for i in range(3) for j in range(3 if i == 1 else 2)]; return d.done()
def tile(w, h, f, T=None):
    s = Sheet(w, h); s.c = np.zeros((h, w, 3)); s.al = np.zeros((h, w)); f(s); return rgb(s)
def pool(w, h, cols, r, bright, top=2):                  # what lies in the pits: a bright skin, then flat layers going down
    def f(s):
        n = wrapnoise(h, w, 16, r, 2); yy = np.arange(h)[:, None]; sk = top + np.round(1.2 * np.sin(np.arange(w) / w * 2 * np.pi * 2))[None]; m = yy >= sk; t = .98 - (yy - sk) / (h - 4) * .92 + .5 * (n - .5); s.fill(m, cols, t, 0); s.al = np.where(m, .96, 0); b = (yy >= sk) & (yy < sk + 2); s.c[np.broadcast_to(b, (h, w))] = bright[1]; b = yy == sk; s.c[np.broadcast_to(b, (h, w))] = bright[0]; s.al = np.where(m, 1., 0.)
        for i in range(9):
            x, y, l = int(r.integers(0, w)), int(r.integers(7, h - 4)), int(r.integers(5, 16)); [lay(s, (x + k) % w, y, cols[-2 if y < 15 else -3]) for k in range(l)]
    return tile(w, h, f)
def hot(on, w=64, h=13):
    def f(s):
        c = C('2a1210 7a2412 c84a18 f58a2a ffd06a fff3c0') if on else C('0e0a0d 1c1417 2e2024 453033 5d4243 7a5a55')
        for x in range(w):
            for y in range(h):
                g = x % 8; bar = g in (0, 1); k = (4 if y == 0 else 1 if y > h - 3 else 0 if bar and not on else 3 if not bar and on else 2); k = k + (1 if on and not bar and 3 <= y <= 7 else 0); k = 1 if on and bar and y > 0 else k; k = 0 if not on and not bar and 2 < y < h - 3 else k; lay(s, x, y, c[k])
    return tile(w, h, f)
def belt(k, w=64, h=13):
    def f(s):
        c = C('0e0a0d 1c1417 2e2024 453033 6b4438 9c6647 d9945a')
        for x in range(w):
            for y in range(h): q = (x - k * 4 + abs(y - 6)) % 16; lay(s, x, y, c[5 if y == 0 else 4 if y == 1 else 0 if y > h - 2 else 6 if 3 < y < 10 and q in (0, 1) else 5 if 3 < y < 10 and q == 2 else 1 if y in (3, 10) else 2])
    return tile(w, h, f)
def plate(w, h): d = D(w, h); d.flat([(0, 2), (82, 2), (82, 13), (0, 13)], 'iron', 2.4, amb=.14); [d.bone((x, 7.5), (x, 7.5), 1.2, 1.2, 'iron', amb=.45) for x in range(6, 80, 14)]; return d.done()
def igniter(w, h, lit):
    d = D(w, h); x, y = 23, 23; d.flat([(19, 36), (27, 36), (28, 55), (18, 55)], 'iron', 2, amb=.1); d.flat([(x + 16 * np.cos(a), y + 16 * np.sin(a)) for a in np.arange(8) * np.pi / 4 + np.pi / 8], 'iron', 4, amb=.12); [d.bone((x + 13 * np.cos(a), y + 13 * np.sin(a)), (x + 13 * np.cos(a), y + 13 * np.sin(a)), 1.2, 1.2, 'iron', amb=.5) for a in np.arange(8) * np.pi / 4 + np.pi / 8]
    d.bone((x, y), (x, y), 9.5, 9.5, 'fire' if lit else 'cloak', amb=.55 if lit else 0, add=0 if lit else -.1); d.flat([(x - 6, y), (x, y - 5), (x + 6, y), (x, y + 5)], 'fire', 2, amb=.8 if lit else .2, add=0 if lit else -.2, shade=0); d.bone((x, y), (x, y), 1.8, 1.8, 'cloak', shade=0); return d.done()
def brokenfloor(w, h, r):
    d = D(w, h); d.flat([(0, 3), (20, 2), (52, 3), (80, 2), (79, 16), (76, 23), (62, 21), (48, 27), (30, 23), (14, 26), (4, 22)], 'stone', 5, amb=.14); return d
def crackle(c, r, w, h, cols, k=4):                      # cracks with light in them: here it will give way
    a = c; yy = None
    for i in range(k):
        x, y = w * (i + .5) / k + r.uniform(-4, 4), 3.
        while y < h - 5 and 1 < x < w - 2:
            for q in range(int(r.integers(2, 5))):
                if 0 <= int(y) < a.shape[0] and 0 <= int(x) < a.shape[1] and a[int(y), int(x), 3]: a[int(y), int(x), :3] = cols[0 if r.random() < .7 else 1]
                x += np.sign(r.uniform(-1, 1)) * (r.random() < .75); y += r.random() < .62
    return a
def liftstone(w, h): d = D(w, h); d.flat([(8, 3), (19, 2), (28, 10), (25, 21), (14, 26), (5, 20), (3, 10)], 'stone', 6, amb=.14); d.crease([(10, 6), (14, 13), (9, 20)], .7, -.3); d.crease([(14, 13), (22, 15)], .7, -.3); return d.done()
def rootcurtain(w, h, r):                                # hangs over the way, repeats downwards
    d = Dots(w, h * 3); y = np.linspace(0, h * 3, 61)
    for i in range(8):
        n = r.integers(1, 3); a, p, x0, th = r.uniform(3, 8), r.uniform(0, 6), 5 + i * 5.4, r.uniform(1.8, 3.8); x = np.clip(x0 + a * np.sin(y / h * 2 * np.pi * n + p) + 2 * np.sin(y / h * 2 * np.pi * 3 + p), 3, w - 4); d.tube(list(zip(x, y)), th, 'wood', amb=.06, add=-.05 * (i % 3), shade=.2); [d.crease([(x[j] + th * .3, y[j]), (x[j + 2] + th * .1, y[j + 2])], .5, -.2) for j in range(i % 3, 58, 5)]
    return d.done()[h:2 * h]
def emberseed(w, h):                                     # a seed with fire in it, held by dry roots
    d = D(w, h); [d.bone((x, 49), (24 + (x - 24) * q, y), 2, 1.3, 'wood') or d.bone((24 + (x - 24) * q, y), (24 + (x - 24) * .55, 9 + abs(x - 24) * .3), 1.3, .6, 'wood') for x, q, y in ((9, 1.5, 28), (15, 1.4, 24), (33, 1.4, 24), (39, 1.5, 28))]; d.bone((24, 26), (24, 36), 7.5, 9.5, 'wood', amb=.12); [d.crease(p, .9, .9) for p in ([(20, 20), (23, 28), (20, 36), (24, 43)], [(23, 28), (29, 32), (28, 40)], [(27, 20), (28, 27)])]
    c = d.done(); a = tint(c); m = (c >= KEYS.index('wood') * N + 5); yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]; q = m & (np.hypot(xx - 24, (yy - 32) * .7) < 9); a[q, :3] = C('ffb03c')[0]; [d.bone((x, 48), (x + 4, 49), 2.4, 1.6, 'wood') for x in (4, 38)]; return a
def sleeper(w, h):                                       # a great bird that lay down and was never woken
    d = D(w, h); d.flat([(0, 62), (20, 56), (60, 54), (96, 58), (104, 65), (0, 65)], 'ash', 3, amb=.02, add=-.2); d.bone((38, 50), (66, 46), 13, 17, 'ash', amb=.12); d.flat([(70, 34), (52, 31), (30, 38), (8, 55), (2, 62), (22, 58), (44, 60), (66, 58), (76, 48)], 'ash', 8, amb=.14); [d.crease([(66 - i * 9, 36 + i * 3), (56 - i * 11, 46 + i * 2.6), (34 - i * 9, 57 + i)], .8, -.28) for i in range(4)]; [d.crease([(60 - i * 8, 33 + i * 3.4), (48 - i * 9, 40 + i * 3.6)], .7, .16) for i in range(4)]
    n = [(76, 50), (88, 47), (95, 38), (93, 26), (84, 19), (74, 19), (66, 24)]; d.tube(n, [6.4 - i * .5 for i in range(7)], 'ash', amb=.14); d.bone((66, 24), (61, 26), 5, 4, 'ash', amb=.16); d.flat([(60, 24), (50, 30), (46, 35), (54, 33), (62, 30)], 'bone', 1.6, amb=.1, add=-.1); d.crease([(61, 25), (65, 26)], .6, -.6); [d.flat([(70 + i * 3, 16), (73 + i * 3, 8 + i * 2), (75 + i * 3, 16)], 'ash', 1, amb=.1) for i in range(3)]; return d.done()
def streetlamp(w, h):
    d = D(w, h); p = [(24, 62), (24, 46), (23, 30), (24, 17), (27, 8), (33, 4), (39, 6), (41, 11)]; d.tube(p, [1.8 - i * .1 for i in range(8)], 'iron', amb=.12); d.flat([(19, 62), (22, 57), (26, 57), (29, 62)], 'iron', 1.6, amb=.12); d.flat([(36, 13), (39, 10), (43, 10), (46, 13)], 'iron', 1.2, amb=.2); d.flat([(37, 13), (45, 13), (44, 22), (38, 22)], 'moss', 2, amb=.85, shade=0); d.crease([(41, 13), (41, 22)], .5, -.9); d.flat([(37, 22), (45, 22), (43, 24), (39, 24)], 'iron', 1, amb=.2); return d.done()
def oillamp(w, h): d = D(w, h); x = 15; d.flat([(x - 6, 65), (x - 3, 61), (x + 3, 61), (x + 6, 65)], 'rag', 1.6, amb=.16); d.bone((x, 34), (x, 62), 1.3, 1.3, 'rag', amb=.12); d.flat([(x - 5, 27), (x + 5, 27), (x + 2, 34), (x - 2, 34)], 'rag', 1.6, amb=.2); d.flat([(x - 3, 9), (x + 3, 9), (x + 6, 17), (x + 5, 27), (x - 5, 27), (x - 6, 17)], 'iron', 3, amb=.12); d.flat([(x - 4, 9), (x, 4), (x + 4, 9)], 'rag', 1.2, amb=.25); d.bone((x, 2), (x, 5), .7, .7, 'rag'); return d.done()
def oilflame(w, h): d = D(w, h); x = 15; d.flat([(x - 3.4, 24), (x - 2.6, 18), (x + .4, 11.4), (x + 2.8, 18), (x + 3.2, 23), (x, 27)], 'fire', 2.4, amb=.45, shade=0); d.flat([(x - 1.6, 24), (x, 17), (x + 1.7, 23), (x, 26)], 'fire', 1.2, amb=.95, shade=0); return d.done(rim=0)
def lily(w, h):
    d = D(w, h); p = [(48, 16), (46, 30), (52, 46), (57, 62), (54, 78), (51, 95)]; d.tube(p, 2.6, 'moss', amb=.06, add=-.1); d.flat([(1, 5), (16, 14), (36, 18), (62, 18), (84, 14), (98, 5), (80, 7), (20, 7)], 'moss', 4, amb=.08, add=-.1); d.flat([(1, 5), (18, 3), (50, 2), (82, 3), (98, 5), (80, 8), (50, 9), (20, 8)], 'moss', 1.6, amb=.42); [d.crease([(50, 6), (q, 12)], .5, -.2) for q in (12, 30, 70, 88)]; return d.done()
def reeds(w, h, n, r):
    d = D(w, h)
    for i in range(n): x = 6 + (w - 14) * i / max(1, n - 1) + r.uniform(-2, 2); l = r.uniform(.55, .93) * h; b = r.uniform(-7, 7); p = [(x + b * t * t, h - l * t) for t in np.linspace(0, 1, 6)]; d.tube(p, 1.05, 'moss', amb=.14); (d.bone(p[5], (p[4][0], p[4][1] - l * .02), 2.1, 2.2, 'wood', amb=.14) if r.random() < .7 else 0); d.flat([(x - 1, h), (x + b * .3 - 5, h - l * .5), (x + 1.4, h)], 'moss', 1, amb=.04)
    return d.done()
def bubbles(k):                                         # the bog comes to the boil where she is about to bite
    d = D(42.5, 22.5); d.flat([(1, 22), (6, 19), (36, 19), (41, 22)], 'moss', 2, amb=.2); [(d.bone((x, y), (x, y), R, R, 'moss', amb=.3, shade=.1), d.bone((x - R * .35, y - R * .35), (x - R * .35, y - R * .35), R * .35, R * .35, 'moss', amb=1., shade=0)) for x, y, R in (((8, 17, 3.4), (18, 12, 5.4), (29, 16, 4.2), (36, 18, 2.6)), ((6, 18, 2.4), (15, 16, 4), (26, 11, 5.8), (35, 15, 3.8)))[k]]; return d.done()
def hut(w, h):                                           # a house on legs that stands up
    d = D(w, h); [[d.bone(a, b, 3.6, 3, 'wood', amb=.06), d.bone(b, c, 3, 2, 'wood', amb=.06), d.flat([(c[0] - 6, 180), (c[0], 175), (c[0] + 7, 180)], 'wood', 1.6, amb=.1)] for a, b, c in (((30, 108), (21, 138), (30, 178)), ((52, 108), (58, 138), (50, 178)), ((100, 108), (94, 138), (102, 178)), ((122, 108), (133, 138), (121, 178)))]
    d.flat([(24, 104), (134, 102), (136, 110), (24, 112)], 'wood', 2.4, amb=.16); d.flat([(36, 74), (118, 72), (124, 103), (31, 105)], 'wood', 6, amb=.06); [d.crease([(q, 74), (q - 3 + (q > 80) * 6, 104)], .7, -.25) for q in (48, 62, 76, 90, 104)]
    [[d.flat([(x - 6, 84), (x - 5, 79), (x, 76), (x + 5, 79), (x + 6, 84), (x + 6, 92), (x - 6, 92)], 'fire', 2, amb=.7, shade=0), d.crease([(x, 76), (x, 92)], .9, -1), d.crease([(x - 6, 85), (x + 6, 85)], .9, -1)] for x in (56, 98)]
    d.flat([(18, 76), (46, 56), (62, 26), (76, 8), (92, 4), (108, 9), (97, 16), (98, 32), (114, 54), (140, 68), (104, 74), (52, 77)], 'cloak', 13, amb=.12); [d.crease([(66 - k * 8, 28 + k * 11), (96 + k * 6, 30 + k * 10)], .8, -.2) for k in range(4)]; [d.crease([(66 - k * 8, 26 + k * 11), (96 + k * 6, 28 + k * 10)], .7, .12) for k in range(4)]; d.bone((124, 78), (124, 92), .7, .7, 'rag'); d.flat([(121, 92), (127, 92), (128, 98), (120, 98)], 'iron', 1.4, amb=.2); return d.done()
def furnace(w, h):                                       # the mouth of the great stove; it is behind everything
    d = D(w, h); x = 127; d.flat([(90, 245), (90, 150), (96, 134), (112, 124), (127, 121), (142, 124), (158, 134), (164, 150), (164, 245)], 'iron', 4, amb=.12); d.flat([(95, 241), (95, 152), (101, 138), (114, 129), (127, 127), (140, 129), (153, 138), (159, 152), (159, 241)], 'fire', 1, amb=0, add=.02, shade=0)
    for k, (hh, am) in enumerate(((74, .30), (54, .5), (36, .72), (20, .95))):
        p = [(96, 241)]; r = np.random.default_rng(3 + k)
        for i in range(8): q = 96 + 62 * (i + .5) / 8; p += [(q - 3, 241 - hh * .55), (q, 241 - hh * r.uniform(.8, 1.15)), (q + 3, 241 - hh * .5)]
        d.flat(p + [(158, 241)], 'fire', 1.2, amb=am, shade=0)
    [d.flat([(q - 1.6, 126 + abs(q - 127) * .18), (q + 1.6, 126 + abs(q - 127) * .18), (q + 1.6, 243), (q - 1.6, 243)], 'cloak', 1, amb=0, shade=0) for q in (106, 120, 134, 148)]; [d.flat([(q - 7, 70), (q, 66), (q + 7, 70), (q, 73)], 'fire', 2, amb=.7, shade=0) for q in (106, 148)]; return d.done()
def stove(w, h):                                         # the body round the fire: an iron head that looks down on the hall
    d = D(w, h); x = 127; d.flat([(28, 268), (34, 120), (48, 70), (74, 38), (104, 24), (150, 24), (180, 38), (206, 70), (220, 120), (226, 268)], 'iron', 26, amb=.02, add=-.12); [d.flat([(q - 13, 30), (q - 11, 0), (q + 11, 0), (q + 13, 30)], 'iron', 6, amb=.02, add=-.1) for q in (88, 166)]; [d.crease([(q, 34 + abs(q - x) * .5), (q, 268)], .8, -.12) for q in (62, 192)]; [d.crease([(30, y), (x, y + 9), (224, y)], 1., -.16) for y in (96, 176)]
    [d.bone((q, y + 5 - abs(q - x) * .09), (q, y + 5 - abs(q - x) * .09), 1.6, 1.6, 'iron', amb=.2) for y in (90, 184) for q in range(44, 216, 14)]; d.flat([(78, 58), (120, 68), (118, 74), (80, 78)], 'cloak', 2, amb=0, add=-.1); d.flat([(176, 58), (134, 68), (136, 74), (174, 78)], 'cloak', 2, amb=0, add=-.1); d.flat([(66, 52), (122, 62), (122, 68), (70, 60)], 'iron', 2.4, amb=.12); d.flat([(188, 52), (132, 62), (132, 68), (184, 60)], 'iron', 2.4, amb=.12); return d.done()
def grave(w, h):                                         # a stone bird in armour, both hands on a sword: whoever kneels here gets a weapon
    d = D(w, h); [[d.flat([(x + a, 122), (x + a * .2, y), (x + a * .2 + 2.4, y), (x + a + 3, 122)], 'iron', 1, amb=.06), d.flat([(x + a * .3 - 4, y + 7), (x + a * .3 + 6, y + 8), (x + a * .3 + 6, y + 10), (x + a * .3 - 4, y + 9)], 'iron', 1, amb=.1)] for x, a, y in ((10, -4, 94), (17, 3, 102), (93, -2, 96), (100, 5, 104))]
    d.flat([(0, 130), (4, 123), (18, 118), (90, 118), (104, 123), (108, 130)], 'stone', 4, amb=.14); d.flat([(18, 118), (24, 110), (84, 110), (90, 118)], 'stone', 3, amb=.2); d.flat([(54, 42), (34, 50), (25, 78), (20, 112), (36, 110), (54, 113), (72, 110), (88, 112), (83, 78), (74, 50)], 'stone', 10, amb=.06, add=-.06); [d.crease([(54 + s * 14, 60), (54 + s * 22, 84), (54 + s * 24, 110)], .9, -.24) for s in (-1, 1)]; [d.crease([(54 + s * 8, 78), (54 + s * 12, 110)], .8, -.2) for s in (-1, 1)]
    [d.bone((54 + s * 23, 53), (54 + s * 17, 56), 9, 8, 'stone', amb=.16) for s in (-1, 1)]; [d.crease([(54 + s * 31, 55), (54 + s * 16, 60)], .8, -.25) for s in (-1, 1)]; [d.bone((54 + s * 23, 60), (54 + s * 18, 74), 5.4, 4.6, 'stone', amb=.12) or d.bone((54 + s * 18, 74), (54 + s * 4, 70), 4.6, 3.8, 'stone', amb=.14) for s in (-1, 1)]
    d.flat([(51, 74), (57, 74), (56, 114), (54, 119), (52, 114)], 'iron', 1.8, amb=.2); d.flat([(43, 72), (65, 72), (65, 75.4), (43, 75.4)], 'iron', 1.4, amb=.24); d.bone((54, 60), (54, 72), 1.9, 1.9, 'rag', amb=.2); d.bone((54, 58), (54, 58), 2.8, 2.8, 'iron', amb=.3); d.bone((50, 67), (58, 68), 4.4, 4.2, 'stone', amb=.2)
    d.bone((54, 34), (54, 30), 14.5, 14, 'stone', amb=.12); d.flat([(42, 31), (66, 31), (62, 38), (57, 42), (54, 56), (51, 42), (46, 38)], 'stone', 3.4, amb=.2); d.flat([(43, 28), (52, 32), (52, 35), (44, 32)], 'cloak', 1, amb=0); d.flat([(65, 28), (56, 32), (56, 35), (64, 32)], 'cloak', 1, amb=0); [d.flat([(54 + a, 18), (54 + a * 1.6 + b, 4 + abs(a) * .7), (54 + a + 5, 17)], 'stone', 1.6, amb=.16) for a, b in ((-8, -2), (-2, 1), (4, 6))]; d.crease([(62, 44), (58, 58), (64, 66)], .7, -.35); d.crease([(36, 84), (32, 96), (36, 106)], .7, -.35); return d.done()
def seal(w, h): d = D(w, h); d.bone((17, 17), (17, 17), 7.4, 7.4, 'iron', amb=.1); d.bone((17, 17), (17, 17), 5.6, 5.6, 'fire', amb=.2, shade=0); d.flat([(14, 20), (15, 15), (17.4, 11.5), (19.6, 16), (19.6, 20), (17, 22)], 'fire', 1.6, amb=.95, shade=0); return d.done()
def sealgate(w, h):                                      # the last door: five empty places round a shut eye
    d = D(w, h); A = lambda k, y0: [(65 - 63 * k, 165), (65 - 63 * k, 66)] + [(65 - 63 * k * np.cos(t), 66 - (64 - y0) * np.sin(t)) for t in np.linspace(.15, np.pi - .15, 13)] + [(65 + 63 * k, 66), (65 + 63 * k, 165)]
    d.flat(A(1, 0), 'stone', 5, amb=.16); d.flat(A(.87, 8), 'stone', 5, amb=.05, add=-.08); [d.crease([(q, 12 + abs(q - 65) * .5), (q, 165)], .8, -.2) for q in (24, 44, 86, 106)]; d.crease([(65, 8), (65, 165)], 1.6, -.8); [d.crease([(9, y), (121, y)], .8, -.16) for y in (52, 118, 142)]
    [d.flat([(65 + 24 * np.cos(t - .12), 80 + 24 * np.sin(t - .12)), (65 + 32 * np.cos(t), 80 + 32 * np.sin(t)), (65 + 24 * np.cos(t + .12), 80 + 24 * np.sin(t + .12))], 'stone', 1.2, amb=.3) for t in np.arange(16) * np.pi / 8]; d.bone((65, 80), (65, 80), 23, 23, 'stone', amb=.12); d.flat([(44, 79), (54, 72), (65, 70), (76, 72), (86, 79), (76, 86), (65, 88), (54, 86)], 'stone', 5, amb=.26); d.crease([(44, 80), (55, 84), (65, 85.4), (75, 84), (86, 80)], 1.2, -.8); [d.crease([(q, 85), (65 + (q - 65) * 1.2, 92)], .8, -.6) for q in (52, 58, 65, 72, 78)]
    for t in np.arange(5) * 2 * np.pi / 5 - np.pi / 2: x, y = 65 + 38.5 * np.cos(t), 80 + 41 * np.sin(t); d.bone((x, y), (x, y), 11, 11, 'stone', amb=.2); d.bone((x, y), (x, y), 8.2, 8.2, 'cloak', amb=0, add=-.1, shade=0)
    d.crease([(24, 118), (30, 130), (22, 144), (26, 156)], .8, -.35); d.crease([(106, 124), (100, 138), (107, 150)], .8, -.35); return d.done()
def owl(w, h, move, k):                                  # the smith: a big owl in an apron, who never stops for long
    d = D(w, h); b = (0, .6, 1.2, .6)[k] if move == 'idle' else (0, -1, 2, 1)[k]; x, y = 42, 58 + b; H = [(-1.2, 1), (-1.9, 1), (.35, 1), (-.4, 1)][k] if move == 'work' else (-.12, 1)
    d.flat([(68, 108), (74, 94), (92, 94), (98, 108)], 'iron', 3, amb=.06); d.flat([(58, 80), (68, 84), (102, 83), (101, 89), (88, 95), (76, 95), (70, 88)], 'iron', 3, amb=.16); [d.flat([(x + q - 5, 109), (x + q - 3, 103), (x + q + 3, 103), (x + q + 6, 109)], 'rag', 1.6, amb=.2) for q in (-10, 10)]
    d.flat([(x - 14, y - 8), (x - 27, y + 14), (x - 26, y + 40), (x - 12, y + 50), (x + 12, y + 50), (x + 26, y + 40), (x + 27, y + 14), (x + 14, y - 8)], 'flesh', 11, amb=.08); d.bone((x - 21, y + 4), (x - 28, y + 22), 8, 6.5, 'flesh', amb=.06, add=-.08); d.bone((x - 28, y + 22), (x - 18, y + 32), 6.5, 4.5, 'flesh', amb=.06, add=-.06)
    d.flat([(x - 13, y + 12), (x + 13, y + 12), (x + 18, y + 40), (x + 10, y + 47), (x - 10, y + 47), (x - 18, y + 40)], 'rag', 4, amb=.12); d.flat([(x - 7, y + 26), (x + 7, y + 26), (x + 6, y + 34), (x - 6, y + 34)], 'rag', 1.6, amb=.02, add=-.12); d.crease([(x - 13, y + 13), (x - 8, y + 2)], 1, .15); d.crease([(x + 13, y + 13), (x + 8, y + 2)], 1, .15); [d.crease([(x + q, y + 4), (x + q + 1, y + 10)], .7, -.3) for q in range(-12, 14, 5)]
    y2 = y - 24 + b * .4; [d.flat([(x + s * 10, y2 - 14), (x + s * 21, y2 - 26), (x + s * 20, y2 - 8)], 'flesh', 3, amb=.14) for s in (-1, 1)]; d.bone((x, y2), (x, y2 + 4), 21, 19, 'flesh', amb=.12); [d.bone((x + s * 9, y2 + 1), (x + s * 9, y2 + 1), 9.4, 9.4, 'rag', amb=.16) for s in (-1, 1)]; shut = move == 'idle' and k == 3
    for s in (-1, 1):
        if shut: d.crease([(x + s * 9 - 5, y2 + 2), (x + s * 9, y2 + 4), (x + s * 9 + 5, y2 + 2)], 1.2, -.7)
        else: d.bone((x + s * 9, y2 + 1), (x + s * 9, y2 + 1), 5.6, 5.6, 'fire', amb=.6, shade=0); d.bone((x + s * 9 + 1.2, y2 + 2), (x + s * 9 + 1.2, y2 + 2), 2.7, 2.7, 'cloak', amb=0, shade=0)
    d.flat([(x - 18, y2 - 9), (x - 2, y2 - 3), (x - 3, y2 - 7), (x - 14, y2 - 13)], 'flesh', 1.8, amb=.2); d.flat([(x + 18, y2 - 9), (x + 2, y2 - 3), (x + 3, y2 - 7), (x + 14, y2 - 13)], 'flesh', 1.8, amb=.2); d.flat([(x - 3.6, y2 + 4), (x + 3.6, y2 + 4), (x, y2 + 14)], 'bone', 2, amb=.2)
    s0 = v2(x + 20, y + 4); e = step(s0, .55 + H[0] * .35, 15); f = step(e, .2 + H[0], 13); d.bone(s0, e, 7, 5.5, 'flesh', amb=.12); d.bone(e, f, 5.4, 4, 'flesh', amb=.14); q = H[0] - 1.35 if move == 'work' else -1.45; hd = step(f, q, 14); d.bone(step(f, q, -5), hd, 1.4, 1.4, 'wood', amb=.2); n = v2(-np.sin(q), np.cos(q)); d.flat([hd - n * 7 + step((0, 0), q, -3.6), hd + n * 7 + step((0, 0), q, -3.6), hd + n * 7 + step((0, 0), q, 3.6), hd - n * 7 + step((0, 0), q, 3.6)], 'iron', 2, amb=.2); d.bone(f, f, 4, 4, 'flesh', amb=.2)
    c = d.done(); a = tint(c, flesh=C('100c12 211820 3a2a2e 5a4340 7f6352 a88a6c'))
    if move == 'work' and k == 2: r = np.random.default_rng(4); [a.__setitem__((int(82 - r.uniform(2, 20)), int(84 + r.uniform(-16, 16))), (*C('ffd06a fff3c0')[i % 2], 255)) for i in range(16)]
    return a
def halo(w, h): a = np.zeros((105, 75, 4), 'u1'); yy, xx = np.mgrid[0:105, 0:75]; f = np.clip(1 - np.hypot((xx - 37) / 37, (yy - 52) / 52), 0, 1); f = np.floor(f * 7) / 7; a[..., :3] = (236, 232, 214); a[..., 3] = np.round(f * 120); return a
def pane(w, h): d = D(w, h); d.flat([(14, 24), (14, 16), (16, 13), (19, 12), (22, 13), (24, 16), (24, 24)], 'fire', 1.4, amb=.8, shade=0); d.crease([(19, 12), (19, 24)], .9, -1); d.crease([(14, 18), (24, 18)], .9, -1); return d.done()
def post(w, h): d = Dots(10, 64); d.flat([(2, -3), (8, -3), (8, 67), (2, 67)], 'wood', 2.4, amb=.1); d.crease([(6, 0), (5, 64)], .6, -.2); d.flat([(1, 40), (9, 40), (9, 43), (1, 43)], 'moss', 1, amb=.2); return d.done()
# what is thrown
def quill(w, h, key='bone'): d = D(w, h); y = h / 2; d.flat([(0, y), (w * .3, y - 2.4), (w * .8, y - 1.6), (w, y), (w * .8, y + 1.6), (w * .3, y + 2.4)], key, 1.6, amb=0); d.crease([(2, y), (w - 2, y)], .5, .4); return d.done()
def wisp(w, h, k): d = D(w, h); x, y = w / 2, h / 2; t = k * 2.; d.bone((x, y), (x, y), 9, 9, 'moss', amb=.35, shade=0); d.bone((x, y), (x, y), 5.6, 5.6, 'moss', amb=.95, shade=0); [d.flat([(x + 8 * np.cos(a + t) - 2, y + 8 * np.sin(a + t)), (x + 15 * np.cos(a + t + .5), y + 15 * np.sin(a + t + .5)), (x + 8 * np.cos(a + t + .5), y + 8 * np.sin(a + t + .5))], 'moss', 1, amb=.45, shade=0) for a in np.arange(5) * 1.257]; return d.done(rim=0)
def shock(w, h, key, r):
    d = D(w, h); b = h - 1
    for i, (x, l) in enumerate(((.12, .4), (.28, .72), (.46, .98), (.62, .7), (.78, .45), (.92, .25))): x *= w; l *= h; d.flat([(x - 5, b), (x - 3, b - l * .55), (x + 2, b - l), (x + 4, b - l * .4), (x + 6, b)], key, 2, amb=.3 + .1 * (i % 2), shade=.1)
    return d.done()
def coal(w, h): d = D(w, h); d.bone((11, 12), (12, 12), 8, 7.5, 'cloak', amb=.12); [d.crease(p, .9, 1.) for p in ([(5, 9), (10, 12), (9, 18)], [(10, 12), (17, 9)], [(12, 13), (17, 16)])]; c = d.done(); a = tint(c); a[c >= KEYS.index('cloak') * N + 5] = 0; m = (c == KEYS.index('cloak') * N + 5); a[m] = (*C('ffb03c')[0], 255); return a
def rubble(w, h): d = D(w, h); [d.bone((x * w, h - k), (x * w + 4, h - k), k, k * .85, 'stone', amb=.14) for x, k in ((.1, 4), (.26, 6.5), (.44, 9), (.62, 7), (.78, 5), (.92, 3))]; return d.done()
def inkcolumn(w, h, r): d = D(w, h); d.flat([(2, h), (7, h * .7), (6, h * .4), (11, h * .12), (16, 0), (21, h * .14), (26, h * .42), (25, h * .7), (30, h)], 'cloak', 6, amb=.12); [d.crease([(12 + i * 4, h * .2), (10 + i * 5, h * .6), (11 + i * 4, h)], .7, .25) for i in range(3)]; [d.bone((x, y), (x, y), k, k, 'cloak', amb=.3) for x, y, k in ((4, h * .4, 2), (29, h * .3, 1.6), (27, h * .12, 1.2))]; return d.done()
def book(w, h): d = D(w, h); y = h * .62; d.flat([(0, y - 5), (w / 2, y), (w, y - 5), (w - 1, y + 2), (w / 2, y + 6), (1, y + 2)], 'blood', 2, amb=.14); d.flat([(1, y - 8), (w * .25, y - 9), (w / 2, y - 2), (w / 2, y + 2), (w * .25, y - 3), (1, y - 3)], 'bone', 1.6, amb=.3); d.flat([(w - 1, y - 8), (w * .75, y - 9), (w / 2, y - 2), (w / 2, y + 2), (w * .75, y - 3), (w - 1, y - 3)], 'bone', 1.6, amb=.16); [d.crease([(3, y - 6 + i * 2), (w * .4, y - 4 + i * 2)], .4, -.3) for i in range(2)]; return d.done()
def glass(w, h): d = D(w, h); x = w / 2; [d.flat([(x + a - b, h), (x + a - b * .8, h * (1 - l * .7)), (x + a * 1.2, h * (1 - l)), (x + a + b * .8, h * (1 - l * .75)), (x + a + b, h)], 'iron', 2, amb=.2, lean=(-.2, 0)) for a, b, l in ((-9, 4, .6), (9, 4.4, .7), (-3, 4, .85), (3, 5, .99))]; d.crease([(x + 3, 6), (x + 3, h)], .6, .3); return d.done()
def piece(w, h, k=0): d = D(w, h); d.flat([(1, h * .5), (w * .4, 1), (w - 1, h * .35), (w * .7, h - 1)], 'iron', 1.4, amb=.35, lean=(-.2, 0)); return d.done()
def spear(w, h): d = D(w, h); x = w / 2; d.bone((x, 12), (x, h), 1.7, 2.2, 'moss', amb=.08); d.flat([(x, 0), (x + 4, 11), (x + 1.6, 19), (x - 1.6, 19), (x - 4, 11)], 'bone', 2, amb=.24); [d.flat([(x, y), (x + s * 7, y - 7), (x, y - 4)], 'moss', 1, amb=.2) for y, s in ((32, 1), (44, -1), (58, 1))]; return d.done()

def sheets():
    E, S_, R, M, W_, P, A, K, O = (themes.of(n) for n in ('Emberfall', 'Start', 'Right', 'Mire', 'CinderWorks', 'Spires', 'DimArchive', 'MirrorLake', 'Ascent')); r = lambda k: np.random.default_rng(k); g = lambda s, n: old(s, n)[:2]; o = {}
    o['Life'] = {f'{l}_jar_{"b" if t else "a"}': jar(t, l, r(1)) for l in ('ash', 'moss', 'sky') for t in (0, 1)}
    o['GroundDepth'] = dict({f'lumenrock_{k}': shards(k, r(2)) for k in range(4)}, hooklantern=hooklantern(*g('GroundDepth', 'hooklantern')), sporecap=sporecap(*g('GroundDepth', 'sporecap')), plinth=plinth(*g('GroundDepth', 'plinth')))
    e = 'EmberfallScenery'; o[e] = dict(spikes=tint(thorns(16, 64, 23, 'bone', r(3), 9, 21, .35)), roots=tint(rootcurtain(48, 96, r(5)), wood=rk(E)), ember=emberseed(*g(e, 'ember')), sleeper=tint(sleeper(*g(e, 'sleeper'))))
    e = 'SpiresScenery'; o[e] = dict(spikes=tint(thorns(12, 64, 23, 'iron', r(4), 8, 21, .16, 3.2, .2), iron=C('223042 42586f 7690a6 a9bdc8 dde8ea ffffff')), gate=tint(gate(30, 100, P, r(1)), iron=C('131b28 223042 3a4e62 5f788c 93a9b6 d0dcdf'), stone=C('2e2418 54422a 836a40 b2935a d9bd7c f4e2ac')), stone=tint(liftstone(*g(e, 'stone')), stone=rk(P)), rubble=tint(rubble(*g(e, 'rubble')), stone=rk(P)), feather=tint(quill(*g(e, 'feather')), bone=C('223042 42586f 7690a6 a9bdc8 dde8ea ffffff')), shock=tint(shock(*g(e, 'shock'), 'iron', r(2)), iron=C('5f788c 93a9b6 b9cad3 d0dcdf eef4f4 ffffff')))
    e = 'DimArchiveScenery'; gold = C('2e2018 54381f 86602c b98d44 e2bd6c fae6a8'); ink = C('07060c 120f1c 231d36 3a3056 5c4d80 8f80b4'); o[e] = dict(spikes=tint(thorns(15, 64, 15, 'cloak', r(6), 7, 14, .2, 2.4, .2), cloak=ink), gate=tint(gate(30, 96, A, r(1)), iron=rk(A), stone=gold), lamp=tint(oillamp(30, 65), rag=gold, iron=C('0d0c18 1b1a30 31305a 4c4c84 7476ac aab0d6')), flame=tint(oilflame(30, 65)), ink=tint(inkcolumn(*g(e, 'ink'), r(1)), cloak=ink), book=tint(book(*g(e, 'book'))), quill=tint(quill(*g(e, 'quill')), bone=C('231d36 3a3056 5c4d80 8f80b4 c0b4dc f0ecff')))
    e = 'MirrorLakeScenery'; gl = C('16223a 2c4468 4d709a 86aac8 c6e2ee ffffff'); o[e] = dict(spikes=tint(thorns(14, 64, 15, 'iron', r(7), 6, 14, .22, 2.6, .24), iron=gl), gate=tint(gate(30, 96, K, r(1), bands=(.6,)), iron=gl, stone=rk(K)), glass=tint(glass(*g(e, 'glass')), iron=gl), piece=tint(piece(*g(e, 'piece')), iron=gl), splinter=tint(quill(*g(e, 'splinter')), bone=gl))
    e = 'MireScenery'; mo = C('10130f 1f2519 3b4430 5a6338 86893f b8b55a'); wo = C('0e0d10 1c1a1b 302b28 4c4438 6e6348 97895c'); mk = lambda c, **m: tint(c, **{**dict(moss=mo, wood=wo, cloak=C('0a0c10 141a1e 232c2e 38443c 55644a 8a925e'), iron=C('0a0c0e 171b1e 2a3132 434c48 677064 9ba084'), fire=green6), **m})
    cr = brokenfloor(80, 28, r(1)); [cr.crease([(12 + 16 * i, 3), (16 + 14 * i, 24)], .8, -.2) for i in range(5)]
    o[e] = dict(bog=pool(128, 32, C('0a0c0e 121a18 1e2a20 2f3d26 48552a 6a7432'), r(1), C('d3cd78 9ea04c')), cracked=crackle(tint(cr.done(), stone=rk(M)), r(2), 80, 28, C('f8ffd0 d6ee7a')), gate=mk(vines(37.5, 105, r(5))), door=mk(woodendoor(27.5, 97.5), moss=green6), hut=mk(hut(155, 180)), lamp=mk(streetlamp(57.5, 62.5), moss=green6), lilypad=mk(lily(100, 95), moss=C('1a2416 2e4020 4c6428 78903a aebc54 e2e68c')), pane=mk(pane(37.5, 37.5)), post=mk(post(10, 64)),
                bubbles_0=mk(bubbles(0)), bubbles_1=mk(bubbles(1)), reeds_a=mk(reeds(47.5, 60, 7, r(1))), reeds_b=mk(reeds(70, 82.5, 10, r(2))), reeds_c=mk(reeds(32.5, 37.5, 5, r(3))), quill=mk(quill(*g(e, 'quill'))), spear=mk(spear(*g(e, 'spear'))), wisp_0=mk(wisp(37.5, 37.5, 0), moss=green6), wisp_1=mk(wisp(37.5, 37.5, .3), moss=green6))
    e = 'WorksScenery'; ir = C('0c090d 1c1519 34242a 543a38 7d5648 b07e5c'); wk = lambda c, **m: tint(c, **{**dict(iron=ir, stone=C('2a1614 54301f 86502c b97a44 e2a86c fad6a8')), **m})
    o[e] = dict({f'belt_{k}': belt(k) for k in range(4)}, hot_off=hot(0), hot_on=hot(1), plate=wk(plate(82.5, 14)), slag=pool(128, 32, C('3a0c10 6b1612 a42a14 d9521a f58a2a ffb03c'), r(3), C('fff3c0 ffd06a')), gate=wk(gate(30, 84, W_, r(1), top='flat')), igniter_cold=wk(igniter(47.5, 55, 0)), igniter_lit=wk(igniter(47.5, 55, 1)), fire=wk(furnace(255, 270)), furnace=wk(stove(255, 270), iron=C('140d12 21151a 33202 4 4a2e30 643f3a 865546'.replace('33202 4', '332024'))), ember=coal(*g(e, 'ember')), shock=wk(shock(*g(e, 'shock'), 'fire', r(1))))
    st = C('101118 1e212b 343945 545b67 818a92 bcc4c4'); o['World'] = dict({f'smith_{m}_{k}': owl(120, 110, m, k) for m in ('idle', 'work') for k in range(4)}, halo=halo(75, 105), seal=tint(seal(35, 35)), grave=tint(grave(109, 130), stone=st), seal_gate=tint(sealgate(130, 165), stone=st))
    return o
def save(only=()):
    os.makedirs('Tools/art/pixel/sheets', exist_ok=True)
    for s, pics in sheets().items():
        if only and s not in only: continue
        out = {}
        for n, a in pics.items():
            w, h, fx, fy = old(s, n); fy = min(fy, a.shape[0]) if n != 'roots' else 0; out[n] = (a if a[..., 3].any() else np.full((1, 1, 4), 1, 'u1'), fx, fy)
        full(out, f'{OUTT}/{s}.png', f'Tools/art/pixel/sheets/{s}.json')
def full(pics, png, js, BW=512):                         # like pack, but nothing is cut off: pieces that repeat need their exact size
    x = y = rh = 0; put = []
    for n, (a, fx, fy) in sorted(pics.items(), key=lambda q: -q[1][0].shape[0]):
        h, w = a.shape[:2]
        if x + w > BW: x, y, rh = 0, y + rh + 2, 0
        put.append((n, a, x, y, fx, fy)); x += w + 2; rh = max(rh, h)
    im = Image.new('RGBA', (BW, y + rh)); [im.paste(Image.fromarray(a), (x, y)) for n, a, x, y, fx, fy in put]; im.save(png, optimize=True)
    json.dump(dict(w=im.width, h=im.height, items=[dict(name=n, x=x, y=y, w=a.shape[1], h=a.shape[0], px=fx / a.shape[1], py=1 - fy / a.shape[0]) for n, a, x, y, fx, fy in put]), open(js, 'w')); print(os.path.basename(png), im.size, len(put), flush=True)
if __name__ == '__main__': save(sys.argv[1:])
