# The passage from the roof of the glass house into the bird of bones (throat.py hangs it). Walking right the evening catches fire, and what
# began as a feather with everything on it ends as a bare bone. Ground 4 units under the middle, the same picture in both scenes.
import numpy as np
import worlds as w; from worlds import Pic, noise
import greenhouse as gh
from bone_look import bone, spline, NEAR, MID, FAR
from lakeways import begin, rise, done
D = 16
SKY = (('dedb99', 'dbd894', 'd0cf8c'), ('ecd48a', 'e6c67c', 'd8b06e'), ('eeb06a', 'e2985c', 'cc7e50'), ('d8744a', 'c85c42', 'ae4a3e'), ('a83c3c', '94303a', '7a2638'), ('742238', '742238', '5a1936'), ('742238', '5a1936', '461334'))
def glass_bones(half=26, high=11.5):
    p, x, y, n, X, Y = begin(half, high); r = np.random.default_rng(7)
    q = rise(x + 9 * (noise(90, 3, 5) - .5) + 1.6 * (y - 2) * .3, -23, 19) * 6.99; k = np.floor(q).astype(int); t = y + 4 + 6 * (noise(70, 3, 6) - .5)
    for i, (low, mid, up) in enumerate(SKY): m = k == i; p.put(m, low); p.put(m & (t > 5), mid); p.put(m & (t > 10.5), up)
    # hills under the evening; further on they are what burns
    for a, b, s, c in ((3.4, 1.5, 3, ('c3c387', 'c8a468', 'b87a50', '9a4a40', '822c3a', '6a1c36', '5a1936')), (1.9, 1.1, 8, ('b1bd7f', 'b08e5c', '9c6446', '843c3a', '942f34', '94303a', '8a2c38'))):
        m = y + 4 < a + b * 2 * (noise(60, 2, s) - .5) * 1.6; [p.put(m & (k == i), v) for i, v in enumerate(c)]
    sky = p.a.copy()
    # one long feather over it all, from the green end to the burning one
    for j, (base, h, lift) in enumerate(((-27, 9.6, 1.4), (-25, 6.6, 2.2))):
        s = spline([(X(-23.5 + j * 1.5), Y(h - 5.4)), (X(-10), Y(h - 4 + lift)), (X(6), Y(h - 5.4 + lift)), (X(20.5 + j * 2), Y(-5.2))], 420)
        for i in range(6, 414, 4):
            (px, py), (dx, dy) = s[i], s[i + 4] - s[i]; g = np.hypot(dx, dy); dx, dy = dx / g, dy / g; u = px / D - half; full = 1 - rise(u, -12, 8); bare = u > 6
            if bare and i % 12: continue
            for f in (-1, 1):
                L = (74 if j else 54) * (.85 + .15 * np.sin(i * .05)) * (1 - .25 * rise(u, 0, 26)) * r.uniform(.85, 1.1); L *= .12 + .88 * rise(u, -23.5, -15); L *= 1 if r.random() < full or bare else r.uniform(.15, .7)
                e = (px - dx * L * .9 - f * dy * L * .5, py - dy * L * .9 + f * dx * L * .5); c = ('8fae68', '7f9a5c') if u < -13 else ('c9a860', 'b08848') if u < -6 else ('a8643c', '8a4634') if u < 5 else MID[2:4]
                bone(p, [(px, py), ((px + e[0]) / 2 - f * dy * 3, (py + e[1]) / 2 + f * dx * 3), e], [2.6, 2, .5], MID if j else FAR, i, crack=False) if bare else p.line([(px, py), e], c[(i // 4 + (f > 0)) % 2], 5 if full > .5 else 3 if full > .1 else 2)
        a = [q for q in s if q[0] < X(-1)]; b = [q for q in s if q[0] >= X(-9)]; bone(p, [tuple(b[0]), tuple(b[len(b) // 3]), tuple(b[2 * len(b) // 3]), tuple(b[-1])], [2.4, 4, 6, 8.5], MID if j else FAR, 60 + j, crack=False)
        for g in range(len(a) - 1): u = rise(a[g][0] / D - half, -10, -1); r.random() > u * u and (p.line([a[g], a[g + 1]], '4a4a30', 5), p.line([(a[g][0], a[g][1] - 1), (a[g + 1][0], a[g + 1][1] - 1)], 'dcd8a0' if u < .3 else 'e0b070', 2))
    over = (p.a != sky).any(2)
    # what he walks on: the iron of the roof, then where it is torn off, then the bone
    top = Y(-4); m = (w.yy >= top) & (w.yy < top + 24) & (x < -7.5 + .8 * (n - .5)); c = w.xx % 64; p.put(m, gh.IRON); g = m & (w.yy > top + 5) & (w.yy < top + 18) & (c > 5) & (c < 59); p.put(g, '7f9a5c'); p.put(g & ((w.xx + w.yy) % 41 < 9), 'b3c47e'); p.put(g & (w.yy < top + 7), 'c4dc6c'); p.put(m & (w.yy < top + 2), 'e6ecb0'); p.put(m & (w.yy >= top + 2) & (w.yy < top + 4), gh.IRONLIT); p.put(m & (w.yy >= top + 22), '0e1a14')
    for v in range(8, int(X(-9)), 23): gh.ivy(p, v, int(top + 20), int(r.integers(12, 30) * (1 - rise(v / D - half, -20, -8) * .6)), v)
    a, b = int(X(-9.5)), w.W + 30; y0 = top + 14
    p.poly([(a + 6, y0 - 9), (a + 30, y0 - 13), (a + 30, y0 + 12), (a + 6, y0 + 7)], '3a1020'); bone(p, [(a, y0 + 2), (a + 40, y0 + 1), ((a + b) / 2, y0 + 2), (b, y0 + 1)], [12, 13, 14, 14], NEAR, 71)
    q = (w.yy >= top) & (w.yy < top + 5) & (w.xx > a + 5); p.put(q, NEAR[5]); p.put((w.yy < top) & (w.yy > top - 9) & (w.xx > a - 12) & p.m & False, NEAR[5])
    for v in range(a - 10, a + 90, 5): L = r.uniform(4, 13) * (1 - (v - a) / 110); p.line([(v, top + 1), (v + r.uniform(-7, 2), top - L)], ('c9a860', 'a8643c', '8a4634')[int(r.integers(0, 3))], 2)      # the last soft feathers, singed
    for v in range(int(X(-4)), w.W, 9):                                                                                  # sparks come from where he is going
        if r.random() < .3 + .5 * rise(v / D - half, 0, 24): a_ = r.uniform(-3, 9); p.put((np.abs(w.xx - v) < 1) & (np.abs(w.yy - Y(a_)) < 1), ('f8922e', 'ffd070')[int(r.integers(0, 2))])
    # at both ends it runs out in patches, never along a ruler
    e = 5.4 * np.clip(noise(46, 2, 31) * 1.5 - .25, 0, 1); on = (x > -25.8 + e) & (x < 25.8 - e[:, ::-1]); g = (w.yy >= top - 1) & (w.yy < top + 30) & ((x > -7) | (w.yy < top + 24))
    return done(p, on | over | g)
