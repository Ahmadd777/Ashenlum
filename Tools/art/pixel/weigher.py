# The Weigher, first boss (hanging town): a shoebill who weighed the bread of the town. One word for the outline: a bill on a hunched sack.
#   py -3 weigher.py look   -> Temp/small_foes/Weigher_look.png, nothing in the game is touched
#   py -3 weigher.py        -> Assets/Sprites/Pixel/Foes/Weigher.png and sheets/foes/Weigher.json
# Drawn looking right. PX, PY: the ground between her feet.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import worlds as w
from worlds import Pic, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
CW, CH, PX, PY = 176, 144, 76, 132
# Slate feathers (violet in the dark, never the hero's blue), horn, flour cloth, iron.
K, D, M, L = '1d1a26', '363546', '55586c', '8a8fa2'
HK, HD, HM, HL = '4a2a28', '8c5a46', 'c08a62', 'e6bd8c'
CD, CM, CL = '8d7a66', 'c9b898', 'eee2c6'
IR, IL = '14121a', '6b6878'
LEG, LEGD = '6e6258', '453c3a'


def iron(p, x, y, s=1.):
    """One weight: a ring, a neck, a body that gets wider. x, y: where its ring hangs."""
    p.line([(x - 2, y), (x - 2, y + 3), (x + 2, y + 3), (x + 2, y), (x - 2, y)], IR)
    b = p.poly([(x - 3, y + 4), (x + 3, y + 4), (x + 5 * s, y + 12), (x - 5 * s, y + 12)], IR)
    p.put(edge(b, 1), IL)
    p.put(b & (w.xx < x - 1) & (w.yy > y + 5) & (w.yy < y + 11) & (w.xx > x - 4), IL)
    return b


def leg(p, hip, foot, far=False, back=5.):
    """A wader's leg bends backwards. Long shin, long toes."""
    c, d = (LEGD, LEGD) if far else (LEG, LEGD)
    kx, ky = (hip[0] + foot[0]) / 2 - back, (hip[1] + foot[1]) / 2 - 1
    p.line([hip, (kx, ky)], c, 4)
    p.line([(kx, ky), foot], c, 3)
    p.put(np.hypot(w.xx - kx, w.yy - ky) < 2.7, d if not far else c)
    for dx, dy in ((9, 1), (6, -1), (-5, 1)): p.line([foot, (foot[0] + dx, foot[1] + dy)], c, 2)


def bill(p, x, y, a, gape=0.):
    """The shoe. x, y: where it leaves the face; a: how far it points down, in radians; gape: how far it is open."""
    ca, sa = np.cos(a), np.sin(a)
    at = lambda q, g=0.: [(x + u * np.cos(a + g) - v * np.sin(a + g), y + u * np.sin(a + g) + v * np.cos(a + g)) for u, v in q]
    low = p.poly(at([(-2, 2), (6, 5), (18, 7), (27, 4), (29, 2), (10, 0), (-2, 0)], gape), HD)
    p.put(edge(low, -1), HK)
    up = p.poly(at([(-3, -8), (4, -9), (12, -6), (20, -6), (28, -5), (33, 0), (33, 6), (30, 7), (28, 3), (14, 3), (4, 4), (-3, 3)]), HM)
    p.put(edge(up, 1), HL)
    p.put(up & ~np.roll(up, -2, 0), HD)
    for u, v, r in ((9, -1, 1.7), (17, -3, 1.2), (23, 0, 1.0)):         # a few stains, not a pattern
        q = at([(u, v)])[0]
        p.put(up & (np.hypot((w.xx - q[0]) / 1.5, w.yy - q[1]) < r), HD)
    tip = at([(32, 4)])[0]
    p.put(up & (np.hypot(w.xx - tip[0], w.yy - tip[1]) < 4.4), HK)
    return up


def wing(p, x, y, kind, k=0.):
    """x, y: the shoulder. 'shut': laid over her side; 'up': raised over the back, k says how far; 'out': beating down."""
    if kind == 'shut':
        b = p.poly(curve([(x, y - 5), (x + 7, y + 2), (x + 5, y + 16), (x - 6, y + 32), (x - 17, y + 46), (x - 21, y + 44), (x - 19, y + 26), (x - 13, y + 6), (x, y - 5)]), D)
        p.put(b & (w.yy < y + 13 + (x - w.xx) * .55), M)
        p.put(edge(b, 1, 1) & (w.yy < y + 26), L)
        for i, n in enumerate((0, 6, 12)): p.line([(x - 1 - n, y + 18 + i), (x - 12 - n * .55, y + 38 + i * 2)], K)
        return b
    s = 1. if kind == 'up' else -1.
    tip = (x - 34 + 12 * k, y - 40 * k * s)
    f = [(x + 4, y + 3)]
    for i in range(7):                                       # seven long fingers, each its own length
        t = i / 6.
        r = 58 - 20 * t - 3 * (i % 2)
        g = np.pi * (1.02 + (.40 * k * s) * (1 - t) - .16 * t * s)
        f += [(x - 2 + r * np.cos(g), y + r * np.sin(g)), (x - 2 + (r - 13) * np.cos(g - .09 * s), y + (r - 13) * np.sin(g - .09 * s))]
    f += [(x - 6, y + 12)]
    b = p.poly(f, D)
    p.put(b & (np.hypot(w.xx - x, w.yy - y) < 29), M)
    p.put(b & (np.abs(np.hypot(w.xx - x, w.yy - y) - 29) < .8), K)
    p.put(edge(b, 1), L)
    return b


def weigher(up=0., lean=0., head=(0., 0.), tip=.42, gape=0., arm='shut', beat=0., feet=(-8., 9.), irons=4, sway=0., eye='open', belt=True, tuck=0., back=5.):
    """up: how high the body stands over its rest, lean: how far it tips forward (dots at the neck), head: shifts the head,
    tuck: how far the feet hang over the ground (she is in the air)."""
    w.size(CW, CH)
    p = Pic()
    gx, gy = PX, PY
    hip = (gx - 1., gy - 32. - up)
    n = (hip[0] + 13 + lean, hip[1] - 32 + abs(lean) * .35)                              # where the neck leaves the body
    hx, hy = n[0] + 8 + head[0], n[1] - 5 + head[1]
    sh = (hip[0] + 3 + lean * .7, hip[1] - 23 + abs(lean) * .3)                          # shoulder

    if arm != 'shut': wing(p, sh[0] + 6, sh[1] - 2, arm, beat); p.put(p.m, K)             # the far wing is only a shadow
    leg(p, (hip[0] + 5, hip[1] + 6), (gx + feet[1], gy - tuck), True, back)
    tail = p.poly([(hip[0] - 14, hip[1] - 2), (hip[0] - 30, hip[1] + 13), (hip[0] - 25, hip[1] + 16), (hip[0] - 6, hip[1] + 9)], K)
    leg(p, (hip[0] - 3, hip[1] + 6), (gx + feet[0], gy - tuck), False, back)

    b = p.poly(curve([(n[0] - 6, n[1] - 5), (n[0] + 5, n[1] + 2), (n[0] + 7, n[1] + 14), (hip[0] + 15, hip[1] - 2), (hip[0] + 4, hip[1] + 9), (hip[0] - 13, hip[1] + 6),
                      (hip[0] - 19, hip[1] - 10), (sh[0] - 13, sh[1] - 3), (n[0] - 6, n[1] - 5)]), M)
    p.put(b & (w.xx + (w.yy - hip[1]) * .35 > hip[0] + 11 + lean * .5), D)
    p.put(edge(b, 1, 1), L)

    if belt:
        # The apron of the baker: once white, tied over the belly, stained where the bread was.
        a = p.poly([(n[0] + 5, n[1] + 11), (hip[0] + 17, hip[1] - 5), (hip[0] + 14 + sway, hip[1] + 20), (hip[0] + 1 + sway, hip[1] + 22), (hip[0] - 1, hip[1] - 4)], CM)
        p.put(a & (w.xx > hip[0] + 11), CL)
        p.put(a & (w.xx < hip[0] + 4 + sway * .5), CD)
        p.line([(hip[0] + 8, hip[1] + 4), (hip[0] + 8 + sway, hip[1] + 20)], CD)
        s = p.line([(hip[0] - 18, hip[1] - 5), (hip[0] - 4, hip[1] + 1), (hip[0] + 17, hip[1] - 4)], '5d2f20', 3)
        p.put(edge(s, 1), '9a5a34')
        for i in range(irons): iron(p, hip[0] - 14 + i * 9 + sway * (.6 + .1 * i), hip[1] - 1 + (2, 4, 4, 1)[i])

    if arm == 'shut': wing(p, sh[0], sh[1], 'shut')
    else: wing(p, sh[0], sh[1], arm, beat)

    # The neck is short and drawn in; the head is big, with the small tuft at the back.
    p.line([(n[0] - 2, n[1] + 3), (hx - 3, hy + 2)], M, 13)
    for dx, dy in ((-13, -7), (-14, -3), (-11, -10)): p.line([(hx - 5, hy - 3), (hx + dx, hy + dy)], D, 2)
    h = np.hypot((w.xx - hx) / 1.08, w.yy - hy) < 9.2
    p.put(h, M)
    p.put(h & (w.yy > hy + 3), D)
    p.put(edge(h, 1), L)
    bill(p, hx + 7, hy + 2, tip, gape)
    ex, ey = hx + 3, hy - 2
    if eye == 'shut': p.line([(ex - 3, ey + 1), (ex + 3, ey + 1)], K)
    else:
        p.put(np.hypot(w.xx - ex, w.yy - ey) < 3.6, K)
        p.put(np.hypot(w.xx - ex, w.yy - ey) < 2.4, 'ffe9a0' if eye == 'open' else 'fff6dc' if eye == 'glint' else 'ff9a3c')
        p.put(np.hypot(w.xx - ex - .6, w.yy - ey) < .9, K)
        p.line([(ex - 4, ey - 4), (ex + 4, ey - 2)], K, 2)                                # the brow: she is not amused
        if eye == 'glint': p.put((np.abs(w.xx - ex) < 6) & (np.abs(w.yy - ey) < .6) | (np.abs(w.yy - ey) < 6) & (np.abs(w.xx - ex) < .6), 'fff6dc')
    return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])


def look(poses, out, cols=4, k=3, ground=(221, 138, 64)):
    rows = -(-len(poses) // cols)
    o = Image.new('RGB', (cols * CW, rows * CH), ground)
    for i, a in enumerate(poses):
        im = Image.fromarray(a, 'RGBA'); o.paste(im, (i % cols * CW, i // cols * CH), im)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    o.resize((o.width * k, o.height * k), 0).save(out)


# Every movement as strong poses. How long each one is held stands in WeigherBuilder, next to the code of the fight.
MOVES = dict(
    idle=[dict(), dict(up=-1, sway=1, head=(0, 1)), dict(up=-1, sway=1, head=(0, 1), eye='shut'), dict(sway=-1)],
    walk=[dict(feet=(-14, 14), lean=3, sway=-2), dict(feet=(-3, 4), up=2, lean=2, head=(2, 0)), dict(feet=(12, -12), lean=3, sway=2), dict(feet=(5, -3), up=2, lean=2, head=(-1, 1))],
    # Drop. She sinks, the wings go up, the eye flashes, and she is gone.
    squat=[dict(up=-6, lean=3, tip=.7, eye='warn'), dict(up=-10, lean=5, tip=.3, arm='up', beat=.45, eye='warn'), dict(up=-11, lean=5, tip=.1, arm='up', beat=1., eye='glint', gape=.2)],
    rise=[dict(up=6, tuck=2, arm='out', beat=.8, tip=.0, feet=(-12, 2), back=2), dict(up=4, tuck=8, arm='up', beat=.9, tip=.1, feet=(-14, -2), back=1)],
    fall=[dict(up=-2, tuck=10, arm='up', beat=1.15, lean=8, head=(2, 10), tip=1.45, feet=(-4, 8), eye='warn', irons=4, sway=-3)],
    # The bill is in the wicker. This is when she can be hurt.
    stuck=[dict(up=-12, lean=12, head=(8, 20), tip=1.5, arm='out', beat=.3, eye='warn'), dict(up=-8, lean=9, head=(9, 19), tip=1.45, arm='up', beat=.35, eye='shut', sway=2),
           dict(up=-11, lean=12, head=(8, 20), tip=1.5, arm='out', beat=.5, eye='warn', sway=-2), dict(up=-6, lean=7, head=(10, 17), tip=1.4, arm='up', beat=.6, eye='shut', sway=2)],
    free=[dict(up=0, lean=-5, head=(-3, -2), tip=-.2, gape=.35, arm='up', beat=.4, eye='warn')],
    # Scoop. Drawn back low, then along the floor with the mouth open.
    draw=[dict(up=-6, lean=-3, head=(-6, 12), tip=.8, eye='warn'), dict(up=-10, lean=-6, head=(-10, 20), tip=.75, gape=.15, eye='warn'), dict(up=-11, lean=-7, head=(-11, 21), tip=.7, gape=.3, eye='glint')],
    scoop=[dict(up=-14, lean=16, head=(12, 24), tip=.12, gape=.45, feet=(-18, 14), sway=-4), dict(up=-13, lean=15, head=(13, 22), tip=.05, gape=.4, feet=(-14, 18), sway=-5)],
    lift=[dict(up=-3, lean=4, head=(4, 0), tip=-.25, gape=.1)],
    # Weights. She looks down, takes them from the belt, and flings the wing open.
    take=[dict(up=-3, lean=2, head=(-4, 12), tip=1.25, eye='warn'), dict(up=-5, lean=-5, head=(-6, 6), tip=1.0, irons=1, arm='up', beat=.55, eye='glint')],
    throw=[dict(up=2, lean=9, head=(4, 2), tip=.25, gape=.3, irons=1, arm='out', beat=1., sway=4), dict(up=0, lean=6, head=(2, 2), tip=.4, irons=1, arm='out', beat=.6, sway=2)],
    stagger=[dict(up=-2, lean=-8, head=(-6, -4), tip=-.35, gape=.5, eye='shut', sway=-5), dict(up=-5, lean=-4, head=(-3, 4), tip=.6, eye='shut', sway=4)],
    cry=[dict(up=3, lean=-6, head=(-4, -5), tip=-.6, gape=.2, arm='up', beat=.6, eye='warn'), dict(up=4, lean=-7, head=(-5, -7), tip=-.75, gape=.6, arm='up', beat=1.1, eye='glint')],
    # The end: one weight after the other, until nothing holds her down.
    dead=[dict(up=-6, lean=3, head=(-2, 12), tip=1.2, eye='shut', irons=n) for n in (4, 3, 2, 1)] + [dict(up=-2, lean=0, head=(0, 3), tip=.5, irons=0)],
    light=[dict(up=5, tuck=6, arm='up', beat=.7, tip=.0, irons=0, feet=(-10, 2), back=2), dict(up=8, tuck=9, arm='out', beat=.5, tip=-.1, irons=0, feet=(-12, 0), back=1)],
)

if __name__ == '__main__':
    names = [(f'{m}_{i}', k) for m, l in MOVES.items() for i, k in enumerate(l)]
    poses = [weigher(**k) for _, k in names]
    cut = [n for (n, _), a in zip(names, poses) if a[[0, -1], :, 3].any() or a[:, [0, -1], 3].any()]
    if cut: print('touches the rim of its cell:', cut)
    if 'look' in sys.argv: look(poses, f'{ROOT}/Temp/small_foes/Weigher_look.png', cols=8, k=1)
    else:
        C = 8
        sheet = np.zeros((-(-len(poses) // C) * CH, C * CW, 4), 'u1')
        for i, a in enumerate(poses): sheet[i // C * CH:i // C * CH + CH, i % C * CW:i % C * CW + CW] = a
        sheet[sheet[..., 3] == 0] = 0
        Image.fromarray(sheet, 'RGBA').save(f'{ROOT}/Assets/Sprites/Pixel/Foes/Weigher.png')
        json.dump(dict(cw=CW, ch=CH, cols=C, px=PX, py=PY, names=[n for n, _ in names]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/Weigher.json', 'w'))
    print(len(poses), 'pictures')
