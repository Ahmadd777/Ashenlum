# Practice brushes: how a body is painted with code so that it does not look like a children's drawing.
# The old kit filled flat shapes and drew a line round them. Here a body is first modelled as a height map (Clay),
# lit once from one side, and only then painted (Paint): the light breaks into strokes along the form, feathers are
# laid over it one by one and take their brightness from the body under them, lines exist only in the shadow.
#   tone is brightness: 0 black, 1 white, the same scale as study_values.py divided by 100
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree

SS = 2                                      # drawn twice as large, shrunk at the end
LIGHT = np.array([-.60, -.66, .45], 'f4'); LIGHT /= np.linalg.norm(LIGHT)

PAL = {                                     # tone -> colour. The shadows are cold, the lights are warm and dirty
    'feather': [(0, '#050608'), (.08, '#111318'), (.2, '#2c2e35'), (.38, '#5a5a5c'), (.55, '#8d877e'), (.72, '#bab1a2'), (.88, '#ded5c3'), (1, '#f3eee2')],
    'skin':    [(0, '#070607'), (.08, '#141215'), (.2, '#322c2f'), (.38, '#625759'), (.55, '#93867e'), (.72, '#bcae9f'), (.88, '#ddd1c1'), (1, '#f3ebe0')],
    'bone':    [(0, '#060606'), (.08, '#141414'), (.2, '#322f2c'), (.38, '#62594e'), (.55, '#938672'), (.72, '#c0b397'), (.88, '#e2d8be'), (1, '#f6f0df')],
    'iron':    [(0, '#050505'), (.08, '#131315'), (.2, '#302f33'), (.38, '#585b63'), (.55, '#84888f'), (.72, '#aeb0b2'), (.88, '#d5d5d2'), (1, '#eeeeea')],
    'rust':    [(0, '#060505'), (.08, '#151112'), (.2, '#362a28'), (.38, '#67524a'), (.55, '#947a6c'), (.72, '#b9a594'), (.88, '#dccfc0'), (1, '#efe7dc')],
    'stone':   [(0, '#050608'), (.08, '#121419'), (.2, '#2d2f35'), (.38, '#58595d'), (.55, '#8b8883'), (.72, '#b3aea6'), (.88, '#d6d1c8'), (1, '#edeae4')],
    'cloth':   [(0, '#050608'), (.08, '#121318'), (.2, '#2f2e36'), (.38, '#5b595e'), (.55, '#8c867f'), (.72, '#b4aba0'), (.88, '#d8cfc3'), (1, '#eee8de')],
    'coal':    [(0, '#040405'), (.04, '#0b0a0c'), (.12, '#1d1c21'), (.3, '#474952'), (.55, '#868a94'), (1, '#e6e6e6')],
    'frost':   [(0, '#06080a'), (.08, '#11161b'), (.2, '#28323a'), (.38, '#4f606c'), (.55, '#7b919f'), (.72, '#a5bdca'), (.88, '#cfe4f2'), (1, '#f0f8fc')],
    'fire':    [(0, '#2a0b04'), (.3, '#a63a0c'), (.55, '#ff7a1a'), (.75, '#ffb347'), (.92, '#ffe2a8'), (1, '#fff6dc')],
}
NAMES = list(PAL)
def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], 'f4') / 255
_lut = np.stack([np.stack([np.interp(np.linspace(0, 1, 512), [t for t, _ in PAL[n]], [hexc(c)[k] for _, c in PAL[n]]) for k in range(3)], -1) for n in NAMES]).astype('f4')

def rng(seed): return np.random.default_rng(seed)
def step(a, b, x): t = np.clip((x - a) / (b - a + 1e-9), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

def noise(h, w, scale, seed, octaves=3, sx=1., sy=1.):
    r = rng(seed); out = np.zeros((h, w), 'f4'); amp = 1.; tot = 0.
    for o in range(octaves):
        a, b = max(1., scale * sx / 2 ** o), max(1., scale * sy / 2 ** o)
        gw, gh = int(w / a) + 4, int(h / b) + 4
        g = Image.fromarray(r.standard_normal((gh, gw)).astype('f4')).resize((int(gw * a) + 1, int(gh * b) + 1), Image.BICUBIC)
        g = np.asarray(g); oy, ox = int(b), int(a)
        out += amp * g[oy:oy + h, ox:ox + w]; tot += amp * amp; amp *= .55
    return out / np.sqrt(tot) * 1.3          # roughly: most of it between -1 and 1

def spline(pts, n=24, closed=False):
    p = np.asarray(pts, 'f4'); k = len(p); out = []
    if k == 2 and not closed: return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n + 1)[:, None].astype('f4')
    at = (lambda i: p[i % k]) if closed else (lambda i: p[max(0, min(k - 1, i))])
    for i in range(k if closed else k - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2); t = np.linspace(0, 1, n, endpoint=False)[:, None].astype('f4')
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(p[-1:])
    return np.concatenate(out)

def even(p, gap):                             # the same line with points at even distance
    d = np.r_[0, np.cumsum(np.hypot(*(p[1:, :2] - p[:-1, :2]).T))]; n = max(2, int(d[-1] / gap) + 1); s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, p[:, k]) for k in range(p.shape[1])], -1).astype('f4'), s / max(d[-1], 1e-6)

def polymask(h, w, poly):
    im = Image.new('L', (w, h)); ImageDraw.Draw(im).polygon([tuple(map(float, q[:2])) for q in poly], fill=255); return np.asarray(im) > 127

def slide(a, dx, dy, fill):                   # a(x + dx, y + dy)
    h, w = a.shape; out = np.full_like(a, fill)
    y0, y1, x0, x1 = max(0, -dy), min(h, h - dy), max(0, -dx), min(w, w - dx)
    if y1 > y0 and x1 > x0: out[y0:y1, x0:x1] = a[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
    return out

def plates(h, w, cell, seed, warp=.35, sy=1.):   # cooled crust: which plate a dot belongs to, and how far it is from the crack (in picture dots)
    r = rng(seed); q = 2; hh, ww = h // q, w // q; c = cell * SS / q; ny, nx = int(hh / c / sy) + 3, int(ww / c) + 3; gy, gx = np.mgrid[0:ny, 0:nx]; p = np.stack([((gx - 1 + r.uniform(0, 1, gx.shape)) * c).ravel(), ((gy - 1 + r.uniform(0, 1, gy.shape)) * c * sy).ravel()], -1)
    yy, xx = np.mgrid[0:hh, 0:ww].astype('f4'); k = c * warp; a, b = xx + k * noise(hh, ww, c * .7, seed + 1, 3), yy + k * noise(hh, ww, c * .7, seed + 2, 3); d, i = cKDTree(p).query(np.stack([a.ravel(), b.ravel()], -1), k=2, workers=8)
    e = ((d[:, 1] - d[:, 0]) * .5).reshape(hh, ww).astype('f4') * q / SS; big = np.asarray(Image.fromarray(e).resize((w, h), Image.BILINEAR)); ids = np.asarray(Image.fromarray(i[:, 0].reshape(hh, ww).astype('i4')).resize((w, h), Image.NEAREST)); return ids, big, p * q

EMPTY = -1e4
class Clay:
    """A body as a height map: what is high is near the eye. All numbers in picture dots, SS is taken care of here."""
    def __init__(s, W, H, seed=1):
        s.W, s.H, s.seed = W, H, seed; s.w, s.h = int(W * SS), int(H * SS)
        s.z = np.full((s.h, s.w), EMPTY, 'f4'); s.mat = np.zeros((s.h, s.w), 'i1')
        s.c2 = np.zeros((s.h, s.w), 'f4'); s.s2 = np.zeros((s.h, s.w), 'f4')      # direction of the strokes, doubled angle
        s.rough = np.full((s.h, s.w), .5, 'f4'); s.dark = np.ones((s.h, s.w), 'f4'); s.r = rng(seed)

    def _put(s, y0, x0, zl, dl, mat, k, flow, rough):
        h, w = zl.shape; sl = (slice(y0, y0 + h), slice(x0, x0 + w)); old = s.z[sl]; has = zl > EMPTY / 2; both = has & (old > EMPTY / 2)
        d = np.abs(old - zl); q = np.where(both, np.maximum(k * SS - d, 0) / max(k * SS, 1e-6), 0); top = has & (zl >= old)
        s.z[sl] = np.where(has, np.maximum(old, zl) + q * q * k * SS * .25, old)
        s.mat[sl] = np.where(top, mat, s.mat[sl]); s.rough[sl] = np.where(top, rough, s.rough[sl])
        if flow is not None: s.c2[sl] = np.where(top, np.cos(2 * dl), s.c2[sl]); s.s2[sl] = np.where(top, np.sin(2 * dl), s.s2[sl])

    # A limb, neck, beak: thickness changes along the way. p = 2 round, 1.3 with a ridge, 3 flat with round edges.
    def tube(s, pts, mat='skin', k=6, depth=1., p=2., flow='along', z=0., rough=.5):
        a = np.asarray([list(q) + [z] * (4 - len(q)) for q in pts], 'f4') * SS; c = spline(a, 20); c, _ = even(c, max(.8, float(c[:, 2].mean()) * .10))
        r = np.maximum(c[:, 2], .6); x0, y0 = int(max(0, (c[:, 0] - r).min() - 2)), int(max(0, (c[:, 1] - r).min() - 2)); x1, y1 = int(min(s.w, (c[:, 0] + r).max() + 3)), int(min(s.h, (c[:, 1] + r).max() + 3))
        if x1 <= x0 or y1 <= y0: return c / SS
        zl = np.full((y1 - y0, x1 - x0), EMPTY, 'f4'); dl = np.zeros_like(zl); g = np.gradient(c[:, :2], axis=0); th = np.arctan2(g[:, 1], g[:, 0]) + (0 if flow == 'along' else np.pi / 2)
        for i in range(len(c)):
            cx, cy, ri = c[i, 0], c[i, 1], r[i]; a0, a1 = int(max(x0, cx - ri)), int(min(x1, cx + ri + 2)); b0, b1 = int(max(y0, cy - ri)), int(min(y1, cy + ri + 2))
            if a1 <= a0 or b1 <= b0: continue
            yy, xx = np.ogrid[b0:b1, a0:a1]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / ri; ins = d < 1
            zz = np.where(ins, c[i, 3] + depth * ri * np.power(np.maximum(1 - np.power(np.minimum(d, 1), p), 0), 1 / p), EMPTY).astype('f4')
            sl = (slice(b0 - y0, b1 - y0), slice(a0 - x0, a1 - x0)); m = zz > zl[sl]; zl[sl] = np.where(m, zz, zl[sl]); dl[sl] = np.where(m, th[i], dl[sl])
        s._put(y0, x0, zl, dl, NAMES.index(mat), k, flow, rough); return c / SS

    # A drawn outline, blown up like a cushion: h how thick, soft how far from the edge it goes on rising.
    def blob(s, poly, h=20, soft=None, mat='skin', k=6, z=0., p=2., flow=None, rough=.5, smooth=True, turn=0.):
        q = spline(np.asarray(poly, 'f4')[:, :2] * SS, 14, True) if smooth else np.asarray(poly, 'f4')[:, :2] * SS
        m = polymask(s.h, s.w, q); ys, xs = np.nonzero(m)
        if not len(ys): return
        y0, y1, x0, x1 = max(0, ys.min() - 1), ys.max() + 2, max(0, xs.min() - 1), xs.max() + 2; ml = m[y0:y1, x0:x1]; d = nd.distance_transform_edt(np.pad(ml, 1))[1:-1, 1:-1].astype('f4')
        sf = (soft or h) * SS; u = 1 - np.minimum(d / sf, 1); zz = z * SS + h * SS * np.power(np.maximum(1 - np.power(u, p), 0), 1 / p)
        if turn:                                # leans: the left side nearer than the right side, or the other way round
            zz = zz + turn * SS * (np.linspace(1, -1, x1 - x0)[None, :])
        s._put(y0, x0, np.where(ml, nd.gaussian_filter(zz, 1.2 * SS), EMPTY).astype('f4'), np.full(ml.shape, 0 if flow is None else flow, 'f4'), NAMES.index(mat), k, flow, rough)

    # A fold, a crack, a seam. Negative depth makes a ridge. The line swells in the middle and dies at both ends.
    def groove(s, pts, width=2., depth=3., lip=.35, ends=(0., 0.), shade=0.):
        c, t = even(spline(np.asarray(pts, 'f4')[:, :2] * SS, 14), max(1., width * SS * .4)); w = width * SS; m = 3 * w + 2
        x0, y0 = int(max(0, c[:, 0].min() - m)), int(max(0, c[:, 1].min() - m)); x1, y1 = int(min(s.w, c[:, 0].max() + m)), int(min(s.h, c[:, 1].max() + m))
        if x1 <= x0 or y1 <= y0: return
        g = np.zeros((y1 - y0, x1 - x0), 'f4'); e = np.zeros_like(g)
        tp = np.clip(np.minimum(t / .28 + ends[0], (1 - t) / .4 + ends[1]), 0, 1) ** .7
        for (cx, cy), q in zip(c, tp):
            a0, a1, b0, b1 = int(max(x0, cx - m)), int(min(x1, cx + m)), int(max(y0, cy - m)), int(min(y1, cy + m))
            if a1 <= a0 or b1 <= b0: continue
            yy, xx = np.ogrid[b0:b1, a0:a1]; d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (w * max(q, .3)) ** 2; sl = (slice(b0 - y0, b1 - y0), slice(a0 - x0, a1 - x0))
            g[sl] = np.maximum(g[sl], q * np.exp(-d2)); e[sl] = np.maximum(e[sl], q * np.exp(-d2 / 4.5))
        sl = (slice(y0, y1), slice(x0, x1)); has = s.z[sl] > EMPTY / 2
        s.z[sl] = np.where(has, s.z[sl] - depth * SS * g + lip * depth * SS * (e - g), s.z[sl])
        if shade: s.dark[sl] *= 1 - shade * g

    # Folds of old skin round a neck or a leg: never the same distance, never all the way round.
    def wrinkles(s, c, t0, t1, gap, depth=2., width=1.6, bow=.35, seed=0, reach=(.5, 1.), jitter=.5, shade=.25):
        r = rng(seed); n = len(c); L = np.r_[0, np.cumsum(np.hypot(*(c[1:, :2] - c[:-1, :2]).T))]; q = t0 * L[-1]
        while q < t1 * L[-1]:
            i = int(np.searchsorted(L, q).clip(1, n - 2)); d = c[i + 1, :2] - c[i - 1, :2]; d = d / (np.hypot(*d) + 1e-6); nrm = np.array([-d[1], d[0]]); R = c[i, 2]
            a, b = sorted(r.uniform(-1, 1, 2)); span = r.uniform(*reach); mid = r.uniform(-.5, .5); a, b = max(-.98, mid - span), min(.98, mid + span); lean = r.normal(0, .25)
            u = np.linspace(a, b, 6); pts = [c[i, :2] + nrm * R * v + d * R * (bow * (1 - v * v) + lean * v + r.normal(0, .05)) for v in u]
            s.groove(pts, width * r.uniform(.6, 1.5), depth * r.uniform(.4, 1.3), shade=shade); q += gap * r.uniform(1 - jitter, 1 + jitter)

    def bump(s, amp, scale, seed, where=None, sx=1., sy=1., ridged=False):
        n = noise(s.h, s.w, scale * SS, s.seed * 77 + seed, 3, sx, sy); n = (1 - np.abs(n) * 1.6) if ridged else n
        m = (s.z > EMPTY / 2) if where is None else ((s.mat == NAMES.index(where)) & (s.z > EMPTY / 2)); s.z = np.where(m, s.z + amp * SS * n, s.z)

    @property
    def body(s): return s.z > EMPTY / 2

    # One light. Gives brightness 0..1 per dot, with the shadow the body throws on itself and the light that comes back from below.
    def light(s, L=LIGHT, amb=.10, key=.95, back=.0, bounce=.10, cast=1., ao=.8, reach=170, blur=.8, wrap=.0):
        m = s.body; dist, (iy, ix) = nd.distance_transform_edt(~m, return_indices=True); z = np.where(m, s.z, s.z[iy, ix] - 1.4 * dist.astype('f4')); z = nd.gaussian_filter(z, blur * SS * .5)
        s.zf = z; gy, gx = np.gradient(z); inv = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny, nz = -gx * inv, -gy * inv, inv; s.n = (nx, ny, nz)
        ndl = nx * L[0] + ny * L[1] + nz * L[2]; lit = np.clip((ndl + wrap) / (1 + wrap), 0, 1)
        lx, ly = L[0], L[1]; ln = np.hypot(lx, ly); ux, uy, sl = lx / ln, ly / ln, L[2] / ln; shade = np.zeros_like(z); q = 3. * SS
        while q < reach * SS and cast > 0:
            up = slide(z, int(round(ux * q)), int(round(uy * q)), -1e5) - q * sl - z - .6 * SS
            shade = np.maximum(shade, np.clip(up / (.12 * q + 1), 0, 1)); q *= 1.16
        s.cast = shade; lit = lit * (1 - cast * shade)
        occ = np.zeros_like(z)
        for sg, a in ((3, .45), (10, .5), (28, .35)): occ += a * np.clip((nd.gaussian_filter(z, sg * SS) - z) / (sg * SS * .55), 0, 1)
        occ = 1 - ao * np.clip(occ, 0, 1); s.occ = occ
        t = amb * occ + key * lit * lerp(1, occ, .45) + bounce * np.clip(ny, 0, 1) * occ + back * np.clip(nx * .8 - ny * .3, 0, 1) ** 3 * occ
        s.lit = np.clip(t, 0, 1.2); return s.lit

    def flow(s):                                # smooth direction of the strokes
        a, b = (nd.gaussian_filter(v, 5 * SS) for v in (s.c2, s.s2)); return .5 * np.arctan2(b, a)

    # The light as a hand would lay it: it breaks into dry strokes along the form, with a hard edge here and a soft one there.
    def painted(s, steps=((.08, .05), (.20, .10), (.33, .26), (.43, .52), (.60, .66), (.80, .80)), brush=.13, long=30, thick=2.4, mix=.72, seed=0, soft=(.010, .085)):
        lic = smear(s.flow(), thick, long, s.seed * 31 + seed); t0 = s.lit * s.dark; near = .22 + .78 * np.exp(-((t0 - .38) / .17) ** 2)
        t = t0 + brush * lic * near * np.clip(s.lit * 4, .1, 1) * (.5 + s.rough); w = step(-.5, .9, noise(s.h, s.w, 46 * SS, s.seed * 13 + seed, 2)); e = lerp(soft[0], soft[1], w); out = np.full_like(t, .03); prev = .03
        for at, val in steps: out += (val - prev) * step(at - e, at + e, t); prev = val
        s.lic = lic; q = np.clip(lerp(np.clip(t, 0, 1) * .9, out, mix), 0, 1); b = s.body.astype('f4'); sg = 7 * SS; g = nd.gaussian_filter(q * b, sg) / np.maximum(nd.gaussian_filter(b, sg), .05)
        s.tone = np.where(s.dark < .9, q, lerp(lerp(q, g, .72), q, step(.10, .34, g))); return s.tone                       # shadows are quiet: detail lives in the light

    # Where two parts of the body meet: thick in the shadow, thin toward the light, gone in the light, and broken.
    def lines(s, width=2.6, far=10, seed=0, dark=.85):
        z = s.zf; g = nd.maximum_filter(z, size=int(3 * SS)) - z; e = np.clip((g - far * SS * .5) / (far * SS), 0, 1) * s.body
        big = nd.gaussian_filter(nd.maximum_filter(e, size=max(1, int(width * SS))), .6 * SS); n = noise(s.h, s.w, 16 * SS, s.seed * 5 + seed, 3); k = np.clip(1.25 - s.lit * 1.7 + .45 * n, 0, 1)
        s.tone = s.tone * (1 - dark * np.maximum(big * k, e * np.clip(k + .15, 0, 1))); return s.tone

def smear(th, thick, long, seed):               # noise drawn out along a direction field: the hairs of a dry brush
    h, w = th.shape; q = 2; t = th[::q, ::q]; hh, ww = t.shape; src = noise(hh, ww, max(1.2, thick * SS / q), seed, 2); acc = src.copy(); n = 1
    yy, xx = np.mgrid[0:hh, 0:ww].astype('f4')
    for sg in (1, -1):
        y, x = yy.copy(), xx.copy(); dy, dx = np.sin(t) * sg, np.cos(t) * sg; k = int(long * SS / q / 3)
        for _ in range(k):
            y += dy * 1.6; x += dx * 1.6; iy, ix = np.clip(y, 0, hh - 1).astype('i4'), np.clip(x, 0, ww - 1).astype('i4'); acc += src[iy, ix]; n += 1
            ny, nx = np.sin(t[iy, ix]), np.cos(t[iy, ix]); f = np.sign(ny * dy + nx * dx); f[f == 0] = 1; dy, dx = ny * f, nx * f
    acc = acc / np.sqrt(n) * .8; return np.asarray(Image.fromarray(acc.astype('f4')).resize((w, h), Image.BILINEAR))[:h, :w]

class Paint:
    """The sheet: brightness, cover and which material. Everything is laid on it from the back to the front."""
    def __init__(s, W, H, seed=1):
        s.W, s.H, s.seed = W, H, seed; s.w, s.h = int(W * SS), int(H * SS); s.T = np.zeros((s.h, s.w), 'f4'); s.A = np.zeros((s.h, s.w), 'f4'); s.M = np.zeros((s.h, s.w), 'i1')
        s.G = np.zeros((s.h, s.w, 3), 'f4'); s.lit = None

    def clay(s, c, gain=1., add=0., cover=1.):
        a = nd.gaussian_filter(c.body.astype('f4'), .5) * cover; s.over(slice(None), slice(None), np.clip(c.tone * gain + add, 0, 1), a, c.mat)

    def over(s, ys, xs, tone, a, mat):
        T, A = s.T[ys, xs], s.A[ys, xs]; na = a + A * (1 - a); s.T[ys, xs] = np.where(na > 1e-4, (tone * a + T * A * (1 - a)) / np.maximum(na, 1e-4), T); s.A[ys, xs] = na; s.M[ys, xs] = np.where(a > .5, mat, s.M[ys, xs])

    def take(s, lit, blur=5, crush=1.):         # which light the feathers take their brightness from: soft, so that nothing under them shows through
        l = nd.gaussian_filter(lit, blur * SS); s.lit = np.clip(lerp(l, .10 + .74 * step(.10, .72, l), crush * .75), 0, 1)

    def feather(s, x, y, ang, L, W, bend=0., gain=1., add=0., mat='feather', seed=0, lead=.42, full=.62, tip=1.7, split=2, fray=.03, shaft=.10, root=.5, shade=.6, streak=.05, edge=.08, broken=0., floor=.03, limit=1., own=None, alpha=1., bare=0., cot=1.7, lose=.6, along=.0, lump=1.):
        x, y, L, W = x * SS, y * SS, L * SS, W * SS; r = rng(seed); ca, sa = np.cos(ang), np.sin(ang); pts = np.array([[0, 0], [L * .5, bend * L * .25], [L, bend * L]]); m = W * 1.3 + 6 * SS
        px, py = x + ca * pts[:, 0] - sa * pts[:, 1], y + sa * pts[:, 0] + ca * pts[:, 1]; x0, x1, y0, y1 = int(max(0, px.min() - m)), int(min(s.w, px.max() + m)), int(max(0, py.min() - m)), int(min(s.h, py.max() + m))
        if x1 - x0 < 2 or y1 - y0 < 2: return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype('f4'); dx, dy = xx - x, yy - y; u = (dx * ca + dy * sa) / L; v = -dx * sa + dy * ca - bend * L * u * np.abs(u)
        def width(uu):
            up = np.clip(uu, 0, 1); rise = .22 + .78 * np.clip(up / .16, 0, 1) ** .6; end = np.power(np.maximum(1 - np.power(np.clip((up - full) / (1 - full), 0, 1), tip), 0), .62); return W * rise * end
        w = width(u); av = np.abs(v); half = np.where(v > 0, w * (1 - lead), w * lead); b = u * L - av * cot
        n1 = r.standard_normal(220); q = np.clip(b / L * 150 + 44, 0, 218.9); i0 = q.astype('i4'); f = q - i0; nb = n1[i0] * (1 - f) + n1[i0 + 1] * f
        n2 = r.standard_normal(24); q2 = np.clip(b / L * 12 + 5, 0, 22.9); j0 = q2.astype('i4'); f2 = q2 - j0; nc = n2[j0] * (1 - f2) + n2[j0 + 1] * f2
        half = half * (1 - fray * np.clip(nb, -.3, 2.5) * step(.1, .6, u) - fray * 1.2 * lump * np.clip(nc - .7, 0, 2)); rel = av / np.maximum(half, .3)
        al = np.clip(half - av + .5, 0, 1) * np.clip((u * L) + .5, 0, 1) * np.clip((1 - u) * L + .5, 0, 1)
        for _ in range(split):                  # places where the barbs have come apart
            bj = r.uniform(.15, .95) * L; dep = r.uniform(.35, 1.); gp = r.uniform(.04, .30) * min(W, L * .14); sd = 1 if r.random() < .6 else -1
            al = np.where((v * sd > 0) & (np.abs(b - bj) < gp * np.clip((rel - (1 - dep)) / dep, 0, 1) * 1.4), 0, al)
        if broken:                              # the end is gone, only the shaft goes on
            cut = 1 - broken + .05 * nc + .03 * nb; al = np.where(u > cut, 0, al)
        if bare: al = np.where(u < bare + .04 * nb, 0, al)
        sw = max(1., W * .035); sh = np.clip(sw * (1.15 - np.clip(u, 0, 1)) + .5 - av, 0, 1) * (u > 0) * (u < (1 if not broken else 1 - broken * r.uniform(.2, .8))); al2 = np.maximum(al, sh * (shaft > 0)) * alpha
        if al2.max() <= 0: return
        sl = (slice(y0, y1), slice(x0, x1)); base = own if own is not None else (s.lit[sl] if s.lit is not None else .5)
        if own is None:                         # half from its own root, half from the body right under it: the big form stays the boss
            cy, cx = int(np.clip(y + sa * L * .35, 0, s.h - 1)), int(np.clip(x + ca * L * .35, 0, s.w - 1)); base = base * .55 + .45 * (s.lit[cy, cx] if s.lit is not None else .5)
        face = -(LIGHT[0] * -sa + LIGHT[1] * ca)  # which half of the vane looks at the light
        t = base * gain * (1 - root * np.exp(-np.clip(u, 0, 1) / .22)) * (1 + .22 * -face * np.sign(v) * np.clip(rel, 0, 1)) + streak * nb * base * 1.4 + (along * n1[np.clip((v / W * 34 + 70), 0, 138).astype('i4')] * base if along else 0) + edge * step(.72, 1, rel) * base * 2 + add
        t = np.where(sh > .3, t * (1 + shaft * 2.2) + shaft * .25 * base, t); t = np.where((sh <= .3) & (av < sw * 2.6) & (v > 0), t * .82, t); t = np.clip(t, floor, limit)
        if shade:                               # the shadow it throws on what lies under it
            o = 2.2 * SS + W * .05; v2 = v - o; u2 = u - o / L * .6; w2 = width(u2); sm = np.clip((np.where(v2 > 0, w2 * (1 - lead), w2 * lead) - np.abs(v2)) / (2.5 * SS) + .5, 0, 1) * np.clip((1 - u2) * L / (4 * SS), 0, 1) * (u2 > 0); s.T[sl] *= 1 - shade * alpha * sm * (1 - lose * step(.35, .75, s.T[sl]))
        s.over(*sl, t, al2, NAMES.index(mat))

    # A line of a brush: swells, thins out, breaks where the brush is dry.
    def stroke(s, pts, width, tone=.05, a=1., mat='feather', dry=.35, seed=0, ends=(.0, .0), swell=.35, onbody=False):
        c, t = even(spline(np.asarray(pts, 'f4')[:, :2] * SS, 12), max(.7, width * SS * .22)); r = rng(seed); k = len(c); n = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, 12), r.standard_normal(12))
        tp = np.clip(np.minimum(t / swell + ends[0], (1 - t) / swell + ends[1]), 0, 1) ** .8 * (1 + .25 * n); R = np.maximum(width * SS * .5 * tp, .25); m = R.max() + 2
        x0, y0 = int(max(0, c[:, 0].min() - m)), int(max(0, c[:, 1].min() - m)); x1, y1 = int(min(s.w, c[:, 0].max() + m)), int(min(s.h, c[:, 1].max() + m))
        if x1 <= x0 or y1 <= y0: return
        al = np.zeros((y1 - y0, x1 - x0), 'f4')
        for (cx, cy), q, nn in zip(c, R, n):
            a0, a1, b0, b1 = int(max(x0, cx - q - 1)), int(min(x1, cx + q + 2)), int(max(y0, cy - q - 1)), int(min(y1, cy + q + 2))
            if a1 <= a0 or b1 <= b0: continue
            yy, xx = np.ogrid[b0:b1, a0:a1]; sl = (slice(b0 - y0, b1 - y0), slice(a0 - x0, a1 - x0)); al[sl] = np.maximum(al[sl], np.clip(q - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) + .5, 0, 1))
        if dry: al *= step(-1.1 + dry, -.6 + dry * 1.6, noise(y1 - y0, x1 - x0, 5 * SS, seed + 7, 2) + .4)
        sl = (slice(y0, y1), slice(x0, x1)); al = al * a
        if onbody: al = al * s.A[sl]
        s.over(*sl, np.full_like(al, tone), al, NAMES.index(mat))

    # Many thin hairs or bristles at once. list of (points, width, tone)
    def hairs(s, items, mat='feather', a=1., takelight=False):
        by = {}
        for pts, w, t in items: by.setdefault(round(float(t) * 24) / 24, []).append((pts, w))
        for t, lot in sorted(by.items()):
            im = Image.new('L', (s.w, s.h)); d = ImageDraw.Draw(im)
            for pts, w in lot:
                c = spline(np.asarray(pts, 'f4')[:, :2] * SS, 6); k = len(c)
                for i in range(k - 1): d.line([tuple(map(float, c[i])), tuple(map(float, c[i + 1]))], fill=255, width=max(1, int(round(w * SS * (1 - .85 * i / k)))))
            al = nd.gaussian_filter(np.asarray(im, 'f4') / 255, .45) * a; tone = np.full((s.h, s.w), t, 'f4') if not takelight else np.clip(s.lit * t * 1.6, .03, 1); s.over(slice(None), slice(None), tone, al, NAMES.index(mat))

    # A flame: tongues that lean and part, pale in the middle, dark orange where it ends. x, y is where it stands
    def flame(s, x, y, w, h, seed=0, lean=0., tongues=3, a=1.):
        r = rng(seed); X, Y, m = x * SS, y * SS, (max(w * 1.6, abs(lean) * h + w * 1.4)) * SS; x0, x1, y0, y1 = int(max(0, X - m)), int(min(s.w, X + m)), int(max(0, Y - h * SS * 1.15)), int(min(s.h, Y + w * .5 * SS)); yy, xx = np.mgrid[y0:y1, x0:x1].astype('f4'); f = np.full(xx.shape, -1., 'f4'); n = noise(y1 - y0, x1 - x0, w * .5 * SS, seed + 3, 2, .8, 1.8)
        for k in range(tongues):
            o, hh, ww, ph = (0, 1., 1., r.uniform(0, 6)) if k == 0 else (r.uniform(-.55, .55), r.uniform(.45, .8), r.uniform(.45, .7), r.uniform(0, 6)); v = (Y - yy) / (h * hh * SS); cx = X + (o * w * (1 - .3 * v) + lean * h * v * v * 1.0 + np.sin(v * 5 + ph) * w * .16 * v) * SS
            half = w * ww * SS * np.where(v < .22, np.sqrt(np.clip(1 - ((.22 - v) / .42) ** 2, 0, 1)), np.clip(1 - (v - .22) / .78, 0, 1) ** 1.25); f = np.maximum(f, 1 - np.abs(xx - cx) / np.maximum(half, .1) + .22 * n * np.clip(v + .1, 0, 1)) if k == 0 else np.maximum(f, np.where(half > .5, 1 - np.abs(xx - cx) / np.maximum(half, .1), -1))
        v = (Y - yy) / (h * SS); al = step(.0, .10, f) * a; t = .42 + .56 * step(.02, .85, f) * np.clip(1.25 - 1.0 * v, .25, 1); s.over(slice(y0, y1), slice(x0, x1), np.clip(t, .3, 1), al, NAMES.index('fire'))

    # A body that burns: tongues torn off its own edge by the wind. No drops, no carrots: the length of a tongue is noise across the wind
    def burn(s, mask, ang, length, seed=0, wide=16, a=1., hot=(.40, .96)):
        q = 2; m = mask[::q, ::q].astype('f4'); h, w = m.shape; dx, dy = np.cos(ang), np.sin(ang); yy, xx = np.mgrid[0:h, 0:w].astype('f4'); k = SS / q; L = length * k; age = np.where(m > .5, 0., 1e6).astype('f4'); wob = noise(h, w, 34 * k, seed + 2, 2); w2 = noise(h, w, 16 * k, seed + 3, 1)
        for d in np.arange(1.5, L, 1.5):
            sw = d / L; c = np.clip(yy - dy * d + dx * wob * 13 * k * sw, 0, h - 1).astype('i4'), np.clip(xx - dx * d - dy * wob * 13 * k * sw, 0, w - 1).astype('i4'); age = np.where((age > 1e5) & (m[c] > .5), d, age)
        u, v = xx * dx + yy * dy, -xx * dy + yy * dx; src = noise(512, 512, 8, seed, 3); f = lambda cu, cv, o: nd.map_coordinates(src, [(v + wob * 7 * k + w2 * 1.1 * k) * 8 / (cv * k) % 511, (u + o) * 8 / (cu * k) % 511], order=1, mode='wrap')
        n = .5 + .30 * f(length * 2.6, wide, 0) + .16 * f(length * 1.2, wide * .42, 300); fr = age / L; f_ = np.clip(n, .02, 1.1) - fr; al = step(0, .07, f_) * (age < 1e5) * a; t = lerp(hot[0], hot[1], step(-.05, .80, f_ - .30 * fr)) + .05 * f(length * .8, wide * .5, 90)
        up = lambda z: np.asarray(Image.fromarray(z.astype('f4')).resize((s.w, s.h), Image.BILINEAR)); s.over(slice(None), slice(None), np.clip(up(t), .28, 1), np.clip(up(al), 0, 1), NAMES.index('fire'))

    # The fire lights what is near it: strongest beside it, nothing far away, and only what is not black takes it
    def warm(s, x, y, reach, amount=.8, air=.25, color='#ff8a2a'):
        yy, xx = np.mgrid[0:s.h, 0:s.w].astype('f4'); d = np.hypot(xx - x * SS, yy - y * SS) / (reach * SS); q = np.exp(-d * d * 2.2) * amount; air = air * np.clip(np.minimum(np.minimum(xx, s.w - xx), np.minimum(yy, s.h - yy)) / (70 * SS), 0, 1); s.G += (np.where(s.A > .5, q * np.clip(s.T * 2.2 + .06, 0, 1), q * air) * (s.M != NAMES.index('fire')))[..., None] * hexc(color)

    def glow(s, mask, color, amount=1., blur=0.):
        g = nd.gaussian_filter(mask, blur * SS) if blur else mask; s.G += g[..., None] * hexc(color) * amount

    # Torn edge: the whole sheet is pushed about by a few dots, so that no outline is ever clean.
    def finish(s, tear=1.0, grain=.04, unify=.4, cut=None):
        T, A, M, G = s.T, s.A, s.M, s.G; h, w = T.shape
        T = np.clip(T + grain * noise(h, w, 1.6 * SS, s.seed + 5, 2) * step(.30, .62, T) + grain * .5 * noise(h, w, 9 * SS, s.seed + 6, 2) * step(.25, .5, T), 0, 1)
        if unify: lev = np.array([.04, .12, .24, .40, .58, .74, .88]); mids = (lev[1:] + lev[:-1]) / 2; q = np.full_like(T, lev[0]); n = .02 * noise(h, w, 5 * SS, s.seed + 9, 2)
        if unify:
            for a, b, m in zip(lev[:-1], lev[1:], mids): q += (b - a) * step(m - .035, m + .035, T + n)
            T = lerp(T, q, unify)
        yy, xx = np.mgrid[0:h, 0:w].astype('f4'); jx = tear * SS * (.4 * noise(h, w, 7 * SS, s.seed + 1, 2) + .7 * noise(h, w, 60 * SS, s.seed + 2, 2)); jy = tear * SS * (.4 * noise(h, w, 7 * SS, s.seed + 3, 2) + .7 * noise(h, w, 60 * SS, s.seed + 4, 2))
        cy, cx = yy + jy, xx + jx; iy, ix = np.clip(cy, 0, h - 1).round().astype('i4'), np.clip(cx, 0, w - 1).round().astype('i4')
        T2, A2 = nd.map_coordinates(T, [cy, cx], order=1, mode='nearest'), nd.map_coordinates(A, [cy, cx], order=1, mode='constant'); col = _lut[M[iy, ix], np.clip(T2 * 511, 0, 511).astype('i4')]
        g = np.clip(G[iy, ix], 0, 1); col = 1 - (1 - col) * (1 - g); out = np.dstack([col * A2[..., None] + g * (1 - A2[..., None]), A2]); H, W = int(s.H), int(s.W); return np.clip(np.stack([np.asarray(Image.fromarray(out[..., k]).resize((W, H), Image.LANCZOS)) for k in range(4)], -1), 0, 1)

# --- the picture round it -------------------------------------------------------------------------------------
def ash(W, H, seed=3, lo=.30, hi=.38, light=(.62, .30), warm=.0):
    """Air full of ash: smooth, 30 to 38 bright, a little lighter where the light of the room comes from."""
    yy, xx = np.mgrid[0:H, 0:W].astype('f4'); d = np.hypot((xx / W - light[0]) * 1.2, yy / H - light[1]); t = lerp(hi, lo, step(.0, .85, d)) + .012 * noise(H, W, W * .35, seed, 2, 1.6, .7)
    a, b, c = hexc('#4A4C50'), hexc('#626261'), hexc('#767470'); k = np.clip((t - .30) / .09, 0, 1.6)[..., None]; col = np.where(k < 1, a + (b - a) * k, b + (c - b) * (k - 1)); return col

def lay(bg, img, x=0, y=0, k=1., dim=1.):       # premultiplied over
    if k != 1: im = [Image.fromarray(img[..., i]).resize((max(1, int(img.shape[1] * k)), max(1, int(img.shape[0] * k))), Image.LANCZOS) for i in range(4)]; img = np.clip(np.stack([np.asarray(i) for i in im], -1), 0, 1)
    h, w = img.shape[:2]; H, W = bg.shape[:2]; x, y = int(round(x)), int(round(y)); a0, b0 = max(0, -x), max(0, -y); a1, b1 = min(w, W - x), min(h, H - y)
    if a1 <= a0 or b1 <= b0: return bg
    p = img[b0:b1, a0:a1]; sl = (slice(y + b0, y + b1), slice(x + a0, x + a1)); bg[sl] = bg[sl] * (1 - p[..., 3:4]) + p[..., :3] * dim; return bg

def floor(bg, y, seed=4, edge=.55, x0=0, x1=None, thick=3.2, depth=None):
    """Black quiet ground with a worn, broken, lit edge."""
    H, W = bg.shape[:2]; x1 = W if x1 is None else x1; n = noise(1, W, 60, seed, 4)[0] * 3 + noise(1, W, 9, seed + 1, 2)[0] * 1.1; top = y + n; yy = np.arange(H)[:, None]; m = np.clip(yy - top[None, :], 0, 1); m[:, :x0] = 0; m[:, x1:] = 0
    if depth: m = m * np.clip(y + depth + noise(1, W, 40, seed + 5, 4)[0][None, :] * depth * .25 - yy, 0, 1)
    d = yy - top[None, :]; k = step(-.6, .5, noise(1, W, 34, seed + 2, 3)[0]) * thick + .8; e = np.clip(1 - d / k[None, :], 0, 1) * m * step(-1.0, -.2, noise(H, W, 7, seed + 3, 2)); t = .035 + (edge - .035) * e + .05 * np.exp(-np.clip(d, 0, None) / 26) * step(-.2, 1, noise(H, W, 22, seed + 6, 3, 2., .6))
    col = _lut[NAMES.index('stone'), np.clip(t * 511, 0, 511).astype('i4')]; return bg * (1 - m[..., None]) + col * m[..., None]

def save(rgb, path, quality=92):
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255 + .5).astype('u1')); im.save(path, **({'quality': quality} if path.lower().endswith('jpg') else {})); return im

def grey(rgb): return (rgb[..., 0] * .3 + rgb[..., 1] * .59 + rgb[..., 2] * .11)
