# What fire does to a foe: the burning blow, the thrown tongue, and the flames that stay on him.   python3 burnhit.py -> burst, burst_small, onfoe (.png, .json); python3 look.py -> looks, gif
import sys, os, json; sys.dont_write_bytecode = True; import numpy as np; from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,); Z = 8
C = {k: hx(v) for k, v in dict(k='0a090d', r='b42f1b', o='ef791b', y='fdc749', W='fdf3c3', b='ead8ae', s='8d7a5f', f='15131a', F='3a3742', m='4a413c', n='6e645b', e='7a2a14').items()}
class Pic:
    def __init__(s, w, h, cx, cy): s.w, s.h, s.cx, s.cy = w, h, cx, cy; s.a = np.zeros((h, w, 4), 'u1')
    def mask(s, pts): im = Image.new('L', (s.w * Z, s.h * Z)); ImageDraw.Draw(im).polygon([((x + s.cx + .5) * Z, (y + s.cy + .5) * Z) for x, y in pts], fill=1); return np.asarray(im).reshape(s.h, Z, s.w, Z).sum((1, 3)) > Z * Z * .45
    def put(s, m, c): s.a[m] = C[c] if c else 0
    def dot(s, x, y, c): X, Y = round(x + s.cx), round(y + s.cy); 0 <= X < s.w and 0 <= Y < s.h and s.a.__setitem__((Y, X), C[c])
def ring(m): n = np.zeros_like(m); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; return n & ~m
def star(sp, k, hub, off=(0, 0)):                          # spikes (degrees, length, half width at the hub); k: how big this layer is
    o = []
    for a, l, w in sp: a = np.deg2rad(a); u = np.array((np.cos(a), -np.sin(a))); n = np.array((-u[1], u[0])); o.append([tuple(np.array(off) + q) for q in (-u * hub * .3 - n * w * k, n * 0 + u * l * k ** 1.15, -u * hub * .3 + n * w * k)])
    t = np.linspace(0, 2 * np.pi, 11); return o + [[(off[0] + hub * k * np.cos(q), off[1] + hub * k * np.sin(q)) for q in t]]
def fire(p, sp, hub, layers=(('r', 1), ('o', .8), ('y', .56), ('W', .36)), off=(0, 0)):
    f = np.zeros((p.h, p.w), bool)
    for c, k in layers:
        for q in star(sp, k, hub, off): m = p.mask(q); p.put(m, c); f |= m
    return f
def tongue(p, pts, layers=(('r', 1), ('o', .72), ('y', .4))):   # a torn lick: x, y, half width along its way
    q = np.array(pts, float); d = np.gradient(q[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1)
    for c, k in layers: w = q[:, 2:] * k; e = q[:, :2].copy(); e[-1] = e[-2] + (e[-1] - e[-2]) * k; p.put(p.mask(np.concatenate([e + n * w, (e - n * w)[::-1]])), c)
def feather(p, x, y, a, l=10, c=1.6):                       # a long black one, bent, its quill of bone
    a = np.deg2rad(a); u = np.array((np.cos(a), -np.sin(a))); n = np.array((-u[1], u[0])); o = np.array((x, y)); tongue(p, [tuple(o - u * l * .36) + (.9,), tuple(o + n * c * .7) + (1.5,), tuple(o + u * l * .3 + n * c * .5) + (1.1,), tuple(o + u * l * .5) + (.1,)], (('f', 1),)); q = o - u * l * .36; p.dot(*q, 'b'); p.dot(*(q - u * 1.2), 'b'); p.dot(*(o + n * c * .5), 'F'); p.dot(*(o + u * 1.6 + n * c * .5), 'F')
def splinter(p, x, y, a, l=5):
    a = np.deg2rad(a); u = np.array((np.cos(a), -np.sin(a))); [p.dot(x + u[0] * t, y + u[1] * t, 'b' if t < l - 1.5 else 's') for t in np.linspace(0, l - 1, l * 2)]
def smoke(p, licks, embers=()):                             # torn, not round: the same licks as the fire, burnt out
    m = np.zeros((p.h, p.w), bool); before = p.a.copy()
    for q in licks: p.a[:] = 0; tongue(p, q, (('m', 1),)); m |= p.a[..., 3] > 0
    p.a[:] = before; p.put(m, 'm'); up = m & np.roll(m, 1, 0) & ~np.roll(m, 3, 0); p.put(up & (np.arange(p.w) % 7 > 1), 'n')
    for x, y, c in embers: p.dot(x, y, c)
def rim(p): p.put(ring(p.a[..., 3] > 0), 'k')
# ---- the burning blow. The blow goes to the right; the dot (20, 30) of the cell lies where the blade meets him
def burst(i):
    p = Pic(60, 58, 20, 30)
    if i == 0:                                              # the blade goes in: white, narrow, all at once
        fire(p, [(4, 27, 4), (38, 15, 3), (78, 20, 3), (128, 13, 3), (176, 15, 2.6), (232, 13, 3), (284, 17, 3), (330, 17, 3.4)], 6, (('r', 1), ('o', .9), ('y', .78), ('W', .66)))
    if i == 1:                                              # it tears open to the far side
        fire(p, [(12, 30, 6), (-10, 28, 5), (38, 24, 5), (66, 21, 4), (98, 20, 3.6), (140, 13, 3.4), (190, 11, 3), (236, 13, 3.4), (276, 18, 4), (312, 20, 5)], 10, off=(1, 0)); fire(p, [(6, 20, 3), (52, 11, 2.6), (300, 11, 2.6)], 5, (('W', 1),), (1, 0))
        for q in ((15, -14, 42), (4, -20, 80), (21, 9, -20), (9, 17, -62)): feather(p, *q)
    if i == 2:                                              # torn open: a ragged mouth of fire, the near side is gone already
        fire(p, [(16, 33, 7), (-8, 34, 6), (-30, 24, 5), (40, 30, 6), (66, 25, 4.4), (96, 21, 3.4), (-62, 23, 5), (-100, 15, 3.6)], 13, (('r', 1), ('o', .84), ('y', .58)), (4, 0))
        hole = p.mask([(-16, -12), (-4, -9), (1, -15), (4, -7), (13, -8), (9, -2), (19, 1), (9, 4), (12, 10), (3, 7), (0, 15), (-5, 8), (-16, 12)]); hot = np.zeros_like(hole)
        for _ in range(2): hot |= ring(hole | hot)
        on_ = p.a[..., 3] > 0; p.put(hot & on_ & ~hole, 'W'); p.put(hole, None); [tongue(p, q, (('r', 1), ('o', .6))) for q in ([(-5, -4, 1.4), (-10, -7, 1.6), (-16, -8, .2)], [(-4, 6, 1.4), (-8, 11, 1.6), (-10, 17, .2)])]
        for q in ((23, -20, 35), (-6, -19, 115), (29, 13, -20), (9, 21, -75), (-13, 2, 190)): feather(p, *q)
    if i == 3:                                              # rags of fire fly on alone, smoke takes their place
        smoke(p, ([(-3, -1, 1), (2, -6, 2.8), (1, -12, 2.2), (4, -19, .2)], [(6, -4, 1.4), (12, -7, 2.8), (19, -9, .2)], [(6, 4, 1.2), (12, 3, 2.4), (21, 2, .2)], [(1, 6, 1), (5, 10, 2), (8, 17, .2)]), ((3, -6, 'o'), (3, -7, 'r'), (12, -6, 'r'), (13, 3, 'o')))
        for q in ([(17, -9, 2), (23, -14, 2.4), (32, -19, .2)], [(21, 4, 2), (27, 5, 2.4), (35, 9, .2)], [(11, 12, 1.6), (15, 16, 1.8), (21, 21, .2)], [(-1, -13, 1.4), (-2, -18, 1.6), (1, -25, .2)]): tongue(p, q)
        for q in ((27, -4, 15), (-11, -17, 140), (29, 18, -45), (3, 21, -95), (-14, 9, 205)): feather(p, *q)
    if i == 4:
        smoke(p, ([(3, 1, 1.6), (7, -6, 3.2), (13, -12, 3), (14, -20, .2)], [(9, -3, 2), (16, -5, 2.6), (24, -11, .2)], [(5, -8, 2.2), (2, -14, 2), (4, -21, .2)]), ((10, -7, 'o'), (11, -7, 'r'), (16, -6, 'r')))
        for q in ([(25, -15, 1.2), (29, -18, 1.5), (34, -22, .2)], [(26, 7, 1.2), (30, 9, 1.5), (34, 14, .2)]): tongue(p, q, (('r', 1), ('o', .6)))
        for q in ((29, 0, -20), (-13, -12, 165), (26, 20, -70)): feather(p, *q)
    if i == 5:
        smoke(p, ([(9, -10, 1), (12, -15, 2), (10, -20, 1.6), (13, -25, .2)], [(18, -11, .8), (21, -15, 1.6), (26, -19, .2)]))
        feather(p, 29, 7, -65)
        for x, y in ((24, -5), (14, 4)): [p.dot(x + a, y + b, c) for a, b, c in ((0, 0, 'y'), (1, 0, 'o'), (0, 1, 'o'), (1, 1, 'r'))]
    SP = {1: ((26, -10, 22, 6), (17, 14, -40, 6), (-10, -12, 130, 5)), 2: ((32, -8, 15, 6), (20, 20, -42, 6), (-15, -14, 140, 5), (11, -23, 65, 4)), 3: ((32, 1, -5, 5), (21, 23, -45, 4), (14, -23, 60, 4))}
    for q in SP.get(i, ()): splinter(p, *q)
    rim(p)
    return p.a
def small(i):                                               # the tongue: it slaps him, it does not break him
    p = Pic(26, 26, 9, 13)
    if i == 0: fire(p, [(2, 13, 2.6), (70, 9, 2), (160, 7, 2), (292, 9, 2.2)], 3.6, (('r', 1), ('o', .84), ('y', .66), ('W', .48)))
    if i == 1: fire(p, [(18, 14, 3), (-14, 13, 3), (62, 11, 2.6), (118, 8, 2), (200, 6, 2), (290, 10, 2.6)], 4.6, (('r', 1), ('o', .76), ('y', .46)))
    if i == 2: [tongue(p, q, (('r', 1), ('o', .6))) for q in ([(2, -3, 1.6), (6, -6, 2), (12, -9, .2)], [(3, 1, 2), (8, 1, 2), (14, 3, .2)], [(0, 4, 1.4), (3, 7, 1.6), (7, 10, .2)])]; 0
    if i == 3: smoke(p, ([(2, -1, 1), (5, -5, 2), (4, -9, .2)],)); [p.dot(x, y, c) for x, y, c in ((10, 1, 'o'), (10, 2, 'r'), (11, 1, 'r'))]
    rim(p); return p.a
# ---- flames that hold on to a body: no straight floor under them, they sit on feathers. Pivot: middle of the lower part
def cling(i, end=0):
    p = Pic(30, 26, 15, 19); ph = i * np.pi / 2; s = (1, .62, .34)[end]
    L = []
    for j, (x, y, h, w, t) in enumerate(((-9, 0, 8, 2, 1.3), (-5, 2, 15, 3.2, 4.4), (-1.6, 3, 8, 2, .4), (5, 3, 8, 2, 3.3), (8, 1, 12, 2.8, 2.4))):      # two rags of fire, a gap between; they lean back, away from the blow
        h = h * s * (1 + .22 * np.sin(ph + t)); b = 1.2 + 1.5 * np.sin(ph + t + .8)
        if end < 2 or j in (1, 4): L.append([(x - .8, y, w * .6), (x, y - h * .25, w), (x + b * .3, y - h * .58, w * .62), (x + b * 1.4, y - h, .1)])
    for c, k in (('r', 1), ('o', .74), ('y', .42)) if end < 2 else (('r', 1), ('o', .5)): [tongue(p, q, ((c, k),)) for q in L]      # layer by layer, so that the licks melt together
    if not end: [p.dot(x, y, 'W') for x, y in ((-5, 0), (-5, -1), (-5, -2), (8, -1), (8, -2), (-4, 0), (-4, -1))]
    if not end: x, y = ((-7, -11), (9, -12), (0, -14), (10, -14))[i]; p.dot(x, y, 'o'); p.dot(x, y + 1, 'r')
    rim(p); return p.a
def sheet(name, pics, cw, ch, mark, ms, about):
    n = list(pics); o = np.concatenate([pics[k] for k in n], 1); Image.fromarray(o).save(f'{D}/{name}.png', optimize=True); json.dump(dict(cw=cw, ch=ch, cols=len(n), names=n, mark=mark, pivot=[(mark[0] + .5) / cw, (ch - mark[1] - .5) / ch], ms=ms, about=about), open(f'{D}/{name}.json', 'w'), indent=0)
B = {f'burst_{i}': burst(i) for i in range(6)}; T = {f'burst_small_{i}': small(i) for i in range(4)}; O = {f'onfoe_{i}': cling(i) for i in range(4)}; O.update(onfoe_end_0=cling(0, 1), onfoe_end_1=cling(2, 2))
if __name__ == '__main__':
    sheet('burst', B, 60, 58, [20, 30], [50] * 6, 'mark: where the blade meets the foe. The blow goes right; flip for a blow to the left. Hold burst_0 through the hit pause.'); sheet('burst_small', T, 26, 26, [9, 13], [50] * 4, 'the thrown tongue. Goes right; flip for left.'); sheet('onfoe', O, 30, 26, [15, 19], dict(loop=[80] * 4, end=[80, 80]), 'mark lies on the feathers. Two a foe, chest and back, the second two pictures later; the end once.')
    for k, q in {**B, **T, **O}.items(): print(k, len(np.unique(q[q[..., 3] > 0], axis=0)), 'colours', 'touches the edge' if q[0, :, 3].any() or q[-1, :, 3].any() or q[:, 0, 3].any() or q[:, -1, 3].any() else '')
