# The gatekeeper. A shoebill that has stood in one place so long that it has become the gate: its flight feathers have grown down into
# the ground and stand there like bars, one is missing, ash lies on its head. The beak is worn and split from what it has struck.
from bones import *
W, H = 1100, 1010

def head(c, o, a, k=1., z=60):
    X = lambda p: xf(p, o, a, k); D = lambda x, y: X([(x, y)])[0]
    c.tube(X([(16, 4, 50, z), (-22, -8, 58, z), (-58, -4, 52, z)]), 'skin', k=14)
    c.tube(X([(-10, 38, 32, z + 4), (-52, 50, 28, z + 8), (-84, 52, 20, z + 8)]), 'skin', k=12)
    c.tube(X([(-60, 56, 24, z), (-120, 66, 25, z), (-180, 68, 20, z), (-228, 62, 10, z), (-246, 56, 3, z)]), 'rust', k=4, p=1.7, rough=.9)
    c.tube(X([(-62, 8, 46, z + 4), (-120, 10, 49, z + 8), (-182, 15, 44, z + 8), (-232, 28, 31, z + 8), (-262, 48, 16, z + 8), (-268, 76, 3, z + 8)]), 'rust', k=4, p=1.45, rough=.9)
    c.tube(X([(-30, -40, 9, z + 34), (-62, -34, 14, z + 40), (-92, -20, 11, z + 40), (-112, -4, 5, z + 34)]), 'skin', k=8)
    pit(c, *D(-70, -14), 17 * k, 11 * k, 17 * k, a - .2); pit(c, *D(-116, -8), 13 * k, 3 * k, 12 * k, a + .3)
    c.groove(X([(-46, 74), (-84, 54), (-130, 48), (-184, 52), (-232, 58), (-256, 66)]), 3.2 * k, 12 * k, shade=.9, ends=(.5, .2))
    for x, y, u, v, w in [(-108, -34, -150, -22, 2), (-140, -8, -206, 6, 2.6), (-176, 24, -230, 34, 1.8), (-120, 24, -160, 32, 1.6), (-196, -14, -226, 8, 2.2), (-150, 40, -166, 14, 2.4)]: c.groove(X([(x, y), ((x + u) / 2, (y + v) / 2 + 4), (u, v)]), w * k, 6 * k, shade=.55)
    for x, y, d in [(-150, 58, 9), (-206, 60, 12), (-238, 64, 8), (-92, 62, 7)]: c.groove(X([(x, y + 8), (x + 3, y - 8)]), d * .55 * k, 13 * k, shade=.7, ends=(1, 0))    # pieces broken out of the edge
    for i in range(4): c.groove(X([(-40 + i * 4, 6 + i * 7), (-66, 12 + i * 7), (-92, 6 + i * 8)]), 1.8 * k, 3.4 * k, shade=.35)
    for x, y, u, v in [(-34, -44, -6, -20), (-10, -52, 14, -28), (4, 20, 30, 44), (-20, 26, 6, 58), (24, -20, 44, 6)]: c.groove(X([(x, y), ((x + u) / 2 + 5, (y + v) / 2), (u, v)]), 2 * k, 3.6 * k, shade=.3)
    return D

def draw():
    P = Paint(W, H, 17); ho, ha, hk = (374, 168), -.86, .72; r = rng(6)
    # the far row of bars, a leg behind the leg
    for i, (x, t) in enumerate([(908, .13), (862, .11), (808, .12), (758, .11), (634, .11), (590, .12)]): P.feather(x, 430, 1.55 + r.normal(0, .008), 512, 20, bend=.01, seed=90 + i, own=t, **{**FLIGHT, 'full': .96, 'split': 1, 'shade': 0})
    f = Clay(W, H, 21); leg(f, (520, 590), (572, 768), (486, 900), 1.6, -1, 92, 30, seed=4); f.light(key=.36, amb=.04); f.painted(); f.lines(); P.clay(f, .36)
    c = Clay(W, H, 15)
    c.tube([(560, 300, 158), (596, 400, 170), (600, 490, 130), (590, 560, 70)], 'skin', k=20, flow='around'); c.tube([(690, 220, 108), (580, 184, 122), (480, 170, 96), (404, 176, 60)], 'skin', k=24, z=10)
    n = c.tube([(560, 200, 96, 14), (470, 184, 82, 20), (396, 182, 54, 26)], 'skin', k=20); c.wrinkles(n, .1, .98, 17, 3.6, 2.3, seed=3, reach=(.35, .9), jitter=.7, shade=.35)
    head(c, ho, ha, hk); c.bump(.4, 5, 2, 'skin'); c.bump(1.6, 34, 3, 'skin'); c.bump(.9, 18, 5, 'rust'); c.bump(.3, 3.5, 6, 'rust')
    c.light(amb=.05, bounce=.05, back=.12); c.painted(); dust(c, .10); c.lines(width=3.4); P.clay(c); D = lambda x, y: xf([(x, y)], ho, ha, hk)[0]; eye(P, *D(-73, -8), 6.6, ha - .1, open=.5, iris=.85, glint=1.)
    g = Clay(W, H, 22); leg(g, (520, 540), (556, 742), (420, 918), 1.95, -1, 90, 28, seed=9, z=60, thigh=1.35); g.bump(.5, 6, 4, 'skin'); g.light(amb=.05, back=.1); g.painted(); g.lines(width=3.4); P.clay(g, .95)
    w = Clay(W, H, 19); w.blob([(470, 280), (560, 140), (720, 136), (850, 250), (910, 430), (950, 700), (950, 960), (600, 960), (590, 700), (520, 560), (460, 420)], 90, 130, 'feather'); w.light(amb=.07, ao=.3, bounce=.02, back=.35); P.take(w.lit, 9)
    # the near bars. Between the sixth and the seventh one is gone, and that is the way through him
    for i, (x, gn) in enumerate([(924, .42), (892, .5), (860, .44), (826, .56), (792, .5), (758, .6), (652, .74), (620, .62)]): P.feather(x - 8 + r.normal(0, 2), 420 + r.normal(0, 12), 1.555 + r.normal(0, .008), 522 + r.normal(0, 7), 25, bend=.012, seed=60 + i, **{**FLIGHT, 'full': .96, 'gain': gn, 'shade': .4, 'edge': .20, 'split': 2, 'lose': .2, 'streak': .02})
    # the mantle: big at the bottom, small and torn at the top, and nowhere a tidy row. Two bare places where he has rubbed it off
    for j, (y0, n1, l1, w1, gn) in enumerate([(414, 15, 160, 32, .72), (372, 17, 136, 36, .84), (330, 17, 122, 34, .98), (292, 19, 104, 34, 1.06), (256, 19, 100, 30, 1.12), (222, 21, 82, 30, 1.12), (192, 20, 80, 25, 1.05), (164, 19, 64, 23, 1.0), (138, 17, 60, 19, .95), (116, 14, 48, 17, .9)]):
        dx = max(0, 240 - y0) * .55; group(P, [(886 - dx - (y0 < 330) * (330 - y0) * .22, y0 - 26), (740, y0 - 44 * (y0 < 200)), (540 + dx * .25 - (y0 > 300) * 10, y0 + 12)], n1, (l1, l1 * 1.15, l1 * .85), (w1, w1 * 1.1, w1 * .7), (1.30 - .0026 * max(0, 330 - y0), 1.62), 230 + j, broke=.1 if j == 0 else .06, wob=.07 + j * .016, clump=.10, miss=.07, **{**(FLIGHT if j == 0 else COVERT), 'gain': (gn * .72, gn, gn), 'shade': .9, 'fray': .015 if j == 0 else .045})
    # the breast: long and matted, down to the knee
    for j, (ln, n1, l1, gn) in enumerate([([(486, 600), (540, 640), (600, 640)], 15, 110, .34), ([(446, 540), (510, 600), (590, 606)], 19, 118, .48), ([(420, 460), (478, 530), (560, 556)], 22, 122, .66), ([(410, 390), (456, 450), (530, 476)], 23, 118, .86), ([(414, 320), (450, 366), (520, 386)], 23, 106, 1.02), ([(430, 262), (466, 296), (530, 290)], 22, 92, 1.12)]): group(P, ln, n1, l1, 13, (1.92 - .04 * j, 1.5), 141 + j, wob=.11, clump=.18, miss=.05, **{**LANCE, 'gain': gn})
    fuzz(P, [(380, 118), (420, 100), (500, 96)], 50, 18, 6, ang=-.6, spread=.6, tone=.8, jit=7, width=1.)
    return P.finish(tear=1.0)

if __name__ == '__main__':
    import sys; save(scene(draw(), W, H), sys.argv[1] if len(sys.argv) > 1 else 'gatekeeper.png')
