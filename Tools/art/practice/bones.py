# A real bird under the feathers. Measured in the lessons and in the footage (Docs/study/art_practice.md): the knee is hidden in the
# belly, what bends backward is the ankle; the back toe is straight; secondaries lie as a block on the wedge of primaries.
from brush import *
from PIL import ImageDraw

def at(c, t): i = int(np.clip(t, 0, 1) * (len(c) - 1)); return c[i]
def turn(a, d): return np.array([np.cos(a) * d, np.sin(a) * d])

# hip (inside the body), ankle, foot: where the leg meets the ground. face -1 looks left. up: how far the heel is lifted, 0 flat .. 1 on the claws
def leg(c, hip, ankle, foot, thick=1., face=-1, toe=120, claw=34, up=0., skin='skin', seed=0, z=0., thigh=1., knob=1., scutes=True, spread=1.):
    r = rng(seed); hip, ankle, foot = (np.array(v, 'f4') for v in (hip, ankle, foot)); T = thick
    mid = hip * .5 + ankle * .5 + np.array([face * -8 * T, 0]); c.tube([(*hip, 44 * T * thigh, z), (*(hip * .72 + ankle * .28 + np.array([face * -10 * T, 0])), 34 * T * thigh, z), (*mid, 21 * T * thigh ** .5, z), (*(hip * .15 + ankle * .85), 12 * T, z), (*ankle, 13 * T, z)], skin, k=10)
    n = foot - ankle; pad = foot + np.array([0, -15 * T]); s = c.tube([(*ankle, 14.5 * T * knob, z), (*(ankle + n * .10), 12.5 * T, z), (*(ankle + n * .35), 9.5 * T, z), (*(ankle + n * .70), 9 * T, z), (*(ankle + n * .90 + np.array([0, -4 * T])), 12 * T, z), (*pad, 14 * T, z)], skin, k=8)
    c.tube([(*(ankle + np.array([-face * 6 * T, -7 * T])), 9 * T * knob, z), (*(ankle + np.array([-face * 7 * T, 10 * T])), 7 * T * knob, z)], skin, k=8)   # heel bone
    if scutes: c.wrinkles(s, .06, .97, 8.5 * T, 1.5 * T, 1.5 * T, bow=.15, seed=seed + 1, reach=(.55, 1.), jitter=.5, shade=.35)
    # toes: far one, middle, near one, back one. The near one comes toward the eye: short and low on the picture
    for k, (a, l, dz) in enumerate([(-6, .92, -9), (2, 1.0, 2), (17 * spread, .72, 12)]):
        an = np.deg2rad(a + r.normal(0, 2)); L = toe * T * l; w = 8.6 * T * (1 - .06 * k); h0 = pad + np.array([0, 2 * T]); lift = up * L * .45; pts = [(*h0, w * 1.15, z + dz)]
        for j, (q, hgt, wd) in enumerate([(.22, 11, 1.05), (.42, 5, .84), (.58, 9, 1.0), (.76, 4, .78), (.92, 6.5, .92), (1., 3.5, .62)]):
            pts.append((h0[0] + face * L * q * np.cos(an), h0[1] + 12 * T * min(1, q * 3) + L * q * np.sin(an) * .55 - hgt * T * (1 - .35 * min(1, q)) + lift * (0 if q > .7 else q), w * wd, z + dz * (1 + q)))
        t = c.tube(pts, skin, k=5); c.wrinkles(t, .16, .97, 7.5 * T, 1.3 * T, 1.3 * T, bow=.2, seed=seed + 5 + k, reach=(.5, 1.), shade=.35)
        e = np.array(pts[-1][:2]); cl = claw * T * r.uniform(.8, 1.15); c.tube([(e[0] - face * 3 * T, e[1] - 2 * T, 5.6 * T, z + dz * 2), (e[0] + face * cl * .45, e[1] - 5 * T, 4.8 * T, z + dz * 2), (e[0] + face * cl * .85, e[1] + 1 * T, 2.8 * T, z + dz * 2), (e[0] + face * cl, e[1] + 6.5 * T, .8 * T, z + dz * 2)], 'iron', k=2, p=1.6)
    if up < .8:
        b = pad + np.array([-face * 6 * T, 0]); L = toe * T * .42; c.tube([(*b, 8 * T, z), (b[0] - face * L * .5, b[1] + 6 * T, 6.8 * T, z), (b[0] - face * L, b[1] + 9 * T, 6 * T, z)], skin, k=5); c.tube([(b[0] - face * L, b[1] + 8 * T, 5 * T, z), (b[0] - face * (L + claw * .6 * T), b[1] + 7 * T, 3.4 * T, z), (b[0] - face * (L + claw * T), b[1] + 14 * T, .8 * T, z)], 'iron', k=2, p=1.6)
    return s

def pit(c, x, y, rx, ry, depth, ang=0.):          # a hollow: eye socket, nostril, ear
    X, Y = x * SS, y * SS; m = max(rx, ry) * SS * 2.2; x0, x1, y0, y1 = int(max(0, X - m)), int(min(c.w, X + m)), int(max(0, Y - m)), int(min(c.h, Y + m)); yy, xx = np.mgrid[y0:y1, x0:x1].astype('f4'); dx, dy = xx - X, yy - Y; u, v = (dx * np.cos(ang) + dy * np.sin(ang)) / (rx * SS), (-dx * np.sin(ang) + dy * np.cos(ang)) / (ry * SS)
    c.z[y0:y1, x0:x1] -= depth * SS * np.exp(-(u * u + v * v) ** 1.4) * (c.z[y0:y1, x0:x1] > EMPTY / 2)

# A small old eye. The upper lid hangs over it and cuts it off; what is left is a slit with one glint
def eye(P, x, y, r, ang=0., face=-1, open=.6, glint=.8, tone=.045, mat='iron', iris=None):
    ca, sa = np.cos(ang), np.sin(ang); R = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca); X, Y = x * SS, y * SS; m = r * SS * 1.6; x0, x1, y0, y1 = int(X - m), int(X + m), int(Y - m), int(Y + m); yy, xx = np.mgrid[y0:y1, x0:x1].astype('f4'); dx, dy = (xx - X) / (r * SS), (yy - Y) / (r * SS); u, v = dx * ca + dy * sa, -dx * sa + dy * ca
    top = -open * .55 * (1 - .55 * u * u) - .10; a = np.clip((1 - np.hypot(u, v)) * r * SS + .5, 0, 1) * np.clip((v - top) * r * SS + .5, 0, 1); t = np.full_like(a, tone)
    if iris: d = np.hypot(u + face * .02, v - .05); t = np.where(d > .52, iris * (1 - .35 * step(.5, 1., d)) * (1 - .55 * step(.25, -.35, v)), t)
    P.over(slice(y0, y1), slice(x0, x1), t, a, NAMES.index(mat)); g = np.clip((.17 - np.hypot(u - .26 * -face * -1, v + .02)) * r * SS + .6, 0, 1) * (a > .3); P.over(slice(y0, y1), slice(x0, x1), np.full_like(a, glint), g, NAMES.index(mat))
    P.stroke([R(-1.35, .12), R(-.7, -open * .42 - .12), R(0, -open * .62 - .12), R(.75, -open * .4 - .1), R(1.35, .22)], r * .34, .03, .95, 'skin', dry=0, ends=(.3, .3))

# Feathers in a group along a line. Never regular: sizes run through a few levels, neighbours clump, some are missing, some broken
def group(P, line, n, L, W, ang, seed, miss=.08, broke=.08, wob=.08, clump=.10, bend=(0, .06), order=1, **kw):
    r = rng(seed); c = spline(np.asarray(line, 'f4'), 16); c, t = even(c, 1.); ks = np.linspace(0, 1, n) + r.normal(0, .28 / max(n, 1), n); wave = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, max(3, n // 3)), r.normal(0, 1, max(3, n // 3))); lot = list(range(n))[::order]
    f = lambda v, q: np.interp(q, np.linspace(0, 1, len(v)), v) if isinstance(v, (list, tuple)) else v
    for i in lot:
        if r.random() < miss: continue
        q = float(np.clip(ks[i], 0, 1)); p = at(c, q); a = f(ang, q) + wave[i] * clump + r.normal(0, wob); l = f(L, q) * r.choice([.72, .9, 1., 1.06, 1.18], p=[.12, .25, .3, .23, .10]); w = f(W, q) * r.uniform(.78, 1.2); k = dict(kw); k['gain'] = f(kw.get('gain', 1.), q) * r.choice([.62, .9, 1., 1.1], p=[.16, .3, .34, .2]); k['shade'] = kw.get('shade', .6) * r.choice([.35, .8, 1.25], p=[.35, .4, .25])
        P.feather(p[0] + r.normal(0, W0(w)), p[1] + r.normal(0, W0(w)), a, l, w, bend=r.normal(*bend), seed=int(r.integers(1e6)), broken=(r.uniform(.12, .45) if r.random() < broke else 0.), split=int(r.integers(0, 4)), **k)
def W0(w): return w * .10

# down, pin feathers, dirty hairs along a line or inside a box
def fuzz(P, pts, n, length, seed, ang=0., spread=.6, width=1.1, tone=.6, mat='feather', jit=6, a=.9):
    r = rng(seed); c, t = even(spline(np.asarray(pts, 'f4')[:, :2], 14), 1.); its = []
    for _ in range(n):
        p = c[int(r.integers(len(c)))] + r.normal(0, jit, 2); an = ang + r.normal(0, spread); l = length * r.uniform(.4, 1.3); b = r.normal(0, .5); lit = P.lit[int(np.clip(p[1] * SS, 0, P.h - 1)), int(np.clip(p[0] * SS, 0, P.w - 1))] if P.lit is not None else .5
        q = p + turn(an, l * .5); e = q + turn(an + b, l * .5); its.append(([p, q, e], width * r.uniform(.6, 1.3), float(np.clip(tone * (.35 + lit), .04, .95))))
    P.hairs(its, mat, a)

# The kinds of feather. Flight: long, stiff, the shaft far to one side. Covert: short, no shaft to be seen, melts into the light. Lance: thin, from the collar
FLIGHT = dict(lead=.27, full=.74, tip=2.2, cot=1.5, shaft=.12, streak=.035, edge=.05, fray=.015, lump=.4, root=.55, shade=.75, lose=.3)
COVERT = dict(lead=.46, full=.42, tip=1.9, cot=2.8, shaft=0., streak=.05, edge=.03, fray=.035, root=.45, shade=.55, lose=.85, along=.05)
LANCE = dict(lead=.5, full=.22, tip=1.15, cot=3.2, shaft=0., streak=.06, edge=.0, fray=.04, root=.4, shade=.5, lose=.7, along=.07)

def xf(pts, o, a, k=1.):                          # a head is drawn lying flat, looking left, and then put where the neck ends
    ca, sa = np.cos(a), np.sin(a); return [(o[0] + k * (p[0] * ca - p[1] * sa), o[1] + k * (p[0] * sa + p[1] * ca), *[v * k for v in p[2:3]], *p[3:]) for p in pts]

def dust(c, amount=.25, seed=0, steep=.55):       # ash that has settled on whatever looks up. Who carries it has not moved for a long time
    n = noise(c.h, c.w, 26 * SS, c.seed * 3 + seed, 3); up = step(steep, 1., -c.n[1] + .18 * n); c.tone = np.clip(c.tone + amount * up * (1 - c.cast * .7), 0, 1); return c.tone

def scene(im, w, h, gy=930, light=(.25, .2)):
    return lay(floor(ash(w, h, light=light), gy), im)

def sticks(P, items, seed, gain=1., mat='iron', pit_=.35, amb=.05, lines=2., dust_=0.):      # thin iron: (points, radius, z). Eaten at the edge, thicker here, thinner there
    c = Clay(P.W, P.H, seed); r = rng(seed)
    for pts, rad, z in items:
        q = spline(np.asarray([p[:2] for p in pts], 'f4'), 8); q = np.vstack([q[:-1][::max(1, len(q) // 9)], q[-1:]]); c.tube([(x + r.normal(0, 1.2), y + r.normal(0, 1.2), rad * r.uniform(.72, 1.15), z) for x, y in q], mat, k=0, rough=.9)
    c.bump(pit_, 12, 3, mat); c.bump(pit_ * .35, 3, 4, mat); c.light(amb=amb, bounce=.03, back=.10, reach=70); c.painted(brush=.12, long=14)
    if dust_: dust(c, dust_)
    if lines: c.lines(width=lines, far=6)
    P.clay(c, gain); return c

# Cracks: they start at one place, run outward in short straight steps, fork, and get thinner the farther they are from where they began.
# Where a crack meets an older one it stops, and so plates come into being. Returns cover and heat on the sheet of P
def net(P, inside, o, seed, n=7, reach=200, width=5., fork=.20, stepl=(9, 20), dirs=None, stop=1.):
    r = rng(seed); S = SS; im = Image.new('L', (P.w, P.h), 0); d = ImageDraw.Draw(im); occ = np.zeros((P.h // 8 + 2, P.w // 8 + 2), 'i4'); q = []; k = 0
    for i in range(n): q.append((np.array(o, 'f4') + r.normal(0, 5, 2), (dirs[i] if dirs else i / n * 6.283 + r.normal(0, .25)), 0., width * r.uniform(.6, 1.1), i + 1))
    while q and k < 900:
        p, a, far, w, me = q.pop(0); k += 1; l = r.uniform(*stepl); b = p + turn(a, l); y, x = int(b[1] * S), int(b[0] * S)
        if not (0 <= y < P.h and 0 <= x < P.w) or inside[y, x] < .5: continue
        w2 = max(.5, w * r.uniform(.80, .97) * (1 - .5 * l / reach)); m = (p + b) / 2 + r.normal(0, l * .10, 2)
        for u, v, z in ((p, m, w), (m, b, (w + w2) / 2)): dd = v - u; nn = np.array([-dd[1], dd[0]]) / (np.hypot(*dd) + 1e-6); d.polygon([tuple(map(float, c * S)) for c in (u - nn * z / 2, u + nn * z / 2, v + nn * w2 / 2, v - nn * w2 / 2)], fill=255)
        cell = (y // 8, x // 8); hit = occ[cell] not in (0, me); occ[cell] = me; far += l
        if (hit and r.random() < stop) or far > reach * r.uniform(.55, 1.1): continue
        q.append((b, a + r.normal(0, .42), far, w2, me))
        if r.random() < fork: q.append((b, a + r.choice([-1, 1]) * r.uniform(.7, 1.25), far, w2 * .72, 100 + k))
    a = nd.gaussian_filter(np.asarray(im, 'f4') / 255, .5); core = nd.distance_transform_edt(a > .5) / S; return a * inside, core
