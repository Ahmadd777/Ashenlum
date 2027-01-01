# Dima's small kit: flat shapes with smooth or sharp corners on a grid of dots. x goes forward, y goes UP, (0,0) is the foot point (or the middle, for what flies).
import os, json
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../../..')); S = 8
def hexa(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def smooth(pts, closed=True, n=10):                     # Catmull-Rom; a point with a third number is a sharp corner
    P = [np.array(p[:2], float) for p in pts]; K = [len(p) > 2 for p in pts]; N = len(P); out = []
    for i in range(N if closed else N - 1):
        a, b = P[i], P[(i + 1) % N]; pa = P[i - 1] if closed or i else a; nb = P[(i + 2) % N] if closed or i + 2 < N else b
        ta = np.zeros(2) if K[i] else (b - pa) / 2; tb = np.zeros(2) if K[(i + 1) % N] else (nb - a) / 2
        if K[i] and K[(i + 1) % N]: ta = tb = b - a
        elif K[i]: ta = (b - a) * 1.5 - tb / 2
        elif K[(i + 1) % N]: tb = (b - a) * 1.5 - ta / 2
        for t in np.arange(n) / n: out.append((2*t**3 - 3*t*t + 1) * a + (t**3 - 2*t*t + t) * ta + (-2*t**3 + 3*t*t) * b + (t**3 - t*t) * tb)
    if not closed: out.append(P[-1])
    return np.array(out)
def rot(c, a):                                           # a in degrees, positive lifts what is ahead
    a = np.deg2rad(a); co, si = np.cos(a), np.sin(a); c = np.array(c, float)
    return lambda p: tuple(c + np.array([co * (p[0]-c[0]) - si * (p[1]-c[1]), si * (p[0]-c[0]) + co * (p[1]-c[1])])) + tuple(p[2:])
def at(o, a=0, s=1, sx=1):                                # a place to hang a small shape: local (0,0) lies on o, turned by a
    a = np.deg2rad(a); co, si = np.cos(a), np.sin(a)
    return lambda p: (o[0] + s * (co * p[0] * sx - si * p[1]), o[1] + s * (si * p[0] * sx + co * p[1])) + tuple(p[2:])
class Pic:
    def __init__(s, w, h, ox, oy, k=1.): s.k = k; s.w, s.h, s.ox, s.oy = w, h, ox, oy; s.a = np.full((h, w), '', dtype='<U6')
    def mask(s, pts):                                      # a dot is in when more than half of it is
        im = Image.new('L', (s.w * S, s.h * S)); ImageDraw.Draw(im).polygon([((x + s.ox + .5) * S, (s.oy - y + .5) * S) for x, y in np.array(pts) * s.k], fill=1)
        return np.asarray(im).reshape(s.h, S, s.w, S).sum((1, 3)) > S * S * .48
    def blob(s, pts, c, clip=None, sharp=False):
        m = s.mask(np.array([p[:2] for p in pts]) if sharp else smooth(pts)); m = m if clip is None else m & clip; s.a[m] = c; return m
    def tube(s, pts, w0, w1, c, clip=None, mid=None):    # a thick curve, w0 at its start and w1 at its end
        q = smooth(pts, False) if len(pts) > 2 else np.linspace(pts[0][:2], pts[1][:2], 12); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1); k = np.linspace(0, 1, len(q))
        w = np.interp(k, [0, .5, 1], [w0, mid, w1]) if mid else w0 + (w1 - w0) * k
        w = np.maximum(w, np.minimum(w / s.k, 1.9 / s.k))      # bones and toes never get thinner than they were meant
        m = s.mask(np.concatenate([q + n * w[:, None] / 2, (q - n * w[:, None] / 2)[::-1]])); m = m if clip is None else m & clip; s.a[m] = c; return m
    def line(s, pts, c, clip=None, curve=False):           # one dot thick, no doubled corners
        q = smooth(pts, False) if curve else np.array([p[:2] for p in pts], float); last = None
        for a, b in zip(q[:-1], q[1:]):
            n = int(max(abs(b - a).max() * 3, 1))
            for i in range(n + 1): s.dot(*(a + (b - a) * i / n), c, clip)
    def dot(s, x, y, c, clip=None):
        X, Y = int(np.floor(x * s.k + s.ox + .5)), int(np.floor(s.oy - y * s.k + .5))
        if 0 <= X < s.w and 0 <= Y < s.h and (clip is None or clip[Y, X]): s.a[Y, X] = c
    def table(s, x, y, rows, key):                         # hand-placed dots, x y is the upper left one
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in key: s.dot(x + i, y - j, key[ch])
    def full(s): return s.a != ''
def inner(m): return m & ~(shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1))   # the outermost dots of a shape
def shift(m, dx, dy):                                    # dy up
    o = np.zeros_like(m); h, w = m.shape; o[max(0, -dy):h - max(0, dy), max(0, dx):w - max(0, -dx)] = m[max(0, dy):h - max(0, -dy), max(0, -dx):w - max(0, dx)]; return o
def rim(m, dx, dy): return m & ~shift(m, dx, dy)         # dots of m whose neighbour on the other side is empty: rim(m,0,-1) is the upper edge
def tidy(p, least=3, keep=()):                             # patches under three dots go to their neighbour
    for _ in range(4):
        seen = np.zeros(p.a.shape, bool); did = 0
        for y in range(p.h):
            for x in range(p.w):
                c = p.a[y, x]
                if seen[y, x] or c == '': continue
                st, pa = [(y, x)], []; seen[y, x] = True; nb = {}
                while st:
                    a, b = st.pop(); pa.append((a, b))
                    for i in (-1, 0, 1):
                        for j in (-1, 0, 1):
                            Y, X = a + i, b + j
                            if 0 <= Y < p.h and 0 <= X < p.w:
                                if p.a[Y, X] == c:
                                    if not seen[Y, X]: seen[Y, X] = True; st.append((Y, X))
                                elif i == 0 or j == 0: nb[p.a[Y, X]] = nb.get(p.a[Y, X], 0) + 1
                if len(pa) < least and c not in keep:
                    k = max(nb, key=nb.get) if nb else ''
                    for q in pa: p.a[q] = k
                    did += 1
        if not did: break
def outline(p, c, hole=True):
    m = p.full(); o = (shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)) & ~m; p.a[o] = c
    for y, x in np.argwhere(~p.full()):                    # single holes close
        if 0 < y < p.h - 1 and 0 < x < p.w - 1 and all(p.a[y + i, x + j] != '' for i, j in ((0, 1), (1, 0), (0, -1), (-1, 0))): p.a[y, x] = c
def solid(p, c): tidy(p, 3, set(np.unique(p.a)) - {c})            # no crumbs of outline inside
def image(p):
    o = np.zeros((p.h, p.w, 4), np.uint8)
    for c in np.unique(p.a):
        if c: o[p.a == c] = hexa(c) + (255,)
    return Image.fromarray(o)
# ---- looking ----
def scene(n, box): im = Image.open(f'{ROOT}/Temp/hands/00{n}.png').convert('RGB').crop((0, 240, 1280, 960)).resize((640, 360), 0); return im.crop(box)
def hero(name='idle_0'):
    b = next(i for i in json.load(open(f'{ROOT}/Tools/art/pixel/Hero.json'))['items'] if i['name'] == name); return Image.open(f'{ROOT}/Assets/Resources/Pixel/Hero.png').convert('RGBA').crop((b['x'], b['y'], b['x'] + b['w'], b['y'] + b['h']))
def paste(bg, im, x, y): bg.paste(im, (int(x), int(y)), im)
def big(im, k): return im.resize((im.width * k, im.height * k), 0)
