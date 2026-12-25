# The king: an old magpie who is afraid of the dark. He has bent the bars of a cage into a throne and does not see that he sits in it.
# Bald, thin, drawn together round the last little flame; three tall feathers are what is left of the crown he was born with.
from bones import *
W, H = 1100, 1010

def head(c, o, a, k=1., z=60):
    X = lambda p: xf(p, o, a, k); D = lambda x, y: X([(x, y)])[0]
    c.tube(X([(4, 4, 40, z), (-30, -4, 45, z), (-62, 0, 36, z)]), 'skin', k=12); c.tube(X([(-14, 26, 20, z + 5), (-50, 26, 17, z + 5), (-78, 24, 11, z + 4)]), 'skin', k=8)
    c.tube(X([(-52, 30, 11, z), (-112, 34, 10, z), (-160, 32, 6, z), (-182, 29, 2, z)]), 'iron', k=3, p=1.6, rough=.8)
    c.tube(X([(-62, 6, 27, z + 3), (-104, 7, 24, z + 4), (-146, 13, 17, z + 4), (-180, 25, 8, z + 4), (-192, 37, 1.8, z + 4)]), 'iron', k=3, p=1.5, rough=.8)
    c.tube(X([(-20, -32, 6, z + 26), (-46, -29, 9, z + 32), (-68, -17, 7.5, z + 32), (-84, -6, 4, z + 26)]), 'skin', k=6)
    pit(c, *D(-52, -10), 15 * k, 11 * k, 14 * k, a - .1); pit(c, *D(-2, 10), 8 * k, 6 * k, 13 * k, a + .4); pit(c, *D(-88, 0), 8 * k, 3 * k, 9 * k, a + .3)
    c.groove(X([(-38, 33), (-74, 25), (-116, 25), (-158, 27), (-186, 34)]), 2.4 * k, 8 * k, shade=.9, ends=(.5, .2))
    for i in range(4): c.groove(X([(-30 + i * 3, 2 + i * 5), (-50, 8 + i * 5), (-72, 2 + i * 6)]), 1.5 * k, 2.8 * k, shade=.35)
    for x, y, u, v in [(-16, -34, 8, -16), (-2, -34, 22, -14), (-34, -40, -20, -26), (0, 24, 18, 40), (-26, 38, -4, 52)]: c.groove(X([(x, y), ((x + u) / 2 + 4, (y + v) / 2), (u, v)]), 1.7 * k, 2.8 * k, shade=.3)
    for x, y, l in [(-104, -10, 26), (-124, 0, 30), (-150, 6, 18)]: c.groove(X([(x, y), (x - l * .5, y + 3), (x - l, y + 9)]), 1.2 * k, 2.4 * k, shade=.3)
    return D

def cage(xb, top, cut=None, cx=600, lean=0.):     # one bar of the great cage that stands round him
    f = lambda h: (1 + .07 * np.sin(h * 2.6)) * (1 - max(0, h - .45) ** 2.1 * 2.9); hs = np.linspace(0, cut or 1.0, 9); return [(cx + (xb - cx) * f(h) + lean * h * h * 60, lerp(930, top, h)) for h in hs]

def draw():
    P = Paint(W, H, 27); ho, ha, hk = (505, 336), -.50, 1.0; r = rng(12)
    back = [(cage(x, -40, k, lean=l), 4.6 + q, 0) for x, k, l, q in [(214, .52, -.6, 0), (300, None, 0, .6), (404, None, 0, 0), (520, None, 0, .8), (650, None, 0, 0), (768, None, 0, .7), (872, None, 0, 0), (956, .80, .9, .8), (1000, None, 0, .2)]]
    ring = lambda y, a, b, d: [(x, y + d * np.sqrt(max(0, 1 - ((x - 600) / 420) ** 2))) for x in np.linspace(a, b, 11)]
    sticks(P, back + [(ring(296, 250, 972, -16), 5, 1), (ring(612, 262, 1024, -20), 5.4, 1)], 31, .46)
    # tail: long and dark, down over the back of the nest
    group(P, [(676, 640), (716, 640)], 7, (360, 270), 32, (.78, 1.02), 21, broke=.25, wob=.03, own=.12, **{**FLIGHT, 'edge': .12})
    # the nest: every bar he ever tore out, pushed under himself. Back rim, then the bird, then the front rim
    def heap(n, y0, y1, half, seed, L, z=0):
        q = rng(seed); out = []
        for i in range(n):
            h = q.random() ** .8; y = lerp(y0, y1, h); hw = half * lerp(.80, 1.12, h); x = 600 + q.uniform(-1, 1) * hw; l = q.uniform(*L); an = q.normal(0, .20) + (x - 600) / hw * -.30; b = q.normal(0, .10); d = np.array([np.cos(an), np.sin(an)]); m = np.array([x, y]); nr = np.array([-d[1], d[0]])
            pts = [m - d * l / 2, m + nr * l * b, m + d * l / 2]; out.append((pts, q.uniform(3.6, 6.4), z + i * .9))
        return out
    spikes = [([(700, 760), (800, 640), (868, 520), (890, 430)], 5.5, 0), ([(640, 760), (776, 660), (880, 590), (950, 560)], 5, 3), ([(720, 800), (838, 700), (930, 668), (1004, 676)], 5, 6), ([(560, 770), (420, 690), (300, 640), (236, 560)], 5.2, 2), ([(520, 800), (380, 742), (262, 716), (190, 730)], 5, 5)]
    sticks(P, heap(60, 740, 900, 270, 6, (180, 340)), 36, .22); sticks(P, spikes + heap(34, 716, 800, 250, 5, (180, 340)), 32, .60)
    # the far wing is held before him like a hand round a candle
    group(P, [(560, 430), (420, 420), (330, 452)], 11, (290, 250), 40, (1.50, 1.86), 22, wob=.03, clump=.05, bend=(.10, .03), miss=.05, broke=.15, own=.10, **{**FLIGHT, 'edge': .10, 'lead': .6}); group(P, [(560, 410), (420, 404), (340, 432)], 10, (120, 100), 36, (1.5, 1.95), 23, wob=.07, own=.14, **COVERT)
    c = Clay(W, H, 25); c.tube([(590, 400, 80), (628, 490, 100), (646, 590, 104), (650, 680, 84)], 'skin', k=20, flow='around')
    n = c.tube([(622, 380, 82, 6), (580, 330, 60, 18), (540, 320, 46, 34), (508, 334, 40, 46)], 'skin', k=20); c.wrinkles(n, .15, .98, 14, 3.4, 2.1, seed=6, reach=(.4, .9), jitter=.7, shade=.35)
    c.tube([(520, 372, 15, 60), (512, 402, 13, 58), (524, 432, 7, 50)], 'skin', k=14)          # loose skin under the chin
    head(c, ho, ha, hk); c.bump(.4, 5, 2, 'skin'); c.bump(.9, 40, 3, 'skin'); c.bump(.4, 9, 3, 'iron'); c.light(amb=.06, bounce=.05, back=.12); c.painted(); c.lines(width=3.2); P.clay(c); D = lambda x, y: xf([(x, y)], ho, ha, hk)[0]; eye(P, *D(-53, -8), 9.5, ha + .1, open=.85, iris=.85, glint=1.)
    w = Clay(W, H, 19); w.blob([(520, 440), (570, 360), (660, 350), (750, 440), (800, 580), (860, 760), (740, 760), (620, 700), (540, 620), (505, 530)], 70, 100, 'feather'); w.light(amb=.07, ao=.3, bounce=.02, back=.3); P.take(w.lit, 7)
    # breast: what was white once
    group(P, [(556, 620), (610, 690)], 10, (90, 80), 20, (1.7, 1.3), 41, wob=.1, clump=.12, **{**LANCE, 'gain': .8}); group(P, [(528, 520), (570, 600), (640, 640)], 15, (110, 100), 18, (1.75, 1.25), 42, wob=.12, clump=.16, miss=.16, **{**LANCE, 'gain': 1.05}); group(P, [(520, 440), (546, 500), (610, 560)], 16, (100, 90), 17, (1.8, 1.2), 43, wob=.14, clump=.18, miss=.16, **{**LANCE, 'gain': 1.2})
    # the near wing: black, thin, holes in it
    group(P, [(640, 560), (716, 600)], 8, (330, 260), 30, (1.02, .80), 31, broke=.35, miss=.1, wob=.03, clump=.04, bend=(.05, .03), **{**FLIGHT, 'gain': (.34, .42)}); group(P, [(590, 510), (720, 540)], 10, (190, 170), 34, (1.10, .78), 32, broke=.15, miss=.14, wob=.05, clump=.06, bend=(.04, .03), **{**FLIGHT, 'gain': (.46, .56)})
    group(P, [(570, 476), (706, 490)], 12, 110, 32, (1.2, .74), 33, wob=.08, miss=.14, **{**COVERT, 'gain': .5}); group(P, [(560, 446), (690, 446)], 12, 84, 28, (1.25, .7), 34, wob=.1, miss=.1, **{**COVERT, 'gain': .55})
    group(P, [(566, 414), (676, 398)], 15, 92, 26, (1.3, .75), 35, wob=.14, miss=.08, **{**COVERT, 'gain': 1.3}); group(P, [(560, 388), (612, 356), (672, 372)], 15, 80, 22, (1.5, .7), 36, wob=.2, miss=.1, **{**LANCE, 'gain': 1.25})
    for i, (x, y, a, l, b) in enumerate([(14, -34, -.62, 150, .20), (0, -41, -1.00, 236, .16), (-16, -43, -1.36, 196, .12)]):      # three tall feathers
        p = D(x, y); e = np.array(p) + turn(a, l * .3); P.stroke([p, (np.array(p) + e) / 2, e], 4.2, .62, 1., 'feather', dry=0, ends=(1, .6), seed=i); P.feather(p[0], p[1], a, l, 22, bend=b, seed=70 + i, own=.64, broken=(.38 if i == 0 else 0), **{**FLIGHT, 'full': .5, 'tip': 1.4, 'bare': .24, 'root': .3, 'shade': .2})
    fuzz(P, [D(10, -20)[:2], D(24, 6)[:2], (560, 316)], 26, 16, 6, ang=-.6, spread=.8, tone=.7, jit=6)
    sticks(P, heap(46, 880, 936, 330, 9, (160, 330)), 35, .22); P.flame(424, 730, 19, 98, 11, lean=-.10, tongues=4); sticks(P, heap(40, 760, 920, 300, 8, (170, 360)), 33, .34); sticks(P, heap(26, 748, 890, 300, 14, (150, 330)) + [([(300, 742), (430, 728), (560, 738), (690, 730), (850, 742)], 7, 60)], 37, .72, dust_=.06)
    # one foot has come up over the rim and holds it
    g = Clay(W, H, 22)
    for q, dz in ((-24, 0), (0, 6), (25, 3)): t = g.tube([(560 + q * .5, 700, 13, 80), (548 + q, 716, 10.5, 92), (544 + q, 736, 10, 96), (549 + q, 756, 8, 92)], 'skin', k=5); g.wrinkles(t, .1, .95, 7, 1.4, 1.3, seed=int(q + 40), shade=.35); g.tube([(549 + q, 754, 6.4, 92), (556 + q, 770, 4.6, 90), (568 + q, 782, .8, 80)], 'iron', k=2, p=1.6)
    g.bump(.3, 5, 4, 'skin'); g.light(amb=.06, back=.1); g.painted(); g.lines(width=3); P.clay(g)
    # the last of the fire
    P.warm(424, 676, 150, .95, air=.30); P.warm(424, 690, 60, .5, air=.5, color='#ffb347')
    return P.finish(tear=1.0)

if __name__ == '__main__':
    import sys; save(scene(draw(), W, H), sys.argv[1] if len(sys.argv) > 1 else 'king.png')
