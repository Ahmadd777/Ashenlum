# THE GREAT BRANCH, old bark, one field of plates over the whole world: every picture cuts its own window out of it, so they always meet.
#   python3 branch.py   -> Town/branch_0 1 2 end far, flare, door_post, and the bark of the two passages in Town/throats
import os, sys; sys.dont_write_bytecode = True
from dots import *; from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, *['..'] * 5)); OUT = os.path.join(os.path.dirname(HERE), 'Town')
import worlds_copy as w          # a copy: no script of the project is ever imported from here
OLD = f'{ROOT}/Assets/Sprites/Pixel/Places/Town/'; D = 16
BK = '150b12 20131a 2a1a21 38232a 553430 82503a b8703f 4a4347 635a59 a87d57 74503f 34191e 2e161b 3f2125 6b3a31 a8573a 1d0d12 f0a848 fff3d0 46282b 5c3936 6d483f'.split()      # 0 crack .. 4 lit 5 6 the edge | 7 8 ash | 9 10 rope | 11 12 13 wall 14 15 light on wood 16 ink | 17 18 lamp | 19 20 21 the wall lower down, where the evening comes back off the floor
KN = ((576, 60, 24, 12), (992, 84, 28, 15), (1408, 50, 21, 11), (1790, 24, 12, 7), (2330, 22, 13, 6), (250, 34, 10, 6))                    # knots: x, y, rx, ry
X0, Y0, FW, FH = -192, -960, 4160, 1420
def sm(k, seed, w_=FW, h=FH): r = np.random.default_rng(seed); z = r.random((h // k + 3, w_ // (k * 3) + 3)); return nd.zoom(z, (k, k * 3), order=1)[:h, :w_]
def field():
    yy, xx = np.mgrid[Y0:Y0 + FH, X0:X0 + FW].astype('f4'); v = yy + 9 * np.sin(xx / 97 + 1) + 5 * np.sin(xx / 43. + yy / 60) + 14 * np.sin(xx / 260.)
    for x, y, a, b in KN: q = ((xx - x) / (a * 2.3)) ** 2 + ((yy - y) / (b * 2.6)) ** 2; v -= np.sign(yy - y) * 13 * np.exp(-q) * (1 - np.exp(-np.abs(yy - y) / 5.))      # the grain goes round a knot
    Z = 9.; u = xx / Z; r = np.random.default_rng(12); P = []
    for j, y in enumerate(np.arange(Y0 - 60, Y0 + FH + 60, 16)):
        x = X0 - 200 + r.uniform(0, 200)
        while x < X0 + FW + 200: P.append((x / Z, y + r.uniform(-4, 4))); x += r.uniform(110, 290)
    P = A(P); g = np.c_[(u + 1.6 * (sm(6, 1) - .5) + .5 * (sm(3, 3) - .5)).ravel(), (v + 6 * (sm(7, 2) - .5) + 3 * (sm(3, 4) - .5)).ravel()]; d, i = cKDTree(P).query(g, 2); gap = (d[:, 1] - d[:, 0]).reshape(FH, FW); gy, gx = np.gradient(nd.uniform_filter(gap, 3)); gap = gap / np.maximum(.5, np.hypot(gx, gy))         # now in dots: a crack is as wide standing as lying
    i0 = i[:, 0].reshape(FH, FW); dy = (g[:, 1] - P[i[:, 0], 1]).reshape(FH, FW); tone = np.random.default_rng(5).random(len(P))[i0]; wide = sm(40, 6)
    t = np.where(tone > .6, 2, 1).astype('i2'); fib = (np.floor(v + 2 * (sm(4, 9) - .5)) % 5 == 0) & (sm(5, 7) > .56) & (gap > 3); t[fib] = np.where(t[fib] == 2, 1, 0)
    lip = (gap < 3.2) & (dy > 1); t[lip] += 1; t[(gap < 3) & (dy < -2)] = 1; t[gap < 1. + 1.5 * wide] = 0          # a plate: its lower lip takes the light, its upper edge lies in the shadow of the next
    ash = (gap >= 1. + 1.5 * wide) & (gap < 5.5) & (dy < 0) & (sm(14, 21) > .74) & (sm(3, 22) > .36); ash = nd.binary_opening(ash, np.ones((2, 3))); l_, n_ = nd.label(ash); ash &= np.bincount(l_.ravel())[l_] > 16; t[ash] = 7; t[ash & ~np.roll(ash, 1, 0)] = 8          # ash settled where a plate stands out
    return t, v
_F = None
def F(): global _F; _F = _F or field(); return _F
def lowlight(m, t, deep=34, air=None):                   # from below comes the evening: the nearer to the open air, the warmer
    air = ~m if air is None else air; p = np.pad(~air, 200, constant_values=True); dist = np.ceil(nd.distance_transform_edt(p)[200:-200, 200:-200] - .01).astype(int) if air.any() else np.full(m.shape, 999); k = t.copy(); near = m & (dist < deep); n = m
    k[near & (t == 1)] = 2; k[near & (dist < deep * .3) & (t == 1)] = 3; k[near & (t == 2)] = 3; k[near & (t == 3)] = 4; k[m & n & (dist < deep * .45) & (t == 3)] = 5; k[m & n & (dist < deep * .45) & (t == 2)] = 4; return k, dist
def bark(x, y, m, edge=True, deep=34, air=None):                   # x, y: where the left upper dot of the picture lies, in dots from (0, 72), down
    t, v = F(); h, w_ = m.shape; t = t[y - Y0:y - Y0 + h, x - X0:x - X0 + w_]; k, dist = lowlight(m, t, deep, air) if edge else (t.copy(), np.full(m.shape, 999)); edge and (k.__setitem__(m & (dist == 1), 6), k.__setitem__(m & (dist == 2), np.where(t[m & (dist == 2)] == 0, 4, 6)), k.__setitem__(m & (dist == 3), np.where(t[m & (dist == 3)] == 0, 0, 5))); return k, dist
def knot(s, x, y, a, b, m, hollow=True):
    O = lambda k, dy=0: s.O(x, y + dy, a * k, b * k) & m
    s.put(O(1.42), 0); s.put(O(1.34), 2); s.put(O(1.34) & ~s.move(O(1.34), 0, -2), 4); s.put(O(1.1), 0); s.put(O(1.02), 3); s.put(O(1.02) & ~s.move(O(1.02), 0, -1), 4); s.put(O(.86), 1)
    hollow and (s.put(O(.66), 0), s.put(s.O(x, y - 1, a * .5, b * .45) & m, 16)) or s.put(O(.5), 3)
def nail(s, x, y, m): s.put((np.abs(s.xx - x) < 3) & (s.yy >= y) & (s.yy < y + 3) & m, 8); s.put((np.abs(s.xx - x) < 3) & (s.yy == y + 3) & m, 0); s.put((s.xx == x - 2) & (s.yy == y) & m, 9); s.put((s.xx == x) & (s.yy > y + 3) & (s.yy < y + 6) & m, 7)
def loop(s, x, m, dist, n=3, up=40):                     # a rope that was laid round the wood long ago: so many turns, and it bit into the bark
    for i in range(n):
        c = x + (i - (n - 1) / 2) * 5; bow = np.round(3 * np.sin(np.clip(dist, 0, up) / up * np.pi)); q = m & (dist < up - i * 3) & (np.abs(s.xx - c - bow) < 2); s.put(s.move(q, 1, 0) & m & (dist < up), 0); s.put(q, 10); s.put(q & (dist > up * .5), 4); s.put(q & ((dist + s.xx) % 5 < 2) & (dist < up * .7), 9)
ROPEX = (528, 792, 866, 1056, 1122, 1166, 1221, 1288, 1318, 1456, 1488, 360, 128, 728, 741, 424)     # where the houses of the town hang (step 3)
WIN = (109.2, 115.4, 121.6); HATCH = (113.6, 117.4)
def wall(s, q, xx=None, yy=None):                        # hewn by hand once, and worn smooth: wide flat cuts, nothing that flickers. Dark under the roof, lighter where he walks: his cloak must stand out
    xx = s.xx if xx is None else xx; yy = s.yy if yy is None else yy; p = xx + (yy // 64) * 37; c = p // 46; d = np.array((0, 7, 3))[(xx // 46) % 3]; s.put(q, 12); s.put(q & (c % 3 == 0), 11); s.put(q & (yy > 78 + d), 19); s.put(q & (yy > 112 + d), 20); s.put(q & (c % 3 == 1) & (p % 46 == 0) & (yy < 112), 0); s.put(q & (yy > 158), 21); s.put(q & (yy == 158), 14); s.put(q & (yy == 159), 19)
def window(s, q, f, X):
    s.put(q & f(5), 14); s.put(q & f(5) & (s.xx < X - 6), 13); s.put(q & f(5) & ~f(4) & (s.xx > X), 15); s.put(q & f(2), 16)
def bars(s, q, X, o): [s.put(q & f_, 16) for f_ in ((np.abs(s.xx - X - 9) < 1, np.abs(s.xx - X + 9) < 1, np.abs(s.yy - 108) < 1))]
def alpha(n): return np.asarray(Image.open(f'{OLD}{n}.png').convert('RGBA'))[..., 3] > 0
def saw(s, n, al):
    s.a[~al] = -1; assert (s.a[al] >= 0).all(), (n, (s.a[al] < 0).sum()); s.save(f'{OUT}/{n}.png')
def long_():
    al = np.concatenate([alpha('branch_0'), alpha('branch_1')], 1); s = Dots(2048, 256, BK, -1, False); w.size(2048, 256); xx, yy = w.xx, w.yy; x = xx / D; noise = w.noise
    hole = np.abs(x - 16.5 - .5 * np.sin(yy / 19.) + .3 * (noise(13, 2, 8) - .5)) < 3.; hall = (x > 103) & (yy > 40 + 9 * noise(29, 2, 9)[:1] + 30 * np.clip(1 - (x - 103) / 4, 0, 1) ** 2) & (yy < 176 + 3 * noise(17, 2, 3)[:1])
    solid = al & ~hole & ~hall; k, dist = bark(0, 0, solid, air=~al & ~hall); s.a[solid] = k[solid]
    hatch = (x > HATCH[0]) & (x < HATCH[1]) & (yy > 175)
    for q in KN[:4] + KN[5:]: knot(s, *q, solid)
    knot(s, 1560, 118, 15, 8, solid, False)
    for x_ in ROPEX: loop(s, x_, solid & ~hole, dist, 2 + x_ % 2, 26 + x_ * 7 % 23)
    for i, x_ in enumerate(range(70, 1640, 83)): y = 20 + (i * 37) % 62; (abs(x_ - 264) > 70) and min(np.hypot(x_ + i * 13 % 30 - a, y - b_) for a, b_, *_ in KN) > 50 and nail(s, x_ + i * 13 % 30, y, solid)
    # the way he falls in by: the light comes up it from below
    q = al & hole; b = noise(31, 2, 12); s.put(q, 16); [s.put(q & (yy + 26 * (b - .5) > a), c) for a, c in ((24, 12), (48, 13), (74, 14), (98, 15))]
    for a, h_, l, sx in ((214, 30, 26, 1), (213, 74, 18, 1), (315, 48, 28, -1), (313, 92, 16, -1)): s.stroke(sp([(a, h_), (a + sx * l * .6, h_ + 5), (a + sx * l, h_ + 15)], 6), (4, 2), 1, q); s.stroke(sp([(a, h_ + 2), (a + sx * l * .6, h_ + 7), (a + sx * l, h_ + 16)], 6), 1, 4, q)
    e = solid & (s.move(q, 1, 0) | s.move(q, -1, 0) | s.move(q, 2, 0) | s.move(q, -2, 0)); s.put(e, 4); s.put(e & (yy > 60), 5); s.put(e & (yy > 96), 6)
    # the weighing hall
    q = al & hall; wall(s, q)
    for c in WIN: sl = (xx - c * D) + (yy - 150) * .55; s.put(q & (yy > 150) & (np.abs(sl) < 21), 14); s.put(q & (yy > 150) & (np.abs(sl) < 17), 15); s.put(q & (yy > 150) & (np.abs(sl) < 13), 15)
    for c in WIN:
        def f(g, c=c): dx = (xx - c * D) / (1.55 * D + g); return ((np.abs(dx) < 1) & (yy > 70 + 1.55 * D) & (yy < 146 + g)) | (np.hypot(dx, (yy - 70 - 1.55 * D) / (1.55 * D + g)) < 1)
        window(s, q, f, c * D); bars(s, q & f(0), c * D, 0)
    for c in (106.1, 112.3):                             # cut into the wood by hand: a bird, wings up. Only the lines
        X, Y = c * D, 112; [s.put(s.M(sp([(X, Y + 12), (X + g * 5, Y - 2), (X + g * 15, Y - 19), (X + g * 13, Y - 4), (X + g * 7, Y + 12)], 6)) & q, 13) for g in (-1, 1)]; s.put(s.M([(X - 4, Y - 6), (X + 4, Y - 6), (X + 3, Y + 18), (X, Y + 26), (X - 3, Y + 18)]) & q, 14); s.put(s.O(X, Y - 10, 4.4, 4.4) & q, 14); s.line([(X + 2, Y - 10), (X + 8, Y - 8)], 14, 2, q); s.line([(X, Y - 2), (X, Y + 18)], 13, 1, q)
    for c in (106.1, 118.5): X = int(c * D); s.line([(X, 40), (X, 74)], 16, 1, q); s.put(s.M([(X - 4, 74), (X + 4, 74), (X + 5, 84), (X - 5, 84)]) & q, 16); s.put((np.abs(xx - X) < 3) & (yy > 75) & (yy < 83) & q, 17); s.put((np.abs(xx - X) < 2) & (yy > 77) & (yy < 83) & q, 18)
    fl = solid & (s.move(hall, 0, 1) | s.move(hall, 0, 2)); s.put(fl, 15); s.put(solid & s.move(hall, 0, 1), 6); ce = solid & (s.move(hall, 0, -1) | s.move(hall, 0, -2)) & (yy < 100); s.put(ce, 4); s.put(solid & s.move(hall, -2, 0) & ~hall & (yy < 176) & (xx < 1660), 5)
    lid = al & hatch; s.put(lid, 10); s.put(lid & ((xx // 6) % 2 == 0), 9); s.put(lid & (yy < 177), 6); s.put(lid & (yy > 179), 0); sd = solid & ((np.abs(x - HATCH[0] + .15) < .16) | (np.abs(x - HATCH[1] - .15) < .16)) & (yy > 178); s.put(sd, 5)
    for i in (0, 1): p = Dots(1024, 256, BK, -1, False); p.a = s.a[:, i * 1024:(i + 1) * 1024]; saw(p, f'branch_{i}', al[:, i * 1024:(i + 1) * 1024])
    p = Dots(64, 256, BK, -1, False); p.a = s.a[:, 63::-1].copy(); saw(p, 'branch_end', al[:, 63::-1])
def last():
    al = alpha('branch_2'); s = Dots(1024, 256, BK, -1, False); w.size(1024, 256); xx, yy = w.xx, w.yy; x = 128 + xx / D; noise = w.noise; n2 = noise(29, 2, 19)[:1]
    hall = ((x < 133) | (x > 171)) & (yy > 40 + 7 * n2) & (yy < 176 + 3 * noise(17, 2, 3)[:1]) & (al | (yy > 69)); hall &= (x < 140) | (x > 165); solid = al & ~hall; k, dist = bark(2048, 0, solid, air=~al & ~hall & ((x < 176) | (yy > 176))); s.a[solid] = k[solid]
    knot(s, 282, 20, 13, 6, solid); [loop(s, a, solid, dist, 2, 22) for a in (106, 663)]; [nail(s, a, 9 + a % 11, solid) for a in (60, 190, 350, 470, 560, 760, 900)]
    q = al & hall; wall(s, q)
    for c in (178.4, 186.):
        o = (c - 128) * D; f = lambda g: ((np.abs(xx - o) < 24.8 + g) & (yy > 95) & (yy < 146 + g)) | (np.hypot(xx - o, yy - 95) < 24.8 + g); sl = (xx - o) + (yy - 150) * .55; [s.put(q & (yy > 150) & (np.abs(sl) < r_), c_) for r_, c_ in ((21, 14), (17, 15))]; window(s, q, f, o); bars(s, q & f(0), o, 0)
    s.put(solid & (s.move(hall, 0, 1) | s.move(hall, 0, 2)) & (yy > 100), 15); s.put(solid & s.move(hall, 0, 1) & (yy > 100), 6); s.put(solid & (s.move(hall, 0, -1) | s.move(hall, 0, -2)) & (yy < 100), 4)
    air = ~al & (x > 133) & (x < 171); e = q & (s.move(air, 1, 0) | s.move(air, -1, 0) | s.move(air, 2, 0) | s.move(air, -2, 0)) ; s.put(e, 5)                # the broken ends of the wall
    saw(s, 'branch_2', al); p = Dots(64, 256, BK, -1, False); p.a = s.a[:, :959:-1].copy(); saw(p, 'branch_far', al[:, :959:-1])
def flare():
    al = alpha('flare'); s = Dots(208, 448, BK, -1, False); k, dist = bark((192 - 13) * D, -7 * D, al, False); s.a[al] = k[al]; e = al & (s.move(~al, 0, -1) | s.move(~al, 1, 0) | s.move(~al, 0, 1)) & (s.xx < 203); s.put(e & (s.yy < 138), 4); s.put(e & (s.yy < 110), 5); s.put(e & (s.yy > 336), 3); loop(s, 60, al & (s.yy > 290), np.clip(345 - s.yy, 0, 99), 3, 52); saw(s, 'flare', al)
def post():
    al = alpha('door_post'); s = Dots(32, 142, BK, -1, False); m = (s.xx >= 8) & (s.xx < 24); s.put(m, 13); s.put(m & (s.xx < 12), 14); s.put(m & (s.xx == 8), 5); s.put(m & (s.xx > 20), 12)
    for y in (26, 62, 98): b = m & (s.yy >= y) & (s.yy < y + 13); s.put(b, 10); s.put(b & ((s.yy - y + (s.xx - 8) // 5) % 4 < 2), 9); s.put(b & (s.xx > 20), 10); s.put(m & (s.yy == y + 13), 0); s.put(m & (s.yy == y - 1), 0)          # wound with rope where it once split
    for a, b in (((15, 42), (17, 58)), ((18, 78), (16, 94)), ((14, 114), (17, 126))): s.line([a, b], 0, 1, m)
    for y0, y1 in ((0, 12), (128, 142)): c = (s.yy >= y0) & (s.yy < y1) & (s.xx > 2) & (s.xx < 30); s.put(c, 14); s.put(c & (s.xx > 20), 13); s.put(c & (s.yy < y0 + 2), 6); s.put(c & (s.yy >= y1 - 2), 0); nail(s, 10, y0 + 5, c)
    low = (s.yy > 111) & (s.yy < 140); o = s.a.copy(); [s.a.__setitem__(low & (o == k), v) for k, v in ((12, 21), (13, 10), (14, 10), (0, 21))]          # lighter where he walks past
    s.a[al & (s.a < 0)] = 0; saw(s, 'door_post', al)
def throats():                                           # the two passages were painted with the old rings: the same bark goes on in them
    os.makedirs(f'{OUT}/throats', exist_ok=True)
    for n, cx, cy in (('Emberfall_Town', 16.5, 98), ('Town_Glass', 218, 65)):
        im = np.asarray(Image.open(f'{ROOT}/Assets/Sprites/Pixel/Places/Throats/{n}.png').convert('RGBA')).copy(); h, w_ = im.shape[:2]; x0, y0 = round(cx * D - w_ / 2), round((72 - cy) * D - h / 2); c = im[..., 0].astype(int) * 65536 + im[..., 1].astype(int) * 256 + im[..., 2]; C = lambda *q: np.isin(c, [int(k, 16) for k in q]) & (im[..., 3] > 0)
        s = Dots(w_, h, BK, -1, False); yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w_]; m = C('1d1017', '35202a', '6b3b35'); k, _ = bark(x0, y0, m, False); s.a[m] = k[m]
        if n == 'Town_Glass': q = C('2e161c', '3f2026', '3a1c21'); wall(s, q, xx - 2048, yy)
        o = np.asarray(s.image()); z = s.a >= 0; im[z] = o[z]; Image.fromarray(im).save(f'{OUT}/throats/{n}.png', optimize=True); print('throats', n, im.shape, int(z.sum()))
if __name__ == '__main__': long_(); last(); flare(); post(); throats()
