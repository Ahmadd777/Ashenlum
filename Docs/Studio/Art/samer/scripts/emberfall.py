# EMBERFALL: the land the great bird burned out over.   python3 emberfall.py [open0 open1 ... ledges]
import os, sys
from dots import *
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Emberfall')

def open0():                                             # the sky stands still on the screen, so it stays quiet: a lid of smoke, a dead sun under it, long still banks
    s = Dots(640, 440, '46545c 536267 64736f 7b877b 949a84 aaa98c bbb592 cbc29c dcd3b0'.split(), 5); X, Y = 428, 168
    for rx, ry, c in ((210, 190, 6), (118, 108, 7)): s.oval(X, Y, rx, ry, c)
    s.oval(X, Y, 31, 31, 8)
    def lid(y, c, lobes): m = s.yy < y; [m.__ior__(s.O(x, yy, rx, ry)) for x, yy, rx, ry in lobes]; s.put(m, c); return m      # smoke hanging down in heavy bellies
    lid(96, 4, [(30, 96, 120, 62), (190, 84, 110, 44), (560, 92, 140, 50), (330, 80, 70, 28)])
    lid(70, 3, [(20, 74, 104, 54), (150, 66, 80, 34), (596, 72, 110, 44), (480, 62, 70, 22), (300, 60, 60, 20)])
    lid(44, 2, [(0, 50, 96, 48), (110, 42, 64, 28), (620, 48, 84, 36), (520, 36, 60, 24), (400, 32, 70, 20), (250, 36, 60, 18)])
    lid(20, 1, [(0, 26, 70, 36), (80, 18, 60, 20), (600, 22, 70, 24), (330, 10, 120, 16)])
    def shelf(x, y, l, h, c):                            # a thin bank of ash: flat below, its ends step down
        for i in range(h): k = (i / h) ** 1.6; s.put((s.yy == y - i) & (np.minimum(np.abs(s.xx - x - 14 * k), s.w - np.abs(s.xx - x - 14 * k)) < l / 2 * (1 - .75 * k)), c)
    for q in ((470, 186, 210, 7, 6), (380, 160, 120, 4, 6), (130, 214, 260, 9, 4), (600, 236, 240, 9, 5), (210, 250, 200, 6, 4), (60, 190, 120, 5, 4), (30, 262, 170, 7, 4)): shelf(*q)
    for y, c, sd in ((288, 6, 4), (322, 5, 9), (368, 4, 2)): s.put(bank(s, y, sd, 5, 120, 300, 8), c)
    s.clean(12); s.save(f'{OUT}/back_open_0.png')

# colours of the far sheet: 0 deep 1 body 2 light | 3 4 5 the same in the mist | 6 7 the plain | 8 ember
FAR = '586769 6a7775 7f8a7d 7d897c 8b9482 9a9f87 959b85 a3a68b d98a45'.split()
def corpse(s, ox, oy):                                   # THE GREAT BIRD. It came down on its knees, and the land grew up around it
    P = lambda *q: [(x + ox, y + oy) for x, y in q]
    # the far wing was torn out. The stump is left, and it lies where nobody goes: see lone()
    for i, (a, b, w) in enumerate((((372, 92), (384, 168), 14), ((386, 76), (408, 184), 16), ((398, 66), (430, 160), 14))): blade(s, *P(a, b), w, -7, 1 if i % 2 else 0, 2 if i % 2 else 1, None, (.3, .12, .4)[i])
    m = s.stroke(sp(P((346, 132), (370, 92), (404, 56))), (20, 11), 1); s.rim(m, 1, 2, 2); s.poly(P((396, 62), (404, 38), (408, 50), (418, 34), (414, 60), (404, 68)), 1); s.line(P((396, 60), (404, 40)), 2); s.stroke(sp(P((380, 84), (400, 84), (428, 104))), (6, 4, 1), 1)
    # tail, lying broken over the hill
    for a, b, w, k in (((470, 232), (640, 268), 15, 0), ((466, 244), (622, 300), 17, .2), ((458, 222), (604, 232), 13, .3), ((460, 252), (580, 316), 17, 0)): blade(s, *P(a, b), w, 8, 1, 2, None, k)
    body = s.poly(sp(P((262, 148), (300, 116), (350, 106), (398, 124), (440, 168), (478, 226), (506, 300), (500, 340), (230, 340), (236, 250), (240, 180)), 10, True), 1)
    s.put(body & s.M(sp(P((300, 150), (360, 138), (420, 176), (464, 250), (480, 345), (225, 345), (240, 200)), 10, True)), 0)
    # the flank is open: the sky stands in it, and the ribs across it
    hole = s.M(sp(P((404, 196), (446, 200), (474, 250), (488, 300), (470, 322), (430, 318), (410, 270)), 10, True)) & body; s.a[hole] = -1
    for i, (a, m_, b) in enumerate((((398, 200), (446, 214), (462, 316)), ((396, 214), (430, 226), (442, 320)), ((396, 232), (416, 246), (424, 322)), ((430, 190), (474, 232), (480, 312)))): r_ = s.stroke(sp(P(a, m_, b), 12), (8, 7, 4), 1); s.rim(r_, 1, 2, 2)
    # the near wing has come down like a tent: three rows of feathers, the long ones stuck in the ground
    W0, W1 = A((246, 222)), A((408, 176)); N = 12
    for i in range(N):
        t = i / (N - 1); a = W0 + (W1 - W0) * t + A((0, -16 * np.sin(np.pi * t))); tip = (206 + 212 * t + 16 * np.sin(i * 2.3), 344 - 10 * (i % 3) - 18 * t); blade(s, *P(a, tip), 24, -10 + 14 * t, 1, 2, 0, (0, 0, .12, 0, .22, 0, 0, .34, .1, 0, .28, .1)[i])
    for i in range(9): t = i / 8; a = W0 + (W1 - W0) * t + A((4, -24 * np.sin(np.pi * t) - 4)); blade(s, *P(a, a + A((-18 + 34 * t, 62 - 8 * (i % 2)))), 22, -5 + 8 * t, 0, 1, None, (0, .1, 0)[i % 3])
    for i in range(7): t = i / 6; a = W0 + (W1 - W0) * t + A((10, -32 * np.sin(np.pi * t) - 4)); blade(s, *P(a, a + A((-16 + 30 * t, 38 + 5 * (i % 2)))), 22, -3 + 6 * t, 1, 2, None, 0)
    m = s.stroke(sp(P((330, 126), (296, 146), (262, 182), (244, 222), (226, 236)), 12), (40, 30, 20, 15, 5), 1); s.rim(m, 2, 3, 2); s.rim(m, -3, -3, 0)
    # the neck: a hanging arch, the bones come through on its crest
    neck = sp(P((330, 142), (296, 100), (252, 80), (212, 92), (188, 128), (180, 166)), 12); n = s.stroke(neck, (60, 46, 34, 26, 21, 18), 1); s.stroke([(x + 6, y + 8) for x, y in neck], (40, 30, 20, 12, 8, 6), 0, n)
    q = along(neck, 13.)[1:]
    for i, (a, b) in enumerate(zip(q, q[1:])): g = (b - a) / max(1, np.hypot(*(b - a))); o = A([g[1], -g[0]]); o = o if o @ (a - A(P((250, 190))[0])) > 0 else -o; w = np.interp(i, [0, len(q)], [27, 8]); u = a + o * w; l = (9, 6, 10, 4, 8)[i % 5]; s.poly([u - g * 5 - o * 7, u + g * 5 - o * 7, u + g * 2 + o * (l - 3), u - g * 4 + o * l], 2); s.poly([u + g * 3 - o * 7, u + g * 5 - o * 7, u + g * 2 + o * (l - 3)], 1)
    for i, (x, y, dx, l, w) in enumerate(((322, 176, -14, 44, 15), (306, 164, -16, 46, 15), (290, 146, -14, 42, 14), (276, 128, -10, 34, 12), (262, 112, -6, 26, 10), (306, 170, -10, 30, 13))): blade(s, *P((x + 6, y - 20), (x + dx, y + l)), w, -4, i % 2, 2 if i % 2 else 1)       # the ruff
    # the skull looks at the ground
    h = s.poly(sp(P((166, 158), (184, 150), (202, 158), (207, 178), (200, 194), (190, 206), (182, 232), (170, 262), (158, 284), (157, 262), (158, 236), (156, 208), (154, 180)), 8, True), 2); s.put(h & s.M(sp(P((196, 156), (212, 176), (200, 200), (192, 214), (182, 240), (162, 282), (170, 250), (176, 222), (184, 196)), 8, True)), 1)
    s.poly(sp(P((192, 206), (196, 214), (190, 236), (178, 262), (172, 270), (180, 240)), 8, True), 0); s.oval(ox + 177, oy + 184, 9, 11, 0); s.poly(sp(P((164, 214), (169, 212), (167, 226), (164, 232)), 6, True), 0)
    return P
def lone(s, ox, oy):                                     # THE WING, alone, standing in the plain like the mast of a ship
    P = lambda *q: [(x * 1.12 + ox, 330 + (y - 330) * 1.04 + oy) for x, y in q]
    for i, (a, b, w, k) in enumerate((((26, 96), (18, 250), 17, .2), ((40, 70), (42, 290), 20, 0), ((56, 56), (66, 236), 18, .12), ((74, 50), (92, 300), 21, 0), ((92, 54), (118, 226), 18, .3), ((108, 64), (144, 290), 21, .05), ((124, 78), (166, 232), 17, .15), ((140, 94), (194, 276), 18, 0), ((154, 112), (212, 222), 14, .35))): blade(s, *P(a, b), w, -8, 1 if i % 2 else 0, 2 if i % 2 else 1, None, k)
    for p, w in (([(-26, 340), (-22, 270), (-4, 190), (8, 130)], (30, 19, 15, 17)), ([(8, 132), (26, 84), (66, 48)], (17, 12, 11)), ([(64, 48), (110, 58), (158, 112)], (11, 9, 6)), ([(158, 112), (196, 132), (232, 186)], (6, 4, 1)), ([(156, 110), (206, 116), (250, 150)], (5, 3, 1)), ([(66, 50), (80, 26), (84, 4)], (6, 4, 1)), ([(4, 150), (28, 130), (64, 52)], (5, 4, 3))): m = s.stroke(sp(P(*p), 12), w, 1); s.rim(m, 2, 2, 2); s.rim(m, -2, -1, 0)
    for x, y, r_ in ((8, 132, 11), (66, 49, 9), (158, 111, 6)): x, y = P((x, y))[0]; s.oval(x, y, r_, r_ * .85, 1); s.oval(x - 2, y - 2, r_ * .6, r_ * .5, 2)
def nest(s, x, y, w, h, c, l, d, win=None, roof=True):    # a woven house: belly, rim, pointed roof. x, y: the middle of its floor
    m = s.poly(sp([(x - w * .34, y), (x - w / 2, y - h * .30), (x - w * .40, y - h * .58), (x + w * .40, y - h * .58), (x + w / 2, y - h * .30), (x + w * .34, y)], 6, True), c); s.rim(m, 1 if w < 14 else 2, 0, l); s.rim(m, -2 if w > 12 else -1, 0, d)
    if roof: r = s.poly([(x - w * .62, y - h * .52), (x - w * .22, y - h * .78), (x + w * .03, y - h), (x + w * .24, y - h * .76), (x + w * .62, y - h * .52)], d); s.rim(r, 1, 1, l)
    if win is not None: k = max(2, round(w * .16)); s.put(s.mask(lambda d_, X: d_.rectangle([*X([(round(x - k / 2), round(y - h * .40))])[0], *X([(round(x + k / 2), round(y - h * .40 + k * 1.3))])[0]], fill=1)), win)
def mourner(s, x, y, h, c, l, d, f=1, hood=0, lean=0, gone=False):            # a hooded bird of stone with its head on its breast; f: where it looks
    P = lambda *q: [(x + f * (a + lean * b * b) * h, y - b * h) for a, b in q]
    if gone: m = s.poly(P((-.30, 0), (-.27, .18), (-.22, .45), (-.17, .62), (-.08, .70), (-.03, .64), (.03, .73), (.08, .66), (.15, .60), (.19, .42), (.24, .18), (.27, 0)), c); [s.stroke(P(a, b), (1, max(1.6, h * .05)), d, m) for a, b in (((-.12, .60), (-.19, .04)), ((-.03, .58), (-.05, .02)), ((.08, .56), (.10, .05)))]; s.poly(P((-.02, .66), (.03, .73), (.08, .66), (.06, .61)), l); s.rim(m, -f, 0, l); return m
    m = s.poly(P((-.30, 0), (-.27, .18), (-.22, .45), (-.17, .68), (-.10, .84), (.0, .97 + hood), (.09, .94), (.16, .84), (.19, .74), (.16, .62), (.19, .42), (.24, .18), (.27, 0)), c)
    s.poly(P((.10, .86), (.20, .80), (.25, .70), (.27, .58), (.20, .66), (.13, .70)), l)         # the beak comes out of the hood
    s.poly(P((.02, .84), (.12, .82), (.16, .72), (.10, .66), (.03, .72)), d)
    for a, b in (((-.12, .74), (-.19, .04)), ((-.03, .66), (-.05, .02)), ((.08, .60), (.10, .05))): s.stroke(P(a, b), (1, max(1.6, h * .05)), d, m)
    s.rim(m, 1, 0, l) if f < 0 else s.rim(m, -1, 0, l); return m
def hive(s, x, y0, y1, w, seed, c=1, l=2, d=0, glow=8):   # a heap of woven rooms, one on the other; some burned out so that only posts are left
    r = np.random.default_rng(seed * 13 + 1); y = y1; w0 = w * .62; x0 = x; top = None
    while y > y0 + 6:
        f = (y1 - y) / (y1 - y0); h = int(min(r.integers(11, 20) + w * .12, y - y0)); k = w * (.72 + .42 * np.sin(np.pi * min(1, .25 + f))) * r.uniform(.78, 1.08) * (1 - .45 * f ** 3); x = x0 + r.integers(-3, 4); wt = k * r.uniform(.74, .95); e1, e2 = r.uniform(.25, .7, 2); P = [(x + wt * .46, y - h)] + sp([(x - wt * .46, y - h), (x - k / 2 - 1, y - h * e1), (x - w0 * .42, y)], 6) + sp([(x + w0 * .42, y), (x + k / 2 + 1, y - h * e2), (x + wt * .46, y - h)], 6); burnt = r.random() < .28 and f > .15 and k > 15
        if burnt:
            s.a[s.M([(x - k * .42, y - h), (x - k * .42, y), (x + k * .42, y), (x + k * .42, y - h)])] = -1
            for u in np.linspace(-.42, .42, max(3, int(k / 8))): e = 0 if r.random() > .3 else r.uniform(.3, .6) * h; s.line([(x + u * k, y), (x + u * k * .95, y - h + e)], d, 2 if k > 24 else 1)
        else:
            m = s.poly(P, c); s.put(m & (s.xx > x + k * .18) & (s.xx < x + k), d); s.rim(m, 1, 0, l)
            for v in ((h * .62,) if h < 18 else (h * .70, h * .36)):
                for u in range(int(x - k * .36), int(x + k * .36), 6):
                    if r.random() < .62: u += int(r.integers(-1, 2)); q = r.random(); s.put((s.xx >= u) & (s.xx < u + 2) & (s.yy >= int(y - v)) & (s.yy < int(y - v) + (4 if q < .5 else 3)), glow if q > .92 else -1 if q > .6 and u < x + k * .1 else d if u < x + k * .12 else c)
        e1, e2 = r.uniform(.36, .66, 2); s.line([(x - k * e1, y), (x + k * e2, y)], d, 2); s.line([(x - k * e1, y - 1), (x + k * .1, y - 1)], l)
        if r.random() < .4: q = r.choice((-1, 1)); s.line([(x + q * k * .5, y), (x + q * (k * .5 + 5), y), (x + q * (k * .5 + 5), y - 4)], d)
        w0 = wt; y -= h
    for u, h in ((-.3, .5), (-.08, 1.), (.14, .62), (.34, .3)): s.poly([(x + (u - .12) * w0 * 1.1, y + 1), (x + (u + .02) * w0, y - h * w * .62), (x + (u + .14) * w0 * 1.1, y + 1)], d if u > 0 else c)
def rookery(s, ox, oy, k=1.):                            # the burnt city: three dead trees grown full of houses, one of them snapped
    P = lambda *q: [(x + ox, y + oy) for x, y in q]
    def trunk(p, w): m = s.stroke(sp(P(*p), 12), w, 1); s.stroke([(x + w[0] * .16, y) for x, y in sp(P(*p), 12)], [q * .5 for q in w], 0, m); s.rim(m, 2, 0, 2); return m
    for p, w in (([(40, 330), (52, 240), (34, 160), (46, 96), (30, 52)], (40, 26, 22, 17, 9)), ([(44, 130), (76, 96), (92, 60), (88, 28)], (14, 10, 7, 3)), ([(38, 150), (4, 118), (-14, 84), (-34, 70)], (12, 9, 6, 2)), ([(-12, 88), (-10, 60), (-22, 38)], (5, 4, 1)), ([(33, 60), (46, 34), (42, 12)], (7, 4, 1)), ([(32, 56), (14, 30), (16, 10)], (6, 4, 1)),
                 ([(150, 330), (142, 250), (160, 170), (150, 108), (164, 70)], (52, 34, 30, 26, 20)), ([(154, 160), (196, 132), (214, 96), (240, 84)], (16, 12, 8, 2)), ([(212, 100), (210, 72), (222, 50)], (7, 5, 1)), ([(150, 190), (112, 164), (98, 140)], (13, 9, 3)),
                 ([(246, 330), (240, 270), (254, 210), (246, 168)], (30, 20, 17, 13)), ([(250, 220), (278, 196), (284, 166)], (10, 7, 2))): trunk(p, w)
    for p, w in (([(70, 332), (80, 300), (78, 220)], (12, 8, 6)), ([(112, 332), (104, 306), (108, 230)], (10, 7, 5)), ([(206, 332), (196, 300), (199, 220)], (11, 8, 5)), ([(14, 250), (30, 270), (40, 292)], (5, 7, 9))): trunk(p, w)
    s.poly(P((154, 74), (156, 46), (161, 60), (166, 30), (170, 56), (176, 44), (175, 80)), 1); s.poly(P((168, 74), (167, 34), (171, 58), (176, 46), (175, 80)), 0)
    for a, b, g in (((52, 176), (150, 168), 15), ((54, 120), (152, 124), 10), ((156, 200), (246, 214), 12), ((160, 148), (212, 120), 9), ((46, 236), (146, 242), 9)):          # bridges between the trees, one is gone
        q = [(a[0] + (b[0] - a[0]) * t + ox, a[1] + (b[1] - a[1]) * t + g * 4 * t * (1 - t) + oy) for t in np.linspace(0, 1, 24)]; s.line(q, 0, 2); s.line([(x, y - 6) for x, y in q], 1); [s.line([(x, y - 6), (x, y)], 1) for x, y in q[2::4]]
    for q in ((36, 92, 250, 46, 3), (150, 84, 262, 58, 5), (246, 176, 282, 38, 8), (78, 196, 292, 24, 11), (108, 214, 300, 22, 2), (6, 176, 244, 20, 6), (198, 190, 270, 22, 9), (214, 96, 148, 20, 4), (-20, 66, 112, 16, 7), (88, 44, 100, 15, 12)): hive(s, q[0] + ox, q[1], q[2], q[3], q[4])
    for x, y, l in ((64, 110, 34), (-32, 74, 30), (236, 86, 40), (118, 236, 50), (182, 262, 26)): s.line(P((x, y), (x, y + l)), 0); cage(s, x + ox, y + l + oy, 8, 11, 0)
def open1():
    s = Dots(1920, 440, FAR); hills = lambda y, c, w, sd: s.put(s.yy > y + sum(h * np.sin(2 * np.pi * k * s.xx / s.w + p) for h, k, p in w), c)
    for x, h in ((-60, 60), (840, 40), (1500, 70)): s.put(s.O(x, 330, 190, h), 5)
    corpse(s, -56, 0); rookery(s, 524, 0); lone(s, 900, 0)
    for i, (x, h) in enumerate(((1300, 116), (1376, 138), (1462, 158), (1560, 144), (1650, 122), (1732, 100))): mourner(s, x, 334 - 4 * (i % 2), h, 1, 2, 0, -1, .03 * (i % 2), (.02, .10, .0, .07, 0, .12)[i], i == 4)
    s.swap(s.yy > 400, {}); s.swap(bank(s, 306, 3, 9, 90, 240, 10), {0: 3, 1: 4, 2: 5}); s.swap(bank(s, 322, 8, 7, 120, 260, 8), {3: 4, 4: 5})
    for x, h in ((112, 20), (128, 13), (236, 16), (760, 22), (788, 15), (838, 18), (1160, 24), (1192, 17)): s.line([(x, 330), (x + 1, 330 - h)], 0, 2); s.line([(x, 328 - h * .5), (x - h * .3, 328 - h * .9)], 0); s.line([(x + 1, 328 - h * .6), (x + h * .35, 328 - h)], 0)
    hills(324, 6, ((4, 2, 1.), (3, 5, 2.)), 0); hills(352, 7, ((4, 3, 2.), (2, 7, .5)), 0); s.clean(4); s.save(f'{OUT}/back_open_1.png')
# the middle sheet: 0 deep 1 body 2 light | 3 4 5 in the first mist | 6 7 in the second | 8 plain
MID = '38454d 47555c 5c6a6c 55646a 62716f 758377 78867a 8b9582 97a088 2a353e'.split()
def bark(s, m, p, w, seed, c=0, n=3):                    # long furrows that follow the bend of the trunk
    r = np.random.default_rng(seed); q = along(p, 2.)
    for i in range(n): a, b = sorted(r.uniform(.05, .95, 2)); b = min(.98, a + max(.22, b - a)); u = r.uniform(-.30, .34); k = q[int(a * len(q)):int(b * len(q))]; W = np.interp(np.linspace(a, b, len(k)), np.linspace(0, 1, len(w)), w); s.stroke([(x + u * g, y) for (x, y), g in zip(k, W)], (1, 2.6, 1), c, m)
def trunk(s, p, w, seed, roots=(), furrows=3, lit=2):
    q = sp(p, 12); m = s.S(q, w)
    for dx, l, h in roots: x, y = p[0]; m |= s.S(sp([(x + np.sign(dx) * w[0] * .12, y - h), (x + dx * .45, y - h * .42), (x + dx * .8, y - 2), (x + dx, y + 8)], 10), (w[0] * .5, w[0] * .34, l, 2))
    s.put(m, 1); s.put(m & s.S([(x + np.interp(i, [0, len(q)], [w[0], w[-1]]) * .34, y) for i, (x, y) in enumerate(q)], [k * .55 for k in w]), 0); bark(s, m, q, w, seed, 0, furrows); s.rim(m, 2, 0, lit); return m
def snapped(s, x, y, w, h, lean=0, seed=0):              # where the crown broke off: long splinters
    r = np.random.default_rng(seed)
    for u in np.linspace(-.42, .42, max(3, int(w / 6))): k = h * (1 - abs(u - lean * .3) * 1.5) * r.uniform(.55, 1.05); s.poly([(x + u * w - w * .13, y + 4), (x + u * w + lean * k, y - k), (x + u * w + w * .15, y + 4)], 0 if u > .05 else 1)
def bough(s, x, y, an, L, w, seed, deep=3, up=-.03, c=1): r = np.random.default_rng(seed); l = limb(s, ((x, y), an, L), w, r, c, deep, .9, None, up); m = grow(s, l, c); s.rim(m, 0, 1, 2, grow.__class__ and m & s.S(l[0][0], l[0][1] + 2)) if False else None; s.rim(m & s.S(l[0][0], w + 2), 0, 2, 2); return [q[0][-1] for q in l]
def open2():
    s = Dots(1280, 440, MID)
    # a tree that leans over the way in, its crown torn off, cages on its long arm
    bough(s, 36, 112, -.35, 124, 14, 4, 2); bough(s, 18, 160, -2.7, 90, 12, 9, 2); bough(s, 20, 214, -.1, 60, 8, 12, 1); snapped(s, 62, 48, 22, 44, .5, 3)
    trunk(s, [(26, 352), (32, 270), (18, 190), (32, 110), (58, 52)], (46, 36, 32, 28, 22), 1, ((-52, 9, 46), (-26, 7, 30), (44, 9, 52), (22, 6, 20)), 5)
    # two that grew round each other
    Q = lambda q: [(x - 44, y) for x, y in q]
    bough(s, 592, 150, -2.5, 116, 12, 21, 3); bough(s, 608, 96, -.5, 120, 12, 24, 2)
    trunk(s, Q([(636, 352), (622, 280), (650, 210), (628, 130), (650, 60), (640, -10)]), (38, 27, 25, 22, 19, 17), 5, ((-46, 8, 44), (36, 8, 40)), 4); trunk(s, Q([(664, 352), (668, 290), (634, 220), (656, 140), (632, 76), (600, 24), (584, -10)]), (26, 20, 17, 16, 14, 11, 9), 6, ((40, 6, 30),), 2)
    for x, y, l, w, h, b in ((96, 84, 50, 15, 22, None), (124, 78, 26, 11, 16, 0)): chain(s, x, y, y + l, 0); cage(s, x, y + l, w, h, 0, b)
    s.swap(bank(s, 276, 5, 8, 80, 240, 12), {0: 3, 1: 4, 2: 5}); s.swap(bank(s, 312, 7, 8, 90, 260, 12), {3: 6, 4: 7, 5: 7})
    # mourners of stone at the roadside, nearer than the trees
    for i, (x, h) in enumerate(((752, 122), (818, 150), (894, 168), (970, 138))):      # they walk, one behind the other, away from the city; the second carries a lamp, the last has lost his head
        mourner(s, x, 350, h, 0, 2, 9, -1, 0, (.10, .15, .08, .05)[i], i == 3)
        for k_ in (-.16, .10): s.poly([(x + k_ * h - 6, 340), (x + k_ * h + 7, 340), (x + k_ * h + 9, 358), (x + k_ * h - 11, 358)], 9)
        if i in (0, 2): u = x - h * .34; s.stroke([(u + 8, 352), (u, 352 - h * .55), (u - 3, 352 - h * 1.02)], 3, 9); s.stroke(sp([(u - 3, 352 - h * 1.02), (u - 12, 352 - h * 1.10), (u - 20, 352 - h)], 6), 2, 9); chain(s, u - 20, 352 - h, 352 - h + 10, 9); cage(s, u - 20, 352 - h + 10, 13, 20, 9)
    s.swap(bank(s, 322, 7, 8, 90, 260, 8), {0: 3, 1: 4, 2: 5, 9: 1})
    s.put(bank(s, 352, 11, 9, 90, 260, 8), 8); s.clean(5); s.save(f'{OUT}/back_open_2.png')

# UNDER THE EARTH. It is the same bird: its feet went through the ground
def under0():
    s = Dots(640, 440, '182029 202b34 2c3a44 3d4e56 526367 697a76 7f8d83'.split(), 0)
    def mouth(x, y, w, h, c, seed, k):                   # an opening in the dark: its rim is made of roots that hang and stand
        r = np.random.default_rng(seed); n = 22; P = []
        for i in range(n): a = 2 * np.pi * i / n; q = 1 + k * r.uniform(-1, 1) * (1.4 if np.sin(a) < 0 else .5); P.append((x + w * np.cos(a) * q, y + h * np.sin(a) * q))
        m = s.M(sp(P, 8, True)); s.put(m, c); return m
    for q in ((320, 300, 420, 280, 1, 3, .07), (330, 310, 350, 240, 2, 5, .08), (340, 312, 290, 200, 3, 8, .09), (352, 314, 230, 160, 4, 12, .09), (372, 318, 168, 118, 5, 15, .09), (396, 322, 92, 66, 6, 17, .08)): mouth(*q)
    for x, y, l, w, c in ((214, 60, 150, 16, 1), (262, 80, 92, 11, 2), (470, 84, 130, 15, 1), (530, 70, 170, 18, 1), (140, 90, 130, 17, 0), (428, 150, 66, 9, 3), (330, 130, 50, 8, 3), (594, 60, 200, 20, 0), (60, 60, 190, 24, 0)): s.stroke(sp([(x, y), (x + 5, y + l * .4), (x - 4, y + l * .75), (x + 2, y + l)]), (w, w * .6, w * .3, 1), c)      # roots hanging into the light
    s.put(s.yy > 380, 3); s.clean(10); s.save(f'{OUT}/back_under_0.png')
UN = '18212a 222e37 5f716f 1f2a33 2b3942 667875 5d6e6b 111820'.split()
def under1():
    s = Dots(1280, 440, UN)
    def toe(j, w, claw=None):                            # bones with knuckles, plates on the upper side, then a black claw that has gone into the stone
        m = np.zeros((s.h, s.w), bool); j = [A(q, float) for q in j]
        for p, q, a, b in zip(j, j[1:], w, w[1:]): m |= s.S([p, (p + q) / 2, q], (a * .92, min(a, b) * .70, b * .92))
        for p, a in zip(j, w): m |= s.O(p[0], p[1], a * .56, a * .52)
        if claw is not None:
            k = w[-1]; c = s.S(sp(claw, 14), (k * .95, k * .86, k * .62, k * .36, 1)); s.put(c, 7); s.put(s.move(c, -2, 3) & c & ~s.move(c, 3, 3), 0); s.rim(c, 2, 2, 2)
        s.put(m, 1); low = np.zeros_like(m)
        for p, q, a, b in zip(j, j[1:], w, w[1:]): low |= s.S([p + (a * .22, a * .30), q + (b * .22, b * .30)], (a * .62, b * .62))
        s.put(low & m, 0)
        for p, q, a, b in zip(j, j[1:], w, w[1:]):       # the plates
            v = (q - p); n = max(2, int(np.hypot(*v) / 9)); g = v / np.hypot(*v); o = A((-g[1], g[0])); o = o if o[1] < 0 or (abs(o[1]) < .3 and o[0] < 0) else -o
            for i in range(1, n): u = p + v * i / n; s.line([u + o * a * .1, u + o * a * .34 + g * 2, u + o * a * .6], 0, 1, m)
        s.rim(m, 1, 2, 2); s.rim(m, -2, -1, 7); return m
    def foot(x, k=1.):
        P = lambda *q: [(x + a * k, 348 + (b - 348) * k) for a, b in q]; K = lambda *q: A(q) * k
        toe(P((22, 212), (70, 196), (108, 226)), K(40, 32, 26), P((112, 232), (138, 244), (150, 276), (146, 312), (126, 352)))
        toe(P((-18, 210), (-66, 184), (-112, 216)), K(40, 33, 27), P((-116, 222), (-146, 234), (-162, 268), (-158, 308), (-136, 352)))
        toe(P((-30, -30), (-4, 96), (4, 214)), K(40, 36, 48))
        toe(P((2, 214), (-22, 236), (-26, 268)), K(44, 34, 28), P((-26, 274), (-34, 296), (-32, 320), (-20, 338), (0, 356)))
    foot(330); foot(668, .74)
    # the dead in the wall: niches one over the other, in most of them somebody wrapped
    wall = s.M(sp([(760, 440), (772, 330), (764, 250), (780, 180), (776, 90), (800, -10), (1090, -10), (1104, 80), (1096, 180), (1116, 260), (1102, 350), (1120, 440)], 8, True)); s.put(wall, 0); s.rim(wall, 3, 0, 1)
    r = np.random.default_rng(4)
    for j, y in enumerate((92, 138, 184, 230, 276, 322)):
        for i in range(9):
            x = 800 + i * 34 + (j % 2) * 15
            if x > 1076 or r.random() < .16: continue
            n = s.M(sp([(x - 11, y + 32), (x - 11, y + 10), (x - 7, y + 2), (x, y - 1), (x + 7, y + 2), (x + 11, y + 10), (x + 11, y + 32)], 4)); s.put(n, 7); s.rim(n, -1, 0, 1); s.line([(x - 13, y + 33), (x + 13, y + 33)], 2, 2); s.line([(x - 13, y + 35), (x + 13, y + 35)], 7)
            k = r.integers(0, 5)
            if k < 3: b = s.poly(sp([(x - 7, y + 33), (x - 6, y + 18), (x - 3, y + 9), (x + 2, y + 8), (x + 5, y + 16), (x + 7, y + 33)], 5, True), 1, n); s.poly([(x - 3, y + 11), (x - 8, y + 17), (x - 2, y + 15)], 2, n); s.line([(x - 6, y + 21), (x + 5, y + 18)], 0, 1, b); s.line([(x - 6, y + 27), (x + 6, y + 24)], 0, 1, b)
            elif k == 3: s.oval(x, y + 27, 7, 6, 1, n); s.put((np.abs(s.xx - x) < 3) & (s.yy > y + 17) & (s.yy < y + 22), 1)
    for x, l in ((1180, 150), (60, 120), (1236, 210), (1150, 90)): s.stroke(sp([(x, -10), (x + 8, l * .5), (x - 5, l * .9), (x + 6, l * 1.3)]), (22, 15, 9, 1), 1)
    s.swap(bank(s, 272, 6, 8, 80, 240, 12), {0: 3, 1: 4, 2: 5, 7: 0}); s.swap(bank(s, 312, 3, 8, 90, 260, 12), {3: 4, 4: 6, 5: 6}); s.put(bank(s, 350, 9, 8, 90, 260, 8), 6); s.clean(5); s.save(f'{OUT}/back_under_1.png')
UP = '131a22 1c2630 293640 3a4953 495a63 5b6c73 4a5a60'.split()
def under2():
    s = Dots(1500, 440, UP)
    def pillar(x, w, seed, lean=0):                      # three roots that hold each other, a hole between them
        r = np.random.default_rng(seed); k = w / 40
        for a, b, c, d, g in ((-30, -10, -22, -54, 20), (28, 14, 30, 58, 22), (0, 6, -8, 6, 30)): trunk(s, [(x + d * k, 356), (x + c * k + lean, 280), (x + b * k + lean, 200), (x - b * .6 * k, 120), (x + a * k, 50), (x + a * 2.2 * k, -10)], A((g * 1.3, g * .9, g * .8, g * .85, g, g * 1.4)) * k, int(r.integers(99)), ((np.sign(d) * 40 * k, 7 * k, 30 * k),) if d * d > 99 else (), 2)
        for i in range(3): y = 130 + i * 44; bough(s, x + r.choice((-10, 10)) * k, y, r.choice((.5, 2.6)), 60 * k, 7 * k, seed + i, 1, .02)
    pillar(108, 46, 3); s.swap(s.a >= 0, {0: 3, 1: 4, 2: 5}); pillar(470, 34, 7, 8); pillar(890, 54, 12, -6); pillar(1290, 42, 21, 6)
    # a great arm of root from pillar to pillar, and what hangs on it
    for p, w in (([(110, 150), (200, 196), (300, 176), (390, 190), (470, 160)], (20, 13, 10, 12, 18)), ([(890, 130), (1000, 182), (1120, 170), (1290, 140)], (24, 15, 11, 18))): m = s.stroke(sp(p, 12), w, 1); s.rim(m, 0, 2, 2); s.rim(m, 0, -3, 0)
    for x, y, l, w, h, b in ((220, 196, 34, 20, 30, 0), (262, 186, 14, 13, 19, None), (352, 186, 44, 15, 22, 0), (1030, 184, 40, 20, 30, 0), (1084, 176, 16, 13, 19, 0), (1164, 170, 54, 16, 24, None)): chain(s, x, y, y + l, 0); cage(s, x, y + l, w, h, 0, b)
    for x, h in ((640, 92), (706, 74), (1400, 84)): mourner(s, x, 348, h, 1, 2, 0, 1 if x < 700 else -1, 0, .04)
    s.swap(bank(s, 290, 6, 8, 80, 240, 12), {0: 3, 1: 4, 2: 5}); s.put(bank(s, 352, 9, 8, 90, 260, 8), 6); s.clean(5); s.save(f'{OUT}/back_under_2.png')
# WHAT HE STANDS ON: nine widths, three builds. The places in the sheet are the old ones to the dot
LED = '0b0c12 13151d 1d222b 2a3139 3b444b 545d5e 767c74 a19f88 cfc8a8 4a3a34 6e5444'.split()
def stone(s, L, R, T, B, seed):                          # a piece of a broken bridge: one course of slabs, the arch under it, and the two feet torn off
    r = np.random.default_rng(seed); w = R - L; c = (L + R) / 2; foot = min(20, w * .26); rx, ry = w / 2 - foot, min(B - T - 12, w * .36); y0 = T + 10 + ry
    m = (s.xx >= L) & (s.xx < R) & (s.yy >= T) & (s.yy < T + 11); m |= (s.xx >= L + 4) & (s.xx < R - 4) & (s.yy >= T) & (s.yy < B) & ~(((s.xx + .5 - c) / rx) ** 2 + ((s.yy - y0) / ry) ** 2 < 1) & ~((np.abs(s.xx + .5 - c) < rx) & (s.yy >= y0))
    for q, x0 in ((-1, L + 4), (1, R - 4)):              # the feet end in splinters, one shorter than the other
        cut = B - 2 - (7 if q == r.choice((-1, 1)) else 0); e = np.array([cut - abs(((x - x0) * 1.0) % 11 - 5) * 1.1 - (x % 5 == 0) * 2 for x in range(s.w)]); m &= ~((np.sign(s.xx - c) == q) & (s.yy > e[None]))
    s.put(m, 2); ring = m & (((s.xx + .5 - c) / (rx + 6)) ** 2 + ((s.yy - y0) / (ry + 6)) ** 2 < 1) & (s.yy >= T + 7); s.put(ring, 3)
    for a in np.arange(.12, 3.1, 6.5 / max(rx, 9)): p = lambda k: (c - (rx + k) * np.cos(a), y0 - (ry + k) * np.sin(a)); s.line([p(-1), p(7)], 1, 1, ring)
    for j, y in enumerate(range(T + 11, B, 7)): s.put(m & ~ring & (s.yy == y), 1); s.put(m & ~ring & (s.yy == y + 1), 3); s.put(m & ~ring & (s.yy > y) & (s.yy < y + 7) & ((s.xx - L + 5 * (j % 2)) % 11 == 0), 1)
    s.rim(ring, 0, -1, 0); s.rim(m, 1, 0, 4, s.yy > T + 2); s.rim(m, -2, 0, 1, s.yy > T + 2); top = m & (s.yy < T + 11); s.put(top & (s.yy >= T + 2), 3); s.put(top & (s.yy >= T + 8), 2); s.put(top & (s.yy == T + 10), 0); x = L
    while x < R: l = int(r.integers(13, 21)); s.put(top & (s.xx == x) & (s.yy > T + 2) & (x > L), 0); s.put(top & (s.xx == x + 1) & (s.yy > T + 2) & (s.yy < T + 8), 4); r.random() < .5 and s.put(top & (s.xx > x + 3) & (s.xx < x + l - 3) & (s.yy == T + 3), 4); x += l
def root(s, L, R, T, B, seed):                           # roots twisted into one another, grown flat where everybody walks; their ends let go and hang
    r = np.random.default_rng(seed); w = R - L; flat = s.yy >= T; inn = (s.xx >= L) & (s.xx < R)
    for i, (x, d, l, k) in enumerate(((.08, 1, .98, 8), (.93, -1, .78, 8), (.30, 1, .62, 6), (.70, -1, 1., 7), (.50, 1, .50, 5), (.84, 1, .5, 4))[:2 if w < 40 else 4 if w < 90 else 6]):      # the ends, smooth out of the belly
        X = L + x * w; h = (B - T - 2) * l; a = s.S(sp([(X - d * 12, T + 7), (X + d * 2, T + 9), (X + d * 9, T + h * .55), (X + d * 6, T + h * .8), (X + d * 13, T + h)], 10), (k, k, k * .62, k * .4, 1)) & flat & inn; s.put(a, 2); s.rim(a, 1, 1, 4); s.rim(a, -1, 0, 1)
        if h > 20: f = s.S(sp([(X + d * 8, T + h * .5), (X + d * 15, T + h * .62), (X + d * 17, T + h * .8)], 8), (3, 2, 1)) & flat & inn; s.put(f, 2)
    body = (s.yy >= T) & (s.yy < T + 7) & inn; s.put(body, 2); n = max(2, w / 46)
    for p, a0, c in ((0., 7.5, 2), (2.1, 8.5, 3), (4.2, 7., 2)):
        q = [(x, T + 7 + 3.6 * np.sin((x - L) / w * n * np.pi + p + seed) + (2.5 * np.sin(np.pi * (x - L) / w) - 1)) for x in np.linspace(L - 2, R + 2, 40)]; m = s.S(q, (a0 * .62, a0, a0 * 1.1, a0, a0 * .62)) & flat & inn; s.put(m, c); s.rim(m, 0, 1, 4); s.rim(m, 0, -2, 1); s.rim(m, 0, -1, 0)
        s.stroke([(x, y + .5) for x, y in q[4:-4]], 1, 1, m & (((s.xx + int(p * 9)) // 11) % 3 > 0))
    for c_, q in ((L, 1), (R - 1, -1)): s.put((np.abs(s.xx - c_) + (s.yy - T - 6) * .8 < 2) & (s.yy > T + 6), -1)
def beam(s, L, R, T, B, seed):                           # the gallows wood: a beam in iron, chains under it, somebody's cage
    w = R - L; m = (s.xx >= L) & (s.xx < R) & (s.yy >= T) & (s.yy < T + 11); s.put(m, 9); s.put(m & (s.yy > T + 7), 2); s.put(m & (s.yy == T + 10), 0); s.put(m & (s.yy == T + 3), 10)
    for i, (x, l) in enumerate(((.12, .22), (.45, .3), (.72, .2))): s.line([(L + x * w, T + 5), (L + (x + l) * w, T + 5 + i % 2)], 2)
    for x in (L, R - 3): s.put(m & (s.xx >= x) & (s.xx < x + 3), 2)
    b = [L + 7, R - 12] + ([L + w // 2 - 3] if w > 100 else [])
    for x in b: k = (s.xx >= x) & (s.xx < x + 5) & (s.yy >= T + 1) & (s.yy < T + 13); s.put(k, 3); s.put(k & (s.xx == x), 5); s.put(k & (s.xx == x + 4), 1); s.put((s.xx >= x + 1) & (s.xx < x + 3) & (s.yy >= T + 5) & (s.yy < T + 7), 6)
    def swag(a, c, sag):                                 # a chain that hangs from band to band
        q = along([(a + (c - a) * t, T + 12 + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 30)], 1.)
        for i in range(0, len(q) - 3, 5): s.line([q[i], q[i + 3]], 4 if i % 2 else 3, 2)
    e = sorted(b); [swag(x + 2, y + 2, min(B - T - 16, (y - x) * .3)) for x, y in zip(e, e[1:])] if w > 60 else None
    x = e[0] + 2 if w < 60 else e[-1] + 2; chain(s, x, T + 12, T + 17, 3); cage(s, x, T + 17, 13, B - T - 19, 3, 1)
    if w > 60: chain(s, e[0] + 2, T + 12, B - 4, 3)
def skin(s, L, R, T, seed):                              # where he walks: one light edge, chipped, and ash lying on it
    r = np.random.default_rng(seed); s.put((s.yy == T) & (s.xx >= L) & (s.xx < R), 8); s.put((s.yy == T + 1) & (s.xx >= L) & (s.xx < R), 7); s.put((s.yy == T + 2) & (s.xx >= L) & (s.xx < R) & (s.a >= 0), 5); x = L + int(r.integers(8, 20))
    while x < R - 8: l = int(r.integers(3, 7)); s.put((s.yy == T) & (s.xx >= x) & (s.xx < x + l), 7); s.put((s.yy == T + 1) & (s.xx >= x) & (s.xx < x + l), 5); x += l + int(r.integers(14, 30))
    x = L + int(r.integers(6, 16))
    while x < R - 12: l = int(r.integers(6, 13)); [s.put((s.yy == T + j) & (s.xx >= x + j * 1.5) & (s.xx < x + l - j * (l - 4) / 3) & (s.a >= 0), 7 if j == 3 else 8) for j in (1, 2, 3)]; x += l + int(r.integers(16, 40))
    if T >= 5:
        x = L + int(r.integers(4, 14))
        while x < R - 8:
            for d, e, h in (((0, 0, 4), (3, 1, 2)), ((0, -1, 3),), ((0, 1, 5), (-2, -1, 3), (3, 2, 3)), ((0, 2, 3), (2, 2, 4)))[int(r.integers(4))]: s.line([(x + d, T - 1), (x + d + e, T - h)], 5)
            x += int(r.integers(13, 48))
def ledges():
    import json; B = json.load(open(os.path.join(os.path.dirname(OUT), *['..'] * 4, 'Tools/art/pixel/LedgesEmberfall.json'))); all_ = Dots(B['w'], B['h'], LED, None, False); kinds = {2: root, 3: beam, 4: stone, 5: root, 6: stone, 7: beam, 8: root, 9: stone, 10: beam}
    for i in B['items']:
        n = int(i['name'].split('_')[1]); s = Dots(i['w'], i['h'], LED, None, False); fx, fy = round(i['px'] * i['w']), round((1 - i['py']) * i['h']); L, R = fx - n * 8, fx + n * 8; kinds[n](s, L, R, fy, i['h'], n * 7 + 1); skin(s, L, R, fy, n * 3 + 1); [s.put((s.yy == fy) & (s.xx == x), 8) for x in (L - 1, R)]; s.clean(3, 1); all_.a[i['y']:i['y'] + i['h'], i['x']:i['x'] + i['w']] = s.a
    all_.save(f'{OUT}/LedgesEmberfall.png')
# WHAT HOLDS THE LEDGES. Drawn behind the ground and behind the ledge, so whatever is too long simply goes into the rock
def supports():
    import json
    def new(w, h): return Dots(w, h, LED, None, False)
    def link(s, x, y): m = s.O(x, y + 5.5, 3.6, 5.6) & ~s.O(x, y + 5.5, 1.5, 3.3); s.put(m, 3); s.rim(m, 1, 1, 5); s.rim(m, -1, 0, 1)
    def bar(s, x, y): s.put((s.xx >= x - 1) & (s.xx < x + 1) & (s.yy >= y) & (s.yy < y + 7), 2); s.put((s.xx == x - 1) & (s.yy >= y) & (s.yy < y + 7), 4)
    s = new(8, 16); link(s, 4, 0); bar(s, 4, 10); s.put((s.yy == 0) & (np.abs(s.xx - 3.5) < 1), 2); s.save(f'{OUT}/support_chain.png')
    s = new(28, 32); s.poly([(9, 0), (19, 0), (18, 14), (20, 18), (8, 18), (10, 14)], 2); s.put((s.xx >= 9) & (s.xx < 12) & (s.yy < 18), 4); s.put((s.yy >= 14) & (s.yy < 19) & (s.xx >= 6) & (s.xx < 22), 3); s.put((s.yy == 14) & (s.xx >= 6) & (s.xx < 22), 5); s.put((s.yy == 18) & (s.xx >= 6) & (s.xx < 22), 0)      # a stake in the roof, its collar, and the ring
    m = s.O(14, 24, 6.5, 6.5) & ~s.O(14, 24, 3.6, 3.6); s.put(m, 3); s.rim(m, 1, 1, 5); s.rim(m, -1, 0, 1); s.put((s.xx >= 13) & (s.xx < 15) & (s.yy >= 27), 2); s.save(f'{OUT}/support_chain_top.png')
    def wall(s, m, y0, seed):                            # courses of cut stone, lit from the left
        r = np.random.default_rng(seed); s.put(m, 3); s.put(m & (s.xx > s.w * .56), 2); s.put(m & (s.xx > s.w * .82), 1)
        for j, y in enumerate(range(y0, s.h, 8)):
            s.put(m & (s.yy == y), 0); s.put(m & (s.yy == y + 1) & (s.xx < s.w * .56), 4); s.put(m & (s.yy == y + 1) & (s.xx >= s.w * .56) & (s.xx < s.w * .8), 3)
            for x in ((9, 21), (15,), (7, 18), (13, 23))[j % 4]: s.put(m & (s.yy > y) & (s.yy < y + 8) & (s.xx == x), 0)
        s.rim(m, 1, 0, 5)
    s = new(28, 32); e = np.array([0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 2, 2, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0])[:, None]; f = np.roll(e, 11); m = (s.xx >= 3 + np.r_[e, e[:4]][:32]) & (s.xx < 25 - np.r_[f, f[:4]][:32]); wall(s, m, 0, 3); s.put(s.M([(13, 9), (16, 15), (14, 21), (17, 23), (16, 16), (15, 9)]) & m, 0); s.save(f'{OUT}/support_post.png')
    s = new(40, 20); s.put((s.yy < 7) & (s.xx >= 1) & (s.xx < 39), 3); s.put((s.yy >= 7) & (s.yy < 13) & (s.xx >= 5) & (s.xx < 35), 2); s.put((s.yy >= 13) & (s.xx >= 9) & (s.xx < 31), 2); m = s.a >= 0; s.put(m & (s.xx > 24), 1); s.put(m & ((s.yy == 6) | (s.yy == 12)), 0); s.put(m & ((s.yy == 0) | (s.yy == 7)) & (s.xx < 30), 4); s.rim(m, 1, 0, 5); s.a[s.M([(30, 7), (40, 4), (40, 20), (33, 12)])] = -1; s.clean(4, 1); s.save(f'{OUT}/support_post_top.png')      # the capital, one corner gone
    s = new(48, 20)
    for p, c in (([(10, 0), (38, 0), (38, 20), (10, 20)], 2), ([(0, 20), (3, 9), (12, 6), (18, 20)], 3), ([(28, 20), (31, 8), (40, 7), (47, 20)], 2), ([(13, 20), (16, 12), (26, 11), (32, 20)], 3)): m = s.poly(p, c); s.rim(m, 1, 1, 5 if c == 3 else 4); s.rim(m, -1, 0, 0)
    s.save(f'{OUT}/support_post_foot.png')
    s = new(160, 96)                                     # the root: out of a wall on the LEFT, up to the ledge, and it takes hold of it from below
    for p, w in (([(40, 96), (56, 70), (86, 60), (118, 40), (128, 16)], (12, 11, 9, 7, 2)), ([(-6, 44), (34, 46), (66, 34), (92, 12), (96, 2)], (16, 12, 9, 6, 2))): m = s.stroke(sp(p, 12), w, 2); s.rim(m, 1, 2, 3); s.rim(m, -1, -2, 1)
    p = sp([(-8, 78), (26, 74), (62, 62), (96, 38), (124, 16), (146, 7), (160, 3)], 12); m = s.stroke(p, (38, 31, 25, 20, 16, 11, 5), 2); up = s.S([(x - 2, y - 4) for x, y in p], (22, 18, 14, 11, 8, 5, 2)) & m; s.put(up, 3); bark(s, m, p, (38, 31, 25, 20, 16, 11, 5), 5, 1, 5); bark(s, m, p, (30, 24, 18, 14, 12, 8, 4), 11, 4, 3); s.rim(m, 1, 2, 5); s.rim(m, 0, -2, 1); s.rim(m, 0, -1, 0)
    for p, w in (([(118, 20), (112, 8), (118, 0)], (9, 7, 4)), ([(134, 12), (132, 4), (138, 0)], (7, 5, 3)), ([(70, 66), (78, 80), (74, 94)], (7, 4, 1)), ([(100, 42), (110, 54), (108, 68)], (6, 4, 1)), ([(128, 18), (138, 28), (137, 40)], (5, 3, 1))): m = s.stroke(sp(p, 10), w, 2); s.rim(m, 1, 1, 4); s.rim(m, -1, 0, 0)
    s.oval(44, 66, 6, 4, 1); s.oval(44, 66, 3, 2, 0); s.clean(3, 1); s.save(f'{OUT}/support_root.png')
    # where they go. x, y: lower left corner in units; h: how high the piece is made (Tiled, upwards from y); flip: mirrored left to right inside the same box
    out = []
    def put(who, held, *pieces): out.append(dict(platform=who, held=held, pieces=[dict(file=f, at=[round(x, 4), round(y, 4)], size=[w, h], flip=bool(fl), tiled=bool(ti)) for f, x, y, w, h, fl, ti in pieces]))
    def post(who, xs, top, floor): put(who, 'from below', *[q for x in xs for q in (('support_post', x - .875, floor - .25, 1.75, top - .9 - floor, 0, 1), ('support_post_top', x - 1.25, top - 1.5 - .5, 2.5, 1.25, 0, 0), ('support_post_foot', x - 1.5, floor - .25, 3., 1.25, 0, 0))])
    def chains(who, xs, top, roof): put(who, 'from above', *[q for x in xs for q in (('support_chain', x - .25, top - .25, .5, roof - 1.2 - (top - .25), 0, 1), ('support_chain_top', x - .875, roof - 1.35, 1.75, 2., 0, 0))])
    def root_(who, tip, top, flip): put(who, 'from the side', ('support_root', tip if flip else tip - 10, top - .55 - 6, 10., 6., flip, 0))
    post('Platform -9--5 at 5', (-6.5,), 5, 0); post('Platform 118-123 at -1', (118.9, 123.1), -1, -6); root_('Platform -17--12 at 10', -12.6, 10, 0); root_('Platform -22--17 at -9', -16.9, -9, 0); root_('Platform -22--18 at -19', -17.8, -19, 0); post('Platform 30-35 at -20', (30.9, 35.1), -20, -24)
    chains('Platform 112-116 at 4', (112.7, 116.3), 4, 21); chains('Platform -14--10 at -14', (-13.4, -9.6), -14, -3); root_('Platform 105-109 at -3', 109.2, -3, 0); root_('Platform -12--10 at -5', -11.8, -5, 1)
    json.dump(dict(order='behind the ground squares and behind the ledges, in front of the back sheets', anchor='lower left corner', dots_per_unit=16, supports=out), open(f'{OUT}/supports.json', 'w'), indent=1); print('supports.json', len(out), 'platforms', sum(len(q['pieces']) for q in out), 'pieces')
if __name__ == '__main__': os.makedirs(OUT, exist_ok=True); [globals()[n]() for n in sys.argv[1:] or ('open0', 'open1', 'open2', 'under0', 'under1', 'under2', 'ledges', 'supports')]
