# The first enemy: a carrion bird, low and thin. One thing is wrong with it: the neck is too long. It hangs down and creeps ahead of the
# bird over the ground, so its face is at the height of yours while the body still stands behind it, higher than a door.
from bones import *
W, H, GY = 1500, 1010, 930

def xf(pts, o, a, k=1.):                          # a head drawn lying flat, put where the neck ends
    ca, sa = np.cos(a), np.sin(a); return [(o[0] + k * (p[0] * ca - p[1] * sa), o[1] + k * (p[0] * sa + p[1] * ca), *[v * k for v in p[2:3]], *p[3:]) for p in pts]

def head(c, o, a, k=1., z=40):
    X = lambda p: xf(p, o, a, k); D = lambda x, y: X([(x, y)])[0]
    c.tube(X([(4, 0, 30, z), (-28, -8, 37, z), (-62, -8, 33, z), (-88, 0, 26, z)]), 'skin', k=10)
    c.tube(X([(-22, 20, 17, z + 6), (-58, 21, 15, z + 6), (-92, 19, 10, z + 4)]), 'skin', k=7)
    c.tube(X([(-60, 30, 11, z), (-118, 32, 10, z), (-176, 31, 7.5, z), (-214, 28, 3, z)]), 'bone', k=3, p=1.6, rough=.9)
    c.tube(X([(-84, 0, 27, z + 2), (-128, 0, 25, z + 3), (-176, 4, 20.5, z + 3), (-212, 13, 13.5, z + 3), (-234, 30, 7, z + 3), (-238, 47, 1.8, z + 3)]), 'bone', k=3, p=1.5, rough=.9)
    c.tube(X([(-86, -4, 25, z + 8), (-108, -3, 24.5, z + 8)]), 'skin', k=4)
    c.tube(X([(-34, -32, 6, z + 22), (-58, -29, 9.5, z + 29), (-82, -19, 8.5, z + 28), (-98, -7, 4, z + 22)]), 'skin', k=6)    # the ridge of bone over the eye
    pit(c, *D(-66, -11), 15 * k, 10 * k, 15 * k, a - .15); pit(c, *D(-14, 9), 8 * k, 5 * k, 14 * k, a + .5); pit(c, *D(-107, -5), 8 * k, 2.8 * k, 12 * k, a + .9); pit(c, *D(-40, 8), 16 * k, 9 * k, 7 * k, a)
    c.groove(X([(-50, 27), (-90, 24), (-134, 24), (-178, 25), (-216, 32)]), 2.4 * k, 9 * k, shade=.9, ends=(.4, .2)); c.groove(X([(-121, -24), (-126, -6), (-122, 14)]), 2 * k, 5 * k, shade=.4)
    for x, y, l in [(-136, -17, 26), (-150, -6, 42), (-178, -8, 24), (-196, 4, 20), (-140, 8, 18)]: c.groove(X([(x, y), (x - l * .5, y + 3), (x - l, y + 8)]), 1.2 * k, 2.2 * k, shade=.25)
    c.groove(X([(-226, 14), (-221, 22), (-224, 30)]), 1.6 * k, 5 * k, shade=.5)                                         # a chip out of the hook
    for i in range(3): c.groove(X([(-46 + i * 3, 0 + i * 5), (-64, 5 + i * 5), (-84, -1 + i * 6)]), 1.5 * k, 2.6 * k, shade=.3)                 # bags under the eye
    for x, y, u, v in [(-30, -30, -8, -14), (-16, -26, -2, -8), (-6, 14, 10, 24)]: c.groove(X([(x, y), ((x + u) / 2 + 4, (y + v) / 2), (u, v)]), 1.5 * k, 2.4 * k, shade=.25)
    return D

# Each part on a sheet of its own (far feathers, far leg, body with neck and head, near leg, wing), so that move.py can bend them.
def draw(split=False):
    P = F = B = N = P0 = Paint(W, H, 7)
    if split: F, B, N, P = (Paint(W, H, 7) for _ in range(4))
    ha, hk, ho = .10, 1.12, (330, 806)
    f = Clay(W, H, 11); leg(f, (980, 500), (1106, 668), (1150, 908), 1.0, -1, 104, 30, up=.75, seed=4); f.light(key=.5, amb=.05); f.painted(); f.lines(); F.clay(f, .55); P0.take(f.lit)
    group(P0, [(1120, 505), (1180, 545)], 7, (250, 200), 30, (.40, .78), 21, own=.12, wob=.04, broke=.5, **FLIGHT)
    c = Clay(W, H, 5)
    c.tube([(742, 392, 88), (830, 368, 116), (940, 392, 108), (1050, 452, 78), (1150, 512, 42), (1206, 546, 20)], 'skin', k=14, flow='around')
    c.tube([(716, 430, 50, 6), (770, 470, 62, 6), (860, 482, 56, 4), (960, 486, 40, 0)], 'skin', k=30); c.tube([(686, 440, 10, 44), (742, 512, 13, 48), (846, 534, 11, 42), (950, 516, 6, 30)], 'skin', k=30)
    for i in range(9):
        x = 782 + i * 34; y = 372 + i * 12; h = 128 - abs(i - 3) * 10
        c.groove([(x, y - 20), (x + 20, y + h * .35), (x + 14, y + h * .75), (x - 14, y + h)], 5.5, -8, lip=0, ends=(.3, .3)); c.groove([(x + 17, y - 16), (x + 37, y + h * .36), (x + 31, y + h * .74), (x + 4, y + h * .97)], 5, 9, shade=.45)
    # the neck is a chain of bones with thin skin over it, not a hose: thick at every joint, thin between, and it bends at the joints
    J = [(752, 372, 66, 8), (690, 404, 50, 14), (636, 452, 42, 20), (596, 512, 37, 26), (578, 578, 34, 30), (570, 644, 33, 34), (546, 704, 34, 38), (500, 750, 35, 42), (446, 776, 33, 44), (394, 788, 31, 44), (345, 800, 31, 42)]
    pts = []
    for a, b in zip(J[:-1], J[1:]): pts += [a, tuple((np.array(a) + np.array(b)) / 2 * np.array([1, 1, .90, 1]))]
    n = c.tube(pts + [J[-1]], 'skin', k=20)
    for i, j in enumerate(J[1:-1]):
        a, b = np.array(J[i][:2]), np.array(J[i + 2][:2]); d = (b - a) / np.hypot(*(b - a)); nr = np.array([d[1], -d[0]]); nr = -nr if nr[0] > 0 else nr
        m = np.array(j[:2]) + nr * j[2] * .52; c.tube([(*(m - d * 16), 7, j[3] + j[2] * .30), (*(m + nr * 1), 9, j[3] + j[2] * .34), (*(m + d * 14), 6, j[3] + j[2] * .30)], 'skin', k=22)
        q = np.array(j[:2]) - nr * j[2] * .25; c.groove([q - d * 20 + nr * 6, q, q + d * 22 + nr * 5], 2.6, 2.6, shade=.15)
    for off, t0, t1, wd in [(.34, .14, .36, 3.0), (.56, .44, .62, 2.6), (.05, .70, .92, 2.4)]:      # tendons and windpipe run along it
        c.groove([at(n, t)[:2] - np.array([-(at(n, t + .02) - at(n, t - .02))[1], (at(n, t + .02) - at(n, t - .02))[0]]) / (np.hypot(*(at(n, t + .02) - at(n, t - .02))[:2]) + 1e-6) * at(n, t)[2] * off for t in np.linspace(t0, t1, 9)], wd, 4.5, shade=.3)
    c.wrinkles(n, .10, .97, 30, 2.6, 2.0, seed=6, reach=(.25, .6), jitter=.9, shade=.3)
    head(c, ho, ha, hk); c.bump(.35, 5, 2, 'skin'); c.bump(1.2, 30, 3, 'skin')
    c.light(amb=.06, bounce=.06); c.painted(); c.lines(width=3.2); B.clay(c); D = lambda x, y: xf([(x, y)], ho, ha, hk)[0]; eye(B, *D(-67, -10), 8.5, ha - .15, open=.45, iris=.55)
    g = Clay(W, H, 12); leg(g, (906, 480), (948, 700), (850, 922), 1.12, -1, 112, 34, seed=9, z=60, thigh=1.0); g.bump(.3, 5, 4, 'skin'); g.light(amb=.06); g.painted(); g.lines(width=3); N.clay(g)
    # the wing has a form of its own. It is modelled only to be lit; what one sees of it are feathers
    w = Clay(W, H, 9); w.blob([(716, 372), (760, 268), (860, 236), (980, 276), (1090, 380), (1230, 640), (1290, 900), (1150, 760), (1030, 600), (930, 500), (800, 470)], 60, 95, 'feather'); w.light(amb=.05, ao=.3, bounce=.03); P.take(w.lit, 6)
    group(P, [(920, 420), (1030, 470)], 9, (620, 500), 34, (.96, .78), 31, broke=.4, miss=.14, wob=.025, clump=.04, bend=(.03, .04), **{**FLIGHT, 'gain': (.26, .42)})
    group(P, [(832, 390), (1050, 430)], 12, (270, 240), 40, (.94, .56), 32, broke=.2, miss=.14, wob=.04, clump=.05, bend=(.03, .04), **{**FLIGHT, 'gain': (.55, .72)})
    group(P, [(812, 360), (1030, 388)], 14, (150, 140), 40, (.95, .50), 33, wob=.06, miss=.1, **{**COVERT, 'gain': 1.0}); group(P, [(800, 330), (1010, 352)], 16, 108, 36, (.95, .48), 34, wob=.08, miss=.08, **{**COVERT, 'gain': 1.15})
    group(P, [(796, 300), (980, 318)], 17, 84, 32, (.85, .42), 35, wob=.12, **{**COVERT, 'gain': 1.2}); group(P, [(786, 276), (960, 288)], 16, 76, 28, (.65, .32), 36, wob=.16, **{**COVERT, 'gain': 1.2})
    group(P, [(800, 256), (900, 244), (1040, 320), (1130, 440)], 18, 82, 24, (.15, .55, .85), 40, wob=.2, miss=.1, **{**COVERT, 'gain': 1.0, 'shade': .4})
    for j, (ln, m, l, an, gn) in enumerate([([(1010, 400), (1090, 470), (1170, 540)], 14, 120, (1.15, .72), .50), ([(1020, 360), (1100, 430), (1180, 520)], 14, 104, (1.0, .66), .72), ([(1010, 316), (1090, 392), (1170, 490)], 14, 92, (.86, .62), .9)]): group(P, ln, m, l, 27, an, 50 + j, wob=.09, miss=.05, clump=.08, broke=.06, **{**COVERT, 'gain': gn, 'shade': .8})      # the rump
    group(P, [(742, 278), (708, 352), (712, 430), (736, 470)], 26, (130, 80), 15, (.45, 1.15), 37, wob=.16, clump=.22, bend=(.05, .1), **{**LANCE, 'gain': .95}); group(P, [(754, 280), (726, 346), (722, 410)], 20, (104, 70), 13, (.45, 1.15), 38, wob=.2, clump=.25, **{**LANCE, 'gain': 1.3})
    fuzz(B, [(700, 380), (620, 440), (560, 540), (548, 640), (500, 720)], 40, 22, 5, ang=-2.8, spread=.6, tone=.6, jit=5); fuzz(B, [(345, 772), (300, 768)], 22, 15, 6, ang=-1.2, spread=.7, tone=.8, jit=7)
    return [p.finish() for p in (P0, F, B, N, P)] if split else P.finish()

def scene(im, w=W, h=H, gy=GY):
    bg = ash(w, h, light=(.25, .2)); bg = floor(bg, gy, edge=.62, thick=4.6); return lay(bg, im)

if __name__ == '__main__':
    import sys; save(scene(draw()), sys.argv[1] if len(sys.argv) > 1 else 'scavenger.png')
