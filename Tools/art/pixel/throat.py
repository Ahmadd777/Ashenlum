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
for name, fn in (('Emberfall_Town', abbey_town), ('Town_Glass', town_glass), ('Street_Glass', street_glass)):
    a = fn(); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); o = Image.new('RGB', im.size, (120, 60, 120)); o.paste(im, (0, 0), im); o.save(f'{ROOT}/Temp/places/throat_{name}.png'); print(name, im.size)
