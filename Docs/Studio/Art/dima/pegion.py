# THE NAILED DOVE (Pegion). They nailed doves to the church doors against the ash. This one tore itself loose; the nail came with it.
#   python3 pegion.py -> Pegion.png, Pegion.json        python3 pegion.py key n -> looks/peg_n.png
import sys; from kit import *; from scavenger import look, sheet, board
W, H, OX, OY, Q = 112, 104, 56, 54, .63
INK = '0b0a10'; A, B, C, D = '260f1b', '4c1a29', '7d2c35', 'ad5a4c'      # feathers the colour of old blood
H1, H2 = 'f0e2bc', '8f7458'; N1, N2, N3 = 'b9c4c2', '6c7a83', '39404b'; EYE = 'fff3b0'; S1, S2 = '9a7c6c', '4e3436'
def wing(p, o, a1, a2, a3, d=1, z=1., fan=75, far=False, l1=10, l2=13, miss=()):
    was = p.a.copy(); p.a[:] = ''; e = at(o, a1)((l1 * z, 0)); w = at(e, a2)((l2 * z, 0)); c = (A, A) if far else (B, C)
    p.blob([o, e, w, at(w, a3 + d * fan)((10 * z, 0)), at(e, a3 + d * (fan + 18))((12 * z, 0)), at(o, a3 + d * (fan + 25))((7 * z, 0))], A if far else B)
    for i in (3, 2, 1, 0):                                  # the short ones between elbow and wrist
        q = tuple(o[k] + (e[k] - o[k]) * .5 * (i < 1) + ((e[k] - o[k]) + (w[k] - e[k]) * (i - 1) / 2.6) * (i > 0) for k in (0, 1)); t = at(q, a3 + d * (fan + 30 - i * 6), 1, 1); L = (11, 13, 16, 15)[i] * z
        p.blob([t(v) for v in ((-2, -2.6), (L * .6, -2.6), (L, 0, 1), (L * .6, 2.6), (-2, 2.6))], c[i % 2] if not far else A)
    c1, c2 = (H2, S2) if far else (H1, H2)
    for i in range(6)[::-1]:
        t = at(w, a3 + d * fan * i / 5.4); L = (28, 29, 26, 22, 21, 16)[i] * z * (.6 if i in miss else 1); v = d
        if i in miss: p.tube([t((0, 0)), t((L, 0))], 2, 1, INK if not far else A); continue
        p.blob([t(q) for q in ((-3, -1.6), (L * .5, -2), (L * .8, -1.5), (L, v * 1.6, 1), (L * .8, 1.5), (L * .5, 2), (-2, 1.6))], c[(i + 1) % 2]); far or p.line([t((3, -v * 1.2)), t((L * .6, -v * 1.6)), t((L - 2, 0))], D if i == 0 else A)
    p.tube([o, e], 4.6, 4.4, INK if not far else A); p.tube([e, w], 4.4, 4, INK if not far else A); p.tube([o, e], 2.4, 2.2, c1); p.tube([e, w, at(w, a3)((7 * z, 0))], 2.2, 1.6, c1)
    for j in (e, w): p.blob([(j[0] - 1.7, j[1]), (j[0], j[1] + 1.7), (j[0] + 1.7, j[1]), (j[0], j[1] - 1.7)], c1)
    m = p.full(); far and p.a.__setitem__(inner(m) & (p.a == A), B); p.a[~m] = was[~m]
def dove(a=0, near=(112, 78, 96), far=(84, 54, 72), nk={}, fk={}, y=0, ha=0, tail=0, claws='tuck', eye=None, gape=0., glint=False, long=1., na=-40, slide=0., hs=1.2, hd=(14, 7)):
    p = Pic(W, H, OX, OY, Q); r = rot((0, 0), a); T = lambda q: (r((q[0] * long, q[1]))[0], r((q[0] * long, q[1]))[1] + y) + tuple(q[2:])
    wing(p, T((3, 4)), *far, far=True, **fk)
    nail = lambda q: at(T((4, 1) if na < -20 else (5, -3)), a + na)((q[0] + (slide if q[0] > 8.7 else 0),) + tuple(q[1:]))
    # tail, three that are left
    for i, (l, v) in enumerate(((17, -13), (22, -2), (17, 10))): t = at(T((-9, 0)), a + 180 + v + tail); p.blob([t(q) for q in ((0, -2), (l * .6, -2.1), (l, 0, 1), (l * .6, 2), (0, 2))], (A, B, A)[i])
    b = p.blob([T(q) for q in ((-13, 1), (-6, 5), (3, 6.5), (9, 5), (11, 0), (7, -6), (0, -7.5), (-7, -4))], C); p.blob([T(q) for q in ((-14, 0), (-4, -1), (4, -4), (11, -1), (8, -8), (-2, -9), (-9, -5))], B, b); p.blob([T(q) for q in ((-12, -3), (-3, -4), (4, -7), (3, -9), (-4, -9))], A, b)
    for f, c in (((-3, -6), S2), (( 1, -7), S1)):
        o = T(f)
        if claws == 'none': continue
        if claws == 'tuck': t = at(o, a + 196); p.tube([t((0, 0)), t((6, 1))], 2, 2, c); p.line([t((6, 1)), t((9, 2))], c); p.line([t((6, 1)), t((9, 0))], c)
        else: t = at(o, a - 72 + (30 if c == S1 else 0)); p.tube([t((0, 0)), t((7, 0))], 3, 2, c); [p.line([t((6, 0)), t((10, v)), t((13, v * .9 - 2))], c) for v in (5, -1)]
    # head
    h = T(hd); p.tube([T((6, 1)), T((10, 5)), h], 8, 4, B); [p.blob([T(q) for q in v], c) for v, c in ((((4, 5), (7, 10, 1), (8, 5)), C), (((7, 4), (11, 9.5, 1), (10.5, 3)), D), (((7, 0), (13, 0, 1), (10, 4)), C), (((4, -2), (11, -4, 1), (9, 1)), B))]
    t = at(h, a + ha, hs); u = at(t((1, -1)), a + ha - gape * 34, hs)
    p.blob([u(q) for q in ((0, 0), (5, .2), (11, -.6, 1), (5, -1.8), (0, -2))], H2)
    sk = p.blob([t(q) for q in ((-4, 0), (-3, 3), (0, 4), (4, 2.8), (8, 1.4), (14, -1.2, 1), (8, -1.2), (3, -1.8), (-1, -2.6), (-3.4, -2))], H1); p.blob([t(q) for q in ((-5, -.5), (0, -1), (8, .2), (14, -1, 1), (8, -3), (-4, -4))], H2, sk)
    p.blob([t(q) for q in ((-1.6, .8), (1, 1.6), (4.4, .6, 1), (2, -1.2), (-1, -1.4))], INK); p.line([t((6.4, .9)), t((8, .5))], INK); p.tube([t((0, -1)), t((-.6, -3.4))], 2, 1.6, C)
    if eye: p.dot(*t((1, .2)), eye)
    # the nail, out through the breast
    p.blob([nail(q) for q in ((6, -2.4, 1), (17, -2), (25, 0, 1), (17, 2), (6, 2.4, 1))], N2); p.blob([nail(q) for q in ((6, 1, 1), (17, .6), (25, 0, 1), (17, 2), (6, 2.6, 1))], N1); p.blob([nail(q) for q in ((6, -2.4, 1), (13, -2.2), (17, -1.6, 1), (12, -1), (6, -1, 1))], N3)
    w0 = nail((7, 0)); p.blob([nail(q) for q in ((3, -3.2), (6, -3), (7.4, 0), (6, 3), (3, 3.2))], A)
    wing(p, T((-1, 4)), *near, **nk)
    p.blob([nail(q) for q in ((-12, -5), (-6.4, -5), (-6.4, -2.6), (-2, -2.6), (-2, 2.6), (-6.4, 2.6), (-6.4, 5), (-12, 5))], INK, sharp=True)
    p.blob([nail(q) for q in ((-8, -1.5), (-2, -1.5), (-2, 1.5), (-8, 1.5))], N3, sharp=True); p.blob([nail(q) for q in ((-10.8, -3.8), (-7.6, -3.8), (-7.6, 3.8), (-10.8, 3.8))], N1, sharp=True); p.blob([nail(q) for q in ((-9, -3.8), (-7.6, -3.8), (-7.6, 3.8), (-9, 3.8))], N2, sharp=True)
    if glint: g_ = nail((25, 0)); [p.dot(g_[0] + i / Q, g_[1] + j / Q, 'ffffff') for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (0, 2), (-2, 0), (0, -2))]
    tidy(p, 3, (EYE, 'ffffff')); outline(p, INK); solid(p, INK); return p
def fl(a, n, f, y, nz=.84, fz=.76, nd=1, fd=1, fan=75, ffan=70, **k): return dove(a, near=n, far=f, nk=dict(z=nz, miss=(1,), d=nd, fan=fan), fk=dict(z=fz, miss=(3,), d=fd, fan=ffan), y=y, **k)
MOVES = dict(fly=[lambda: fl(2, (126, 92, 106), (80, 50, 66), -2, tail=4),                       # as high as they go
        lambda: fl(0, (150, 112, 140), (52, 20, 34), 0, fan=62, ffan=60, tail=0),                       # they bite into the air
        lambda: fl(-2, (200, 196, 205), (-12, -40, -52), 3, .86, .78, 1, -1, fan=55, ffan=66, tail=-8),      # half way, the body is thrown up
        lambda: fl(0, (222, 236, 226), (-44, -62, -50), 3, .84, .76, 1, -1, fan=52, ffan=52, tail=-22),     # the bottom
        lambda: fl(3, (128, 196, 190), (84, 140, 138), 1, .74, .66, 1, 1, fan=56, ffan=46, tail=2),     # the elbows come first, folded
        lambda: fl(4, (150, 110, 168), (62, 92, 76), -1, .74, .66, 1, 1, fan=40, ffan=50, tail=6)],
    warn=[lambda: fl(36, (152, 128, 132), (116, 84, 92), -3, .9, .72, fan=84, ffan=58, na=-34, hd=(19, 7), ha=-34, claws='out', eye=EYE, gape=.7, tail=-20), lambda: fl(40, (160, 140, 144), (122, 92, 100), -4, .9, .72, fan=84, ffan=58, na=-36, hd=(20, 7), ha=-38, claws='out', eye=EYE, gape=1., tail=-26, glint=True)],
    dive=[lambda: dive(0), lambda: dive(1)])
def dive(i, trail=True):                                            # wings snap shut, then the whole bird is a nail
    if i == 0: p = dove(-36, near=(128, 168, 158), far=(96, 104, 92), nk=dict(z=.78, miss=(1,), fan=46), fk=dict(z=.72, miss=(3,), fan=44), ha=8, tail=0, eye=EYE, na=1, slide=3); air = (((-30, 25, 17), B), ((-22, 34, 13), A))
    else: p = dove(-42, near=(140, 139, 138), far=(136, 134, 134), nk=dict(z=.56, fan=7), fk=dict(z=.5, fan=5), ha=10, tail=0, claws='none', eye=EYE, long=1.15, na=1, slide=7); air = (((-25, 28, 28), B), ((-16, 27, 17), C), ((-26, 19, 19), A))
    for (x, y, l), c in air if trail else ():                             # what it leaves behind in the air
        t = at((x, y), 140); m = Pic(W, H, OX, OY, Q).blob([t(v) for v in ((0, -1.7), (l, 0, 1), (0, 1.7))], c) & ~p.full(); p.a[m] = c
    return p
if __name__ == '__main__' and len(sys.argv) > 2:
    im = image(MOVES['fly'][0]()); g = Image.new('RGB', im.size, (150, 147, 123)); paste(g, im, 0, 0); big(g, 8).save(f'{HERE}/looks/peg_{sys.argv[2]}.png'); look(im, OX, OY + 42, f'peg_{sys.argv[2]}_game', 3)
elif __name__ == '__main__':
    fr = sheet(MOVES, 'Pegion', 8, dict(px=OX, py=OY)); board(fr, 'peg_all', 4)
