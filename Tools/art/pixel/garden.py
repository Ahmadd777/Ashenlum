# WHAT HE GROWS while the first gardener is about to cut it: a red seed out of her apron, and what becomes of it if she is kept away for two breaths.
#   py -3 garden.py -> Assets/Sprites/Pixel/Foes/Bloom.png, sheets/foes/Bloom.json, Temp/small_foes/Bloom_look.png
# grow_0..6 is one plant that gets taller (its bud shows how far it is), open_0..1 the bursting, bloom_<colour> stands for the rest of the fight and carries him, cut_0..2 is what she leaves, hold_0..3 are the vines round her.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
CW, CH, GX, GY = 136, 136, 68, 128
G, GD, GL, GG = '5f9a3c', '35632f', 'a5d25a', '234527'; SEPAL, SEPALD = '3f7a3a', '2a5230'
REDS = dict(red=('d8412f', '94222c', 'ff8a5a', 'ffc79a'), cream=('f0dc9c', 'c09a4e', 'fff6d4', 'ffffff'), lilac=('b98ad6', '74509c', 'e2c2f4', 'fbeeff'))
def out(p): return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])
def outline(p):
    m = p.m.copy(); r = np.zeros_like(m)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): r |= np.roll(np.roll(m, dy, 0), dx, 1)
    p.put(r & ~m, '140c1c')
def new(): w.size(CW, CH); return Pic()
def leaf(p, x, y, dx, dy, fat, droop=.3):                 # from its root to its point, the light on the upper half
    a, b = np.array([x, y], float), np.array([x + dx, y + dy], float); n = np.array([dy, -dx]) / (np.hypot(dx, dy) + 1e-6); n = n if n[1] < 0 else -n; mid = a + (b - a) * .5; c = np.array([0, abs(dx) * droop])
    up, lo = mid + n * fat, mid - n * fat * .7; m = p.poly(curve([tuple(a), tuple(a * .6 + b * .4 + n * fat), tuple(up * .4 + b * .6), tuple(b + c), tuple(lo * .5 + b * .5 + c * .4), tuple(a * .6 + b * .4 - n * fat * .6), tuple(a)]).tolist(), G)
    rib = curve([tuple(a), tuple(mid + n * fat * .1), tuple(b + c)]).tolist(); under = np.zeros_like(m); f = np.interp(w.xx[0], *zip(*sorted(rib))) if abs(dx) > 2 else None
    if f is not None: p.put(m & (w.yy > f[None]), GD)
    p.put(edge(m, 1) & m, GL); p.line(rib[:-2], GG)
def stem(p, pts, fat):
    c = curve(pts).tolist(); p.line(c, GD, fat); p.line([(x - .8, y) for x, y in c], G, max(1, fat - 2)); fat > 3 and p.line([(x - fat * .3, y) for x, y in c], GL, 1); return c
def bud(p, x, y, r, show, cs=REDS['red']):                # show: how much of the red is out
    yy, xx = w.yy, w.xx; q = curve([(x, y - r * 1.9), (x + r * .8, y - r * .7), (x + r, y + r * .3), (x + r * .5, y + r), (x - r * .5, y + r), (x - r, y + r * .3), (x - r * .8, y - r * .7), (x, y - r * 1.9)]).tolist(); m = p.poly(q, cs[0]); p.put(m & (xx > x + r * .25), cs[1]); p.put(m & (np.hypot(xx - x + r * .4, yy - y + r * .3) < r * .4), cs[2]); r > 6 and p.line(curve([(x, y - r * 1.8), (x + r * .1, y - r * .6), (x - r * .1, y + r * .5)]).tolist(), cs[1])
    lim = y - r * 1.5 + show * r * 2.1
    for s in (-1, 1): z = p.poly(curve([(x + s * r * .1, y + r), (x + s * r * 1.05, y + r * .5), (x + s * r * .95, max(lim, y - r * 1.2)), (x + s * r * .45, max(lim, y - r) + r * .5), (x + s * r * .1, y + r)]).tolist(), SEPAL if s < 0 else SEPALD); p.put(edge(z, 1) & z, G)
def flower(p, x, y, cs, wide=1., cup=0.):                  # seen from the side and a little from above: level enough to stand on
    xx, yy = w.xx, w.yy; W_ = 31 * wide
    for i, a in enumerate((-1., -.62, -.22, .22, .62, 1.)):    # the petals that hang towards us
        L = 25 * (1 - .28 * abs(a)); ex, ey = x + a * W_ * 1.12, y + L * (.80 - .5 * abs(a)) * (1 - cup) - 14 * cup; r = 9.4 * wide * (1 - .15 * abs(a)); m = p.poly(curve([(x + a * W_ * .5 - r * .8, y - 1), (ex - r, ey - r * .4), (ex, ey + r * .55), (ex + r, ey - r * .4), (x + a * W_ * .5 + r * .8, y - 1)]).tolist(), cs[0]); p.put(m & (yy > y + (ey - y) * .55 + 2), cs[1]); p.put(edge(m, 0, -1) & m & (a > -2), cs[2]); p.line([(x + a * W_ * .5, y + 2), (x + a * W_ * .9, y + (ey - y) * .7)], cs[1])
    e = ((xx - x) / W_) ** 2 + ((yy - y) / (5.4 + 3 * cup)) ** 2; m = e < 1; p.put(m, cs[2]); p.put(m & (yy > y + 1) & (e > .55), cs[0]); p.put(m & (e < .42), 'e8a03c'); p.put(m & (e < .42) & (yy > y + .5), 'a8642c'); p.put(m & (e < .3) & ((xx * 3 + yy * 5) % 7 < 2), 'ffe08a'); p.put(edge(m, 1) & m, cs[3])
def plant(k):                                             # 0..6
    p = new(); x, y = GX, GY; h = (7, 17, 30, 44, 56, 66, 72)[k]; b = (3, 3, 4, 5, 6, 6, 7)[k]; s = (0, 2, -3, 3, -2, 2, 0)[k]; q = [(x, y + 2), (x + s, y - h * .4), (x - s, y - h * .75), (x + s * .5, y - h)]; stem(p, q, b)
    if k == 0: leaf(p, x, y - 5, -9, -5, 3); leaf(p, x, y - 5, 9, -6, 3); p.put(np.hypot(w.xx - x, w.yy - y + 1) < 3.6, 'd8412f'); p.put(np.hypot(w.xx - x + 1, w.yy - y + 2) < 1.4, 'ff8a5a'); return p
    for i, (at, dx, dy, f) in enumerate(((.18, -15, -7, 5), (.30, 17, -8, 5), (.48, -20, -10, 6), (.60, 20, -11, 6), (.80, -13, -9, 4))):
        if k < i: break
        g = min(1., .42 + .16 * (k - i)); leaf(p, x + s * (.5 if i % 2 else -.3), y - h * at, dx * g * (1 + .05 * k), dy * g, f * g)
    r = (0, 3.4, 4.6, 6.4, 8.2, 10, 12)[k]; bud(p, x + s * .5, y - h - r * .6, r, (0, 0, .15, .3, .5, .72, .95)[k]); return p
def opening(k):
    p = new(); x, y = GX, GY; stem(p, [(x, y + 2), (x + 2, y - 30), (x - 1, y - 52), (x, y - 70)], 8)
    for at, dx, dy, f in ((14, -21, -8, 6), (22, 23, -9, 6), (36, -25, -11, 7), (44, 24, -12, 7)): leaf(p, x, y - at, dx, dy, f)
    c = REDS['red']; xx, yy = w.xx, w.yy
    if k == 0: bud(p, x, y - 78, 14, 1., ('ff8a5a', 'd8412f', 'ffc79a', 'ffffff')); [p.line([(x + np.cos(a) * 24, y - 82 + np.sin(a) * 24), (x + np.cos(a) * 34, y - 82 + np.sin(a) * 34)], 'ffe08a', 2) for a in np.linspace(0, 2 * np.pi, 9)[:-1]]
    else: flower(p, x, y - 74, ('ff8a5a', 'd8412f', 'ffc79a', 'ffffff'), .74, .9); [p.put(np.hypot(xx - x - a, yy - y + b) < 1.8, 'ffe08a') for a, b in ((-40, 96), (-22, 112), (4, 118), (27, 108), (44, 92), (-50, 78), (52, 76))]
    return p
def bloomed(c, sway=0):
    p = new(); x, y = GX, GY; stem(p, [(x - 2, y + 2), (x + 3, y - 26), (x - 2, y - 50), (x, y - 68)], 10)
    for s in (-1, 1): p.line(curve([(x + s * 3, y + 2), (x + s * 9, y - 5), (x + s * 17, y + 1)]).tolist(), GD, 4); p.line(curve([(x + s * 3, y + 1), (x + s * 9, y - 6), (x + s * 17, y)]).tolist(), G, 1)
    for at, dx, dy, f in ((12, -24, -7, 7), (20, 26, -8, 7), (34, -29, -10, 8), (42, 27, -11, 8)): leaf(p, x, y - at, dx, dy + sway, f)
    flower(p, x, y - 70, REDS[c]); return p
def fallen(k):
    p = new(); x, y = GX, GY; p.line([(x - 3, y + 1), (x - 3, y - 7)], GD, 6); p.line([(x - 4, y + 1), (x - 4, y - 7)], G, 3); p.line([(x - 6, y - 8), (x, y - 6)], 'd6eaa0', 2)
    if k == 0: stem(p, [(x + 4, y - 12), (x + 20, y - 34), (x + 34, y - 50)], 5); leaf(p, x + 12, y - 24, -14, -10, 5); leaf(p, x + 22, y - 36, 15, 2, 5); bud(p, x + 40, y - 54, 7, .4)
    if k == 1: stem(p, [(x + 8, y - 4), (x + 28, y - 8), (x + 46, y - 6)], 5); leaf(p, x + 18, y - 6, -3, -14, 4); leaf(p, x + 32, y - 7, 9, -11, 4); bud(p, x + 54, y - 7, 6, .4)
    if k == 2: stem(p, [(x + 10, y - 2), (x + 30, y - 4), (x + 44, y - 2)], 4); [p.put(np.hypot(w.xx - x - a, w.yy - y + b) < 2, c) for a, b, c in ((20, 1, 'd8412f'), (34, 1, '94222c'), (48, 2, 'd8412f'), (55, 1, '94222c'))]
    return p
def holds(k):                                             # thorned vines that come up round her, higher in every picture, drawn over her
    p = new(); x, y = GX, GY; r = np.random.default_rng(4)
    for i, (a, b, c, h) in enumerate(((-44, 30, -14, 62), (46, -26, 18, 74), (-26, 40, 8, 84), (30, -40, -20, 50))):
        full = curve([(x + a, y + 2), (x + a * .9, y - h * .32), (x + b, y - h * .55), (x + c, y - h * .8), (x + c * .2, y - h)]).tolist(); q = full[:max(3, int(len(full) * (.35, .7, 1., 1.)[k]))]; p.line(q, GD, 6); p.line([(u - 1, v) for u, v in q], G, 3)
        for j in range(3, len(q) - 1, 5): u, v = q[j]; s = 1 if j % 2 else -1; p.poly([(u - 2, v - 1), (u + s * 7, v - 4), (u + 2, v + 2)], 'e8d6a4')
        if k == 3: u, v = q[-1]; bud(p, u, v - 3, 4.5, 1.)
    return p
BINE, BINED, BINEL = '7a4a78', '452a4c', 'b98ab0'            # what SHE sows: bindweed, the one plant every gardener hates. Violet and thorned, so nobody takes it for his own
def weed(k):                                              # 0..2 it winds up, 3 is what a blow leaves
    p = new(); x, y = GX, GY; H_ = (9, 21, 33, 8)[k]
    if k == 3:
        for a, b, c in ((-16, -6, -3), (-3, 8, -5), (9, 19, -2)): p.line([(x + a, y + c + 1), ((2 * x + a + b) / 2, y + c - 3), (x + b, y + c)], BINED, 4); p.line([(x + a, y + c), ((2 * x + a + b) / 2, y + c - 4), (x + b, y + c - 1)], BINE, 2)
        return p
    for i, (a, ph, h) in enumerate(((-15, 0, .8), (15, 2, .9), (0, 1, 1.))):
        q = curve([(x + a + np.sin(ph + j * 1.7) * (6 - i), y + 2 - H_ * h * j / 5) for j in range(6)]).tolist(); p.line(q, BINED, 5); p.line([(u - 1, v) for u, v in q], BINE, 2)
        for j in range(1 + k): u, v = q[int(len(q) * (.25 + .27 * j))]; s = 1 if (j + i) % 2 else -1; p.poly([(u, v - 2), (u + s * 7, v - 3), (u, v + 2)], 'e8d6c8')
        if k: u, v = q[-1]; p.poly([(u - 5, v - 5), (u + 5, v - 5), (u + 1, v + 2), (u - 1, v + 2)], BINEL); p.line([(u - 5, v - 5), (u + 5, v - 5)], 'f4e4f0', 2)
    return p
def husk():
    p = new(); x, y = GX, GY - 5; p.put(np.hypot(w.xx - x, w.yy - y) < 5, BINED); p.put(np.hypot(w.xx - x + 1, w.yy - y + 1) < 2.6, BINE); [p.poly([(x + np.cos(a) * 4 - 1, y + np.sin(a) * 4), (x + np.cos(a) * 9, y + np.sin(a) * 9), (x + np.cos(a) * 4 + 1, y + np.sin(a) * 4 + 1)], 'e8d6c8') for a in (.4, 2., 3.6, 5.2)]; return p
def dropped():
    p = new(); x, y = GX, GY - 5; p.put(np.hypot((w.xx - x) / .85, w.yy - y) < 5.2, 'd8412f'); p.put((np.hypot((w.xx - x) / .85, w.yy - y) < 5.2) & (w.xx > x + 1), '94222c'); p.put(np.hypot(w.xx - x + 1.6, w.yy - y + 1.6) < 1.9, 'ffc79a'); p.line([(x, y - 5), (x + 2, y - 8)], G, 2); return p
def fin(p, cut=True):
    if cut: p.m &= w.yy <= GY - 1
    outline(p); return out(p)
F = [(f'grow_{i}', lambda i=i: fin(plant(i))) for i in range(7)] + [(f'open_{i}', lambda i=i: fin(opening(i))) for i in range(2)] + [(f'{c}_{i}', lambda c=c, i=i: fin(bloomed(c, i * 2))) for c in REDS for i in range(2)] + [(f'cut_{i}', lambda i=i: fin(fallen(i))) for i in range(3)] + [(f'hold_{i}', lambda i=i: fin(holds(i))) for i in range(4)] + [('drop_0', lambda: fin(dropped()))] + [(f'weed_{i}', lambda i=i: fin(weed(i))) for i in range(4)] + [('husk_0', lambda: fin(husk()))]
if __name__ == '__main__':
    F = [(n, f()) for n, f in F]; C = 7; sheet = np.zeros((-(-len(F) // C) * CH, C * CW, 4), 'u1')
    for i, (n, a) in enumerate(F):
        t = a[..., 3] > 0; (t[:3].any() or t[:, :3].any() or t[:, -3:].any()) and print(n, 'touches the edge'); sheet[i // C * CH:i // C * CH + CH, i % C * CW:i % C * CW + CW] = a
    sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/Bloom.png'); json.dump(dict(cw=CW, ch=CH, cols=C, px=GX, py=GY, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/Bloom.json', 'w'))
    o = Image.new('RGB', im.size, (127, 154, 92)); o.paste(im, (0, 0), im); o = o.resize((o.width * 2, o.height * 2), 0); o.save(f'{ROOT}/Temp/small_foes/Bloom_look.png'); print('Bloom', len(F), im.size)
