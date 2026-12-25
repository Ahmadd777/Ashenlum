# What he stands on besides the ground: one picture for every width, out of the same stone as the region, so nothing is ever stretched.
#   py -3 ledges.py [Region ...]  -> Assets/Sprites/Pixel/Things/Ledges<Region>.png and Tools/art/pixel/Ledges<Region>.json.   The foot point is the middle of the top edge.
import sys, os, json
from world import *
import themes
OUTT = 'Assets/Sprites/Pixel/Things'; L, UP, LOW = 10, 20, 62
def teeth(s, a, b, y, cols, lo, hi, r, gap=9, k=.34):    # broken points that hang: ice, slate, glass
    x = a + 3
    while x < b - 6:
        w = int(r.integers(5, gap + 1)); h = int(r.integers(lo, hi)) * (.55 + .45 * np.sin(np.pi * (x - a) / (b - a))); n = r.uniform(-.25, .25)
        for j in range(int(h)):
            f = w * (1 - j / h) ** .8 / 2; m = x + w / 2 + n * j
            for i in range(int(np.ceil(m - f)), int(m + f) + 1): q = (i - m) / max(f, .6); lay(s, i, y[min(max(i, 0), s.w - 1)] + j, cols[3 if q < -.35 else 2 if q < .25 else 1 if j < h * .6 else 0])
        x += w + int(r.integers(1, 5))
def slab(T, w, r, thick, taper=0., stone=None, rag=3., lipk=1., cut=None):       # the stone itself: a mask with a flat top, a broken belly, lit like the ground
    W, H = w * U + 2 * L, UP + LOW; m = np.zeros((H, W), bool); xs = np.arange(w * U); n = noise(1, w * U, 11, r)[0]; e = np.minimum(xs, w * U - 1 - xs)
    t = np.round((thick + (n - .5) * 2 * rag) / 2) * 2 if rag else np.full(w * U, thick, 'f8')
    if taper: t = np.minimum(t, 5 + e * taper)
    for x, k in zip(xs, t): m[UP:UP + max(3, int(k)), L + x] = True
    if cut is not None: m &= ~cut(m, r)
    up, dn, lf, rt = run_from(m, 0), run_from(m, 0, True), run_from(m, 1), run_from(m, 1, True); e, sh = (stone or T['stone'])(m, up, dn, r); n2 = noise(H, W, 9, r)
    t = .46 + .16 * e + T.get('blocks', .05) * 1.6 * sh - .020 * np.clip(up, 0, 30) + .10 * (n2 - .5); t += .16 * ((lf >= 0) & (lf < 1) & (up > 1)); t -= .20 * ((rt >= 0) & (rt < 2)); t -= .20 * ((dn >= 0) & (dn < 2))
    s = Sheet(W, H); s.c = np.zeros((H, W, 3)); s.al = np.zeros((H, W)); s.fill(m, T['rock'], t, .5); lip = (2 + np.round(2.2 * lipk * noise(1, W, 6, r)[0]))[None]; s.fill(m & (up < lip), T['lip'], 1.02 - up / 4.6 + .2 * (n2 - .5), .3); s.al = np.where(m, 1., 0.)
    for x in (L - 1, L + w * U): s.c[UP] = np.where(np.arange(W)[:, None] == x, T['lip'][-2], s.c[UP]); s.al[UP, x] = 1        # the edge stands out by one dot: here it ends
    low = np.where(m.any(0), UP + m.sum(0), UP); return s, m, low
def tufts(s, w, r, T, cols, ch=.4, lo=2, hi=7):
    f = grass(cols, lo, hi, 4)
    for x in range(L + 5, L + w * U - 5, 11):
        if r.random() < ch: f(s, x, UP, r, T)
def strands(s, w, low, r, T, cols, ch=.5, lo=5, hi=20, n=2, leaf=0):
    f = hang(cols, lo, hi, n, leaf)
    for x in range(L + 17, L + w * U - 15, 11):
        if r.random() < ch: f(s, x, int(low[x]) - 1, r, T)
def beam(s, a, b, c, w=2):                               # a strut: light above, dark below
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])))
    for i in range(n + 1):
        x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
        for j in range(w + 1): lay(s, round(x), round(y) + j, c[2 if j == 0 else 1 if j < w else 0])

def emberfall(T, w, r): s, m, low = slab(T, w, r, 13, .8); strands(s, w, low, r, T, T['rock'][1:5], .75, 6, 22, 3); tufts(s, w, r, T, C('6b7264 878b75 a5a489'), .4); return s
def start(T, w, r):                                      # boards of the nest town on two struts
    s, m, low = slab(T, w, r, 7, 0, laid(20, 24), 0); a, b = L + 4, L + w * U - 5; k = min(16, w * 5)
    for x, d in ((a, 1), (b, -1)): beam(s, (x + d * 2, UP + 7 + k), (x + d * k, UP + 7), T['rock'][2:5]); beam(s, (x, UP + 7), (x, UP + 9 + k), T['rock'][2:5]); [lay(s, x + d * j, UP + 6 + i, T['rock'][4 - (i > 0)]) for i in range(k + 4) for j in (0, 1, 2)]
    if w >= 4: thing(lambda q: nestlet(q), C('0d0b14 1e1b2b 2b273a 3b364b 5b5260 b7a8a3'), 3, 0, up=True)(s, L + w * U // 2 + int(r.integers(-8, 9)), UP + 7, r, T)
    tufts(s, w, r, T, C('4a4560 665d78 8b7f8c'), .3, 2, 5); return s
def nestlet(r): d = Dots(22, 36); d.bone((11, 0), (11, 10), .7, .7, 'rag'); d.bone((11, 18), (11, 24), 6.5, 5.5, 'wood', amb=.12); d.flat([(2, 17), (11, 8), (20, 17), (17, 19), (5, 19)], 'wood', 2, amb=.25); [d.dot(10 + i, 20 + j, KEYS[0], 0) for i in (0, 1) for j in (0, 1)]; return d.done()
def right(T, w, r):
    lf = C('17352a 2a5538 487a44 7aa152 b0c46a'); s, m, low = slab(T, w, r, 14, .9, None, 3.5, 1.5); strands(s, w, low, r, T, lf[1:4], .8, 6, 26, 2, 2); tufts(s, w, r, T, lf[2:], .9, 3, 9); return s
def mire(T, w, r):                                       # a clod of the bog held together by its roots
    s, m, low = slab(T, w, r, 15, 1.1, None, 4, 1.4); strands(s, w, low, r, T, T['rock'][1:5], .8, 8, 28, 3); tufts(s, w, r, T, C('4c5a34 6f7a3a 9ea04c'), .8, 3, 11); return s
def plank(T, w, r):
    s, m, low = slab(T, w, r, 6, 0, laid(30, 17), 0); rk = T['rock']
    for x in range(L + 6, L + w * U - 4, max(14, w * U - 13)): [lay(s, x + i, UP + 6 + j, rk[4 - i - (j > 5)]) for i in range(3) for j in range(int(r.integers(7, 12)))]
    [lay(s, x, UP + y, rk[0]) for x in range(L + 17, L + w * U - 3, 17) for y in range(1, 6)]; strands(s, w, low, r, T, C('29312c 4c5a34 6f7a3a'), .45, 4, 14, 2); return s
def roof(T, w, r):                                       # shingles of a sunken house
    s, m, low = slab(T, w, r, 25, 0, None, 0); H, W = m.shape; yy, xx = np.mgrid[0:H, 0:W]; y = yy - UP - 5; row = y // 7; x = xx - L + (row % 2) * 4; col = x // 8; fy, fx = y % 7, x % 8
    edge = np.where((fx == 0) | (fx == 7), 5, 6); t = .52 + .09 * r.normal(0, 1, 997)[(row * 53 + col) % 997] - .05 * fy + .16 * (fy == 0); t = np.where((fx == 0) | (fy > edge - 1), .08, t); q = m & (y >= 0) & ~((y >= 14) & (fy > edge)); s.fill(q, T['rock'], t, .4); mo = q & (r.random(997)[(row * 53 + col) % 997] < .14) & (fx > 0) & (fy < 5); s.fill(mo, C('1f2519 3b4430 5a6338 86893f'), t + .1, .4); s.al[m & (y >= 14) & (fy > edge)] = 0
    s.fill(m & (yy - UP >= 3) & (yy - UP < 5), T['rock'], np.where(yy - UP == 3, .35, .1), .2); tufts(s, w, r, T, C('4c5a34 6f7a3a 9ea04c'), .3, 2, 5); return s
def cinder(T, w, r):                                     # a riveted plate on a frame of iron
    s, m, low = slab(T, w, r, 9, 0, plates(18, 22), 0); rk = T['rock']; a, b = L + 5, L + w * U - 6; n = max(1, round((b - a) / 20)); q = (b - a) / n
    [beam(s, (a + q * i, UP + 9), (a + q * (i + .5), UP + 20), rk[1:4]) or beam(s, (a + q * (i + .5), UP + 20), (a + q * (i + 1), UP + 9), rk[1:4]) for i in range(n)]; beam(s, (a + q * .4, UP + 21), (b - q * .4, UP + 21), rk[2:5], 2)
    [lay(s, x, UP + 6, T['lip'][1]) or lay(s, x, UP + 7, rk[1]) for x in range(L + 5, L + w * U - 3, 9)]; return s
def spires(T, w, r): s, m, low = slab(T, w, r, 9, 0, None, 1.); teeth(s, L + 2, L + w * U - 2, low - 1, T['rock'][1:5], 7, 24, r); return s
def loose(T, w, r):                                      # it will fall: broken through, and it shows
    def cut(m, q):
        o = np.zeros_like(m); H, W = m.shape
        for x0 in np.arange(1, w) * U + L + q.integers(-4, 5, w - 1):
            x = x0
            for y in range(UP + 2, UP + 24): x += q.choice((-1, 0, 0, 1)); o[y, int(x):int(x) + (1 if y < UP + 6 else 2)] = True
        return o
    s, m, low = slab(T, w, r, 11, .7, None, 3.5, .6, cut); teeth(s, L + 6, L + w * U - 6, low - 1, T['rock'][1:5], 4, 11, r, 7)
    for i in range(w): x = L + int(r.integers(6, w * U - 6)); y = UP + int(r.integers(19, 34)); [lay(s, x + a, y + b, T['rock'][3 - b]) for a in range(2) for b in range(2)]
    return s
def archive(T, w, r):                                    # a shelf with its books still under it
    s, m, low = slab(T, w, r, 5, 0, laid(30, 60), 0); rk = T['rock']; W = s.w; bk = [C(c) for c in ('3a1f24 6e3434 a0584a', '1f2f33 35545a 5f8686', '3b2f1f 6e5a34 b0904e', '2c2436 4c3d5a 7a6688')]; y1 = UP + 19; x = L + 5
    while x < L + w * U - 8:
        n = int(r.integers(2, 7))
        for i in range(n):
            k, h, c = int(r.integers(2, 5)), int(r.integers(7, 13)), bk[int(r.integers(0, 4))]
            if x + k > L + w * U - 5: break
            for j in range(h): [lay(s, x + q, y1 - 1 - j, c[2 if q == 0 else 1] if j not in (2, h - 3) else c[2]) for q in range(k)]; lay(s, x + k - 1, y1 - 1 - j, c[0])
            x += k
        x += int(r.integers(5, 14))
    for x in range(L, L + w * U): lay(s, x, y1, rk[5]); lay(s, x, y1 + 1, rk[4]); lay(s, x, y1 + 2, rk[1])
    for x in (L, L + w * U - 3): [lay(s, x + i, y, rk[4 - i]) for i in range(3) for y in range(UP + 4, y1 + 5)]
    return s
def lake(T, w, r): s, m, low = slab(T, w, r, 9, 0, None, 1.); teeth(s, L + 2, L + w * U - 2, low - 1, C('16223a 2c4468 4d709a 86aac8'), 5, 17, r, 8); return s
def mirror(T, w, r):                                     # a pane of the lake: hardly there, all light
    g = C('2c4468 4d709a 86aac8 c6e2ee ffffff'); W, H = w * U + 2 * L, UP + LOW; s = Sheet(W, H); s.c = np.zeros((H, W, 3)); s.al = np.zeros((H, W)); n = w * U; mid = n * r.uniform(.4, .6)
    for i in range(n):
        d = min(i / mid, (n - 1 - i) / (n - mid)); h = 4 + int(9 * d + 2 * (((i // 7) % 3) - 1) * d)
        for j in range(h): f = (i + j * 2) % 37; lay(s, L + i, UP + j, g[4] if j == 0 else g[3] if j == 1 or f in (4, 5, 6, 9) else g[2] if j < h * .5 else g[1] if j < h - 1 else g[0], 1. if j < 3 else .86)
    return s
def ascent(T, w, r): s, m, low = slab(T, w, r, 15, .8, roots(11), 4); strands(s, w, low, r, T, T['rock'][1:5], .8, 6, 26, 3); tufts(s, w, r, T, C('543032 80493f b57659'), .3, 2, 6); return s
def finish(T, w, r):
    s, m, low = slab(T, w, r, 12, 0, laid(24, 30), 0); rk = T['rock']
    for x in range(L + 8, L + w * U - 7, 16): [lay(s, x + i, UP + 12 + j, rk[5 - abs(i - 0) % 3 - (j > 3)]) for j in range(8) for i in range(-3 + j // 3, 4 - j // 3)]; lay(s, x, UP + 21, T['lip'][2]); lay(s, x, UP + 22, T['lip'][1])
    return s
KIND = dict(Emberfall=dict(ledge=emberfall), Start=dict(ledge=start), Right=dict(ledge=right), Mire=dict(ledge=mire, plank=plank, roof=roof), CinderWorks=dict(ledge=cinder), Spires=dict(ledge=spires, loose=loose), DimArchive=dict(ledge=archive), MirrorLake=dict(ledge=lake, mirror=mirror), Ascent=dict(ledge=ascent, loose=loose, mirror=mirror), Finish=dict(ledge=finish))
def pack(pics, png, js, BW=1024):                        # pics: name -> (RGBA, x of the foot point, y of the foot point); cut to what is drawn, the foot point is kept
    x = y = rh = 0; put = []
    for n, (a, fx, fy) in sorted(pics.items(), key=lambda q: -q[1][0].shape[0]):
        ys, xs = np.nonzero(a[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; a = a[y0:y1, x0:x1]; h, w = a.shape[:2]
        if x + w > BW: x, y, rh = 0, y + rh + 2, 0
        put.append((n, a, x, y, fx - x0, fy - y0)); x += w + 2; rh = max(rh, h)
    im = Image.new('RGBA', (BW, y + rh)); items = []
    for n, a, x, y, fx, fy in put: im.paste(Image.fromarray(a), (x, y)); h, w = a.shape[:2]; items.append(dict(name=n, x=x, y=y, w=w, h=h, px=fx / w, py=1 - fy / h))
    os.makedirs(os.path.dirname(png), exist_ok=True); im.save(png, optimize=True); json.dump(dict(w=im.width, h=im.height, items=items), open(js, 'w')); print(os.path.basename(png), im.size, len(items), flush=True)
def rgb(s): return np.dstack([np.clip(np.round(s.c), 0, 255), np.round(s.al * 255)]).astype('u1')
if __name__ == '__main__':
    for name in sys.argv[1:] or KIND:
        T = themes.of(name); pics = {}
        for k, f in KIND[name].items():
            for w in range(2, 11): s = f(T, w, np.random.default_rng(w * 31 + 5)); pics[f'{k}_{w}'] = (rgb(s), s.w / 2, UP)
        pack(pics, f'{OUTT}/Ledges{name}.png', f'Tools/art/pixel/Ledges{name}.json')
