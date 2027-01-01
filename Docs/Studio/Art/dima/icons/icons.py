# The icons: finds from a dead place, 32x32 dots each, written eight times as large. x goes right, y goes UP, (0,0) is the lower left dot.
# A ring of iron = an ability. A tag with an eye to hang it by = a talisman. A plate with four nails = a weapon. A niche with a board = a thing to buy. Coins and shards have no frame.
import os, sys; sys.dont_write_bytecode = True
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D))
from kit import *
INK = '0b0a14'; PL = '1d1a26'; PD = '14121b'; R1, R2 = '6a6673', '3b3744'                # ink, plate, its shade, rim in the light, rim
B1, B2, B3 = 'f9eecb', 'd0ab80', '7a5058'; C1, C2, C3 = '6e93ab', '2f3d5a', '191b2f'      # his skull, his cloak
F1, F2, F3, F4 = 'fff4c4', 'ffc94a', 'f07a1c', 'b5301c'; W1, W2 = '93604a', '4f3430'      # fire, wood and skin
S1, S2, S3 = 'cfe3e2', '7f8c97', '474b5a'                                                # iron
HOT = (F1, F2, F3, F4)
def new(): return Pic(32, 32, 0, 31)
def over(a, b): m = b.full(); a.a[m] = b.a[m]
def done(p, keep=(), edge=INK): tidy(p, 3, keep); edge and outline(p, edge); return p
def box(x0, y0, x1, y1): return [(x0 - .5, y0 - .5), (x1 + .5, y0 - .5), (x1 + .5, y1 + .5), (x0 - .5, y1 + .5)]
def ring(c, r, n=40): return [(c[0] + r * np.cos(a), c[1] + r * np.sin(a)) for a in np.arange(n) / n * 2 * np.pi]
def rimmed(p, m):                                          # one dot of ink, one of iron (lit from the upper left), one of shade, and the plate
    e = inner(m); q = m & ~e; i = inner(q); p.a[m] = PL; p.a[e] = INK; ys, xs = np.nonzero(i); lit = np.zeros_like(m); lit[ys, xs] = (xs + ys) < 27; p.a[i] = R2; p.a[i & lit] = R1; q &= ~i; s = q & (shift(~q, 1, 0) | shift(~q, 0, -1)); p.a[s] = PD; return q
def ability(): p = new(); q = rimmed(p, p.mask(ring((15.5, 15.5), 15.9))); p.a[p.a == PD] = PL; return p, q
def tag():                                                 # a worn plate of iron with a ring to hang it by
    p = new(); q = rimmed(p, p.mask([(3, 22), (9, 26), (22, 26), (28, 22), (29.6, 14), (24.5, 5), (15.5, -.4), (6.5, 5), (1.4, 14)]))
    p.table(12, 31, ('.iiiiii.', 'iillrrii', 'ili..iri', 'ili..iri', 'iilrrrii', '.iiiiii.'), dict(i=INK, l=R1, r=R2)); return p, q
def plate():
    p = new(); m = p.mask([(3.5, -.5), (27.5, -.5), (27.5, 3.5), (31.5, 3.5), (31.5, 27.5), (27.5, 27.5), (27.5, 31.5), (3.5, 31.5), (3.5, 27.5), (-.5, 27.5), (-.5, 3.5), (3.5, 3.5)]); return p, rimmed(p, m)
def niche():
    p = new(); m = p.mask([(.5, -.5), (.5, 19), (3, 26), (9, 30.6), (15.5, 31.9), (22, 30.6), (28, 26), (30.5, 19), (30.5, -.5)]); q = rimmed(p, m); p.blob(box(0, 0, 31, 4), INK, None, True); p.blob(box(1, 1, 30, 3), W2, None, True); p.blob(box(1, 3, 30, 3), W1, None, True); p.dot(4, 2, INK); p.dot(5, 2, INK); p.dot(26, 2, INK); p.dot(27, 2, INK); return p, q
# ---- him, small: the skull, the fire on it, the cloak ----
def fire(p, x, y, a=90., s=1., bend=0.):                    # a flame standing on x y and leaning towards a, torn into three tongues
    t = at((x, y), a - 90, s)
    for k, h, c in ((1, 1, F4), (.72, .76, F3), (.42, .5, F2)): p.blob([t((u * k + (bend * v * .1), v * h)) + (1,) * f for u, v, f in ((-3, -1, 0), (-4, 3, 0), (-4.4, 7, 1), (-2, 5.6, 0), (-.6, 12, 1), (1.2, 6.4, 0), (3.4, 9, 1), (3.8, 3, 0), (2.6, -1, 0))], c)
def skull(p, x, y, a=-12., s=1.):
    t = at((x, y), a, s); p.blob([t(q) for q in ((-4.6, .4), (-3, 3.8), (.6, 4.4), (4.4, 3), (8.6, .8), (11.4, -3.6, 1), (8, -2.2), (3.6, -2.6), (-.6, -3.6), (-3.8, -2.6))], B1)
    p.blob([t(q) for q in ((-4.6, .4), (-3.8, -2.8), (-.4, -4), (4, -3), (9, -2.6), (3.6, -1.6), (-1, -2), (-3, -.6))], B2); p.line([t((1.6, -3.2)), t((7, -2.8))], W2)
def eye(p, x, y, a=-12., s=1.): t = at((x, y), a, s); q = t((1.2, .4)); X, Y = round(q[0]), round(q[1]); [p.dot(X + i, Y + j, INK) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (-1, -1)]; p.dot(X, Y, F2)
def him(p, head, a, cloak, fa, fs=.9, light=(), folds=(), s=1., after=None, bend=0., front=False):   # cloak: one outline; light: its edge towards the light
    b = new(); t = at(head, a, s); f = t((-3, 2)); fire(b, *f, fa, fs, bend); done(b, (), INK); front or over(p, b)
    c = new(); m = c.blob(cloak, C3); [c.blob(q, C2, m) for q in folds]; [c.line(q, C1, m, True) for q in light]; after and after(c); done(c, (C1, F1, F2, F3)); over(p, c)
    front and over(p, b); h = new(); skull(h, *head, a, s); done(h); over(p, h); eye(p, *head, a, s)
# ---- abilities ----
def dash():
    p, q = ability(); [p.line(l, R2, q) for l in ([(4, 24), (11, 24)], [(3, 5), (12, 5)], [(7, 27), (13, 27)])]
    him(p, (18.4, 16.4), 0, [(20, 15), (21.6, 11), (18, 8.6), (12, 9), (7, 7), (-.5, 7.6, 1), (4, 10.6), (-.5, 12.6, 1), (4, 14), (1, 17.4, 1), (10, 17.6), (16, 17)], 168, 1.05, [[(2, 17), (9, 17), (16, 16.6)], [(0, 12.6), (5, 13)]], [[(1, 17.6), (10, 18), (19, 17), (17, 12.4), (9, 13.6)]], after=lambda c: (c.tube([(17, 9), (22, 6.6), (27, 8.6)], 2, 1.6, W1), c.tube([(13, 9), (8, 4.4), (4, 4.4)], 2, 1.6, W2))); return p
def double():                                              # the second beat: nothing under him but one stroke of feathers
    p, q = ability(); o = new(); m = o.blob([(3, 9, 1), (8, 5.6), (15.5, 4.4), (23, 5.6), (28, 9, 1), (24, 2.6), (15.5, -.6), (7, 2.6)], C1, q); [o.line([(x, 6), (x + d, 0)], C2, m) for x, d in ((9, -2), (13, -1), (18, 1), (22, 2))]; over(p, done(o, (C2,)))
    him(p, (17, 20.6), 18, [(19, 18), (20.6, 13), (17, 9.6), (12, 10), (8, 8.6, 1), (8.6, 12), (4, 13.4, 1), (7, 16.4), (4, 19.6, 1), (11, 20), (16, 20)], 112, .9, [[(5, 19), (11, 19), (16, 18.6)]], [[(4, 19.6), (11, 20.6), (19, 19), (17, 14), (9, 13)]], after=lambda c: (c.tube([(13, 11), (11, 8), (8, 7.4)], 2.2, 1.8, W2), c.tube([(17, 12), (22, 12), (21, 8.4)], 2.2, 1.8, W1))); return p
def wall():                                                # hanging on a dead wall by his claws
    p, q = ability(); w = q & p.mask(box(23, 0, 31, 31)); p.a[w] = R2; [p.line([(23, y), (31, y)], INK, w) for y in (7, 14, 21)]; [p.line([(x, y), (x, y + 6)], INK, w) for x, y in ((27, 8), (28, 22))]; p.line([(23, 0), (23, 31)], R1, w); p.line([(22, 2), (22, 29)], INK, q)
    him(p, (11.4, 20.6), 8, [(15, 18), (17, 12), (14.6, 8), (11, 2.6, 1), (9, 7), (6, 1.6, 1), (5, 7), (1.6, 5, 1), (3, 13), (6, 18), (11, 19)], 98, .8, [[(3, 7), (3.6, 13), (7, 18)]], [[(2.6, 6), (3, 13), (7, 19), (14, 18), (11, 13), (7, 8)]], after=lambda c: (c.tube([(14, 15.4), (19, 13), (22.6, 15.6)], 2.4, 2, W1), c.tube([(13.6, 9.6), (18, 9), (22.4, 5.4)], 2.4, 2, W1)), s=.92); [p.dot(23, y, W1) for y in (15, 16, 5, 6)]; return p
def glide():                                               # the cloak is a wing after all
    p, q = ability(); him(p, (14.4, 15.6), -10, [(15, 15), (20, 19), (26, 24), (31.5, 25, 1), (30, 17), (28, 11, 1), (25.6, 13.6), (23, 8, 1), (20, 11), (17, 5), (15, 2.4, 1), (13, 6), (11, 11), (8, 7.6, 1), (6, 13), (3, 10.6, 1), (1.4, 16), (-.5, 25, 1), (6, 23.6), (11, 19)], 104, .9, [[(-.4, 24.4), (6, 22.6), (11, 18)], [(31, 24.4), (26, 23.4), (20, 18)]], [[(0, 25), (7, 24), (13, 17), (13, 11), (8, 8), (3, 11)], [(31, 25), (25, 24), (19, 17), (19, 11), (23, 8), (28, 11)]], after=lambda c: ([c.line(l, C3) for l in ([(3, 12), (7, 20)], [(8, 9), (10, 17)], [(28, 12), (25, 20)], [(23, 9), (22, 17)])], c.tube([(14, 5), (12.6, 1)], 1.9, 1.6, W2), c.tube([(16.4, 5), (17, 1)], 1.9, 1.6, W1)), s=.84); return p
def dive():                                                # head first, the fire torn straight up
    p, q = ability(); [p.line(l, R2, q) for l in ([(3, 10), (3, 17)], [(28, 10), (28, 17)])]
    him(p, (16, 11.4), -72, [(13, 12), (9, 14), (6, 19), (1, 23, 1), (5.6, 23.4), (4, 28.6, 1), (9, 26.6), (10, 31.4, 1), (14, 27), (18, 30, 1), (19, 22), (19, 14)], 70, 1., [[(9, 14), (6, 19), (2, 23)], [(11, 18), (6, 27)]], [[(9, 14), (5, 20), (1, 23), (6, 24), (4, 29), (10, 26), (13, 15)]], after=lambda c: c.line([(14, 18), (11, 29)], C2), front=True); return p
def lantern():                                             # he holds it out. Iron, four bars, and the fire lives in it now
    p, q = ability(); o = new(); o.blob(box(10, 7, 21, 18), F4, None, True); o.blob([(11, 7), (11, 13), (15.5, 18.6), (20, 13), (20, 7)], F3); o.blob([(13, 7), (13, 11), (15.6, 16), (18, 11), (18, 7)], F2); [o.line([(x, 7), (x, 18)], S3) for x in (10, 21)]; o.line([(15, 14), (15, 18)], S3); o.blob([(8, 18.6, 1), (23, 18.6, 1), (19, 22.6, 1), (12, 22.6, 1)], S3, None, True); o.line([(9, 19), (12, 22), (15, 22)], S1); o.blob(box(8, 4, 23, 6), S3, None, True); o.line([(8, 6), (16, 6)], S2); o.line([(12, 23), (13, 26), (18, 26), (19, 23)], S2); done(o, HOT + (S1, S2, S3)); over(p, o)
    h = new(); h.tube([(31, 27), (25, 28), (18, 27)], 6, 4, C3); h.line([(30, 30), (25, 30.4), (21, 29.6)], C2); h.blob([(20, 29.4), (15, 29), (12.6, 27), (13.6, 24.6), (18, 24.6), (21, 26)], W1); [h.line([(x, 25), (x, 27)], W2) for x in (15, 17)]; over(p, done(h, (W2, C2))); return p
def shot():                                                # a coal thrown from his own fire
    p, q = ability(); o = new(); o.blob([(21, 24), (15, 23.4), (8, 25, 1), (11, 21), (1, 21, 1), (8, 17), (-.6, 14, 1), (9, 12), (5, 7.6, 1), (14, 9), (21, 7)], F4); o.blob([(22, 22), (16, 21), (9, 21, 1), (12, 17.4), (4, 15, 1), (13, 12.6), (21, 9)], F3); o.blob([(22, 20), (16, 18.6), (9, 16, 1), (16, 13), (22, 11)], F2); m = o.blob([(27.6, 18), (25, 22.4), (20, 22), (17.4, 17), (19, 11.6), (24, 10), (27.6, 13)], W2); o.blob([(25, 21.6), (20, 21.4), (18, 17), (21, 17), (23, 19)], W1, m); o.line([(19, 12), (21, 15), (24, 14), (26, 17)], F2, m); o.line([(21, 15), (20, 18)], F3, m); over(p, done(o, HOT)); return p
def vent():                                                # he kneels, opens the cloak and lets his own fire out
    p, q = ability(); o = new()
    for a, l in ((-4, 15), (20, 16), (44, 16), (136, 16), (160, 16), (184, 15)): o.blob([at((15.5, 9), a)(k) for k in ((3, -2.6), (l, 0, 1), (3, 2.6))], F4, q)
    for a, l in ((-4, 13), (20, 14), (44, 13), (136, 13), (160, 14), (184, 13)): o.blob([at((15.5, 9), a)(k) for k in ((3, -1.7), (l, 0, 1), (3, 1.7))], F3, q)
    over(p, done(o, (), ''))
    c = new(); m = c.blob([(15, 19), (10, 17), (7, 11), (5, 3, 1), (10, 1.6), (15.5, 2), (21, 1.6), (26, 3, 1), (24, 11), (21, 17)], C3); c.blob([(10, 17), (7.4, 11), (6, 3), (10, 3), (11, 11)], C2, m); c.line([(10, 16), (7, 10), (6, 4)], C1, m, True); c.blob([(15.5, 14), (11.6, 8), (12.4, 2), (19, 2), (20, 8)], F4, m); c.blob([(15.5, 12.6), (13, 8), (13.6, 3), (17.6, 3), (18.4, 8)], F2, m); over(p, done(c, (C1,)))
    b = new(); fire(b, 13.4, 22, 96, .62); over(p, done(b)); h = new(); skull(h, 14.4, 19, -40, .86); over(p, done(h)); eye(p, 14.4, 19, -40, .86); return p
# ---- talismans ----
def emberheart():                                          # a bird's heart dried to leather, cracked, with a coal still in it
    p, q = tag(); o = new(); m = o.blob([(15, 19.6), (11, 21), (7.6, 18), (8, 13), (11, 8.4), (16.4, 4.4), (21.6, 9), (23.6, 14), (22.4, 18.4), (19, 20)], W2); o.blob([(15, 19), (11, 20.6), (8, 18), (8.4, 14), (11, 11), (13.4, 15)], W1, m); o.tube([(12, 19), (11, 22), (8.6, 22.6)], 2.6, 2, W1); o.tube([(17.4, 19), (18.4, 22), (21.6, 23)], 3, 2.4, W2); o.line([(9, 18), (11, 19)], B2)
    o.blob([(16, 17.6), (13.4, 14), (15, 9.6), (17.8, 7.6), (19.8, 11), (18.6, 15)], F4); o.blob([(16.2, 16), (14.8, 13), (16, 10), (18, 9.8), (18.2, 13)], F3); o.blob([(16.2, 14.6), (15.8, 11.8), (17.4, 11.4), (17.6, 13.8)], F2); o.line([(17, 16), (18, 18), (20, 19)], F3); o.line([(15, 10), (12, 10), (10, 12)], F4); o.line([(19, 12), (22, 13)], F4); over(p, done(o, HOT)); return p
def lastlight():                                           # the end of a candle in the crown of a skull
    p, q = tag(); o = new(); fire(o, 15, 17, 90, .62); o.blob([(11, 9, 1), (11, 16, 1), (13, 17.4), (18, 17, 1), (19.6, 15.6, 1), (19.6, 9, 1)], B1); o.blob([(16.4, 9, 1), (16.4, 16.6, 1), (19.6, 15.6, 1), (19.6, 9, 1)], B2); o.line([(13, 16), (13, 12)], B2); o.line([(15, 17), (15, 19)], INK); o.blob([(6.6, 9.4, 1), (24.4, 9.4, 1), (21, 5), (15.5, 3.4), (10, 5)], S3); o.line([(7, 9), (16, 9)], S1); o.blob([(8.6, 8), (13, 8), (12.4, 4.6), (10, 5.4)], S2); over(p, done(o, HOT + (S1, INK, B2))); return p
def greedy():                                              # a dead claw that will not open, and the fire it took
    p, q = tag(); o = new(); fire(o, 15.4, 8, 90, 1.5); over(p, done(o)); o = new()
    o.tube([(15.5, 8), (15.5, 1)], 7, 4, W2); o.tube([(14, 6.6), (8, 8), (6.4, 12.6), (8.4, 16.4)], 4, 2.6, W1); o.tube([(17, 6.6), (23, 8), (24.6, 12.6), (22.6, 16.4)], 4, 2.6, W2); o.tube([(14, 7), (14, 1)], 1.9, 1.9, W1); o.tube([(13, 3), (18, 3)], 2, 2, S2); over(p, done(o, (S2, W1)))
    for k in ([(6.6, 15.4, 1), (9, 19.4), (14, 17.6, 1), (10.4, 16.8), (9.4, 14.6, 1)], [(24.4, 15.4, 1), (22, 19.4), (17, 17.6, 1), (20.6, 16.8), (21.6, 14.6, 1)], [(13.8, 7.6, 1), (15.5, 13.6, 1), (17.4, 7.6, 1)]): o = new(); o.blob(k, B1); over(p, done(o))
    return p
def swift():                                               # a flight feather, alight from its tip
    p, q = tag(); b = new(); fire(b, 19, 15, 62, .86); over(p, done(b)); t = at((6.6, 4.6), 50); o = new(); m = o.blob([t(k) for k in ((1, 0), (6, 3.4), (12, 4), (17.4, 1, 1), (15, -3), (11.6, -2.8, 1), (10.6, -4.8, 1), (6, -3.6), (3, -2))], C2); o.blob([t(k) for k in ((3, .6), (7, 3.4), (12, 4.2), (16, 2), (9, .6))], C1, m); o.blob([t(k) for k in ((13.6, -5), (14.4, 0), (13.6, 5), (20, 5), (20, -5))], F4, m); o.line([t((-4, -.4)), t((13, 0))], B1); over(p, done(o, (B1, F4))); return p
def kindling():                                            # the last sticks, wired together, and something in them that glows
    p, q = tag(); o = new(); fire(o, 15.5, 11, 90, 1.05); over(p, done(o))
    for a, b, c, l in (((5, 9), (26, 9.6), W2, W1), ((6, 4.6), (23, 15), W1, B2), ((25, 4.6), (8, 15), W1, B2)): o = new(); o.tube([a, b], 2.6, 2.2, c); o.line([(a[0], a[1] + .8), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .8)] if a[0] < b[0] else [(b[0], b[1] + .8), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .8)], l, o.full()); over(p, done(o, (l,)))
    o = new(); o.tube([(15.6, 12), (15.6, 6.6)], 4, 4, S2); [o.line([(13, y), (18, y + 1)], S3, o.full()) for y in (7, 9.6)]; over(p, done(o, (S3,))); return p
def dash1():                                               # two of his own feathers, bound: one more stride
    p, q = tag()
    for a, e in ((66, 21), (36, 21.6)): t = at((7, 5), a); o = new(); m = o.blob([t(k) for k in ((4, 0), (8, 2.4), (15, 2.6), (e, 0, 1), (16, -2.8), (13, -2, 1), (11.6, -3.4, 1), (7, -2.4))], C2); o.blob([t(k) for k in ((4, .4), (8, 2.6), (15, 2.8), (e, 0), (12, .5))], C1, m); o.line([t((-1.4, 0)), t((18, 0))], B1); over(p, done(o, (B1,)))
    o = new(); o.tube([(8, 11), (12.6, 6)], 3, 3, F4); o.line([(8, 11), (12, 7)], F3); over(p, done(o, (F3,))); return p
def health():                                              # a small skull that was broken and filled again with wax
    p, q = tag(); o = new(); m = o.blob([(6, 14), (8, 20), (13.4, 22.6), (18, 21), (21, 16.6), (25, 10), (25.4, 5.6, 1), (20.6, 8.4), (16, 8.4), (12, 7), (8, 9)], B1); o.blob([(6, 14), (8, 8), (12, 6), (16, 8), (21, 8), (25, 5), (22, 11), (16, 11), (11, 10)], B2, m); o.blob([(12.6, 15.6), (15, 17.4), (18, 15.4), (17, 12.4), (14, 12)], INK, m); o.line([(14, 23), (13, 20), (10, 18), (10, 14), (8, 11)], F3, m); o.line([(13, 20), (16, 19), (19, 20)], F3, m); o.line([(10, 17), (10, 15)], F2, m); o.line([(18, 9), (23, 7)], W2, m); over(p, done(o, HOT + (W2,))); return p
# ---- weapons: black iron with one pale edge, as in his hand ----
def hang(p): [p.dot(x, y, R2) for x in (4, 27) for y in (4, 27)]
K1 = '343747'                                              # black iron that still shows on a dark plate
def blade():                                               # a broad black leaf with two barbs. The pale edge and the coal line are all one sees at night
    p, q = plate(); hang(p); t = at((8.4, 8.4), 45); o = new(); o.blob([t(k) for k in ((3, 2.4, 1), (10, 3.8, 0), (18, 3, 0), (26, 0, 1), (20, -2.2, 0), (16.6, -2.4, 1), (15, -4.8, 1), (13, -2.6, 1), (9.6, -2.6, 1), (8, -5, 1), (6.4, -2.4, 1), (3, -2, 1))], K1); o.tube([t((-3.6, 0)), t((3, 0))], 2, 2, W2); o.blob([t(k) for k in ((2.2, 4.8, 1), (4, 3, 1), (4, -3, 1), (2.2, -4.8, 1))], S2); o.blob([t(k) for k in ((-6.4, 0, 1), (-4.4, 2, 1), (-2.8, 0, 1), (-4.4, -2, 1))], S2); done(o, (), INK)
    o.line([t((5, 2.9)), t((10, 3.6)), t((18, 2.9)), t((25, .4))], S1, None, True); o.line([t((5, 2)), t((10, 2.6)), t((18, 2)), t((23, .6))], S1, None, True); o.line([t((6, -.3)), t((14, -.3)), t((18, 0))], F3); o.line([t((6, -.3)), t((9, -.3))], F2); over(p, o); return p
def katana():                                              # one long quiet curve, a round guard, two cords
    p, q = plate(); hang(p); o = new(); k = [(10.6, 10), (16, 14), (22, 20), (27.4, 29)]; o.tube(k, 3, 2.2, K1); o.tube([(4, 4.4), (10, 9.4)], 2.4, 2.4, W2); [o.dot(x, y, B2) for x, y in ((5, 5), (7, 7), (9, 9))]; o.tube([(8.4, 12), (12.6, 7.6)], 2, 2, S2); o.line([(5, 4), (8, 4), (9, 1)], S3); o.line([(5, 4), (6, 2), (5, 0)], S3); done(o, (S3, B2)); o.line([(x - .6, y + 1) for x, y in k], S1, o.a == K1, True); o.line([(x + .2, y + .8) for x, y in k], S1, o.a == K1, True); over(p, o); return p
def spear():
    p, q = plate(); hang(p); t = at((3, 3), 45); o = new(); o.tube([t((-1, 0)), t((24, 0))], 2.2, 2.2, K1); o.tube([t((9, 0)), t((14, 0))], 3, 3, W2); o.blob([t(k) for k in ((23, 0), (25, 4.6), (30, 6, 1), (27.6, 2), (27.6, -2), (30, -6, 1), (25, -4.6))], S3); m = o.blob([t(k) for k in ((25, 0, 1), (28.4, 2.8), (36, 0, 1), (28.4, -2.8))], B1); o.blob([t(k) for k in ((25, 0, 1), (28.4, 2.8), (36, 0, 1))], S1, m); done(o, ()); o.line([t((0, .6)), t((9, .6))], S1); o.line([t((15, .6)), t((23, .6))], S1); over(p, o); return p
def fists():                                               # a glove of black iron plates, three claws, ash still warm in the joints
    p, q = plate(); hang(p); o = new(); t = at((6, 7), 38)
    for y, l, a in ((4.6, 22.6, 6), (.4, 24, 0), (-3.8, 21.6, -6)): u = at(t((13, y)), 38 + a); n = l - 13; o.blob([u(k) for k in ((0, 2, 1), (n * .6, 1.9), (n, -.8, 1), (n * .5, -1.6), (0, -1.9, 1))], S3); o.line([u((1, 1.4)), u((n * .6, 1.2)), u((n - 1, -.4))], S1)
    o.blob([t(k) for k in ((-4, 3.6, 1), (4, 4.6, 1), (4, -4.6, 1), (-4, -3.6, 1))], W2); m = o.blob([t(k) for k in ((3, 6), (8, 7.4), (14, 6.6), (14.6, 0), (14, -6.2), (8, -6.6), (3, -5.6))], K1); o.line([t((3, 5.6)), t((8, 6.6)), t((13, 6))], S2, m); o.line([t((8, 6)), t((8, -6))], INK, m); o.line([t((11.6, 5)), t((11.6, -5))], F4, m); o.line([t((11.6, 3)), t((11.6, -2))], F3, m); o.line([t((-3, 3)), t((3, 4))], W1); over(p, done(o, (F3, F4, S1, S2, INK, W1))); return p
# ---- things to buy ----
def chart():                                               # a hide with a road burnt into it, rolled at both ends
    p, q = niche(); o = new(); o.blob([(8, 8, 1), (7.4, 15), (8.2, 22, 1), (16, 21), (23.4, 22.4, 1), (22.8, 17, 1), (21, 15.6, 1), (23.6, 14, 1), (24, 8, 1), (16, 7)], B2); o.blob([(8, 19.6), (8.2, 22, 1), (16, 21), (23.4, 22.4, 1), (23, 20), (16, 19)], B1); o.tube([(6.4, 23), (25, 23.6)], 3, 3, B2); o.line([(6, 24), (24, 24)], B1); o.tube([(6.6, 6.6), (25, 6.6)], 3, 3, W1); o.line([(6, 8), (25, 8)], B2)
    o.line([(10, 10), (13, 13), (12, 16), (16, 17), (18, 14)], W2); o.table(18, 15, ('.f.', 'fff', '.f.'), dict(f=F4)); o.line([(19, 10), (21, 10)], W1); over(p, done(o, (W1, W2, F4))); return p
def socket():                                              # an empty setting: four iron claws round nothing
    p, q = niche(); o = new(); m = o.blob(ring((15.5, 15.4), 10), S3); o.blob([(3, 9), (3, 27), (22, 27), (21, 23), (12, 21), (9, 12), (11, 7)], S2, m); o.line([(7, 19), (11, 23), (15, 25)], S1, m, True); h = o.blob(ring((15.5, 15.4), 6.6), INK); o.blob([(9, 11), (15.5, 7), (22, 11), (19, 11), (15.5, 10), (12, 11)], W2, h)
    for a in (90, 180, 270, 0): o.blob([at((15.5, 15.4), a)(k) for k in ((8, 1.7), (8, -1.7), (3.6, 0, 1))], S1 if a in (90, 180) else S2, m)
    over(p, done(o, (S1,))); return p
def bundle():                                              # a tied rag full of sparks: they show through the cloth
    p, q = niche(); o = new(); m = o.blob([(15, 18), (9, 15), (5.6, 9), (8, 5), (15.5, 4.4), (23, 5), (25.6, 9), (22, 15), (16, 18)], W2); o.blob([(14, 17.6), (9, 14), (6.4, 9), (9, 7), (11, 12)], W1, m); o.blob([(14, 17), (10, 24), (13, 22.6), (15, 26, 1), (17, 22.6), (21.6, 24), (17, 17)], W1); o.blob([(16, 17), (17, 23), (21.6, 24)], W2)
    for x, y in ((12, 11), (19, 11), (15, 7), (22, 7)): o.table(x - 1, y + 2, ('.w.', '.w.', 'wow', '.g.') if x != 15 else ('...', '.w.', 'wog', '.g.'), dict(w=B1, o=F3, g=G))
    o.tube([(12.4, 17.6), (19, 17.6)], 2, 2, B2); o.line([(19, 17), (21, 14)], B2); over(p, done(o, HOT + (B1, B2, G))); return p
# ---- the save slot: his lit hearth, in the iron ring ----
def slot():
    p, q = ability(); o = new(); fire(o, 15.5, 14, 90, 1.25); over(p, done(o)); o = new(); m = o.blob([(4.4, 14, 1), (26.6, 14, 1), (24, 8.6), (19, 6), (12, 6), (7, 8.6)], S3); o.blob([(4.4, 14, 1), (15, 14, 1), (12, 9), (11, 6), (6, 9)], S2, m); o.line([(5, 13), (26, 13)], S1, m); o.blob([(13, 6.6, 1), (18, 6.6, 1), (17, 4.4), (20.6, 2.6, 1), (10.4, 2.6, 1), (14, 4.4)], S3); o.line([(11, 3), (15, 3)], S2); done(o, (S1, S2)); o.line([(12, 14), (19, 14)], F3); o.line([(14, 14), (17, 14)], F2); over(p, o); return p
# ---- coins: no frame, and nothing in them smaller than two dots ----
G = 'e0b25c'                                               # old gold, the shade of a spark
def star(p, x, y, s=1., core=1.5):                         # a spark: four points, no two alike, and a crumb of ember in the middle
    t = at((x, y), 7, s); m = p.blob([t(k) for k in ((-.4, 15, 1), (2.8, 3.4, 1), (11.6, 1, 1), (3, -3, 1), (.6, -11.4, 1), (-3, -2.8, 1), (-13.6, -.6, 1), (-2.8, 3.4, 1))], B1, None, True); p.blob([t(k) for k in ((0, 0, 1), (11.6, 1, 1), (3, -3, 1), (.6, -11.4, 1), (-1, -4, 1))], G, m, True); return m
def lumen():                                               # a spark: what flies out of the beaten. Pale, so that it is never taken for his fire
    p = new(); star(p, 16, 14.6, 1.06); p.blob(ring((16, 15), 5), B1); p.blob([(12, 12), (16, 10), (20.6, 12), (21, 16), (18, 13)], G); p.blob(ring((16, 15), 2.1), F3); p.blob(box(15, 15, 16, 16), F2, None, True); m = p.full(); outline(p, INK); e = shift(p.full(), 1, 0) | shift(p.full(), -1, 0) | shift(p.full(), 0, 1) | shift(p.full(), 0, -1); p.a[e & ~p.full()] = INK; return p
def shard():                                               # a splinter of cinder, still burning inside
    p = new(); m = p.blob([(19, 31, 1), (25, 21, 1), (22, 8, 1), (13, .4, 1), (7, 9, 1), (9, 22, 1)], S3, None, True); p.blob([(19, 31, 1), (9, 22, 1), (7, 9, 1), (12, 13, 1), (15, 22, 1)], S2, m, True); p.blob([(19, 31, 1), (9, 22, 1), (13, 21, 1)], S1, m, True); p.blob([(19, 30, 1), (21, 21), (18, 14), (18.6, 8), (13, 2, 1), (14, 9), (13, 15), (16, 22)], F4, m); p.blob([(18.6, 27, 1), (19, 20), (16.6, 14), (17, 9), (14, 5, 1), (15, 14), (17, 20)], F2, m); outline(p, INK); return p
ITEMS = 'chart socket emberheart lastlight greedy swift kindling blade katana spear fists glide lantern dive'.split()
ONE = {'CinderShard': 'shard', 'Icon_Lumen': 'lumen', 'LumenBundle': 'bundle', 'Projectile': 'shot', 'Vent': 'vent', 'CoreAbilities/Dash': 'dash', 'CoreAbilities/DoubleJump': 'double', 'CoreAbilities/WallClimb': 'wall', 'Talismen/Dash+1': 'dash1', 'Talismen/HealthUpgrade': 'health', 'Health/Icon_Health_Shell': 'slot'}
def squint(im, n=16): a = np.asarray(im.convert('RGBA')).astype(float); al = a[..., 3:] / 255; k = 32 // n; v = (a[..., :3] * al).reshape(n, k, n, k, 3).mean((1, 3)); return Image.fromarray(v.astype('u1'))
if __name__ == '__main__' and len(sys.argv) > 2:           # a look: round number, then the names
    L = [image(globals()[n]()) for n in sys.argv[2:]]; c = min(len(L), 6); r = -(-len(L) // c); o = Image.new('RGB', (c * 34 * 8, r * 42 * 8 + 0), (12, 11, 16))
    for i, q in enumerate(L): x, y = i % c * 272, i // c * 336; b = big(q, 8); o.paste(b, (x + 8, y + 8), b); o.paste(q, (x + 8, y + 276), q); b = big(squint(q), 2); o.paste(b, (x + 60, y + 276)); b = squint(q); o.paste(b, (x + 110, y + 284)); print(sys.argv[2 + i], len([k for k in q.getcolors(99) if k[1][3]]), end=' | ')
    o.save(f'{D}/looks/round_{sys.argv[1]}.png')
elif __name__ == '__main__':                                 # the files, under their old names, sizes and cell order; then the looks
    P = {n: image(globals()[n]()) for n in ITEMS + list(ONE.values())}; sh = Image.new('RGBA', (1024, 1024)); OLD = f'{ROOT}/Assets/Sprites/Icons/'
    for i, n in enumerate(ITEMS): sh.paste(big(P[n], 8), (i % 4 * 256, i // 4 * 256))
    sh.save(f'{D}/Items.png', optimize=True); old = {}; o = Image.open(OLD + 'Items.png').convert('RGBA')
    for i, n in enumerate(ITEMS): old[n] = o.crop((i % 4 * 256, i // 4 * 256, i % 4 * 256 + 256, i // 4 * 256 + 256))
    for f, n in ONE.items(): os.makedirs(os.path.dirname(f'{D}/{f}.png'), exist_ok=True); big(P[n], 8).save(f'{D}/{f}.png', optimize=True); old[n] = Image.open(f'{OLD}{f}.png').convert('RGBA')
    for n, q in P.items(): k = len([c for c in q.getcolors(99) if c[1][3]]); assert k <= 14 and {c[1][3] for c in q.getcolors(99)} <= {0, 255}, (n, k)
    KIND = [['dash', 'double', 'wall', 'glide', 'dive', 'lantern', 'vent', 'shot'], ['emberheart', 'lastlight', 'greedy', 'swift', 'kindling', 'dash1', 'health', 'slot'], ['blade', 'katana', 'spear', 'fists', 'chart', 'socket', 'bundle', 'lumen', 'shard']]; BG = (8, 9, 12)
    def block(S_, new_, k, n=0):
        w = 32 * k + 4 * k; b = Image.new('RGB', (9 * w, 3 * w), BG)
        for r, row in enumerate(KIND):
            for c, m in enumerate(row): q = big(S_[m], k) if new_ else S_[m].resize((32 * k,) * 2, Image.LANCZOS); b.paste(q, (c * w + 2 * k, r * w + 2 * k), q)
        return b
    B = [block(S_, n, k) for k in (4, 2, 1) for S_, n in ((old, False), (P, True))]; w4, h4 = B[0].size; o = Image.new('RGB', (w4 * 2 + 60, h4 + B[2].height + 30 + 260), BG)
    o.paste(B[0], (10, 10)); o.paste(B[1], (w4 + 50, 10)); y = h4 + 24; o.paste(B[2], (10, y)); o.paste(B[3], (w4 + 50, y)); o.paste(B[4], (B[2].width + 40, y)); o.paste(B[5], (w4 + 50 + B[3].width + 30, y)); y += B[2].height + 10; x = 10      # and the squint: sixteen dots each, old on top
    for row in KIND:
        for n in row: a = Image.new('RGBA', (256, 256), BG + (255,)); a.alpha_composite(old[n]); a = a.convert('RGB').resize((16, 16), Image.BOX); b = Image.new('RGBA', (32, 32), BG + (255,)); b.alpha_composite(P[n]); b = squint(b); o.paste(big(a, 5), (x, y)); o.paste(big(b, 5), (x, y + 90)); o.paste(a, (x + 30, y + 190)); o.paste(b, (x + 30, y + 215)); x += 100
    o.save(f'{D}/icons_before_after.png')
    u = Image.open(f'{ROOT}/Temp/town/ui_sheet.png').convert('RGB').crop((0, 1080, 960, 1620)); v = u.copy()          # the real panel, with the icons laid where they lie in it
    for n, x in zip(('dash', 'double', 'wall', 'dive', 'glide', 'lantern'), (256, 296, 337, 377, 417, 457)): v.paste((6, 9, 8), (x - 26, 168, x + 26, 220))
    for n, x in zip(('dash', 'double', 'wall', 'dive', 'glide', 'lantern'), (238, 283, 328, 373, 418, 463)): q = P[n]; v.paste(q, (x - 16, 178), q)
    v.paste((6, 9, 8), (234, 305, 282, 352)); v.paste(P['blade'], (241, 312), P['blade']); v.paste((24, 40, 22), (905, 32, 930, 58)); c = squint(P['lumen']); a = P['lumen'].resize((16, 16), 0); v.paste(c, (908, 36), a); o = Image.new('RGB', (960, 1084)); o.paste(u, (0, 0)); o.paste(v, (0, 544)); o.save(f'{D}/looks/on_the_panel.png'); print('ok', len(P))
