# Who is in the story, and the tree. All of them are built from the same three things: solid shapes, feathers, limbs.
from ink import *


def flame(p, x, y, s, z=0, k=1., lean=0.):
    """Tongues of fire that lean on one another: dark orange behind, white at the heart, with the pen still seen in them."""
    r = np.random.default_rng(int(x * 3 + y))
    for j, (c, q, n) in enumerate((((.62, .20, .03), 1.12, 9), ((1.15, .46, .09), .9, 8), ((1.9, 1.0, .28), .66, 6), ((3.2, 2.7, 1.7), .36, 4))):
        for i in r.permutation(n):
            a = (i - (n - 1) / 2) / n * 2; h = (240 - 95 * abs(a) ** 1.3 + r.normal() * 26) * q; w = (24 + r.random() * 12) * q; X = a * 62 * q; b = r.normal() * 16 - a * 16; c2 = r.choice([-1, 1]) * (10 + r.random() * 16) * q
            B = X * .42; pts = [(B - w * .5, 2 + abs(X) * -.12), (X - w * 1.0, -h * .22), (X - w * .4 + c2, -h * .50), (X + b * .6 - w * .1 - c2 * .3, -h * .8), (X + b + c2, -h, 1), (X + b * .5 + w * .5 - c2 * .2, -h * .7), (X + w * .75 + c2, -h * .44), (X + w * 1.0, -h * .18), (B + w * .5, 2 + abs(X) * -.12), (B, 14 - abs(X) * .2, 1)]; pts = [(u + lean * (max(0, -v) / 100) ** 1.35 * 100, v, *e) for u, v, *e in pts]
            top, tip = y - h * s, np.array(c) * k
            got = p.shape([(x + u * s, y + v * s, *e) for u, v, *e in pts], z + j * 6, 10 * s, 3, 0, lambda A, B: -1.5 + .22 * np.sin(B * .03 / s + i) + (A - x) * .0016 / s, lum=tip, edge=2.2 * s)
            if got: ys, xs, m = got; g = np.clip((p.Y[ys, xs] - top) / (h * s), 0, 1)[..., None]; p.em[ys, xs] = np.where(m[..., None], p.em[ys, xs] * (.28 + .85 * g), p.em[ys, xs])


def pilgrim(r, bow=0., cold=False):
    """One of the birds of the tree: a hunched thing in a ragged cloak of its own feathers. 300 tall."""
    n = r.p.rng
    for q in (-18, 26): r.limb([(q, -40), (q + 3, 0), (q + 22, 4)], [7, 5, 2], -30, .5)
    g = r.shape([(-66, -14, 1), (-96, -90), (-78, -196), (-28, -258), (38, -254), (76, -190), (88, -90), (74, -10, 1), (4, -30)], 0, 80, 74, .6)
    r.coat(g, lambda x, y: 1.75 - x / 420, lambda x, y: 34 + (y + 260) * .14, a=.62, rag=.95, wide=.3)
    for i in range(13): r.feather(-74 + i * 12 + n.normal() * 4, -58 + n.normal() * 10, 66 + n.random() * 26, 17, 1.75 - i * .035 + n.normal() * .06, 60, (0, .3), .55, .95)
    h = Rig(r.p, *r.at((26, -244)), r.s, r.f, r.z + 60 * r.s, r.fog, bow)
    h.shape([(30, -30), (66, -26), (112, 2), (134, 42, 1), (92, 20), (34, 12)], 10, 14, 16, .95, ang=lambda x, y: .4 + x / 260)
    g = h.shape([(-46, 16), (-44, -36), (-10, -64), (34, -56), (56, -24), (46, 14), (4, 34)], 4, 40, 42, .6)
    h.coat(g, lambda x, y: np.arctan2(y + 4, x - 74), lambda x, y: 18 + max(0, 40 - x) * .2, a=.66, rag=.8, wide=.34)
    for i in range(5): h.feather(-26 - i * 5, -44 + i * 14, 62 - i * 5, 14, 2.75 + n.normal() * .15 + i * .1, 40, (-.3, -.4), .6, .9)
    h.shape([(20, -26), (32, -32), (42, -25), (36, -14), (24, -15)], 46, 5, -10, .05)
    h.shape([(28, -26), (33, -28), (37, -24), (32, -20)], 50, 3, 2, 0, lum=COLD * .5 if cold else np.array([1.4, .8, .35]), edge=0)


def beakhead(r, crown=False, lit=1., wide_eye=False):
    """The thief, later the King. Head and neck only; the neck comes out of 0,0."""
    n = r.p.rng
    for i, (a, l) in enumerate(((-2.35, 250), (-1.98, 290), (-2.7, 215))): r.feather(-62 + i * 10, -300, l, 40, a, 120 + i * 4, (-.4, -.3), .62, .5, .05)
    g = r.shape([(-120, 30), (-140, -140), (-94, -262), (0, -308), (112, -270), (140, -160), (120, 10), (0, 60)], 60, 110, 100, .62); r.coat(g, lambda x, y: 1.75 - x / 420, lambda x, y: 52, a=.6, rag=.75, wide=.3)
    g = r.shape([(-90, -230), (-104, -320), (-42, -392), (60, -410), (150, -375), (190, -310), (168, -240), (90, -196), (-10, -188)], 130, 90, 90, .6); r.coat(g, lambda x, y: np.arctan2(y + 298, x - 250), lambda x, y: 14 + max(0, 170 - x) * .085, a=.6, rag=.5, wide=.36)
    r.shape([(150, -298, 1), (230, -292), (330, -260), (410, -208, 1), (310, -220), (210, -222), (140, -238)], 166, 30, 34, .8, ang=lambda x, y: .32 + (x - 150) / 900)
    r.shape([(130, -364), (210, -364), (310, -334), (410, -270), (456, -194), (468, -140, 1), (430, -188), (350, -238), (250, -260), (158, -260), (130, -300)], 192, 40, 52, .86, ang=lambda x, y: .1 + np.clip((x - 130) / 330, 0, 1) ** 1.6)
    r.limb([(200, -326), (232, -330), (262, -320)], [2, 9, 2], 236, .04)
    r.limb([(160, -262), (220, -266), (330, -238), (440, -176)], [4, 5, 5, 1], 238, .03)
    r.shape([(66, -340), (104, -366), (152, -354), (166, -316), (134, -286), (84, -294)], 190, 16, -30, .10); e = 1.25 if wide_eye else 1
    r.shape([(118 + a * e, -322 + b * e) for a, b in ((-15, 3), (-6, -4), (6, -6), (15, -3), (8, 6), (-4, 8))], 184, 5, 4, .1, lum=np.array([3.0, 2.8, 2.5]) * lit, edge=2.4); r.glow(118, -322, 26, .5 * lit, BONE)
    r.limb([(58, -352), (110, -372), (176, -344)], [5, 20, 4], 214, .5)
    if crown:
        for i in range(9):
            x = -72 + i * 27; y = -346 - 56 * np.sin((i + .8) / 9.6 * np.pi); h = 120 + 80 * np.sin(i / 8 * np.pi) + n.normal() * 22; lean = (i - 4) * 15
            r.limb([(x, y + 26), (x + lean * .3 + n.normal() * 6, y - h * .4), (x + lean + n.normal() * 8, y - h)], [17, 11, 1.5], 198 - abs(i - 5) * 3, .8, rough=.1)
            for q in (.35, .6): sx = x + lean * q; sy = y - h * q; dd = n.choice([-1, 1]); r.limb([(sx, sy), (sx + dd * 20, sy - 12), (sx + dd * 34, sy - 38)], [8, 5, 1], 196, .8)
        r.limb([(-90, -310), (-10, -364), (80, -384), (170, -354)], [16, 20, 20, 12], 216, .7, rough=.12)


def grasp(r, x, y, tx, ty, z=200, w=1., n=5, spread=.12):
    """His hand: the last feathers of the wing, long and thin like fingers."""
    a = np.arctan2(ty - y, tx - x); l = np.hypot(tx - x, ty - y); m = r.p.rng
    for i in range(16): q = i / 16; r.feather(x + (tx - x) * q * .45, y + (ty - y) * q * .45, 120 * w, 34 * w, a + .35 - q * .3 + m.normal() * .1, z - 14 + i, (-.1, -.5), .55, .7)
    for i in sorted(range(n), key=lambda i: -abs(i - 1.5)): r.feather(x + (tx - x) * .42, y + (ty - y) * .42, l * (.66 - abs(i - 1.6) * .05), 30 * w, a + (i - (n - 1) / 2) * spread, z + 6 * i, (-.1, -.3), .62, .35, (i - 2) * .06)


def firebird(r, burn=1., open_=1., head=0.):
    """Wings are two fans of long feathers. burn 0: only ash is left of it. open_ 0: asleep, wings folded round itself."""
    n = r.p.rng; hot = lambda q: np.array([1.35, .5 + .3 * q, .1 + .2 * q]) * burn
    for i in range(9): r.feather((i - 4) * 9, -60, 300 + 60 * np.cos((i - 4) * .5), 40, 1.57 - (i - 4) * .11 * (.4 + .6 * open_), -20 + i, (0, .2), .8, .4, (i - 4) * -.03)
    for sd in (-1, 1):
        w = Rig(r.p, *r.at((sd * 34, -236)), r.s, r.f * sd, r.z - 6 * r.s, r.fog); N = 17
        for row, (l0, wd, cnt, zz) in enumerate(((400, 50, N, 0), (270, 44, 14, 10), (165, 36, 12, 20), (96, 28, 11, 28))):
            for i in range(cnt):
                u = i / (cnt - 1); arm = u * 190 * open_ + 10; ax, ay = arm, -np.sin(u * 2.2) * 120 * open_ + (1 - open_) * u * 120; a = (1.25 - u * 2.35) * open_ + (1.5 - u * .16) * (1 - open_)
                w.feather(ax * (.5 + .5 * open_), ay, l0 * (.62 + .5 * np.sin(.5 + u * 1.9)) * (.75 + .25 * open_) * (1 + n.normal() * .05), wd, a + n.normal() * .03, zz + i * .4, (.15, -.2), .85, .5 if burn else .95, -.06)
    g = r.shape([(-52, -70), (-66, -170), (-46, -250), (0, -276), (46, -250), (66, -170), (52, -70), (0, -24)], 24, 60, 52, .85); r.coat(g, lambda x, y: 1.57 - x / 260, lambda x, y: 30, a=.8, rag=.5)
    h = Rig(r.p, *r.at((0, -262)), r.s, r.f, r.z + 60 * r.s, r.fog, head)
    for i in range(5): h.feather(-8, -128, 104 - abs(i - 2) * 14, 17, -2.0 - i * .22, 0, (0, 0), .8, .4, -.12)
    g = h.shape([(-34, 30), (-26, -50), (-30, -120), (4, -152), (36, -128), (30, -50), (36, 30)], 0, 36, 32, .85); h.coat(g, lambda x, y: 1.57 - x / 200, lambda x, y: 22, a=.8, rag=.5)
    h.shape([(26, -140), (60, -134), (88, -108, 1), (56, -112), (28, -110)], 26, 12, 14, 1., ang=.4); h.shape([(8, -130), (18, -136), (26, -128), (16, -122)], 34, 4, 3, .02)
    if burn == 0:
        for _ in range(26): x, y = n.normal() * 60, -150 + n.normal() * 90; r.limb([(x, y), (x + n.normal() * 16, y + 14), (x + n.normal() * 26, y + 34)], [1, 4, 1], 96, .02)


def crack(r, pts, w, z, lum):
    q = np.array([r.at(v) for v in pts], float); pp = np.stack([np.interp(np.linspace(0, len(q) - 1, len(q) * 4), np.arange(len(q)), q[:, i]) for i in (0, 1)], 1); ww = np.interp(np.linspace(0, 1, len(pp)), np.linspace(0, 1, len(w)), w) * r.s * (1 + .25 * r.p.rng.normal(size=len(pp))); t = np.gradient(pp, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = np.stack([-t[:, 1], t[:, 0]], 1) * ww[:, None] / 2
    r.p.shape(np.concatenate([pp + nn, (pp - nn)[::-1]]), r.z + z * r.s, 3, 2, 0, lum=np.asarray(lum), smooth=False, edge=.6)


def hero(r, eyes=1., fire=1., bow=0., legs=True, burn=True):
    """You: the smallest, burnt black, in what is left of your feathers. A crack in the chest glows, and fire grows out of
    the back of the head. bow: how far the head hangs. 210 tall."""
    n = r.p.rng
    if legs:
        for q in (-10, 22): r.limb([(q, -64), (q + 5, -34), (q - 1, -4)], [9, 5, 5], -24, .6); [r.limb([(q - 1, -5), (q + d * .6, -5), (q + d, 2)], [5, 4, 1], -22, .7) for d in (24, 13, -15)]
    for i in range(7): r.feather(-20 - i * 2, -104 + i * 9, 128 - i * 7, 21, 2.32 + i * .035 + n.normal() * .05, -34 + i, (-.4, .1), .6, .95, .10)
    r.shape([(-8, -140), (24, -138), (42, -104), (40, -66), (20, -46), (-10, -48), (-24, -90)], 0, 40, 34, .34, ang=1.4)
    g = r.shape([(-34, -146), (4, -152), (22, -132), (10, -104), (4, -70), (2, -34, 1), (-22, -44), (-46, -26, 1), (-52, -56), (-74, -44, 1), (-60, -96)], 34, 44, 40, .5)
    r.coat(g, lambda x, y: 1.92 - (x + 60) / 200, lambda x, y: 27, a=.62, rag=.95, wide=.3)
    for i in range(6): r.feather(-46 + i * 9, -80 + i * 4, 62 + n.random() * 14, 15, 2.02 - i * .10 + n.normal() * .06, 78, (-.2, .3), .6, .95)
    for i in range(4): r.feather(30 + i * 3, -122 + i * 13, 50 - i * 3, 13, 1.35 - i * .06 + n.normal() * .06, 40, (.4, .1), .55, .95)
    h = Rig(r.p, *r.at((-2, -142)), r.s, r.f, r.z + 70 * r.s, r.fog, bow + r.lean)
    for i in range(6): h.feather(-22 - i * 3, -62 + i * 11, 58 - i * 4, 14, -2.62 - i * .20 + n.normal() * .08, -6 + i, (-.4, -.4), .62, .85, -.10)
    h.shape([(38, -44), (62, -42), (88, -24), (98, 0, 1), (76, -10), (42, -14)], 22, 12, 15, .8, ang=lambda x, y: .3 + (x - 38) / 70); h.limb([(44, -22), (66, -20), (92, -4)], [1.5, 2.5, 1], 44, .03)
    g = h.shape([(-40, 6), (-46, -34), (-26, -70), (12, -82), (42, -64), (52, -34), (40, -6), (4, 10)], 0, 44, 42, .5); h.coat(g, lambda x, y: np.arctan2(y + 24, x - 66), lambda x, y: 12 + max(0, 40 - x) * .2, a=.62, rag=.9, wide=.34)
    h.shape([(8, -44), (24, -54), (42, -44), (40, -26), (22, -20), (8, -30)], 40, 8, -14, .03)
    if eyes: h.shape([(26 + a, -37 + b * eyes) for a, b in ((-9, 2), (-4, -5), (4, -7), (10, -2), (5, 5), (-3, 6))], 42, 4, 2, 0, lum=np.array([3.4, 2.4, 1.2]), edge=1.); h.glow(26, -37, 16, .9 * eyes, ORANGE)
    h.limb([(2, -48), (24, -62), (50, -46)], [2, 8, 2], 50, .5)
    if fire:
        L = np.array([3.4, 1.9, .55]) * fire; c = (27, -92)
        veins = (([(-5, -44), (2, -30), (-4, -20), (6, -9), (0, 2), (6, 13), (-4, 25), (1, 40)], [.6, 3, 4.5, 7, 7, 5, 3, .5]), ([(2, -30), (13, -35), (18, -46)], [2.4, 1.6, .4]), ([(-4, -20), (-17, -17), (-26, -26), (-33, -24)], [3, 2, 1.4, .4]),
            ([(6, -9), (17, -13), (25, -4), (32, -7)], [3.5, 2.4, 1.6, .4]), ([(0, 2), (-13, 6), (-17, 17), (-28, 20)], [3.5, 2.6, 1.6, .4]), ([(6, 13), (15, 18), (14, 29)], [3, 1.8, .4]), ([(-4, 25), (-13, 33)], [2, .4]), ([(-17, 17), (-13, 27)], [1.4, .4]), ([(25, -4), (28, 6)], [1.5, .4]))
        for q, w in veins: crack(r, [(c[0] + u, c[1] + v) for u, v in q], w, 38, L)
        r.light(c[0] + 6, c[1], 84, 1.5 * fire, 56, ORANGE, .2); r.glow(*c, 30, .5 * fire, ORANGE)
        if burn: X, Y = h.at((-14, -66))[:2]; flame(r.p, X, Y, .36 * r.s * fire, r.z + 66 * r.s, 1., -.42 * r.f); r.p.light(X, Y - 26 * r.s, r.z + 150 * r.s, 2.0 * fire, 110 * r.s, ORANGE, .4); r.p.glow(X, Y - 26 * r.s, 44 * r.s, .75 * fire, ORANGE)


ORANGE = np.array([1., .52, .16]); PALE = np.array([1., .72, .38])


def bark(x0, seed):
    q = np.random.default_rng(seed); f = q.random(6) * 6
    return lambda X, Y: np.clip(.35 + .65 * np.abs(np.sin((X - x0) * .11 + 1.6 * np.sin(Y * .012 + f[0]) + .9 * np.sin(Y * .031 + X * .02 + f[1]))) ** .7, 0, 1)


def branch(p, x, y, a, l, w, z=0, fog=0, deep=4, alb=.6, droop=0.):
    r = p.rng; q = [(x, y)]; b = a
    for i in range(4): b += r.normal() * .2 + droop; q.append((q[-1][0] + np.cos(b) * l / 4, q[-1][1] + np.sin(b) * l / 4))
    p.limb(q, [w, w * .86, w * .7, w * .56, w * .42], z, alb, fog, rough=.07, edge=min(1.5, w * .12))
    if deep and w > 1.6:
        for i, u in ((2, .62), (3, .55), (4, .72), (4, .6)): branch(p, *q[i], b + r.choice([-1, 1]) * (.35 + r.random() * .55), l * u * (.8 + r.random() * .3), w * (.62 if i == 4 else .42), z - 2, fog, deep - 1, alb, droop)


def tree(p, x, top, base, w, z=0, fog=0, crown=1., alb=.62, seed=2, deep=5, boughs=11, roots=9, reach=1.):
    """The great tree, dead. w: how thick the trunk is in its middle."""
    r = np.random.default_rng(seed); keep = p.rng; p.rng = r; H = base - top; b = bark(x, seed)
    for i in range(boughs):
        sd = -1 if i % 2 else 1; u = .02 + .34 * (i / boughs) ** 1.2; branch(p, x + sd * w * .16, top + H * (u + .05), (-.2 - r.random() * .75) if sd > 0 else (np.pi + .2 + r.random() * .75), H * (.42 - u * .3) * crown * reach * (.8 + r.random() * .4), w * (.34 - u * .25), z - 20 if i % 3 else z + 30, fog, deep, alb)
    p.shape([(x - w * .28, top + H * .04), (x - w * .34, top + H * .2), (x - w * .42, top + H * .5), (x - w * .56, top + H * .78), (x - w * 1.05, base + 4, 1), (x + w * 1.05, base + 4, 1), (x + w * .56, top + H * .78), (x + w * .42, top + H * .5), (x + w * .33, top + H * .2), (x + w * .24, top + H * .02), (x + w * .17, top - H * .05, 1), (x + w * .08, top + H * .03), (x - w * .02, top - H * .03, 1), (x - w * .12, top + H * .02), (x - w * .20, top - H * .07, 1)], z, w * .42, w * .4, alb, lambda X, Y: 1.57 + .35 * np.sin(Y * .02 + X * .04) + np.clip((X - x) / (w * 1.5), -1, 1) * -.5 * np.clip((Y - top - H * .6) / (H * .4), 0, 1), fog=fog, tex=b, rough=w * .05)
    for i in range(roots):
        q = (i / (roots - 1) - .5) * 2; X = x + q * w * .52; p.limb([(X * .6 + x * .4, top + H * (.60 + .12 * abs(q))), (X, top + H * .82), (x + q * w * 1.0, base - H * .02 * (1 - abs(q))), (x + q * w * (1.5 + r.random() * .6), base + H * .03 * r.random())], [w * .06, w * .15, w * .15, w * .03], z + w * .28 * (1 - abs(q) * .5), alb, fog, rough=.06)
    p.rng = keep


def ground(p, y, amp=14, z=60, fog=0, a=.6, seed=3, cell=.012):
    q = np.random.default_rng(seed).random(4) * 6; w = p.W / p.k; xs = np.linspace(-20, w + 20, 60); ys = y + amp * (np.sin(xs * cell + q[0]) + .5 * np.sin(xs * cell * 2.7 + q[1]) + .25 * np.sin(xs * cell * 6.1 + q[2]))
    p.shape([(X, Y) for X, Y in zip(xs, ys)] + [(w + 20, 1000), (-20, 1000)], z, 60, 30, a, lambda X, Y: .1 * np.sin(X * .02), tilt=(0, -.75), fog=fog, smooth=False, rough=10)


def snow(img, n, seed=1, size=(1, 3.2), c=(214, 208, 198), a=150):
    """Ash in the air, over the finished picture."""
    r = np.random.default_rng(seed); im = img.convert('RGBA'); o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o)
    for _ in range(n): x, y, q = r.random() * im.width, r.random() * im.height, r.uniform(*size); d.ellipse([x, y, x + q * 1.3, y + q], fill=(*c, int(a * (.3 + .7 * r.random()))))
    return Image.alpha_composite(im, o).convert('RGB')
