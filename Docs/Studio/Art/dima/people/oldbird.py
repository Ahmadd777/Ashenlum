# THE OLD BIRD, a heron at a fire that went out. Everything she has is round her shoulders.
#   python3 oldbird.py n -> OldBird.png, .json, looks/oldbird_n.png
from folk import *
INK = '24212b'; G1, G2, G3 = '9aa0a6', '666c79', '3d404e'; F1, F2 = 'e6eef0', 'a3bccb'; S1, S2, S3 = 'aa8f66', '785f46', '4f3d37'; P1, P2 = 'dcd6c8', 'a8a097'; B1, B2 = 'b8925a', '7a6042'; A1, A2 = 'b9b3ab', '85807f'
def heron(head=(6, 30), ha=-66, neck=((5, 25),), frost=1., lit=0, hands=None, r=0, plume=((-2, -3), (-5, -9)), bend=0.):
    p = blank(.95)
    for x, c in ((-3, G3), (3, G2)):                      # legs like sticks, the joint behind
        p.tube([(x - 1, 14 + r), (x - 3, 7 + r * .5)], 2.2, 1.6, c); p.tube([(x - 3, 7 + r * .5), (x, 1.5)], 1.5, 1.5, c); [p.line([(x, 2), (x + d, 1)], c) for d in (-3, 4)]
    T = lambda q: (q[0] + bend * max(0, q[1] - 12) / 14, q[1] + r) + tuple(q[2:])
    b = p.blob([T(q) for q in ((-9, 5, 1), (-8, 14), (-5, 23), (0, 26), (5, 22), (5.5, 15), (2, 10), (-3, 11), (-5, 6, 1), (-6.5, 9))], G2); p.blob([T(q) for q in ((-6, 18), (-7, 12), (-9, 4, 1), (-3, 10, 1), (-2, 16))], G3, b); p.blob([T(q) for q in ((3, 20), (6.5, 18), (5, 10), (2.4, 10), (2, 15))], G1, b)
    s = p.blob([T(q) for q in ((-9, 13, 1), (-8, 20), (-4.5, 26), (1, 28), (6, 25), (7.5, 19), (6.5, 14, 1), (4, 16.5), (2, 12, 1), (-1, 15.5), (-4, 10, 1), (-6, 14.5))], S2)
    p.blob([T(q) for q in ((-4, 26), (1, 29), (7, 25), (8, 19), (5, 20), (0, 23.5))], S1, s); [p.line([T(z) for z in q], S3, s) for q in (((0, 23), (-1, 17), (-4, 11)), ((5, 20), (4, 16)))]
    p.blob([T(q) for q in ((-5, 19, 1), (-2.4, 20, 1), (-1.6, 16.4, 1), (-4.4, 15.4, 1))], S1, s, True); p.tube([T((5.2, 24)), T((6.4, 21)), T((5.4, 17))], 1.5, 1.5, S3)
    if frost > 0:                                         # down her back, where the wind comes from
        k = frost; p.blob([T(q) for q in ((-10, 11, 1), (-9, 20), (-5, 27), (0, 29, 1), (-3, 24.5), (-5, 20), (-6, 15, 1), (-7, 17))], F2, s)
        if k > .4: p.blob([T(q) for q in ((-10, 11, 1), (-9, 21), (-5, 28), (-2, 28.5, 1), (-5, 24), (-7, 19), (-7.6, 14, 1))], F1, s); p.blob([(-10, 4, 1), (-9, 14), (-6.5, 13), (-7.4, 7)], F2, b)
        if k > .7: [p.line([T((x, y)), T((x, y - l))], F1) for x, y, l in ((-8, 12, 3), (-4, 10, 3), (2, 12, 2))]
    nk = [T((2, 23))] + list(neck) + [head]; p.tube(nk, 4.2, 2.8, G1); p.tube([(a + 1, c - .4) for a, c in nk], 1.5, 1.3, P1)
    p.blob([T(q) for q in ((-4, 26.6), (0, 27.6), (5, 25), (7.4, 21), (4.6, 22.4), (0, 24.4))], S1)           # the cloth is pulled up over the root of it
    t = at(head, ha); pl = [t((-2.6, 1.4))]; pl += [(pl[0][0] + x, pl[0][1] + y) for x, y in plume]; p.tube(pl, 1.9, 1, G3)
    p.blob([t(q) for q in ((-3.4, 0), (-2, 2.8), (1.6, 2.8), (4.4, 1, 1), (3, -1.8), (-1, -2.4))], P1); p.blob([t(q) for q in ((-4, .8), (-2.4, 3.4), (1.6, 3.4), (4, 1.6, 1), (.6, 1.6), (-2, .6))], G3)
    p.blob([t(q) for q in ((3, 1.3, 1), (9, .9), (17, -.5, 1), (9, -1.5), (3, -1.6, 1))], B1); p.line([t((4, -1.1)), t((14, -1.))], B2)
    eye(p, t((1.6, -.1)), INK, 'f0c27a' if lit else None, not lit)
    if frost > .7: p.tube([t((-4.4, 1.6)), t((-2.6, 3.4))], 2, 1.5, F1); p.tube([t((9, .9)), t((14, .3))], 1.3, 1.2, F2)
    for h in hands or (): a = T((4, 20)); el = ((a[0] + h[0]) / 2, min(a[1], h[1]) - 2.6); p.tube([a, el], 3.6, 3, S1); p.tube([el, h], 2.2, 1.6, G1); [p.line([h, (h[0] + l, h[1] + d)], P1) for l, d in ((3, 1), (2.6, -1))]
    done(p, INK, (INK, 'f0c27a', F1))
    for q, c in ((((-12, -1.45, 1), (-9.5, .6), (-7, 3.4), (-4, 3), (-2, 1), (1, 2), (4, .6), (7, 2.8), (9, 2), (11, .4), (14, -1.45, 1)), A2), (((-9, 1.4, 1), (-7, 3.8), (-4, 3.4), (-5, 1.6, 1)), A1), (((-1, 1, 1), (1, 2.6), (3.4, .8, 1)), A1), (((5.4, 1.4, 1), (7, 3.2), (9.6, 1.6, 1)), A1), (((-10, -1.45, 1), (-9, 1.2, 1), (-6, .8, 1), (-6, -1.45, 1)), G3), (((9, -1.45, 1), (10, .9, 1), (12, -1.45, 1)), G3)): p.blob(q, c)       # cold ash, heaped round her claws: no line round it, it lies on the floor
    for x in (4, 5, 8): p.dot(x, 1 if x < 8 else 0, INK)
    return p
MOVES = dict(frozen=lambda: heron((6.5, 26.5), -62, ((5.5, 21),), 1., 0, r=-3, plume=((-3, -1), (-7, -5)), bend=.8),
    rise_0=lambda: heron((9, 29), -34, ((7, 23),), .8, 0, r=-2, plume=((-3, -2), (-7, -6)), bend=.8),
    rise_1=lambda: heron((8, 33), -6, ((7.5, 25), (4.5, 29)), .45, 1, r=-1, plume=((-4, -2), (-8, -5))),
    up=lambda: heron((7.5, 35.5), 15, ((7.5, 25), (3.6, 30.5)), .25, 1, r=0, plume=((-4, -2), (-7, -6)), bend=-.5),
    warm=lambda: heron((8, 30), -12, ((8, 23), (4.6, 26)), 0, 0, hands=((13, 14), (15, 18)), r=-2, plume=((-3, -2), (-6, -6)), bend=.5))
if __name__ == '__main__': fr = write('OldBird', MOVES); key('oldbird', fr, sys.argv[1], 8)
