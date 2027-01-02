# WHAT LIVES IN THE LANTERN: the wick fire with its light, the candle ends, and the merchant's table.   python3 shop_live.py -> shop/lamp_0..3, candles_a_0..2, candles_b_0..2, counter, shop_pieces.json
import sys, json; sys.dont_write_bytecode = True
import shop as S; from shop import *
UP = {i: i + 1 for i in range(9, 16)}; GLASS = range(9, 17); LEAD = (3, 4, 5)
AT_ = lambda x, yb: [round(177.8 + x / 16, 4), round(71.4 - yb / 16, 4)]                     # lower left corner in the scene, from dots of the board
def wave(ang, seed, k): r = np.random.default_rng(seed); return sum(np.sin(n * ang + r.uniform(0, 6.28) + k * r.choice((-1, 1)) * .8) / n ** .5 for n in (3, 5, 7, 11)) / 2
def glow(b, cx, cy, rings, k, seed, squash=1.1):        # light on glass: every pane and every lead it falls on goes up by steps. The edge of a step is broken into dots
    y, x = np.mgrid[:b.shape[0], :b.shape[1]]; d = np.hypot(x - cx, (y - cy) * squash); ang = np.arctan2((y - cy) * squash, x - cx); up = np.zeros(b.shape, int)
    for i, (r, am) in enumerate(rings): e = r + am * wave(ang, seed + i, k) - d; g_ = (x * 3 + y * 5 + i * 4) % 11 == 0; few = ((x // 4) * 7 + (y // 4) * 5 + i * 3 + k) % 4 < 2; up += ((e > 0) & ~((e < 4) & g_ & few)) | ((e > -5) & (e <= 0) & g_ & few)
    o = np.full(b.shape, -1); gl = (b >= 9) & (b <= 16); ld = np.isin(b, LEAD); t = np.minimum(b + up, 15 + (up >= len(rings))); o[gl & (up > 0)] = np.maximum(t, 12 + up)[gl & (up > 0)].clip(0, 16); o[ld & (up > 0)] = np.minimum(b + 1 + (up > 2), 6)[ld & (up > 0)]; o[o == b] = -1; return o
TONG = (  # left lick, main tongue, right lick: (dx, height). Then a loose spark
    ((-9, 17), (2, 41), (8, 22), (6, 47)), ((-10, 23), (-3, 37), (9, 16), (-7, 44)), ((-8, 15), (-5, 43), (6, 25), (-9, 50)), ((-11, 19), (4, 38), (10, 24), (9, 43)))
def fire(s, cx, by, k):                                  # a fire on a cord: three tongues from one root, each its own way, hollow and dark where the cord is
    (la, lh), (ma, mh), (ra, rh), (sa, sh) = TONG[k]
    def body(f, c, lift=0):
        w = lambda v: v * f; y = by - lift; h = lambda v: y - v * (f ** .75)
        s.put(s.M(sp([(cx - w(6), y), (cx - w(11), h(6)), (cx - w(12), h(11)), (cx + w(la) - 1, h(lh))], 6) + sp([(cx + w(la), h(lh)), (cx - w(5), h(lh * .72)), (cx - w(5), h(mh * .55)), (cx + w(ma), h(mh))], 6) + sp([(cx + w(ma), h(mh)), (cx + w(5 + ma * .3), h(mh * .6)), (cx + w(5), h(rh * .8)), (cx + w(ra), h(rh))], 6) + sp([(cx + w(ra), h(rh)), (cx + w(12), h(11)), (cx + w(10), h(5)), (cx + w(5), y)], 6)), c)
    body(1.08, 24); body(.9, 23, 0); body(.66, 14, 0); body(.46, 15, 0); body(.3, 16, 1); m = (np.abs(s.xx - cx) < 1) & (s.yy > by - 8) & (s.yy <= by); s.put(m, 2); s.put((np.abs(s.xx - cx) < 1) & (s.yy == by - 8), 24)
    s.put((np.abs(s.xx - cx - sa) < 1) & (np.abs(s.yy - by + sh) < 1 + k % 2), 23)
def cut(a, x0, y0, x1, y1, name): p = Dots(x1 - x0, y1 - y0, SP, None, False); p.a = a[y0:y1, x0:x1]; p.save(f'{OUT}/{name}.png'); return p
def live():
    s, o = ground(); b = s.a.copy(); out = []; new = lambda: type('q', (), {})
    L_ = (FX - 76, FY - 56, FX + 76, FY + 72)
    for k in range(4):
        p = Dots(W_, H_, SP, None, False); r = (0, 3, -1, 2)[k]; p.a = glow(b, FX, FY - 10, ((66 + r, 4), (44 + r, 3.4), (20 + r * .6, 2.2)), k, 5); p.a[~o | (np.abs(s.xx - 288) < np.where(s.yy < 466, 3, 7)) & (s.yy > 462) & (s.yy < 480)] = -1; fire(p, FX, FY + 7, k); c = np.isin(b, (4, 5, 8, 7, 2)) & (s.yy > FY + 7) & (np.abs(s.xx - FX) < 32); p.a[c] = -1; cut(p.a, *L_, f'lamp_{k}')
    out.append(dict(files=[f'lamp_{k}' for k in range(4)], ms=[110, 90, 130, 100], at=AT_(L_[0], L_[3]), size=[L_[2] - L_[0], L_[3] - L_[1]], order='right in front of the g_ squares, behind him and the merchant'))
    for n, a, hs in (('a', 210, (16, 21, 13, 18)), ('b', 328, (10, 17, 22, 14, 8))):
        q = (a - 16, FL - 48, a + len(hs) * 7 + 14, FL)
        for k in range(3):
            p = Dots(W_, H_, SP, None, False); tops = [(a + i * 7 + 1, FL - h) for i, h in enumerate(hs) if i % 2 or i == 2]
            for j, (cx, cy) in enumerate(tops): g = glow(b, cx, cy - 5, ((11 + (k + j) % 3, 1.6),), k, 30 + j); p.a = np.maximum(p.a, g)
            p.a[~o] = -1
            for i, h in enumerate(hs): c = (p.xx >= a + i * 7) & (p.xx < a + i * 7 + 4) & (p.yy >= FL - 1 - h) & (p.yy < FL - 1); p.put(c, 22); p.put(c & (p.xx == a + i * 7 + 3), 6); p.put(c & (p.yy == FL - 1 - h) & (p.xx < a + i * 7 + 3), 16); p.put(c & (p.xx == a + i * 7) & (p.yy > FL - h + 2) & (p.yy < FL - h + 6), 16); p.put((p.xx >= a + i * 7 - 1) & (p.xx < a + i * 7 + 5) & (p.yy == FL - 2), 22)
            for j, (cx, cy) in enumerate(tops):
                f = (k + j * 2) % 3; lean = (0, 1, -1)[f]; h = (7, 6, 8)[f]; X, Y = p.xx - cx, p.yy - (cy - 2); p.put((Y == 0) & (X == 0), 2)
                p.put((Y < 0) & (Y >= -h + 2) & (X >= -1) & (X <= 1), 23); p.put((Y < -h + 4) & (Y >= -h) & (X == lean), 23); p.put((Y == -h) & (X == lean), 24); p.put((Y < 0) & (Y >= -h + 3) & (X == 0), 16); p.put((Y == -1) & (np.abs(X) == 1), 24); p.put((Y == -h + 2) & (X == 0), 14)
            cut(p.a, *q, f'candles_{n}_{k}')
        out.append(dict(files=[f'candles_{n}_{k}' for k in range(3)], ms=[140, 120, 160] if n == 'a' else [120, 150, 130], at=AT_(q[0], q[3]), size=[q[2] - q[0], q[3] - q[1]], order='as the lamp'))
    # the table: a plank on two crates, a red cloth over it, and on it what he would part with. A pair of scales says what one does here
    p = Dots(W_, H_, SP, None, False); x, y = p.xx, p.yy; a, e, T = 424, 500, FL - 21; P = lambda q, c, clip=None: p.put(p.M(q), c, clip); R_ = lambda x0, y0, x1, y1, c: p.put((x >= x0) & (x < x1) & (y >= y0) & (y < y1), c)
    for c0, w in ((a + 5, 22), (e - 27, 22)): R_(c0, T + 4, c0 + w, FL - 1, 2); R_(c0 + 1, T + 4, c0 + w - 1, FL - 2, 17); [R_(c0 + 1, yy, c0 + w - 1, yy + 1, 4) for yy in (T + 9, T + 14)]; R_(c0 + 1, T + 4, c0 + 3, FL - 2, 5); R_(c0 + w - 3, T + 4, c0 + w - 1, FL - 2, 4)
    R_(a + 27, T + 4, e - 27, FL - 1, 0); R_(a, T, e, T + 4, 5); R_(a, T, e, T + 1, 7); R_(a, T + 3, e, T + 4, 2)
    hem = [13, 12, 12, 14, 15, 14, 12, 11, 12, 14, 15, 15, 13, 12, 12, 13, 15, 14, 12, 11]
    for i in range(44): X = a + 17 + i; h = hem[i * len(hem) // 44]; R_(X, T, X + 1, T + h, 19 if (i // 4) % 3 else 18); R_(X, T, X + 1, T + 1, 19); R_(X, T + h - 2, X + 1, T + h - 1, 7); R_(X, T + h, X + 1, T + h + 1, 2); i % 4 == 0 and R_(X, T + 4, X + 1, T + h - 2, 18)
    sx = a + 39                                          # the scales, one pan lower: they have just been used
    R_(sx - 6, T - 2, sx + 7, T, 6); R_(sx - 3, T - 4, sx + 4, T - 2, 7); R_(sx, T - 25, sx + 1, T - 4, 7); R_(sx + 1, T - 25, sx + 2, T - 4, 5); p.line([(sx - 14, T - 20), (sx + 14, T - 25)], 7, 1); p.line([(sx - 14, T - 19), (sx + 14, T - 24)], 5, 1); R_(sx - 1, T - 28, sx + 3, T - 24, 8)
    for dx, yt, yp in ((-14, T - 20, T - 8), (14, T - 25, T - 13)): p.line([(sx + dx, yt), (sx + dx - 5, yp)], 4); p.line([(sx + dx, yt), (sx + dx + 5, yp)], 4); R_(sx + dx - 6, yp, sx + dx + 7, yp + 1, 8); R_(sx + dx - 5, yp + 1, sx + dx + 6, yp + 2, 6); R_(sx + dx - 3, yp + 2, sx + dx + 4, yp + 3, 5)
    R_(sx - 17, T - 11, sx - 12, T - 8, 23); R_(sx - 16, T - 12, sx - 13, T - 11, 15); R_(sx - 16, T - 10, sx - 14, T - 9, 16)          # an ember in the lower pan: that is what one pays with
    for X, w, h, c, l in ((a + 5, 7, 12, 20, 21), (a + 13, 6, 9, 18, 19)): m = p.M([(X + 2, T - h), (X + w - 2, T - h), (X + w - 2, T - h + 3), (X + w, T - h + 6), (X + w, T), (X, T), (X, T - h + 6), (X + 2, T - h + 3)]); p.put(m, c); p.put(m & ~p.move(m, 1, 0), l); R_(X + 2, T - h - 2, X + w - 1, T - h, 6); R_(X + 2, T - h + 6, X + 3, T - 3, 22)          # two flasks
    lx = e - 11; R_(lx - 6, T - 15, lx + 7, T, 3); R_(lx - 4, T - 13, lx + 5, T - 2, 12); R_(lx - 4, T - 13, lx - 2, T - 2, 14); R_(lx, T - 15, lx + 1, T, 4); R_(lx - 7, T - 17, lx + 8, T - 15, 5); R_(lx - 7, T - 17, lx + 8, T - 16, 7); R_(lx - 3, T - 19, lx + 4, T - 17, 4); p.line([(lx - 4, T - 19), (lx, T - 24), (lx + 4, T - 19)], 5)          # a lamp to carry, out
    q = (a - 2, FL - 56, e + 2, FL); m = p.a >= 0; p.put(nd.binary_dilation(m) & ~m & (y < FL - 1) & (y > FL - 52), 2); p.a[~o & (y < FL)] = -1; cut(p.a, *q, 'counter'); out.append(dict(files=['counter'], at=AT_(q[0], q[3]), size=[q[2] - q[0], q[3] - q[1]], order='as the lamp: behind the merchant and him, no collider'))
    json.dump(dict(units='16 dots = 1 unit', at='lower left corner in the scene', pieces=out), open(f'{OUT}/shop_pieces.json', 'w'), indent=1); return out
if __name__ == '__main__': outside(); [print(q) for q in live()]
