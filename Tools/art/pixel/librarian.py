# The Librarian: a shoebill in a coat of its own feathers. It stands still for hours and then it does one thing. In its wing the quill that has written all of this.
#   py -3 librarian.py  -> Assets/Sprites/Pixel/Foes/{Librarian,Words}.png, sheets/foes/*.json, Places/Book/{ink_quill,strip_bar}.png, looks in Temp/small_foes/
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, edge, curve
from street_foes import out, spark, turn, ROOT
from book_foes import INK, INKD, INKL, RED, REDL, REDD, GOLD, GOLDL, PAPER, WHITE, disc
S0, S1, S2, S3, S4 = '161a34', '272e52', '3d4872', '5c6a98', '8e9cc4'; H0, H1, H2, H3 = '5a3c28', '9a7240', 'cda660', 'f0dca0'; EYE = 'f2e07a'
W, H, BX, BY = 232, 160, 108, 148; UP = 14           # UP: how much of it is leg

def quill(p, hand, a, L=44, wet=RED, bend=1.):            # hand: where it is held, a: where its point looks (0 right, 90 down)
    f = turn(*hand, a); tip, end = f(13, 0), f(-L, -5 * bend); mid = f(-L * .45, 2 * bend)
    up = [f(-6, -1), f(-L * .3, -5.5), f(-L * .7, -8), f(-L - 3, -7 * bend), f(-L * .8, 2), f(-L * .4, 4), f(-8, 2)]; p.poly(up, WHITE); p.poly([f(-8, 1), f(-L * .4, 1), f(-L * .8, 0), f(-L, -5 * bend), f(-L * .8, 2), f(-L * .4, 4)], 'd8cbb4'); [p.line([f(-L * k, -.5), f(-L * k - 5, -7)], 'd8cbb4') for k in (.35, .55, .75)]
    p.line(curve([tip, hand, mid, end]).tolist(), H1, 1); p.line([f(13, 0), f(7, -1)], INKD, 2); p.line([f(15, 0), f(11, 0)], wet, 2)

def librarian(legs=((-7, 0), (8, 0)), bob=0., lean=0., head=(14, -66), look=18., open_=0., arm=None, nib=60., eye=EYE, glint=False, crest=0., wing=0., low=0., glass=True, wet=RED, back=0., hand2=False):
    w.size(W, H); p = Pic(); xx, yy = w.xx, w.yy; bx, by = BX + lean, BY - 33 - UP + bob; hx, hy = BX + head[0] + lean * .3, BY + head[1] - UP + bob
    t = turn(bx, by, -12 + lean * .9 + back)
    # legs like two reeds, and toes that lie on the line without bending it
    for (fx, fy), z, c, c2 in zip(legs, (-4, 5), (S0, S1), (S1, S3)):
        f = (BX + fx, BY - fy); k = ((bx + z + f[0]) / 2 - 5, (by + 12 + f[1]) / 2 + 1); p.line([(bx + z, by + 8), k], c, 4); p.line([k, f], c, 3); p.line([(k[0] + 1, k[1]), (f[0] + 1, f[1])], c2); p.put(disc(*k, 2.6), c); [p.line([(f[0], f[1] - 1), (f[0] + d, f[1])], c, 2) for d in (-7, 6, 12)]
    # the coat: broad at the shoulder, in rags at the hem
    if wing > 0:
        a, b, c = np.array(t(6, -16)), np.array(t(-10 - wing * .5, -27 - wing)), np.array(t(-30 - wing * 1.2, -22 - wing * 1.7)); n = 13
        for i in range(n): k = (i + .3) / n; q = a + (b - a) * k * 2.4 if k < .42 else b + (c - b) * (k - .42) / .58; L = 26 + 10 * np.sin(k * 3) + wing * .3; g = np.deg2rad(118 + k * 42); e = q + np.array((np.cos(g) * L, np.sin(g) * L)); v = np.array((3.4, 1.2)); p.poly([tuple(q - v), tuple(q + v), tuple((q + e) / 2 + v * 1.1), tuple(e), tuple((q + e) / 2 - v)], (S0, S1)[i % 2]); p.line([tuple(q), tuple(e - (e - q) * .12)], (S1, S2)[i % 2])
        q = curve([tuple(a), tuple(b), tuple(c)]).tolist(); p.line(q, S1, 6); p.line([(x, y - 2) for x, y in q], S3, 2)
    body = p.poly(curve([t(12, -22), t(2, -27), t(-12, -20), t(-20, -4), t(-23, 12), t(-19, 20), t(-8, 17), t(4, 18), t(13, 10), t(17, -4), t(16, -15)], 10).tolist(), S1); r = np.random.default_rng(4)
    for i in range(7): x = -21 + i * 5; a = t(x + 3, 10); e = t(x - 2 + (i % 2) * 2, 24 + (i * 5) % 7 - i); p.poly([t(x, 9), t(x + 6, 9), e], S1 if i % 2 else S0); p.line([a, e], S2)
    for row in range(5):                                 # rows of feathers, each lying over the next
        v = -18 + row * 7
        for i in range(8 - row // 3): u = -15 + i * 4.6 - row * 1.1 + (row % 2) * 2; a = t(u, v); q = t(u - 1.6, v + 7); m = p.poly([t(u - 2.4, v), t(u + 2.4, v), t(u + 1.6, v + 6), q, t(u - 3, v + 5)]) & body; p.put(m, S2 if (i + row) % 3 else S1); p.put(m & edge(m, -1), S0); u > 2 - row and p.put(m & edge(m, 1), S3)
    p.put(body & edge(body, 1, 1), S3); chest = p.poly([t(13, -18), t(17, -8), t(15, 6), t(9, 13), t(8, -2)]) & body; p.put(chest, S2); [p.line([t(12, -12 + i * 6), t(14.4, -6 + i * 6)], S4) for i in range(4)]
    # slips of paper it has put between its feathers so as not to lose the place, and one ribbon
    for u, v, a, L in ((-12, -10, 24, 9), (-5, 3, 12, 10), (-17, 6, 30, 8), (4, 8, 4, 8)): f = turn(*t(u, v), a); q = p.poly([f(-2.4, 0), f(2.4, 0), f(2.6, L), f(-2, L - 1)], PAPER); p.put(q & edge(q, -1), 'b89c6c'); [p.line([f(-1.4, 2.4 + j * 2.4), f(1.4, 2.4 + j * 2.4)], '8a80a8') for j in range(int(L / 2.6))]
    p.line(curve([t(8, -20), t(10, -6), t(6, 8), t(9, 20)]).tolist(), RED, 2); p.line(curve([t(7, -20), t(9, -6), t(5, 8)]).tolist(), REDL, 1)
    # neck: thick, drawn in
    n = curve([t(6, -18), (bx + 13 + lean * .3, by - 24), ((bx + hx) / 2 + 1, (by - 22 + hy) / 2 - 4), (hx - 6, hy + 1)]); [p.put(disc(a, b, 8.6 - 2.4 * i / len(n)), S1) for i, (a, b) in enumerate(n)]; [p.put(disc(a - 2.6, b - 2.6, 4.4 - 1.4 * i / len(n)), S2) for i, (a, b) in enumerate(n)]
    for i in range(6): a, b = n[min(len(n) - 1, 3 + i * len(n) // 9)]; p.line([(a + 5, b + 1), (a + 3, b + 8 + i % 3)], S3 if i % 2 else S2, 2)
    f = turn(hx, hy, look)
    # the crest: feathers it has written with
    for i, (L, c) in enumerate(((17, S1), (20, WHITE), (16, S2), (21, WHITE))): g = f(-7 - i * .6, -5 + i * 2); a = np.deg2rad(look + 180 + 52 - i * 20 + crest * 14 * (1 - i * .3)); e = (g[0] + np.cos(a) * L, g[1] + np.sin(a) * L); p.line([g, e], c, 3 if c == WHITE else 2); c == WHITE and (p.line([g, e], 'd8cbb4', 1), p.line([(e[0] - np.cos(a) * 4, e[1] - np.sin(a) * 4), e], INK, 2))
    p.put(disc(hx, hy, 11.5, 10), S1); p.put(disc(hx - 1, hy - 2, 9.6, 7.6), S2); p.put(disc(hx - 2, hy - 5, 6.4, 3.4), S3)
    # the bill. It is as big as a shoe and it shuts like a book
    if open_ > 0: g = turn(*f(4, 4), look + 26 * open_); p.poly([f(4, 0), f(30, 4), g(30, 3), g(4, 3)], '6a1c2a'); p.poly([f(8, 1), f(22, 3), g(20, 1), g(8, 1)], '3a0d1a')
    g = turn(*f(4, 3), look + 26 * open_); p.poly(curve([g(-1, 0), g(12, 3), g(26, 2), g(35, 0), g(33, 5), g(20, 11), g(6, 10), g(-1, 5)], 6).tolist(), H1); p.line(curve([g(2, 8), g(14, 11), g(29, 7)]).tolist(), H0)
    up = p.poly(curve([f(3, -9), f(12, -12), f(24, -10), f(35, -4), f(42, 5), f(42, 15), f(39, 10), f(33, 7), f(22, 7), f(10, 6), f(2, 4)], 8).tolist(), H2); p.put(up & edge(up, 1), H3); p.put(up & edge(up, -1), H0); p.line(curve([f(6, -7), f(20, -8), f(34, -1), f(40, 6)]).tolist(), H1); [p.line([f(a, b), f(a + 3, b + 1.4)], H1) for a, b in ((12, -3), (18, -1), (24, 0), (15, 3), (28, 3), (21, -5))]; [p.line([f(a, 6.6), f(a + 1.4, 9)], H3) for a in range(14, 34, 4)]
    p.put(up & disc(*f(43, 10), 11), INK); p.put(up & disc(*f(44, 12), 7), INKD); p.put(disc(*f(10, -8.4), 1.1), H0)
    e = f(1.5, -2.6); p.put(disc(*e, 4.4), S0); p.put(disc(*e, 3.1), eye); p.put(disc(e[0] + .8, e[1] + .4, 1.05), INKD); p.poly([f(-7, -7), f(8, -4.4), f(8, -2.6), f(-4, -4.4)], S0); p.line([f(-7, -7.6), f(8, -5.2)], S3)
    if glass: ring = (np.abs(np.hypot(xx - e[0], yy - e[1]) - 5.6) < .7); p.put(ring, GOLD); p.put(ring & (yy < e[1] - 2), GOLDL); q = curve([(e[0] - 1, e[1] + 6), ((e[0] + bx) / 2 + 4, (e[1] + by) / 2 + 4), t(12, -10)]); [p.put((np.abs(xx - a) < .8) & (np.abs(yy - b) < .8), GOLD if i % 3 else GOLDL) for i, (a, b) in enumerate(q) if i % 2]
    glint and spark(p, e[0] + 1, e[1] - 1, 11)
    # the near wing: shut, or a sleeve that holds the quill
    if arm is None:
        m = p.poly(curve([t(6, -17), t(-6, -19), t(-16, -6), t(-23, 12), t(-22, 18), t(-10, 10), t(4, -4)], 8).tolist(), S1); [p.line(curve([t(-2 - i * 3, -14 + i * 4), t(-9 - i * 3, -2 + i * 4), t(-15 - i * 2, 10 + i * 3)]).tolist(), S0 if i % 2 else S3, 1) for i in range(4)]; p.put(m & edge(m, 1), S3)
        g = turn(*f(-6, -4), look + 32); p.poly([g(-4, -2), g(-16, -6), g(-34, -4), g(-28, 1), g(-12, 2)], WHITE); p.line([g(6, 1), g(-34, -3)], H1); p.line([g(9, 1), g(4, 1)], wet, 2)      # behind the ear, where clerks keep theirs
    else:
        sh, hand = t(2, -15), (hx + arm[0], hy + arm[1]); el = (sh[0] + (hand[0] - sh[0]) * .5 + 5, sh[1] + (hand[1] - sh[1]) * .35 + 4); b = curve([sh, el, hand], 14); n = len(b)
        for i in range(0, n - 2, 2): k = i / n; q = b[i]; L = 25 - 13 * k; e = (q[0] - 7 + 3 * k, q[1] + L); p.poly([(q[0] - 3, q[1]), (q[0] + 3.4, q[1]), (q[0] + 1.6, q[1] + L * .6), e, (q[0] - 5, q[1] + L * .55)], (S1, S0)[i // 2 % 2]); p.line([(q[0], q[1]), (e[0] + 1, e[1] - 2)], S2)
        p.line(b.tolist() if hasattr(b, 'tolist') else b, S1, 7); p.line([(x - 1, y - 2) for x, y in b], S3, 2); quill(p, hand, nib, 40, wet); p.put(disc(*hand, 3.4), S1); [p.line([hand, (hand[0] + d, hand[1] + 3)], S3, 2) for d in (-2, 2, 4)]
    p.m &= yy <= BY + 1                                  # what is stuck in the line is not seen any more
    if low > 0: k = int(low); p.a = np.roll(p.a, k, 0); p.m = np.roll(p.m, k, 0) & (yy >= k); p.m &= yy <= BY + 1
    return out(p)

def puddle(k):                                           # what is left of it: feathers, slips and ink
    w.size(W, H); p = Pic(); xx, yy = w.xx, w.yy; r = np.random.default_rng(3); m = np.zeros((H, W), bool)
    for x, R, h in ((BX, 34, 7 - k * 2), (BX - 22, 18, 5 - k), (BX + 26, 22, 5 - k)): m |= (np.abs(xx - x) < R) & (yy > BY - h * np.sqrt(np.clip(1 - ((xx - x) / R) ** 2, 0, 1))) & (yy <= BY + 1)
    p.put(m, INKD); p.put(m & (yy < BY - 1), INK); p.put(edge(m, 1), INKL)
    for i in range(9): x, a = BX - 34 + i * 9 + r.integers(-3, 3), r.uniform(-40, 40); f = turn(x, BY - 3 - (i % 3) * 2 + k, a); p.poly([f(-7, 0), f(0, -2.4), f(8, 0), f(0, 2)], (S2, WHITE, S1)[i % 3]); p.line([f(-7, 0), f(8, 0)], S0 if i % 3 != 1 else 'b8a890')
    f = turn(BX + 17, BY - 8 + k, 12); p.poly(curve([f(-16, -5), f(0, -8), f(14, -3), f(19, 5), f(8, 5), f(-14, 5)], 6).tolist(), H2); p.line(curve([f(-16, -5), f(0, -8), f(14, -3), f(19, 5)], 6).tolist(), H3); p.poly([f(12, -2), f(19, 5), f(9, 4)], INK); p.line([f(-14, 1), f(10, 2)], H1); q = np.abs(np.hypot(xx - BX + 9, yy - BY + 5) - 4.6) < .8; p.put(q, GOLD); return out(p)

L4 = [((-13, 0), (13, 0)), ((-4, 0), (6, 9)), ((12, 0), (-10, 0)), ((5, 9), (-4, 0))]
MOVES = dict(idle=[dict(), dict(bob=1, look=20), dict(bob=2, look=21), dict(bob=1, look=19)], walk=[dict(legs=l, bob=-(i % 2) * 2, head=(16 - (i % 2) * 5, -66), look=16, lean=2) for i, l in enumerate(L4)],
    write=[dict(head=(12, -67), look=-12, arm=(33, -30), nib=22), dict(head=(13, -67), look=-9, arm=(38, -25), nib=34), dict(head=(14, -66), look=-5, arm=(43, -31), nib=18), dict(head=(13, -67), look=-8, arm=(37, -35), nib=10)],
    cross=[dict(head=(6, -69), look=-24, arm=(20, -40), nib=-20, back=-6, eye=WHITE), dict(head=(20, -60), look=6, arm=(50, -14), nib=38, lean=5, eye=WHITE), dict(head=(21, -59), look=10, arm=(52, -6), nib=52, lean=6, eye=WHITE)],
    read=[dict(head=(13, -69), look=-6, open_=.5, crest=.6), dict(head=(13, -70), look=-12, open_=.9, crest=1.)],
    tell=[dict(head=(4, -67), look=2, lean=-5, crest=.5), dict(head=(-6, -65), look=-8, lean=-10, bob=5, crest=1., wing=9, open_=.4, eye=WHITE), dict(head=(-10, -62), look=-12, lean=-13, bob=9, crest=1.3, wing=15, open_=.7, eye=WHITE, glint=True)],
    lunge=[dict(head=(40, -36), look=12, lean=19, bob=12, crest=-.5, wing=15, open_=.9, legs=((-24, 0), (8, 0)), eye=WHITE), dict(head=(45, -28), look=14, lean=23, bob=15, crest=-.6, wing=10, open_=.6, legs=((-28, 3), (12, 0)), eye=WHITE)],
    snap=[dict(head=(34, -40), look=26, lean=14, bob=8, crest=-.4, wing=6, open_=.8, legs=((-12, 0), (10, 0)), eye=WHITE), dict(head=(38, -32), look=34, lean=17, bob=11, crest=-.5, wing=4, open_=0, legs=((-12, 0), (10, 0)), eye=WHITE)],
    leap=[dict(head=(30, -50), look=34, lean=13, bob=-2, crest=-.4, wing=21, open_=.6, legs=((-16, 16), (0, 12)), eye=WHITE), dict(head=(34, -42), look=52, lean=17, bob=-2, crest=-.5, wing=25, open_=.3, legs=((-18, 18), (-4, 15)), eye=WHITE)],
    stuck=[dict(head=(36, -20), look=60, lean=19, bob=15, crest=.3, legs=((-18, 0), (12, 0)), eye='c8b070', glass=False), dict(head=(33, -23), look=56, lean=15, bob=12, crest=.6, wing=5, legs=((-18, 0), (12, 0)), eye='c8b070', glass=False), dict(head=(37, -19), look=62, lean=20, bob=16, crest=.2, wing=3, legs=((-19, 0), (12, 0)), eye='c8b070', glass=False)],
    cry=[dict(head=(12, -70), look=-20, open_=.5, crest=.8, wing=6), dict(head=(11, -72), look=-30, open_=1.1, crest=1.4, wing=16)],
    stagger=[dict(head=(22, -44), look=48, lean=9, bob=18, crest=-.8, legs=((-16, 0), (15, 0)), eye='c8b070', glass=False), dict(head=(20, -41), look=54, lean=7, bob=20, crest=-1., legs=((-16, 0), (15, 0)), eye='c8b070', glass=False)],
    bow=[dict(head=(16, -52), look=30, lean=5, bob=12, crest=-.6, eye=EYE, glass=False)], dead=[dict(head=(22, -36), look=48, lean=10, bob=22, crest=-1., eye='a89858', glass=False), dict(head=(24, -28), look=56, lean=14, bob=26, crest=-1.1, eye=S0, glass=False, low=14)])

# ---- WHAT IT WRITES ---- the letters of this book, in ink and in red, each as wide as it is
def words():
    AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; f = w.font('Cinzel-VariableFont_wght.ttf', 38); f.set_variation_by_axes([850]); CW, CH = 64, 48; wide = []; sheet = np.zeros((4 * CH, 13 * CW, 4), 'u1')
    for red in (0, 1):
        for i, c in enumerate(AZ):
            w.size(CW, CH); p = Pic(); g = w.words(c, f); h, n = g.shape; m = np.zeros((CH, CW), bool); m[4:4 + h, 4:4 + n] = g; a, b, d = (RED, REDL, REDD) if red else (INK, INKL, INKD); from scipy import ndimage as nd
            p.put(nd.binary_dilation(m), GOLDL if red else PAPER); p.put(m, a); p.put(m & edge(m, 1), b); p.put(m & edge(m, -1), d); red or wide.append(n); r = red * 2 + i // 13; q = i % 13; sheet[r * CH:r * CH + CH, q * CW:q * CW + CW] = out(p)
    im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/Words.png'); json.dump(dict(cw=CW, ch=CH, cols=13, px=4, py=4, names=[c + '_0' for c in AZ] + [c + '_1' for c in AZ]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/Words.json', 'w')); json.dump(dict(letters=AZ, wide=wide), open(f'{ROOT}/Tools/art/pixel/sheets/foes/WordsWide.json', 'w')); return im
def single(name, a, b, fn): w.size(a, b); p = Pic(); fn(p); Image.fromarray(out(p), 'RGBA').save(f'{ROOT}/Assets/Sprites/Pixel/Places/Book/{name}.png')
def flying(p): quill(p, (43, 8), 0, 38)
def bar(p): p.put(w.yy < 6, GOLD); p.put(w.yy < 1, 'fbe9ae'); p.put(w.yy == 1, GOLDL); p.put(w.yy == 4, '8a5a1c'); p.put(w.yy == 5, INKD)
def slash(p): xx, yy = w.xx, w.yy; m = np.abs(yy - 7 - 2 * np.sin(xx / 128. * 2 * np.pi * 2)) < 3; p.put(m, RED); p.put(m & (yy < 6 + 2 * np.sin(xx / 128. * 2 * np.pi * 2)), REDL)
def gate(p, k):                                          # it closes the page: the red line of the margin, and thorns of ink that grow along it
    xx, yy = w.xx, w.yy; m = lambda q: 20 + 3 * np.sin(yy / 390. * 2 * np.pi * 5 + q + k * 2.1)
    for x in range(4): q = m(x * 1.7) + (x - 1.5) * 2.2; p.put(np.abs(xx - q) < 1.6, INK if x % 2 else INKD)
    for i in range(48): y = 6 + i * 8; d = 1 if i % 2 else -1; L = 9 + (i * 7 + k * 3) % 7; x = 20 + 3 * np.sin(y / 390. * 2 * np.pi * 5 + k * 2.1); p.poly([(x, y - 3), (x + d * L, y - 6 + (i * 5) % 9), (x, y + 3)], INK); p.line([(x, y - 3), (x + d * L, y - 6 + (i * 5) % 9)], INKL)
    p.put(np.abs(xx - m(.8)) < 1.1, RED); p.put(np.abs(xx - m(.8) + 1) < .6, REDL)
if __name__ == '__main__':
    F = [(f'{m}_{i}', librarian(**k)) for m, l in MOVES.items() for i, k in enumerate(l)] + [('dead_2', puddle(0)), ('dead_3', puddle(1))]; C = 8; sheet = np.zeros((-(-len(F) // C) * H, C * W, 4), 'u1')
    for i, (n, a) in enumerate(F): e = a[..., 3] > 0; (e[0].any() or e[-1].any() or e[:, 0].any() or e[:, -1].any()) and print('   touches the edge:', n); sheet[i // C * H:i // C * H + H, i % C * W:i % C * W + W] = a
    sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/Librarian.png'); json.dump(dict(cw=W, ch=H, cols=C, px=BX, py=BY, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/Librarian.json', 'w'))
    o = Image.new('RGB', im.size, (232, 213, 168)); o.paste(im, (0, 0), im); o.save(f'{ROOT}/Temp/small_foes/Librarian_look.png'); print('Librarian', len(F), im.size)
    v = words(); single('ink_quill', 60, 17, flying); single('strip_bar', 128, 6, bar); single('strip_slash', 128, 14, slash)
    o = Image.new('RGB', v.size, (232, 213, 168)); o.paste(v, (0, 0), v); o.save(f'{ROOT}/Temp/small_foes/Words_look.png')
    single('quill_mark', 25, 9, lambda p: (p.put(np.abs(w.yy - 6 + np.abs(w.xx - 12) * .35) < 1.3, RED), p.put((np.abs(w.xx - 12) < 1.2) & (w.yy < 7), REDL)))
    for k in range(3): single(f'ink_gate_{k}', 40, 390, lambda p: gate(p, k))
