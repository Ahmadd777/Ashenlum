# Who lives on the lake with two sides (WORLDS.md 13): the ice crane, the slider, and the one who froze in the wave with his anchor.
#   py -3 lake_foes.py [Name]  -> Assets/Sprites/Pixel/Foes/{IceCrane,Slider,AnchorMan}.png, sheets/foes/*.json, a look in Temp/small_foes/
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
from scipy import ndimage as nd
import worlds as w; from worlds import Pic, edge, curve, noise
from street_foes import out, spark, turn, ROOT
WHITE, ICE, ICED, ICEL = 'ffffff', 'a3c9da', '5b8bb2', 'dff1f6'
def disc(x, y, rx, ry=None): return np.hypot((w.xx - x) / rx, (w.yy - y) / (ry or rx)) < 1
def oval(f, u, v, ru, rv, a=0.):                         # an oval in the frame f, turned by a degrees
    xx, yy = w.xx, w.yy; x, y = f(u, v); o = f(u + 1, v); b = np.arctan2(o[1] - y, o[0] - x) + np.deg2rad(a); c, s = np.cos(b), np.sin(b); d, e = xx - x, yy - y; return np.hypot((d * c + e * s) / ru, (-d * s + e * c) / rv) < 1
def limb(p, a, k, b, c, lit, wd=3, foot=1):              # a leg: thigh, knee, shin
    p.line([a, k], c, wd); p.line([k, b], c, wd - 1); p.line([(k[0] - 1, k[1]), (b[0] - 1, b[1])], lit); p.put(disc(*k, wd * .62), c); foot and [p.line([b, (b[0] + d, b[1])], c, 1) for d in (-4, 5, 9)]
def rim(p, dark):                                        # one dark line round all of it: the day behind it is nearly white
    e = nd.binary_dilation(p.m, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) & ~p.m; p.put(e, dark)

# ---- ICE CRANE ---- slate and white, a red crown. It stabs the ice so deep that it hangs in it, and when it comes out a piece of the lake comes with it
CW, CH, CX, CY = 168, 120, 76, 108; C = dict(body='3b4a68', dark='27324c', lit='5f7596', edge='141b2e', neck='eef4f8', shade='a9bdd2', crown='d8402e', beak='c9a25a', beakd='7a5a34', leg='2c3650')
def crane(legs=((-5, 0), (6, 0)), head=(15, -52), look=6., bob=0., wing=0., lean=0., eye='ffd24a', glint=False, bend=0., piece=0, tilt=-10., fluff=0.):
    w.size(CW, CH); p = Pic(); xx, yy = w.xx, w.yy; bx, by = CX + lean, CY - 29 + bob; hx, hy = CX + head[0], CY + head[1]; t = turn(bx, by, tilt)
    for (fx, fy), z, far in zip(legs, (-2, 3), (True, False)): f = (CX + fx, CY - fy); k = ((bx + z + f[0]) / 2 - 5, (by + 6 + f[1]) / 2); limb(p, (bx + z, by + 5), k, f, C['edge'] if far else C['leg'], C['dark'] if far else C['lit'])
    # the long loose feathers that hang down behind it, black
    for i, (u, v, L) in enumerate(((-13, 1, 15), (-10, 4, 17), (-15, -3, 13), (-6, 6, 13))): a, b = t(u, v), t(u - 9 - i, v + L * .5); e = t(u - 10 - i * 1.5 - wing * .3, v + L + fluff); q = curve([a, b, e]); [p.put(disc(x, y, max(.9, 3.2 - 2.6 * k / len(q))), C['edge'] if i % 2 else C['dark']) for k, (x, y) in enumerate(q)]
    if wing > 0:                                         # the far wing
        a, b, c = t(4, -5), t(-3, -13 - wing), t(-18 - wing * .4, -17 - wing * 1.7)
        for i in range(8): k = i / 7.; q = np.array(a) * (1 - k) + np.array(c) * k + np.array((0, -5 * np.sin(k * np.pi))); e = q + np.array((-6 - i * 1.2, 15 - i * 1.3)); p.line([tuple(q), tuple(e)], C['edge'], 4)
    m = oval(t, -1, 0, 15, 8.4, -4) | oval(t, 7, -2, 8, 7, -30) | oval(t, -12, 2, 8, 5, 10); p.put(m, C['body']); p.put(m & (yy > by + 1.5 - (xx - bx) * .18), C['dark']); p.put(m & edge(m, 1), C['lit']); p.put(m & edge(m, 2) & (xx < bx + 6), C['lit'])
    for i, (u, v, r) in enumerate(((3, -1, 7), (-3, 0, 7), (-9, 2, 6))): s = oval(t, u, v, r, 5.4, 8); q = s & edge(s[::-1], 1)[::-1]; p.put(q & m, C['edge']); p.put(np.roll(q, -1, 0) & m, C['lit'])      # rows of the covert
    br = oval(t, 11, 0, 5, 7, -24) & ~oval(t, 3, 0, 9, 9); p.put(br, C['neck']); p.put(br & (yy > by + 2), C['shade'])
    if wing > 0:                                         # the near wing: bone, then fingers of black
        a, b, c = t(6, -5), t(-4, -16 - wing), t(-22 - wing * .7, -19 - wing * 2.); n = 9
        for i in range(n):
            k = (i + .4) / n; q = np.array(a) + (np.array(b) - np.array(a)) * min(1, k * 2.2) if k < .45 else np.array(b) + (np.array(c) - np.array(b)) * (k - .45) / .55; L = 13 + 7 * np.sin(k * 2.6) + wing * .25; e = q + np.array((-5 - i * 1.5, L - i * .9)); p.line([tuple(q), tuple(e)], C['edge'] if i > 4 else C['dark'], 5); p.line([(q[0] - 1, q[1]), (e[0] - 1, e[1] - 2)], C['body'] if i > 4 else C['lit'], 1)
        p.line([a, b, c], C['body'], 5); p.line([(a[0], a[1] - 2), (b[0], b[1] - 2), (c[0], c[1] - 1)], C['lit'], 2); p.line([(b[0], b[1] - 3), (c[0], c[1] - 2)], WHITE, 1)
    # snow on its back: it has been standing here
    if wing <= 0: q = oval(t, -4, -5.6, 9, 3, -2) & (yy < by - 4); p.put(q, WHITE); p.put(q & edge(q[::-1], 1)[::-1], 'c4d6e4')
    # neck
    c0 = t(11, -4); dx, dy = hx - c0[0], hy - c0[1]; up = dy < -16; n = [c0, (c0[0] + 7 + bend, c0[1] - 4 + dy * .12), (c0[0] + dx * .2 - 2 - bend, c0[1] + dy * .55), (hx - (6 if up else 9), hy + (3 if up else -8)), (hx - 1, hy)]; q = curve(n); L = len(q)
    for i, (a, b) in enumerate(q): p.put(disc(a, b, 4. - 1.5 * i / L), C['neck'])
    [p.put(disc(a + .9, b + 1.1, 2.6 - 1. * i / L) & disc(a, b, 4. - 1.5 * i / L), C['shade']) for i, (a, b) in enumerate(q[:-3])]; p.line([(a - 1.6, b - .9) for a, b in q[2:-3]], WHITE); th = q[int(L * .60):]; [p.put(disc(a + .4, b + .6, 1.7), C['dark']) for a, b in th]
    f = turn(hx, hy, look); h = oval(f, 0, 0, 5., 3.9); p.put(h, C['neck']); p.put(oval(f, -1.4, -2.3, 4.2, 2.), C['crown']); p.line([f(-5, -2.6), f(-9, -3.8)], C['crown'], 2); p.put(oval(f, -1.6, -3., 2.4, .8), 'ff7a5a'); p.poly([f(-1, 1), f(3, 3), f(-3, 3.6)], C['dark'])
    p.poly([f(3, -2.2), f(16, -1.), f(29, 1.), f(15, 1.9), f(3, 2.4)], C['beak']); p.line([f(3, -1.9), f(16, -.8), f(28, 1.)], 'f0d490'); p.line([f(4, 1.7), f(15, 1.6), f(27, 1.1)], C['beakd']); e = f(1.8, -.4); p.put(disc(*e, 1.9), C['edge']); p.put(disc(*e, 1.1), eye)
    if piece: a = f(27, 1); g = turn(a[0], a[1], 12); p.poly([g(-8, -4), g(-2, -8), g(7, -6), g(10, 1), g(4, 7), g(-6, 5)], ICE); p.poly([g(-2, -8), g(7, -6), g(3, -1), g(-5, -2)], ICEL); p.poly([g(3, -1), g(10, 1), g(4, 7)], ICED); p.line([g(-8, -4), g(-2, -8), g(7, -6)], WHITE)
    rim(p, C['edge']); glint and spark(p, *f(29, 0), 8); return out(p)
W4 = [((-10, 0), (10, 0)), ((-3, 0), (4, 8)), ((9, 0), (-8, 0)), ((3, 8), (-2, 0))]
CRANE = dict(idle=[dict(head=(14, -59)), dict(bob=1, head=(14, -58), look=9, fluff=1), dict(bob=1, head=(15, -57), look=15, fluff=1), dict(head=(14, -59), look=8)],
    walk=[dict(legs=l, head=(19 - (i % 2) * 7, -57 + i % 2), look=7, bob=-(i % 2), bend=(i % 2) * 2) for i, l in enumerate(W4)],
    tell=[dict(head=(9, -58), look=-18, wing=3, eye='ff9a3c', tilt=-20), dict(head=(1, -62), look=-40, wing=8, eye=WHITE, lean=-3, tilt=-28), dict(head=(-2, -63), look=-46, wing=10, eye=WHITE, lean=-4, tilt=-30, glint=True)],
    stab=[dict(head=(33, -34), look=48, wing=9, eye=WHITE, lean=5, bob=3, tilt=6, legs=((-12, 0), (12, 0))), dict(head=(34, -19), look=62, wing=5, eye=WHITE, lean=7, bob=5, tilt=14, legs=((-13, 0), (13, 0)))],
    stuck=[dict(head=(34, -19), look=64, eye='ff9a3c', lean=5, bob=4, tilt=10, legs=((-10, 0), (14, 0)), bend=2), dict(head=(33, -19), look=66, eye='ff9a3c', lean=0, bob=1, tilt=2, wing=4, legs=((-12, 0), (15, 0)), bend=-3), dict(head=(34, -19), look=62, eye='ff9a3c', lean=3, bob=3, tilt=8, wing=1, legs=((-11, 0), (15, 0)))],
    yank=[dict(head=(26, -44), look=20, wing=8, eye=WHITE, lean=-3, tilt=-18, piece=1, legs=((-12, 0), (12, 0))), dict(head=(17, -56), look=-14, wing=5, eye=WHITE, lean=-3, tilt=-20, piece=1, legs=((-9, 0), (9, 0)))])

# ---- SLIDER ---- round, heavy, in a good mood. On its feet it is slow. On its belly nothing stops it but a wall
SW, SH, SX, SY = 80, 60, 40, 51; S = dict(back='46588a', dark='2c3a64', lit='7f98cc', edge='0c1330', belly='f2f6fa', shade='b4c6de', beak='f29a3a', beakd='b0602a', cheek='ffc24a')
def slider(mode='stand', a=0., step=0, flip=0., blink=False, eye='0c1330', kick=0., high=0., glint=False, squash=0.):
    w.size(SW, SH); p = Pic(); xx, yy = w.xx, w.yy
    if mode in ('stand', 'tell'):
        f = turn(SX, SY - 11 - high, a); [p.put(oval(turn(SX + s * 4 + 1, SY - 1 - (2 if step == s else 0), 0), 0, 0, 4.4, 1.7), S['beak'] if s > 0 else S['beakd']) for s in (-1, 1)]; p.poly([f(-7, 6), f(-13, 11), f(-6, 10)], S['dark'])
        m = oval(f, 0, 0, 9 + squash, 11.5 - squash) | oval(f, 1, -9, 7, 6.6); p.put(m, S['back']); p.put(m & (xx > SX + 4) & (yy > SY - 8), S['dark']); b = oval(f, 3.6, 1.6, 6.4, 9.4) & m; p.put(b, S['belly']); p.put(b & (yy > SY - 6), S['shade']); p.put(m & edge(m, 1) & ~b, S['lit']); p.put(m & edge(m, 0, 1) & ~b, S['lit'])
        k = oval(f, 4.4, -9.4, 3.8, 3.6) & m; p.put(k, S['belly']); p.put(oval(f, 1.2, -6.6, 2.2, 2.6) & m, S['cheek']); p.poly([f(6.4, -11), f(14, -8.6), f(6.6, -6.8)], S['beak']); p.line([f(6.6, -8.4), f(13.4, -8.6)], S['beakd']); e = f(4.6, -10.4); p.put(disc(*e, 1.7), S['edge']) if not blink else p.line([f(3, -10), f(6, -10)], S['edge']); blink or p.put(disc(e[0] - .5, e[1] - .6, .7), WHITE)
        for s, c in ((1, S['dark']),): g = f(-2.5, -4); h = turn(g[0], g[1], a + 100 + flip); p.put(oval(h, 6, 0, 7.4, 2.7), c); p.line([h(0, -2), h(11, -1.6)], S['lit'])
        [p.poly([f(-3 + i * 1.6, -14.6), f(-7 + i, -19 - i), f(-1 + i * 1.6, -15)], S['cheek']) for i in range(2)]                 # two feathers over the eyes, like a frown that never worked
    else:                                                # on its belly, beak first. Turned over: on its back, and that is that
        o = mode == 'back'; f0 = turn(SX, SY - 8 - high, a); f = (lambda u, v: f0(u, -v)) if o else f0; kk = kick
        [p.poly([f(-13, 2 + s * 2), f(-21 - (kk if s > 0 else -kk) * .4, 1 + s * 3 - (kk * s)), f(-19, 5 + s * 2 - kk * s)], S['beak'] if s > 0 else S['beakd']) for s in (-1, 1)]; p.poly([f(-12, -3), f(-19, -4), f(-12, 1)], S['dark'])
        m = oval(f, 0, 0, 14 + squash, 7.8 - squash * .5) | oval(f, 11, -2, 7, 6.2); p.put(m, S['back']); b = (oval(f, 2, 4.6, 13.4, 4.6) | oval(f, 13, 1.4, 5, 3.4)) & m; p.put(b, S['belly']); q = b & ((yy > SY - 4 - high) if not o else (yy > SY - 11 - high)); p.put(q if not o else b & (yy > SY - 12.5 - high), S['shade']); top = m & edge(m, 1); p.put(top & ~b, S['lit']); p.put(m & edge(m, 2) & ~b, S['lit'])
        p.put(oval(f, 8.6, 1.4, 2.6, 2.2) & m, S['cheek']); p.poly([f(16, -4.4), f(25, -1.4), f(16.6, .8)], S['beak']); p.line([f(16.6, -1.2), f(24, -1.4)], S['beakd']); e = f(13.6, -3.4)
        if blink: p.line([f(12, -5), f(15.4, -2)], S['edge']); p.line([f(12, -2), f(15.4, -5)], S['edge'])
        else: p.put(disc(*e, 1.8), S['edge']); p.put(disc(e[0] - .5, e[1] - .6, .7), WHITE)
        g = f(-1, 0); h = turn(g[0], g[1], (180 - flip) if not o else (180 + 40 + flip)); p.put(oval(h, 6, 0, 8, 2.7), S['dark']); p.line([h(0, -2 if o else 2), h(12, -1 if o else 1)], S['lit']); [p.poly([f(9, -6.4 - i), f(1 + i * 2, -11 - i * 1.4), f(11, -7.6)], S['cheek']) for i in range(2)]
    rim(p, S['edge'])
    if mode == 'slide':                                  # snow that it throws up
        r = np.random.default_rng(int(flip) + 3)
        for i in range(9): x = SX - 12 - r.uniform(0, 18); y = SY - r.uniform(0, 9) * (SX - x) / 30.; p.put(disc(x, y, r.uniform(.8, 2.)), WHITE if i % 3 else ICE)
    glint and spark(p, *(f(14, -9)), 7); return out(p)
SLIDER = dict(idle=[dict(), dict(squash=.6), dict(squash=.6, blink=True), dict()], walk=[dict(a=7, step=1, flip=14), dict(a=0, high=1, flip=4), dict(a=-7, step=-1, flip=-8), dict(a=0, high=1, flip=4)],
    tell=[dict(mode='tell', a=-14, flip=60, squash=1), dict(mode='tell', a=-24, flip=110, high=2), dict(mode='tell', a=-26, flip=120, high=3, glint=True)], dive=[dict(mode='air', a=14, high=6, flip=20), dict(mode='slide', a=3, high=0, squash=1)],
    slide=[dict(mode='slide', flip=8), dict(mode='slide', flip=16, squash=.6)], air=[dict(mode='air', a=-10, high=3, flip=50)], bump=[dict(mode='slide', squash=-3, a=-6, high=1, blink=True), dict(mode='back', high=6, a=-30, blink=True)],
    back=[dict(mode='back', kick=3, blink=True, flip=0), dict(mode='back', kick=-3, blink=True, flip=20), dict(mode='back', kick=2, blink=True, flip=34), dict(mode='back', kick=-2, blink=True, flip=12)], up=[dict(mode='air', a=-40, high=3, flip=60), dict(mode='tell', a=-10, squash=2)])

# ---- ANCHOR MAN ---- of the crew of the ship. The wave froze over him while he was swinging the anchor, and his coat still stands in that wind
AW, AH, AX, AY = 168, 112, 78, 98; A = dict(steel='6a7a98', dark='3a4660', lit='a9bcd4', edge='10172a', coat='2f4470', coatd='1d2c50', coatl='5474a8', brass='c08a48', brassl='f0cc84', iron='3c4456', ironl='8896ae', irond='1c2232', glow='9fe8ff')
def anchor(p, f, s=1.):                                  # f: the middle of its ring, the shaft goes along +u
    sh = [f(2 * s, -1.6 * s), f(26 * s, -2 * s), f(26 * s, 2 * s), f(2 * s, 1.6 * s)]; k = [f(26 * s, -1), f(22 * s, 10 * s), f(13 * s, 15 * s)]; j = [f(26 * s, 1), f(22 * s, -10 * s), f(13 * s, -15 * s)]
    for q in (k, j): c = curve(q); [p.put(disc(a, b, (3.4 - 1.4 * i / len(c)) * s), A['iron']) for i, (a, b) in enumerate(c)]; p.line(c.tolist(), A['ironl'])
    for g in (1, -1): p.poly([f(16 * s, g * 17 * s), f(8 * s, g * 15 * s), f(15 * s, g * 10 * s)], A['iron']); p.line([f(16 * s, g * 17 * s), f(8 * s, g * 15 * s)], A['ironl'])
    p.poly(sh, A['iron']); p.line([sh[0], sh[1]], A['ironl']); p.poly([f(6 * s, -8 * s), f(9 * s, -8 * s), f(9 * s, 8 * s), f(6 * s, 8 * s)], A['brass']); p.line([f(6 * s, -8 * s), f(6 * s, 8 * s)], A['brassl']); m = disc(*f(0, 0), 3.6 * s) & ~disc(*f(0, 0), 1.8 * s); p.put(m, A['ironl'])
def man(legs=((-9, 0), (8, 0)), lean=0., bob=0., hold=(16, -34), arm=-60., head=0., wind=1., eye='9fe8ff', glint=False, frost=0., crack=0, shell=0., seed=1, dim=False):
    w.size(AW, AH); p = Pic(); xx, yy = w.xx, w.yy; hipx, hipy = AX + lean * .3, AY - 17 + bob; t = turn(hipx, hipy, lean); chest = t(0, -14)
    # the coat: it blew back when the wave came. Stiff as a board, with icicles that point the way the wind went
    a, b = t(-4, -20), t(-3, 2); n = 7; q = [(a[0] - (9 + 26 * k ** .9) * wind - 3 * np.sin(k * 7), a[1] + 5 + k * 21 + 3 * np.sin(k * 5 + 1) + (1 - wind) * 8 * k) for k in np.linspace(0, 1, n)]; m = p.poly([a] + q + [b], A['coat']); p.put(m & (((xx * .5 - yy) % 13) < 4), A['coatd']); p.put(m & edge(m, 1), A['coatl']); [(p.poly([(x, y - 2), (x - (7 + 5 * (i % 2)) * max(wind, .3), y + 1 + (1 - wind) * 6), (x, y + 2)], ICE), p.line([(x, y - 2), (x - (7 + 5 * (i % 2)) * max(wind, .3), y + (1 - wind) * 6)], WHITE)) for i, (x, y) in enumerate(q[1:])] if wind > .2 else None
    for (fx, fy), z, far in zip(legs, (-4, 4), (True, False)):
        g = (AX + fx, AY - fy); h = (hipx + z, hipy - 1); k = ((h[0] + g[0]) / 2 + 3, (h[1] + g[1]) / 2); c, l = (A['edge'], A['dark']) if far else (A['dark'], A['steel']); p.line([h, k], c, 8); p.line([k, (g[0], g[1] - 3)], c, 6); p.put(disc(k[0], k[1], 3.6), l); p.put(disc(k[0] - .8, k[1] - 1, 1.6), A['lit'] if not far else A['steel']); q = p.poly([(g[0] - 4, g[1] - 5), (g[0] + 4, g[1] - 5), (g[0] + 9, g[1]), (g[0] - 4, g[1])], c); p.line([(g[0] - 3, g[1] - 5), (g[0] + 4, g[1] - 5), (g[0] + 8, g[1] - 1)], l)
    m = oval(t, 0, -13, 10, 12) | oval(t, 1, -4, 8, 6); p.put(m, A['steel']); p.put(m & (xx > chest[0] + 2) & (yy > chest[1] - 4), A['dark']); p.put(m & edge(m, 1), A['lit']); p.put(m & edge(m, 0, 1), A['lit']); [p.line([t(-9, v), t(9, v + 1.6)], A['edge']) for v in (-9, -4)]; p.line([t(1, -23), t(3, -10)], A['lit']); q = p.poly([t(-9, -2), t(9, 0), t(10, 6), t(4, 9), t(-4, 8), t(-10, 5)], A['coat']); p.put(q & edge(q, 1), A['brass']); p.put(disc(*t(2, -1), 2.2), A['brassl'])
    # his face: a visor like a beak. In the slit something blue
    hx, hy = t(3, -29); f = turn(hx, hy, lean * .5 + head); m = oval(f, 0, 0, 7.6, 7.) | p.mask(lambda d: d.polygon([f(3, -5), f(16, 2.4), f(4, 6)], fill=1)); p.put(m, A['steel']); p.put(m & (yy > hy + 1.5), A['dark']); p.put(m & edge(m, 1), A['lit']); s = p.poly([f(-1, -2.2), f(9, -.2), f(9, 1.4), f(-1, .8)], A['edge']); p.put(disc(*f(4.4, -.6), 2.), eye if not dim else '3a5a7a'); dim or p.put(disc(*f(4.8, -.8), .9), WHITE); p.line([f(5, 3), f(13, 2.4)], A['edge'])
    c = [f(-3, -6), f(-10, -11), f(-20 * max(wind, .5), -11 + (1 - wind) * 9), f(-27 * max(wind, .5), -7 + (1 - wind) * 14)]; q = curve(c); [p.put(disc(x, y, 3.2 - 2.4 * abs(i / len(q) - .35)), 'b03a34') for i, (x, y) in enumerate(q)]; p.line([(x, y - 2) for x, y in q[2:]], 'e8705a')      # what is left of a red plume
    # arm and anchor
    g = (AX + hold[0], AY + hold[1]); sh = t(4, -20); far = t(-3, -19); fa = turn(g[0], g[1], arm); el = ((sh[0] + g[0]) / 2 - 3, (sh[1] + g[1]) / 2 + 5); p.line([far, (g[0] - 4, g[1] + 3)], A['edge'], 6); anchor(p, fa, 1.); p.line([sh, el], A['dark'], 7); p.line([el, g], A['steel'], 6); p.line([(el[0] - 1, el[1] - 2), (g[0] - 1, g[1] - 2)], A['lit'], 1); q = disc(sh[0], sh[1], 6.4, 5.6); p.put(q, A['steel']); p.put(q & edge(q, 1), A['lit']); p.put(q & (yy > sh[1] + 2), A['dark']); p.put(disc(*g, 3.6), A['dark']); p.put(disc(g[0] - .8, g[1] - 1, 1.8), A['lit'])
    for i in range(5): a = fa(-3 - i * 3.6, (i % 2) * 1.6 + i * i * .5); p.put(disc(a[0], a[1], 1.9) & ~disc(a[0], a[1], .8), A['ironl'])
    if frost > 0: q = p.m & (yy > AY - frost * 74 + 5 * np.sin(xx / 4.)) & (noise(5, 2, seed) > .35); p.put(q, ICE); p.put(q & (noise(4, 1, seed + 1) > .6), ICEL)
    rim(p, A['edge']); full = p.m.copy(); pic = p.a.copy()
    if shell > 0:                                        # the wave he froze in. As it breaks, pieces of it are missing
        k = shell; O = [(-46, 0), (-40, -16), (-30, -36), (-12, -58), (12, -70), (36, -70), (54, -58), (60, -44)]; I = [(60, -44), (48, -52), (36, -50), (31, -38), (33, -20), (42, 0)]; pts = curve(O).tolist() + curve(I).tolist(); pts = [(AX + x, AY + y * (1 if k >= 1 else k)) for x, y in pts]; m = p.mask(lambda d: d.polygon([tuple(v) for v in pts], fill=1)); m &= yy <= AY; r = np.random.default_rng(seed)
        di = nd.distance_transform_edt(np.pad(m, ((0, 1), (0, 0)), constant_values=True))[:-1]; base = np.array(w.hx('8dbbd2')) * np.ones(p.a.shape);
        for d0, c in ((5, '7eacc8'), (11, '6a9cc0'), (18, '7aa8c6'), (26, '5f91b6')): base[m & (di > d0)] = w.hx(c)
        base[m & (di < 2.4)] = w.hx('eef8fb'); base[m & ((xx + 2 * yy) % 61 < 3) & (di > 3)] = w.hx('b4d6e4'); mix = np.where(full[..., None], pic * .50 + base * .50, base); p.a[m] = mix[m].astype('u1'); p.m |= m; lose = np.zeros(m.shape, bool)
        for i in range(crack * 5): x, y = AX + r.integers(-40, 56), AY - r.integers(4, 66); q = [(x, y)]; [q.append((q[-1][0] + r.integers(-9, 10), q[-1][1] + r.integers(-11, 6))) for _ in range(4)]; s = p.mask(lambda d: d.line([tuple(map(float, v)) for v in q], fill=1, width=1)); p.a[s & m] = w.hx(WHITE); p.a[np.roll(s, 1, 0) & m & ~s] = w.hx('3f6f98')
        if crack > 1:                                    # and here it has fallen off
            for x, y, d in ((50, -52, 13), (-34, -20, 10), (24, -66, 9), (38, -12, 8))[:(crack - 1) * 2]: lose |= np.abs(xx - AX - x) + np.abs(yy - AY - y) * 1.1 < d
            lab, n = nd.label(m & ~lose); n > 1 and lose.__ior__((lab > 0) & (lab != 1 + np.argmax(nd.sum(m, lab, range(1, n + 1))))); lose &= m; p.m &= ~(lose & ~full); s = lose & full; p.a[s] = pic[s]; e = edge(~lose & m, 1) & ~lose & m & nd.binary_dilation(lose, iterations=2); p.a[e] = w.hx(WHITE)
        e = nd.binary_dilation(m & p.m, iterations=1) & ~p.m & (yy <= AY); p.put(e, '2f5080')
    glint and spark(p, *fa(27, 0), 9); return out(p)
G4 = [((-13, 0), (12, 0)), ((-4, 0), (4, 5)), ((12, 0), (-12, 0)), ((4, 5), (-4, 0))]; UP = dict(hold=(2, -50), arm=-118., lean=-10, legs=((-13, 0), (11, 0)))
ANCHOR = dict(frozen=[dict(shell=1., dim=True, **UP)], crack=[dict(shell=1., crack=1, dim=True, **UP), dict(shell=1., crack=2, **UP), dict(shell=1., crack=3, eye=WHITE, seed=3, **UP)], stand=[dict(hold=(-13, -17), arm=163, wind=.45, lean=5), dict(hold=(-13, -16), arm=165, wind=.4, lean=6, bob=1)],
    walk=[dict(legs=l, hold=(-14 + i % 2 * 3, -17 - i % 2), arm=163 - i % 2 * 3, wind=.5 + .1 * (i % 2), lean=11, bob=-(i % 2)) for i, l in enumerate(G4)], tell=[dict(hold=(-15, -32), arm=200, wind=.5, lean=-6, legs=((-12, 0), (10, 0))), dict(eye=WHITE, wind=.7, **UP), dict(eye=WHITE, wind=.8, glint=True, **dict(UP, lean=-13))],
    blow=[dict(hold=(26, -44), arm=-20, lean=14, wind=.9, legs=((-14, 0), (15, 0)), eye=WHITE), dict(hold=(30, -22), arm=36, lean=26, bob=4, wind=1., legs=((-16, 0), (18, 0)), eye=WHITE)], held=[dict(hold=(30, -21), arm=38, lean=24, bob=4, wind=.4, legs=((-16, 0), (18, 0))), dict(hold=(29, -22), arm=38, lean=20, bob=3, wind=.3, legs=((-15, 0), (18, 0)))],
    freeze=[dict(frost=.35, wind=.7, hold=(4, -36), arm=-150, lean=0, legs=((-13, 0), (11, 0))), dict(frost=.8, wind=.9, eye=WHITE, **UP), dict(shell=.55, frost=1., wind=1., **UP)])

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/Temp/small_foes', exist_ok=True); ONLY = sys.argv[1:]
    for name, fn, moves, cw, ch, px, py, bg in (('IceCrane', crane, CRANE, CW, CH, CX, CY, (211, 216, 220)), ('Slider', slider, SLIDER, SW, SH, SX, SY, (22, 39, 90)), ('AnchorMan', man, ANCHOR, AW, AH, AX, AY, (120, 140, 170))):
        if ONLY and name not in ONLY: continue
        F = [(f'{m}_{i}', fn(**k)) for m, l in moves.items() for i, k in enumerate(l)]; N = 8 if cw < 100 else 6; sheet = np.zeros((-(-len(F) // N) * ch, N * cw, 4), 'u1')
        for n, a in F: e = a[..., 3] > 0; (e[0].any() or e[-1].any() or e[:, 0].any() or e[:, -1].any()) and print('   touches the edge:', name, n)
        for i, (_, a) in enumerate(F): sheet[i // N * ch:i // N * ch + ch, i % N * cw:i % N * cw + cw] = a
        sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/{name}.png'); json.dump(dict(cw=cw, ch=ch, cols=N, px=px, py=py, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/{name}.json', 'w'))
        o = Image.new('RGB', im.size, bg); o.paste(im, (0, 0), im); o.resize((im.width * 2, im.height * 2), 0).save(f'{ROOT}/Temp/small_foes/{name}_look.png'); print(name, len(F), im.size)
