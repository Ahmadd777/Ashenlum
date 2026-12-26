# Who lives in the tied-down sky (WORLDS.md). Around them all is blue and grey stone, so they are cloth, bone and bare skin: red, cream and flesh.
#   py -3 sky_foes.py [Name]  -> Assets/Sprites/Pixel/Foes/{Kite,ChainWalker,EggNest,Matriarch}.png, sheets/foes/*.json, a look in Temp/small_foes/
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, edge, curve, noise
from street_foes import out, outline, spark, turn, ROOT
INK = '0b0d1a'; RED, REDL, REDD, REDK = 'b52a34', 'e0525a', '7a1c2c', '4a1424'; CREAM, CRL, CRD, CRK = 'e6d4a8', 'fff4d2', 'b39c78', '7a664f'; WOOD, WOODL = '6b4030', 'b07f52'; SKIN, SKINL, SKIND = 'c4695e', 'f0a08c', '86403f'; HORN, HORNL, HORND = 'c9a05a', 'f4d694', '8a6636'; IRON, IRONL, IROND, SHINE = '4c5870', '93a5b8', '2a3246', 'dbe6ea'; AMBER, WHITE = 'ffb347', 'fff6d8'
def disc(x, y, rx, ry=None): return np.hypot((w.xx - x) / rx, (w.yy - y) / (ry or rx)) < 1

# ---- KITE ---- held by its middle (KX, KY). a: where its nose points, 90 is up
KW, KH, KX, KY = 112, 116, 56, 50
def kite(a=90., wide=17., eye='ffb347', beak=0., bend=0., tail=(4, -3), blink=False, slack=0., glint=False, bite=0.):
    w.size(KW, KH); p = Pic(); xx, yy = w.xx, w.yy; t = turn(KX, KY, -a); W = wide
    # the tail: a cord with three bows, it always comes last
    e = t(-22, 0); d = np.deg2rad(-a); bx, by = -np.cos(d), -np.sin(d); g = .35 + slack; dirx, diry = bx * (1 - g), by * (1 - g) + g * 1.1; q = [e, (e[0] + dirx * 11 + tail[0], e[1] + diry * 11), (e[0] + dirx * 22 + tail[1], e[1] + diry * 22), (e[0] + dirx * 31 - tail[1] * .6, e[1] + diry * 31)]; c = curve(q); p.line(c.tolist(), CRD)
    for i, k in enumerate((.36, .66, .97)): x, y = c[int(k * (len(c) - 1))]; s = 4.6 - i * .5; [p.poly([(x, y), (x + z * s, y - 3), (x + z * s, y + 3)], RED if z < 0 else REDD) for z in (-1, 1)]; p.put(np.hypot(xx - x, yy - y) < 1.3, CRL)
    N, L, R, S = t(22, 0), t(5, -W), t(5, W), t(-23, bend); M = t(5, bend * .3)
    for pts, cc in (((N, L, M), CREAM), ((N, M, R), RED), ((L, S, M), RED), ((M, S, R), CREAM)): p.poly(pts, cc)
    m = p.poly([N, L, S, R]); u = (xx - KX) * np.cos(d) + (yy - KY) * np.sin(d); v = -(xx - KX) * np.sin(d) + (yy - KY) * np.cos(d)
    low = m & (u < 5) & (v > 0); p.put(low, CRD); p.put(m & (u >= 5) & (v > 0), REDD if a < 60 else RED); p.put(m & (u < 5) & (v <= 0), REDD); sh = m & (u < -8) & (v > 0) & (v > 8 + u * .3); p.put(sh, CRK)
    p.line([N, L], CRL, 2); p.line([N, R], REDL, 2); p.line([L, S], REDL); p.line([R, S], CRL); p.line([N, S], WOOD, 2); p.line([L, R], WOOD, 2); p.line([L, t(6, 0)], WOODL)
    [p.line([t(-10 - i * 3, -4 + i), t(-13 - i * 3, -1 + i)], CRL) for i in range(2)]; hole = p.poly([t(-9, 5), t(-13, 7), t(-14, 3)]); p.put(hole, INK); p.m[hole] = True
    # the face somebody painted on it, and what has moved in since
    for s in (-1, 1):
        ex, ey = t(8.5, s * 5.6); r = 4.3; p.put(np.hypot(xx - ex, yy - ey) < r + 1, CRK if s < 0 else REDK); p.put(np.hypot(xx - ex, yy - ey) < r, INK)
        if blink: p.line([t(8, s * 3), t(8, s * 8.5)], CRD)
        else: a > 30 and (p.line([(ex, ey + 3), (ex + s * .6, ey + 11)], INK, 2), p.line([(ex + s * 1.6, ey + 3), (ex + s * 2., ey + 7)], INK)); p.put(np.hypot(xx - ex - .4, yy - ey) < 1.7, eye)
        p.line([t(14.5 - bite, s * 3), t(12.5 + bite, s * 9.5)], INK, 2)
    b = p.poly([t(6, -4), t(6, 4), t(-8 - beak * .4, 0)], HORN); p.put(edge(b, 1), HORNL); beak > 0 and (p.poly([t(-1, -3.4), t(-1, 3.4), t(-6 - beak, 0)], INK), p.poly([t(-4 - beak * .7, -2.4), t(-4 - beak * .7, 2.4), t(-8 - beak, 0)], HORND))
    glint and spark(p, *t(13, 8), 7); outline(p, INK); return out(p)
KITE = dict(idle=[dict(a=96, tail=(5, -4)), dict(a=92, tail=(1, 3), wide=18), dict(a=86, tail=(-5, 4)), dict(a=90, tail=(-1, -3), wide=18)],
    tell=[dict(a=112, wide=19, eye='ff8a3a', bite=2, tail=(6, 5)), dict(a=126, wide=20, eye='ff5a2a', bite=3, beak=3, tail=(7, 6)), dict(a=130, wide=20, eye=WHITE, bite=3, beak=4, tail=(7, 7), glint=True)],
    dive0=[dict(a=-12, wide=11, eye=WHITE, bite=3, beak=5, tail=(0, -2))], dive1=[dict(a=-42, wide=11, eye=WHITE, bite=3, beak=5, tail=(-1, 1))], dive2=[dict(a=-76, wide=11, eye=WHITE, bite=3, beak=5, tail=(-1, 2))],
    slack=[dict(a=62, wide=14, eye='7a4a30', slack=.5, bend=5, tail=(3, 3)), dict(a=118, wide=14, eye='7a4a30', slack=.5, bend=-5, tail=(-3, -3))], free=[dict(a=74, wide=18, blink=True, tail=(6, -5)), dict(a=66, wide=18, blink=True, tail=(-4, 6))])

# ---- CHAIN WALKER ---- an old carrion stork with an iron ball on its foot. Looks right, stands at (HX, HY). The ball and its chain are pieces of their own
HW, HH, HX, HY = 132, 96, 58, 87
def walker(legs=((-5, 0), (6, 0)), bob=0., lean=0., neck=(17, -17), look=0., beak=0., wing=0., eye=AMBER, ruff=0., glint=False, tug=0.):
    w.size(HW, HH); p = Pic(); xx, yy = w.xx, w.yy; x, y = HX, HY - 1; bx, by = x + lean, y - 27 + bob; P1, P2, P3, P4 = '2c2436', '4a3c4e', '7d6470', 'b99a90'
    for (fx, fy), c, c2, z in zip(legs, (SKIND, SKIN), (SKIN, SKINL), (-2, 4)):
        hip = (bx + z - 3, by + 9); foot = (x + fx, y - fy); k = ((hip[0] + foot[0]) / 2 - 4, (hip[1] + foot[1]) / 2 + 1); p.line([hip, k], P1 if z < 0 else P2, 5); p.line([k, (foot[0], foot[1] - 2)], c, 3); p.line([(k[0] - 1, k[1]), (foot[0] - 1, foot[1] - 2)], c2); p.put(disc(*k, 2.6), c2); [p.line([(foot[0], foot[1] - 1), (foot[0] + d, foot[1])], c2 if d > 0 else c, 2) for d in (-5, 4, 9)]
        if z < 0: p.put((np.abs(xx - foot[0]) < 4) & (np.abs(yy - foot[1] + 5) < 2.2), IRON); p.put((np.abs(xx - foot[0]) < 4) & (np.abs(yy - foot[1] + 6) < .8), SHINE)
    # the back: a wet coat of feathers, held together by nothing
    t = turn(bx, by, 24 + lean); b = p.poly(curve([t(14, -9), t(4, -14), t(-10, -12), t(-24, -4), t(-31, 3), t(-20, 7), t(-8, 12), t(8, 10), t(16, 2), t(14, -9)]).tolist(), P2); u = (xx - bx) * np.cos(np.deg2rad(24 + lean)) + (yy - by) * np.sin(np.deg2rad(24 + lean)); v = -(xx - bx) * np.sin(np.deg2rad(24 + lean)) + (yy - by) * np.cos(np.deg2rad(24 + lean))
    p.put(b & (v > 2), P1); bl = b & (u > -2) & (v > 1); p.put(bl, CRD); p.put(bl & (v < 6), CREAM); [p.line([t(-4 + i * 5, 7), t(-7 + i * 5, 13)], CREAM if i % 2 else CRD, 2) for i in range(4)]
    for i in range(3): q = [t(6 - i * 8, -11 + i * 2), t(-2 - i * 8, -12 + i * 2), t(-13 - i * 8, -2 + i * 2 - wing * .5), t(-9 - i * 7, 5 - wing * .4)]; s = p.poly(q, (P2, P1, P2)[i]); p.line([q[1], q[2]], (P4, P3, P4)[i])
    p.put(edge(b, 1) & (u < 6), P4); [p.line([t(-22 - i * 2, 0 + i * 3), t(-33 - i, 6 + i * 4)], P1 if i % 2 else P2, 2) for i in range(3)]
    if wing > 6: s = p.poly([t(4, -10), t(-8, -14 - wing * .6), t(-26, -12 - wing), t(-20, -4 - wing * .5), t(-24, 0 - wing * .3), t(-10, 2)], P1); p.line([t(4, -10), t(-8, -14 - wing * .6), t(-26, -12 - wing)], P4, 2); p.line([t(-2, -8), t(-20, -4 - wing * .5)], P3)
    # ruff, bald neck, a head that is mostly beak
    n0 = t(12, -6); hx, hy = bx + neck[0], by + neck[1]; mid = (n0[0] + 6 + (hx - n0[0]) * .55 + tug, (n0[1] + hy) / 2 + 5); c = curve([n0, mid, (hx - 2, hy + 2)]); [p.put(disc(q[0], q[1], 4.6 - 1.3 * i / len(c)), SKIND) for i, q in enumerate(c)]; [p.put(disc(q[0] - .8, q[1] - .8, 3.4 - 1.1 * i / len(c)), SKIN) for i, q in enumerate(c)]; p.line([(q[0] - 2.4, q[1] - 1.6) for q in c], SKINL)
    [p.poly([turn(*n0, a)(1, -3), turn(*n0, a)(10 + ruff + (i % 2) * 2, 0), turn(*n0, a)(1, 3)], CRL if i < 3 else CREAM) for i, a in enumerate((-128, -96, -62, -28, 6, 40, 72))]
    f = turn(hx, hy, look); p.put(disc(hx, hy, 6.6, 5.8), SKIN); m = disc(hx, hy, 6.6, 5.8); p.put(edge(m, 1), SKINL); p.put(m & (yy > hy + 2.5), SKIND); [p.line([f(-4 + i * 2, -5), f(-7 + i * 1.5, -9 - i)], CRD) for i in range(3)]
    o = beak * 15; up, dn = turn(*f(4, -1), look - o * .4), turn(*f(4, 2), look + o); q = p.poly([dn(0, -1), dn(17, 0), dn(12, 3), dn(0, 3)], HORND); q = p.poly([up(-1, -4), up(9, -4), up(22, 2), up(20, 3), up(0, 3)], HORN); p.line([up(-1, -4), up(9, -4), up(22, 2)], HORNL)
    e = f(1, -1.6); p.put(disc(*e, 2.7), INK); p.put(disc(*e, 1.8), eye); p.line([f(-2, -4.6), f(5, -3)], SKIND, 2); glint and spark(p, *f(4, -9), 7)
    outline(p, INK); return out(p)
W4 = [((-9, 0), (8, 0)), ((-4, 0), (3, 5)), ((7, 0), (-6, 0)), ((2, 5), (-2, 0))]
WALKER = dict(idle=[dict(), dict(bob=1, neck=(17, -15), look=6)], walk=[dict(legs=W4[0], lean=3, neck=(22, -12), look=8), dict(legs=W4[1], lean=2, bob=-1, neck=(17, -17)), dict(legs=W4[2], lean=3, neck=(22, -12), look=8), dict(legs=W4[3], lean=2, bob=-1, neck=(17, -17))],
    tell=[dict(neck=(-6, -14), look=140, lean=-2, eye='ff8a3a', wing=8, ruff=2, beak=.6), dict(neck=(2, -27), look=-50, lean=-5, eye='ff5a2a', wing=16, ruff=4, legs=((-10, 0), (8, 0))), dict(neck=(-2, -28), look=-70, lean=-7, eye=WHITE, wing=20, ruff=5, legs=((-12, 0), (8, 0)), glint=True)],
    swing=[dict(neck=(29, -8), look=24, lean=8, bob=2, eye=WHITE, wing=24, ruff=4, legs=((-14, 0), (14, 0)), beak=.8), dict(neck=(30, -2), look=36, lean=9, bob=4, eye=WHITE, wing=12, ruff=3, legs=((-14, 0), (15, 0)), beak=.4)],
    stuck=[dict(neck=(13, -8), look=44, lean=-6, bob=3, tug=3, legs=((-3, 0), (13, 0)), eye='c98a4a', beak=.5), dict(neck=(8, -10), look=36, lean=-10, bob=4, tug=2, legs=((-5, 0), (13, 0)), eye='c98a4a', beak=.2)])

# ---- EGG NEST ---- three that were never fed. Stands at (NX, NY)
NW, NH, NX, NY = 104, 88, 52, 79
def nest(h=(10, 16, 9), o=(.3, .3, .3), x=(-15, 1, 16), fat=(0, 0, 0), eyes=(0, 0, 0), sway=0., empty=False, glint=-1):
    w.size(NW, NH); p = Pic(); xx, yy = w.xx, w.yy; cx, y = NX, NY - 1; r = np.random.default_rng(12); T1, T2, T3, T4 = '33262c', '5c4438', '8a6a4c', 'c09a68'
    m = p.poly([(cx - 26, y - 20), (cx + 26, y - 20), (cx + 22, y - 6), (cx + 14, y), (cx - 14, y), (cx - 22, y - 6)], T1)
    if not empty:
        for i in (0, 2, 1):
            a = np.deg2rad(-90 + x[i] * 1.1 + sway); n0 = (cx + x[i] * .7, y - 17); n1 = (n0[0] + np.cos(a) * h[i], n0[1] + np.sin(a) * h[i]); c = [(n0[0] + (n1[0] - n0[0]) * k + 2 * np.sin(k * 3.1) * (1 if i else -1), n0[1] + (n1[1] - n0[1]) * k) for k in np.linspace(0, 1, 14)]
            [p.put(disc(q[0], q[1], 4. + fat[i] * np.exp(-((k - 5) / 4.) ** 2)), SKIND) for k, q in enumerate(c)]; [p.put(disc(q[0] - 1, q[1] - .6, 2.7 + fat[i] * .8 * np.exp(-((k - 5) / 4.) ** 2)), SKIN) for k, q in enumerate(c)]; X, Y = n1; q = disc(X, Y, 7.4, 6.6); p.put(q, SKIN); p.put(edge(q, 1), SKINL); p.put(q & (yy > Y + 3), SKIND)
            g = 1.5 + 8 * o[i]; p.poly([(X - 7, Y - 3), (X, Y - 8 - g * .5), (X + 7, Y - 3), (X + 5, Y + 1), (X - 5, Y + 1)], HORN); k = p.poly([(X - 6, Y - 2 - g * .4), (X, Y - 5 - g), (X + 6, Y - 2 - g * .4), (X, Y + 2)], '5a1420' if o[i] > .2 else HORND); o[i] > .5 and p.poly([(X - 2.5, Y - 2), (X, Y - 4 - g * .6), (X + 2.5, Y - 2)], 'd8525a'); p.line([(X - 7, Y - 3), (X - 6, Y - 3 - g * .5), (X, Y - 7 - g)], HORNL); p.line([(X + 7, Y - 3), (X + 6, Y - 3 - g * .5), (X, Y - 7 - g)], HORND)
            for s in (-1, 1): p.put(disc(X + s * 4, Y + 1.6, 2.5), SKIND if not eyes[i] else INK); p.put(disc(X + s * 4, Y + 1.6, 1.6), {0: '4a2a34', 1: AMBER, 2: WHITE}[eyes[i]])
            [p.line([(X - 3 + j * 3, Y - 7), (X - 5 + j * 5, Y - 12)], CRD) for j in range(3) if o[i] < .4]; glint == i and spark(p, X + 8, Y - 8, 7)
    # twigs and torn sail, over the necks; a chain round it all, so that it does not blow away
    for i in range(120): X = r.uniform(-27, 27); Y = r.uniform(-22, -1); lim = 27 if Y < -9 else 22 - (Y + 9) * .7; L = r.uniform(6, 15); a = r.normal(0, .3); abs(X) < lim and p.line([(cx + max(-29, X - L / 2 * np.cos(a)), y + Y - L / 2 * np.sin(a)), (cx + min(29, X + L / 2 * np.cos(a)), min(y, y + Y + L / 2 * np.sin(a)))], (T1, T2, T2, T3, T3, T4)[r.integers(0, 6)], int(r.integers(1, 3)))
    for x0, d, c in ((-28, 1, RED), (12, -1, CREAM)): q = p.poly([(cx + x0, y - 19), (cx + x0 + 13, y - 21), (cx + x0 + 10, y - 10), (cx + x0 + 6, y - 14), (cx + x0 + 2, y - 7)], c); p.put(edge(q, 1), REDL if c == RED else CRL); p.put(edge(q, -1) | edge(q, 0, -1), REDD if c == RED else CRD)
    for i, X in enumerate(range(-25, 26, 6)): Y = y - 9 + 3.4 * (1 - (X / 25.) ** 2); q = np.hypot((xx - cx - X) / 3.8, (yy - Y) / 2.6); p.put((q < 1.05) & (q > .45), IROND if i % 2 else IRON); p.put((q < 1.05) & (q > .55) & (yy < Y - .6), IRONL)
    outline(p, INK); return out(p)
def who(i, up, h, o, f, e, **k): z = lambda a, b: tuple(b if j == i else a[j] for j in range(3)); return dict(h=z((9, 13, 8) if up else (10, 16, 9), h), o=z((.15, .15, .15), o), fat=z((0, 0, 0), f), eyes=z((1, 1, 1), e), **k)
NEST = dict(idle=[dict(h=(5, 9, 4), o=(0, 0, 0)), dict(h=(6, 10, 5), o=(0, 0, 0))], wake=[dict(h=(12, 18, 11), o=(.7, .8, .6), eyes=(1, 1, 1)), dict(h=(11, 17, 12), o=(.4, 1, .8), eyes=(1, 1, 1), sway=3), dict(h=(13, 16, 11), o=(.9, .5, .5), eyes=(1, 1, 1), sway=-3)],
    **{f'tell{i}': [who(i, 1, 8, .0, 3, 1), who(i, 1, 4, .0, 6, 1), who(i, 1, 4, 0., 7, 2, glint=i)] for i in range(3)}, **{f'spit{i}': [who(i, 0, 22, 1.5, 0, 2), who(i, 0, 17, .9, 0, 1)] for i in range(3)}, dead=[dict(empty=True)])

# ---- THE MATRIARCH ---- she tied the sky down, so that none of them would leave her. Looks right, stands at (MX, MY)
MW, MH, MX, MY = 288, 232, 132, 196; Q1, Q2, Q3, Q4 = '1f1a2c', '372d42', '5e4d60', 'bfa294'
def plume(p, x, y, a, L, wd, c, lit=None, dark=None, cut=False):
    t = turn(x, y, a); q = [t(0, -wd * .35), t(L * .55, -wd * .55), t(L * .88, -wd * .38), t(L, 0), t(L * .84, wd * .42), t(L * .5, wd * .5), t(0, wd * .35)]; m = p.poly(q, c); dark and p.poly([t(L * .1, wd * .05), t(L * .9, .5), t(L * .84, wd * .42), t(L * .5, wd * .5), t(0, wd * .35)], dark); lit and p.line(q[:4], lit); cut and p.poly([t(L * .72, wd * .5), t(L * .62, 0), t(L * .66, wd * .5)], INK); return m
def spread(p, S, a1, L1, fan, Lp=60, sec=(80, 34), far=False):   # an open wing: arm, long fingers at its end, and between arm and body the cloth of kites she has caught
    C = [Q1, Q1, Q2] if far else [Q2, Q1, Q3]; t = turn(S[0], S[1], a1); W_ = t(L1, 0); E_ = t(L1 * .5, -5)
    for i in range(6): k = (i + .4) / 6.; b = (S[0] + (W_[0] - S[0]) * k, S[1] + (W_[1] - S[1]) * k); a = sec[0] + (fan[1] - sec[0]) * k * .75; L = sec[1] * (.8 + .35 * k); st = i % 2 == 0; plume(p, b[0], b[1], a, L, 15, (REDD if st else CRD) if far else (RED if st else CREAM), None if far else (REDL if st else CRL), (REDK if st else CRK) if far else (REDD if st else CRD), cut=i in (1, 4))
    for i in range(7): k = i / 6.; a = fan[1] + (fan[0] - fan[1]) * k; plume(p, W_[0], W_[1], a, Lp * (.72 + .32 * np.sin(1.1 + k * 1.7)), 9.5, C[0], C[2] if far else Q4, C[1])
    for i in range(7): k = (i + .3) / 7.; b = (S[0] + (W_[0] - S[0]) * k, S[1] + (W_[1] - S[1]) * k); plume(p, b[0], b[1], sec[0] + (fan[1] - sec[0]) * k * .7, sec[1] * .48, 10, C[0], C[2])
    p.line([S, E_, W_], C[1] if far else Q2, 9); p.line([(S[0], S[1] - 3), (E_[0], E_[1] - 3), (W_[0], W_[1] - 3)], Q3 if far else Q4, 2); p.put(disc(*W_, 4.5), C[0])
def matriarch(bx=0., by=0., tilt=0., head=(44, -46), look=0., beak=0., legs=((-12, 0), (13, 0)), near=None, far=None, fold=0., eye=AMBER, ruff=0., tail=0., tuck=False, glint=False, slack=0., talon=0.):
    w.size(MW, MH); p = Pic(); xx, yy = w.xx, w.yy; x, y = MX, MY - 1; cx, cy = x + bx, y - 50 + by; t = turn(cx, cy, tilt)
    if far: spread(p, t(12, -20), *far[:3], *far[3:], far=True)
    for i, a in enumerate((196, 184, 172, 160, 148)): plume(p, *t(-24, 4), tilt + a + tail * (i - 2) * .2 + tail, 38 + 5 * (2 - abs(i - 2)), 13, (Q2, Q1)[i % 2], (Q3, Q4)[i % 2], Q1)
    # legs: feathered thighs, scales, four hooks each
    for (fx, fy), z, back_ in zip(legs, (-10, 9), (True, False)):
        hip = t(z, 16); foot = (x + fx + (bx if tuck else 0), y - fy + (by if tuck else 0)); k = ((hip[0] + foot[0]) / 2 - 5, (hip[1] + foot[1]) / 2 - 1); c, c1, c2 = (HORND, '5c4526', HORN) if back_ else (HORN, HORND, HORNL)
        p.line([k, (foot[0], foot[1] - 4)], c1, 7); p.line([k, (foot[0], foot[1] - 4)], c, 5); p.line([(k[0] - 2, k[1]), (foot[0] - 2, foot[1] - 4)], c2); [p.line([(k[0] + (foot[0] - k[0]) * u - 2, k[1] + (foot[1] - k[1]) * u), (k[0] + (foot[0] - k[0]) * u + 2, k[1] + (foot[1] - k[1]) * u)], c1) for u in (.3, .5, .7)]
        for d in ((-9, 7, 14, 19) if not tuck else (2, 9, 15, 19)): e = turn(foot[0], foot[1] - 4, talon if tuck else 0)(d, 4 if not tuck else 5); p.line([(foot[0], foot[1] - 4), e], c, 4); p.line([(foot[0], foot[1] - 5), (e[0] - 1, e[1] - 2)], c2); f = turn(*e, talon if tuck else 0); p.line([e, f(4 if d > 0 else -4, 1)], INK, 3)
        th = p.poly(curve([(hip[0] - 9, hip[1] - 10), (hip[0] - 11, hip[1] + 2), (k[0] - 4, k[1] + 5), (k[0] + 5, k[1] + 5), (hip[0] + 10, hip[1]), (hip[0] + 8, hip[1] - 10), (hip[0] - 9, hip[1] - 10)]).tolist(), Q1 if back_ else Q2); p.put(edge(th, 0, 1), Q2 if back_ else Q3); [p.poly([(k[0] - 5 + j * 4, k[1] + 2), (k[0] - 2 + j * 4, k[1] + 9), (k[0] + j * 4, k[1] + 2)], Q1 if back_ else Q3) for j in range(3)]
        p.put((np.abs(xx - foot[0]) < 5.5) & (np.abs(yy - foot[1] + 11) < 3), IROND); p.put((np.abs(xx - foot[0]) < 5.5) & (np.abs(yy - foot[1] + 12) < 1), IRONL)
    # the body: a hill of old feathers, a chain laid round it three times
    u = (xx - cx) * np.cos(np.deg2rad(tilt - 16)) + (yy - cy) * np.sin(np.deg2rad(tilt - 16)); v = -(xx - cx) * np.sin(np.deg2rad(tilt - 16)) + (yy - cy) * np.cos(np.deg2rad(tilt - 16)); m = np.hypot(u / 35, v / np.where(v < 0, 29, 24)) < 1; p.put(m, Q2); p.put(m & (v > 6), Q1); br = m & (u > 6) & (v > -8 + (30 - u) * .3); p.put(br, CRD); p.put(br & (v < 9), CREAM)
    r_ = np.random.default_rng(7)
    for i in range(34): a_, b_ = r_.uniform(-30, 30), r_.uniform(-25, 16); q = (a_ / 33) ** 2 + (b_ / 26) ** 2 < .84; e = turn(cx, cy, tilt - 16)(a_, b_); warm = a_ > 6 and b_ > -8 + (30 - a_) * .3; q and plume(p, e[0], e[1], tilt + (150 if not warm else 105), 11, 7, (CREAM if i % 2 else CRL) if warm else (Q2, Q3)[i % 2], CRL if warm else Q3 if b_ > -6 else Q4, CRD if warm else Q1)
    p.put(edge(m, 1) & (u < 16), Q4)
    for k_ in (-12, 2): c = [turn(cx, cy, tilt - 16)(k_ + 7 * np.cos(z) * (1 if k_ < 0 else 1.1), 25 * np.sin(z)) for z in np.linspace(-1.35, 1.3, 13)]; [(p.put((np.hypot((xx - q[0]) / 3.4, (yy - q[1]) / 3.4) < 1.02) & (np.hypot(xx - q[0], yy - q[1]) > 1.5), IRON if j % 2 else IROND), p.put((np.hypot(xx - q[0] + 1, yy - q[1] + 1.4) < 1.2), IRONL)) for j, q in enumerate(c) if p.m[int(np.clip(q[1], 0, MH - 1)), int(np.clip(q[0], 0, MW - 1))]]
    # the wing this side
    if near: spread(p, t(4, -17), *near[:3], *near[3:])
    else:
        for row, (n_, L, wd, z0) in enumerate(((6, 58, 13, 6), (5, 40, 12, 0), (5, 24, 11, -5))):
            for i in range(n_): k = i / (n_ - 1.); b = t(16 - k * 26 + row * 2, -14 + k * 9 - row * 3); st = (i + row) % 3 == 0 and row < 2; plume(p, b[0], b[1], tilt + 148 - k * 30 + fold * (1 - k) + row * 5, L * (.8 + .2 * k), wd, RED if st and row == 0 else CREAM if st else (Q2, Q3, Q2)[row], REDL if st and row == 0 else CRL if st else Q4 if i % 2 == 0 or row == 2 else Q3, REDD if st and row == 0 else CRD if st else Q1, cut=st)
        p.put(disc(*t(15, -17), 9, 7), Q3); p.put(disc(*t(13.6, -18.6), 7, 5), Q2); p.line([t(8, -23), t(18, -24), t(24, -18)], Q4, 2)
    # the ruff, a bare neck as thick as he is, and the head with her crown of pegs
    n0 = t(27, -13); hx, hy = cx + head[0], cy + head[1]; mid = ((n0[0] + hx) / 2 + 9 + slack, (n0[1] + hy) / 2 + 6); c = curve([n0, mid, (hx - 4, hy + 4)]); n_ = len(c)
    [p.put(disc(q[0], q[1], 9.5 - 3.2 * i / n_), SKIND) for i, q in enumerate(c)]; [p.put(disc(q[0] - 1.6, q[1] - 1.2, 7.4 - 2.6 * i / n_), SKIN) for i, q in enumerate(c)]; p.line([(q[0] - 5.6 + 1.6 * i / n_, q[1] - 2.6) for i, q in enumerate(c)], SKINL, 2); [p.line([(c[i][0] - 4, c[i][1] + 1), (c[i][0] + 6, c[i][1] + 3)], SKIND) for i in range(8, n_ - 6, 6)]
    for i, a in enumerate(range(-150, 121, 30)): plume(p, n0[0] - 3, n0[1] + 1, a + tilt * .5, 17 + ruff + (i % 2) * 4, 9, CREAM if i % 2 else CRL, CRL, CRD)
    f = turn(hx, hy, look); o = beak * 24; [p.poly([f(-7 + i * 4, -7), f(-9.5 + i * 4.6, -18 - (i % 2) * 5), f(-6.5 + i * 4.6, -18 - (i % 2) * 5), f(-4 + i * 4, -8)], IRON) for i in range(4)]; [p.line([f(-9.5 + i * 4.6, -18 - (i % 2) * 5), f(-6.5 + i * 4.6, -18 - (i % 2) * 5)], SHINE, 2) for i in range(4)]; [p.line([f(-7 + i * 4, -8), f(-9.2 + i * 4.6, -17 - (i % 2) * 5)], IRONL) for i in range(4)]; p.poly([f(-10, -6), f(-11, -10), f(8, -11), f(9, -7)], RED); p.line([f(-11, -10), f(8, -11)], REDL); p.poly([f(-10, -8), f(-21, -4), f(-18, 0), f(-24, 6), f(-10, -4)], REDD)
    m = np.hypot((xx - hx) / 12, (yy - hy) / 9.6) < 1; p.put(m, SKIN); p.put(m & (yy > hy + 3), SKIND); p.put(edge(m, 1), SKINL); [p.put(disc(*f(-3 + i * 4, 9 + i % 2 * 2), 2.6, 3.4), SKIND) for i in range(3)]
    dn, up = turn(*f(7, 3), look + o), turn(*f(6, -2), look - o * .4); p.poly([dn(-2, -2), dn(15, 0), dn(12, 4), dn(-2, 5)], HORND); beak > .3 and p.poly([f(8, 0), dn(11, 0), f(13, 1)], '5a1420'); p.poly([up(-2, -6), up(12, -6), up(23, -1), up(25, 9), up(20, 4), up(-2, 4)], HORN); p.poly([up(-2, 1), up(18, 2), up(20, 4), up(-2, 4)], HORND); p.line([up(-2, -6), up(12, -6), up(23, -1), up(25, 8)], HORNL, 2); p.put(disc(*up(5, -2), 1.3), INK)
    e = f(2, -2); p.put(disc(*e, 4.4), INK); p.put(disc(*e, 2.9), eye); p.put(disc(e[0] + .6, e[1] - .4, 1.2), WHITE); p.line([f(-4, -7), f(8, -4)], SKIND, 3); glint and spark(p, *f(12, -14), 10)
    if not tuck: p.m[MY + 1:] = False; p.a[MY + 1:] = 0
    outline(p, INK); return out(p)
UP = (-118, 40, (-150, -78), 66, (-190, 36)); UPF = (-62, 38, (-100, -30), 62, (-150, 34)); FLAT = (-172, 44, (-206, -160), 68, (-262, 36)); FLATF = (-20, 40, (-48, 6), 60, (60, 32)); DOWN = (158, 38, (150, 96), 62, (100, 34)); DOWNF = (24, 36, (30, 84), 56, (90, 32)); SWEPT = (-164, 40, (-196, -170), 84, (-206, 40)); SWEPTF = (-150, 34, (-186, -160), 74, (-196, 34)); WIDE = (-138, 44, (-172, -104), 72, (-214, 40)); WIDEF = (-44, 42, (-82, -12), 68, (-300, 38)); FORE = (-28, 40, (-52, 14), 70, (60, 38)); FOREF = (-16, 42, (-36, 24), 64, (70, 36))
SIT = ((-12, 0), (13, 0)); AIR = ((6, 8), (24, 4)); MATRIARCH = dict(idle=[dict(), dict(by=1, head=(44, -44), fold=-1), dict(by=2, head=(43, -43), look=2, fold=-2), dict(by=1, head=(44, -45), fold=-1)],
    cry=[dict(tilt=-12, head=(40, -62), look=-30, beak=1., near=WIDE, far=WIDEF, eye=WHITE, ruff=6, by=-2), dict(tilt=-14, head=(41, -64), look=-34, beak=1.3, near=UP, far=UPF, eye=WHITE, ruff=8, by=-3)],
    crouch=[dict(by=12, tilt=8, head=(48, -30), look=8, eye=AMBER, fold=8), dict(by=18, tilt=12, head=(50, -22), look=14, eye=WHITE, near=UP, far=UPF, glint=True)],
    fly=[dict(tilt=-10, near=UP, far=UPF, head=(46, -36), legs=AIR, tuck=True, by=-8), dict(tilt=-10, near=FLAT, far=FLATF, head=(46, -36), legs=AIR, tuck=True, by=-11), dict(tilt=-10, near=DOWN, far=DOWNF, head=(46, -38), legs=AIR, tuck=True, by=-14), dict(tilt=-10, near=FLAT, far=FLATF, head=(46, -36), legs=AIR, tuck=True, by=-10)],
    swoop=[dict(tilt=16, near=SWEPT, far=SWEPTF, head=(56, -14), look=10, eye=WHITE, legs=((26, 2), (42, 0)), tuck=True, talon=-18, by=-2, beak=.3, ruff=-3), dict(tilt=18, near=SWEPT, far=SWEPTF, head=(57, -12), look=12, eye=WHITE, legs=((28, 1), (44, -1)), tuck=True, talon=-24, by=0, beak=.7, ruff=-3)],
    land=[dict(by=14, tilt=8, head=(48, -28), look=10, near=WIDE, far=WIDEF), dict(by=7, tilt=4, head=(46, -38), look=4, fold=6)],
    aim=[dict(tilt=-6, head=(36, -50), look=-8, near=UP, eye=AMBER, legs=((-14, 0), (14, 6)), bx=-3), dict(tilt=-12, head=(28, -54), look=-16, near=UP, far=UPF, eye=WHITE, legs=((-16, 0), (20, 22)), bx=-7, ruff=3), dict(tilt=-14, head=(26, -54), look=-18, near=UP, far=UPF, eye=WHITE, legs=((-17, 0), (22, 28)), bx=-9, ruff=5, glint=True)],
    throw=[dict(tilt=14, head=(56, -28), look=16, near=FORE, far=UPF, eye=WHITE, legs=((-18, 0), (24, 0)), bx=8, by=4, beak=.8, ruff=4)],
    bound=[dict(tilt=-10, head=(34, -40), look=14, legs=((-10, 0), (32, 0)), bx=-10, by=8, slack=6, eye='c98a4a', beak=.5, tail=8), dict(tilt=-15, head=(28, -40), look=6, legs=((-12, 0), (32, 0)), bx=-15, by=9, slack=8, eye='c98a4a', beak=.2, tail=14)],
    beat=[dict(tilt=-14, head=(40, -46), look=-6, near=UP, far=UPF, eye=WHITE, by=-2, ruff=3), dict(tilt=2, head=(48, -40), look=6, near=FORE, far=FOREF, eye=WHITE, by=2, ruff=-4, bx=3), dict(tilt=6, head=(50, -36), look=10, near=DOWN, far=DOWNF, eye=WHITE, by=4, ruff=-4, bx=2)],
    stagger=[dict(by=20, tilt=20, head=(54, 2), look=34, eye='6b3a2a', legs=((-20, 0), (22, 0)), near=DOWN, beak=.4, slack=4), dict(by=22, tilt=22, head=(54, 6), look=40, eye='6b3a2a', legs=((-20, 0), (22, 0)), near=DOWN, beak=.5, slack=4)],
    dead=[dict(tilt=-12, head=(38, -58), look=-28, beak=1.1, near=WIDE, far=WIDEF, eye=AMBER), dict(by=14, tilt=10, head=(50, -20), look=22, eye='6b3a2a', legs=((-16, 0), (18, 0)), fold=4, slack=4), dict(by=26, tilt=18, head=(52, 14), look=44, eye=INK, legs=((-24, 0), (24, 0)), fold=10, slack=4)])

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/Temp/small_foes', exist_ok=True); as_ = lambda draw, moves: {m: [(draw, k) for k in l] for m, l in moves.items()}; ONLY = sys.argv[1:]
    for name, moves, cw, ch, px, py in (('Kite', as_(kite, KITE), KW, KH, KX, KY), ('ChainWalker', as_(walker, WALKER), HW, HH, HX, HY), ('EggNest', as_(nest, NEST), NW, NH, NX, NY), ('Matriarch', as_(matriarch, MATRIARCH), MW, MH, MX, MY)):
        if ONLY and name not in ONLY: continue
        F = [(f'{m}_{i}', f(**k)) for m, l in moves.items() for i, (f, k) in enumerate(l)]; C = 6; sheet = np.zeros((-(-len(F) // C) * ch, C * cw, 4), 'u1')
        for n, a in F: e = a[..., 3] > 0; (e[0].any() or e[-1].any() or e[:, 0].any() or e[:, -1].any()) and print('   touches the edge:', name, n)
        for i, (_, a) in enumerate(F): sheet[i // C * ch:i // C * ch + ch, i % C * cw:i % C * cw + cw] = a
        sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/{name}.png'); json.dump(dict(cw=cw, ch=ch, cols=C, px=px, py=py, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/{name}.json', 'w'))
        o = Image.new('RGB', im.size, (58, 97, 137)); o.paste(im, (0, 0), im); o.resize((im.width * 2, im.height * 2), 0).save(f'{ROOT}/Temp/small_foes/{name}_look.png'); print(name, len(F), im.size)
