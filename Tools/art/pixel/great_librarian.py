# The Librarian as she is in her own book: too big for it. She leans in over the edge of the page like somebody over a desk, and only a head, a wing and a pen ever fit.
#   py -3 great_librarian.py  -> Assets/Sprites/Pixel/Foes/{GreatLibrarian,GreatWords}.png, sheets/foes/*.json, Places/Book/{great_pen,great_bill,great_pupil,great_stop,great_round,great_glint,great_shadow,great_streak}.png, looks in Temp/small_foes/
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image; from scipy import ndimage as nd
import worlds as w; from worlds import Pic, edge, curve
from street_foes import out, spark, turn, ROOT
from book_foes import INK, INKD, INKL, RED, REDL, REDD, GOLD, GOLDL, PAPER, WHITE, disc
from librarian import S0, S1, S2, S3, S4, H0, H1, H2, H3, EYE
W, H, PX, PY = 416, 264, 96, 40; K = 3.3                # PX, PY: where her neck comes over the edge of the page
EX, EY = 1.5, -2.6                                      # her eye, seen from the middle of the head

def plume(p, a, b, wide, c, light, dark, ribs=5):       # one feather: a shaft, two sides, a few splits
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(*d); d /= L; n = np.array((-d[1], d[0])); q = lambda u, v: tuple(a + d * u * L + n * v * wide)
    m = p.poly(curve([q(0, 0), q(.18, .7), q(.55, 1), q(.86, .7), q(1, 0), q(.86, -.6), q(.5, -.9), q(.16, -.6)], 6).tolist(), c); p.put(m & edge(m, 1), light); p.put(m & edge(m, -1), dark); p.line([q(0, 0), q(.93, 0)], dark, 1); [p.line([q(.2 + i * .7 / ribs, 0), q(.3 + i * .7 / ribs, .8)], dark) for i in range(ribs)]; return m

def head(at=(150, 118), look=16., open_=0., crest=0., lid=0., glass=1, eye=EYE, glint=False, blot=False):
    w.size(W, H); p = Pic(); xx, yy = w.xx, w.yy; hx, hy = PX + at[0] - 40, PY + at[1] - 40; f = turn(hx, hy, look); F = lambda a, b: f(a * K, b * K)
    # the neck, from over the edge down to her head, feather upon feather
    n = curve([(PX - 96, PY - 26), (PX - 44, PY - 6), ((PX + hx) / 2 - 24, (PY + hy) / 2 - 2), (hx - 16, hy - 4)], 26); N = len(n)
    for i, (a, b) in enumerate(n): p.put(disc(a, b, 50 - 14 * i / N), S1)
    body = p.m.copy(); p.put(body & edge(body, 3, 1), S3); p.put(body & edge(body, -3, 0), S0)
    for i in range(2, N, 3):
        a, b = n[i]; q = n[min(i + 1, N - 1)]; g = np.arctan2(q[1] - b, q[0] - a) if i < N - 1 else 0; R = 46 - 14 * i / N
        for j in range(-3, 4):
            v = j / 3.4 * R; s = (a - np.sin(g) * v, b + np.cos(g) * v); L = 17 - abs(j); e = (s[0] + np.cos(g + .25 * j / 3) * L, s[1] + np.sin(g + .25 * j / 3) * L + 3); m = p.poly([(s[0] - 2, s[1] - 5), (s[0] + L * .6, s[1] - 5), e, (s[0] + L * .5, s[1] + 5), (s[0] - 2, s[1] + 5)]) & body
            p.put(m, (S1, S2)[(i // 3 + j) % 2] if j < 2 else S0); p.put(m & edge(m, -1), S0); j < 1 and p.put(m & edge(m, 1), S3 if j < -1 else S2)
    # slips she has put between her feathers so as not to lose the place
    for u, a, L, c in ((.24, 8, 34, PAPER), (.4, -6, 26, PAPER), (.55, 14, 30, RED), (.68, 2, 22, PAPER)):
        s = n[int(u * N)]; g = turn(s[0], s[1] + 20, a); q = p.poly([g(-6, 0), g(6, 0), g(6, L), g(0, L - (6 if c == RED else 0)), g(-6, L)], c); p.put(q & edge(q, -1), REDD if c == RED else 'b89c6c'); c == PAPER and [p.line([g(-4, 5 + j * 4), g(3 - j % 2 * 3, 5 + j * 4)], '8a80a8') for j in range(int(L / 5))]
    # the crest: every one of them is a pen she has worn out
    for i, (L, c) in enumerate(((78, S1), (92, WHITE), (76, S2), (98, WHITE), (70, S1))):
        g = F(-8 - i * .5, -6 + i * 1.7); a = np.deg2rad(look + 180 + 56 - i * 18 + crest * 13 * (1 - i * .25)); e = (g[0] + np.cos(a) * L * .8, g[1] + np.sin(a) * L * .8)
        plume(p, g, e, 6.5, c, 'ffffff' if c == WHITE else S3, 'c8b8a0' if c == WHITE else S0, 7); c == WHITE and p.line([g, (g[0] * .7 + e[0] * .3, g[1] * .7 + e[1] * .3)], INKD, 2)
    # the skull
    s = disc(hx, hy, 11.5 * K, 10 * K); p.put(s, S1); p.put(disc(*F(-1, -2), 9.8 * K, 7.8 * K), S2); p.put(disc(*F(-2, -5), 6.8 * K, 3.6 * K) & s, S3)
    for r_ in range(5):
        for j in range(9): a = np.deg2rad(look + 100 + j * 22 + r_ * 11); R = (10.4 - r_ * 1.7) * K; q = (hx + np.cos(a) * R, hy + np.sin(a) * R * .88); e = (q[0] + np.cos(a + .5) * 8, q[1] + np.sin(a + .5) * 8); p.line([q, e], (S0, S3, S1)[(j + r_) % 3], 2)
    p.put(s & edge(s, 2, 1), S4); p.put(s & edge(s, -2), S0)
    # the bill. It is as long as he could run in a second, and it shuts like a book
    if open_ > 0: g_ = turn(*F(4, 4), look + 26 * open_); G = lambda a, b: g_(a * K, b * K); p.poly([F(4, 0), F(31, 5), G(31, 3), G(3, 3)], '6a1c2a'); p.poly([F(8, 1), F(23, 3.5), G(21, 1), G(8, 1)], '3a0d1a'); p.poly(curve([G(5, 3.5), G(14, 1.2), G(24, 2.4), G(15, 3.8)], 6).tolist(), 'b04a4a')
    g_ = turn(*F(4, 3), look + 26 * open_); G = lambda a, b: g_(a * K, b * K)
    lo = p.poly(curve([G(-1, 0), G(12, 3), G(26, 2), G(35, 0), G(33, 5), G(20, 11), G(6, 10), G(-1, 5)], 14).tolist(), H1); p.put(lo & edge(lo, -3), H0); p.line(curve([G(2, 6), G(14, 9), G(29, 5.4)]).tolist(), 'b08850', 2); [p.line([G(4 + i * 3.4, 7.6 + (i % 3) * .5), G(6 + i * 3.4, 8 + (i % 2) * .5)], H0, 2) for i in range(8)]
    up = p.poly(curve([F(3, -9), F(12, -12), F(24, -10), F(35, -4), F(42, 5), F(42, 15), F(39, 10), F(33, 7), F(22, 7), F(10, 6), F(2, 4)], 18).tolist(), H2); band = p.poly(curve([F(3, 0), F(14, 1.5), F(26, 2), F(37, 5), F(34, 8), F(22, 8), F(10, 7), F(2, 5)], 12).tolist()) & up
    p.put(band, 'b98f50'); p.put(up & edge(up, 3, 1), H3); p.put(up & edge(up, -2), H0); p.line(curve([F(6, -7), F(20, -8), F(34, -1), F(40, 6)], 14).tolist(), H1, 2); p.line(curve([F(5, -9.4), F(14, -11), F(24, -9.2), F(33, -4.6)], 14).tolist(), 'fff2cc', 2)
    r = np.random.default_rng(7)
    for i in range(26): a, b = r.uniform(7, 36), r.uniform(-6, 5); L = r.uniform(1.5, 5); m = np.zeros_like(up); q0, q1 = F(a, b), F(a + L, b + .35 * L * (a / 30)); p.line([q0, q1], (H1, 'dcbc78', 'b98f50')[i % 3])
    for i in range(13): q = p.poly([F(7 + i * 2.2, 6.2 + (i > 8) * (i - 8) * .25), F(8.6 + i * 2.2, 6.3 + (i > 8) * (i - 8) * .25), F(7.6 + i * 2.2, 8.4 + (i > 8) * (i - 8) * .25)], H3); p.put(q & edge(q, -1), H1)
    p.put(up & disc(*F(43, 10), 11 * K), INK); p.put(up & disc(*F(44, 12), 7 * K), INKD); p.line(curve([F(35.5, -2), F(39, 3), F(40.4, 9)], 8).tolist(), INKL, 2); q = disc(*F(11, -8), 5, 3); p.put(q, H0); p.put(q & (yy > F(11, -8)[1]), INKD)
    # what she has written has run down her bill
    blot and (p.poly(curve([F(38, 12), F(40, 15), F(39, 24), F(37, 15)], 6).tolist(), RED), p.put(disc(*F(38.6, 25), 4), RED))
    # the eye behind its glass. The dark in it is a picture of its own: it goes where he goes
    e = F(EX, EY); p.put(disc(*e, 5.4 * K), S0); p.put(disc(*e, 4.4 * K), 'b08a3a'); p.put(disc(*e, 4. * K), eye); a = np.arctan2(yy - e[1], xx - e[0]); p.put(disc(*e, 4 * K) & (np.hypot(xx - e[0], yy - e[1]) > 2.6 * K) & (np.sin(a * 14) > .55), 'cfae50' if eye == EYE else 'd8d0c0')
    if lid: q = disc(*e, 4.6 * K) & (yy < e[1] - 4.6 * K + lid * 9.2 * K); p.put(q, S1); p.put(q & edge(q, -2), S0); p.put(q & (yy < e[1] - 4.6 * K + lid * 9.2 * K - 6) & ((yy.astype(int) // 5) % 2 == 0), S2)
    q = p.poly([F(-8, -8.6), F(9, -5.6), F(9, -3.6), F(-4, -5.2)], S0); p.line([F(-8, -8.8), F(9, -5.9)], S3, 2)
    if glass:
        d = np.hypot(xx - e[0], yy - e[1]); g = np.abs(d - 6.3 * K) < 2.2; p.put(g, GOLD); p.put(g & (yy < e[1] - 6), GOLDL); p.put(np.abs(d - 5.6 * K) < .7, '7a4a12')
        c = curve([F(-3, 3.5), (hx - 26, hy + 44), (hx - 60, hy + 34), (hx - 84, hy + 4)], 22); [p.put(np.abs(np.hypot(xx - a, (yy - b) * (1 if i % 2 else 1.8)) - 3) < 1, GOLD if i % 3 else GOLDL) for i, (a, b) in enumerate(c[::3])]
        if glass > 1: [p.line([e, (e[0] + np.cos(a) * 6 * K, e[1] + np.sin(a) * 6 * K)], 'ffffff', 1) for a in (-2.2, -.7, .4, 1.9)]; p.line([(e[0] - 9, e[1] - 6), (e[0] + 4, e[1] - 12)], 'ffffff')
        q = (d < 5.3 * K) & (np.abs((xx - e[0]) + (yy - e[1]) + 7) < 2); p.put(q & (eye != S0), 'fffbe0')
    glint and spark(p, e[0] + 2, e[1] - 2, 26)
    return out(p), e

A = (150, 118)
MOVES = dict(idle=[dict(), dict(at=(150, 120), look=17), dict(at=(149, 122), look=18), dict(at=(149, 120), look=17)], blink=[dict(lid=.5), dict(lid=1.)], write=[dict(at=(148, 114), look=6), dict(at=(150, 115), look=8, crest=.2), dict(at=(152, 116), look=9), dict(at=(150, 115), look=7, crest=.1)],
    read=[dict(at=(146, 108), look=2, open_=.35, crest=.5), dict(at=(144, 104), look=-4, open_=.7, crest=1.)], cry=[dict(at=(144, 104), look=-8, open_=.6, crest=.8, eye=WHITE), dict(at=(142, 98), look=-16, open_=1.15, crest=1.4, eye=WHITE)],
    tell=[dict(at=(142, 106), look=8, crest=.6), dict(at=(126, 92), look=-4, crest=1.2, open_=.3, eye=WHITE), dict(at=(122, 88), look=-6, crest=1.4, open_=.4, eye=WHITE, glint=True)],
    hurt=[dict(at=(132, 104), look=-12, open_=1., crest=1.5, eye=WHITE, glass=2), dict(at=(140, 112), look=4, open_=.5, crest=.8, lid=.35, glass=2)], idle2=[dict(glass=2), dict(at=(150, 120), look=17, glass=2), dict(at=(149, 122), look=18, glass=2), dict(at=(149, 120), look=17, glass=2)],
    bow=[dict(at=(146, 126), look=24, crest=-.4, lid=.3, glass=0), dict(at=(144, 132), look=30, crest=-.7, lid=.55, glass=0)])

def coat(p, n, r0, r1, seed=0, under=True):              # a neck or an arm: a line of discs from r0 to r1 thick, with feather over feather on it
    N = len(n); before = p.m.copy(); p.m[:] = False; [p.put(disc(a, b, r0 + (r1 - r0) * i / N), S1) for i, (a, b) in enumerate(n)]; body = p.m.copy(); p.put(body & edge(body, 3, 1), S3); p.put(body & edge(body, -3, 0), S0)
    for i in range(2, N, 3):
        a, b = n[i]; q = n[min(i + 1, N - 1)]; o = n[max(i - 1, 0)]; g = np.arctan2(q[1] - o[1], q[0] - o[0]); R = r0 + (r1 - r0) * i / N
        for j in range(-3, 4):
            v = j / 3.4 * R; s = (a - np.sin(g) * v, b + np.cos(g) * v); L = (17 - abs(j)) * max(.6, R / 46); u = np.array((np.cos(g), np.sin(g))); t = np.array((-u[1], u[0])); P = lambda x, y: tuple(np.array(s) + u * x + t * y)
            m = p.poly([P(-2, -5), P(L * .6, -5), P(L, 1), P(L * .5, 5), P(-2, 5)]) & body; p.put(m, (S1, S2)[(i // 3 + j + seed) % 2] if j < 2 else S0); p.put(m & edge(m, -1), S0); j < 1 and p.put(m & edge(m, 1), S3 if j < -1 else S2)
    p.m |= before; return body

def bill(p):                                            # straight down, the way it comes when she wants to put a full stop behind somebody: the point is the lowest thing in the picture
    xx, yy = w.xx, w.yy; X = w.W / 2.; L = w.H - 2; O = L - 248
    for i in range(int(O / 11) + 7): y = -6 + i * 11; [plume(p, (X + d * 11, y), (X + d * 13 + d, y + 26), 7, (S1, S2)[(i + d) % 2], S3 if d < 1 else S1, S0, 3) for d in (-3, -2, -1, 0, 1, 2, 3)]
    lo = p.poly(curve([(X + 6, O + 64), (X + 26, O + 76), (X + 33, O + 110), (X + 26, O + 170), (X + 12, L - 30), (X + 2, L - 16)], 14).tolist() + [(X, O + 80)], H1); p.put(lo & edge(lo, -3), H0); p.put(lo & edge(lo, 0, -2), H0)
    up = p.poly(curve([(X - 26, O + 60), (X - 36, O + 96), (X - 30, O + 150), (X - 14, L - 26), (X + 2, L), (X + 10, L - 24), (X + 8, O + 150), (X + 14, O + 96), (X + 10, O + 62)], 18).tolist(), H2); p.put(up & (xx > X - 2 + 4 * np.sin(yy / 40.)), 'b98f50'); p.put(up & edge(up, 3, 1), H3); p.put(up & edge(up, -2), H0); p.line(curve([(X - 14, O + 70), (X - 22, O + 110), (X - 16, O + 160), (X - 5, L - 26)], 12).tolist(), H1, 2); p.line(curve([(X - 30, O + 84), (X - 32, O + 110), (X - 27, O + 146)], 12).tolist(), 'fff2cc', 2)
    r = np.random.default_rng(5); [p.line([(x, y), (x + 1, y + r.integers(4, 14))], (H1, 'dcbc78', 'b98f50')[i % 3]) for i, (x, y) in enumerate(zip(r.uniform(X - 24, X + 4, 22), r.uniform(O + 80, L - 60, 22)))]
    q = up & (yy > L - 40 + np.abs(xx - X) * .7); p.put(q, INK); p.put(q & (xx > X + 1), INKD); p.line([(X - 9, L - 34), (X - 2, L - 8)], INKL, 2); p.put(disc(X - 20, O + 82, 3, 5), H0)
    p.put(disc(X - 32, O + 54, 9), S0); p.put(disc(X - 32, O + 54, 7), WHITE); p.put(disc(X - 31, O + 56, 3), INKD); g = np.abs(np.hypot(xx - X + 32, yy - O - 54) - 11) < 1.6; p.put(g, GOLD); p.put(g & (yy < O + 50), GOLDL)

TX = 24                                                 # where the point of the pen is, from the left
def pen(p):                                             # her newest one, and what holds it: a wing that comes in from outside the page, with three long fingers. The point is the lowest thing in the picture
    xx, yy = w.xx, w.yy; T = np.array((float(TX), w.H - 3)); D = np.array((.34, -.94)); N_ = np.array((D[1], -D[0])); q = lambda u, v: tuple(T + D * u + N_ * v); H_ = w.H
    # the sleeve: long feathers that hang from the arm, each behind the one before it
    arm = curve([q(58, -34), (TX + 128, H_ - 124), (TX + 196, H_ - 206), (TX + 268, H_ - 330), (TX + 300, -30)], 16); N = len(arm)
    for i in range(N - 2, 3, -3): a = arm[i]; L = 70 + 50 * np.sin(i / N * 2.6); g = np.deg2rad(72 - 34 * i / N); plume(p, a, (a[0] + np.cos(g) * L, a[1] + np.sin(g) * L), 9, (S0, S1)[i // 3 % 2], S2, S0, 6)
    coat(p, arm[::-1], 40, 15, 1)
    # the pen
    m = p.poly(curve([q(46, 2), q(66, 15), (q(110, 21)), q(160, 17), q(196, 4), q(160, -9), q(110, -12), q(66, -8)], 16).tolist()); cut = np.zeros_like(m)
    for u in (92, 128, 151): keep_ = p.m.copy(); cut |= p.poly([q(u, 24), q(u + 9, 24), q(u + 1, 6)]); p.m[:] = keep_
    m &= ~cut; p.put(m, WHITE); lo = m & (((xx - T[0]) * N_[0] + (yy - T[1]) * N_[1]) < 0); p.put(lo, 'd8cbb4'); p.put(m & edge(m, 2), 'ffffff'); p.put(m & edge(m, -1), 'b8a68c'); p.put(m & edge(m, 0, 1), 'b8a68c')
    for i in range(11): p.line([q(60 + i * 11, 0), q(70 + i * 11, 11 + (i % 3))], 'd8cbb4'); p.line([q(60 + i * 11, 0), q(69 + i * 11, -7)], 'b8a68c')
    p.line([q(20, 0), q(188, 0)], H1, 3); p.line([q(20, -1), q(170, -1)], H3); p.poly([q(0, 0), q(12, 4.6), q(30, 4), q(30, -4), q(12, -4.6)], INKD); p.line([q(4, 0), q(26, 0)], INKL, 2); p.poly([q(-1, 0), q(10, 3.4), q(16, 3.2), q(16, -3.2), q(10, -3.4)], RED); p.line([q(2, 1), q(13, 2)], REDL)
    for i, (u, th) in enumerate(((66, 13), (53, 13), (41, 12))):                      # fingers round the shaft
        a = q(u, 6); k = q(u + 8 - i * 3, -20); e = q(58 - (i - 1) * 4, -44); c = curve([a, k, e], 12); p.line(c.tolist(), S0, th + 3); p.line(c.tolist(), S1, th); p.line([(x - 1, y - 4) for x, y in c], S3, 2); p.put(disc(*a, 7.5), S0); p.put(disc(*a, 6.4), S1); p.put(disc(a[0] - 1, a[1] - 2, 3.4), S2); p.line([q(u, 11), q(u - 3, 1)], 'c8b070', 3)

def stop(p):                                            # the full stop behind HE IS
    r = 9 + .5 * np.sin(np.arctan2(w.yy - 13, w.xx - 13) * 5); d = np.hypot(w.xx - 13, w.yy - 13); p.put(d < r + 2, GOLDL); p.put(d < r + 1, INKD); p.put(d < r, RED); p.put((d < r) & (np.hypot(w.xx - 10, w.yy - 9) < 4), REDL); p.put((d < r) & (np.hypot(w.xx - 10, w.yy - 10) > 9.5), REDD)
def round_(p): d = np.hypot(w.xx - 95.5, w.yy - 95.5); a = np.arctan2(w.yy - 95.5, w.xx - 95.5); p.put(d < 88 + 5 * np.sin(a * 7) + 2 * np.sin(a * 17), 'ffffff')      # how far his flame reaches at night
def shadow_(p): d = np.hypot((w.xx - 31.5) / 31, (w.yy - 3.5) / 3.6); p.put(d < 1, RED); p.put(d < .82, INKD)
def streak_(p): p.put((w.yy == 1) & (w.xx > 4) & ((w.xx < 44) | (w.xx % 7 < 5)), WHITE); p.put((w.yy == 0) & (w.xx > 14) & (w.xx < 30), WHITE)
def glint_(p): spark(p, 15.5, 15.5, 14); p.put(np.hypot(w.xx - 15.5, w.yy - 15.5) < 4, WHITE)

def words():                                            # the words that come true, as big as a door
    AZ = 'ADEGHINORSTUW'; f = w.font('Cinzel-VariableFont_wght.ttf', 60); f.set_variation_by_axes([900]); CW, CH = 88, 60; wide = []; sheet = np.zeros((2 * CH, len(AZ) * CW, 4), 'u1')
    for r_ in (0, 1):                                   # 0 whole, 1 struck once: it is cracked and hangs
        for i, c in enumerate(AZ):
            w.size(CW, CH); p = Pic(); g = w.words(c, f); h, n = g.shape; m = np.zeros((CH, CW), bool); m[6:6 + h, 6:6 + n] = g; r_ or wide.append(n)
            if r_: x0 = 6 + n // 2; z = np.cumsum(np.random.default_rng(i).integers(-2, 3, CH)); m &= ~(np.abs(w.xx - x0 - z[w.yy.astype(int)] + 3) < 1.6)
            p.put(nd.binary_dilation(m, iterations=2), GOLDL); p.put(nd.binary_dilation(m), INKD); p.put(m, RED); p.put(m & edge(m, 2), REDL); p.put(m & edge(m, -2), REDD); r_ and p.put(nd.binary_dilation(~m & nd.binary_fill_holes(nd.binary_closing(m, iterations=3))) & m, 'ffb84a'); sheet[r_ * CH:r_ * CH + CH, i * CW:i * CW + CW] = out(p)
    im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/GreatWords.png'); json.dump(dict(cw=CW, ch=CH, cols=len(AZ), px=6, py=6, names=[c + '_0' for c in AZ] + [c + '_1' for c in AZ]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/GreatWords.json', 'w')); json.dump(dict(letters=AZ, wide=wide), open(f'{ROOT}/Tools/art/pixel/great_words.json', 'w')); return im
def single(name, a, b, fn): w.size(a, b); p = Pic(); fn(p); im = Image.fromarray(out(p), 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Places/Book/{name}.png'); return im

if __name__ == '__main__':
    F = [(f'{m}_{i}', *head(**k)) for m, l in MOVES.items() for i, k in enumerate(l)]; C = 5; sheet = np.zeros((-(-len(F) // C) * H, C * W, 4), 'u1')
    for i, (n, a, e) in enumerate(F): s = a[..., 3] > 0; (s[-1].any() or s[:, -1].any() or s[0, 200:].any()) and print('   touches the edge:', n); sheet[i // C * H:i // C * H + H, i % C * W:i % C * W + W] = a
    im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/GreatLibrarian.png'); json.dump(dict(cw=W, ch=H, cols=C, px=PX, py=PY, names=[n for n, _, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/GreatLibrarian.json', 'w'))
    json.dump(dict(eyes=[dict(name=n, x=(e[0] - PX) / 16, y=(PY - e[1]) / 16) for n, _, e in F], round=4. * K / 16), open(f'{ROOT}/Tools/art/pixel/great_eyes.json', 'w'))
    a = single('great_pen', 448, 350, pen); b = single('great_bill', 104, 304, bill); single('great_stop', 27, 27, stop); single('great_round', 192, 192, round_); single('great_glint', 32, 32, glint_); single('great_shadow', 64, 8, shadow_); single('great_streak', 64, 3, streak_); json.dump(dict(pen=[TX / 448., 2 / 350.]), open(f'{ROOT}/Tools/art/pixel/great_pen.json', 'w')); single('great_pupil', 16, 16, lambda p: (p.put(disc(7.5, 7.5, 6), INKD), p.put(disc(5.4, 5.4, 1.8), WHITE))); v = words()
    o = Image.new('RGB', (C * W, sheet.shape[0] + 380), (240, 228, 200)); o.paste(im, (0, 0), im); o.paste(a, (10, sheet.shape[0] + 10), a); o.paste(b, (400, sheet.shape[0] + 10), b); o.paste(v, (560, sheet.shape[0] + 60), v); o.save(f'{ROOT}/Temp/small_foes/GreatLibrarian_look.png'); print('GreatLibrarian', len(F), o.size)
