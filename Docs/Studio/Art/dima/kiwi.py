# THE HOLLOW ONE (Kiwi). It ate the town's grain; they cut it open to get the grain back and sewed it up badly. Whatever it eats runs out again, so it is always starving.
#   python3 kiwi.py [n]  -> Kiwi.png, Kiwi.json        n: looks/kiwi_n.png
import sys; sys.dont_write_bytecode = True
from kit import *; from scavenger import sheet, board, look
W, H, OX, OY = 110, 80, 48, 56; py0 = OY - 8          # the middle lies 9 dots over the sole line, as it always did
INK = '14131a'; Q1, Q2, Q3 = '8f9c8e', '55635d', '2f3a3b'; SK1, SK2, SK3 = 'd8ab94', '9c6a5e', '5a3438'; B1, B2 = 'efe0b6', '9a7d58'; L1, L2 = 'a88f6c', '5f4f48'; GR1, GR2 = 'f0c050', 'a8742e'; EYE, WH = 'ff4a2e', 'fff6d8'
def ik(h, f, a=7., b=9.5):                             # hip, foot -> the joint that points backwards
    d = np.hypot(f[0] - h[0], f[1] - h[1]); u = ((f[0] - h[0]) / d, (f[1] - h[1]) / d); d = min(d, a + b - .05); k = (a * a - b * b + d * d) / (2 * d); s = np.sqrt(max(a * a - k * k, 0)); return h[0] + u[0] * k + u[1] * s, h[1] + u[1] * k - u[0] * s
def leg(p, hip, foot, near, toe=0):                    # thigh in rags, a shin like a stick, three toes
    f = (foot[0], foot[1] + 1); k = ik(hip, f); c = L1 if near else L2; p.tube([hip, k], 5.4, 2.4, Q2 if near else Q3); p.tube([k, f], 1.9, 1.7, c); t = at(f, toe); p.line([t((-2, -.6)), t((0, 0)), t((3, -.4)), t((5, -1))], c); p.line([t((0, .4)), t((3, .5))], c)
def scraps(p):                                         # what the eye and the outline cut off: one or two dots take the colour next to them
    a = p.a; h, w = a.shape; seen = np.zeros((h, w), bool); E = Pic(1, 1, 0, 0).a[0, 0]
    for y, x in np.argwhere(a != E):
        if seen[y, x]: continue
        st = [(y, x)]; seen[y, x] = True
        for b, c in st: [(seen.__setitem__((Y, X), True), st.append((Y, X))) for Y in range(b - 1, b + 2) for X in range(c - 1, c + 2) if 0 <= Y < h and 0 <= X < w and not seen[Y, X] and a[Y, X] == a[y, x]]
        if len(st) < 3 and a[y, x] not in (EYE, GR1, GR2, INK): n = [a[Y, X] for b, c in st for Y, X in ((b - 1, c), (b + 1, c), (b, c - 1), (b, c + 1)) if a[Y, X] not in (E, EYE, GR1, GR2, INK, B1 if a[y, x] != B2 else E, a[y, x])]; n = n or [INK]; [a.__setitem__(q, max(n, key=n.count)) for q in st]
def kiwi(near=(4, 0), far=(-4, 0), bob=0., tilt=0., head=(12.5, 15), ha=-24, gape=0., raise_=0., toes=(0, 0), glint=False, grains=(), splint=(), long=1., smear=(), neck=1.2):
    p = Pic(W, H, OX, OY); r = rot((-4, 15), tilt); T = lambda q: ((lambda z: (z[0], z[1] - bob))(r(((q[0] + 4) * long - 4, q[1])))) + tuple(q[2:])
    hip = T((-4, 14.5)); leg(p, (hip[0] + 1.5, hip[1]), far, False, toes[1])
    for i, (x, y, l, a) in enumerate(((-8, 13, 6, 228), (-9, 15, 7, 205), (-8.6, 17.4, 8, 188), (-5, 19, 7, 178)) + (((-1, 19.4, 6, 166),) if raise_ > .9 else ())): t = at(T((x, y)), a + tilt - raise_ * (30 + 8 * i)); p.blob([t(q) for q in ((-2, -1.6 - raise_ * .7), (-2, 1.6 + raise_ * .7), (l + raise_ * 2, 0, 1))], (Q3, Q2, Q3, Q1, Q2)[i])
    # the body: a bent spine with its knobs showing, a rump, and nothing under it
    b = p.blob([T(q) for q in ((-10, 14.6), (-9, 18), (-5, 20.6), (0, 20), (5, 17.4), (8.6, 14.6), (7.4, 11.8), (3, 13), (-1.6, 14), (-6, 12))], Q2); p.blob([T(q) for q in ((-9, 17.6), (-5, 21), (1, 21), (8, 16.8), (3, 17.8), (-3, 18.4))], Q1, b); p.blob([T(q) for q in ((-11, 13), (-7, 15), (-3, 14.4), (-2, 12), (-6, 10))], Q3, b)
    full = p.full(); topy = lambda x: int(np.argmax(full[:, x])); cx = [round(OX + T((x, 19))[0]) for x in (-6, -1, 4)]
    for x in cx: y = min(topy(x), topy(x + 1)); p.a[y - 1, x:x + 2] = Q1; p.a[y:y + 2, x:x + 2] = Q1
    # the cut: they never closed it. Dark inside, and the ribs are all that holds the front to the back
    s = p.blob([T(q) for q in ((-1, 16.6), (3, 17.4), (7.2, 15.6), (7.6, 12.6), (6, 11), (2, 11.8), (-1, 13.4))], SK3); x0 = round(OX + T((1, 15))[0]); cols = np.zeros_like(s); cols[:, [x0 + i for i in (-2, 1, 4)]] = True; p.a[s & cols] = B1; p.line([T((-1.6, 17)), T((2.4, 17.8)), T((7, 16.6))], SK2, b)
    leg(p, hip, near, True, toes[0])
    # a neck like a wrist, a head hardly wider, and the beak
    n0 = T((6, 15.4)); h = head; md = ((n0[0] + h[0]) / 2, (n0[1] + h[1]) / 2 + neck); p.tube([n0, md, h], 4.4, 2.6, Q2); p.line([(n0[0], n0[1] + 2), (md[0], md[1] + 1.4), (h[0], h[1] + 1)], Q1, None, True)
    t = at(h, ha); u = at(h, ha - gape * 24); p.tube([u((1, -1)), u((7, -1.2)), u((13, -1.6))], 1.7, .8, B2)
    p.blob([t(q) for q in ((-3.4, 0), (-2, 2.4), (1.4, 2.4), (3.6, .6), (2.6, -1.8), (-2, -2))], Q2); p.blob([t(q) for q in ((-3, 1), (-1.6, 2.8), (2.6, 2), (0, 1.2))], Q1)
    p.blob([t(q) for q in ((2, 1.2, 1), (9, .5), (17.5, -1, 1), (9, -1), (2, -1, 1))], B1)
    for q, c in smear: m = Pic(W, H, OX, OY).blob(q, c) & ~p.full(); p.a[m] = c
    tidy(p, 3, (L1, L2)); outline(p, INK); solid(p, INK); e = t((.8, .6)); ex, ey = round(e[0]), round(e[1]); p.dot(ex, ey, EYE); p.dot(ex - 1, ey, INK); p.dot(ex, ey - 1, INK)
    g = T((2.6, 13)); gx, gy = x0 - OX + 2, round(g[1]); p.dot(gx, gy, GR1); p.dot(gx + 1, gy, GR2)      # the one grain it managed to keep
    scraps(p); full = p.full()
    for x, y in grains:
        if not full[OY - y - 1:OY - y + 2, OX + x - 1:OX + x + 3].any(): p.dot(x, y, GR1); p.dot(x + 1, y, GR2)
    for x, y, d in splint: p.line([(x, y), (x + 3, y + d)], L1)
    if glint: g = t((17, -.6)); [p.dot(round(g[0]) + i, round(g[1]) + j, WH) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2))]
    return p
# --- the three outlines
def thumbs():
    from thumbs import I
    def a():                                            # the sack: it wears the grain bag it robbed
        p = Pic(70, 44, 26, 34); [(p.tube([(x, 12), (x - 3, 6), (x + d, 1)], 3, 2, I), p.blob([(x + d - 2, 0, 1), (x + d, 2), (x + d + 6, 0, 1)], I)) for x, d in ((-4, -5), (3, 5))]; p.blob([(-14, 8, 1), (-13, 18), (-6, 23), (6, 21), (11, 15), (8, 8), (4, 10, 1), (0, 7, 1), (-5, 10, 1), (-9, 6, 1)], I); p.blob([(8, 17), (14, 15), (28, 8, 1), (12, 10)], I); return p
    def b():                                            # the pot: it got its head into it once
        p = Pic(70, 44, 26, 34); [(p.tube([(x, 12), (x - 3, 6), (x + d, 1)], 3, 2, I), p.blob([(x + d - 2, 0, 1), (x + d, 2), (x + d + 6, 0, 1)], I)) for x, d in ((-4, -5), (3, 5))]; p.blob([(-13, 12), (-8, 20), (2, 19), (8, 14), (2, 9), (-8, 8)], I); p.blob([(8, 21, 1), (15, 21, 1), (16, 9, 1), (7, 9, 1)], I, sharp=True); p.blob([(14, 14), (28, 9, 1), (14, 11)], I); return p
    def c(): q = kiwi((8, 0), (-9, 0)); q.a[q.full()] = I; return q
    o = Image.new('RGB', (250, 50), (200, 150, 110)); h = hero(); paste(o, h, 0, 48 - h.height); paste(o, image(a()), 36, 12); paste(o, image(b()), 104, 12); q = image(c()); paste(o, q, 212 - OX, 47 - OY - 0); big(o, 5).save(f'{HERE}/looks/kiwi_thumbs.png')
ST = [(6, 0, 0), (2, 0, 0), (-2, 0, 0), (-6, 0, 0), (-6, 5, -60), (3, 4.5, -15)]           # one foot through a walk: 4 dots back a picture, then up and over
def walk(i):
    n, f = ST[i], ST[(i + 3) % 6]; j = i % 3; return kiwi(n[:2], (f[0] - 2, f[1]), (.6, .2, .3)[j], (-2, 0, 1)[j], (14.4 - j * 1.4, (15, 15.6, 16)[j]), (-20, -23, -26)[j], toes=(n[2], f[2]), neck=-1.2, grains=((5, 9),) if i == 1 else ((3, 5),) if i == 2 else ((0, 1),) if i == 3 else ())
RN = [((11, 0), 8), ((-2, 0), 0), ((-16.4, 5), -125), ((5, 5.5), -35)]                    # and through a run: 13 dots a picture
def run(i):
    n, f = RN[i], RN[(i + 2) % 4]; lo = i % 2 == 0; return kiwi(n[0], f[0], (.6, .4)[i % 2], (-9, -3)[i % 2], ((12.6, 14), (12, 15.6))[i % 2], (-3, -7)[i % 2], long=(1.06, 1.)[i % 2], toes=(n[1], f[1]), neck=.2, grains=((-2, 9), (-9, 6), (-17, 8)) if lo else ((-4, 6), (-13, 9), (-19, 3)))
MOVES = {**{f'walk_{i}': (lambda i=i: walk(i)) for i in range(6)},
 'warn_0': lambda: kiwi((4, 0), (-8, 0), 2.6, -4, (9, 16.4), 4, raise_=.3, neck=1),
 'warn_1': lambda: kiwi((3, 0), (-9, 0), -.4, 14, (9, 21.4), 36, raise_=1, neck=-1.6),
 'warn_2': lambda: kiwi((3, 0), (-9, 0), .4, 16, (8, 21), 40, gape=1, raise_=1.25, neck=-1.6, glint=True, grains=((4, 7), (6, 3))),
 'stab_0': lambda: kiwi((3, 0), (-9, 0), 2, 6, (6, 17.4), -2, raise_=.5, neck=2),
 'stab_1': lambda: kiwi((11, 0), (-15.4, 5), 2, -9, (13.6, 12.6), -4, long=1.08, toes=(0, -125), neck=.2, grains=((-3, 7), (-10, 5))),
 'stab_2': lambda: kiwi((8, 0), (-9, 0), 2, -6, (14, 12), -20, long=1.06, neck=.6),
 **{f'run_{i}': (lambda i=i: run(i)) for i in range(4)},
 'skid_0': lambda: kiwi((14, 0), (5, 0), 4.4, 17, (9, 18.4), 6, gape=1, raise_=.7, toes=(28, 24), neck=-1, grains=((20, 3), (24, 7), (27, 2), (17, 9), (29, 9), (23, 11), (31, 5)), splint=((21, 5, 2), (26, 4, 2), (30, 0, 1))),
 'skid_1': lambda: kiwi((12, 0), (1, 0), 3.4, 6, (13, 13.4), -24, gape=.6, raise_=.2, toes=(12, 6), neck=2, grains=((20, 0), (26, 1), (23, 4)), splint=((25, 3, 1),)),
 'peck_0': lambda: kiwi((3, 0), (-7, 0), .6, -12, (13.6, 11.4), -46, neck=1, grains=((27, 0), (23, 0), (30, 0))),
 'peck_1': lambda: kiwi((3, 0), (-7, 0), 0, -2, (12.6, 15.4), -18, gape=.8, neck=-1, grains=((3, 8), (5, 4), (4, 0), (27, 0), (23, 0)))}
if __name__ == '__main__' and len(sys.argv) > 1:
    fr = {n: image(f()) for n, f in MOVES.items()}; thumbs(); q = [i.crop((18, 20, 88, 58)) for i in fr.values()]; o = Image.new('RGB', (280, 38 * 5), (200, 150, 110)); [paste(o, i, k % 4 * 70, k // 4 * 38) for k, i in enumerate(q)]; big(o, 6).save(f'{HERE}/looks/kiwi_{sys.argv[1]}.png')
elif __name__ == '__main__':
    G = {}; [G.setdefault(n.split('_')[0], []).append(f) for n, f in MOVES.items()]; sheet(G, 'Kiwi', 6, dict(px=OX, py=OY - 8, k=.6, reach=28, below=7, above=6))
