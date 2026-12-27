# Who lives in the bird of bones (Docs/regions/Bones.md): the maggot of fire.
#   py -3 bone_foes.py [Name]  -> Assets/Sprites/Pixel/Foes/<Name>.png, sheets/foes/<Name>.json, a look in Temp/small_foes/
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
from scipy import ndimage as nd
import worlds as w; from worlds import Pic
from street_foes import ROOT
def disc(x, y, rx, ry=None): return np.hypot((w.xx - x) / rx, (w.yy - y) / (ry or rx)) < 1

# ---- MAGGOT ---- fat, pale as old wax, and lit from inside: the fire shines through the skin between the rings
MW, MH, MX, MY = 56, 40, 28, 34
SKIN, LIT, SHADE, EDGE = 'dfa98c', 'fbe3c0', 'a8604e', '3a1020'
def maggot(back=((-12, 0, 4), (-7, 0, 5.4), (-1, 0, 6.4), (5, 0, 6.2), (11, 0, 5)), heat=1., eye='fff4c8', jaw=0., flame=0, seed=0):
    # back = the rings from tail to head: x, height over the ground, radius
    w.size(MW, MH); p = Pic(); R = [(MX + x, MY - h - r * .86, r) for x, h, r in back]
    hot = ('ffe08a', 'f58c2e') if heat > .6 else ('e8641e', 'a8301e') if heat > .2 else ('5a2a34', '43202c')
    for i, (x, y, r) in enumerate(R):
        m = disc(x, y, r, r * .9); p.put(m, SKIN if heat > .2 else '8f7470'); p.put(m & (w.yy > y + r * .3), SHADE if heat > .2 else '5e444a'); p.put(m & disc(x - r * .25, y - r * .45, r * .5, r * .28), LIT if heat > .2 else 'b39a90')
        if i: a, b, c = R[i - 1]; q = disc((x + a) / 2, (y + b) / 2, 1.7, min(r, c) * .8) & p.m; p.put(q, hot[1]); p.put(q & disc((x + a) / 2, (y + b) / 2, 1., min(r, c) * .5), hot[0])
    x, y, r = R[-1]
    p.put(disc(x + r * .35, y - r * .15, 1.6), EDGE); p.put(disc(x + r * .35, y - r * .15, .9), eye)                       # one eye
    for s in (-1, 1): p.line([(x + r * .75, y + r * .3 + s * jaw * .5), (x + r + 2.5, y + r * .35 + s * (1 + jaw))], EDGE, 1)       # two hooks for a mouth
    if flame:
        g = np.random.default_rng(seed)
        for x, y, r in R[:-1]:
            h = flame * g.uniform(.6, 1.2); u = np.abs(w.xx - x + (y - r - w.yy) * .25); up = y - r * .7 - w.yy; q = (up > -1) & (up < h) & (u < 2.8 * (1 - up / h)); p.put(q, 'f58c2e'); p.put(q & (u < 1.3 * (1 - up / h)) & (up < h * .6), 'ffe08a')
    p.put(nd.binary_dilation(p.m, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) & ~p.m, EDGE); return np.dstack([p.a, p.m.astype('u1') * 255])
def wave(k, s=1.):                                       # the hump goes through it from tail to head
    out = []; n = 5
    for i in range(n): b = max(0., np.cos((i / (n - 1.) - k) * np.pi * 1.6)) ** 2 * 4.5 * s; out.append(((-12 + i * 5.8) * (1 - .10 * s * np.sin(k * np.pi)), b if 0 < i < n - 1 else 0, (4, 5.4, 6.4, 6.2, 5)[i]))
    return tuple(out)
REAR = ((-9, 0, 4.4), (-5, 0, 6), (0, 1, 7), (3, 8, 6.4), (6, 16, 5.2))
BALL = [tuple((9 * np.cos(a0 + i * 1.15) * .62, 5.4 + 9 * np.sin(a0 + i * 1.15) * .62, (4, 5, 5.6, 5.4, 5)[i]) for i in range(5)) for a0 in (0, -np.pi / 2, -np.pi, -1.5 * np.pi)]
MAGGOT = dict(idle=[dict(), dict(back=((-12, 0, 4.2), (-7, 0, 5.8), (-1, 0, 6.8), (5, 0, 6.5), (11, 0, 5)))], crawl=[dict(back=wave(k), flame=3, seed=i) for i, k in enumerate((0, .25, .5, .75, 1.))],
    tell=[dict(back=REAR, jaw=1), dict(back=REAR, jaw=2, eye='ffffff', flame=5, seed=1), dict(back=tuple((x, h, r * 1.08) for x, h, r in REAR), jaw=3, eye='ffffff', flame=8, seed=2)],
    roll=[dict(back=b, flame=6, seed=i, eye='ffffff') for i, b in enumerate(BALL)],
    spent=[dict(heat=0, eye='b04a2a', back=((-13, 0, 3.6), (-7, 0, 4.6), (-1, 0, 5.2), (5, 0, 5), (11, 0, 4.4))), dict(heat=0, eye='7a3426', back=((-13, 0, 3.8), (-7, 0, 5), (-1, 0, 5.7), (5, 0, 5.2), (11, 0, 4.4)))], light=[dict(heat=.4, flame=2, seed=4)])

# ---- FLAME ---- what it leaves on the bone: small while it only warns, tall while it burns
FW, FH, FX, FY = 28, 36, 14, 31
def flame(h=18., seed=0, wide=7.):
    w.size(FW, FH); p = Pic(); g = np.random.default_rng(seed); T = [(FX + dx, h * k, wide * s, g.uniform(-3, 3)) for dx, k, s in ((-4, .62, .55), (4, .7, .55), (0, 1., .8))]
    for c, big in (('a8301e', 1.), ('f0681e', .8), ('ffb03a', .56), ('fff0a8', .3)):
        for x, hh, r, sway in T: H = hh * (big * .85 + .15); up = (FY - w.yy) / max(H, 1); q = (up >= 0) & (up < 1); u = np.abs(w.xx - x - sway * up * up); p.put(q & (u < r * big * np.sqrt(np.clip(1 - up, 0, 1)) * (.75 + .6 * up)), c)
    return np.dstack([p.a, p.m.astype('u1') * 255])
FLAME = dict(low=[dict(h=6, seed=i, wide=5) for i in (1, 2)], tall=[dict(h=20 + i % 2 * 3, seed=3 + i) for i in range(4)])

# ---- OLD GUARD ---- armour in the shape of a bird. Nobody is in it: a coal burns where the breast should be. Beaten, it falls in a heap and the coal hops out
GW, GH, GX, GY = 132, 88, 54, 80
ST, STL, STD, STE, BONE, BONED = '6c6478', 'a79cae', '433a54', '170c1c', 'e6d6bc', 'a08474'
def at(cx, cy, a): c, s = np.cos(np.deg2rad(a)), np.sin(np.deg2rad(a)); return lambda u, v: (cx + u * c - v * s, cy + u * s + v * c)
def plate(p, f, pts, c=ST, lit=STL, dark=STD, low=.62):       # a plate: lit along its upper left edge, dark below
    q = [f(*k) for k in pts]; m = p.poly(q, c); ys = [k[1] for k in q]; y0, y1 = min(ys), max(ys); p.put(m & (w.yy > y0 + (y1 - y0) * low), dark)
    e = m & ~np.roll(np.roll(m, 1, 0), 1, 1); p.put(e, lit); p.put(nd.binary_dilation(m) & ~p.m, STE); return m
def halberd(p, f, near=True):
    p.line([f(-24, 0), f(34, 0)], STE, 5); p.line([f(-24, 0), f(34, 0)], BONED, 3); p.line([f(-24, -1), f(34, -1)], BONE, 1)
    plate(p, f, [(26, -3), (30, -13), (42, -14), (47, -4), (44, 4), (34, 2)], 'c9b8a4', 'fff2dc', '84706c', .7); plate(p, f, [(30, 2), (36, 4), (31, 11)], 'c9b8a4', 'fff2dc', '84706c')
def guard(legs=((-7, 0), (7, 0)), bob=0., lean=0., spear=(17, -25, -76), head=0., coal=1., glint=False, cape=0.):
    w.size(GW, GH); p = Pic(); hx, hy = GX + lean * .35, GY - 17 + bob; b = at(hx, hy - 11, lean)
    p.poly([b(-7, -9), b(-10, 2), (hx - 19 - cape, GY - 6 + abs(cape) * .3), (hx - 13 - cape, GY - 9), (hx - 9 - cape * .7, GY - 4), (hx - 3, GY - 12), b(2, 6)], '5a1630'); p.line([b(-8, -8), b(-11, 3), (hx - 19 - cape, GY - 6)], '8a2a3a', 1)
    for (fx, fy), z, far in zip(legs, (-3, 3), (True, False)):       # bird's legs: the knee bends backwards
        a, k, c = (hx + z, hy - 1), (hx + z + (fx - z) * .35 - 5, (hy + GY - fy) / 2 + 1), (GX + fx, GY - fy - 1); p.line([a, k, c], STE, 7); p.line([a, k], STD if far else ST, 5); p.line([k, c], STD if far else ST, 3); not far and p.line([(a[0] - 1, a[1]), (k[0] - 1, k[1])], STL, 1)
        for d in (-4, 4, 8): p.line([c, (c[0] + d, c[1] + 1)], STE, 3)
        for d in (-3, 3, 7): p.line([c, (c[0] + d, c[1])], STD if far else STL, 1)
    plate(p, b, [(-9, 6), (8, 6), (10, 14), (3, 12), (-1, 16), (-5, 12), (-11, 14)], ST, STL, STD)                                                # skirt
    plate(p, b, [(-10, -9), (0, -12), (10, -8), (13, 0), (8, 8), (-8, 8), (-12, 0)])                                                              # breast
    for i in range(3): p.line([b(2, -5 + i * 4), b(10 - i, -4 + i * 4)], STE, 3); coal > 0 and p.line([b(3, -5 + i * 4), b(9 - i, -4 + i * 4)], ('ffe08a', 'f8922e', 'd8541e')[i] if coal > .6 else '8a2a1c', 1)
    h = at(*b(3, -17), lean + head); plate(p, h, [(-8, 4), (-9, -5), (-3, -11), (5, -10), (10, -4), (21, 1), (10, 4), (4, 7)], ST, STL, STD, .66)       # helmet with a beak
    p.line([h(3, -3), h(9, -1)], STE, 3); coal > 0 and p.line([h(4, -3), h(8, -2)], 'ffffff' if glint else 'ffb03a', 1)
    for i in range(4): p.line([h(-4 - i, -9 + i * 2), h(-15 - i * 2 - cape * .3, -15 + i * 5)], STE, 3); p.line([h(-4 - i, -9 + i * 2), h(-15 - i * 2 - cape * .3, -15 + i * 5)], ('c8443a', '8a2a3a')[i % 2], 1)
    hand = (GX + spear[0], GY + spear[1]); s = at(*hand, spear[2]); sh = b(-3, -6); el = ((sh[0] + hand[0]) / 2 - 3, (sh[1] + hand[1]) / 2 + 5)
    halberd(p, s); p.line([sh, el, hand], STE, 7); p.line([sh, el, hand], ST, 5); p.line([(sh[0], sh[1] - 1), (el[0], el[1] - 1)], STL, 1)
    plate(p, b, [(-10, -10), (-3, -13), (4, -8), (3, -2), (-8, -1)], ST, STL, STD); m = disc(*hand, 3); p.put(disc(*hand, 4), STE); p.put(m, STL)
    if glint: x, y = s(44, -8); p.line([(x - 5, y), (x + 5, y)], 'ffffff', 1); p.line([(x, y - 5), (x, y + 5)], 'ffffff', 1)
    return np.dstack([p.a, p.m.astype('u1') * 255])
def heap(k=1., shake=0.):                                       # k: how far it has come down
    w.size(GW, GH); p = Pic(); up = (1 - k) * 20
    halberd(p, at(GX + 2, GY - 7 - up * .7, 6 - 40 * (1 - k)))
    plate(p, at(GX - 9, GY - 9 - up * .5, -24 + shake), [(-9, 6), (8, 6), (10, -6), (0, -9), (-10, -6)]); plate(p, at(GX + 4 + shake * .3, GY - 11 - up, 14 - shake), [(-10, -7), (0, -10), (10, -6), (12, 2), (8, 8), (-9, 8), (-12, 0)])
    for i in range(3): p.line([(GX + 4, GY - 15 - up + i * 4), (GX + 11, GY - 13 - up + i * 4)], STE, 2)
    h = at(GX + 19 + shake * .4, GY - 9 - up * 1.5, 24 + shake); plate(p, h, [(-8, 4), (-9, -5), (-3, -11), (5, -10), (10, -4), (21, 1), (10, 4), (4, 7)]); p.line([h(3, -3), h(9, -1)], STE, 3)
    return np.dstack([p.a, p.m.astype('u1') * 255])
W4 = (((-10, 0), (9, 0)), ((-3, 3), (3, 0)), ((8, 0), (-9, 0)), ((3, 0), (-3, 3)))
GUARD = dict(idle=[dict(), dict(bob=1, cape=1)], walk=[dict(legs=l, bob=-(i % 2), lean=5, cape=2 + i % 2 * 2) for i, l in enumerate(W4)],
    tell=[dict(lean=-6, spear=(2, -36, -110), legs=((-10, 0), (8, 0))), dict(lean=-12, spear=(-6, -42, -138), glint=True, legs=((-12, 0), (9, 0)), cape=-2), dict(lean=-14, spear=(-7, -42, -144), glint=True, legs=((-12, 0), (9, 0)), cape=-3)],
    blow=[dict(lean=10, spear=(18, -36, -30), legs=((-12, 0), (13, 0)), cape=7, glint=True), dict(lean=24, spear=(20, -19, 10), legs=((-14, 0), (15, 0)), bob=3, cape=9)], held=[dict(lean=22, spear=(20, -18, 11), legs=((-14, 0), (15, 0)), bob=3, cape=4), dict(lean=19, spear=(19, -18, 11), legs=((-14, 0), (15, 0)), bob=2, cape=2)])
HEAP = dict(fall=[dict(k=.35), dict(k=.8)], heap=[dict()], shake=[dict(shake=5), dict(shake=-5)], rise=[dict(k=.7), dict(k=.2)])
def guards(**k): return heap(**{a: b for a, b in k.items() if a != 'down'}) if k.get('down') else guard(**k)
GUARD.update({m: [dict(down=1, **k) for k in l] for m, l in HEAP.items()})
# ---- COAL ---- the one who really lives in it: a spark on two thin legs, in a hurry to get home
KW, KH, KX, KY = 32, 32, 16, 28
def coal(hop=0., legs=2, big=1., seed=0, eye='fff8e0'):
    w.size(KW, KH); p = Pic(); y = KY - 7 - hop; g = np.random.default_rng(seed)
    for s in (-1, 1): p.line([(KX + s * 2, y + 3), (KX + s * (2 + legs), KY - hop * .6)], '8a2a1c', 1)
    for c, r in (('a8301e', 6.4), ('f0681e', 5.2), ('ffb03a', 3.9), ('fff0a8', 2.3)):
        r *= big; h = r * g.uniform(1.5, 2.1); up = (y - w.yy) / h; p.put(disc(KX, y, r) | ((up > 0) & (up < 1) & (np.abs(w.xx - KX + up * 2) < r * (1 - up))), c)
    for d in (-1, 3): p.put((w.xx == KX + d) & (np.abs(w.yy - y) < 2), '43101c')
    return np.dstack([p.a, p.m.astype('u1') * 255])
COAL = dict(run=[dict(legs=2, seed=1), dict(legs=4, hop=4, seed=2), dict(legs=1, hop=2, seed=3), dict(legs=4, seed=4)])

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/Temp/small_foes', exist_ok=True); ONLY = sys.argv[1:]
    for name, fn, moves, cw, ch, px, py, bg in (('Maggot', maggot, MAGGOT, MW, MH, MX, MY, (70, 19, 52)), ('BoneFlame', flame, FLAME, FW, FH, FX, FY, (70, 19, 52)), ('OldGuard', guards, GUARD, GW, GH, GX, GY, (70, 19, 52)), ('Coal', coal, COAL, KW, KH, KX, KY, (70, 19, 52))):
        if ONLY and name not in ONLY: continue
        F = [(f'{m}_{i}', fn(**k)) for m, l in moves.items() for i, k in enumerate(l)]; N = 6; sheet = np.zeros((-(-len(F) // N) * ch, N * cw, 4), 'u1')
        for n, a in F: e = a[..., 3] > 0; (e[:3].any() or e[-3:].any() or e[:, :3].any() or e[:, -3:].any()) and print('   touches the edge:', name, n)
        for i, (_, a) in enumerate(F): sheet[i // N * ch:i // N * ch + ch, i % N * cw:i % N * cw + cw] = a
        sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/{name}.png'); json.dump(dict(cw=cw, ch=ch, cols=N, px=px, py=py, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/{name}.json', 'w'))
        o = Image.new('RGB', im.size, bg); o.paste(im, (0, 0), im); o.resize((im.width * 4, im.height * 4), 0).save(f'{ROOT}/Temp/small_foes/{name}_look.png'); print(name, len(F), im.size)
