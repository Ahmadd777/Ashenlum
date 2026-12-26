# THE LAMP EATER (WORLDS.md): a pelican that swallowed every lamp of the street. They still burn in her pouch, and that light under the water is all he sees of her.
#   py -3 lamp_eater.py  -> Assets/Sprites/Pixel/Foes/LampEater.png, sheets/foes/LampEater.json, a look in Temp/small_foes/, and her things in Places/Street + Resources/Pixel/Splash_*
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, edge, curve, noise
from street_foes import out, outline, spark, turn, ROOT, INK
W, H, X0, Y0 = 256, 200, 104, 172                        # she looks right and stands (or floats) at (X0, Y0)
P0, P1, P2, P3 = 'e6e4dc', 'b4b8c0', '7c8496', '4c5468'; BK0, BK1, BK2 = 'e8b04a', 'b87a2c', '6e431c'; POUCH = ('6a2418', 'a8401e', 'e0742a', 'ffb84a', 'fff0b0')
def rot(pts, cx, cy, a): t = turn(cx, cy, a); return [t(u, v) for u, v in pts]
def wing(p, x, y, a, L, near, fold=0.):                  # feathers from the shoulder outwards, angle a (0 back, 90 up)
    t = turn(x, y, 180 + a); c0, c1, c2 = (P0, P1, P2) if near else (P1, P2, P3)
    m = p.poly([t(-4, -7), t(L * .4, -12), t(L * .72, -10), t(L, -2), t(L * .93, 5), t(L * .97, 11), t(L * .84, 13), t(L * .86, 20), t(L * .70, 19), t(L * .68, 26), t(L * .52, 23), t(L * .44, 29), t(L * .30, 22), t(0, 10)], c1); p.poly([t(L * .55, 2), t(L, -2), t(L * .93, 5), t(L * .97, 11), t(L * .84, 13), t(L * .86, 20), t(L * .70, 19), t(L * .68, 26), t(L * .52, 23)], '2c3242' if near else '20252f')
    [p.line([t(L * f, -4), t(L * (f + .12), 18)], c2) for f in (.12, .25, .38, .52, .66, .8)]; p.poly([t(-4, -7), t(L * .4, -12), t(L * .72, -10), t(L * .66, -3), t(L * .3, -2), t(-2, 4)], c0); p.line([t(-4, -7), t(L * .4, -12), t(L * .72, -10), t(L, -2)], 'fbfaf2' if near else P0)
def eater(by=-34, bx=0, tilt=0., head=(40, -62), beak=8., jaw=0., sag=10., glow=.6, wings=None, legs=None, eye='ff4a30', shut=False, glint=False, lamps=3, crest=0., wet=False, neck=0., cut=None):
    w.size(W, H); p = Pic(); xx, yy = w.xx, w.yy; cx, cy = X0 + bx, Y0 + by
    if wings: wing(p, cx + 6, cy - 12, wings[0], wings[1] * .94, False)
    b = lambda pts: rot(pts, cx, cy, tilt)
    p.poly(b([(-34, -4), (-58, 2), (-66, 9), (-52, 11), (-60, 17), (-40, 14), (-28, 10)]), P2); p.line(b([(-34, -4), (-58, 2), (-66, 9)]), P1)
    if legs is not None:
        for (fx, fy), c, s in ((legs[0], '7a4a22', -6), (legs[1], 'b0702c', 8)):
            k = ((cx + s + X0 + fx) / 2 - 5, (cy + 16 + Y0 - fy) / 2 + 2); p.line([(cx + s, cy + 14), k, (X0 + fx, Y0 - fy - 1)], c, 6); f = X0 + fx, Y0 - fy; p.poly([(f[0] - 8, f[1]), (f[0] + 1, f[1] - 6), (f[0] + 18, f[1]), (f[0] - 8, f[1])], c)
    q = p.poly(curve(b([(-40, 2), (-32, -14), (-12, -23), (12, -22), (30, -12), (35, 3), (24, 17), (2, 22), (-24, 17), (-40, 2)])).tolist(), P1); inv = turn(0, 0, -tilt); U, V = inv(xx - cx, yy - cy); p.put(q & (V < -6 + .15 * U), P0); p.put(q & (V > 9), P2); p.put(q & (V > 15), P3); p.put(q & (((U * .7 + V * 1.3 + 40) % 11) < 1.5) & (V > -14), P2); p.put(q & (((U * .7 + V * 1.3 + 40) % 11) < 1.5) & (V > 9), P3); p.put(edge(q, 1), 'fbfaf2')
    # neck: a long S, thick at the breast
    hx, hy = cx + head[0], cy + head[1] + 34 + by * 0; root = b([(26, -8)])[0]; mid1 = (root[0] + 15 + neck, root[1] - 7); mid2 = ((root[0] + hx) / 2 + 9 + neck, (root[1] + hy) / 2 + 3); n = curve([root, mid1, mid2, (hx - 5, hy + 7), (hx, hy)]); N = len(n)
    for i, (a, c) in enumerate(n): r = 11 - 4.5 * i / N; d = np.hypot(xx - a, yy - c); p.put(d < r, P1)
    for i, (a, c) in enumerate(n): r = 11 - 4.5 * i / N; p.put(np.hypot(xx - a + r * .35, yy - c + r * .3) < r * .56, P0)
    for i, (a, c) in list(enumerate(n))[::7]: p.line([(a - 5, c + 3), (a + 1, c + 5)], P2)
    # the beak: lower jaw and what hangs from it first
    a1, a2 = beak - jaw * .45, beak + jaw * .55; u, l = turn(hx, hy, a1), turn(hx, hy + 1, a2); L = 74; s = sag
    pg = [l(0, 4), l(10, 5 + s * .8), l(24, 6 + s * 1.15), l(40, 5 + s * .95), l(56, 4 + s * .45), l(L - 4, 2), l(L - 6, -1), l(2, -1)]
    if jaw > 6: m = p.poly([u(4, 2), u(L - 14, 2), l(L - 12, 0), l(4, 0)], '3c1016'); p.put(m & (np.hypot(xx - hx, yy - hy) < 34), '7a2420')
    m = p.poly(curve(pg[:6]).tolist() + pg[6:], POUCH[0]); gc = l(24, 5 + s * .45); g = np.hypot((xx - gc[0]) * .72, yy - gc[1]) / (6 + s * 1.05)
    for lim, c in ((1.55, POUCH[1]), (1.1, POUCH[2]), (.72, POUCH[3]), (.36, POUCH[4])): p.put(m & (g < lim * glow * 1.25), c)
    p.put(m & (((xx - gc[0]) + .5 * (yy - gc[1])) % 13 < 1.1), POUCH[1] if glow > .5 else POUCH[0])
    if s > 6 and glow > .3:                              # the lamps themselves, standing about in there
        for i in range(lamps): o = l(14 + i * 13, 4 + s * (.62 if i % 2 else .82)); f = p.poly([(o[0] - 4, o[1] - 5), (o[0] + 4, o[1] - 5), (o[0] + 3, o[1] + 4), (o[0] - 3, o[1] + 4)], '7a2c14') ; p.put(f & (np.hypot(xx - o[0], yy - o[1]) < 3), 'fffbe0'); p.line([(o[0] - 5, o[1] - 6), (o[0] + 5, o[1] - 6)], '7a2c14')
    p.line([l(0, 2), l(L - 5, 0)], BK1, 4); p.line([l(4, 0), l(L - 6, -1)], BK0)
    k = p.poly([u(-2, -5), u(16, -5), u(L - 8, -4), u(L + 2, -2), u(L + 4, 5), u(L - 1, 6), u(L - 5, 1), u(-2, 2)], BK1); p.line([u(0, -5), u(16, -5), u(L - 8, -4), u(L + 2, -2)], BK0, 2); p.line([u(4, 1), u(L - 6, 1)], BK2); [p.line([u(x_, -4), u(x_ + 3, 0)], BK2) for x_ in (22, 34, 46)]
    h = np.hypot(xx - hx, yy - hy) < 9.5; p.put(h, P1); p.put(np.hypot(xx - hx + 3, yy - hy + 3) < 7, P0); [p.line(curve([(hx - 6, hy - 6), (hx - 15 - i * 2, hy - 10 + i * 5 - crest), (hx - 22 - i * 2, hy - 4 + i * 6 - crest * 1.5)]).tolist(), P2 if i else P0, 3) for i in (2, 1, 0)]
    e = np.hypot(xx - hx - 3, yy - hy + 2); p.put(e < 5, '5a2230'); shut or [p.put(e < r_, c) for r_, c in ((3.6, eye), (1.5, 'fff6dc'))]; shut and p.line([(hx, hy - 1), (hx + 7, hy - 2)], P3, 2)
    if wings: wing(p, cx - 2, cy - 12, wings[0] - 9, wings[1], True)
    else: fw = p.poly(curve(b([(20, -14), (4, -17), (-20, -10), (-46, 4), (-54, 12), (-34, 13), (-8, 12), (16, 4), (20, -14)])).tolist(), P1); p.poly(b([(-22, 2), (-46, 4), (-54, 12), (-34, 13), (-10, 11)]), '2c3242'); [p.line(b([(12 - i * 11, -10 + i * 2), (4 - i * 11, 8)]), P2) for i in range(4)]; p.line(curve(b([(20, -14), (4, -17), (-20, -10), (-46, 4)])).tolist(), 'fbfaf2'); p.put(fw & False, P0)
    if wet: r_ = np.random.default_rng(int(wet)); [p.line([(X0 + a, Y0 - b_), (X0 + a, Y0 - b_ + 7)], 'b9e4d4') for a, b_ in zip(r_.integers(-60, 90, 16), r_.integers(4, 90, 16))]
    if glint: t = u(L, -12); spark(p, *t, 9)
    if cut is not None: p.m[Y0 + cut:] = False      # whatever would be in the pavement
    p.m[H - 2:] = False; outline(p, '0b0e16'); return out(p)
G = ((-14, 0), (12, 0)); WK = [((-26, 0), (22, 0)), ((-8, 5), (8, 0)), ((20, 0), (-22, 0)), ((6, 0), (-6, 6))]
EATER = dict(under=None,
    # straight up out of the water, everything open
    rise=[dict(by=-26, tilt=-72, head=(10, -72), beak=-88, jaw=58, sag=8, glow=1.1, wings=(-34, 58), wet=3, eye='fff6dc', neck=-12), dict(by=-34, tilt=-76, head=(8, -76), beak=-88, jaw=66, sag=8, glow=1.2, wings=(-14, 66), wet=5, eye='fff6dc', neck=-12), dict(by=-32, tilt=-74, head=(10, -72), beak=-80, jaw=10, sag=22, glow=.9, wings=(12, 66), wet=7, neck=-12), dict(by=-30, tilt=-70, head=(12, -70), beak=-66, jaw=0, sag=26, glow=.8, wings=(26, 62), neck=-10)],
    swim=[dict(by=-10, head=(38, -60), beak=14, sag=13), dict(by=-9, head=(37, -58), beak=17, sag=14, glow=.66)],
    fill=[dict(by=-10, head=(34, -64), beak=0, sag=18, glow=.8, eye='ffb347'), dict(by=-11, head=(30, -66), beak=-14, sag=25, glow=1., eye='fff6dc', crest=4), dict(by=-12, head=(28, -68), beak=-22, sag=29, glow=1.25, eye='fff6dc', crest=7, glint=True)],
    spit=[dict(by=-10, head=(42, -58), beak=-26, jaw=34, sag=12, glow=1.2, eye='fff6dc'), dict(by=-10, head=(44, -54), beak=-10, jaw=22, sag=8, glow=.7)],
    back=[dict(by=-14, head=(22, -66), beak=-6, sag=12, wings=(24, 56), eye='ffb347', crest=3), dict(by=-16, head=(12, -66), beak=-14, sag=12, wings=(46, 64), eye='fff6dc', crest=6), dict(by=-17, head=(6, -64), beak=-16, sag=12, wings=(58, 68), eye='fff6dc', crest=8, glint=True)],
    skim=[dict(by=-14, tilt=4, head=(56, -28), beak=10, jaw=26, sag=11, glow=1., wings=(20, 74), eye='fff6dc', neck=6, wet=2), dict(by=-14, tilt=4, head=(57, -27), beak=10, jaw=28, sag=12, glow=1.1, wings=(-6, 74), eye='fff6dc', neck=6, wet=9)],
    stagger=[dict(by=-19, head=(46, -36), beak=10, jaw=14, sag=8, glow=.7, wings=(6, 60), eye='ffb347', neck=4, cut=2), dict(by=-20, head=(45, -42), beak=2, jaw=28, sag=9, glow=.9, wings=(24, 60), neck=4, cut=2), dict(by=-19, head=(46, -34), beak=11, jaw=10, sag=7, glow=.6, wings=(-2, 60), eye='ffb347', neck=4, cut=2)],
    stand=[dict(legs=G), dict(by=-33, legs=G, head=(40, -60), beak=10, sag=11), dict(by=-32, legs=G, head=(41, -58), beak=12, sag=12, glow=.7), dict(by=-33, legs=G, head=(40, -60), beak=10, sag=11)],
    walk=[dict(by=-33 - i % 2 * 2, legs=s, head=(42 + i % 2 * 4, -58), beak=10, sag=11 + i % 2 * 3) for i, s in enumerate(WK)],
    aim=[dict(by=-35, legs=G, head=(30, -72), beak=16, sag=12, eye='ffb347', crest=3), dict(by=-36, legs=((-20, 0), (12, 0)), tilt=-8, head=(16, -78), beak=26, sag=13, glow=.9, eye='fff6dc', crest=6), dict(by=-36, legs=((-22, 0), (12, 0)), tilt=-10, head=(10, -78), beak=30, sag=13, glow=1.1, eye='fff6dc', crest=8, glint=True)],
    peck=[dict(by=-28, legs=((-26, 0), (24, 0)), tilt=10, head=(58, -38), beak=30, sag=8, glow=1., eye='fff6dc', wings=(28, 50), neck=4, cut=3), dict(by=-24, legs=((-28, 0), (28, 0)), tilt=14, head=(62, -18), beak=22, jaw=4, sag=6, glow=.8, eye='fff6dc', wings=(40, 54), neck=4, cut=3)],
    stuck=[dict(by=-25, legs=((-26, 0), (28, 0)), tilt=13, head=(58, -22), beak=26, sag=6, glow=.5, eye='ffb347', neck=4, cut=3), dict(by=-28, legs=((-28, 0), (26, 0)), tilt=9, head=(54, -27), beak=33, sag=8, glow=.6, wings=(38, 50), neck=2, cut=3), dict(by=-24, legs=((-26, 0), (28, 0)), tilt=14, head=(58, -20), beak=24, sag=5, glow=.45, eye='ffb347', neck=4, cut=3)],
    crouch=[dict(by=-26, legs=G, head=(34, -52), beak=8, sag=10, wings=(20, 50), eye='ffb347'), dict(by=-22, legs=G, head=(30, -46), beak=-2, sag=9, wings=(56, 64), eye='fff6dc', glint=True)],
    air=[dict(by=-44, legs=((-20, 16), (-4, 18)), tilt=-12, head=(42, -64), beak=2, sag=9, glow=.9, wings=(48, 72), eye='fff6dc'), dict(by=-44, legs=((-16, 14), (2, 14)), tilt=2, head=(44, -50), beak=26, sag=9, glow=.9, wings=(-22, 72), eye='fff6dc')],
    land=[dict(by=-22, legs=((-24, 0), (22, 0)), head=(46, -38), beak=18, sag=15, glow=.9, wings=(-8, 66)), dict(by=-28, legs=((-20, 0), (18, 0)), head=(42, -52), beak=12, sag=12, wings=(14, 54))],
    cry=[dict(by=-36, legs=G, tilt=-8, head=(28, -76), beak=-34, jaw=30, sag=14, glow=1.1, wings=(30, 60), eye='fff6dc', crest=6), dict(by=-37, legs=G, tilt=-10, head=(26, -78), beak=-42, jaw=48, sag=16, glow=1.3, wings=(56, 70), eye='fff6dc', crest=9)],
    dead=[dict(by=-26, legs=((-20, 0), (20, 0)), head=(44, -48), beak=8, jaw=8, sag=16, glow=1., eye='ffb347', cut=2), dict(by=-19, head=(46, -44), beak=-4, jaw=38, sag=12, glow=1.3, wings=(8, 56), eye='ffb347', neck=4, cut=2), dict(by=-18, head=(48, -34), beak=4, jaw=22, sag=6, glow=.35, lamps=1, wings=(-4, 56), shut=True, neck=4, cut=2), dict(by=-17, head=(52, -26), beak=5, jaw=4, sag=3, glow=0., lamps=0, shut=True, neck=4, cut=2)])
def one(path, W_, H_, fn, rgba=None): w.size(W_, H_); p = Pic(); fn(p); a = out(p); Image.fromarray(a, 'RGBA').save(f'{ROOT}/{path}.png')
if __name__ == '__main__':
    F = [('idle_0', np.zeros((H, W, 4), 'u1'))] + [(f'{m}_{i}', eater(**k)) for m, l in EATER.items() if l for i, k in enumerate(l)]; C = 7; sheet = np.zeros((-(-len(F) // C) * H, C * W, 4), 'u1')
    for i, (_, a) in enumerate(F): sheet[i // C * H:i // C * H + H, i % C * W:i % C * W + W] = a
    sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/LampEater.png'); json.dump(dict(cw=W, ch=H, cols=C, px=X0, py=Y0, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/LampEater.json', 'w'))
    o = Image.new('RGB', im.size, (38, 74, 86)); o.paste(im, (0, 0), im); o.save(f'{ROOT}/Temp/small_foes/LampEater_look.png'); print(len(F), im.size)
    S = 'Assets/Sprites/Pixel/Places/Street/'
    # her light under the water, and the shape in it
    w.size(208, 144); xx, yy = w.xx, w.yy; d = np.hypot((xx - 104) / 104., (yy - 72) / 72.) + .08 * (noise(19, 2, 4) - .5); a = np.zeros((144, 208, 4), 'u1')
    for lim, al, c in ((1., 60, (176, 74, 30)), (.76, 96, (216, 110, 40)), (.52, 140, (246, 160, 62)), (.30, 190, (255, 214, 120)), (.13, 235, (255, 246, 204))): a[d < lim] = (*c, al)
    w.size(208, 144); p = Pic(); p.poly(curve([(26, 70), (52, 52), (92, 48), (120, 58), (112, 78), (84, 92), (50, 88), (26, 70)]).tolist(), '1c1418'); p.poly([(112, 60), (190, 70), (150, 84), (108, 78)], '1c1418'); p.poly(curve([(26, 70), (4, 56), (10, 72), (2, 86), (26, 74)]).tolist(), '1c1418'); a[p.m] = (60, 30, 24, 170); q = np.hypot((xx - 138) / 1.4, yy - 76) < 9; a[q] = (255, 226, 140, 240); a[np.hypot((xx - 138) / 1.4, yy - 76) < 5] = (255, 250, 220, 255); Image.fromarray(a, 'RGBA').save(f'{ROOT}/{S}eater_glow.png')
    def wave(p): m = p.poly(curve([(0, 33), (10, 30), (20, 20), (28, 7), (40, 2), (49, 9), (44, 15), (40, 14), (43, 22), (50, 33)]).tolist() + [(0, 33)], '3f8a80'); p.put(m & (w.xx + w.yy > 52), '2a6a68'); p.put(edge(m, 1), 'e2fff0'); [p.put(np.hypot(w.xx - a, w.yy - b) < r_, 'e2fff0') for a, b, r_ in ((43, 10, 4), (48, 15, 3), (37, 5, 3), (51, 22, 2), (30, 9, 2))]; p.m[-1:] = False; outline(p, '16343a')
    one(S + 'wave', 54, 36, wave)
    def ball(p): xx, yy = w.xx, w.yy; m = p.poly([(5, 5), (15, 5), (13, 17), (7, 17)], 'ffb84a'); p.put(np.hypot(xx - 10, yy - 11) < 4.4, 'fff4c4'); p.line([(3, 5), (17, 5)], '3a2a1c', 2); p.line([(6, 18), (14, 18)], '3a2a1c', 2); p.line([(5, 5), (7, 17)], '3a2a1c'); p.line([(15, 5), (13, 17)], '3a2a1c'); p.poly([(7, 4), (10, 0), (13, 4)], 'e0742a'); outline(p)
    one(S + 'lampball', 21, 21, ball)
    for k in range(3):
        g = (.4, .8, 1.)[k]
        def fire(p):
            for a, h, c in ((-15, 12, 'c8501e'), (-8, 20, 'e0742a'), (0, 26, 'e0742a'), (8, 18, 'e0742a'), (15, 11, 'c8501e'), (-6, 13, 'ffb84a'), (2, 17, 'ffb84a'), (9, 10, 'ffb84a'), (0, 9, 'fff0b0')): p.poly(curve([(26 + a - 5, 29), (26 + a - 4, 29 - h * g * .5), (26 + a + (k - 1) * 2, 29 - h * g), (26 + a + 4, 29 - h * g * .45), (26 + a + 5, 29)]).tolist(), c)
        one(S + f'burn_{k}', 52, 30, fire)
    def sluice(p):                                       # an iron lock gate: it comes up out of the water at both ends of the square
        xx, yy = w.xx, w.yy; m = (xx >= 3) & (xx < 25) & (yy > 8); p.put(m, '2a3840'); p.put(m & (xx < 7), '6f8c94'); p.put(m & (xx > 20), '1a252b'); p.put(m & (yy % 40 < 5), '43565e'); p.put(m & (yy % 40 == 0), '9dbcb8'); [p.put(np.hypot(xx - a, yy % 40 - 2.5) < 1.4, 'c3dcd4') for a in (9, 18)]; r_ = m & (noise(11, 2, 8) > .64); p.put(r_, '5a3a28'); wt = m & (yy > 270 + 6 * noise(9, 2, 3)); p.put(wt & (xx < 21), '2c4c40'); p.put(wt & (yy % 40 < 5), '44705a'); p.poly([(0, 9), (28, 9), (24, 0), (4, 0)], '43565e'); p.line([(4, 0), (24, 0)], 'c3dcd4', 2)
    one(S + 'sluice', 28, 552, sluice)
    def chain(p): [p.put(np.abs(np.hypot((w.xx - 4) * (1.5 if i % 2 else .95), w.yy - 4 - i * 6) - 3) < 1.1, '8a98a0' if i % 2 else 'c3cfd2') for i in range(29)]
    one(S + 'bell_chain', 9, 176, chain)
    R = 'Assets/Resources/Pixel/'
    for k in range(5):                                   # water thrown up, for everybody who falls into it
        def sp(p):
            r_ = np.random.default_rng(7); t = (k + 1) / 5.; base = 62
            for i in range(26): a = np.deg2rad(r_.uniform(-68, 68)); v = r_.uniform(28, 70); px = 48 + np.sin(a) * v * t * 1.1; py = base - np.cos(a) * v * (1.9 * t - 1.75 * t * t); rad = max(.6, r_.uniform(1.5, 4.2) * (1.15 - t)); py < base and p.put(np.hypot(w.xx - px, (w.yy - py) * .8) < rad, 'e2fff0' if i % 3 else '8fd0be')
            hgt = 34 * np.sin(min(1., t * 1.25) * np.pi); hgt > 3 and [p.poly(curve([(48 + s * 4, base), (48 + s * (10 + 14 * t), base - hgt * .6), (48 + s * (16 + 22 * t), base - hgt), (48 + s * (15 + 14 * t), base - hgt * .4), (48 + s * (14 + 6 * t), base)]).tolist(), 'b9ecd8') for s in (-1, 1)]; p.put((w.yy == base) & (np.abs(w.xx - 48) < 12 + 34 * t), 'e2fff0'); p.put((w.yy == base + 1) & (np.abs(w.xx - 48) < 8 + 30 * t), '8fd0be')
        one(R + f'Splash_{k}', 96, 66, sp)
