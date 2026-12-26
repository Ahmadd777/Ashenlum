# Who lives in the drowned street (WORLDS.md). Around them all is blue and green, so they are black and white, bone and red, and carry warm light.
#   py -3 street_foes.py   -> Assets/Sprites/Pixel/Foes/{LampThief,Gulper2,StiltPriest}.png, sheets/foes/*.json, a look in Temp/small_foes/
# Lamp thief: a magpie with a hook. Gulper: two eyes in the water, and what they belong to. Priest: walks over the water on stilts and rings it back.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, edge, curve
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); INK = '0b1016'
def out(p): return np.dstack([p.a, np.where(p.m, 255, 0).astype('u1')])
def outline(p, c=INK):
    m = p.m.copy(); r = np.zeros_like(m)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): r |= np.roll(np.roll(m, dy, 0), dx, 1)
    p.put(r & ~m, c)
def spark(p, x, y, r=6): p.put((np.abs(w.xx - x) < r) & (np.abs(w.yy - y) < .7) | (np.abs(w.yy - y) < r) & (np.abs(w.xx - x) < .7) | (np.hypot(w.xx - x, w.yy - y) < 1.9), 'ffffff')
def turn(cx, cy, deg): c, s = np.cos(np.deg2rad(deg)), np.sin(np.deg2rad(deg)); return lambda u, v: (cx + u * c - v * s, cy + u * s + v * c)

# ---- LAMP THIEF ----  looks right, stands at (TX, TY)
TW, TH, TX, TY = 128, 76, 56, 63; BLK, BLK2, BLU, WHT, WHT2 = '161b26', '252d3e', '4a6a8c', 'eef0e6', 'a9b4b8'; WOOD, IRON = '8a6238', 'c3d2d6'
def thief(crouch=0., lean=0., pole=-60., grip=(6, 16), wing=None, sack=0., step=None, eye='ffd24a', glint=False, head=0., up=0., tail=0.):
    w.size(TW, TH); p = Pic(); xx, yy = w.xx, w.yy; x, y = TX, TY - 1 - up; by = y - 15 + crouch; bx = x + lean
    t = turn(bx - 7, by + 2, 24 + tail); q = [t(0, -3), t(-14, -4), t(-27, -1), t(-28, 2), t(-14, 3), t(0, 4)]; p.poly(q, BLK); p.line([t(-2, -2), t(-26, 0)], BLU); p.line([t(-6, 2), t(-22, 2)], BLK2)                        # the long tail
    if step is not False:
        for (fx, fy), c in zip(step or ((-3, 0), (4, 0)), ('6b5a48', '9a8468')): p.line([(bx + fx * .4, by + 7), (bx + fx * .8 - 2, (by + y) / 2 + 4), (x + fx, y - fy)], c, 2); p.line([(x + fx - 2, y - fy), (x + fx + 4, y - fy)], c)
    if sack is not None:                                                                                           # what he stole hangs on his back and shines through the cloth
        sx, sy = bx - 10, by - 6; r = 6 + 2.5 * sack; m = np.hypot((xx - sx) * 1.05, yy - sy) < r; p.put(m, '5a4430'); p.put(m & (xx < sx - 2), '3f2f24'); [p.put(m & (np.hypot(xx - sx - 1, yy - sy - 1) < a * sack), c) for a, c in ((8, 'c8742c'), (6, 'f0a63e'), (3.4, 'ffe9a8'))]; p.line([(sx + 3, sy - r + 1), (sx + 7, sy - r - 2)], '5a4430', 3); p.line([(sx + 5, sy - r), (bx + 5, by - 1)], '3f2f24')
    b = p.poly(curve([(bx - 10, by + 2), (bx - 7, by - 6), (bx + 2, by - 9), (bx + 9, by - 4), (bx + 9, by + 4), (bx + 1, by + 9), (bx - 7, by + 7), (bx - 10, by + 2)]).tolist(), BLK); be = b & (np.hypot((xx - bx - 5) / 1.2, yy - by - 4) < 6.6); p.put(be, WHT); p.put(be & (yy > by + 5), WHT2); p.put(edge(b, 1) & (xx < bx + 4), BLU)
    hx, hy = bx + 9 + head, by - 12 + abs(head) * .3; p.line([(bx + 4, by - 4), (hx - 1, hy + 2)], BLK, 8); h = np.hypot(xx - hx, (yy - hy) * 1.08) < 6; p.put(h, BLK); p.put(edge(h, 1), BLU); p.poly([(hx + 4, hy - 2), (hx + 14, hy + 1), (hx + 15, hy + 3), (hx + 4, hy + 3)], '3a3f48'); p.line([(hx + 4, hy - 2), (hx + 14, hy + 1)], '8d98a0'); p.put(np.hypot(xx - hx - 2, yy - hy + .5) < 2.4, WHT); p.put((np.abs(xx - hx - 2.5) < 1.3) & (np.abs(yy - hy + .5) < 1.3), eye); p.put((np.abs(xx - hx - 3) < .6) & (np.abs(yy - hy + .5) < .8), INK)
    k = p.poly([(hx - 7, hy - 3), (hx + 5, hy - 5), (hx + 4, hy - 8), (hx - 6, hy - 6)], '8f2f36'); p.line([(hx - 6, hy - 4), (hx - 13, hy - 7 + tail * .1)], '8f2f36', 2); p.put(edge(k, 1), 'd8585a')               # a red rag round his head
    if pole is not None:
        g = turn(bx + grip[0], by - 12 + grip[1], pole); p.line([g(-14, 0), g(27, 0)], '4a3320', 3); p.line([g(-14, -1), g(27, -1)], WOOD); hk = curve([g(26, 0), g(33, -1), g(37, 4), g(34, 9), g(29, 8)]).tolist(); p.line(hk, '4c5a62', 3); p.line(hk, IRON, 1)
        if glint: spark(p, *g(36, -4))
    if wing is None: v = p.poly(curve([(bx - 9, by + 1), (bx - 4, by - 6), (bx + 5, by - 5), (bx + 3, by + 1), (bx - 5, by + 5), (bx - 12, by + 6)]).tolist(), BLK2); p.poly([(bx - 3, by - 4), (bx + 4, by - 4), (bx + 1, by), (bx - 5, by + 1)], WHT); p.line([(bx - 11, by + 5), (bx - 3, by + 2)], BLU)
    else:
        for s, c, c2 in ((-1, BLK2, WHT2), (1, BLK, WHT)):
            v = turn(bx - 1, by - 5, -90 - s * 26 + wing * s * .0 + (90 - wing)); L = 27; m = p.poly([v(0, -4), v(9, -8), v(L, -6), v(L + 3, -2), v(L - 2, 1), v(L + 1, 4), v(L - 6, 5), v(L - 5, 8), v(8, 6), v(0, 4)], c); p.poly([v(8, -5), v(17, -5), v(15, 4), v(8, 4)], c2); p.line([v(4, -6), v(L, -5)], BLU)
    outline(p); return out(p)
H4 = [((-6, 0), (7, 0)), ((-1, 3), (4, 5)), ((6, 0), (-5, 0)), ((3, 5), (-2, 3))]
THIEF = dict(idle=[dict(), dict(crouch=1, head=-3), dict(crouch=1), dict(head=1)], hop=[dict(step=H4[0], lean=1), dict(step=H4[1], up=4, lean=2, tail=-8), dict(step=H4[2], lean=1), dict(step=H4[3], up=4, lean=2, tail=-8)],
    tell=[dict(crouch=2, lean=-3, pole=-110, grip=(0, 12), eye='ffb347', tail=-10), dict(crouch=4, lean=-6, pole=-140, grip=(-3, 9), eye='fff6dc', tail=-20), dict(crouch=5, lean=-7, pole=-148, grip=(-4, 8), eye='fff6dc', tail=-24, glint=True)],
    hook=[dict(crouch=3, lean=6, pole=-20, grip=(9, 12), step=((-9, 0), (13, 0)), eye='fff6dc', tail=12), dict(crouch=5, lean=11, pole=6, grip=(13, 13), step=((-12, 0), (17, 0)), eye='fff6dc', tail=18)],
    miss=[dict(crouch=5, lean=8, pole=12, grip=(11, 11), step=((-8, 0), (12, 0)), head=-3), dict(crouch=3, lean=5, pole=8, grip=(9, 11), step=((-8, 0), (10, 0)), head=-5, eye='ffb347')],
    fly=[dict(up=8, wing=a, pole=-8, grip=(2, 20), sack=1., step=False, tail=-14, crouch=0) for a in (150, 105, 50, 105)],
    count=[dict(crouch=5, pole=-88, grip=(12, 13), sack=1., head=-9), dict(crouch=5, pole=-88, grip=(12, 13), sack=1.1, head=-11), dict(crouch=4, pole=-88, grip=(12, 13), sack=1., head=2, eye='ffb347')])

# ---- GULPER ----  under water only its eyes. The leap: straight up, all mouth. On dry stones it lies and gasps. Held by its middle at the bottom (GX, GY)
GW, GH, GX, GY = 92, 96, 46, 84; SK, SK2, SK3, PALE = '16303a', '24505a', '4f9490', 'b9d8c0'
def eyes(open_=1., gap=11, look=0.):
    w.size(GW, GH); p = Pic(); xx, yy = w.xx, w.yy
    for s in (-1, 1): cx, cy = GX + s * gap, GY - 40; e = np.hypot((xx - cx) / 6.4, (yy - cy) / max(.8, 5.2 * open_)) < 1; p.put(e, 'd9a02c'); p.put(e & (np.hypot((xx - cx) / 5, (yy - cy + 1) / max(.6, 4 * open_)) < 1), 'ffe37a'); p.put(e & (np.abs(xx - cx - look) < 1.4), '1a1208'); p.put(edge(e, 1), 'fff8d0')
    return out(p)
def leap(jaw=1., y0=0., squash=0., glint=False):
    w.size(GW, GH); p = Pic(); xx, yy = w.xx, w.yy; x, y = GX, GY; by = y - 18
    p.poly(curve([(x - 5, y - 6), (x - 13, y + 5), (x - 4, y + 2), (x, y + 7), (x + 4, y + 2), (x + 13, y + 5), (x + 5, y - 6)]).tolist(), SK2)
    b = p.poly(curve([(x - 6, y - 4), (x - 15 - squash, by - 4), (x - 17 - squash, by - 18), (x - 9, by - 28), (x + 9, by - 28), (x + 17 + squash, by - 18), (x + 15 + squash, by - 4), (x + 6, y - 4), (x - 6, y - 4)]).tolist(), SK); p.put(b & (xx < x - 6), SK2); p.put(b & (((yy + .9 * np.abs(xx - x)) % 7) < 1.2), SK2); be = b & (np.hypot((xx - x - 2) / 9, (yy - by + 4) / 15) < 1); p.put(be, PALE); p.put(be & ((yy % 5) < 1), '86aa98'); p.put(edge(b, 0, 1), SK3)
    [p.poly(curve([(x + s * 13, by - 10), (x + s * 26, by - 4 - 6 * jaw), (x + s * 29, by + 6), (x + s * 20, by + 3), (x + s * 13, by + 2)]).tolist(), SK2 if s < 0 else SK) for s in (-1, 1)]
    a = 9 + 15 * jaw; top = by - 28; T = lambda s: [(x + s * 8, top + 6), (x + s * (a - 2), top - 12), (x + s * a, top - 28), (x + s * (a - 5), top - 26), (x + s * (4 + 7 * jaw), top - 8), (x, top + 2)]
    if jaw > .2: m = p.poly([(x - a + 4, top - 20), (x - 6, top + 4), (x + 6, top + 4), (x + a - 4, top - 20), (x, top - 10)], '5e1d28'); [p.put(m & (np.hypot((xx - x) / 1.2, yy - top - 2) < r), c) for r, c in ((15, '8f2f2c'), (10, 'd0662c'), (5.5, 'ffc65a'))]                                     # one of the lamps is in there
    for s, c in ((-1, 'c89a46'), (1, '9a6f2f')): m = p.poly(T(s), c); p.line([T(s)[0], T(s)[1], T(s)[2]], 'f4d890' if s < 0 else '6b4a20'); [p.poly([(x + s * (a - 4 - i * 3.2 * jaw), top - 22 + i * 6), (x + s * (a - 10 - i * 3.2 * jaw), top - 20 + i * 6), (x + s * (a - 5 - i * 3.2 * jaw), top - 17 + i * 6)], 'fff6dc') for i in range(3) if jaw > .2]
    for s in (-1, 1): cx, cy = x + s * 13, top + 9; e = np.hypot(xx - cx, yy - cy) < 5.2; p.put(np.hypot(xx - cx, yy - cy) < 6.4, INK); p.put(e, 'ffe37a'); p.put(np.hypot(xx - cx, yy - cy + 1) < 2, '1a1208'); p.put(edge(e, 1), 'fff8d0')
    outline(p); return out(p)
def flop(k=0., gasp=0.):                                 # on its side, mouth to the right
    w.size(GW, GH); p = Pic(); xx, yy = w.xx, w.yy; x, y = GX - 4, GY; h = 11 + 2 * k
    p.poly(curve([(x - 18, y - 9), (x - 32, y - 18 - 9 * k), (x - 28, y - 8), (x - 34, y - 1 - 2 * k), (x - 17, y - 3)]).tolist(), SK2); b = p.poly(curve([(x - 20, y - 4), (x - 14, y - h - 5), (x + 2, y - h - 10), (x + 14, y - h - 4), (x + 17, y - 3), (x, y), (x - 20, y - 4)]).tolist(), SK); p.put(b & (yy < y - h), SK2); p.put(b & (((xx + .8 * yy) % 7) < 1.2), SK2); be = b & (yy > y - 8); p.put(be, PALE); p.put(be & ((xx % 5) < 1), '86aa98'); p.put(edge(b, 1), SK3)
    g = 3 + 8 * gasp; gasp > .2 and p.poly([(x + 13, y - 11), (x + 32, y - 10 - g), (x + 32, y - 4), (x + 13, y - 3)], '5e1d28'); u = p.poly([(x + 11, y - 15), (x + 24, y - 14 - g), (x + 38, y - 9 - g), (x + 26, y - 8 - g * .8), (x + 12, y - 8)], 'c89a46'); p.put(edge(u, 1), 'f4d890'); p.poly([(x + 11, y - 7), (x + 26, y - 5), (x + 37, y - 2), (x + 24, y), (x + 10, y - 1)], '9a6f2f'); p.poly(curve([(x - 2, y - 7), (x - 10, y - 16 - 8 * k), (x - 16, y - 12 - 8 * k), (x - 10, y - 5)]).tolist(), SK3)
    cx, cy = x + 9, y - h - 1; p.put(np.hypot(xx - cx, yy - cy) < 6, INK); p.put(np.hypot(xx - cx, yy - cy) < 4.8, 'ffe37a'); p.put(np.hypot(xx - cx + 1, yy - cy + 1) < 1.8, '1a1208'); outline(p); return out(p)
GULPER = dict(eyes=[(eyes, dict()), (eyes, dict(look=1)), (eyes, dict(open_=.15)), (eyes, dict(look=-1))], wide=[(eyes, dict(open_=1.3, gap=14)), (eyes, dict(open_=1.6, gap=17)), (eyes, dict(open_=1.8, gap=19))], leap=[(leap, dict(jaw=1.1)), (leap, dict(jaw=1.3)), (leap, dict(jaw=.05, squash=2)), (leap, dict(jaw=.05))], flop=[(flop, dict(k=0, gasp=.1)), (flop, dict(k=.5, gasp=.7)), (flop, dict(k=1., gasp=1.)), (flop, dict(k=.4, gasp=.4))])

# ---- STILT PRIEST ----  his robe ends where the stilts begin, at (PX, PY). The censer swings on its chain
PW, PH, PX, PY = 176, 124, 82, 88; ROBE, ROBE2, ROBE3, RED, RED2 = 'c9c1a4', '8f8a78', 'f2ead0', '8c2530', 'c8424a'
def priest(ang=100., arm=20., bell=None, bow=0., sway=0., eye='ff8a3a', glint=False, wind=0., heap=False, len_=34):
    w.size(PW, PH); p = Pic(); xx, yy = w.xx, w.yy; x, y = PX, PY; top = y - 44 + bow
    if heap:                                             # fallen: a pile of cloth with a beak
        m = p.poly(curve([(x - 26, y), (x - 20, y - 11), (x - 4, y - 16 - heap), (x + 12, y - 12), (x + 26, y - 4), (x + 30, y), (x - 26, y)]).tolist(), ROBE); p.m[yy > y] = False; m &= yy <= y; p.put(m & (((xx * .5 + yy) % 9) < 1.6), ROBE2); p.put(m & (yy > y - 4), ROBE2); p.put(edge(m, 1), ROBE3); s = p.poly([(x - 10, y - 14), (x - 2, y - 16), (x + 6, y), (x - 4, y)], RED); hx, hy = x + 20, y - 9 - heap; h = np.hypot(xx - hx, yy - hy) < 8; p.put(h, ROBE2); p.put(edge(h, 1), ROBE3); p.put(np.hypot(xx - hx - 2, yy - hy - 1) < 5, INK); k = p.poly([(hx + 2, hy - 2), (hx + 17, hy + 5), (hx + 2, hy + 4)], 'e8dfc4'); p.put(np.hypot(xx - hx - 1, yy - hy) < 1.6, eye if heap > 1 else '6b3a20'); p.line([(x - 26, y - 1), (x - 38, y - 1)], '9a6f2c', 2); outline(p); return out(p)
    c = turn(x, y, sway); fl = lambda u, v: c(u, v)
    r = p.poly(curve([fl(-5, -34), fl(-11, -20), fl(-14 - wind, -4), fl(-17 - wind * 2, 7), fl(-9 - wind, 4), fl(-4, 10), fl(2, 5), fl(8, 9), fl(12 - wind * .5, 4), fl(10, -12), fl(7, -34)]).tolist(), ROBE); p.put(r & (xx < x - 5 + (y - yy) * .1), ROBE2); [p.line([fl(a, -30), fl(a * 2. - wind * .8, 5)], ROBE2) for a in (-3, 2, 5)]; p.put(edge(r, 0, 1), ROBE3); st = p.poly([fl(-1, -33), fl(4, -33), fl(7 - wind * .3, 0), fl(1 - wind * .5, 1)], RED); p.put(st & (yy % 8 < 1.4), 'e8b04a'); p.put(edge(st, 0, 1), RED2)
    X, Y = fl(2, -39); X += bow * .8; Y += bow * .5
    s = turn(X, Y + 9, arm); hand = s(17, 0); p.line([(X - 2, Y + 8), s(9, 2), hand], ROBE2, 6); p.line([(X - 2, Y + 7), s(9, 1), hand], ROBE, 3); p.put(np.hypot(xx - hand[0], yy - hand[1]) < 2.4, '3a2a22')
    h = p.poly(curve([(X - 9, Y + 9), (X - 11, Y - 3), (X - 6, Y - 13), (X + 1, Y - 17), (X + 7, Y - 9), (X + 9, Y + 1), (X + 5, Y + 9), (X - 9, Y + 9)]).tolist(), ROBE); p.put(h & (xx < X - 4), ROBE2); p.put(edge(h, 1), ROBE3); f = np.hypot((xx - X - 3) * 1.1, yy - Y - 1) < 6.4; p.put(f, INK); k = p.poly([(X + 4, Y - 1), (X + 21, Y + 6), (X + 20, Y + 8), (X + 4, Y + 6)], 'e8dfc4'); p.put(k & (yy > Y + 4), 'a39a80'); p.line([(X + 7, Y + 4), (X + 17, Y + 7)], '6b6252'); p.put((np.abs(xx - X - 3) < 1.6) & (np.abs(yy - Y + 1) < 1.3), eye)
    def ring(q): m = p.poly([q(-2, 2), q(2, 2), q(4, 9), q(7, 13), q(-7, 13), q(-4, 9)], 'c98f38'); p.line([q(-2, 3), q(-6, 12)], 'fbe6a0'); p.put(np.hypot(xx - q(0, 15)[0], yy - q(0, 15)[1]) < 1.8, '5d3f1c'); p.line([q(0, 0), q(0, 2)], '5d3f1c', 2)
    if bell is not None: s = turn(X + 3, Y + 11, -52); p.line([s(0, 0), s(20, 0)], ROBE2, 6); p.line([s(0, -1), s(20, -1)], ROBE3, 2); e = s(23, 0); p.put(np.hypot(xx - e[0], yy - e[1]) < 2.4, '3a2a22'); ring(turn(e[0], e[1], bell))
    if ang is not None:                                  # the lamp on its chain: angle 90 hangs straight down
        g = turn(X + 3, Y + 12, ang); [p.put(np.hypot(xx - g(d, 0)[0], yy - g(d, 0)[1]) < 1.1, 'd9b25a' if i % 2 else '7d5a24') for i, d in enumerate(range(4, int(len_), 3))]; cx, cy = g(len_ + 5, 0); m = np.hypot(xx - cx, yy - cy) < 6.6; p.put(m, '6b4a1e'); [p.put(np.hypot(xx - cx, yy - cy) < r_, c_) for r_, c_ in ((5, 'e07a2a'), (3.6, 'ffc04c'), (2, 'fff4c4'))]; p.put(m & (np.abs(xx - cx) < .8), '6b4a1e'); p.line([g(len_ - 1, -3), g(len_ - 1, 3)], 'fbe6a0', 2)
        if glint: spark(p, cx + 2, cy - 9)
    outline(p); return out(p)
PRIEST = dict(idle=[dict(), dict(ang=94, bow=1), dict(ang=86, bow=1), dict(ang=93)], walk=[dict(ang=112, sway=3, wind=2), dict(ang=100, sway=1, wind=3), dict(ang=72, sway=-3, wind=2), dict(ang=84, sway=-1, wind=1)],
    tell=[dict(ang=150, arm=-150, bow=1, eye='ffb347', wind=1), dict(ang=196, arm=-165, bow=2, eye='fff6dc', wind=3), dict(ang=222, arm=-170, bow=2, sway=-3, eye='fff6dc', wind=4, glint=True)],
    swing=[dict(ang=120, arm=70, bow=5, sway=5, len_=44, eye='fff6dc', wind=5), dict(ang=58, arm=40, bow=6, sway=7, len_=50, eye='fff6dc', wind=7), dict(ang=8, arm=-10, bow=4, sway=6, len_=48, eye='fff6dc', wind=5), dict(ang=-30, arm=-30, bow=1, sway=2, len_=40, wind=2)],
    call=[dict(bell=0, ang=None, eye='ffb347'), dict(bell=26, ang=None, eye='fff6dc', wind=2), dict(bell=-26, ang=None, eye='fff6dc', wind=-1)], fall=[dict(ang=-40, arm=-60, sway=24, eye='fff6dc', wind=-6), dict(ang=-80, arm=-80, sway=52, eye='fff6dc', wind=-8)], down=[dict(heap=1), dict(heap=2), dict(heap=3)])
def one(name, W, H, fn): w.size(W, H); p = Pic(); fn(p); Image.fromarray(out(p), 'RGBA').save(f'{ROOT}/Assets/Sprites/Pixel/Foes/{name}.png')
def stilt(p):                                            # one leg, fifteen units of it: foot rest at the top, weed where the water stands
    xx, yy = w.xx, w.yy; m = (np.abs(xx - 7) < 2.6) & (yy > 1); p.put(m, '6b4e30'); p.put(m & (xx < 6), 'a37a48'); p.put(m & ((yy + 3 * np.sin(xx)) % 41 < 1.5), '3a2a1c'); [p.put((np.abs(xx - 7) < 3.6) & (np.abs(yy - a) < 3), '8a7a5a') or p.put((np.abs(xx - 7) < 3.6) & (np.abs(yy - a + 2) < .7), 'cbb98a') for a in (30, 96, 170)]; p.put((np.abs(xx - 7) < 5.6) & (yy < 5), '4a3320'); q = m & (yy > 26 + 4 * np.sin(xx * 2.)); p.put(q & (xx > 7), '3b5a3e'); [p.line([(7 + s, a), (7 + s * 4, a + 9)], '55875a', 1) for s, a in ((1, 44), (-1, 70), (1, 128), (-1, 150), (1, 205))]; p.poly([(3, 240), (11, 240), (9, 247), (5, 247)], '3a4248'); outline(p)
one('stilt', 14, 248, stilt)

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/Temp/small_foes', exist_ok=True); as_ = lambda draw, moves: {m: [(draw, k) for k in l] for m, l in moves.items()}
    for name, moves, cw, ch, px, py in (('LampThief', as_(thief, THIEF), TW, TH, TX, TY), ('Gulper2', GULPER, GW, GH, GX, GY), ('StiltPriest', as_(priest, PRIEST), PW, PH, PX, PY)):
        F = [(f'{m}_{i}', f(**k)) for m, l in moves.items() for i, (f, k) in enumerate(l)]; C = 6; sheet = np.zeros((-(-len(F) // C) * ch, C * cw, 4), 'u1')
        for i, (_, a) in enumerate(F): sheet[i // C * ch:i // C * ch + ch, i % C * cw:i % C * cw + cw] = a
        sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/{name}.png'); json.dump(dict(cw=cw, ch=ch, cols=C, px=px, py=py, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/{name}.json', 'w'))
        o = Image.new('RGB', im.size, (38, 74, 86)); o.paste(im, (0, 0), im); o.resize((im.width * 2, im.height * 2), 0).save(f'{ROOT}/Temp/small_foes/{name}_look.png'); print(name, len(F), im.size)
