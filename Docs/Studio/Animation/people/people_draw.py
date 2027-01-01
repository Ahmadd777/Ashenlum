# Dima's five people, her drawing (people/oldbird.py, town4.py) with more strings to pull. With no string pulled each one gives her picture dot for dot (people_flow.py proves it every time).
import os, sys; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); DIMA = os.path.abspath(os.path.join(HERE, '../../Art/dima/people')); sys.path[:0] = [DIMA]
import numpy as np
from folk import *; import oldbird as O, town4 as W
HERE = os.path.dirname(os.path.abspath(__file__))
def L(a, b, t):                                          # anything between two anythings
    if isinstance(a, (tuple, list)): return tuple(L(x, y, t) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)): return a + (b - a) * t
    return a if t < .5 else b
def turned(h, a, d): d = d if abs(d) > .7 else .7 if d >= 0 else -.7; return at(h, a if d > 0 else -a, 1, d)         # d: 1 looks ahead, -1 looks back, between: the head on its way round
def lamp(p, e, ink, look):                               # eyes: shut, open, lit
    eye(p, e, ink, 'f0c27a' if look == 'lit' else None, look == 'shut')
# ---- the Old Bird
from oldbird import INK, G1, G2, G3, F1, F2, S1, S2, S3, P1, P2, B1, B2, A1, A2
ASH = ((-12, -1.45, 1), (-9.5, .6), (-7, 3.4), (-4, 3), (-2, 1), (1, 2), (4, .6), (7, 2.8), (9, 2), (11, .4), (14, -1.45, 1)); HEAP = ((5.4, 1.4, 1), (7, 3.2), (9.6, 1.6, 1))
ASH2 = ((-12, -1.45, 1), (-9.5, .6), (-7, 3.4), (-4, 3), (-2, 1), (1, 3.4), (3.6, 5.4), (6.4, 3.4), (8.6, .2), (11, -.4), (14, -1.45, 1)); HEAP2 = ((.8, 3, 1), (3.8, 6.6), (7.4, 2.4, 1))      # the same ash, pulled up to her
def heron(head=(6, 30), ha=-66, neck=((5, 25),), frost=1., look='shut', hands=None, r=0, plume=((-2, -3), (-5, -9)), bend=0., jaw=0., claw=None, ash=0., breath=0., d=1, ruffle=0., palm=0., open_=1., glow=None):
    p = blank(.95)
    for x, c in ((-3, G3), (3, G2)):
        if x == 3 and claw and tuple(claw) != (3, 1.5):                              # the leg she rakes with: the joint stays behind, the toes hang when it is in the air
            fx, fy = claw; u = max(0, (fy - 1.5) / 6); k = ((fx - 3) * .3 - .6 * u, 7 + r * .5 + 3.6 * u); up = fy > 2.2; p.tube([(2, 14 + r), k], 2.2, 1.8, c); p.tube([k, (fx, fy)], 1.9 if up else 1.5, 1.9 if up else 1.5, G1 if up else c)
            [p.line([(fx, fy), (fx + a, fy + b)], G1 if up else c) for a, b in (((-3, -.5), (4, -.5)) if not up else ((3.4, .4), (3, -2), (-.6, -2.6)))]; continue
        p.tube([(x - 1, 14 + r), (x - 3, 7 + r * .5)], 2.2, 1.6, c); p.tube([(x - 3, 7 + r * .5), (x, 1.5)], 1.5, 1.5, c); [p.line([(x, 2), (x + e, 1)], c) for e in (-3, 4)]
    def T(q): u = max(0, q[1] - 12) / 14; return (q[0] + bend * u + breath * u * (.9 if q[0] > 0 else -.5), q[1] + r + breath * u * .8) + tuple(q[2:])
    b = p.blob([T(q) for q in ((-9, 5, 1), (-8, 14), (-5, 23), (0, 26), (5, 22), (5.5, 15), (2, 10), (-3, 11), (-5, 6, 1), (-6.5, 9))], G2); p.blob([T(q) for q in ((-6, 18), (-7, 12), (-9, 4, 1), (-3, 10, 1), (-2, 16))], G3, b); p.blob([T(q) for q in ((3, 20), (6.5, 18), (5, 10), (2.4, 10), (2, 15))], G1, b)
    if ruffle: [p.blob([T((x, y)), T((x - 2.6 * ruffle, y - .4)), T((x + .4, y - 3))], c, None, True) for x, y, c in ((-7.6, 12, G3), (-7.8, 17, S2), (-6.6, 22, S2), (-3.4, 26.4, S2))]
    s = p.blob([T(q) for q in ((-9, 13, 1), (-8, 20), (-4.5, 26), (1, 28), (6, 25), (7.5, 19), (6.5, 14, 1), (4, 16.5), (2, 12, 1), (-1, 15.5), (-4, 10, 1), (-6, 14.5))], S2)
    p.blob([T(q) for q in ((-4, 26), (1, 29), (7, 25), (8, 19), (5, 20), (0, 23.5))], S1, s); [p.line([T(z) for z in q], S3, s) for q in (((0, 23), (-1, 17), (-4, 11)), ((5, 20), (4, 16)))]
    p.blob([T(q) for q in ((-5, 19, 1), (-2.4, 20, 1), (-1.6, 16.4, 1), (-4.4, 15.4, 1))], S1, s, True); p.tube([T((5.2, 24)), T((6.4, 21)), T((5.4, 17))], 1.5, 1.5, S3)
    if frost > 0:
        k = frost; p.blob([T(q) for q in ((-10, 11, 1), (-9, 20), (-5, 27), (0, 29, 1), (-3, 24.5), (-5, 20), (-6, 15, 1), (-7, 17))], F2, s)
        if k > .4: p.blob([T(q) for q in ((-10, 11, 1), (-9, 21), (-5, 28), (-2, 28.5, 1), (-5, 24), (-7, 19), (-7.6, 14, 1))], F1, s); p.blob([(-10, 4, 1), (-9, 14), (-6.5, 13), (-7.4, 7)], F2, b)
        if k > .7: [p.line([T((x, y)), T((x, y - l))], F1) for x, y, l in ((-8, 12, 3), (-4, 10, 3), (2, 12, 2))]
    nk = [T((2, 23))] + list(neck) + [head]; p.tube(nk, 4.2, 2.8, G1); p.tube([(a + 1, c - .4) for a, c in nk], 1.5, 1.3, P1)
    p.blob([T(q) for q in ((-4, 26.6), (0, 27.6), (5, 25), (7.4, 21), (4.6, 22.4), (0, 24.4))], S1)
    t = turned(head, ha, d); sg = 1 if d > 0 else -1; pl = [t((-2.6, 1.4))]; pl += [(pl[0][0] + x * sg, pl[0][1] + y) for x, y in plume]; p.tube(pl, 1.9, 1, G3)
    if jaw: p.tube([t((2.6, -1.4)), t((11.5, -2.4 - 4.2 * jaw))], 1.6, 1.1, B2)
    p.blob([t(q) for q in ((-3.4, 0), (-2, 2.8), (1.6, 2.8), (4.4, 1, 1), (3, -1.8), (-1, -2.4))], P1); p.blob([t(q) for q in ((-4, .8), (-2.4, 3.4), (1.6, 3.4), (4, 1.6, 1), (.6, 1.6), (-2, .6))], G3)
    p.blob([t(q) for q in ((3, 1.3, 1), (9, .9), (17, -.5, 1), (9, -1.5), (3, -1.6, 1))], B1); p.line([t((4, -1.1)), t((14, -1.))], B2)
    lamp(p, t((1.6, -.1)), INK, look)
    if frost > .7: p.tube([t((-4.4, 1.6)), t((-2.6, 3.4))], 2, 1.5, F1); p.tube([t((9, .9)), t((14, .3))], 1.3, 1.2, F2)
    for h in hands or ():
        a = T((4, 20)); el = ((a[0] + h[0]) / 2, min(a[1], h[1]) - 2.6); p.tube([a, el], 3.6, 3, S1); p.tube([el, h], 2.2, 1.6, G1)
        [p.line([h, (h[0] + l, h[1] + e)], P1) for l, e in (L((3, 1), (2, 2.4), palm), L((2.6, -1), (3, .6), palm))]
    done(p, INK, (INK, 'f0c27a', F1))
    for q, c in ((L(ASH, ASH2, ash), A2), (((-9, 1.4, 1), (-7, 3.8), (-4, 3.4), (-5, 1.6, 1)), A1), (((-1, 1, 1), (1, 2.6), (3.4, .8, 1)), A1), (L(HEAP, HEAP2, ash), A1), (((-10, -1.45, 1), (-9, 1.2, 1), (-6, .8, 1), (-6, -1.45, 1)), G3), (((9, -1.45, 1), (10, .9, 1), (12, -1.45, 1)), G3)): p.blob(q, c)
    for x in (4, 5, 8): p.dot(x, 1 if x < 8 else 0, INK)
    return p
def thawing(melt=0., warm=.25, cold_=1., **k):                     # the frost goes from the wing up to the neck; the edge of it is warm for a moment
    k.pop('frost', 0); a, b = heron(frost=cold_, **k), heron(frost=warm, **k)
    if melt <= 0 or melt >= 1: return a if melt <= 0 else b
    cold = np.isin(a.a, (F1, F2)) & (a.a != b.a); yy, xx = np.mgrid[0:a.h, 0:a.w]; n = np.array([0, 2, 1, 3, 1, 2, 0, 1])[xx % 8]; way = (a.oy - yy + n * .9) / 40.      # 0 at the floor, 1 at the top of her head
    at_ = melt * 1.15; off = cold & (way < at_); a.a[off] = b.a[off]; band = cold & (way >= at_) & (way < at_ + .12); a.a[band] = 'f0c27a'; tidy(a, 3, (INK, 'f0c27a', 'x')); return a
# ---- the Boy
from town4 import BI, C1, C2, K1, K2, BIB, T1, T2, STR, CO1, CO2, CO3, BK, stone
def face(p, h, a, look='open', d=1, jaw=0.):
    t = turned(h, a, d); m = p.blob([t(q) for q in ((-5, 0), (-3.6, 4), (.4, 5.4), (4, 3.4), (4.8, 0), (2, -3.4), (-2.6, -3.6))], K1); p.blob([t(q) for q in ((-6, -.6), (-4, 5), (.4, 6.4), (5, 3, 1), (4.4, 1.4, 1), (0, 1.8), (-2.6, -1), (-3.4, -4.4))], C1, m); p.blob([t(q) for q in ((-6, 0), (-4.4, 4), (-2.6, 1), (-3.2, -4.4))], C2, m)
    p.blob([t(q) for q in ((2, -1.2, 1), (5, -1, 1), (4, -4), (1, -4))], BIB, m)
    if jaw: p.blob([t(q) for q in ((4.2, .2 + jaw, 1), (6, .8 + jaw), (7.8, .2 + jaw, 1), (4.4, -.6, 1))], BK); p.tube([t((3.6, -1.6)), t((6.2, -2.4 - jaw))], 1.4, 1.2, BK)
    else: p.blob([t(q) for q in ((4, 1.4, 1), (6, .6), (7.6, -1, 1), (4.4, -1.6, 1))], BK)
    p.line([t((-2, 5)), t((-4.6, 6.8))], C1); p.blob([t(q) for q in ((-1.6, -.4), (.2, .2), (.6, -2), (-1.4, -2.4))], C2, m); lamp(p, t((2.6, .9)), BI, look)
SIT = dict(arm=((-2, 12), (0, 5.6), (5, 2.4)), hand=((5, 2.4), (8, 2)), head=(4.6, 17.4), ha=-26, look='open', thin=2.8); TIE = dict(arm=((0, 12), (5, 6), (8, -1)), hand=((8, -2), (8, -5)), head=(6, 13.6), ha=-50, look='shut', thin=2.6)
def boy_sit(arm, hand, head, ha, look, thin=2.8, d=1, jaw=0., up=0., bow=0., feet=((0, 0), (0, 0)), sway=(0, 0, 0, 0, 0), tug=0.):        # up: he strains upward, the seat stays; feet: how each one moves; sway: each stone; tug: he draws the knot up
    p = blank(.88); S_ = [(x + sway[i], y + (tug * 2.4 if i == 2 else 0) + abs(sway[i]) * .3 + feet[i > 1][1], r) for i, (x, y, r) in enumerate(((-6, -17, 2.9), (0, -23, 3.1), (5.4, -16.5, 2.5), (10.4, -23, 3.1), (15, -15.5, 2.8)))]; knots = [(x + feet[i > 1][0], y + feet[i > 1][1]) for i, (x, y) in enumerate(((1, -6), (1.6, -7), (5, -7), (8, -7), (9, -6)))]
    [stone(p, *q) for q in S_]; later(p, lambda: [p.line([k, (x, y + r - 1)], STR) for (x, y, r), k in zip(S_, knots)])
    for (a, b, c, w), g in zip((((0, 2), (4, -1), C2, 2), ((3, 2), (9, 0), K2, 2.4)), feet):
        f = (b[0] - .4 + g[0], -11 + g[1]); p.tube([a, b], 4.6, 3.4, C2 if c == C2 else C1); p.tube([b, f], w, w, c); [p.line([f, (f[0] + e, -12.4 + g[1])], BK) for e in (-2, 3)]; later(p, lambda f=f: p.line([(f[0] - 1.4, f[1] + 4.6), (f[0] + 1.6, f[1] + 4.6)], STR))
    T = lambda q: (q[0] + bow * max(0, q[1]) / 14, q[1] + up * min(1, max(0, q[1]) / 13)) + tuple(q[2:])
    bd = p.blob([T(q) for q in ((-7, -.4, 1), (-8, 6), (-5, 13), (0, 15.5), (4, 13), (5, 6), (4, -.4, 1))], T1); p.blob([T(q) for q in ((-9, -1, 1), (-9, 7), (-5, 14), (-3, 13), (-4.4, 7), (-3, -1, 1))], T2, bd); p.blob([(-6, 2), (-12, 1 + up * .6, 1), (-13.5, -2 + up, 1), (-6, -1, 1)], C2)
    p.tube(list(arm), 4, thin, C1); p.line(list(hand), K2); face(p, head, ha, look, d, jaw); return done(p, BI, (BI, C2))
def boy_up(coat=False, hop=0., sink=0., dangle=0., arm=0., flare=0., nod=0., tilt=0., look='open', d=1, jaw=0.):        # hop: feet and all leave the boards; sink: the knees give; arm: the wings go out; flare: the hem of the coat
    p = blank(.86); h = hop; c1, c2 = (CO1, CO2) if coat else (T1, T2)
    for x, c in ((-3, C2), (2.4, K2)): p.tube([(x, 8 + h - sink), (x - 1 - sink * .7, 4 + h - sink * .5), (x + .6, 1 + h - dangle * .3)], 2.2, 1.6, c); [p.line([(x + .6, 1 + h - dangle * .3), (x + .6 + e, h - dangle * 1.2)], BK) for e in ((-1, 3) if dangle < .5 else (0, 1.6))]
    T = lambda q: (q[0] + flare * (1 if q[0] > 0 else -1) * max(0, 9 - q[1]) / 3, q[1] + h - sink + (flare * max(0, 8 - q[1]) * .25)) + tuple(q[2:]); p.blob([T(q) for q in ((-4, 9), (-12, 4 + 2 * arm, 1), (-11, 7 + 2 * arm, 1), (-5, 13))], C2)
    bd = p.blob([T(q) for q in ((-5.6, 6, 1), (-5.4, 13), (-3, 18), (2, 18.5), (5, 14), (5, 6, 1))], c1); p.blob([T(q) for q in ((-6, 5, 1), (-6, 14), (-3, 19), (-2, 13), (-2, 5, 1))], c2, bd)
    if coat:
        p.blob([T(q) for q in ((-6.4, 4, 1), (-5.4, 8), (5, 8), (5.8, 4, 1))], CO2); p.line([T((2, 17)), T((2.4, 5))], CO3, None); [p.dot(4, y + h - sink, STR) for y in (9, 12, 15)]; p.blob([T(q) for q in ((-3, 19, 1), (4, 19.6, 1), (4.6, 17, 1), (-2, 16.4, 1))], CO1)
    if not coat: p.blob([T(q) for q in ((1, 17, 1), (4.4, 16), (5.4, 12), (3, 9, 1))], K1, bd); p.line([T((-6, 9)), T((5, 9))], C2, bd)
    A = L(((-1, 16), (-2, 11), (0, 7.5)), ((-1, 16), (-5, 14), (-9.4, 15.4)), arm); p.tube([T(q) for q in A], 4, 3, CO3 if coat else C1); p.line([T(q) for q in L(((0, 7), (1, 5)), ((-9.6, 15.6), (-11.4, 17)), arm)], K2)
    face(p, T((1.5, 22.5 - nod)), (17 if not coat else 8) + tilt, look, d, jaw); return done(p, BI, (BI, STR, C2))
# ---- the Baker
from town4 import WI, W1, W2, W3, AS1, AS2, AP1, AP2, BR, BRL, BRASS, WB, HC1, HC2
def baker(out=1., d=1, nod=0., tilt=0., lean=0., look='open', jaw=0., ride=0., breath=0.):       # out: 1 the loaf is set out, 0 it is back on her breast; d: where the head looks
    p = blank(.96); T = lambda q: (q[0] + lean * max(0, q[1] - 10) / 15 + (breath * .8 * max(0, 1 - abs(q[1] - 14) / 9) * (1 if q[0] > 0 else -1)), q[1]) + tuple(q[2:])
    for x in (-5, 4): p.tube([(x, 5), (x, 1)], 2.4, 2, WB); p.line([(x - 1, 0), (x + 3, 0)], WB)
    p.blob([(-10, 8), (-16, 4, 1), (-15, 8, 1), (-9, 15)], W3)
    b = p.blob([T(q) for q in ((-10, 6), (-11.5, 13), (-8, 21), (-1, 24.5), (6, 22), (10, 15), (9, 7), (4, 3.4), (-5, 3.4))], W1); p.blob([T(q) for q in ((-12, 5), (-13, 14), (-8, 22), (-4, 20), (-7, 12), (-4, 3), (-8, 3))], W2, b); p.blob([(-12, 4), (-12, 11), (-8, 9), (-4, 3)], W3, b)
    a = p.blob([T(q) for q in ((-3, 17, 1), (8, 17.5, 1), (11, 12), (9.4, 4, 1), (3, 2.6), (-4, 3, 1), (-4.4, 11))], AP1); p.blob([(-5, 2, 1), (-4.4, 12), (-1, 9), (1, 2, 1)], AP2, a); p.tube([T(q) for q in ((-10.6, 12.4), (0, 11), (10, 12.6))], 2, 2, AP2, p.full())
    p.line([(-7, 9), (-1, 9)], BRASS); p.line([(-4, 11), (-4, 9)], BRASS); [p.line([(x, 9), (x, 6.4)], BRASS) for x in (-7, -1)]; [p.tube([(x - 1.4, 5.6), (x + 1.4, 5.6)], 1.8, 1.8, BRASS) for x in (-7, -1)]
    def loaf(x, y): m = p.blob([(x - 5, y, 1), (x - 4, y + 3), (x, y + 4.4), (x + 4, y + 3), (x + 5, y, 1)], BR); p.blob([(x - 4, y + 2.4), (x, y + 4.6), (x + 4, y + 2.4), (x, y + 2.8)], BRL, m); [p.line([(x + k, y + 4), (x + k - 1, y + 2)], HC2, m) for k in (-1, 2)]
    el, hd = L((7, 11), (8, 12), out), L((11, 15), (16, 13), out); u = lean * .6, ride; el, hd = [(q[0] + u[0], q[1] + u[1]) for q in (el, hd)]; lf = L((9, 16.4), (18, 14), out); lf = (lf[0] + u[0], lf[1] + u[1]); lf = (18 + round((lf[0] - 18) * p.k) / p.k, 14 + round((lf[1] - 14) * p.k) / p.k) if out else lf; loaf(*lf)      # whole dots, or its crust would crawl
    p.tube([T((0, 20)), el], 6, 4.6, W1); p.tube([T((-1.6, 18)), (el[0] - 2, el[1] - 1)], 2, 1.5, W2); p.tube([(el[0] - 1, el[1] + 1), hd], 4.6, 3, AS1); p.tube([(el[0] - 1, el[1] - .6), (hd[0], hd[1] - 1)], 1.6, 1.4, AS2); p.line([hd, (hd[0] + 3, hd[1])], AS2)
    h = T((2, 26.5 - nod)); dd = d if abs(d) > .7 else .7 if d >= 0 else -.7; ca, sa = np.cos(np.deg2rad(tilt)), np.sin(np.deg2rad(tilt)) * (1 if d > 0 else -1); t = lambda q: (h[0] + ca * q[0] * dd - sa * q[1], h[1] + sa * q[0] * dd + ca * q[1]) + tuple(q[2:])
    m = p.blob([t(q) for q in ((-5, 0), (-3.6, 4), (.6, 5), (4.4, 3), (5, 0), (2, -3.6), (-3, -3.6))], W1); p.blob([t(q) for q in ((-6, -4, 1), (-6, 2), (-3.4, 5.4), (1, 6), (4.6, 3.4, 1), (1, 3), (-1.4, 0), (-2, -4.6, 1))], HC1); p.blob([t(q) for q in ((-6, -4, 1), (-6, 2), (-4, 3), (-3.6, -4.6, 1))], HC2); p.blob([t(q) for q in ((-5, -2), (-9, -3, 1), (-8, -6, 1), (-4, -4))], HC1)
    if jaw: p.blob([t(q) for q in ((4, 1.6, 1), (7, 1), (8.8, -.2, 1), (4.2, -.2, 1))], WB); p.tube([t((4, -1.4)), t((7, -2.2 - jaw))], 1.4, 1.2, WB)
    else: p.blob([t(q) for q in ((4, 1.2, 1), (7, .4), (8.6, -1.4, 1), (4.2, -1, 1))], WB)
    lamp(p, t((2.4, .6)), WI, look); return done(p, WI, (WI, BRASS))
# ---- the Rope Man
from town4 import RI, D1, D2, D3, V1, V2, Y1, Y2, PW, RB, TH
def rope(pull=0., hand=None, lean=None, neck=0., head=(0, 0), ha=0., d=1, jaw=0., slid=None, knee=0., look='open', hip=0.):      # hand: where both hands are; lean: the back; slid: how far the rope has come up; knee: how low he sits into it
    p = blank(.87); RX = 13 / .87; hx, hy = hand or (12.4 - pull * 3, 14 + pull * 3); u = pull * 2 if slid is None else slid; bend = pull if hand is None else min(1, max(0, (14.4 - hx) / 5) if hx < 12 else 0) if slid is None else min(1, max(0, slid) / 3)
    p.tube([(hx + 1, hy), (RX, 5 + 3 * bend), (RX + .3, 0), (RX, -42)], 1.9, 1.9, Y1); off = int(u) if slid is None else round(u / 1.15) * 1.15
    later(p, lambda: ([p.dot(RX + k / p.k, (y + k) / p.k if slid is None else (y + k + round(u * p.k)) / p.k, Y2) for y in range(-24 + (off if slid is None else -12), 2 if slid is None else 2, 4) for k in (0, 1) if slid is None or (y + k + round(u * p.k)) <= 2], p.a.__setitem__(slice(p.oy + 24, None), '')))
    p.line([(hx - 2, hy - 1), (-4, 4), (-9, 1), (-3, 0)], Y1, None, True)
    for x, c in ((-6, D3), (3, D2)): p.tube([((-1 if x > 0 else -3) + hip, 11 - knee), (x - 1 + knee * .5, 6 - knee * .3), (x, 1)], 5, 3, c); p.blob([(x - 2, -.5, 1), (x, 2), (x + 6, -.5, 1)], RB)
    b0 = -5 * pull if lean is None else lean; T = lambda q: (q[0] + b0 * q[1] / 22 + hip, q[1] - knee) + tuple(q[2:])
    p.blob([T(q) for q in ((-5, 12), (-11, 3 + knee, 1), (-8, 2 + knee, 1), (-2, 9))], D3)
    b = p.blob([T(q) for q in ((-6, 9), (-7.6, 16), (-4, 23), (1, 24), (4, 20), (4, 12), (1, 8))], D2); p.blob([T(q) for q in ((-7, 8), (-8.6, 16), (-5, 23), (-4, 16), (-3, 8))], D3, b)
    v = p.blob([T(q) for q in ((-6.6, 10, 1), (-7, 17), (-4, 22.6), (1, 23), (1, 15), (2, 9, 1))], V1); p.blob([T(q) for q in ((-7, 9, 1), (-8, 17), (-4.6, 22), (-4, 15), (-3, 9, 1))], V2, v); p.tube([T((-7, 11)), T((4, 11))], 1.8, 1.8, V2, p.full())
    h = T((5 + head[0], 31 - pull + head[1])); p.tube([T((0, 21)), T((3.4 + head[0] * .3, 25)), T((1.4 + head[0] * .5, 29 + head[1] * .7)), h], 5.6, 4, D2); p.tube([T((2, 21)), T((5 + head[0] * .3, 25)), T((3.4 + head[0] * .5, 28 + head[1] * .7))], 2, 1.5, D1)
    t = turned(h, -26 - 8 * pull + ha, d); p.blob([t(q) for q in ((-4, 0), (-3, 2.8), (1, 3), (4, 1.4), (4, -1.4), (0, -2.6), (-3, -2))], D2); p.blob([t(q) for q in ((-3, 1.6), (-1, 3.2), (3, 2.2), (0, 1.4))], D1); p.line([t((-3, 2)), t((-6, 3))], D2); p.line([t((-3.4, .6)), t((-6, .8))], D2)
    p.blob([t(q) for q in ((2, -.2, 1), (4, .2), (4, -3 - jaw * .6), (1, -3))], TH)
    if jaw: p.tube([t((4, -1.6)), t((10, -2.4 - 1.6 * jaw))], 1.7, 1.2, RB)
    p.blob([t(q) for q in ((4, 1.2, 1), (9, .8), (12, .2), (12.4, -2.6, 1), (10.6, -1), (4, -1.2, 1))], RB); eye(p, t((2, .8)), RI, PW, look == 'shut') if look != 'shut' else eye(p, t((2, .8)), RI, None, True)
    for s, k in (((-3, 20), 0), ((-1, 20), 1)):
        g = (hx - 3 + 3 * k, hy - 1.4 + 1.4 * k); q = T(s); p.tube([q, ((q[0] + g[0]) / 2 - 1, (q[1] + g[1]) / 2 - 2.4), g], 4.6, 3, (D3, D1)[k]); p.blob([(g[0] - .6, g[1] - 1.4), (g[0] - .4, g[1] + 1.8), (g[0] + 2, g[1] + 1.6), (g[0] + 2.2, g[1] - 1.2)], PW)
    return done(p, RI, (PW, Y2, Y1))
# ---- the Washer
from town4 import SI, N1, N2, SH1, SH2, WE, WH, TU1, TU2, WA; H1, H2, H3 = W.G1, W.G2, W.G3
def twist(p, x, y, w=1., drip=1, turn=0.):               # w: how hard it is wrung (1 hers, more is thinner and longer); turn: the stripes run round it
    m = p.tube([(x - 1, y + 2), (x + 3.4, y + .6), (x + 5, y - 4), (x + 4, y - 4 - 4 * w)], 5 / w ** .5, 4 / w ** .5, CO2, mid=5.4 / w ** .6); p.tube([(x - 1, y + 3), (x + 3, y + 2)], 2, 2, CO1, m); [p.line([(x + 2, y - k - turn), (x + 7, y - k + 2.4 - turn)], c, m) for k, c in ((1, CO3), (4, CO1), (6, CO3)) + (((9, CO1),) if w > 1 else ())]
    q = y - 4 - 4 * w - drip                             # the drop falls until it meets the water, then a ring
    if drip: later(p, lambda: p.line([(x + 4, q - 1), (x + 4, q - 2)], WA) if q > 8.2 or (w, drip) == (1., 1) else p.line([(x + 2.4, 6), (x + 5.6, 6)], WH))
def washer(coat='wring', at_=None, hands=None, w=1., drip=1, turn=0., lean=0., a=-1.4, side=0., nod=None, wag=0., swing=0., low=0.):       # coat: wring, open or in (under the water); at_: where it hangs; hands: near ((elbow),(fist)); lean: her back; side: the head tips
    p = blank(.94); tx = 15
    def tub():
        m = p.blob([(tx - 7, 5.6, 1), (tx + 7, 5.6, 1), (tx + 6.6, 2), (tx + 4, -.5, 1), (tx - 4, -.5, 1), (tx - 6.6, 2)], TU1); p.blob([(tx - 8, 6, 1), (tx - 3, 6, 1), (tx - 3, -1, 1), (tx - 7, -1, 1)], TU2, m, True); p.line([(tx - 7, 2), (tx + 7, 2)], TU2, m); p.tube([(tx - 6, 6), (tx + 6, 6)], 1.9, 1.9, WA)
    tub()
    T = lambda q: (q[0] + lean * max(0, q[1] - 8) / 16, q[1] - abs(lean) * .18 * max(0, q[1] - 8) / 16) + tuple(q[2:])
    for x in (-3, 3): p.tube([(x, 5), (x, 1)], 1.9, 1.6, N2); p.line([(x - 1, 0), (x + 1, 0)], N2)
    b = p.blob([T(q) for q in ((-6.4, 3.4, 1), (-5.4, 12), (-5.6, 20), (-2, 24.6), (3, 24.6), (5.6, 20), (5, 12), (6, 3.4, 1), (0, 2.6))], H2); p.blob([T(q) for q in ((-9.4, 2, 1), (-7, 12), (-6.6, 20), (-3, 20), (-3, 10), (-4, 3, 1))], H3, b); p.blob([T(q) for q in ((4, 4, 1), (3.6, 12), (4, 20), (7, 20), (9, 2, 1))], H1, b)
    hold = coat == 'open'; x, y = at_ or ((16, 28) if hold else (12, 16))
    if coat == 'wring': twist(p, x, y, w, drip, turn)
    elif hold: W.coat(p, x, y) if not swing else sway(p, x, y, swing)
    if coat == 'in' or y < 21 and hold or coat == 'wring' and y < 15.4:                  # what is under the rim is under the water
        if coat == 'in': p.blob([(x - 4.6, 5.6, 1), (x - 3, 9 + low), (x, 9.8 + low), (x + 3.4, 8.8 + low), (x + 4.8, 5.6, 1)], CO2); p.blob([(x - 4, 6.4, 1), (x - 2.4, 9 + low), (x + .6, 9.2 + low), (x - .4, 6.4, 1)], CO1)
        yy = p.oy - np.mgrid[0:p.h, 0:p.w][0]; gone = (yy / p.k < 6.6) & np.isin(p.a, (CO1, CO2, CO3, WH)) ; p.a[gone] = ''; tub()
    own = hands or (((9, 21), (12.4, 27)) if hold else ((9, 15), (12.6, 18.5))); k = 3 if hold else 0
    e = tuple((q[0] + k, q[1]) for q in own); e0 = T((4.6, 21)); p.tube([e0, e[0], e[1]], 4.6, 2.8, WE); p.line([e[1], (e[1][0] + 1, e[1][1] + (1 if e[1][1] > 9 else -1))], WH)
    hold and p.line([(x - 5, y), (x - 4, y + 1)], WH)
    sh = p.blob([T(q) for q in ((-7, 14, 1), (-6.6, 20), (-3, 25), (3, 25), (6.4, 20), (6.4, 15.4, 1), (0, 9, 1))], SH1); p.blob([T(q) for q in ((-8, 13, 1), (-7, 21), (-3, 24), (-2, 17), (0, 9, 1))], SH2, sh); [p.line([T((x_, 12 + abs(x_) * .9)), T((x_, 9.6 + abs(x_) * .9))], SH2) for x_ in (-4, 3)]
    p.blob([(-3, 13), (-9, 7 + wag * .5), (-17, 1.6 + wag, 1), (-15.4, -.6 + wag * .4, 1), (-7, 3), (-1, 9)], N1); later(p, lambda: p.line([(-6, 9 + wag * .4), (-16, 1.6 + wag)], WH))
    h = T((1.6, 29)); h = (h[0], h[1] + a); nod = (1.4 if hold else -1.4) if nod is None else nod; ca, sa = np.cos(np.deg2rad(side)), np.sin(np.deg2rad(side)); t = lambda q: (h[0] + ca * q[0] - sa * (q[1] + 3), h[1] + sa * q[0] + ca * (q[1] + 3) - 3) + tuple(q[2:]) if side else (h[0] + q[0], h[1] + q[1]) + tuple(q[2:])
    p.blob([t(q) for q in ((-4.6, -5), (-4.6, 1), (-1, 4.4), (3.4, 3), (4.4, -1), (2.6, -5.4))], N1); p.blob([t(q) for q in ((-5, -5), (-4.6, 1), (-2, 3), (-2, -5))], N2, p.full()); p.blob([t(q) for q in ((2, -1), (5, -.4), (4, -4.4), (1.4, -4))], WH); p.line([t((5, .2)), t((8, -.4 + nod))], N2); return done(p, SI, (WH, WA))
def sway(p, x, y, s):                                    # the coat hanging from two fists, its hem behind by s
    f = lambda q: (x + q[0] + s * max(0, -q[1] - 1) / 12, y + q[1]) + tuple(q[2:]); m = p.blob([f(q) for q in ((-3, 1, 1), (3, 1, 1), (8, -5, 1), (5.6, -7.4, 1), (4, -5, 1), (5, -13, 1), (-5, -13, 1), (-4, -5, 1), (-5.6, -7.4, 1), (-8, -5, 1))], CO2, sharp=True); p.blob([f(q) for q in ((-9, -5), (-3, 2), (-1, 2), (-1.6, -14), (-6, -14), (-4, -5))], CO1, m, True)
    p.line([f((0, 0)), f((0, -13))], CO3, m); p.tube([f((-5, -12)), f((5, -12))], 2, 2, CO3, m); [p.dot(*f((2, -k))[:2], WH) for k in (3, 6, 9)]
def hers():                                              # (person, her picture) -> mine with the strings at rest
    M = dict(frozen=((6.5, 26.5), -62, ((5.5, 21),), 1., 'shut', None, -3, ((-3, -1), (-7, -5)), .8), rise_0=((9, 29), -34, ((7, 23),), .8, 'shut', None, -2, ((-3, -2), (-7, -6)), .8), rise_1=((8, 33), -6, ((7.5, 25), (4.5, 29)), .45, 'lit', None, -1, ((-4, -2), (-8, -5)), 0.), up=((7.5, 35.5), 15, ((7.5, 25), (3.6, 30.5)), .25, 'lit', None, 0, ((-4, -2), (-7, -6)), -.5), warm=((8, 30), -12, ((8, 23), (4.6, 26)), 0, 'shut', ((13, 14), (15, 18)), -2, ((-3, -2), (-6, -6)), .5))
    o = {('OldBird', n): heron(*v) for n, v in M.items()}; o.update({('Boy', 'sit'): boy_sit(**SIT), ('Boy', 'sit_tie'): boy_sit(**TIE), ('Boy', 'tall'): boy_up(), ('Boy', 'coat'): boy_up(True), ('Boy', 'coat_hop'): boy_up(True, 6), ('Baker', 'offer'): baker(), ('Baker', 'look'): baker(0., -1), ('RopeMan', 'hold'): rope(), ('RopeMan', 'pull'): rope(1), ('Washer', 'wring'): washer(), ('Washer', 'hold'): washer('open', a=0, wag=-1)}); return o
