# THE HANGING TOWN at dusk. Nobody sings here.   python3 town.py [back0 back1 back2 houses market]
import os, sys
from dots import *
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Town')

def back0():                                             # the light goes down into the gulf; over it the dark, under it the dark
    s = Dots(640, 480, '744654 86505a 9a5854 b2624a be6740 cf7b3a e09641 f2b95e'.split(), 0)
    def band(y, c, lumps, up=True):                      # one calm edge with a few long swells
        e = np.full(s.w, float(y)); x = np.arange(s.w)
        for cx, w, h in lumps: d = np.minimum(np.abs(x - cx), s.w - np.abs(x - cx)); e += h * np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1))
        s.put(s.yy >= np.round(e)[None] if up else s.yy >= np.round(e)[None], c)
    band(58, 1, ((70, 120, 22), (300, 150, 34), (540, 110, 18))); band(112, 2, ((20, 110, 20), (230, 120, 16), (430, 150, 34))); band(166, 3, ((120, 150, 26), (380, 110, 12), (590, 120, 24)))
    band(214, 4, ((60, 120, 10), (300, 170, 24), (520, 100, 12))); band(252, 5, ((150, 170, 16), (470, 160, 20))); band(284, 6, ((40, 130, 8), (330, 190, 14)))
    for q in ((372, 322, 330, 13), (420, 310, 210, 7), (300, 328, 180, 6), (470, 331, 150, 5), (350, 300, 120, 5)): [s.put((s.yy == q[1] + j) & (np.abs(s.xx - q[0]) < q[2] / 2 * np.sqrt(max(0, 1 - ((j / q[3]) if j < 0 else j / (q[3] * .5)) ** 2))), 7) for j in range(-q[3], q[3] // 2 + 1)]
    for y, c, l in ((344, 5, ((100, 160, -12), (420, 170, -8), (620, 90, -6))), (372, 4, ((240, 180, -14), (560, 130, -10))), (404, 3, ((60, 150, -12), (380, 170, -16))), (430, 2, ((200, 150, -14), (520, 160, -18))), (462, 1, ((90, 140, -10), (400, 180, -12)))): band(y, c, l)
    def shelf(x, y, l, h, c):
        for i in range(h): k = (i / h) ** 1.6; s.put((s.yy == y - i) & (np.minimum(np.abs(s.xx - x), s.w - np.abs(s.xx - x)) < l / 2 * (1 - .8 * k)), c)
    for q in ((470, 300, 220, 6, 5), (200, 312, 160, 5, 5), (560, 268, 190, 6, 4), (90, 276, 170, 6, 4), (330, 240, 150, 5, 3), (330, 332, 110, 4, 5)): shelf(*q)
    s.clean(12); s.save(f'{OUT}/back_0.png')

def drum(s, r, x, y0, h, w0, w1, c, l, d, win, hole=None, shade=.18, p=.62, lamp=.94):       # one woven room; w0 above, w1 below
    k = max(w0, w1) * r.uniform(1., 1.12); e1, e2 = r.uniform(.3, .7, 2); P = [(x + w0 * .46, y0)] + sp([(x - w0 * .46, y0), (x - k / 2, y0 + h * e1), (x - w1 * .44, y0 + h)], 6) + sp([(x + w1 * .44, y0 + h), (x + k / 2, y0 + h * e2), (x + w0 * .46, y0)], 6)
    m = s.poly(P, c); s.put(m & (s.xx > x + k * shade), d); s.rim(m, 1, 0, l)
    for v in ((h * .34,) if h < 18 else (h * .24, h * .58)):
        for u in range(int(x - k * .34), int(x + k * .36), 6):
            if r.random() < p: u += int(r.integers(-1, 2)); q = r.random(); s.put((s.xx >= u) & (s.xx < u + 2) & (s.yy >= int(y0 + v)) & (s.yy < int(y0 + v) + (4 if q < .5 else 3)) & m, win if q > lamp else d if u < x + k * (shade - .04) else c)
    return m
def tower(s, x, y0, y1, w, seed, c, l, d, win, p=.62, tail=True, lean=0., lamp=.94):                  # rooms hung under rooms: wide above, one last small room below and its roots of straw
    r = np.random.default_rng(seed * 7 + 3); y = y0; prev = w * .6; x0 = x; n = 0
    while y < y1 - 5:
        f = (y - y0) / (y1 - y0); h = int(min(r.integers(12, 21) + w * .14, max(7, y1 - y))); cur = w * (.62 + .46 * np.sin(np.pi * min(1, .22 + f * .9))) * r.uniform(.82, 1.06) * (1 - .55 * f ** 2.4); x = x0 + int(r.integers(-3, 4)) * (w > 18) + int(lean * (y - y0)); q = r.random(); cur *= 1.32 if q > .86 and f < .7 else .62 if q < .14 and w > 24 else 1.; h += int(r.integers(6, 14)) if q > .8 and w > 30 else 0; drum(s, r, x, y, h, prev, cur, c, l, d, win, p=p * (r.random() > .3), lamp=lamp)
        if r.random() < .6: q = r.choice((-1, 1)); a, b = sorted((x - q * prev * .4, x + q * (prev * .5 + r.integers(4, 9)))); s.line([(a, y), (b, y)], d, 2); e = b if q > 0 else a; s.line([(e, y), (e, y - 5)], d); r.random() < .5 and s.line([(e, y + 1), (e, y + int(r.integers(8, 22)))], d)
        else: s.line([(x - prev * .5, y), (x + prev * .5, y)], d)
        prev = cur * .92; y += h; n += 1
    if tail:
        for u, k in ((-.3, .5), (-.05, 1.), (.2, .6)): s.poly([(x + (u - .14) * prev, y - 1), (x + u * prev + 1, y + k * max(8, w * .6)), (x + (u + .16) * prev, y - 1)], d if u > 0 else c)
FAR = '774850 845056 965c58 67404c f6c26c 8e564f 9c5f50 ae6a4c c27a48 8a5150'.split()                  # deep body light | line | a lit window | the pale ones behind
def back1():
    s = Dots(1216, 520, FAR)
    # the under side of the great branch, and the quarter that hangs on it: nobody has counted the rooms
    e = lambda pts, c: s.poly([(pts[0][0], -10)] + sp(pts, 12) + [(pts[-1][0], -10)], c)
    def arm(pts, w, c=1): m = s.stroke(sp(pts, 12), w, c); s.stroke([(x, y + w[0] * .18) for x, y in sp(pts, 12)], [k * .6 for k in w], 0, m); s.rim(m, 0, 2, 2); return m
    arm([(40, -10), (130, 40), (270, 58), (420, 34), (560, 52), (640, 20), (700, -10)], (60, 50, 62, 44, 26, 16, 10))
    for x, y0, y1, w, sd in ((92, 44, 170, 22, 1), (150, 60, 372, 24, 2), (436, 40, 206, 20, 3), (396, 52, 286, 30, 4), (66, 30, 104, 14, 15), (486, 44, 116, 16, 16)): tower(s, x, y0, y1, w, sd, 5, 2, 1, 4, .3)
    tower(s, 196, 56, 286, 88, 5, 1, 2, 0, 4); tower(s, 344, 56, 214, 48, 6, 1, 2, 0, 4); tower(s, 284, 66, 318, 64, 7, 1, 2, 0, 4); tower(s, 128, 44, 142, 34, 8, 1, 2, 0, 4); tower(s, 402, 40, 128, 26, 9, 1, 2, 0, 4); tower(s, 214, 250, 448, 40, 10, 1, 2, 0, 4); tower(s, 176, 240, 340, 20, 12, 1, 2, 0, 4)
    tower(s, 330, 190, 408, 30, 13, 1, 2, 0, 4, .5, True, .26); s.line([(372, 60), (372, 300)], 3); s.line([(384, 58), (376, 356)], 3)          # this one has lost a rope and leans out over the gulf; they tied it up again
    for a, b, y in ((84, 176, 138), (240, 352, 206), (330, 436, 120), (150, 226, 262)):      # decks from tower to tower, and the black cloth of the houses in mourning
        s.line([(a, y), (b, y)], 3, 2); [s.line([(x, y - 5), (x, y)], 3) for x in range(a, b, 9)]; s.line([(a, y - 5), (b, y - 5)], 3)
        for i, x in enumerate([a + 7, a + 15] + list(range(a + 34, b - 10, 31))): w_, l = ((8, 27), (5, 13), (4, 17), (9, 21), (5, 10))[(i + a) % 5]; s.poly([(x, y + 1), (x + w_, y + 1), (x + w_ - 1, y + l - 3), (x + w_ / 2, y + l), (x + 1, y + l - 4)], 3)
    for a, b, g in (((150, 180), (206, 190), 8), ((376, 150), (452, 60), 26), ((206, 300), (262, 310), 7)): q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + g * 4 * t * (1 - t)) for t in np.linspace(0, 1, 20)]; s.line(q, 3, 2)
    # THE BELL. It cracked, and it has not been rung since. People moved in
    bx, by, tl = 1086, 176, .16; R = lambda *q: [(bx + a * np.cos(tl) - b * np.sin(tl), by + a * np.sin(tl) + b * np.cos(tl)) for a, b in q]
    for a, x, k in (((-22, -62), 1028, 4), ((20, -64), 1124, 4)): q = along([(x, -6), R(a)[0]], 9.); [s.put(s.S([u, v], k + 2 if i % 2 else k), 1 if i % 2 else 0) for i, (u, v) in enumerate(zip(q, q[1:]))]
    L = [(-30, -66), (-44, -52), (-58, -10), (-70, 60), (-88, 118), (-112, 150)]; out = sp(R(*L), 10) + sp(R((-112, 150), (-60, 162), (0, 166), (60, 162), (112, 148)), 10) + sp(R((112, 148), (88, 116), (70, 58), (58, -10), (44, -52), (30, -66)), 10); m = s.poly(out, 1)
    s.put(m & s.M(R((14, -80), (22, -10), (30, 60), (40, 120), (48, 180), (150, 180), (100, -80))), 0); s.put(m & s.M(R((-26, -80), (-40, -10), (-48, 60), (-64, 120), (-84, 170), (-98, 170), (-76, 110), (-60, 50), (-50, -10), (-38, -80))), 2)
    for v, w in ((-36, 2), (-30, 1), (84, 3), (92, 1), (126, 2)): s.line(sp(R((-120, v - 8), (-50, v + 4), (0, v + 7), (50, v + 4), (120, v - 8)), 8), 3, w, m)
    crack = R((18, 170), (10, 128), (26, 104), (12, 74), (30, 46), (18, 20), (28, 2), (36, 22), (30, 48), (48, 76), (40, 106), (60, 130), (72, 170)); c = s.M(crack); s.a[c] = -1; s.rim(c, -1, 0, 3, m & ~c) if False else None; s.put(s.move(c, -2, 0) & m & ~c, 2); s.a[c & ~s.move(c, 3, 0)] = 0
    s.stroke(R((-26, -66), (-22, -88), (0, -96), (22, -88), (26, -66)), 9, 0); [s.line(sp(R((-40 + i, 20), (-38 + i, 34), (-30 + i, 40)), 4), 3, 1, m) for i in (0, 9, 18)]
    for a, b, lit in ((-34, 2, 4), (-22, 4, 3), (-8, 8, 3), (-58, 108, 3), (-44, 106, 4), (-30, 110, 3), (-14, 54, 3), (-28, 60, 3), (82, 112, 4), (-70, 104, 3), (56, 44, 3)): x, y = R((a, b))[0]; s.put((s.xx >= int(x)) & (s.xx < int(x) + 3) & (s.yy >= int(y)) & (s.yy < int(y) + 5), lit)
    for a, l, w, sd in ((-84, 120, 20, 20), (-52, 62, 14, 21), (-24, 150, 18, 22), (92, 86, 16, 23), (112, 40, 10, 25)): x, y = R((a, 148 + 6 * (1 - abs(a) / 112)))[0]; n = int(l * .35); s.line([(x, y), (x, y + n)], 0); tower(s, int(x), int(y + n), int(y + l), w, sd, 1, 2, 0, 4)
    x, y = R((-4, 150))[0]; s.stroke([(x, y), (x - 2, y + 26)], 4, 0); s.oval(x - 2, y + 34, 11, 13, 0)
    # the quarter that was given up: two thin strings of rooms, far off
    for x, y1, w, sd, n in ((566, 196, 20, 31, 60), (596, 288, 26, 32, 40), (628, 168, 16, 33, 90), (664, 118, 12, 35, 60)): s.line([(x, -4), (x, n)], 1, 2); tower(s, x, n, y1, w, sd, 5, 2, 1, 4, .4)
    s.swap(bank(s, 268, 2, 10, 60, 220, 16), {0: 6, 1: 7, 2: 8, 3: 9, 5: 8}); s.clean(4); s.save(f'{OUT}/back_1.png')
# the middle sheet: 0 deep 1 body 2 light 3 line 4 a lit window | 5 6 7 the same before the glow | 8 cloth
MID = '6a404c 764852 8e5a58 55323e f2b860 7c4c4e 8a5650 a2684f 5b3642'.split()
def weave(s, m, x, y0, y1, w, d, step=6):                # rows of plaiting that bulge
    for i, y in enumerate(np.arange(y0, y1, step)): s.line(sp([(x - w, y - 2), (x - w * .5, y + 1), (x, y + 2), (x + w * .5, y + 1), (x + w, y - 2)], 6), d, 1, m & (((s.xx + i * 7) // 9) % 3 > 0))
def flask(s, x, y, w, h, f=1, lit=0, sh=1):              # the weaver bird's nest: a bag, and a tube to crawl in by, looking down
    m = s.poly(sp([(x - w * .08, y), (x - w * .30, y + h * .24), (x - w * .5, y + h * .52), (x - w * .36, y + h * .76), (x, y + h * .84), (x + w * .34, y + h * .74), (x + w * .46, y + h * .5), (x + w * .26, y + h * .22), (x + w * .08, y)], 8, True), 1); t = s.poly(sp([(x + f * w * .05, y + h * .6), (x + f * w * .12, y + h * .84), (x + f * w * .16, y + h), (x + f * w * .40, y + h * .99), (x + f * w * .44, y + h * .8), (x + f * w * .46, y + h * .5)], 8, True), 1); m = m | t
    s.put(m & s.move(m, int(w * .3), 2) & (s.xx > x + w * .02), 0); weave(s, m, x, y + h * .2, y + h * .8, w * .5, 3, 7); s.rim(m, 2, 1, 2); s.put(s.O(x + f * w * .28, y + h, w * .13, 2.5), 3)
    for u in (-.3, -.1, .1): s.line([(x + u * w, y + h * .82), (x + u * w - 2, y + h * .82 + 9 + u * 20)], 1)
    lit and s.put((np.abs(s.xx - x + int(w * .18)) < 2) & (np.abs(s.yy - int(y + h * .48)) < 3), 4)
def crate(s, x, y, w, h, tilt=0, lit=0):                 # a hut of boards, hung by its corners, the door nailed shut
    R = lambda *q: [(x + a + (b - h / 2) * tilt, y + b - a * tilt) for a, b in q]; m = s.poly(R((-w / 2, h * .2), (w / 2, h * .2), (w * .44, h), (-w * .42, h)), 1); s.put(m & (s.xx > x + w * .2), 0)
    for i in range(1, int(w / 7)): u = -w / 2 + i * 7; s.line(R((u, h * .2), (u * .9, h)), 3, 1, m)
    s.poly(R((-w * .62, h * .24), (-w * .5, h * .08), (w * .1, 0), (w * .5, h * .06), (w * .64, h * .26)), 0); s.line(R((-w * .5, h * .08), (w * .1, 0), (w * .5, h * .06)), 2, 2); s.poly(R((-w * .2, h * .95), (-w * .2, h * .5), (w * .06, h * .5), (w * .06, h * .95)), 3); s.line(R((-w * .26, h * .86), (w * .12, h * .6)), 2, 2)
    lit and s.put((np.abs(s.xx - int(x + w * .26)) < 2) & (np.abs(s.yy - int(y + h * .5)) < 2), 4); s.rim(m, 1, 0, 2)
def basket(s, x, y, w, h, gone=False, lit=0):            # a round house under a roof of straw
    b = s.M(sp([(x - w * .40, y + h * .3), (x - w * .47, y + h * .58), (x - w * .28, y + h * .94), (x, y + h), (x + w * .28, y + h * .94), (x + w * .47, y + h * .58), (x + w * .40, y + h * .3)], 8, True)); s.put(b, 1); s.put(b & (s.xx > x + w * .14), 0); weave(s, b, x, y + h * .44, y + h, w * .5, 3); s.rim(b, 2, 0, 2)
    if gone: q = s.M([(x - w * .1, y + h * .44), (x + w * .1, y + h * .5), (x + w * .5, y + h * .42), (x + w * .5, y + h * .9), (x + w * .2, y + h * .8), (x + w * .02, y + h * .66)]); s.a[q & b] = -1; [s.line([(x + u * w, y + h * .4), (x + u * w * .8, y + h * .86)], 3) for u in (.14, .28, .42)]
    r = s.poly(sp([(x - w * .64, y + h * .44), (x - w * .34, y + h * .2), (x - w * .05, y)], 6) + sp([(x + w * .05, y), (x + w * .32, y + h * .22), (x + w * .62, y + h * .46)], 6), 1); s.put(r & (s.xx > x + (s.yy - y) * .1), 0); s.rim(r, 1, 2, 2); [s.line([(x + u * w, y + h * .42), (x + u * w * 1.04, y + h * (.5 + .05 * (i % 3)))], 0 if u > 0 else 1, 3) for i, u in enumerate(np.arange(-.56, .6, .1))]
    if not gone: s.oval(x - w * .04, y + h * .66, w * .13, w * .14, 4 if lit else 3)
def rope(s, a, b, sag, c=3, w=2): q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 40)]; s.line(q, c, w); return q
def bird(s, x, y, f=1): s.put((np.abs(s.xx - x) < 2) & (s.yy > y - 5) & (s.yy <= y), 3); s.put((np.abs(s.xx - x - f) < 2) & (s.yy > y - 7) & (s.yy <= y - 4), 3); s.line([(x + f * 2, y - 5), (x + f * 4, y - 4)], 3); s.line([(x - f * 2, y - 1), (x - f * 3, y + 2)], 3)
def cloth(s, x, y, w, l, sd): r = np.random.default_rng(sd); m = s.poly([(x, y), (x + w, y), (x + w - 1, y + l * .7)] + [(x + w - 1 - i * w / 5, y + l * (1 - .18 * (i % 2)) - r.integers(0, 4)) for i in range(1, 5)] + [(x + 1, y + l * .8)], 8); s.put(m & (((s.xx - x) + (s.yy - y) // 12) % 7 == 2), 3)
def back2():
    s = Dots(1600, 620, MID)
    def limb_(pts, w): m = s.stroke(sp(pts, 12), w, 1); s.stroke([(x, y + w[0] * .2) for x, y in sp(pts, 12)], [k * .6 for k in w], 0, m); s.rim(m, 0, 2, 2); return m
    # 1: a quarter round one dead bough
    limb_([(70, -10), (96, 60), (170, 104), (262, 116), (340, 96)], (40, 30, 22, 14, 3)); limb_([(200, 108), (236, 150), (292, 166)], (13, 8, 2)); limb_([(120, 78), (92, 120), (60, 136)], (13, 8, 2))
    for x, y0, y1 in ((150, 100, 190), (214, 118, 236), (282, 166, 214), (74, 132, 196), (322, 100, 330)): s.line([(x, y0), (x, y1)], 3, 2)
    tower(s, 246, 124, 330, 40, 51, 1, 2, 0, 4, .4, True, 0., .985); basket(s, 150, 186, 64, 84); flask(s, 74, 192, 46, 84, 1, 1); basket(s, 214, 300, 56, 72, True); s.line([(214, 232), (214, 304)], 3, 2); crate(s, 296, 218, 44, 54, .08); flask(s, 322, 326, 36, 66, -1)
    cloth(s, 128, 262, 16, 74, 1); cloth(s, 176, 246, 9, 46, 2); rope(s, (74, 240), (150, 232), 16); q = rope(s, (322, 340), (440, 300), 30); [bird(s, int(q[i][0]), int(q[i][1]) - 1, f) for i, f in ((11, 1), (16, 1), (20, -1), (29, 1))]
    # 2: two that were cut loose, and the rope that was cut. Right of it nothing hangs: there the King's light stands in the sky
    K = 116; s.line([(600 + K + 60, -10), (600 + K + 60, 206)], 3, 2); [s.line([(660 + K + a, 206), (660 + K + b, 222 + k)], 3) for a, b, k in ((0, -5, 3), (1, 1, 8), (0, 6, 0))]; s.line([(676 + K + 40, -10), (676 + K + 40, 330)], 3, 3); K += 40
    crate(s, 672 + K, 328, 74, 76, -.16, 1); cloth(s, 648 + K, 396, 12, 50, 4); s.line([(676 + K, 400), (690 + K, 440)], 3); flask(s, 694 + K, 436, 44, 76, 1); rope(s, (676 + K, 262), (1352, 252), 118)
    # 3: the big one. Houses on a deck that is itself hung
    J = 560; M = lambda q: [(x - J, y) for x, y in q]
    limb_(M([(1330, -10), (1290, 66), (1190, 92), (1080, 84), (990, 112), (950, 104)]), (44, 34, 26, 20, 12, 3)); limb_(M([(1150, 92), (1120, 130), (1066, 140)]), (12, 7, 2))
    for x in (1000, 1240): s.line([(x - J, 92), (x - J, 352)], 3, 3)
    x0, x1 = 976 - J, 1266 - J; s.line(M([(1120, 100), (1000, 346)]), 3); s.line(M([(1120, 100), (1240, 346)]), 3); s.put((s.xx >= x0) & (s.xx < x1) & (s.yy >= 350) & (s.yy < 360), 1); s.put((s.xx >= x0) & (s.xx < x1) & (s.yy >= 350) & (s.yy < 352), 2); s.put((s.xx >= x0 + 4) & (s.xx < x1 - 4) & (s.yy >= 357) & (s.yy < 360), 3); [s.put((s.xx >= x) & (s.xx < x + 1) & (s.yy >= 352) & (s.yy < 357), 3) for x in range(x0 + 8, x1 - 6, 13)]
    tower(s, 1096 - J, 136, 352, 60, 52, 1, 2, 0, 4, .4, False, 0., .985); tower(s, 1168 - J, 196, 352, 46, 53, 1, 2, 0, 4, .4, False, 0., .985); s.line(M([(1168, 92), (1168, 200)]), 3, 2); basket(s, 1034 - J, 262, 70, 90); crate(s, 1216 - J, 292, 48, 60); s.line(M([(1034, 100), (1034, 266)]), 3, 2)
    for x, w, l, sd in ((1012, 16, 84, 5), (1058, 9, 46, 6), (1210, 20, 104, 8)): cloth(s, x - J, 360, w, l, sd)
    tower(s, 1090 - J, 360, 470, 30, 54, 1, 2, 0, 4, .4, True, 0., .985); flask(s, 1168 - J, 360, 42, 80, -1, 1); [bird(s, x - J, 349, f) for x, f in ((990, 1), (1252, -1), (1258, -1))]; rope(s, (x1, 300), (676 + K, 262), 26)
    # 4: one alone, high up
    s.line([(1438, -10), (1438, 128)], 3, 2); basket(s, 1438, 122, 76, 96); s.line([(1412, 206), (1406, 244)], 3); s.line([(1468, 204), (1468, 262)], 3); flask(s, 1468, 258, 30, 54, 1); cloth(s, 1424, 216, 13, 60, 9)
    s.swap(bank(s, 300, 4, 10, 80, 260, 16), {0: 5, 1: 6, 2: 7}); s.clean(5); s.save(f'{OUT}/back_2.png')
# THE HOUSES he can stand on. Measures, rope ends, decks, doors and roof lines are those of Tools/art/pixel/town.py, dot for dot
HOUSE = '1b0f16 43282b 74503f 8c6348 a87d57 c69a66 dcae6c 87434a a85a58 c9b896 f0a848 ffdc8c 7c4b42 99594a b56d55 d09570'.split()
def house(name, kind, rx, ry, wide, lit=False, two=False):
    W, up = wide + 24, 230; H = up + 60; mid = W // 2; s = Dots(W, H, HOUSE, None, False); r = np.random.default_rng(len(name) * 5 + rx); xs = (mid - wide // 4 + 4, mid + wide // 4 - 2) if two else (mid,)
    def line(p, c, w=1, clip=None): return s.line(p, c, w, clip)
    def twist(a, b, w=3):                                # a rope of two strands
        q = along([a, b], 1.); [s.put((s.xx >= round(x) - w // 2) & (s.xx < round(x) - w // 2 + w) & (s.yy == round(y)), 0) for x, y in q]; [s.put((s.xx == round(x) - (i // 2) % 2) & (s.yy == round(y)), 4 if i % 4 < 2 else 3) for i, (x, y) in enumerate(q)]
    if not two: line([(12, up), (mid, 0)], 0)
    for i, (a, b) in enumerate(((14, xs[0]), (W - 14, xs[-1]))):
        if kind == 'torn' and i == 1:                    # this stay was cut: it hangs from above, and its stump stands on the deck
            e = (b + (a - b) * .44, up * .44); line([(b, 0), e], 1); line([e, (e[0] - 3, e[1] + 14)], 1); line([e, (e[0] + 2, e[1] + 9)], 1); line([(a, up), (a - 3, up - 12)], 1); line([(a - 3, up - 12), (a + 3, up - 15)], 1); continue
        line([(a, up + 2), (b, 0)], 1)
    for i, x in enumerate(xs):
        r1, r2 = (rx, ry) if i == 0 else (rx * .86, ry * .9); y = up + 14 - r2 * .55; k = kind if i == 0 else 'clay'; dy, dr = y + r2 * .10, r1 * .33; twist((x, 0), (x, y - r2))
        if k == 'clay':
            r1_ = r1 * .92; t = (s.yy - y) / r2; hw = r1_ * np.sqrt(np.clip(1 - np.clip(t, -1, 1) ** 2, 0, 1)) * (1 - .10 * t); m = (np.abs(s.xx - x) < hw) & (np.abs(t) < .97); u = (s.xx - x) / np.maximum(hw, 1); s.put(m, 13); s.put(m & (u < -.30 - .12 * t), 14); s.put(m & (u > .30 - .10 * t), 12); s.put(m & (u > .74), 1); s.put(m & (u < -.80) & (t > -.6) & (t < .5), 15)
            bow = (1 - u ** 2) * 3; b0 = s.yy - bow           # the painted band has gone; two thumb lines and a rest of it are left
            for v, c in ((-.40, 12), (-.13, 12)): s.put(m & (np.floor(b0 - y - v * r2) == 0) & (u < .3), c)
            s.put(m & (b0 > y - .36 * r2) & (b0 < y - .18 * r2) & (u < .55) & ((np.floor((u + 1) * 7) % 2 == 0)) & (np.abs(u + .1) > .18), 15)
            s.put(m & (t > .56 + .05 * np.sin(s.xx / 5.)), 12); s.put(m & (t > .74 + .04 * np.sin(s.xx / 4. + 1)), 1)      # soot from below
            cr = [(x + r1 * .30, y - r2 * .93), (x + r1 * .14, y - r2 * .58), (x + r1 * .46, y - r2 * .34), (x + r1 * .30, y - r2 * .02), (x + r1 * .56, y + r2 * .2), (x + r1 * .44, y + r2 * .5)]; line(cr, 0, 2, m); line([(a - 1, b) for a, b in cr], 14, 1, m & (s.a != 0)); line([cr[2], (x + r1 * .72, y - r2 * .42)], 0, 1, m)
            for a, b in ((x + r1 * .22, y - r2 * .46), (x + r1 * .38, y - r2 * .16), (x + r1 * .43, y + r2 * .1)): line([(a - 5, b), (a + 5, b - 1)], 6); s.put((np.abs(s.xx - a + 5) < 1) & (np.abs(s.yy - b) < 2), 1)      # iron staples hold it
            hole = s.M([(x - r1 * .5, y + r2 * 1.1), (x - r1 * .44, y + r2 * .78), (x - r1 * .2, y + r2 * .86), (x - r1 * .1, y + r2 * .72), (x + r1 * .1, y + r2 * 1.1)]) & m; s.a[hole] = -1; [line([(x + v * r1, y + r2 * .8), (x + v * r1 - 2, y + r2 * .8 + l)], 1) for v, l in ((-.36, 9), (-.24, 14), (-.06, 8))]      # broken out below, the straw of the bed hangs through
            cap = s.poly([(x - 9, y - r2 - 5), (x + 9, y - r2 - 5), (x + 13, y - r2 + 5), (x - 13, y - r2 + 5)], 3); s.put(cap & (s.yy % 4 == 0), 1); s.put(cap & (s.xx < x - 4) & (s.yy % 4 == 1), 5)
            top = [(x - r1 * .62, y - r2 * .70), (x - r1 * .3, y - r2 * .92), (x, y - r2 * .99), (x + r1 * .3, y - r2 * .92), (x + r1 * .62, y - r2 * .70)]; line([(a, b + 1) for a, b in top], 5, 2); line(top, 6)
        else:
            q = np.clip(1 - ((s.yy - y) / r2) ** 2, 0, 1); hw = r1 * q ** .42; m = (np.abs(s.xx - x) < hw) & (np.abs(s.yy - y) < r2); u = (s.xx - x) / np.maximum(hw, 1); s.put(m, 3); s.put(m & (u < -.34), 4); s.put(m & (u > .34), 2); s.put(m & (u > .76), 1)
            loc = s.a.copy(); darker = lambda k, n=1: s.a.__setitem__(k, np.maximum(0, loc[k] - n)); bulge = np.round(5 * (1 - u ** 2)); arc = np.arcsin(np.clip(u, -1, 1)) * r1
            for j, yy in enumerate(np.arange(round(y - r2 * .5) - 5, y + r2, 8)):          # ropes of straw laid round and round: a groove, a lit back, and the twist across it
                v = s.yy - yy - bulge; row = m & (v >= 0) & (v < 8); darker(row & (v == 0), 2 if j % 3 else 3); g = row & (v == 2) & (u < .34) & (np.floor((arc + j * 5) / 9) % 4 != 1); s.a[g] = np.minimum(5, loc[g] + 1); tw = np.floor((arc + v * 1.3 + j * 6) % 10) < 1.3; darker(row & tw & (v >= 2) & (v < 7))
            s.put(m & (s.yy > y + r2 * .80 + 2 * np.sin(s.xx / 4.)), 1)
            for v, l in ((-.42, 10), (-.26, 17), (-.05, 9), (.14, 20), (.33, 12)): x0 = x + v * r1; y0 = y + r2 * (1 - .34 * v * v) - 3; line(sp([(x0, y0), (x0 + 2, y0 + l * .5), (x0 - 1, y0 + l)], 5), 1)
            b = y - r2 * .45; P = [(x - r1 * 1.28, b + 3), (x - r1 * .5, y - r2 * .95), (x, y - r2 - r1 * .34), (x + r1 * .5, y - r2 * .95), (x + r1 * 1.28, b + 3)]; Q = np.random.default_rng(11 + len(name) + i); e = np.zeros(W); xx = 0
            while xx < W: n_ = int(Q.integers(4, 13)); i_ = np.arange(xx, min(W, xx + n_)); e[i_] = Q.uniform(5, 13) * (1 - np.abs((i_ - xx) / (n_ - 1) - .5) / .8); xx += n_
            e = np.round(b + 4 + e)[None]
            s.put((np.abs(s.xx - x) < r1 * .98) & (s.yy >= b + 2) & (s.yy < e + 4) & m, 0); roof = s.M(P) | ((s.yy >= b + 2) & (s.yy < e) & (np.abs(s.xx - x) < r1 * 1.26)); s.put(roof, 3); a = (s.xx - x) / np.maximum(4, (s.yy - (y - r2 - r1 * .5)) * 1.0); s.put(roof & (a > .10), 2); s.put(roof & (a > .78), 1); s.put(roof & (a < -.72), 4)
            loc2 = s.a.copy(); R_ = np.random.default_rng(31 + len(name))
            for j, f in enumerate((.34, .66)):           # straw in thick layers, each ends in tufts of its own length
                ye = (y - r2 - r1 * .34) * (1 - f) + (b + 3) * f; rag = np.zeros(W); xx = 0
                while xx < W: n_ = int(R_.integers(5, 12)); h_ = R_.uniform(3, 8); i_ = np.arange(xx, min(W, xx + n_)); rag[i_] = h_ * (1 - np.abs((i_ - xx) / (n_ - 1) - .6) / .6); xx += n_
                rag = np.round(rag)[None]; z = roof & (s.yy > ye + rag) & (s.yy <= ye + rag + 3); s.a[z] = np.maximum(1, loc2[z] - 1); z = roof & (s.yy > ye + rag) & (s.yy <= ye + rag + 1); s.a[z] = 1; z = roof & (s.yy <= ye + rag) & (s.yy > ye + rag - 3) & (rag > 3) & (a < .1); s.a[z] = np.minimum(5, loc2[z] + 1)
            for v in np.arange(-1.2, 1.25, .19): w_ = (v * 7.3) % 1; f0 = .15 + .6 * w_; ya = (y - r2 - r1 * .34) * (1 - f0) + b * f0; yb = ya + 9 + 8 * w_; k0 = r1 * 1.28 / (r2 * .55 + r1 * .34); line([(x + v * (ya - y + r2 + r1 * .34) * k0 * .8, ya), (x + v * (yb - y + r2 + r1 * .34) * k0 * .8, yb)], 1 if v > .1 else 2, 1, roof)
            if k == 'torn':                              # the roof fell in: two rafters, the sky, and a door nobody hangs again
                hole = s.M([(x + r1 * .16, y - r2 * 1.0), (x + r1 * .34, y - r2 * .86), (x + r1 * .30, y - r2 * .72), (x + r1 * .62, y - r2 * .66), (x + r1 * .74, y - r2 * .52), (x + r1 * .5, y - r2 * .40), (x + r1 * .2, y - r2 * .46), (x + r1 * .06, y - r2 * .68)]) & roof; s.a[hole] = -1; s.put(s.move(hole, 0, 2) & roof & ~hole, 0); s.put(s.move(hole, -1, -1) & roof & ~hole, 0); line([(x + r1 * .1, y - r2 * 1.0), (x + r1 * .66, y - r2 * .44)], 1, 3, hole); line([(x + r1 * .5, y - r2 * .86), (x + r1 * .3, y - r2 * .40)], 1, 2, hole)
                gap = s.M([(x + r1 * .46, y + r2 * .02), (x + r1 * 1.1, y - r2 * .1), (x + r1 * 1.1, y + r2 * .42), (x + r1 * .74, y + r2 * .36), (x + r1 * .6, y + r2 * .2)]) & m; s.a[gap] = -1; [line([(x + v * r1, y - r2 * .1), (x + v * r1 * .96, y + r2 * .46)], 1, 2, gap) for v in (.64, .84)]; s.put(s.move(gap, -2, 0) & m & ~gap, 0)
                hole2 = s.M([(x - r1 * .78, y - r2 * .62), (x - r1 * .5, y - r2 * .7), (x - r1 * .46, y - r2 * .5), (x - r1 * .7, y - r2 * .48)]) & roof; s.put(hole2, 0)
            for a_, b_ in zip(P, P[1:]): line([(a_[0], a_[1] + 1), (b_[0], b_[1] + 1)], 5, 1, s.a >= 0); line([a_, b_], 6, 1, s.a >= 0)
        d = np.hypot(s.xx - x, s.yy - dy); s.put(d < dr + 3, 1); s.put((d < dr + 3) & (d >= dr + .8) & (s.xx < x + (s.yy - dy) * .4), 4); [s.put((d < dr + 3) & (d >= dr + .8) & (np.abs(np.arctan2(s.yy - dy, s.xx - x) - g) < .09), 1) for g in np.arange(-2.9, 3, .62)]; hole = d < dr + .8; s.put(hole, 0)
        if kind == 'torn':                               # he looks right through: the back wall, its laths, and the sky where it fell out
            s.put(hole, 2); [s.put(hole & (s.yy == int(dy + v) + (s.xx // 9) % 2), 1) for v in (-9, -1, 7)]; g = s.M([(x - 2, dy - 20), (x + 20, dy - 20), (x + 20, dy + 4), (x + 9, dy + 1), (x + 5, dy - 5), (x - 1, dy - 7)]) & hole; s.a[g] = -1; s.put(s.move(g, -1, 1) & hole & ~g, 1); line([(x + 7, dy - 15), (x + 7, dy + 2)], 1, 2, g)
        elif lit:                                        # somebody is awake. He does not look out, he looks down
            s.put(hole, 10); s.put(hole & (s.yy < dy + 3) & (np.abs(s.xx - x + 2) < dr * .8), 11); s.put(s.O(x + 4, dy + 12, 7, 11) & hole, 1); s.oval(x + 2, dy + 1, 4, 4, 1, hole); s.poly([(x - 1, dy + 1), (x - 5, dy + 6), (x + 1, dy + 4)], 1, hole); s.put(hole & (np.abs(s.xx - x - 8) < 1), 2)
        elif kind == 'wicker' and i == 0:                # mourning: the door is hung with cloth
            c = s.poly([(x - dr, dy - 8), (x + dr, dy - 8), (x + dr - 3, up), (x + 5, up), (x + 2, dy + 4), (x - 1, up), (x - dr + 2, up)], 7, (d < dr + 1)); [s.put(c & (s.xx == int(x + v)), 1) for v in (-9, -4, 6, 10)]; [s.put(c & (s.xx == int(x + v)), 8) for v in (-11, -6, 4)]; s.put((np.abs(s.xx - x) < dr + 2) & (np.abs(s.yy - dy + 8) < 1), 5)
        elif k == 'clay':                                # shut, and boards across
            s.put(hole, 2); [s.put(hole & (s.xx == int(x + v)), 1) for v in (-8, -2, 4, 10)]
            for p, q, c in (((x - dr, dy - 6), (x + dr, dy + 3), 4), ((x - dr, dy + 8), (x + dr, dy - 4), 3)): k_ = s.mask(lambda d_, X: d_.line(X([p, q]), fill=1, width=4)) & hole; s.put(s.move(k_, 0, 1) & hole, 0); s.put(k_, c); s.rim(k_, 0, 1, 5)
    # the deck: heavy boards, the walking edge where it was
    a, b = mid - wide // 2, mid + wide // 2; x = a
    while x < b: l = int(min(r.integers(10, 17), b - x)); m = (s.xx >= x) & (s.xx < x + l - 1) & (s.yy >= up) & (s.yy < up + 7); s.put(m, int(r.choice((3, 4, 3)))); s.put(m & (s.yy == up), 6); s.put(m & (s.yy == up + 1), 5); s.put(m & (s.yy > up + 4), 2); s.put((s.xx == x + l - 1) & (s.yy >= up + 1) & (s.yy < up + 7) & (x + l - 1 < b), 0); s.put((s.xx == x + l - 1) & (s.yy == up) & (x + l - 1 < b), 5); x += l
    m = (s.xx >= a + 3) & (s.xx < b - 3) & (s.yy >= up + 7) & (s.yy < up + 11); s.put(m, 1); s.put(m & (s.yy == up + 7), 0); s.put(m & (s.yy == up + 8), 2)
    for u in range(a + 10, b - 4, 34): m = (np.abs(s.xx - u) < 3) & (s.yy >= up + 1) & (s.yy < up + 12); s.put(m, 4); s.put(m & ((s.yy - up) % 3 == 0), 1); s.put(m & (s.xx == u + 2), 2)
    for x in (a + 3, b - 4):
        if kind == 'torn' and x > mid: continue
        m = (s.xx >= x - 1) & (s.xx < x + 2) & (s.yy >= up - 15) & (s.yy < up); s.put(m, 1); s.put(m & (s.xx == x - 1), 3)
    if lit: s.put((s.yy == up) & (np.abs(s.xx - mid) < 22), 11); s.put((s.yy == up + 1) & (np.abs(s.xx - mid) < 16), 10)
    if name == 'house_wicker': c = s.poly([(a + 16, up + 9), (a + 31, up + 9), (a + 30, up + 40), (a + 27, up + 50), (a + 24, up + 43), (a + 20, up + 52), (a + 17, up + 38)], 7); s.put(c & (s.xx == a + 21), 0); s.put(c & (s.xx == a + 18), 8); s.put(c & (s.xx == a + 27), 0)
    if name == 'house_clay': [line([(b - 24 + j * 4, up + 11), (b - 24 + j * 4, up + 22 + 5 * (j % 2))], 1) for j in range(3)]; s.oval(b - 20, up + 30, 5, 6, 1); s.oval(b - 21, up + 29, 2, 3, 3)
    if name == 'house_torn': line([(b - 12, up + 10), (b - 6, up + 34)], 1, 3); line([(b - 12, up + 10), (b - 7, up + 33)], 3)
    s.clean(3, 1); lift(s, name, up, xs, rx, ry, a, b); s.save(f'{OUT}/{name}.png')
def lift(s, name, up, xs, rx, ry, a, b):                 # where he walks, the evening comes back off the deck: every colour one step lighter and calmer, so that his cloak stands out (measured by outline.py)
    old = s.a.copy(); swap = lambda m, t: [s.a.__setitem__(m & (old == k), v) for k, v in t.items()]; low = (s.yy < up) & (old >= 0)
    for i, x in enumerate(xs):
        r1, r2 = (rx, ry) if i == 0 else (rx * .86, ry * .9); y = up + 14 - r2 * .55; u = (s.xx - x) / r1; body = low & (np.abs(u) < 1.02); d = np.hypot(s.xx - x, s.yy - y - r2 * .10); door = body & (d < r1 * .33 + 3)
        if name == 'house_clay' or i: w = body & (s.yy > y - .40 * r2 + 3 * (1 - u ** 2)); swap(w & (s.yy > y - .40 * r2 + 34 * np.clip(u - .7, 0, 1)), {0: 12, 1: 12}); swap(w, {12: 13}); swap(w & door, {0: 2, 1: 2, 2: 3, 3: 4})
        else:
            w = body & (s.yy > up - 36); eave = (old == 0) & (s.yy < up - 24) & ~door; straw = (old > 0) & (s.yy < up - 24); eave &= s.move(straw, 0, 1) | s.move(straw, 0, 2); swap(w & ~eave, {0: 2, 1: 2, 2: 3}); swap(w & eave, {0: 1})
            if name == 'house_lit': lamp = door & (d < r1 * .33 + .8); s.a[lamp] = old[lamp]
            if name in ('house_wicker', 'market'): swap(door, {0: 1, 1: 7, 7: 8}); k = door & (s.yy < up - 20) & (old == 0); s.a[k] = 1
    s.a[low & (s.yy >= up - 15) & (old == 1) & ((s.xx < a + 6) | (s.xx > b - 7))] = 2          # the two posts
def houses(): house('house_wicker', 'wicker', 45, 58, 128); house('house_lit', 'wicker', 45, 58, 128, lit=True); house('house_clay', 'clay', 42, 50, 112); house('house_torn', 'torn', 44, 56, 120)
def market(): house('market', 'wicker', 44, 56, 272, two=True)
# THE SMALL THINGS: same sizes, same points to hang by and to stand on
def P_(w, h): return Dots(w, h, HOUSE, None, False)
def keep(s, n, least=3): s.clean(least, 1); s.save(f'{OUT}/{n}.png')
def coil(s, m, x, y0, y1, w, lit=5):                     # the same laid straw as the houses
    u = (s.xx + .5 - x) / w; s.put(m, 3); s.put(m & (u < -.3), 4); s.put(m & (u > .4), 2); loc = s.a.copy()
    for j, y in enumerate(range(y0, y1, 5)): v = s.yy - y - np.round(2 * (1 - u * u)); s.put(m & (v == 0), 1); k = m & (v == 1) & (u < .2); s.a[k] = np.minimum(lit, loc[k] + 1); k = m & (v > 1) & (v < 5) & (np.floor((s.xx + v * 1.3 + j * 5) % 9) < 1); s.a[k] = np.maximum(1, loc[k] - 1)
def props():
    # washing: nobody is glad here. Two mourning cloths, two worn blankets, a shirt without an owner
    s = P_(162, 52); ln = [(i * 4, 3 + 14 * np.sin(np.pi * i / 40.)) for i in range(41)]; Y = lambda x: 3 + 14 * np.sin(np.pi * x / 160.)
    def sheet(x, w, h, c, d, l, rag, holes=()):
        m = s.poly([(x, Y(x)), (x + w, Y(x + w)), (x + w - 1, Y(x + w) + h * .8)] + [(x + w - 1 - (w - 2) * k / 6, Y(x) + h - rag * (k % 2) - (k * 5 % 3)) for k in range(1, 6)] + [(x + 1, Y(x) + h * .86)], c)
        for k in range(3, w, 7): q = m & (s.xx == x + k + (s.yy - int(Y(x))) // 14); s.put(q, d); s.put(s.move(q, 1, 0) & m, d if k % 2 else l)
        s.put(m & (s.yy < Y(x) + 2), l)
        for a, b in holes: s.a[s.O(x + a, Y(x) + b, 2.5, 3)] = -1
        for a in (1, w - 2): s.put((np.abs(s.xx - x - a) < 1) & (np.abs(s.yy - int(Y(x + a))) < 2), 6)
    sheet(18, 17, 30, 1, 0, 7, 5); sheet(42, 24, 20, 3, 2, 4, 2, ((16, 11),)); sheet(74, 11, 31, 1, 0, 7, 7); sheet(118, 21, 24, 2, 1, 3, 3, ((7, 15),))
    x, y = 99, Y(99); m = s.poly([(x - 9, y), (x - 11, y + 13), (x - 7, y + 14), (x - 5, y + 7), (x - 5, y + 22), (x + 5, y + 23), (x + 5, y + 7), (x + 8, y + 14), (x + 11, y + 12), (x + 8, y)], 9); s.put(m & (s.xx > x + 1), 4); s.line([(x - 2, y + 4), (x - 3, y + 21)], 4); s.line(ln, 0); keep(s, 'washing')
    def bowl(s, x, y, w, h):                             # a shallow basket; y: the row he stands on
        m = s.M([(x - w / 2, y + 3), (x + w / 2, y + 3), (x + w / 2 - 7, y + h - 3), (x + w / 2 - 12, y + h), (x - w / 2 + 12, y + h), (x - w / 2 + 7, y + h - 3)]); coil(s, m, x, y + 2, y + h, w / 2); s.rim(m, 0, -1, 0)
        r = (s.yy >= y) & (s.yy < y + 4) & (np.abs(s.xx + .5 - x) < w / 2 + .5); s.put(r, 4); s.put(r & (s.yy == y), 6); s.put(r & (s.yy == y + 3), 1); s.put(r & (s.yy > y) & ((s.xx + s.yy) % 7 == 0), 1)
    s = P_(52, 80); [s.line([(26, 0), (a, 60)], 0) for a in (3, 49)]; bowl(s, 26, 60, 49, 16); [s.line([(a, 75), (a + 1, 79)], 1) for a in (17, 25, 32)]; s.put((s.xx >= 37) & (s.xx < 42) & (s.yy >= 64) & (s.yy < 72), 7); s.put((s.xx == 38) & (s.yy >= 64) & (s.yy < 71), 8); keep(s, 'tray')
    s = P_(40, 22); bowl(s, 20, 2, 39, 20); keep(s, 'basket_open')
    s = P_(40, 30); [s.line([(19.5, 0), (a, 29)], 0) for a in (2, 37)]; s.put((np.abs(s.xx - 19.5) < 2) & (s.yy < 3), 2); keep(s, 'basket_hooks')
    # bell: green with age, split, and its tongue tied up in black cloth
    s = P_(25, 94); L = 70; s.line([(12, 0), (12, L)], 0); m = s.poly([(8, L), (16, L), (18, L + 11), (22, L + 18), (2, L + 18), (6, L + 11)], 3); s.put(m & (s.xx < 10), 4); s.put(m & (s.xx < 8) & (s.yy < L + 15), 5); s.put(m & (s.xx > 15), 2); s.put(m & (s.yy == L + 15), 1); s.put(m & (s.yy == L + 4), 1); s.line([(15, L + 18), (14, L + 12), (16, L + 8)], 0, 1, m); s.put((np.abs(s.xx - 12) < 3) & (s.yy >= L + 18) & (s.yy < L + 21), 7); s.put((s.xx == 11) & (s.yy >= L + 18) & (s.yy < L + 20), 8); s.put((s.yy < L) & (s.yy >= L - 3) & (np.abs(s.xx - 12) < 3), 1); keep(s, 'bell')
    # near_dark: black, close to the eye. A nest with its tube, a cage with one in it, and somebody sewn into a cloth
    s = P_(112, 226); k = 0; s.line([(14, 0), (16, 138)], k, 3); s.put(s.M(sp([(15, 132), (6, 146), (1, 164), (4, 180), (14, 188), (26, 184), (33, 170), (31, 156), (21, 140), (18, 132)], 8, True)), k); s.poly(sp([(20, 176), (23, 192), (22, 206), (32, 206), (34, 190), (33, 166)], 8, True), k); [s.line([(x, y), (x + a, y + b)], k) for x, y, a, b in ((4, 178, -3, 9), (9, 184, -1, 12), (14, 186, 2, 9), (3, 152, -3, 3), (30, 152, 5, 3), (24, 205, -1, 8), (30, 205, 1, 6))]
    s.line([(60, 0), (58, 84)], k, 2); x, y = 58, 82; s.line(sp([(x - 15, y + 20), (x - 11, y + 7), (x, y), (x + 11, y + 7), (x + 15, y + 20)], 6), k, 2); s.put((np.abs(s.xx - x) < 17) & ((np.abs(s.yy - y - 20) < 2) | (np.abs(s.yy - y - 47) < 2)), k); [s.put((s.xx == x + a) & (s.yy >= y + 6 + abs(a) * .6) & (s.yy < y + 47), k) for a in (-15, -14, -8, -2, 4, 10, 14)]; s.put(s.O(x - 1, y + 38, 8, 8), k); s.put(s.O(x - 6, y + 29, 5, 5), k); s.poly([(x - 9, y + 27), (x - 17, y + 35), (x - 7, y + 33)], k); s.line([(x + 5, y + 42), (x + 16, y + 55)], k, 2)
    s.line([(88, 0), (88, 150)], k, 4); s.put(s.M(sp([(86, 146), (80, 158), (79, 170), (82, 184), (84, 200), (88, 216), (93, 220), (97, 206), (100, 188), (101, 172), (98, 158), (91, 146)], 8, True)), k); s.poly([(81, 166), (74, 176), (70, 188), (80, 178)], k); [s.a.__setitem__(s.S(sp(p, 6), 1.), -1) for p in ([(81, 174), (90, 178), (100, 173)], [(83, 190), (91, 194), (99, 189)], [(86, 205), (92, 208), (96, 205)])]; s.line([(92, 218), (91, 225)], k); s.save(f'{OUT}/near_dark.png')
if __name__ == '__main__': os.makedirs(OUT, exist_ok=True); [globals()[n]() for n in sys.argv[1:] or ('back0', 'back1', 'back2', 'houses', 'market', 'props')]
