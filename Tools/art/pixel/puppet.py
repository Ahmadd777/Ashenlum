# Pixel art from a skeleton. A body is built of round bones and flat cloth, posed by its joints, lit by one lamp, and only then turned into dots:
# every dot belongs to one part and gets one of that part's few colours. No soft edges, no lonely dots. (The way the Dead Cells team works, with our own clay.)
#   16 dots are one unit of the game, the whole screen is 640 x 360. y goes down.
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
S = 4                                                   # drawn four times finer, then each dot asks its sixteen parts who they are
LAMP = np.array([-.55, -.70, .46], 'f4'); LAMP /= np.linalg.norm(LAMP)
hx = lambda s: [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]
RAMP = {      # from the shadow to the light; the shadows lean to blue, the lights to the fire
    'cloak': hx('07070c 0f0f18 1a1c29 2b3042 454e63 6d7a8c'), 'bone': hx('1f1a20 453a3f 7d6b62 b9a587 e6d8b2 fbf4d6'), 'flesh': hx('140d12 2b1b20 4a2f30 6f4a42 987060 bd9a80'),
    'iron': hx('0a0b10 1b1e28 343a47 5b6472 939da6 dfe6e4'), 'rag': hx('150e14 2c1c22 4a2d2c 6d4538 916349 b58a63'), 'fire': hx('3a0c10 7c1a14 c23c16 f0761e ffb03c ffe58a'),
    'stone': hx('0b0b12 16161f 24252f 383a45 555860 7b7d7f'), 'ash': hx('1a171d 2e2a30 48424a 6a6262 938981 bfb5a3'), 'blood': hx('24060c 4a0c14 7c1720 ad2a28 d4533a f08a5a'), 'moss': hx('0c1214 16211f 25352c 3b4e38 5a6b46 858f5e'), 'wood': hx('0d0a0e 1b1418 2f2324 483632 654e42 877059')}
KEYS = list(RAMP); N = 6; TABLE = np.array([RAMP[k] for k in KEYS], 'u1')
v2 = lambda *a: np.array(a, 'f4')
def rot(v, a): c, s = np.cos(a), np.sin(a); return v2(v[0] * c - v[1] * s, v[0] * s + v[1] * c)
def step(p, a, l): return v2(p[0] + np.cos(a) * l, p[1] + np.sin(a) * l)          # from a joint a bone of length l along a
def reach(a, b, l1, l2, side=1):                        # two bones from a to b: where the knee is, and where the foot gets to
    d = b - a; r = np.hypot(*d) + 1e-6; q = min(r, (l1 + l2) * .999); u = d / r; b = a + u * q; c = (l1 * l1 - l2 * l2 + q * q) / (2 * q); h = np.sqrt(max(0., l1 * l1 - c * c)); return a + u * c + v2(u[1], -u[0]) * h * side, b

class Dots:
    def __init__(s, w, h): s.w, s.h = w, h; s.part = np.zeros((h * S, w * S), 'i2'); s.key = np.zeros_like(s.part); s.tone = np.zeros((h * S, w * S), 'f4'); s.n = 0; s.over = []; s.yy, s.xx = (np.mgrid[0:h * S, 0:w * S].astype('f4') + .5) / S
    def put(s, m, tone, key, shade=.22):
        s.n += 1
        if shade:                                       # it throws a little shadow on what is behind it, so that two dark things stay two things
            q = nd.shift(m.astype('f4'), (1.3 * S, .9 * S), order=0) > .5; s.tone[q & ~m] -= shade
        s.part[m] = s.n; s.key[m] = KEYS.index(key); s.tone[m] = tone[m] if np.ndim(tone) else tone
    def light(s, nx, ny, nz, amb, key=.95): return amb + key * np.clip(nx * LAMP[0] + ny * LAMP[1] + nz * LAMP[2], 0, 1)
    def bone(s, a, b, ra, rb, key, amb=.10, add=0., shade=.22):     # round, thicker at one end
        a, b = v2(*a), v2(*b); d = b - a; L = float(d @ d) + 1e-6; t = np.clip(((s.xx - a[0]) * d[0] + (s.yy - a[1]) * d[1]) / L, 0, 1); r = ra + (rb - ra) * t; nx, ny = (s.xx - a[0] - t * d[0]) / r, (s.yy - a[1] - t * d[1]) / r; q = nx * nx + ny * ny; m = q < 1; s.put(m, s.light(nx, ny, np.sqrt(np.clip(1 - q, 0, 1)), amb) + add, key, shade)
    def tube(s, pts, rs, key, amb=.10, add=0., shade=.22):          # a rope, a root, a neck: many bones that are one part, so no seams show
        pts = [v2(*p) for p in pts]; rs = [rs] * len(pts) if np.isscalar(rs) else list(rs); best = np.full(s.xx.shape, 9., 'f4'); bx = np.zeros_like(best); by = np.zeros_like(best)
        for a, b, ra, rb in zip(pts[:-1], pts[1:], rs[:-1], rs[1:]):
            R = max(ra, rb) + 1; x0, x1 = (int(max(0, (min(a[0], b[0]) - R) * S)), int(max(0, (max(a[0], b[0]) + R) * S))); y0, y1 = (int(max(0, (min(a[1], b[1]) - R) * S)), int(max(0, (max(a[1], b[1]) + R) * S))); X, Y = s.xx[y0:y1, x0:x1], s.yy[y0:y1, x0:x1]
            if not X.size: continue
            d = b - a; L = float(d @ d) + 1e-6; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / L, 0, 1); r = ra + (rb - ra) * t; nx, ny = (X - a[0] - t * d[0]) / r, (Y - a[1] - t * d[1]) / r; q = nx * nx + ny * ny; w = q < best[y0:y1, x0:x1]; best[y0:y1, x0:x1][w] = q[w]; bx[y0:y1, x0:x1][w] = nx[w]; by[y0:y1, x0:x1][w] = ny[w]
        m = best < 1; s.put(m, s.light(bx, by, np.sqrt(np.clip(1 - best, 0, 1)), amb) + add, key, shade)
    def flat(s, pts, key, soft=2.2, amb=.10, add=0., shade=.22, lean=(0, 0)):       # cloth, a plate, a blade: rises from its edge, then lies flat; lean: which way it faces
        im = Image.new('1', (s.w * S, s.h * S)); ImageDraw.Draw(im).polygon([(float(x) * S, float(y) * S) for x, y in pts], fill=1); m = np.asarray(im)
        if not m.any(): return
        z = np.minimum(nd.distance_transform_edt(m) / S, soft); z = nd.gaussian_filter(np.sqrt(np.clip(1 - (1 - z / soft) ** 2, 0, 1)) * soft, S * .5); gy, gx = np.gradient(z, 1 / S); gx, gy = gx - lean[0], gy - lean[1]; i = 1 / np.sqrt(gx * gx + gy * gy + 1); s.put(m, s.light(-gx * i, -gy * i, i, amb) + add, key, shade)
    def crease(s, pts, w=.6, d=-.25, only=None):        # a fold in the cloth, a crack in a bone: lighter or darker, no part of its own
        im = Image.new('1', (s.w * S, s.h * S)); ImageDraw.Draw(im).line([(float(x) * S, float(y) * S) for x, y in pts], fill=1, width=max(1, int(w * S))); m = np.asarray(im) & (s.part > 0)
        if only: m &= s.key == KEYS.index(only)
        s.tone[m] += d
    def dot(s, x, y, key, shade): s.over.append((int(np.floor(x)), int(np.floor(y)), KEYS.index(key), shade))          # a dot put by hand: an eye, a glint
    def done(s, rim=1, cuts=(.13, .27, .43, .61, .80)):
        h, w = s.h, s.w; P = s.part.reshape(h, S, w, S).transpose(0, 2, 1, 3).reshape(h, w, S * S); T = s.tone.reshape(h, S, w, S).transpose(0, 2, 1, 3).reshape(h, w, S * S); K = s.key.reshape(h, S, w, S).transpose(0, 2, 1, 3).reshape(h, w, S * S)
        best = np.zeros((h, w), 'i4'); cnt = np.zeros((h, w), 'i4'); ys, xs = np.nonzero((P > 0).any(-1))
        for y, x in zip(ys, xs): b = np.bincount(P[y, x]); b[0] = 0; best[y, x] = b.argmax(); cnt[y, x] = (P[y, x] > 0).sum()
        on = cnt >= S * S * .45; own = P == best[..., None]; n = np.maximum(own.sum(-1), 1); tone = (T * own).sum(-1) / n; key = np.where(own, K, 0).max(-1); sh = np.digitize(tone, cuts)
        up = np.pad(best, 1)[:-2, 1:-1]; lf = np.pad(best, 1)[1:-1, :-2]; o = np.pad(on, 1); edge = on & ((~o[:-2, 1:-1]) | (~o[1:-1, :-2]))
        if rim: sh = np.where(edge & (tone > .30), sh + rim, sh)
        dn, rt = np.pad(best, 1)[2:, 1:-1], np.pad(best, 1)[1:-1, 2:]; seam = on & (((dn > best) & o[2:, 1:-1]) | ((rt > best) & o[1:-1, 2:])); sh = np.where(seam, sh - 1, sh); sh = np.clip(sh, 0, N - 1)
        c = np.where(on, key * N + sh, -1)
        for _ in range(2):                               # no lonely dots
            q = np.pad(c, 1, constant_values=-2); nb = np.stack([q[1 + a:h + 1 + a, 1 + b:w + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b], -1); lone = on & ~(nb == c[..., None]).any(-1)
            for y, x in zip(*np.nonzero(lone)): z = [v for v in nb[y, x] if v >= 0]; c[y, x] = max(set(z), key=z.count) if z else -1
        for x, y, k, q in s.over:
            if 0 <= x < w and 0 <= y < h: c[y, x] = k * N + q
        return c

def rgba(c): a = np.zeros((*c.shape, 4), 'u1'); m = c >= 0; a[m, :3] = TABLE.reshape(-1, 3)[c[m]]; a[m, 3] = 255; return a

class Cloth:                                            # strands that hang from moving points: they come late and stop late. fan: how each one is pushed out to its side
    def __init__(s, tops, lens, k=7, fan=None): s.k = k; s.len = np.array(lens, 'f4') / (k - 1); s.fan = np.zeros((len(lens), 2), 'f4') if fan is None else np.array(fan, 'f4'); s.p = np.stack([np.array(t, 'f4') + np.arange(k)[:, None] * v2(-.25, 1) * l for t, l in zip(tops, s.len)]); s.q = s.p.copy(); s.t = 0
    def go(s, tops, wind=(0, 0), g=.10, drag=.90, floor=None, n=3, wave=0., period=8):
        s.t += 1
        for i in range(n):
            v = (s.p - s.q) * drag; s.q = s.p.copy(); f = np.linspace(.2, 1, s.k)[None, :, None]; a = 2 * np.pi * (s.t + i / n) / period - np.arange(s.k)[None, :] * 1.05 + np.arange(len(s.len))[:, None] * .7; s.p = s.p + v + (np.array(wind, 'f4') + v2(0, g) + s.fan[:, None]) * f; s.p[..., 1] += wave * np.sin(a) * f[..., 0]; s.p[:, 0] = tops
            for _ in range(8):
                d = s.p[:, 1:] - s.p[:, :-1]; r = np.linalg.norm(d, axis=-1, keepdims=True) + 1e-6; e = d * (1 - s.len[:, None, None] / r) * .5; s.p[:, 1:] -= e; s.p[:, :-1] += e; s.p[:, 0] = tops
            if floor is not None: s.p[..., 1] = np.minimum(s.p[..., 1], floor)
        return s.p

def flame(w, h, x, y, size, t, period=8, lean=0., seed=0):   # fire in five flat colours. t runs round once in a period
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w].astype('f4') + .5; c = np.full((h, w), -1, 'i4'); a = 2 * np.pi * t / period; v = (y - yy) / (size * 2.1); f = np.full((h, w), -9., 'f4'); ph = r.uniform(0, 6.28, 6)
    for k, (o, hh, ww) in enumerate(((0, 1., 1.), (-.42, .66, .55), (.45, .54, .5))): b = 1 + .16 * np.sin(a + ph[k]); u = v / (hh * b); cx = x + o * size * .8 + lean * size * v * v * 2 + np.sin(v * 5 - a + ph[k + 3]) * size * .20 * np.clip(v, 0, 1); hw = size * .56 * ww * np.where(u < .25, np.sqrt(np.clip(1 - ((.25 - u) / .42) ** 2, 0, 1)), np.clip(1 - (u - .25) / .75, 0, 1) ** 1.15); f = np.maximum(f, np.where((u > -.18) & (u < 1), 1 - np.abs(xx - cx) / np.maximum(hw, .05), -9))
    heat = f * 1.0 + .30 - np.clip(v, 0, 1) * .50; on = f > 0; near = nd.convolve(on.astype('i4'), np.ones((3, 3), 'i4'), mode='constant'); on &= near > 3; lab, n = nd.label(on, np.ones((3, 3))); on &= np.isin(lab, [q for q in range(1, n + 1) if (lab == q).sum() > 5]); i = np.digitize(heat, (.10, .34, .62, .96)) + 1; c[on] = KEYS.index('fire') * N + i[on]; return c
def lay(a, b, x=0, y=0):                                 # b over a, both hold colour numbers
    h, w = b.shape; H, W = a.shape; y0, y1, x0, x1 = max(0, y), min(H, y + h), max(0, x), min(W, x + w)
    if y1 > y0 and x1 > x0: q = b[y0 - y:y1 - y, x0 - x:x1 - x]; z = a[y0:y1, x0:x1]; z[q >= 0] = q[q >= 0]
    return a
