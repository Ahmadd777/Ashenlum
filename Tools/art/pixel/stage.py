# A room drawn as a PLACE, not as a shape with grass on it (Docs/study/pixel_gap.md 6). Everything gets a material and a tone between 0 and 1;
# the light of the room is one field over all of it, and only then each dot gets one of its material's eight colours. So a fire really lights the stones.
#   the floor is a walking surface seen a little from above, one lit edge, faces of blocks, then dark
#   columns, arches and bricks have the size of the hero (36 dots); black uneven things grow in from the edges
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
C = lambda s: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()], 'f4')
MAT = dict(
    wall=C('08090e 10131a 191f27 252d35 353f45 4b5557 68706a 8d9282'), slab=C('0b0b10 17171c 25262a 38393a 504f4b 6e6a5e 918a74 b9ae8c'), root=C('07070c 0f0f16 191820 26242b 37333a 4d484a 6a625c 8d8474'),
    cloth=C('0d060a 1c0a10 330f17 4d1720 6b232a 8a3533 a84e42 c47358'), iron=C('06070b 0d0f15 161a22 222831 333b44 4c555b 6e7773 9aa093'), front=C('05060a 05060a 07080d 0b0d13 12151c 1b2027 293037 3a4347'))
NAMES = list(MAT); TAB = np.array([MAT[k] for k in NAMES]); WARM = np.array([1.16, .98, .74], 'f4')
class Stage:
    def __init__(s, w, h, seed=5, ox=0, oy=0): s.w, s.h, s.ox, s.oy = w, h, ox, oy; s.k = np.full((h, w), -1, 'i2'); s.t = np.zeros((h, w), 'f4'); s.r = np.random.default_rng(seed); s.yy, s.xx = np.mgrid[-oy:h - oy, -ox:w - ox]; s.n = {}
    def noise(s, k, o=2, seed=0):
        if (k, o, seed) not in s.n:
            r = np.random.default_rng(seed + k * 7); a = np.zeros((s.h, s.w)); t = 0; q = k; g = 1.
            for _ in range(o): z = r.random((s.h // q + 3, s.w // q + 3)); a += g * nd.zoom(z, q, order=1)[:s.h, :s.w]; t += g; g *= .5; q = max(2, q // 2)
            a /= t; s.n[k, o, seed] = (a - a.min()) / np.ptp(a)
        return s.n[k, o, seed]
    def poly(s, pts): im = Image.new('1', (s.w, s.h)); ImageDraw.Draw(im).polygon([(float(x) + s.ox, float(y) + s.oy) for x, y in pts], fill=1); return np.asarray(im).copy()
    def box(s, x0, y0, x1, y1): m = np.zeros((s.h, s.w), bool); m[max(0, int(y0) + s.oy):max(0, int(y1) + s.oy), max(0, int(x0) + s.ox):max(0, int(x1) + s.ox)] = True; return m
    def put(s, m, mat, tone): s.k[m] = NAMES.index(mat); s.t[m] = tone[m] if np.ndim(tone) else tone
    def add(s, m, d): m = m & (s.k >= 0); s.t[m] += d[m] if np.ndim(d) else d
    def shadow(s, m, dx, dy, d=.16): s.add((nd.shift(m.astype('f4'), (dy, dx), order=0) > .5) & ~m, -d)
    def bricks(s, m, mat='wall', base=.34, bw=15, bh=7, show=.52, seed=0, cut=.10):     # calm wall: joints show only in patches, a few stones are a little lighter or darker
        row = s.yy // bh; r = np.random.default_rng(seed); off = r.integers(0, bw, s.h // bh + 3)[row]; wide = r.integers(-3, 4, s.h // bh + 3)[row] + bw; col = (s.xx + off) // wide; idn = np.random.default_rng(seed + 1).random((s.h // bh + 2, s.w // (bw - 4) + 6))[row, col]
        n = s.noise(44, 2, seed); see = n > show; t = np.full((s.h, s.w), base) + (np.round(idn * 3) / 3 - .5) * .10 * see + (np.round(s.noise(70, 1, seed + 3) * 4) / 4 - .5) * .10; jx = (s.xx + off) % wide; jy = s.yy % bh
        t = np.where(see & ((jx == 0) | (jy == bh - 1)), t - .13, t); t = np.where(see & (jy == 0) & (jx > 0) & (idn > .45), t + .09, t); gone = (idn > 1 - cut) & (n > show + .12); t = np.where(gone, base - .17, t); s.put(m, mat, t)
    def column(s, x, y0, y1, w=13, mat='wall', base=.44, top=True, foot=True, seed=0):     # lit on one side, dark on the other, three flat tones
        r = np.random.default_rng(abs(int(x)) + seed); m = s.box(x - w // 2, y0, x + w - w // 2, y1)
        if not top: q = (r.random(w) * 9).cumsum() % 11; m &= ~np.logical_and(m, s.yy < y0 + np.interp(s.xx - x + w // 2, np.arange(w), q))
        u = (s.xx - x + w // 2) / w; t = np.where(u < .20, base + .16, np.where(u < .62, base, base - .15)); t = np.where((np.abs(u - .42) < .5 / w) & (s.noise(17, 1, 4) > .4), t - .08, t); s.shadow(m, 3, 0, .10); s.put(m, mat, t)
        for y in range(int(y0) + 14, int(y1) - 8, 21): yy = y + int(r.integers(-4, 5)); s.add(m & (s.yy == yy), -.13); s.add(m & (s.yy == yy + 1) & (u < .5), .08)
        for k, (dy, h, e) in enumerate(((0, 3, 5), (3, 2, 3), (5, 3, 1)) if top else ()): b = s.box(x - w // 2 - e, y0 + dy, x + w - w // 2 + e, y0 + dy + h); s.put(b, mat, base + (.20 if k == 0 else .05)); s.add(b & (s.yy == int(y0) + dy + h - 1), -.16); s.add(b & (s.xx > x + w * .3), -.10)
        for k, (dy, h, e) in enumerate(((-3, 3, 5), (-6, 3, 3), (-8, 2, 1)) if foot else ()): b = s.box(x - w // 2 - e, y1 + dy, x + w - w // 2 + e, y1 + dy + h); s.put(b, mat, base + .02); s.add(b & (s.yy == int(y1) + dy), .16); s.add(b & (s.xx > x + w * .3), -.12)
        return m
    def arch(s, x0, x1, y, k=1.15):                       # the opening: a pointed arch, springs at y
        w = (x1 - x0) / 2; c = (x0 + x1) / 2; R = w * k * 1.25; a = np.hypot(s.xx - (c + (R - w)), s.yy - y); b = np.hypot(s.xx - (c - (R - w)), s.yy - y); hole = (a < R) & (b < R) & (s.yy <= y); d = np.where(s.xx < c, a, b) - R; return hole, d, np.arctan2(s.yy - y, np.where(s.xx < c, s.xx - (c + (R - w)), s.xx - (c - (R - w))))
    def ring(s, x0, x1, y, k=1.15, th=7, mat='wall', base=.46, keep=None):                # its stones, set like a fan
        hole, d, an = s.arch(x0, x1, y, k); m = (d >= 0) & (d < th) & (s.yy <= y) & (s.xx >= x0 - th) & (s.xx <= x1 + th)
        if keep is not None: m &= keep
        q = an * (x1 - x0) * .62 / 8.; f = q - np.floor(q); t = base + (np.sin(np.floor(q) * 12.9) * .06); t = np.where(f < .13, t - .16, t); t = np.where(d < 1.2, t - .12, t); t = np.where(d > th - 1.4, t + .12, t); s.put(m, mat, t); return m
    def floor(s, x0, x1, y, deep=4, near=5, mat='slab', seed=1, drop=60):                 # feet stand on line y, in the middle of the surface
        r = np.random.default_rng(seed); wear = np.round(2.2 * (s.noise(23, 2, seed)[(int(y) + s.oy) % s.h] - .35)).astype(int); back = y - deep - np.clip(wear, 0, 2); fr = y + near + np.where(s.noise(15, 1, seed + 2)[(int(y) + s.oy) % s.h] > .74, -2, 0)
        on = (s.xx >= x0) & (s.xx < x1); top = on & (s.yy >= back) & (s.yy < fr); n = s.noise(12, 2, seed + 5); t = .50 + np.where(n > .62, .08, np.where(n < .30, -.09, 0)) - .10 * (s.yy < back + 2); s.put(top, mat, t)
        x = x0 + int(r.integers(4, 14))
        while x < x1:                                    # joints run away from him, blocks below are as long as the stones above
            L = int(r.choice((17, 23, 29, 36))); lean = int(np.sign(x - 320)) * 2; [s.add(top & (s.yy == yy) & (s.xx == x + int(round(lean * (y + near - yy) / 9.))), -.20) for yy in range(int(y) - deep - 2, int(y) + near)]
            h = int(r.integers(7, 12)); dy = int(r.integers(0, 2)); b = s.box(x, y + near - 2, min(x1, x + L), y + near + h + dy) & (s.yy >= fr) & on; q = r.choice((-.05, 0, .05)); s.put(b, mat, .34 + q); s.add(b & (s.yy < fr + 1), .36); s.add(b & (s.yy == fr + 1), .08); s.add(b & (s.xx == x), -.20); s.add(b & (s.xx == x + 1), .07); s.add(b & (s.yy >= y + near + h + dy - 2), -.12)
            if r.random() < .34: cx = x + int(r.integers(3, max(4, L - 5))); c = s.poly([(cx, y + near - 1), (cx + 7, y + near - 1), (cx + 4, y + near + 5), (cx + 1, y + near + 3)]); s.add(c & b, -.17)
            h2 = int(r.integers(6, 10)); b2 = s.box(x + 5, y + near + h + dy, min(x1, x + L + 5), y + near + h + dy + h2) & on & (s.k < 0); s.put(b2, mat, .17 + q); s.add(b2 & (s.yy == int(y + near + h + dy)), -.08); s.add(b2 & (s.xx == x + 5), -.10); x += L
        rest = on & (s.k < 0) & (s.yy >= y + near) & (s.yy < y + drop); s.put(rest, 'wall', .02)
    def rubble(s, x, y, n=7, w=26, mat='slab', seed=0, base=.42):                         # one big, some middle, many small, and they lie on each other
        r = np.random.default_rng(abs(seed + int(x)))
        for k in range(n): q = 1 - k / n; a = 3 + 6 * q ** 2 + r.uniform(0, 2); cx = x + r.normal(0, .34) * w; cy = y + 2 - a * .45 + r.uniform(-1, 1); p = [(cx + a * np.cos(z) * r.uniform(.8, 1.15), cy + a * .62 * np.sin(z) * r.uniform(.8, 1.1)) for z in np.linspace(0, 2 * np.pi, 7)[:-1] + r.uniform(0, 1)]; m = s.poly(p); s.shadow(m, 2, 1, .12); s.put(m, mat, base); s.add(m & (s.yy < cy - a * .16), .16); s.add(m & (s.xx > cx + a * .3), -.14); s.add(m & (s.yy > cy + a * .34), -.16)
    def chain(s, x, y0, y1):
        for y in range(int(y0), int(y1), 5): m = s.box(x - 1, y, x + 2, y + 4) & ~s.box(x, y + 1, x + 1, y + 3) if (y // 5) % 2 else s.box(x, y, x + 1, y + 5); s.put(m, 'iron', .42 if (y // 5) % 2 else .30)
    def cage(s, x, y, w=17, h=25, full=True):             # for a bird as big as he is
        s.put(s.box(x - 1, y - 4, x + 2, y), 'iron', .5); dome = (np.hypot((s.xx - x) / (w / 2), (s.yy - y - 9) / 9.) < 1) & (s.yy < y + 9); edge = dome & ~nd.binary_erosion(dome); s.put(edge, 'iron', .52)
        for k in (-1, -.5, 0, .5, 1): xx = int(round(x + k * w / 2 - (k > 0))); s.put(s.box(xx, y + (8 if abs(k) == 1 else 2), xx + 1, y + h), 'iron', .50 if k < 0 else .36)
        for yy in (y + 9, y + h - 1): s.put(s.box(x - w // 2 - 1, yy, x + w // 2 + 2, yy + 2), 'iron', .44); s.add(s.box(x - w // 2 - 1, yy, x + w // 2 + 2, yy + 1), .16)
        if full: s.put(s.poly([(x - 5, y + h - 1), (x - 4, y + h - 8), (x, y + h - 11), (x + 5, y + h - 7), (x + 6, y + h - 1)]), 'root', .16); s.put(s.poly([(x + 3, y + h - 10), (x + 7, y + h - 8), (x + 10, y + h - 4), (x + 5, y + h - 6)]), 'slab', .62)
    def mourner(s, x, y, h=66, face=1, base=.40):         # a stone bird in a hood, head bowed, wings folded in front like hands
        f = lambda p: [(x + face * a * h / 66, y - b * h / 66) for a, b in p]; body = s.poly(f([(-13, 0), (-12, 30), (-9, 48), (-3, 57), (5, 57), (9, 48), (11, 30), (14, 0)])); s.shadow(body, 4, 0, .10); u = (s.xx - x) / (13. * h / 66); s.put(body, 'wall', np.where(u < -.45, base + .17, np.where(u < .30, base, base - .15)))
        hood = s.poly(f([(-8, 48), (-7, 60), (-1, 66), (6, 63), (10, 55), (9, 47), (3, 44)])); s.put(hood, 'wall', np.where(u < -.1, base + .20, base + .04)); s.put(s.poly(f([(3, 58), (9, 56), (9, 49), (4, 48)])), 'wall', .04); s.put(s.poly(f([(6, 54), (14, 47), (16, 42), (9, 47), (6, 49)])), 'slab', .56)
        for a, b in ((-7, -9), (-2, -3), (3, 4), (7, 10)): s.add(s.line(f([(a, 40), (b, 2)])) & body, -.14)
        s.put(s.poly(f([(-9, 40), (0, 30), (4, 20), (9, 30), (9, 41), (1, 36)])), 'wall', np.where(u < 0, base + .13, base - .03)); s.put(s.box(x - 17, y - 5, x + 18, y + 1), 'wall', base + .04); s.add(s.box(x - 17, y - 5, x + 18, y - 4), .17); s.add(s.box(x + 7, y - 5, x + 18, y + 1), -.13)
    def line(s, pts, w=1): im = Image.new('1', (s.w, s.h)); ImageDraw.Draw(im).line([(float(a) + s.ox, float(b) + s.oy) for a, b in pts], fill=1, width=int(w)); return np.asarray(im).copy()
    def limb(s, pts, r0, r1, mat='front', base=.35, lit=.22, twigs=0, seed=0):            # root or branch: uneven thickness, one lit side
        r = np.random.default_rng(seed); p = np.array(pts, 'f4'); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, d[-1], max(8, int(d[-1] / 2))); X, Y = np.interp(q, d, p[:, 0]), np.interp(q, d, p[:, 1]); X, Y = nd.gaussian_filter1d(X, 5, mode='nearest'), nd.gaussian_filter1d(Y, 5, mode='nearest'); R = np.interp(q, [0, d[-1]], [r0, r1]) * (1 + .09 * np.sin(q * .13 + seed) + .07 * np.sin(q * .37)); im = Image.new('1', (s.w, s.h)); dr = ImageDraw.Draw(im); [dr.ellipse([a - c + s.ox, b - c + s.oy, a + c + s.ox, b + c + s.oy], fill=1) for a, b, c in zip(X, Y, R)]; m = np.asarray(im).copy(); s.put(m, mat, base); up = m & ~np.roll(m, 1, 0); s.add(up, lit)
        for _ in range(twigs): i = int(r.integers(len(q) // 5, len(q))); a = r.uniform(0, 2 * np.pi) if mat != 'front' else r.uniform(.3, 2.8); L = r.uniform(12, 34); s.put(s.line([(X[i], Y[i]), (X[i] + L * .5 * np.cos(a), Y[i] + L * .5 * np.sin(a)), (X[i] + L * np.cos(a + .5), Y[i] + L * np.sin(a + .5))], 1 + (R[i] > 5)), mat, base + .05)
        return m
    def mass(s, m, base=.10, mat='wall', seed=3):         # solid rock: broken stones along its rim, one flat dark colour inside
        D = nd.distance_transform_edt(m); n = s.noise(16, 2, seed); w = 5 + 13 * n; s.put(m, mat, .03); rim = m & (D < w); row = s.yy // 9; col = (s.xx + (row % 2) * 9 + (row * 5) % 7) // 17; idn = np.random.default_rng(seed).random((s.h // 9 + 2, s.w // 17 + 4))[row, col]; t = base + .12 * np.round(idn * 3) / 3 + .10 * (D < 3); j = (((s.xx + (row % 2) * 9 + (row * 5) % 7) % 17 == 0) | (s.yy % 9 == 8)); s.put(rim, mat, np.where(j, base - .06, t))
    def done(s, light, warm=None):
        q = np.clip(s.t * light, 0, .999); i = np.floor(q * 8 + (s.noise(3, 1, 9) - .5) * .30).clip(0, 7).astype(int); c = TAB[np.maximum(s.k, 0), i]
        if warm is not None: w = np.round(np.clip(warm, 0, 1) * 4)[..., None] / 4; c = c * (1 - w) + np.clip(c * WARM + np.array([10, 2, 0]) * (i[..., None] > 1), 0, 255) * w
        return np.where(s.k[..., None] >= 0, c, 0), s.k >= 0
def pool(s, x, y, r, sq=1.): return np.clip(1 - np.hypot(s.xx - x, (s.yy - y) * sq) / r, 0, 1)
