# The passages between two places: one drawing, hung in both scenes, dark in the middle (Assets/Scripts/World/Door/Throat.cs says why).
#   py -3 throat.py   -> Assets/Sprites/Pixel/Places/Throats/<From>_<To>.png and a look in Temp/places/
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, noise, curve, edge
import greenhouse as gh
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = f'{ROOT}/Assets/Sprites/Pixel/Places/Throats'; os.makedirs(OUT, exist_ok=True); os.makedirs(f'{ROOT}/Temp/places', exist_ok=True)
D, NIGHT = 16, '07060a'
def clumps(seed): return .55 * noise(23, 2, seed) + .3 * noise(9, 2, seed + 1) + .15 * noise(4, 1, seed + 2)          # it goes in patches, never in a weave
def big(m, least=90):                                    # no single specks, neither in it nor around it
    from scipy import ndimage as nd
    for v in (True, False): l, k = nd.label(m == v); s = nd.sum(np.ones(m.shape), l, np.arange(k + 1)); m = np.where((l > 0) & (s[l] < least), not v, m)
    return m
def rise(v, a, b): return np.clip((v - a) / (b - a), 0, 1)
def abbey_town(above=36, below=26, wide=48):            # down the shaft of the abbey, out of the wood of the great branch
    w.size(wide * D, (above + below) * D); p = Pic(); d = w.yy / D - above + .5 / D; x = (w.xx + .5) / D - wide / 2
    n = clumps(3); n = (n - n.min()) / (n.max() - n.min())
    p.put(n < rise(d, -35.5, -26) * 1.02, NIGHT); p.put(d > -26, NIGHT)
    # roots that reached into the shaft and found nothing. The last ones are hardly there.
    for i, (s, y, L, drop) in enumerate(((-1, -33.5, 3.4, 2.2), (1, -31.6, 4.4, 1.4), (-1, -29.6, 2.6, 3.4), (1, -27.6, 3.2, 2.6), (-1, -25.4, 4.2, 1.8), (1, -23.4, 2.4, 2.8))):
        c = ('2a3036', '22272c', '1b2025', '15191e', '111419', '0c0e13')[i]; X = lambda v: (v + wide / 2) * D; Y = lambda v: (v + above) * D
        r = curve([(X(s * 4.6), Y(y)), (X(s * (4 - L * .45)), Y(y + drop * .15)), (X(s * (4 - L * .85)), Y(y + drop * .55)), (X(s * (4 - L)), Y(y + drop))]); [p.line([tuple(a), tuple(b)], c, 3 if k < len(r) * .4 else 2 if k < len(r) * .75 else 1) for k, (a, b) in enumerate(zip(r[:-1], r[1:]))]
        a = r[len(r) // 2]; p.line([tuple(a), (a[0] - s * 6, a[1] + 16)], c); p.line([tuple(r[len(r) // 3]), (r[len(r) // 3][0] - s * 3, r[len(r) // 3][1] + 22)], c)
    # the wood comes out of the dark, lit from below: first the rings, then the edge of the hole
    yy = (d - below) * D; g = (yy + 10 * np.sin(w.xx / 41.) + 6 * noise(26, 2, 6)) % 12; n2 = clumps(11); n2 = (n2 - n2.min()) / (n2.max() - n2.min()); on = n2 < rise(d, 16.6, 24.5) * 1.05
    hw = 4 - rise(d, 18, below - .5); e = np.abs(x - .5 * np.sin(yy / 19.) * rise(d, 18, 22)); hole = e < hw
    p.put(on & ~hole, '1d1017'); p.put(on & ~hole & (g < 2.4) & (n2 < rise(d, 18.5, 25.5) * 1.05), '35202a')
    p.put(on & hole, '150a10'); p.put(hole & (n2 < rise(d, 19.5, 26.5)), '1f0f16'); p.put(hole & (n2 < rise(d, 22, 30)), '2b141c')
    rim = ~hole & (e < hw + 2.2 / D); p.put(rim & (n2 < rise(d, 17.6, 21.5) * 1.02), '4d2c30'); p.put(rim & (n2 < rise(d, 21, 25) * 1.02), '8d4738')
    return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])
def town_glass(half=26, high=14):                        # out of the wood of the great branch into the glass house. Lit, and never see-through: it is the same on both sides
    w.size(half * 2 * D, high * 2 * D); p = Pic('1d1017'); xx, yy = w.xx, w.yy; x = (xx + .5) / D - half; Y = lambda v: (high - v) * D; X = lambda v: (v + half) * D
    n = clumps(41); n = (n - n.min()) / (n.max() - n.min()); t = big(n < rise(x, -11, 9) * 1.04)             # where it is no longer wood
    roof = Y(4.4) + 7 * (1 - rise(x[:1], -26, -19)) - 5 * noise(29, 2, 9)[:1] * (1 - rise(x[:1], -4, 6)) - 30 * rise(x[:1], 2, 20) ** 1.5; ground = np.full(xx.shape[1], Y(-4.)); inside = (yy > roof) & (yy < ground[None])
    # the wood around it, ring on ring
    k = noise(26, 2, 6); g = (yy + 10 * np.sin(xx / 41.) + 6 * k) % 12; p.put(g < 2.4, '35202a'); p.put((g < 1.1) & (yy > Y(-4.8)) & (yy < Y(-7)), '6b3b35')
    # ... and what takes its place: over him the foot of the iron, under him feathers
    up = t & (yy <= roof); p.put(up, gh.IRON); c = ((xx - X(6)) * .9 + (yy - Y(9)) * .35) % 58; p.put(up & (c < 3), gh.IRONLIT); p.put(up & (c >= 3) & (c < 5), '0e1a14'); p.put(up & (np.hypot(c - 14, (yy % 26) - 13) < 2.2), gh.BAR)
    dn = t & (yy >= ground[None]); gh.feathers(p, dn, X(40), Y(-46), 24, 34)
    # the wall behind him: gouges, and then panes that bring the first daylight
    wall = inside; p.put(wall, '2e161c'); p.put(wall & ((xx + (yy // 9) * 5) % 13 < 1.2), '3f2026'); p.put(wall & (yy > Y(-3)), '3a1c21')
    for cx in (-22.4, -16.2): B, C = X(cx), Y(0); [p.poly(curve([(B, C + 12), (B + s * 5, C - 2), (B + s * 15, C - 19), (B + s * 13, C - 4), (B + s * 7, C + 12)]).tolist(), '5a3029' if s > 0 else '4a2529') for s in (-1, 1)]; p.poly([(B - 4, C - 6), (B + 4, C - 6), (B + 6, C + 16), (B, C + 26), (B - 6, C + 16)], '5a3029'); p.poly([(B - 3, C - 13), (B + 3, C - 13), (B + 2, C - 5), (B - 2, C - 5)], '5a3029')
    B = X(-19.3); p.line([(B, Y(4.8)), (B, Y(2.6))], '1d0d12'); p.poly([(B - 4, Y(2.6)), (B + 4, Y(2.6)), (B + 5, Y(1.9)), (B - 5, Y(1.9))], '1d0d12'); p.put((np.abs(xx - B) < 3) & (yy > Y(2.5)) & (yy < Y(2.0)), 'f2b85a')
    q = Pic(); gh.fan(q, wall, X(30), Y(34), 13., 52, 60, 21, .16, 3.0); see = wall & big(n < rise(x, -9, 7) * 1.04); p.a[see] = q.a[see]; crack = see & ~(np.roll(see, 2, 1) & np.roll(see, -2, 1) & np.roll(see, 2, 0) & np.roll(see, -2, 0)) & (x < 5) & (yy > roof + 3) & (yy < ground[None] - 2); p.put(crack, '1d0d12')
    # the iron was there before the wood: it looks out of it like roots, long before there is any glass
    for x0, top, lean, h in ((-15.2, 4.6, 2.4, 3.2), (-10.6, 4.7, 3.0, 8.9), (-5.4, 4.8, 3.4, 8.9), (-.4, 5., 3.6, 9.2), (4.8, 5.6, 3.6, 9.8), (10.2, 6.6, 3.4, 10.8), (16., 7.8, 3.0, 12.)):
        r = curve([(X(x0 + lean), Y(top)), (X(x0 + lean * .45), Y(top - h * .3)), (X(x0 + lean * .1), Y(top - h * .65)), (X(x0), Y(max(top - h, -4.)))]).tolist(); p.line(r, '0e1a14', 8); p.line(r, gh.IRON, 6); p.line([(a - 2, b) for a, b in r], gh.IRONLIT, 1)
        if h > 5: p.put((np.abs(xx - X(x0)) < 7) & (yy > Y(-3.5)) & (yy < Y(-4)), gh.IRON); p.put((np.abs(xx - X(x0)) < 7) & (yy > Y(-3.5)) & (yy < Y(-3.42)), gh.IRONLIT)
    # daylight on the floor and in the air, more with every step
    for x0, wd, kk in ((-3.5, 1.6, 1.12), (3.2, 2.6, 1.16), (11.5, 3.4, 1.20), (19., 4.4, 1.22)): m = inside & (xx > X(x0) - (yy - Y(4)) * .34) & (xx < X(x0 + wd) - (yy - Y(4)) * .26); p.shade(m, (kk, kk, 1.02))
    # the floor: worn wood, then moss, then moss on feathers
    rim = (yy >= ground[None]) & (yy < ground[None] + 2); p.put(rim & ~t, 'b5623c'); p.put((yy >= ground[None] + 2) & (yy < ground[None] + 4) & ~t, '5d2a30'); m = (yy >= ground[None]) & (yy < ground[None] + 2 + 14 * rise(x, -7, 1) * (.4 + noise(9, 2, 5)[:1])) & (x > -6.6); gh.moss(p, m, ground[None], 14, -1, 12)
    top = (yy <= roof) & (yy > roof - 2); p.put(top & ~t, '8d4738'); p.put(top & t, gh.IRONLIT)
    for x0, L, sd in ((-7.4, 26, 1), (-1.6, 40, 2), (2.6, 24, 3), (7.6, 52, 4), (13.4, 34, 5), (19.4, 60, 6), (23.6, 38, 7)): gh.ivy(p, X(x0), roof[0][int(X(x0))], L, sd)
    for x0, r in ((14.6, 15), (17.4, 10), (24., 19)): gh.bush(p, X(x0), Y(-4) - r * .55, r, '3f5a36' if r > 12 else '4d6b40')
    m = (yy >= ground[None]) & (x >= 11); gh.feathers(p, m & (yy > ground[None] + 14), X(40), Y(-46), 24, 34); gh.moss(p, m, ground[None], 14, -1, 12)
    p.m[:] = True; return np.dstack([p.a, np.full(p.m.shape, 255, 'u1')])
def street_glass(half=26, high=11.5):                    # out of the harbour wall of the drowned street into the bird the glass house stands on. The stones lie as in the wall over there, the feathers as in her belly
    w.size(half * 2 * D, int(high * 2 * D)); p = Pic('2d3a42'); xx, yy = w.xx, w.yy; x = (xx + .5) / D - half; Y = lambda v: (high - v) * D; X = lambda v: (v + half) * D; q = lambda gx, gy: ((gx - 76) * D, (23.5 - gy) * D)
    n = clumps(61); n = (n - n.min()) / (n.max() - n.min()); t = big(n < rise(x, -13, 9) * 1.05, 160); BIRD = ('3a2316', '4a2e1b', '5c3b22', '1c110c', '7d5830')
    a, b = xx + 16, yy + 80; row = np.floor(b / 14.); st = ((a + 17 * (row % 2)) // 34).astype(int); k = np.random.default_rng(9).random((120, 60))[np.clip(row, 0, 119).astype(int), np.clip(st, 0, 59)]
    p.put(k > .7, '3a4a52'); p.put(k < .28, '222d34'); p.put((b % 14 < 1) | ((a + 17 * (row % 2)) % 34 < 1), '141c22')
    # the harbour gets darker the deeper he is in the wall, and there is moss where the wet comes through
    far = rise(x, -26, -6) + .2 * (n - .5); [p.shade((far > v) & ~t, (kk, kk, kk)) for v, kk in ((.3, .88), (.6, .86), (.85, .84))]
    gh.feathers(p, t, *q(162, 60), 24, 34, BIRD); lip = ~t & (np.roll(t, 3, 1) | np.roll(t, -3, 1) | np.roll(t, 3, 0) | np.roll(t, -3, 0)); p.put(lip, '0e1417'); p.put(t & ~np.roll(t, 3, 1) & (n > .3), '9a6c3a')
    # the way through: square and built at first, then round and grown
    roof = Y(5.5) + 26 * (1 - np.sqrt(np.clip(1 - ((a[0] - 40) / 40.) ** 2, 0, 1))) * (a[0] < 40); r0 = Y(4.4) + 9 * np.sin(x[0] * .55) + 6 * (noise(17, 2, 4)[0] - .5); u = rise(x[0], -9, 2); u = u * u * (3 - 2 * u); roof = np.round(roof * (1 - u) + r0 * u); ground = Y(-4.)
    inside = (yy > roof[None]) & (yy < ground); wall = inside
    p.put(wall, '101a20'); m = wall & (k > .55); p.put(m, '14212a'); p.put(wall & ((b % 14 < 1) | ((a + 17 * (row % 2)) % 34 < 1)), '0b1318')
    s_ = wall & big(n < rise(x, -14, 5) * 1.05, 160); p.put(s_, '1e1216'); gh.feathers(p, s_, *q(150, 48), 30, 44, ('1e1014', '241014', '2b151a', '170a0d', '3a1d20')); fade = clumps(77); fade = (fade - fade.min()) / (fade.max() - fade.min()); p.put(wall & big(fade < rise(x, 8, 22) * 1.05, 120), '241014')
    # one lamp somebody still fills, and what it shows of the wall
    lx = -17.5; d = np.hypot((xx - X(lx)) / 1.25, yy - Y(1.6)) + 9 * (noise(26, 2, 12) - .5); [p.put(wall & (d < rr) & ~s_, c) for rr, c in ((104, '1a2a2e'), (74, '27393a'), (46, '3d4d42'), (26, '6b6a48'))]; g = wall & ((b % 14 < 1) | ((a + 17 * (row % 2)) % 34 < 1)) & (d < 104) & ~s_; p.put(g, '13201f'); p.put(g & (d < 60), '1f2e2c')
    p.line([(X(lx), roof[int(X(lx))]), (X(lx), Y(2.5))], '0a1114', 3); p.poly([(X(lx) - 6, Y(2.5)), (X(lx) + 6, Y(2.5)), (X(lx) + 8, Y(2.1)), (X(lx) - 8, Y(2.1))], '0a1114'); p.poly([(X(lx) - 5, Y(2.1)), (X(lx) + 5, Y(2.1)), (X(lx) + 4, Y(1.1)), (X(lx) - 4, Y(1.1))], 'ffd37a'); p.put((np.abs(xx - X(lx)) < 2) & (yy > Y(1.95)) & (yy < Y(1.3)), 'fff3c4'); p.poly([(X(lx) - 6, Y(1.1)), (X(lx) + 6, Y(1.1)), (X(lx) + 4, Y(.85)), (X(lx) - 4, Y(.85))], '0a1114')
    # beams of the harbour, and a grate that she has pushed out of the wall in her sleep
    for v in (-24.2, -21.6, -13.4, -10.8): p.line([(X(v), roof[int(X(v))]), (X(v), Y(3.6))], '0a1114', 4)
    p.line([(X(-25.2), Y(3.6)), (X(-9.6), Y(3.6))], '0a1114', 3); p.line([(X(-25.2), Y(3.6) - 2), (X(-9.6), Y(3.6) - 2)], '34464a', 1)
    for i, v in enumerate((-7.2, -6.0, -4.8, -3.6)): p.line(curve([(X(v), roof[int(X(v))] - 3), (X(v + .5 + i * .22), Y(1.8)), (X(v + .3 + i * .5), Y(-1.2 + i * .35))]).tolist(), '0a1114', 4); p.line(curve([(X(v) - 1, roof[int(X(v))] - 3), (X(v + .5 + i * .22) - 1, Y(1.8)), (X(v + .3 + i * .5) - 1, Y(-1.2 + i * .35))]).tolist(), '4d5a55', 1)
    # quills that came through the wall: the first thing of her he sees
    for v, y0, L, sl in ((-11.5, -4.0, 3.4, .5), (-8.6, -4.0, 5.2, .8), (-2.2, -4.0, 4.2, -.6), (3.4, -4.0, 3.2, .6)):
        c = curve([(X(v), Y(y0)), (X(v + sl * .4), Y(y0 + L * .5)), (X(v + sl * 1.4), Y(y0 + L))]); L_ = len(c)
        for side, col, lit in ((-1, '6b4526', '9a6c3a'), (1, '4a2e1b', '5c3b22')):
            f = [(cx, cy, np.sin(np.clip((i / L_ - .2) / .8, 0, 1) * np.pi) ** .6 * (11 - 3 * ((i // 9) % 2 == 1) * (i % 9 < 4))) for i, (cx, cy) in enumerate(c) if i / L_ > .2]; p.poly([(a_, b_) for a_, b_, _ in f] + [(a_ + side * e, b_ + e * .6) for a_, b_, e in f[::-1]], col); p.line([(a_ + side * e, b_ + e * .6) for a_, b_, e in f], lit, 1)
        p.line(c.tolist(), 'e0b070', 2)
    # one ray of green day from the glass house over her, down through a gap in the feathers
    gx = 9.; m = inside & (xx > X(gx) - (yy - Y(4.4)) * .30) & (xx < X(gx + 1.3) - (yy - Y(4.4)) * .16); p.put(m, '2e3a22'); m2 = inside & (xx > X(gx + .35) - (yy - Y(4.4)) * .25) & (xx < X(gx + 1.) - (yy - Y(4.4)) * .19); p.put(m2, '55662f'); p.put(m & (np.random.default_rng(6).random(m.shape) > .996), 'd9de94')
    gap = (yy <= roof[None] + 1) & (yy > roof[None] - 30) & (np.abs(xx - X(gx + .75) - (roof[None] - yy) * .25) < 8 - (roof[None] - yy) * .12); p.put(gap, 'a9bf5e'); p.put(gap & (np.abs(xx - X(gx + .75) - (roof[None] - yy) * .25) < 4), 'e6dd9c')
    # roots of her feathers through the roof, as in the big room behind
    r = np.random.default_rng(12)
    for i in range(26): v = r.uniform(-1, 25.6); L = r.uniform(.8, 2.9); x0, y0 = X(v), roof[int(X(v))] - 6; c = ('5a2a22', '3a1a1a', '1c0c10')[i % 3]; c_ = curve([(x0, y0), (x0 + r.integers(-6, 7), y0 + L * 9), (x0 + r.integers(-10, 11), y0 + L * D)]).tolist(); p.line(c_, c, 5 - i % 3); p.line([(a_ - 1, b_) for a_, b_ in c_[:len(c_) * 2 // 3]], '8a4a34' if i % 3 == 0 else '4a2220', 1)
    # the floor: wet slabs, then feathers. The same bright line as on both sides
    v = big(n < rise(x, -12, 2) * 1.05, 160) & (x > -11); rim = (yy >= ground) & (yy < ground + 2); p.put((yy < ground) & (yy >= ground - 2) & ~v & inside, 'c3dcd4'); p.put(rim & ~v, '7f9f9a'); p.put(rim & v, 'e08a4a'); p.put((yy >= ground + 2) & (yy < ground + 6) & v, '7d4a2a'); p.put((yy < ground) & (yy >= ground - 2) & (x > 1), '241014'); p.put(rim & (x > 1), 'e08a4a')
    for v, wd in ((-22.6, 1.5), (-14.2, 2.2)): m = (np.hypot((xx - X(v)) / (wd * D), (yy - ground - 1) / 5.) < 1) & (yy >= ground - 2); p.put(m, '1f3f42'); p.put(m & (yy < ground + 1), '9fd0c0')
    top = inside & ~np.roll(inside, 1, 0); p.put(top & ~t, '05090c'); p.put((yy <= roof[None]) & (yy > roof[None] - 2) & t, '9a6c3a')
    p.m[:] = True; return np.dstack([p.a, np.full(p.m.shape, 255, 'u1')])
def street_engine(half=26, high=11.5):                   # out of the bottom of the drowned street into the machine that used to pump it dry. Left the engine (its middle 240, 11), right the street (-21.75, 11)
    import engine as en
    w.size(half * 2 * D, int(high * 2 * D)); p = Pic('1f1014'); xx, yy = w.xx, w.yy; x = (xx + .5) / D - half; Y = lambda v: (high - v) * D; X = lambda v: (v + half) * D
    n = clumps(41); n = (n - n.min()) / (n.max() - n.min()); stone = big(n < rise(x, -7, 9) * 1.05, 200)
    a, b = xx - 764, yy + 472; row = np.floor(b / 14.); st = ((a + 17 * (row % 2)) // 34).astype(int); k = np.random.default_rng(6).random((120, 60))[np.clip(row, 0, 119).astype(int), st % 60]; joint = (b % 14 < 1) | ((a + 17 * (row % 2)) % 34 < 1)
    roof = Y(5.5 - 2.5 * (lambda u: u * u * (3 - 2 * u))(rise(x[0], -8, 4))); roof = np.where(x[0] > 6, Y(3) + 26 * (1 - np.sqrt(np.clip(1 - ((x[0] - 21.5) / 9.) ** 2, 0, 1))) * (x[0] > 21.5), roof); roof = np.round(roof); ground = Y(-4.); inside = (yy > roof[None]) & (yy < ground)
    # the rock of both: iron plates run on from the engine, wet stones from the wall of the street
    en.iron(p, np.ones(xx.shape, bool), 214, -.5); wet = rise(x, 2, 20) + .3 * (n - .5)
    p.put(stone, '222d34'); p.put(stone & (k > .7), '2d3a42'); p.put(stone & (k < .28), '1a2329'); g = stone & (wet > .55); p.put(g, '223c36'); p.put(g & (k > .7), '2e5046'); p.put(g & (k < .28), '182c28'); p.put(stone & joint, '101a1c')
    lip = ~stone & (np.roll(stone, 3, 1) | np.roll(stone, -3, 1) | np.roll(stone, 3, 0) | np.roll(stone, -3, 0)); p.put(lip, '0d070a'); p.put(lip & np.roll(lip, 1, 0) & ~np.roll(stone, 3, 0), '4d2c2c')
    # the wall behind the way: the same two, darker, and the light of the fires on it from the left
    back = inside; c = back & stone; p.put(back & ~stone, '1a0d11'); q = back & ~stone; p.put(q & ((xx % 64 < 2) | (yy % 52 < 1)), '0d070a'); p.put(q & (xx % 64 == 2), '35191c'); p.put(q & (yy % 52 > 4) & (yy % 52 < 8) & (xx % 16 > 6) & (xx % 16 < 10), '35191c')
    p.put(c, '14201f'); p.put(c & (k > .6), '1a2a28'); p.put(c & (k < .25), '0f1918'); p.put(c & joint, '0b1213')
    f = rise(-x, 2, 26) + .24 * (n - .5) - np.abs(yy - Y(-1)) / 420.; [p.put(q & (f > v) & ~((xx % 64 < 2) | (yy % 52 < 1)), c_) for v, c_ in ((.10, '2a1216'), (.34, '421a18'), (.58, '61251b'), (.80, '8a3a20'))]; p.put(q & (f > .1) & (yy % 52 > 4) & (yy % 52 < 8) & (xx % 16 > 6) & (xx % 16 < 10), '8d4a2e')
    d = rise(x, 12, 26) + .2 * (n - .5); [p.put(c & (d > v) & ~joint, c_) for v, c_ in ((.3, '1f3a3c'), (.62, '2a4d50'))]
    # what drained the street: one great pipe, broken where the stone begins. Something green has grown out of it
    P = lambda v: Y(2.1) + 0 * v; m = inside & (np.abs(yy - P(xx)) < 17) & (xx < X(4.6) + 5 * np.sin(yy / 3.)); v = yy - P(xx); p.put(m, '4d2622'); p.put(m & (v < -6) & (v > -11), '8d5040'); p.put(m & (v > 8), '2a1418'); p.put(m & (v > 15), 'c4502a'); s = m & (xx % 88 < 10); p.put(s, '5e3430'); p.put(s & (v < -6) & (v > -11), 'a5644a'); p.put(m & (xx % 88 == 10), '140a0e')
    hole = inside & (np.hypot((xx - X(4.7)) / .42, yy - P(xx)) < 16); p.put(hole, '0b0709'); p.put(inside & (np.abs(np.hypot((xx - X(4.7)) / .42, yy - P(xx)) - 16.5) < 1.2), '8d5040')
    for i in range(7): u = X(4.7) + (i - 3) * 1.6; L = (34, 52, 26, 60, 40, 22, 46)[i]; p.line(curve([(u, Y(2.1) + 8), (u + 4 + i % 3, Y(2.1) + 8 + L * .5), (u + 1 - i % 2 * 3, Y(2.1) + 8 + L)]).tolist(), ('3f6b4a', '2e5046', '55875a')[i % 3], 3 - i % 2)
    p.put(inside & (np.hypot((xx - X(5.2)) / 26., (yy - ground + 1) / 4.) < 1), '2a4d50'); p.put((yy == int(ground) - 4) & (np.abs(xx - X(5.2)) < 12), '9fd0c0')
    # ribs of iron that hold the stone up, a wheel somebody shut and nobody opened again, a lamp that still burns
    for v in (-22, -14.5, -7, .5, 10., 17.5):
        r0 = roof[int(X(v))]; m = (np.abs(xx - X(v)) < 5) & (yy > r0) & (yy < ground); c1, c2 = (('2b171b', '6a2f20') if v < 6 else ('141f20', '3d5a56')); p.put(m, c1); p.put(m & (xx < X(v) - 3), c2); p.put((np.abs(xx - X(v)) < 9) & (yy > r0) & (yy < r0 + 6), c1); p.put((np.abs(xx - X(v)) < 9) & (yy > ground - 7) & (yy < ground), c1); p.put((np.abs(xx - X(v)) < 9) & (np.abs(yy - ground + 7) < 1), c2)
    lx = 13.7; d = np.hypot((xx - X(lx)) / 1.2, yy - Y(1.1)) + 8 * (noise(24, 2, 12) - .5); [p.put(c & (d < r_) & ~joint, c_) for r_, c_ in ((92, '20302c'), (64, '33443a'), (40, '55603f'), (22, '8a8250'))]; p.put((np.abs(xx - X(lx)) < 1.5) & (yy > roof[None]) & (yy < Y(1.7)), '0a1114'); p.poly([(X(lx) - 7, Y(1.5)), (X(lx) + 7, Y(1.5)), (X(lx) + 4, Y(1.9)), (X(lx) - 4, Y(1.9))], '0a1114'); p.put((np.abs(xx - X(lx)) < 5) & (yy > Y(1.5)) & (yy < Y(.7)), 'ffd37a'); p.put((np.abs(xx - X(lx)) < 2) & (yy > Y(1.4)) & (yy < Y(.9)), 'fff3c4'); p.put((np.abs(xx - X(lx)) < 6) & (np.abs(yy - Y(.65)) < 1.5), '0a1114')
    r = np.hypot(xx - X(-10.7), yy - Y(-.9)); m = inside & (r < 22) & (r > 17); p.put(m, 'a8402c'); p.put(m & (r > 20) & (yy < Y(-.9) - 5), 'e0785a'); p.put(inside & (r < 18) & ((np.abs(xx - X(-10.7)) < 2) | (np.abs(yy - Y(-.9)) < 2)), '8a3324'); p.put(r < 5, 'e0785a'); p.put((np.abs(xx - X(-10.7)) < 3) & (yy > P(xx) + 16) & (yy < Y(-.9) - 20), '4d2622')
    # the floor: slabs with weed, then a grate with fire under it. Brass where the engine begins
    fl = yy >= ground; s = big(n < rise(x, -3, 7) * 1.05, 160); e = fl & ~s; dp = yy - ground; p.put(e & (dp > 4) & (dp < 17), '1a0c10'); q = e & (dp > 6) & (dp < 15) & (xx % 18 < 12); p.put(q, 'c4502a'); p.put(q & (dp > 9), 'e8772c'); p.put(q & (dp > 12), 'ffb347'); p.put(e & (dp < 4), 'b07a48'); p.put(e & (dp >= 3) & (dp < 4), '6b4030'); p.put(e & (dp < 1), 'f0c07c')
    h = fl & s; row2 = np.floor(dp / 9.); st2 = ((xx - 764 + 9 * (row2 % 2)) // 18).astype(int) % 400; t2 = np.random.default_rng(8).random((40, 400))[np.clip(row2, 0, 39).astype(int), st2]; b_ = h & (dp < 40); p.put(b_, '34463f'); p.put(b_ & (t2 > .7), '455b4e'); p.put(b_ & (t2 < .25), '28382f'); p.put(b_ & ((dp % 9 == 8) | ((xx - 764 + 9 * (row2 % 2)) % 18 == 0)), '141f1e'); p.put(h & (dp < 2), 'a8c79a'); p.put(h & (dp >= 2) & (dp < 3), '5f7d63')
    p.put(inside & ~np.pad(inside, ((2, 0), (0, 0)))[:-2], '05090c'); m = ~inside & np.pad(inside, ((0, 2), (0, 0)))[2:] & (yy < Y(0)); p.put(m & ~stone, 'e8772c'); p.put(m & stone, '5f7d63')
    p.m[:] = True; return np.dstack([p.a, np.full(p.m.shape, 255, 'u1')])
def engine_sky(half=26, high=11.5):                      # out of the engine up into the tied-down sky. Left the engine (its middle 258, 82), right the sky (26, 16). The drum in here winds the chains the towers hang on: that is what the engine is for
    import engine as en, sky as sk
    w.size(half * 2 * D, int(high * 2 * D)); p = Pic('1f1014'); xx, yy = w.xx, w.yy; x = (xx + .5) / D - half; Y = lambda v: (high - v) * D; X = lambda v: (v + half) * D
    n = clumps(57); n = (n - n.min()) / (n.max() - n.min()); stone = big(n < rise(x, -9, 6) * 1.05, 200); ground = Y(-4.); roof = np.round(np.where(x[0] < -2, Y(4.), Y(4.) - 14 * np.sqrt(np.clip(1 - (((x[0] + 2) % 9 - 4.5) / 4.) ** 2, 0, 1)))); roof = np.where(x[0] > 24.4, Y(4.), roof); inside = (yy > roof[None]) & (yy < ground)
    v = yy - ground; row = np.floor(v / 12.); o = (row % 2) * 12; k = np.random.default_rng(12).random((60, 60))[row.astype(int) % 60, ((xx + o) // 24).astype(int) % 60]; joint = (v % 12 < 1) | ((xx + o) % 24 < 1); warm = rise(-x, 0, 22)
    # iron runs over into stone
    en.iron(p, np.ones(xx.shape, bool), 219, -.5); p.put(stone, sk.MID); p.put(stone & (k > .8), sk.LIGHT); p.put(stone & (k < .22), sk.LOW); dim = stone & (x < 2 + 6 * (n - .5)); p.put(dim, '4a4456'); p.put(dim & (k > .8), '5a5064'); p.put(dim & (k < .22), '3a3448'); p.put(stone & joint, sk.SEAM)
    lip = ~stone & (np.roll(stone, 3, 1) | np.roll(stone, -3, 1) | np.roll(stone, 3, 0) | np.roll(stone, -3, 0)); p.put(lip, '0d070a'); p.put(lip & np.roll(lip, 1, 0) & ~np.roll(stone, 3, 0), '4d2c2c')
    # the wall behind him: warm from the fires on the left, and blue where the day comes in
    q = inside & ~stone; c = inside & stone; plate = (xx % 64 < 2) | (yy % 52 < 1); p.put(q, '1f1014'); f = rise(-x, 2, 26) + .24 * (n - .5) - np.abs(yy - Y(-1)) / 420.; [p.put(q & (f > a), c_) for a, c_ in ((.10, '2a1216'), (.34, '421a18'), (.58, '61251b'), (.80, '8a3a20'))]; p.put(q & plate, '0d070a'); p.put(q & (xx % 64 == 2), '35191c'); p.put(q & (yy % 52 > 4) & (yy % 52 < 8) & (xx % 16 > 6) & (xx % 16 < 10), '5a2c26')
    d = rise(x, -6, 20) + .16 * (n - .5); [p.put(c & (d > a), c_) for a, c_ in ((-9, '221c2e'), (.22, '272840'), (.48, '2f3654'), (.74, '3a4668'))]; p.put(c & (k > .8) & (d > .3), '46547a'); p.put(c & joint, '171a2e')
    # what is broken out of it: the sky, bigger with every hole. The last is as wide as he could wish
    sky = np.zeros(xx.shape, bool)
    for hx, r_, hy in ((-1.6, 1.0, .4), (4.2, 1.7, .2), (11.4, 2.5, 0.), (19.4, 3.2, -.2)): a = np.hypot((xx - X(hx)) / 1.25, (yy - Y(hy)) * (1.02 if hx < 15 else .95)) + 20 * (n - .5); sky |= inside & (a < r_ * D) & (yy < ground - 9)
    s2 = nd_open(sky); y_ = (yy - Y(4)) / (8. * D) + .10 * (noise(60, 2, 5) - .5); [p.put(s2 & (y_ > a), c_) for a, c_ in ((-9, '26456f'), (.26, '3a6189'), (.46, '6289a3'), (.62, 'a3b7ae'), (.74, 'e6d9a8'))]
    r = np.random.default_rng(3); h = np.full(xx.shape, 1e9)
    for i in range(34): h = np.minimum(h, np.hypot(xx - (300 + i * 17 + r.integers(-6, 7)), (yy - (Y(-2.9) + r.integers(-4, 9))) * 1.15) - r.integers(9, 20))
    [p.put(s2 & (h < -a), c_) for a, c_ in ((0, 'e9d6b0'), (2, '8f8a9c'), (6, '5d6284'))]; p.put(s2 & (h > 2) & (np.hypot((xx - X(20.6)), yy - Y(-1.4)) < 11), 'fff3c4')
    rim = inside & ~s2 & (np.pad(s2, ((0, 3), (0, 0)))[3:] | np.pad(s2, ((3, 0), (0, 0)))[:-3] | np.pad(s2, ((0, 0), (3, 0)))[:, :-3] | np.pad(s2, ((0, 0), (0, 3)))[:, 3:]); p.put(rim, '171a2e'); p.put(rim & np.pad(s2, ((3, 0), (0, 0)))[:-3], 'e8d8b0'); p.put(rim & np.pad(s2, ((0, 0), (0, 2)))[:, 2:] & ~np.pad(s2, ((3, 0), (0, 0)))[:-3], '8fa0b4')
    # the drum and the three chains that go out of here into the sky
    X0, Y0 = X(-13.5), Y(.7); a = np.hypot(xx - X0, yy - Y0); p.put(inside & (a < 46), '0d070a'); p.put(inside & (a < 44), '4d2622'); t = np.arctan2(yy - Y0, xx - X0); p.put(inside & (a < 40) & (a > 14) & (np.abs(np.sin(t * 3)) > .32), '2a1418'); p.put(inside & (a > 40) & (a < 44) & (yy < Y0), 'b0603a'); p.put(inside & (a < 14), '8d5040'); p.put(inside & (a < 14) & (yy < Y0 - 5), 'c98f4a'); p.put(inside & (a < 5), '140a0e'); [p.put(inside & (np.abs(a - q_) < 1), '6b4030') for q_ in (24, 32)]
    for i, (y0, y1) in enumerate(((3.2, 3.3), (2.5, 2.2), (-1.7, -1.9))): sk.link(p, (X0 + 14, Y(y0)), (X(26.5), Y(y1)), ('2c2434', '8f8494') if i != 1 else ('2c3550', '8fa3c0'), 1.15)
    for v_ in (-25., -20.5, -8.3): m = (np.abs(xx - X(v_)) < 6) & inside; p.put(m, '2b171b'); p.put(m & (xx < X(v_) - 3), '6a2f20'); e = (np.abs(xx - X(v_)) < 10) & inside & ((yy < roof[None] + 7) | (yy > ground - 8)); p.put(e, '2b171b'); p.put(e & (np.abs(yy - ground + 8) < 1), '6a2f20')
    # jamb of the last arch: outside is day
    m = inside & (x > 24.5); p.put(m, sk.LOW); p.put(m & (k > .7), sk.MID); p.put(m & joint, sk.SEAM); p.put(m & (x > 25.75), 'b9ab98'); p.put(m & (x < 24.62), '171a2e')
    [p.line([(X(a_), Y(b_)), (X(a_ + L), Y(b_ + L * .06))], '9fb6c4') for a_, b_, L in ((7, 1.4, 3), (12.6, -.9, 3.6), (16, 2., 4), (20, .5, 3.4), (2, -2., 2))]
    # the floor: a grate over the fire, then flagstones with a cream edge
    fl = yy >= ground; s_ = big(n < rise(x, -5, 5) * 1.05, 160); e = fl & ~s_; dp = v; p.put(e & (dp > 4) & (dp < 17), '1a0c10'); q = e & (dp > 6) & (dp < 15) & (xx % 18 < 12); p.put(q, 'c4502a'); p.put(q & (dp > 9), 'e8772c'); p.put(q & (dp > 12), 'ffb347'); p.put(e & (dp < 4), 'b07a48'); p.put(e & (dp >= 3) & (dp < 4), '6b4030'); p.put(e & (dp < 1), 'f0c07c')
    g = fl & s_ & (dp < 9); p.put(g, sk.LIGHT); p.put(g & (dp < 3), sk.CREAM); p.put(g & (dp >= 3) & (dp < 4), 'a89a86'); p.put(g & (dp >= 7), sk.SEAM); p.put(g & (dp >= 3) & (xx % 34 < 1), sk.SEAM)
    m = ~inside & np.pad(inside, ((0, 2), (0, 0)))[2:] & (yy < Y(0)); p.put(m & ~stone, 'e8772c'); p.put(m & stone, 'a89a86'); p.put(inside & ~np.pad(inside, ((2, 0), (0, 0)))[:-2], '0b0a14')
    p.m[:] = True; return np.dstack([p.a, np.full(p.m.shape, 255, 'u1')])
def nd_open(m): from scipy import ndimage as nd; return big(nd.binary_opening(m, iterations=3), 120)
def sky_glass(half=22, high=22):                         # up and down through the clouds: above the tied-down sky (its middle -29, 8), below the roof of the glass house (166, 138). A chain of the sky is nailed into that roof
    import sky as sk
    w.size(half * 2 * D, int(high * 2 * D)); p = Pic(); xx, yy = w.xx, w.yy; W_, H_ = w.W, w.H; X = lambda v: (v + half) * D; k_ = yy / H_; n = noise(70, 3, 61) - .5
    hexs = lambda c: np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float); mix = lambda a, b, t: ''.join('%02x' % int(round(v)) for v in hexs(a) + (hexs(b) - hexs(a)) * t)
    # the light in the shaft: evening above, the warm air of the glass house below, in patches and not in lines
    sh = np.ones(xx.shape, bool); s = k_ + .13 * n + .02 * np.sin(xx / 19.); [p.put(sh & (s > a), c) for a, c in ((-9, '3a6189'), (.13, '4d7898'), (.25, '6289a3'), (.37, '7f9f9c'), (.49, '9ab596'), (.61, 'b4c795'), (.73, 'cbd598'), (.85, 'dedf9e'))]
    # decks of cloud, one under the other, all the way down on both sides. Each one is lit from above and lies over the dark belly of the last. Never in his way
    from scipy import ndimage as nd
    cl = np.zeros(xx.shape, bool); r = np.random.default_rng(12); wt = np.clip(k_ + .10 * n, 0, 1); hole = np.exp(-((xx - W_ / 2) / 100.) ** 2)
    for gap, step, lo, hi, k in ((94, 44, 11, 22, .55), (132, 66, 15, 32, .22), (214, 104, 20, 46, 0.)):
        y = 30.
        while y < H_ + 10:
            for side in (-1, 1):
                x0 = gap + r.uniform(-4, 1) * (0 if gap < 100 else 1) + r.exponential(26) * (1 if gap > 100 else .6); h = np.full(xx.shape, 1e9); X_ = (xx - W_ / 2) * side; q = lo; x = x0 + q; yy0 = y + r.uniform(-9, 9) + (0 if side < 0 else step * .45)
                while x < half * D + 60:
                    h = np.minimum(h, np.hypot(X_ - x, (yy - yy0 - r.uniform(-5, 7) - q * .35) * 1.1) - q); h = np.minimum(h, np.hypot(X_ - x - q * .8, (yy - yy0 - q * 1.5) * 1.1) - q * 1.05); x += q * r.uniform(.7, 1.2); q = r.uniform(lo + .4 * (hi - lo), hi) if x > x0 + lo * 2.4 else q * 1.3
                m = h < 0; cl |= m; up = nd.distance_transform_edt(np.pad(m, ((1, 0), (0, 0))))[1:]; top_ = np.where(m.any(0), m.argmax(0), 9999); dp = yy - top_[None]
                for i in range(8):
                    z = m & (np.floor(np.clip(wt, 0, .999) * 8) == i)
                    if not z.any(): continue
                    v = (i + .5) / 8.; rim, lit, body, low = (mix(mix(a_, b_, v), mix('5a86a6', 'd6dc9c', v), k) for a_, b_ in (('ead9b6', 'fffbdc'), ('a9a3aa', 'eef0c4'), ('7b83a0', 'cfdba4'), ('5b678e', 'afc690'))); p.put(z, low); p.put(z & (dp < hi * 1.15) & (up > 1), body); p.put(z & (dp < hi * .42), lit); p.put(z & (up <= 2) & (dp < hi * .8), rim)
            y += step
    p.m &= cl | (yy > 84 + 30 * hole + 8 * np.sin(xx / 17.) + 5 * np.sin(xx / 7.)); p.m &= (yy < H_ - 30 - 34 * hole + 7 * np.sin(xx / 27. + 2) + 5 * np.sin(xx / 11.))
    # what the wind carries: seeds of the glass house up, bricks and rags of the sky down
    [p.line([(X(a), b * D), (X(a) + 1, (b + L) * D)], c) for a, b, L, c in ((-3.4, 6, 3.2, 'b9d0dc'), (2.2, 9, 4, 'd4e6ea'), (-1.2, 15, 3.4, 'd4e6ea'), (3.6, 19, 4.4, 'e6eed0'), (-2.8, 24, 4, 'eef2d0'), (1.0, 29, 3.6, 'f6f6d8'), (3.2, 34, 3, 'fbf8dc'), (-3.8, 33, 3.6, 'f6f6d8'))]
    for a, b in ((-2.2, 27), (1.9, 31.5), (-3.3, 36.4), (3.5, 25.2), (.3, 38), (-.8, 21.5)): c = (X(a), b * D); [p.line([(c[0], c[1]), (c[0] + u, c[1] - 7 + abs(u) * .5)], 'fdf6cf') for u in (-5, -2, 2, 5)]; p.line([c, (c[0], c[1] + 6)], '8a7a48'); p.put(np.hypot(xx - c[0], yy - c[1] - 7) < 1.8, '6b5a34')
    for a, b, k in ((-3.9, 11, 0), (3.0, 14.2, 1), (-1.6, 9.2, 0), (4., 21.6, 1)): p.poly([(X(a), b * D), (X(a) + 11, b * D + 3), (X(a) + 9, b * D + 10), (X(a) - 2, b * D + 7)], '545670' if k else 'a3242f'); p.line([(X(a), b * D), (X(a) + 11, b * D + 3)], 'b9ab98' if k else 'e0525a')
    keep = p.m.copy(); sk.link(p, (X(7.6), -4), (X(7.6), H_ + 4), ('2c3550', '9db0c6'), 1.15); p.m[:] = keep | (np.abs(xx - X(7.6)) < 5) & p.m
    return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])
ONLY = sys.argv[1:]
def sky_book(half=26, high=11.5):                        # from the tied-down sky into the painted book. Left the book (its middle 266, 64), right the sky (16, 80)
    from tomes import TOMES, SKIN, spines, shelf, cabinet
    w.size(half * 2 * D, int(high * 2 * D)); p = Pic(); xx, yy = w.xx, w.yy; x = (xx + .5) / D - half; y = high - (yy + .5) / D; n = clumps(71); n = (n - n.min()) / (n.max() - n.min())
    cabinet(p, x, y); spines(p, x, y); shelf(p, x, y)
    # the way of the worm: round bites, never a straight wall
    c = np.arange(-24, 27, 2.6); r = np.random.default_rng(9); hole = np.zeros(x.shape, bool)
    for v in c: hole |= np.hypot((x - v) / 1.15, y - r.uniform(-.5, .5)) < r.uniform(3.5, 4.3)
    hole |= (np.abs(x) < 27) & (y > -4) & (y < 1.6); hole &= (y > -4) & p.m; body = p.m.copy()
    # inside: the edges of ten thousand pages, and the boards of every book between them. Bright where the page is, bright where the sky is
    k = np.random.default_rng(5).random(w.W + 40); wob = (1.6 * np.sin(yy / 31.) + 1.2 * np.sin(yy / 11. + 1)).astype(int); q = k[np.clip(xx + wob, 0, w.W + 39)]; lit = np.maximum(rise(-x, 4, 19), .75 * rise(x, 12, 23)) + .22 * (n - .5) - np.abs(y) * .018
    for a_, (c0, c1, c2) in ((-9, ('4e3a3e', '5e4844', '3a2a38')), (.16, ('6e5446', '806450', '513c40')), (.36, ('927450', 'a5875c', '6e5446')), (.58, ('b89a62', 'c9ae76', '927450')), (.80, ('d6be8c', 'e4d0a2', 'b0905c'))): m = hole & (lit > a_); p.put(m, c0); p.put(m & (q > .62), c1); p.put(m & (q < .2), c2)
    for l, W_, top, ci, kind in TOMES:
        for v, s_ in ((l, 1), (l + W_ - .55, -1)): b = hole & (x + wob / D * .4 > v) & (x + wob / D * .4 < v + .55); p.put(b, SKIN[ci][1]); p.put(b & (lit > .3), SKIN[ci][0]); p.put(b & (np.abs(x + wob / D * .4 - v - .28) > .2), '1f1626')
    # its rim: torn paper, light on the upper side of what lies below
    from scipy import ndimage as nd
    d = nd.distance_transform_edt(~hole); rim = body & ~hole & (d < 5); p.put(rim, '2a1c2a'); p.put(rim & (d < 3), 'e0ca98'); p.put(rim & (d < 1.5), 'fff6dc'); p.put(rim & (y > 0) & (d < 3), 'a5875c'); p.put(rim & (y > 0) & (d < 1.5), 'c9ae76')
    di = nd.distance_transform_edt(hole); p.put(hole & (di < 7) & (y > 0), '33242f'); p.put(hole & (di < 4) & (y > 0), '241a28')
    # what he walks on: pages pressed flat, with a golden line like every line in the book
    f = body & (y <= -4) & (y > -4.62); p.put(f, 'e8d5a8'); v = (-4 - y) * D; p.put(f & (v < 5), 'd6992a'); p.put(f & (v < 2), 'f4d470'); p.put(f & (v < 1), 'fff6cc'); p.put(f & (v >= 4) & (v < 5), '8c561c'); p.put(f & (v >= 6) & (((xx * 7) % 23) < 2), 'b0905c')
    # holes the light falls through, and the one who made all this
    for a_, b_, s_ in ((-9.4, 1.5, .55), (-2.2, 2.1, .4), (4.1, 1.2, .5), (9.4, 2.2, .42)): m = np.hypot(x - a_, y - b_) < s_; p.put(np.hypot(x - a_, y - b_) < s_ + .14, '2a1c2a'); p.put(m, 'f4dc8c'); p.put(m & (y > b_), 'fff6cc'); ray = hole & (np.abs((x - a_) - (b_ - y) * .42) < s_ * .8) & (y < b_ - s_); p.a[ray] = np.minimum(255, p.a[ray] * 1.14 + 10).astype('u1')
    m0 = np.hypot((x - 1.) / 1.35, y + 1.9) < 1.05; p.put(np.hypot((x - 1.) / 1.35, y + 1.9) < 1.2, 'c9ae76'); p.put(m0, '1c1420')
    for i in range(4): m = m0 & (np.hypot(x - 1.55 + i * .5, y + 2.15 - .12 * i) < .66 - .05 * i) if i else m0 & (np.hypot(x - 1.5, y + 2.1) < .72); p.put(m & np.True_, ('f0dcc0', 'dcc0a4', 'c4a48e', 'a88a80')[i]) if i else None
    m = m0 & (np.hypot(x - 1.5, y + 2.1) < .72); p.put(m, 'f0dcc0'); p.put(m & (y < -2.4), 'd0ac94'); [p.put(m0 & (np.hypot(x - e, y + 1.95) < .2), '1c1420') for e in (1.35, 1.8)]; [p.put(m0 & (np.hypot(x - e + .05, y + 1.88) < .07), 'fff6dc') for e in (1.35, 1.8)]
    e = -20.2 + .22 * noise(17, 2, 8)[:, :1] + .1 * noise(4, 1, 9)[:, :1]; m = p.m & (x > e) & (x < e + .85) & ~(hole & (d > 9)); p.put(m, 'f2e6c8'); p.put(m & (x < e + .14), 'fffaf0'); p.put(m & (x > e + .7), 'a5834e'); p.put(p.m & (x >= e + .85) & (x < e + 1.15) & ~hole, '6a4e3c')
    p.m &= (x > e); return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])
from lakeways import glass_lake, street_lake, book_lake
from boneways import glass_bones
for name, fn in (('Emberfall_Town', abbey_town), ('Town_Glass', town_glass), ('Street_Glass', street_glass), ('Street_Engine', street_engine), ('Engine_Sky', engine_sky), ('Sky_Glass', sky_glass), ('Sky_Book', sky_book), ('Glass_Lake', glass_lake), ('Street_Lake', street_lake), ('Book_Lake', book_lake), ('Glass_Bones', glass_bones)):
    if ONLY and name not in ONLY: continue
    a = fn(); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); o = Image.new('RGB', im.size, (120, 60, 120)); o.paste(im, (0, 0), im); o.save(f'{ROOT}/Temp/places/throat_{name}.png'); print(name, im.size)
