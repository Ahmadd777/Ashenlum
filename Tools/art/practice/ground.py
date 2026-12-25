# The rock itself: one picture of stone that repeats both ways, and the edges where stone ends (floor, wall, roof) for five regions.
#   py -3 ground.py rock out.png          py -3 ground.py edges outfolder
# Layout of an edge sheet, as TerrainSkin reads it: 1024 x 768, 64 dots a unit, three rows of 256, the line of the ground 96 dots below the top of its row.
import sys, os
from props import *
from scipy.spatial import cKDTree

def wave(n, size, seed, octaves=3, stretch=1.):                # noise that goes on over the border
    r = np.random.default_rng(seed); out = np.zeros((n, n), 'f4'); amp = 1.
    for o in range(octaves): s = max(size / 2 ** o, .6); a = nd.gaussian_filter(r.normal(0, 1, (n, n)).astype('f4'), (s, s * stretch), mode='wrap'); out += amp * a / a.std(); amp *= .55
    return out / out.std()
def cells(n, step_, seed, flat, wx, wy):                       # broken plates, wider than high, over the border too
    r = np.random.default_rng(seed); k = max(2, int(round(n / step_))); ky = int(round(k * flat)); p = np.array([((i + r.uniform(.08, .92)) * n / k, (j + r.uniform(.08, .92)) * n / ky) for j in range(ky) for i in range(k)], 'f4'); m = len(p)
    q = np.concatenate([p + [dx * n, dy * n] for dx in (-1, 0, 1) for dy in (-1, 0, 1)]); yy, xx = np.mgrid[0:n, 0:n].astype('f4'); s = np.array([1, flat], 'f4'); d, i = cKDTree(q * s).query(np.dstack([xx + wx, yy + wy]).reshape(-1, 2) * s, k=2, workers=-1)
    i0 = i[:, 0].reshape(n, n); return i0 % m, q[i0], (d[:, 1] - d[:, 0]).reshape(n, n).astype('f4'), m

def rock(n=2048):
    r = np.random.default_rng(4); yy, xx = np.mgrid[0:n, 0:n].astype('f4'); wx, wy = 26 * wave(n, 60, 1), 26 * wave(n, 60, 2); z = 30 * wave(n, 170, 3, 2, 1.8); lines = np.zeros((n, n), 'f4')
    for size, flat, tilt, crack, some, seed in ((330, 1.7, .36, 1., 1., 5), (120, 1.5, .38, .75, .55, 6), (46, 1.3, .30, .45, .30, 7)):
        ids, at, edge, m = cells(n, size, seed, flat, wx * size / 330, wy * size / 330); on = r.random(m) < some; t = r.normal(0, tilt, (m, 2)) * on[:, None]; z += ((xx - at[..., 0]) * t[ids, 0] + (yy - at[..., 1]) * t[ids, 1]).astype('f4') * .5
        w = 2.6 * crack * np.clip(1.1 + .9 * wave(n, 50, seed + 20, 2), 0, 2.6); lines = np.maximum(lines, np.exp(-(edge / (w + .3)) ** 2) * np.clip(w, 0, 1) * crack * on[ids])
    z += 3.0 * wave(n, 9, 8) + 1.1 * wave(n, 2.2, 9, 2); g = [(np.roll(z, -1, a) - np.roll(z, 1, a)) / 2 for a in (0, 1)]; nz = 1 / np.sqrt(1 + (g[0] ** 2 + g[1] ** 2) * .55)
    lit = np.clip((-g[1] * -.50 + g[0] * .62) * .74 * nz + .62 * nz, 0, 1.3)          # the lamp stands high on the left, as over everything else
    dry = wave(n, 1.5, 11, 1, 9.) * .5 + wave(n, 1.2, 12, 1, 1.) * .3; big = wave(n, 150, 13, 2); v = .30 + .72 * lit + .030 * dry + .045 * big; v = v * (1 - .62 * lines); v = (v - v.mean()) / v.std() * .115 + .80
    return np.dstack([np.clip(v * c, .12, 1) for c in (1., .995, .99)])

W0, PAD = 1024, 96
def row(kind, seed):                                            # the shapes are drawn again one length further on, only the grain is faded over
    t = T(W0 + PAD, 256, seed, 2); r = t.r; L = 96.
    def rep(f):
        for d in (0, W0, -W0): f(d)
    if kind == 'floor':
        for i in range(30):                                      # what hangs from the turf: roots, and stone that wants to fall
            x = r.uniform(0, W0); l = r.uniform(24, 96) * (1.3 if i % 7 == 0 else .8); R = r.uniform(3, 7); a, b = r.normal(0, 7, 2); rep(lambda d: t.tube([(x + d, L + 16, R, -10), (x + d + a * .5, L + 24 + l * .5, R * .62, -10), (x + d + a + b, L + 28 + l, .5, -10)], 'rust', 2))
        for i in range(17):
            x = (i + r.uniform(.2, .8)) / 17 * W0; w = r.uniform(24, 46); l = r.uniform(24, 84); s_ = r.normal(0, 8); poly = [(x - w, L + 12), (x + w, L + 12), (x + w * .62, L + 26 + l * .35), (x + s_ + w * .16, L + 30 + l), (x + s_ - w * .12, L + 26 + l * .9), (x - w * .66, L + 24 + l * .3)]; rep(lambda d: t.blob([(p + d, q) for p, q in poly], 14, 13, 'stone', z=-4, smooth=False))
        x = -20.
        while x < W0 - 30:
            w = min(r.uniform(56, 150), W0 - 20 - x); hh = r.uniform(26, 44); n = max(3, int(w // 26)); low = [(x + w - w * (j + .5) / n, L + hh + r.uniform(-7, 8)) for j in range(n)]; poly = [(x - 2, L + 4), (x + 5, L + .5), (x + w - 5, L + r.uniform(0, 1.2)), (x + w + 2, L + 5), (x + w, L + hh * .6), *low, (x, L + hh * .6)]; z = r.uniform(0, 7); rep(lambda d: t.blob([(p + d, q) for p, q in poly], 17, 11, 'stone', z=z, smooth=False)); x += w - 1
    elif kind == 'wall':
        x = -16.
        while x < W0 - 24: w = min(r.uniform(34, 118), W0 - 16 - x); hh = r.uniform(20, 58); o = r.uniform(-5, 4); poly = [(x - 2, L + 6 + o), (x + 8, L + o), (x + w * .6, L + o + r.uniform(-3, 3)), (x + w - 4, L + o + 2), (x + w + 2, L + 9), (x + w * .9, L + hh * .8), (x + w * .5, L + hh), (x + w * .12, L + hh * .7)]; z = r.uniform(0, 12); rep(lambda d: t.blob([(p + d, q) for p, q in poly], 18, 12, 'stone', z=z, smooth=False)); x += w - 2
    else:
        for i in range(46): x = r.uniform(0, W0); l = r.uniform(10, 40) * (2.0 if i % 9 == 0 else 1); R = r.uniform(4, 9); a = r.normal(0, 5); stone_ = i % 3; rep(lambda d: t.tube([(x + d, L + 10, R * (1.3 if stone_ else .7), 2), (x + d + a * .4, L - l * .45, R * (.6 if stone_ else .4), 2), (x + d + a, L - l, .4, 2)], 'stone' if stone_ else 'rust', 3))
        x = -16.
        while x < W0 - 24: w = min(r.uniform(50, 130), W0 - 16 - x); hh = r.uniform(26, 46); poly = [(x - 2, L + 3), (x + w * .3, L - r.uniform(1, 9)), (x + w * .7, L - r.uniform(0, 7)), (x + w + 2, L + 3), (x + w * .8, L + hh), (x + w * .3, L + hh * .8)]; z = r.uniform(0, 7); rep(lambda d: t.blob([(p + d, q) for p, q in poly], 16, 12, 'stone', z=z, smooth=False)); x += w - 2
    t.faces(30, .24, 1, .12, .8); t.faces(10, .20, 2, .2, .4); blades = [(r.uniform(0, W0), r.uniform(8, 30), r.normal(0, 7), r.uniform(1.4, 2.6), r.uniform(.2, .75)) for _ in range(210)]; clump = np.interp(np.arange(W0), np.linspace(0, W0, 23), [*(q := r.random(22)), q[0]])
    def turf(P):
        if kind == 'floor':
            for x, l, a, w, tone in blades:
                if clump[int(x)] > .45 + .3 * r.random(): rep(lambda d: P.stroke([((x + d) * 2, (L + 4) * 2), ((x + d + a * .3) * 2, (L - l * .5) * 2), ((x + d + a) * 2, (L - l) * 2)], w * 2, tone, 1., 'cloth', dry=0, ends=(1, 0), swell=.8))
            xs = np.linspace(-20, W0 + PAD + 20, 90); P.stroke([(x * 2, (L + 2.2 + .9 * np.sin(x * 2 * np.pi * 9 / W0)) * 2) for x in xs], 11, .86, .95, 'stone', dry=.35, ends=(1, 1))
        rim(P, {'floor': .35, 'wall': .16, 'roof': .10}[kind])
    a = np.array(t.end({'floor': .86, 'wall': .62, 'roof': .42}[kind], amb={'floor': .12, 'wall': .20, 'roof': .20}[kind], after=turf, tear=.6)); a = np.dstack([np.asarray(Image.fromarray(a[..., q].astype('f4')).resize((W0 + PAD, 256), Image.LANCZOS)) for q in range(4)]); a = np.clip(a, 0, 1)
    f = np.linspace(0, 1, PAD, dtype='f4')[None, :, None]; out = a[:, :W0].copy(); out[:, :PAD] = a[:, :PAD] * f + a[:, W0:] * (1 - f); yy = np.arange(256, dtype='f4')[:, None, None]
    return out * np.clip((250 - yy) / 40, 0, 1) if kind != 'floor' else out * np.clip((254 - yy) / 26, 0, 1)
HUES = dict(Edges=((.78, 1., .86), (.80, 1., .80)), EdgesFrost=((.88, .98, 1.06), (.96, 1., 1.04)), EdgesAsh=((1.08, .86, .76), (1., .60, .30)), EdgesInk=((.96, .93, 1.10), (1., .97, 1.06)), EdgesSilver=((.88, 1., 1.04), (.94, 1., 1.02)))      # the stone, and what catches the light
if __name__ == '__main__':
    if sys.argv[1] == 'rock': Image.fromarray((rock() * 255).astype('u1')).save(sys.argv[2])
    else:
        from concurrent.futures import ProcessPoolExecutor as Ex
        with Ex(3) as ex: rows = list(ex.map(row, ('floor', 'wall', 'roof'), (3, 4, 5)))
        a = np.concatenate(rows); al = np.maximum(a[..., 3:], 1e-3); c = a[..., :3] / al; k = step(.45, .85, c.mean(-1))[..., None]
        for name, (body, top) in HUES.items(): v = c * (np.array(body, 'f4') * (1 - k) + np.array(top, 'f4') * k); png(np.dstack([np.clip(v, 0, 1) * a[..., 3:], a[..., 3:]]), os.path.join(sys.argv[2], name + '.png'))
