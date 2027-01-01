# THE MERCHANT, a marabou who walks behind the dead. Bent double: what was theirs is on his back, and his own wick goes before him on a stick.
#   python3 traveller.py n -> traveller_0..2.png (64x100, feet on the lowest row, as before), looks/traveller_n.png
from folk import *
INK = '24212b'; C1, C2, C3 = '8b8c68', '5a604f', '373b3d'; P1, P2 = 'e6dabd', 'ab9478'; W1, W2, W3 = 'a5764a', '6d4a38', '45312d'; G1, G2 = '7db0a0', '3c6060'; M1, M2 = 'c3c0b4', '73747c'; F1, F2 = 'fff0b0', 'f09a36'; RD = '8e4038'
def box(p, x0, y0, x1, y1, c): return p.blob([(x0 - .5, y0 - .5), (x1 + .5, y0 - .5), (x1 + .5, y1 + .5), (x0 - .5, y1 + .5)], c, None, True)
def new(): return Pic(64, 100, 28, 98)
def over(a, b): m = b.full(); a.a[m] = b.a[m]
def part(p, f, keep=()): q = new(); f(q); tidy(q, 3, keep); outline(q, INK); over(p, q)
def merchant(up=0, sag=0, sw=0, look=0):
    p = new(); s = -sag
    def clock(q): q.blob([(-17 + 6.2 * np.cos(a), 25 + s + 6.2 * np.sin(a)) for a in np.arange(16) * np.pi / 8], W2); q.blob([(-17 + 4.4 * np.cos(a), 25 + s + 4.4 * np.sin(a)) for a in np.arange(16) * np.pi / 8], P1); q.line([(-17, 25 + s), (-17, 28 + s)], INK); q.line([(-17, 25 + s), (-15, 24 + s)], INK); q.line([(-20, 30 + s), (-15, 31 + s)], W1)
    def frame(q): q.tube([(-13, 15 + s), (-12, 41 + s)], 2, 2, W2); q.tube([(3, 20 + s), (4, 42 + s)], 2, 2, W2)
    def chest(q): m = q.blob([(-14, 22 + s, 1), (-13, 30 + s, 1), (6, 31.6 + s, 1), (6, 24 + s, 1)], W2, None, True); q.blob([(-14, 28 + s, 1), (-13, 31 + s, 1), (6, 32 + s, 1), (6, 29.6 + s, 1)], W1, m, True); q.line([(-8, 23 + s), (-8, 30 + s)], W3); q.line([(1, 24 + s), (1, 31 + s)], W3); box(q, -4, 26 + s, -3, 27 + s, M1)
    def roll(q): q.tube([(-13, 33 + s), (6, 34 + s)], 5, 5, RD); q.line([(-13, 35 + s), (5, 36 + s)], P2); q.tube([(-8, 31 + s), (-8, 36 + s)], 1.9, 1.9, W3); q.tube([(1, 31.6 + s), (1, 36.6 + s)], 1.9, 1.9, W3)
    def cage(q):                                          # its door hangs open
        for x in (-11, -8, -5, -2): q.line([(x, 37 + s), (x, 43 + s), (round(x * .55 - 2.9), 46 + s)], M1 if x < -6 else M2)
        q.tube([(-12, 37 + s), (-1, 37 + s)], 2, 2, M1); q.line([(-11, 43 + s), (-2, 43 + s)], M2); q.line([(-7, 47 + s), (-6, 47 + s)], M1)
    def bottle(q, x, y, c, d): m = q.blob([(x - 2.4, y, 1), (x - 2.6, y + 5), (x - 1, y + 7), (x - 1, y + 9.4, 1), (x + 1, y + 9.4, 1), (x + 1, y + 7), (x + 2.6, y + 5), (x + 2.4, y, 1)], d); q.line([(x - 1, y + 1), (x - 1, y + 5)], c); q.line([(x - 2, y + 1), (x - 2, y + 4)], c); box(q, x - 1, y + 8, x + 1, y + 9, W1)
    part(p, frame); part(p, clock, (INK, W1)); part(p, cage, (M2, M1)); part(p, roll, (P2, W3)); part(p, lambda q: bottle(q, 3, 36 + s, G1, G2), (G1,)); part(p, chest, (W3,))
    # legs, dry sticks with the joint behind
    for dx, a, b in ((4, P2, W2), (-4, P1, C3)): part(p, lambda q: (q.tube([(-1 + dx, 14), (-3 + dx, 7.6)], 4, 2.2, b), q.tube([(-3 + dx, 7.6), (0 + dx, .6)], 1.9, 1.7, a), q.line([(-2 + dx, 0), (5 + dx, 0)], a)), (P2, P1))
    def body(q):
        m = q.blob([(-12, 15), (-12, 20), (-6, 24), (3, 24.6), (10, 22), (12.6, 17.6), (9, 13), (4, 11, 1), (2, 13), (-1, 8.6, 1), (-3.6, 11.6), (-7, 6.6, 1), (-9, 10.6), (-13, 7, 1)], C2); q.blob([(-12, 18), (-6, 24), (3, 25), (11, 22.6), (8, 20.4), (0, 21), (-7, 19)], C1, m); q.blob([(-13, 6), (-11, 13), (-4, 12.6), (4, 13), (10, 15), (6, 8), (-6, 4)], C3, m); [q.line(l, C3, m) for l in ([(-7, 18), (-8, 12)], [(0, 18), (0, 12)])]; q.tube([(5, 25), (3, 19), (6, 14)], 2, 2, W3, m)
    part(p, body, (C3,))
    def boot(q): q.line([(-19, 20 + s), (-19 + sw, 15)], P2); x = -20 + sw; q.blob([(x - 2, 15.6, 1), (x - 2, 8, 1), (x + 4.6, 8, 1), (x + 4.4, 10.4), (x + 1.6, 11.4, 1), (x + 1.6, 15.6, 1)], W3); q.line([(x - 1, 15), (x - 1, 10)], W2); q.line([(x - 2, 8), (x + 4, 8)], M2)
    part(p, boot, (P2, W2, M2))
    # his wick, on a stick that leaves the load over his head
    part(p, lambda q: q.tube([(2, 30 + s), (15, 38 + s), (27, 38 + s)], 1.9, 1.7, W1)); x, y = 28 + sw, 26 + s
    part(p, lambda q: (q.line([(27, 38 + s), (x, y + 9)], P2), box(q, x - 3, y, x + 3, y + 7, F2), q.blob([(x - 1.6, y), (x - 1.6, y + 3), (x, y + 6.6, 1), (x + 1.6, y + 3), (x + 1.6, y)], F1), q.line([(x - 3, y), (x - 3, y + 7)], M2), q.line([(x + 3, y), (x + 3, y + 7)], M2), box(q, x - 3, y + 7, x + 3, y + 8, M1), box(q, x - 3, y - 1, x + 3, y, M2)), (P2, M2, M1, F1, F2))
    # the neck comes out under it all: bare, folded, with a dirty ruff; then the head with the long tool
    h = (17.6, 20.6 + up); part(p, lambda q: (q.tube([(8, 19), (12, 14.6 + up * .5), (16.4, 18 + up)], 5, 3.6, W2), q.line([(9, 20.4), (12.4, 16.4 + up * .5), (15, 18 + up)], P2)), (P2,)); part(p, lambda q: (q.blob([(3, 22), (6, 25), (10, 23), (11.6, 19, 1), (9.4, 18.6), (8.4, 15, 1), (6.4, 17.6), (3.6, 16.4, 1)], M1), q.blob([(3, 15), (5.4, 19), (9.6, 19.8), (12, 18), (8, 13)], M2, q.full())))
    t = at(h, -24 + up * 3)
    def head(q): q.blob([t(k) for k in ((2.4, 2.4, 1), (7, 1.8), (17, -2.6, 1), (8, -3), (1.6, -3.2, 1))], P1); q.blob([t(k) for k in ((1.6, -3.2, 1), (8, -3.2), (17, -2.6, 1), (8, -1.2), (2, -1.2, 1))], P2); q.blob([t(k) for k in ((-4.2, -.6), (-2.6, 3.4), (1.6, 3.8), (4, 1.6), (3, -2.6), (-1, -3.6))], W2); q.blob([t(k) for k in ((-3.8, .8), (-2.2, 3.6), (1.6, 4), (3, 2.6), (0, 1.6))], P2); q.line([t((4, -1.3)), t((12, -2.2))], W3); q.line([t((-4, 2.4)), (h[0] - 7, h[1] + 3.6)], M2)
    part(p, head, (W3, P2, M2)); e = t((1.4, .2)); X, Y = round(e[0]), round(e[1]); [p.dot(X + i, Y + 1, INK) for i in (-2, -1, 0, 1)]; [p.dot(X + i, Y, c) for i, c in (((-1, F2), (0, INK)) if look < 0 else ((-1, INK), (0, F2)))]
    # one hand on a short stick
    part(p, lambda q: q.tube([(15.6, 12), (17, 0)], 1.9, 1.9, W2)); part(p, lambda q: (q.tube([(7, 16), (9, 11.6), (15, 11.4)], 4.4, 2.6, C2), q.line([(7, 17), (9, 13), (13, 12.4)], C1), q.tube([(14, 11.4), (16.6, 11.6)], 2.6, 2.6, P2)), (C1,))
    return p
FR = [lambda: merchant(), lambda: merchant(up=2, sw=-1, look=-1), lambda: merchant(up=-1, sag=1, sw=0)]
if __name__ == '__main__':
    L = [image(f()) for f in FR]; o = Image.new('RGB', (64 * 3 + 40, 58), (198, 135, 60)); h = hero(); paste(o, h, 2, 57 - h.height)
    for i, q in enumerate(L): q.save(f'{HERE}/traveller_{i}.png', optimize=True); b = q.getbbox(); print(q.size, b, 'high', b[3] - b[1], 'colours', len([c for c in q.getcolors(99) if c[1][3]])); paste(o, q, 36 + i * 64, 57 - 100)
    big(o, 7).save(f'{HERE}/looks/traveller_{sys.argv[1]}.png')
