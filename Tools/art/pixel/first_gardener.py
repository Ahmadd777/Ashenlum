# THE FIRST GARDENER, second boss (WORLDS.md). Older than the glass over her. She wears what she has cut: a cape of the sleeper's own feathers. The beak is a pair of
# shears as long as he is tall, and on her back grows what she could never reach to cut.
#   py -3 first_gardener.py -> Assets/Sprites/Pixel/Foes/FirstGardener.png, sheets/foes/FirstGardener.json, Places/Glass/{spear,spear_out,hedge,hedge_top,grown_over}.png, Temp/small_foes/FirstGardener_look.png
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w, greenhouse as gh; from worlds import Pic, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); PLACE = f'{ROOT}/Assets/Sprites/Pixel/Places/Glass'
D, M, L, B, S = '1f1428', '432b4e', '7b5a86', 'f0e4c8', 'b09c84'; STEEL, STEELD, STEELL, EDGE, RUST = '8fa4aa', '4c5f68', 'c8d6d4', 'f4fbf0', 'a0603c'; STRAW, STRAWD, STRAWL, STRAWDD = 'cf9e46', '8f6428', 'f6dc8c', '5f4220'; MOSS, MOSSD, MOSSL = '5f7f3a', '3d5a2c', 'a8cc58'
CW, CH, GX, GY = 248, 148, 96, 136
def out(p): return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])
def outline(p):
    m = p.m.copy(); r = np.zeros_like(m)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): r |= np.roll(np.roll(m, dy, 0), dx, 1)
    p.put(r & ~m, '140c1c')
def flower(p, x, y, r=2.4, c='f0e6b0'): p.put(np.hypot(w.xx - x, w.yy - y) < r, c); p.put(np.hypot(w.xx - x, w.yy - y) < r * .45, 'e8a03c')
def straw_hat(p, X, Y, turn=.1):                          # X, Y: the middle of the brim
    xx, yy = w.xx, w.yy; v = yy - Y - (xx - X) * turn; ang = (xx - X) / 31.; fray = 1 + .05 * np.sin(xx * 1.7) + .04 * np.sin(xx * .77 + 2)
    e = np.hypot(ang / fray, v / 6.6) < 1; p.put(e, STRAW); p.put(e & (v > 1), STRAWD); p.put(e & (((xx - X) * .9 + v * 2) % 7 < 1.2), STRAWD); p.put(e & (((xx - X) * .9 - v * 2) % 11 < 1.1) & (v > 1), STRAWDD); p.put(edge(e, 1), STRAWL)
    cr = p.poly(curve([(X - 17, Y - 1 - 17 * turn), (X - 14, Y - 13), (X - 5, Y - 19), (X + 6, Y - 17), (X + 13, Y - 9), (X + 16, Y + 1 + 16 * turn)]).tolist(), STRAW); p.put(cr & (xx > X + 5), STRAWD); p.put(cr & (((xx - X) + v * 1.6) % 6 < 1.1), STRAWD); p.put(cr & (xx > X + 5) & (((xx - X) - v * 1.6) % 6 < 1.1), STRAWDD); p.put(edge(cr, 1), STRAWL); p.put(cr & (v > -7) & (v < -1.5), '7a2f3a'); p.put(cr & (v > -7) & (v < -5.6), 'a8505a')
    for i, (a, c) in enumerate(((-9, 'f0e6b0'), (-4, 'd8604a'), (-13, 'c9b0d0'))): flower(p, X + a, Y - 5 + a * turn - i % 2 * 2, 2.6, c)
    for a in (-27, -20, 22, 28): p.line([(X + a, Y + a * turn + 3), (X + a + (1 if a > 0 else -1), Y + a * turn + 8 + abs(a) % 3)], STRAWD)
def shears(p, X, Y, open_, tilt):
    xx, yy = w.xx, w.yy
    for s in (1, -1):
        a = np.deg2rad(tilt + s * open_ * .5); c, d = np.cos(a), np.sin(a); T = lambda u, v: (X + 10 + u * c - v * d, Y + 2 + u * d + v * c); v = 1 if s > 0 else -1
        b = p.poly([T(-5, 0), T(4, 6 * v), T(20, 7.4 * v), T(38, 4.6 * v), T(50, 0), T(24, -1 * v)], STEEL if s < 0 else STEELD); n = ((xx * 5 + yy * 9) % 37 < 3) | ((xx * 3 - yy * 7) % 53 < 3); p.line([T(5, 6 * v), T(20, 7.2 * v), T(38, 4.4 * v)], STEELL if s < 0 else '35444c'); p.line([T(4, 0), T(24, -.6 * v), T(49, 0)], EDGE if open_ > 6 else STEELD); p.put(b & n & (np.hypot(xx - X - 10, yy - Y - 2) < 30), RUST)
    c = np.hypot(xx - X - 11, yy - Y - 2); p.put(c < 4.6, STRAWD); p.put(c < 3, STRAWL); p.line([(X + 9, Y + 1), (X + 13, Y + 3)], STRAWDD)
def first(hx=30, hy=72, open_=0., tilt=6., bob=0, step=None, lean=0., eye='ff6a3a', glint=None, hat=0, turn=.1, wing=0., down=0., apron=0, bare=False, shut=False):
    w.size(CW, CH); p = Pic(); xx, yy = w.xx, w.yy; x, y = GX, GY - 1; bx = x - 8 + lean; by = y - 46 + bob + down; feet = step or ((-11, 0), (12, 0))
    # tail: three long feathers, the oldest broken
    for i, (tx, ty) in enumerate(((-46, 30), (-52, 20), (-40, 38))): t = curve([(bx - 14, by + 4), (bx + tx * .7, by + ty * .5), (bx + tx, min(y - 1, by + ty + 6))]).tolist(); u = curve([(bx - 6, by + 14), (bx + tx * .6, by + ty * .8 + 6), (bx + tx, min(y - 1, by + ty + 6))]).tolist(); p.poly(t + u[::-1], (D, '2c1c36', D)[i]); p.line(t, M)
    for (fx, fy), c, l, s in ((feet[0], D, M, 0), (feet[1], M, L, 1)):
        kx = (bx + x + fx) / 2 - 9; ky = y - 22 + (bob + down) * .5 - fy * .5; p.line([(bx + s * 8 - 4, by + 14), (kx, ky)], c, 8); p.line([(kx, ky), (x + fx, y - fy - 2)], S if s else '7d6c5c', 4); p.line([(kx - 1, ky), (x + fx - 1, y - fy - 3)], B if s else S)
        for a in (-7, 5, 11): p.line([(x + fx, y - fy - 3), (x + fx + a, y - fy)], S if s else '7d6c5c', 2)
    b = p.poly(curve([(bx - 25, by + 10), (bx - 29, by - 8), (bx - 16, by - 27), (bx + 6, by - 27), (bx + 22, by - 10), (bx + 19, by + 12), (bx + 2, by + 24), (bx - 16, by + 21), (bx - 25, by + 10)]).tolist(), M); p.put(b & (yy > by + 8), D); p.put(b & (((xx - bx) * .5 + (yy - by)) % 7 < 1.2), D); p.put(edge(b, 1) & (xx < bx + 12), L)
    # the apron, a pocket full of red seeds
    ap = p.poly(curve([(bx + 5, by - 6), (bx + 21, by - 4), (bx + 22, by + 14), (bx + 17, by + 31), (bx + 2, by + 31), (bx, by + 12), (bx + 5, by - 6)]).tolist(), '7a4a34'); p.put(ap & (xx < bx + 6), '5a3428'); p.put(edge(ap, 0, -1), 'a06a48'); p.put(ap & (yy > by + 28) & ((xx.astype(int) % 5) < 2), D); q = ap & (yy > by + 8) & (yy < by + 20) & (xx > bx + 4); p.put(q, '5a3428'); p.put(q & (yy < by + 9.5), 'c08a5c'); [(p.put(np.hypot(xx - bx - a, yy - by - 7 + c) < 3, gh.POD), p.put(np.hypot(xx - bx - a + 1, yy - by - 6 + c) < 1.1, gh.PODLIT)) for a, c in ((8, 0), (13, 1), (18, 0))[:3 - apron]]
    # the cape: what she has cut
    cm = p.poly(curve([(bx - 30, by + 6), (bx - 31, by - 12), (bx - 17, by - 30), (bx + 7, by - 31), (bx + 22, by - 16), (bx + 18, by - 6), (bx + 2, by - 4), (bx - 10, by + 6), (bx - 22, by + 12), (bx - 30, by + 6)]).tolist(), gh.GOLD[1]); gh.feathers(p, cm, bx - 6, by - 60, 10, 13); p.put(edge(cm, 1), gh.GOLD[4]); p.put(edge(cm, -1), '2f2015')
    # what grows on her where she cannot reach
    g = cm & (yy < by - 19 + 3 * np.sin(xx * .7)) & (xx < bx + 8); p.put(g, MOSS); p.put(g & (yy > by - 22 + 3 * np.sin(xx * .7)), MOSSD); p.put(edge(g, 1), MOSSL)
    for a, h, s, c in ((-20, 13, -4, 'f0e6b0'), (-12, 20, -2, 'd8604a'), (-5, 11, 3, 'f0e6b0'), (-15, 9, -6, 'c9b0d0')): t = curve([(bx + a, by - 24), (bx + a + s * .3, by - 24 - h * .6), (bx + a + s, by - 24 - h)]).tolist(); p.line(t, MOSS); p.line([t[len(t) // 2], (t[len(t) // 2][0] + 4, t[len(t) // 2][1] - 2)], MOSSL); flower(p, bx + a + s, by - 25 - h, 2.6, c)
    if wing:                                              # an arm of long bare quills
        r = curve([(bx - 4, by - 14), (bx - 22, by - 26 - 14 * wing), (bx - 46, by - 20 - 28 * wing), (bx - 34, by - 6 - 8 * wing), (bx - 10, by + 6)]).tolist(); p.poly(r, D); p.line(r[:len(r) // 2], L, 2); [p.line([(bx - 10, by - 6), (bx - 45 + i * 8, by - 16 - 24 * wing + i * 5)], M, 2) for i in range(4)]
    X, Y = x + hx + lean, y - hy + bob + down; n = curve([(bx + 9, by - 15), (bx + 20 + hx * .12, by - 6 - max(0, hy - 60) * .4), (X - 13, Y + 13), (X - 2, Y + 3)]).tolist(); p.line(n, D, 13); p.line(n, M, 10); p.line([(a, c - 4) for a, c in n], L, 1); [p.line([(a - 3, c - 3), (a + 1, c + 4)], D) for a, c in n[3::5]]
    h = np.hypot(xx - X, (yy - Y) * 1.08) < 11; p.put(h, B); p.put(h & (yy > Y + 3), S); p.put(h & (yy > Y + 7), '7d6c5c'); p.line([(X - 6, Y + 2), (X - 1, Y + 5), (X + 2, Y + 9)], '7d6c5c')
    shears(p, X, Y, open_, tilt)
    p.put(np.hypot((xx - X - 3) / 1.3, yy - Y - 1) < 3.6, D)
    if shut: p.line([(X, Y + 2), (X + 6, Y + 1)], S)
    else: p.put(np.hypot((xx - X - 4) / 1.2, yy - Y - 1) < 1.9, eye); p.put(np.hypot(xx - X - 4, yy - Y - .5) < .8, 'fff6dc')
    if not bare: straw_hat(p, X - 2, Y - 8 - hat, turn)
    else: [p.line([(X - 6 + i * 3, Y - 9), (X - 9 + i * 4, Y - 15 - i % 2 * 3)], L) for i in range(4)]
    if glint: gx, gy = glint[0] + X, glint[1] + Y; p.put((np.abs(xx - gx) < 9) & (np.abs(yy - gy) < 1) | (np.abs(yy - gy) < 9) & (np.abs(xx - gx) < 1) | (np.hypot(xx - gx, yy - gy) < 3), 'ffffff')
    return p
def fg(**k): p = first(**k); p.m &= w.yy <= GY - 1; outline(p); return out(p)
def shaking(k):                                           # hat in hand, seeds flying out of it
    p = first(hx=(24, 20, 32)[k], hy=(76, 80, 68)[k], tilt=(0, -14, 10)[k], lean=(-3, -6, 7)[k], bare=True, apron=k, eye=('ffb347', 'fff6dc', 'fff6dc')[k], wing=(0, .5, 0)[k], bob=(0, -1, 2)[k]); X, Y = ((GX + 44, 84), (GX - 26, 40), (GX + 62, 60))[k]
    p.m &= w.yy <= GY - 1; straw_hat(p, X, Y, (.1, -.35, .5)[k])
    if k == 1: gx, gy = X + 20, Y - 14; p.put((np.abs(w.xx - gx) < 9) & (np.abs(w.yy - gy) < 1) | (np.abs(w.yy - gy) < 9) & (np.abs(w.xx - gx) < 1), 'ffffff')
    outline(p); return out(p)
def mound(grow=0., bloom=0, hat=True):                    # how she sits: a heap with a hat on it. Before the fight nobody knows, after it everything she ever cut grows over her
    w.size(CW, CH); p = Pic(); xx, yy = w.xx, w.yy; x, y = GX, GY - 1; m = p.poly(curve([(x - 34, y), (x - 33, y - 16), (x - 20, y - 34), (x + 2, y - 38), (x + 20, y - 26), (x + 27, y - 10), (x + 30, y)]).tolist(), gh.GOLD[1]); gh.feathers(p, m, x, y - 60, 10, 13); p.put(m & (yy > y - 7) & (xx > x + 8), M); p.put(edge(m, 1), gh.GOLD[4])
    for s, t in ((1, 5), (-1, 9)): p.poly([(x + 14, y - 14 + t), (x + 26, y - 12 + t), (x + 52, y - 5 + t * .4), (x + 26, y - 7 + t)], STEEL if s > 0 else STEELD); p.line([(x + 24, y - 12 + t), (x + 51, y - 5 + t * .4)], STEELL if s > 0 else STEELD)
    lim = y - 26 + grow * 30 + 3 * np.sin(xx * .7); g = m & (yy < lim); n = w.noise(9, 2, 5); n2 = w.noise(4, 1, 6); p.put(g, MOSS); p.put(g & (n > .56), MOSSD); p.put(g & (n2 > .66) & (xx < x + 8), '7fa048'); p.put(g & (yy > lim - 4), MOSSD); p.put(edge(g, 1), MOSSL); g2 = p.m & (yy < lim - 6) & ~m & (xx < x + 14 + 40 * grow) & (n > .42); p.put(g2, MOSS); p.put(g2 & (n2 > .6), '7fa048')
    r = np.random.default_rng(5)
    for i in range(6 + bloom * 9):
        a = r.uniform(-30, 26 + 14 * (bloom > 1)); top = y - 38 * np.sqrt(max(.04, 1 - ((a + 2) / 34.) ** 2)); h = r.uniform(6, 12 + 7 * bloom); s = r.uniform(-4, 4); t = curve([(x + a, top + 4), (x + a + s * .3, top - h * .5), (x + a + s, top - h)]).tolist(); p.line(t, MOSS if i % 2 else '7fa048'); flower(p, x + a + s, top - h, 2.2 + r.uniform(0, 1), ('f0e6b0', 'd8604a', 'c9b0d0', 'f0e6b0')[i % 4])
    if hat: straw_hat(p, x + 10, y - 30 + (2 if bloom else 0), .16)
    if bloom > 1: [(p.line(curve([(x + 2 + a, y - 40), (x + 4 + a, y - 54), (x + 8 + a * 1.5, y - 60 - h)]).tolist(), MOSS), flower(p, x + 8 + a * 1.5, y - 61 - h, 3.4, c)) for a, h, c in ((-6, 4, 'f0e6b0'), (3, 12, 'd8604a'), (11, 2, 'f0e6b0'))]
    return p
def md(*a, **k): p = mound(*a, **k); p.m &= w.yy <= GY - 1; outline(p); return out(p)
W4 = [((-18, 0), (17, 0)), ((-6, 0), (6, 8)), ((16, 0), (-15, 0)), ((5, 8), (-6, 0))]; LONG = ((-28, 0), (26, 0))
MOVES = dict(sit=[lambda: md(), lambda: md()], wake=[lambda: fg(hx=26, hy=44, down=22, lean=-2, shut=True, tilt=30), lambda: fg(hx=26, hy=56, down=14, tilt=20, eye='ffb347'), lambda: fg(hx=30, hy=70, down=2, tilt=10)],
    idle=[lambda: fg(), lambda: fg(bob=1, open_=7), lambda: fg(bob=2, open_=3), lambda: fg(bob=1)], walk=[(lambda i=i, s=s: fg(step=s, bob=i % 2 * 2, hx=30 + i % 2 * 3, open_=9 * (i % 2), turn=.1 + .04 * (i % 2))) for i, s in enumerate(W4)],
    tell=[lambda: fg(hx=20, hy=62, open_=28, lean=-4, tilt=10, eye='ffb347', down=3), lambda: fg(hx=12, hy=54, open_=52, lean=-10, tilt=12, wing=.5, eye='fff6dc', down=6), lambda: fg(hx=10, hy=51, open_=68, lean=-13, tilt=12, wing=1., eye='fff6dc', glint=(56, -22), down=8)],
    snip=[lambda: fg(hx=50, hy=34, open_=46, lean=12, step=LONG, tilt=4, eye='fff6dc', down=12), lambda: fg(hx=60, hy=27, open_=0, lean=18, step=LONG, tilt=4, eye='fff6dc', down=15, turn=.2)],
    stuck=[lambda: fg(hx=54, hy=25, lean=14, step=LONG, tilt=17, down=15, turn=.2), lambda: fg(hx=48, hy=31, lean=9, step=LONG, tilt=10, down=13, hat=2, turn=.05), lambda: fg(hx=54, hy=24, lean=14, step=LONG, tilt=19, down=15, turn=.24), lambda: fg(hx=46, hy=33, lean=7, step=LONG, tilt=8, down=12, hat=3, wing=.5)],
    lift=[lambda: fg(hx=42, hy=44, lean=6, step=((-20, 0), (18, 0)), tilt=10, down=8, open_=6), lambda: fg(hx=34, hy=62, tilt=4, down=3)],
    aim=[lambda: fg(hx=22, hy=74, open_=26, tilt=-26, lean=-4, down=6, eye='ffb347'), lambda: fg(hx=16, hy=72, open_=50, tilt=-50, lean=-7, down=12, eye='fff6dc', wing=.4), lambda: fg(hx=14, hy=70, open_=64, tilt=-62, lean=-8, down=15, eye='fff6dc', wing=.8, glint=(34, -40))],
    reach=[lambda: fg(hx=20, hy=84, open_=30, tilt=-72, down=-4, eye='fff6dc', step=((-8, 6), (8, 2)), wing=1.), lambda: fg(hx=22, hy=88, open_=0, tilt=-76, down=-6, eye='fff6dc', step=((-8, 8), (8, 4)), wing=.6)],
    shake=[lambda: shaking(0), lambda: shaking(1)], sow=[lambda: shaking(2)], cry=[lambda: fg(hx=26, hy=82, open_=40, tilt=-30, eye='fff6dc', wing=.6), lambda: fg(hx=28, hy=84, open_=60, tilt=-36, eye='fff6dc', wing=1., hat=3)],
    dead=[lambda: fg(hx=34, hy=52, tilt=30, down=12, lean=2), lambda: fg(hx=26, hy=42, down=22, lean=-2, tilt=34, shut=True), lambda: md(.1), lambda: md(.5, 1), lambda: md(1., 2)])
if __name__ == '__main__':
    F = [(f'{m}_{i}', f()) for m, l in MOVES.items() for i, f in enumerate(l)]; C = 6; sheet = np.zeros((-(-len(F) // C) * CH, C * CW, 4), 'u1')
    for i, (_, a) in enumerate(F): sheet[i // C * CH:i // C * CH + CH, i % C * CW:i % C * CW + CW] = a
    sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/FirstGardener.png'); json.dump(dict(cw=CW, ch=CH, cols=C, px=GX, py=GY, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/FirstGardener.json', 'w'))
    o = Image.new('RGB', im.size, (127, 154, 92)); o.paste(im, (0, 0), im); o.save(f'{ROOT}/Temp/small_foes/FirstGardener_look.png'); print('FirstGardener', len(F), im.size)
