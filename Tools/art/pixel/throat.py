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
for name, fn in (('Emberfall_Town', abbey_town), ('Town_Glass', town_glass)):
    a = fn(); a[a[..., 3] == 0] = 0; im = Image.fromarray(a, 'RGBA'); im.save(f'{OUT}/{name}.png'); o = Image.new('RGB', im.size, (120, 60, 120)); o.paste(im, (0, 0), im); o.save(f'{ROOT}/Temp/places/throat_{name}.png'); print(name, im.size)
