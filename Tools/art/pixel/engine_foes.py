# Who lives in the engine (WORLDS.md). Around them all is red and brown, so they are cold steel and soot, and the only hot thing on them is the part that hurts.
#   py -3 engine_foes.py [Name]  -> Assets/Sprites/Pixel/Foes/{Stoker,PipeBat,Press,Waker}.png, sheets/foes/*.json, a look in Temp/small_foes/
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import worlds as w; from worlds import Pic, edge, curve, noise
from street_foes import out, outline, spark, turn, ROOT
INK, SOOT, STEEL, MID, LIT, SHINE = '0c0a10', '1c1f28', '333c48', '556472', '8a9dab', 'd3e0e4'; RUST, RED, HOT, FIRE, WHITE = '7a3524', 'b8402a', 'f08a2c', 'ffc45a', 'fff3cc'; BONE, BONE2 = 'e6e0cc', 'a8a290'
def ball(p, x, y, rx, ry, c=(SOOT, STEEL, MID, LIT)):     # a riveted belly of iron, lit from the upper left
    xx, yy = w.xx, w.yy; m = np.hypot((xx - x) / rx, (yy - y) / ry) < 1; p.put(m, c[0]); d = np.hypot((xx - x + rx * .22) / rx, (yy - y + ry * .26) / ry); p.put(m & (d < .86), c[1]); p.put(m & (d < .52), c[2]); p.put(edge(m, 1) & (xx < x + rx * .3), c[3]); p.put(edge(m, 0, 1) & (yy < y + ry * .2), c[3]); return m

# ---- STOKER ---- looks right, stands at (SX, SY)
SW, SH, SX, SY = 136, 84, 52, 73
def stoker(step=((-5, 0), (6, 0)), bob=0., lean=0., door=0., heat=.4, shovel=-62., grip=(9, 6), puff=0, eye='ffb347', gout=0, glint=False, head=0.):
    w.size(SW, SH); p = Pic(); xx, yy = w.xx, w.yy; x, y = SX, SY - 1; bx, by = x + lean, y - 24 + bob
    for (fx, fy), c, c2 in zip(step, (STEEL, MID), (MID, LIT)): p.line([(bx + fx * .7, by + 12), (x + fx, y - fy - 3)], c, 4); p.line([(bx + fx * .7 - 1, by + 12), (x + fx - 1, y - fy - 3)], c2, 1); p.poly([(x + fx - 5, y - fy), (x + fx - 3, y - fy - 4), (x + fx + 4, y - fy - 4), (x + fx + 9, y - fy)], c); p.line([(x + fx - 4, y - fy), (x + fx + 9, y - fy)], INK)
    t = turn(bx - 13, by - 10, -8 + lean); p.poly([t(-3, 4), t(-4, -14), t(4, -14), t(4, 4)], SOOT); p.line([t(-4, -13), t(-3, 3)], MID); p.poly([t(-6, -17), t(6, -17), t(5, -13), t(-5, -13)], STEEL); p.line([t(-6, -17), t(6, -17)], LIT)            # a chimney on his back
    for i in range(puff): c = t(-2 - i * 5, -22 - i * 5); m = np.hypot(xx - c[0], yy - c[1]) < 3.4 + i * 1.6; p.put(m, ('8d7a78', '6b5856', '4d3f40')[i % 3])
    b = ball(p, bx, by, 18, 17); [p.put(np.hypot(xx - bx - 16 * np.cos(a), yy - by - 15 * np.sin(a)) < 1.1, LIT) for a in np.arange(.4, 6.2, .52)]
    ox, oy = bx + 5, by + 2; o = np.hypot(xx - ox, yy - oy) < 9.5; p.put(np.hypot(xx - ox, yy - oy) < 11.6, INK); p.put((np.abs(np.hypot(xx - ox, yy - oy) - 11) < .9) & (yy < oy + 2), LIT); n = noise(6, 2, 3 + int(heat * 9)); h = np.clip((yy - oy + 9) / 19. + (n - .5) * .5 + (heat - .5) * .9, 0, 1); [p.put(o & (h >= a), c) for a, c in ((0, '5a1c14'), (.25, 'a8381a'), (.5, HOT), (.74, FIRE), (.94, WHITE))]
    if door < .5: p.put(o & ((xx - int(ox)) % 5 < 2), INK); p.put(o & (np.abs(yy - oy) < 1), INK)
    else: p.poly([(ox + 9, oy - 9), (ox + 9 + 8 * door, oy - 12), (ox + 9 + 8 * door, oy + 11), (ox + 9, oy + 9)], STEEL); p.line([(ox + 9 + 8 * door, oy - 12), (ox + 9 + 8 * door, oy + 11)], LIT); p.line([(ox + 10, oy - 8), (ox + 10, oy + 8)], HOT)
    hx, hy = bx + 11 + head, by - 21 + abs(head) * .4; p.line([(bx + 5, by - 12), (hx - 1, hy + 3)], SOOT, 9); p.line([(bx + 1, by - 13), (hx - 5, hy + 2)], MID, 1); p.put(np.hypot(xx - hx, yy - hy) < 7, STEEL); m = np.hypot(xx - hx, yy - hy) < 7; p.put(m & (xx > hx + 1), SOOT); p.put(edge(m, 1), LIT)
    p.poly([(hx + 4, hy - 3), (hx + 20, hy + 3), (hx + 19, hy + 6), (hx + 4, hy + 4)], BONE2); p.poly([(hx + 4, hy - 3), (hx + 20, hy + 3), (hx + 4, hy + 1)], BONE); k = p.poly([(hx - 8, hy - 3), (hx + 6, hy - 6), (hx + 5, hy - 11), (hx - 6, hy - 9)], RUST); p.put(edge(k, 1), RED); p.put(np.hypot(xx - hx - 2, yy - hy + 1) < 2.3, INK); p.put(np.hypot(xx - hx - 2, yy - hy + 1) < 1.6, eye)
    g = turn(bx + grip[0], by + grip[1], shovel); p.line([g(-20, 0), g(22, 0)], '6b4a30', 3); p.line([g(-20, -1), g(22, -1)], 'a5764a', 1); q = p.poly([g(20, -6), g(33, -5), g(36, 0), g(33, 5), g(20, 6)], MID); p.line([g(20, -6), g(33, -5)], SHINE); p.put(q & (yy > g(28, 0)[1] + 2), STEEL)
    v = p.poly(curve([(bx - 13, by - 7), (bx - 4, by - 9), (bx + grip[0] + 2, by + grip[1] - 1), (bx + grip[0] - 3, by + grip[1] + 4), (bx - 8, by + 7), (bx - 16, by + 9), (bx - 13, by - 7)]).tolist(), SOOT); p.line(curve([(bx - 13, by - 7), (bx - 4, by - 9), (bx + grip[0] + 2, by + grip[1] - 1)]).tolist(), LIT); [p.line([(bx - 13 + i * 5, by + 7 - i), (bx - 9 + i * 5, by - 1)], STEEL) for i in range(3)]
    if gout:                                              # fire out of his belly, along the ground
        L = (34, 58, 46)[gout - 1]
        for a, r, c in ((1., 1., 'c4401c'), (.86, .74, HOT), (.68, .5, FIRE), (.46, .28, WHITE)): f = [(ox + 6, oy)]; top = [(ox + 6 + L * a * u, oy - (4 + 11 * np.sin(u * 2.6)) * r - 2 * np.sin(u * 19 + gout)) for u in np.linspace(0, 1, 14)]; bot = [(ox + 6 + L * a * u, oy + 4 + (3 + 9 * np.sin(u * 2.7)) * r + 1.6 * np.sin(u * 23 + gout)) for u in np.linspace(1, 0, 14)]; p.poly(top + bot, c)
    if glint: spark(p, ox, oy - 14, 7)
    outline(p, INK); return out(p)
S4 = [((-7, 0), (8, 0)), ((-2, 4), (5, 0)), ((8, 0), (-7, 0)), ((5, 0), (-2, 4))]
CARRY = dict(shovel=33, grip=(8, 5))
STOKER = dict(idle=[dict(puff=1, **CARRY), dict(bob=1, puff=2, heat=.5, **CARRY)], walk=[dict(step=S4[0], puff=1, **CARRY), dict(step=S4[1], bob=-2, lean=2, puff=2, heat=.5, **CARRY), dict(step=S4[2], puff=1, **CARRY), dict(step=S4[3], bob=-2, lean=2, puff=2, heat=.5, **CARRY)],
    open=[dict(door=.6, heat=.7, lean=-2, shovel=-168, grip=(-2, 9), head=-2, eye=FIRE, puff=2), dict(door=1, heat=.95, lean=-5, bob=1, shovel=-156, grip=(-4, 8), head=-4, eye=WHITE, puff=3), dict(door=1, heat=1.2, lean=-6, bob=2, shovel=-152, grip=(-4, 8), head=-5, eye=WHITE, puff=3, glint=True)],
    blast=[dict(door=1, heat=1.2, lean=5, bob=1, shovel=176, grip=(-6, 10), eye=WHITE, gout=1, step=S4[0]), dict(door=1, heat=1.2, lean=7, bob=2, shovel=172, grip=(-6, 10), eye=WHITE, gout=2, step=S4[0], puff=3), dict(door=1, heat=1., lean=6, bob=2, shovel=174, grip=(-6, 10), eye=FIRE, gout=3, step=S4[0], puff=3)],
    spent=[dict(door=1, heat=.2, bob=3, lean=2, shovel=24, grip=(7, 6), head=3, eye=HOT, puff=3), dict(door=1, heat=.1, bob=4, lean=2, shovel=22, grip=(7, 6), head=4, eye=HOT, puff=2)])

# ---- PIPE BAT ---- held by its middle (BX, BY)
BW, BH, BX, BY = 64, 48, 32, 24
def bat(wing=0., hang=False, eye=HOT, tail=0., dart=False, sparks=0, wide=0.):
    w.size(BW, BH); p = Pic(); xx, yy = w.xx, w.yy; x, y = BX, BY
    if hang:
        p.line([(x - 2, y - 14), (x - 2, y - 7)], MID); p.line([(x + 2, y - 14), (x + 2, y - 7)], MID); b = p.poly(curve([(x - 6, y - 8), (x - 7, y + 2), (x - 3, y + 9), (x, y + 12), (x + 3, y + 9), (x + 7, y + 2), (x + 6, y - 8), (x - 6, y - 8)]).tolist(), SOOT); p.line([(x, y - 7), (x, y + 8)], INK); p.put(edge(b, 0, 1), MID); [p.line([(x + s * 6, y - 6), (x + s * 2, y + 7)], STEEL) for s in (-1, 1)]; p.put(np.hypot(xx - x, yy - y - 10) < 4, STEEL); [p.poly([(x + s * 1, y + 13), (x + s * 5, y + 18), (x + s * 4, y + 11)], STEEL) for s in (-1, 1)]; wide > 0 and [p.put(np.hypot(xx - x - s * 2, yy - y - 10) < 1.5, eye) for s in (-1, 1)]
    else:
        for s, c in ((-1, STEEL), (1, SOOT)):
            v = turn(x + s * 3, y - 2, (-90 + s * 90) - s * wing); L = 21; f = 1 if s > 0 else -1; m = p.poly([v(0, -2 * f), v(8, -7 * f), v(L, -3 * f), v(L - 3, 3 * f), v(L - 7, 1 * f), v(L - 10, 6 * f), v(L - 13, 3 * f), v(2, 6 * f)], c); p.line([v(0, -2 * f), v(8, -7 * f), v(L, -3 * f)], LIT); p.line([v(8, -7 * f), v(L - 10, 6 * f)], MID)
        p.put(np.hypot((xx - x) / 1.05, yy - y) < 6.5, SOOT); m = np.hypot((xx - x) / 1.05, yy - y) < 6.5; p.put(edge(m, 1), LIT); [p.poly([(x + s * 2, y - 5), (x + s * 5, y - 12), (x + s * 6, y - 3)], STEEL) for s in (-1, 1)]; [p.put(np.hypot(xx - x - 1 - s * 2.6, yy - y + .5) < 1.7, eye) for s in (-1, 1)]; p.put((np.abs(xx - x - 1) < 2.5) & (yy == y + 4), BONE)
        c = curve([(x - 3, y + 5), (x - 8 - tail, y + 9), (x - 15 - tail, y + 7 + tail * .3)]).tolist(); p.line(c, MID, 2); e = c[-1]; [p.put(np.hypot(xx - e[0], yy - e[1]) < r, q) for r, q in ((3.6, HOT), (2.2, FIRE), (1.1, WHITE))]
    r = np.random.default_rng(3 + sparks)
    for _ in range(sparks * 3): a, d = r.uniform(0, 6.3), r.uniform(9, 20); p.line([(x + d * np.cos(a), y + d * np.sin(a) * .8), (x + (d + 4) * np.cos(a + .3), y + (d + 4) * np.sin(a + .3) * .8)], FIRE if _ % 2 else WHITE)
    outline(p, INK); return out(p)
BAT = dict(idle=[dict(hang=True)], wake=[dict(hang=True, wide=1), dict(hang=True, wide=1, eye=WHITE, sparks=1)], fly=[dict(wing=34), dict(wing=4), dict(wing=-30), dict(wing=4)], tell=[dict(wing=50, eye=FIRE, sparks=1), dict(wing=58, eye=WHITE, sparks=2)], dart=[dict(wing=-52, eye=WHITE, tail=6, sparks=2)])

# ---- PRESS ---- a machine with feet. Stands at (RX, RY); its top is flat and can be stood on
RW, RH, RX, RY = 88, 88, 44, 79
def press(leg=12, squash=0, up=0, look=0, glow=.4, feet=0, gap=2, glint=False):
    w.size(RW, RH); p = Pic(); xx, yy = w.xx, w.yy; x, y = RX, RY - 1 - up; b = y - leg; top = b - 26 - gap + squash
    for s in (-1, 1): kx = x + s * (14 + feet); p.line([(x + s * 11, b), (kx + s * 3, (b + y) / 2)], MID, 4); p.line([(kx + s * 3, (b + y) / 2), (kx, y - 3)], STEEL, 4); [p.line([(kx, y - 3), (kx + d, y)], LIT, 2) for d in (-6, 0, 6)]; p.put(np.hypot(xx - kx - s * 3, yy - (b + y) / 2) < 2.6, LIT)
    m = (np.abs(xx - x) < 23) & (yy > b - 12) & (yy <= b + 1); p.put(m, SOOT); p.put(m & (xx < x - 15), STEEL); p.put(m & (yy == int(b - 11)), MID); p.put(m & (yy >= b), HOT)                     # the lower jaw
    for s in (-1, 1): p.put((np.abs(xx - x - s * 17) < 2.5) & (yy > top + 8) & (yy < b - 8), LIT); p.put((np.abs(xx - x - s * 17 - 1) < 1) & (yy > top + 8) & (yy < b - 8), STEEL)
    g = (np.abs(xx - x) < 14) & (yy > top + 12) & (yy < b - 11); p.put(g, INK); h = glow + (yy - top - 12) / 40.; [p.put(g & (h > a) & (yy < b - 12), c) for a, c in ((.4, 'a8381a'), (.62, HOT), (.85, FIRE), (1.05, WHITE))]
    m = (np.abs(xx - x) < 24) & (yy >= top) & (yy < top + 15); p.put(m, STEEL); p.put(m & (xx > x + 12), SOOT); p.put(m & (yy < top + 4), MID); p.put(m & (yy < top + 1), SHINE); p.put(m & (yy == int(top + 14)), INK); [p.put(np.hypot(xx - x - d, yy - top - 9) < 1.4, LIT) for d in (-20, 20)]
    e = (np.abs(xx - x - 3) < 9) & (np.abs(yy - top - 9) < 2.5); p.put(e, INK); [p.put((np.abs(xx - x - 3 - look - s * 4) < 1.6) & (np.abs(yy - top - 9) < 1.6), WHITE if glow > .8 else HOT) for s in (-1, 1)]; glint and spark(p, x + 7, top + 6, 7)
    outline(p, INK); return out(p)
PRESS = dict(idle=[dict(), dict(leg=11, look=2)], walk=[dict(leg=12, feet=-3), dict(leg=14, feet=2, look=2)], tell=[dict(leg=8, glow=.7, gap=5, look=3), dict(leg=5, glow=.95, gap=8, look=3, feet=3), dict(leg=4, glow=1.05, gap=9, look=3, feet=3, glint=True)], air=[dict(leg=15, up=5, glow=1., gap=9, look=3, feet=-4)], land=[dict(leg=4, glow=.6, gap=-3, feet=6), dict(leg=6, glow=.4, gap=-1, feet=4)])

# ---- THE OLD SMITH ---- an owl, the only one who still comes to work. Stands at (OX, OY), the anvil to his right
OW, OH, OX, OY = 104, 72, 40, 63
def smith(arm=0., ham=8., bow=0., look=0, spark_=0, breath_=0):
    w.size(OW, OH); p = Pic(); xx, yy = w.xx, w.yy; x, y = OX, OY - 1; F1, F2, F3 = '4a3a34', '7a6456', 'b8a48c'; AP = '8f5a34'
    ax = x + 34; p.poly([(ax - 9, y - 17), (ax + 14, y - 17), (ax + 14, y - 11), (ax + 4, y - 9), (ax + 4, y - 4), (ax + 9, y), (ax - 7, y), (ax - 3, y - 4), (ax - 3, y - 9), (ax - 9, y - 12)], STEEL); p.poly([(ax - 17, y - 16), (ax - 8, y - 17), (ax - 8, y - 12)], MID); p.line([(ax - 16, y - 17), (ax + 14, y - 17)], SHINE); p.line([(ax - 6, y - 1), (ax + 8, y - 1)], SOOT); p.line([(ax - 8, y - 19), (ax + 5, y - 19)], HOT, 2); p.line([(ax - 6, y - 20), (ax + 2, y - 20)], FIRE)
    b = p.poly(curve([(x - 14, y - 2), (x - 16, y - 18 - breath_), (x - 8 + bow, y - 32), (x + 8 + bow, y - 32), (x + 14 + bow * .5, y - 18), (x + 11, y - 2), (x - 14, y - 2)]).tolist(), F1); p.put(b & (np.hypot((xx - x - 3) / 10, (yy - y + 16) / 15) < 1), F2); a = b & (np.abs(xx - x - 4) < 9) & (yy > y - 20); p.put(a, AP); p.put(a & (xx < x - 2), '6b4226'); p.put(a & (yy == int(y - 20)), 'd09a60'); p.put(edge(b, 1), F3); [p.line([(x + d, y - 3), (x + d + s, y)], 'c98f38', 2) for d in (-6, 5) for s in (-3, 0, 4)]
    hx, hy = x + 2 + bow * 1.5, y - 38 + abs(bow) * .6; m = np.hypot((xx - hx) / 13, (yy - hy) / 11) < 1; p.put(m, F1); p.put(edge(m, 1), F3); [p.poly([(hx + s * 6, hy - 8), (hx + s * 14, hy - 18), (hx + s * 12, hy - 5)], F1 if s > 0 else F2) for s in (-1, 1)]
    for s in (-1, 1): cx = hx + s * 5.5 + 1; p.put(np.hypot(xx - cx, yy - hy) < 5.6, F3); p.put(np.hypot(xx - cx, yy - hy) < 3.4, 'ffc45a'); p.put(np.hypot(xx - cx - look, yy - hy) < 1.6, INK); p.put((np.hypot(xx - cx, yy - hy) < 5.8) & (yy < hy - 2.4), F1)
    p.poly([(hx - 1, hy + 2), (hx + 4, hy + 2), (hx + 2, hy + 8)], 'c98f38'); [p.line([(hx + d, hy + 9), (hx + d * .7, hy + 15)], 'e6e0cc') for d in (-3, 0, 3, 6)]
    g = turn(x + 10 + bow, y - 25, arm); p.line([g(0, 0), g(13, 0)], F1, 6); p.line([g(0, -2), g(13, -2)], F3, 1); h = turn(*g(14, 0), ham); p.line([h(-3, 0), h(16, 0)], 'a5764a', 2); q = p.poly([h(14, -6), h(20, -6), h(20, 6), h(14, 6)], MID); p.line([h(14, -6), h(20, -6)], SHINE); p.put(edge(q, 0, 1), LIT)
    r = np.random.default_rng(5)
    for i in range(spark_ * 7): a_, d_ = r.uniform(3.4, 6.), r.uniform(5, 9 + 9 * spark_); p.line([(ax - 2 + d_ * np.cos(a_), y - 20 + d_ * np.sin(a_)), (ax - 2 + (d_ + 3) * np.cos(a_), y - 20 + (d_ + 3) * np.sin(a_))], WHITE if i % 3 else FIRE)
    outline(p, INK); return out(p)
SMITH = dict(idle=[dict(), dict(breath_=1, look=1), dict(breath_=1), dict(look=-1)], work=[dict(arm=-35, ham=-60, bow=-1), dict(arm=-66, ham=-96, bow=-2), dict(arm=-72, ham=-112, bow=-2), dict(arm=12, ham=10, bow=3, spark_=2), dict(arm=10, ham=9, bow=3, spark_=1), dict(arm=2, bow=1)])

# ---- THE WAKER ---- a rooster of iron with a key in his back. Looks right, stands at (WX, WY)
WW, WH, WX, WY = 216, 148, 92, 134
def waker(bx=0., by=0., tilt=0., head=(27, -45), beak=0., look=0., door=0., heat=.35, legs=((-7, 0), (9, 0)), tail=0., key=0, comb=.5, wing=0., eye=HOT, glint=False, sparks=0, off=0):
    # off: how much of his iron is gone. 1 the shutter of his wing and half his tail, 2 the back of the boiler, 3 all of it: rods, and what burns in them
    w.size(WW, WH); p = Pic(); xx, yy = w.xx, w.yy; x, y = WX, WY - 1; cx, cy = x + bx, y - 42 + by; t = turn(cx, cy, tilt)
    # the tail: five sickles of steel, they rattle when he turns
    for i, (a, L) in enumerate(((-148, 38), (-134, 50), (-120, 56), (-106, 52), (-92, 40))):
        if i in ((), (0, 3), (0, 3, 4), (0, 1, 3, 4))[off]: continue
        a += tail * (i - 1) * .35; q = turn(*t(-17, -6), tilt + a); c = curve([q(0, 0), q(L * .6, -2 - i), q(L, 9), q(L * .96, 21)]); d = curve([q(0, 6), q(L * .55, 5), q(L * .86, 13), q(L * .96, 21)]); p.poly(c.tolist() + d.tolist()[::-1], (SOOT, STEEL, SOOT, STEEL, SOOT)[i]); p.line(c.tolist(), (MID, LIT, MID, SHINE, LIT)[i], 1)
    # legs: thigh of plate, shin of pipe, three claws, a spur
    for (fx, fy), c, c2, z in zip(legs, (SOOT, STEEL), (MID, LIT), (-4, 5)):
        hip = t(z, 14); foot = (x + fx, y - fy); knee = ((hip[0] + foot[0]) / 2 - 5, (hip[1] + foot[1]) / 2 + 1); p.line([hip, knee], c, 10); p.line([(hip[0] - 3, hip[1]), (knee[0] - 3, knee[1])], c2, 1); p.line([knee, (foot[0], foot[1] - 3)], c, 5); p.line([(knee[0] - 2, knee[1]), (foot[0] - 2, foot[1] - 3)], c2, 1); p.put(np.hypot(xx - knee[0], yy - knee[1]) < 3.4, MID); p.put(np.hypot(xx - knee[0], yy - knee[1]) < 1.4, INK)
        [p.line([(foot[0], foot[1] - 3), (foot[0] + d, foot[1])], c2 if d > 0 else c, 3) for d in (-7, 5, 13)]; p.line([(foot[0] - 1, foot[1] - 9), (foot[0] - 9, foot[1] - 13)], SHINE, 2)
    # the body: a boiler with ribs, leaning forward
    ax = np.deg2rad(tilt - 14); u = ((xx - cx) * np.cos(ax) + (yy - cy) * np.sin(ax)) / 27; v = (-(xx - cx) * np.sin(ax) + (yy - cy) * np.cos(ax)) / 19.5; swell = 1 + .16 * door; m = np.hypot(u / swell, v / swell) < 1; p.put(m, SOOT); d = np.hypot(u + .2, v + .3); p.put(m & (d < .95), STEEL); p.put(m & (d < .55), MID); [p.put(m & (np.abs(u - k) < .03), INK) for k in (-.62, -.24, .14)]; [p.put(m & (np.abs(u - k - .05) < .025) & (v < .3), LIT) for k in (-.62, -.24, .14)]; p.put(edge(m, 1), SHINE); p.put(edge(m, 0, 1) & (v < .4), LIT)
    if off > 1:
        # the shell is torn: a ragged edge, fire behind it, and the ribs it was riveted to
        ns = noise(5, 2, 31); torn = m & (u < (-.05 if off == 2 else 9) + (ns - .5) * .5); fire = np.clip(.62 - np.hypot(u - (.1 if off == 3 else -.3), v - .1) * (.55 if off == 3 else .7) + (noise(7, 2, 9 + key + int(heat * 9)) - .5) * .7 + heat * .25, 0, 1); p.put(torn, INK); [p.put(torn & (fire > a), q) for a, q in ((.18, '4d1812'), (.38, 'a8381a'), (.58, HOT), (.78, FIRE), (.93, WHITE))]
        [p.put(torn & (np.abs(u - k - .1 * (1 - v * v)) < .045), STEEL) for k in (-.8, -.5, -.2, .1, .4, .7)]; [p.put(torn & (np.abs(u - k - .02 - .1 * (1 - v * v)) < .02) & (v < .2), SHINE) for k in (-.8, -.5, -.2, .1, .4, .7)]; p.put(torn & (np.abs(v + .02) < .06), SOOT); p.put(edge(torn, 0, -1) & m & (off == 2), SHINE); p.put(edge(m, 1) & torn, LIT)
    # the key. It has not stopped since the last morning somebody wound it
    k0, k1 = t(-8, -19), t(-12, -31); p.line([k0, k1], MID, 4); p.line([k0, k1], LIT, 1); r = (1., .72, .3, .72)[key % 4]; [p.put((np.hypot((xx - k1[0] - s * 7.5 * r) / max(.4, r), yy - k1[1] + 2) < 7) & (np.hypot((xx - k1[0] - s * 7.5 * r) / max(.4, r), yy - k1[1] + 2) > 3.4), LIT if s < 0 else MID) for s in (-1, 1)]; p.put(np.hypot(xx - k1[0], yy - k1[1]) < 3, SHINE)
    # neck: rings, one over the other, up to the head
    hx, hy = cx + head[0], cy + head[1]; n0, n1 = t(15, -8), (hx - 3, hy + 5); mid = ((n0[0] + n1[0]) / 2 + 5, (n0[1] + n1[1]) / 2 + 3); c = curve([n0, mid, n1]); N = 9; blades = []
    for i in range(N): q = c[int(i * (len(c) - 1) / (N - 1))]; r = (15 - 7.5 * i / (N - 1)) * (1 if off < 3 else .5 + .1 * (i % 2)); m = np.hypot(xx - q[0], (yy - q[1]) * 1.12) < r; p.put(m, STEEL if i % 2 else SOOT); p.put(edge(m, 1) & (xx < q[0] + 3), LIT if i % 2 else MID); p.put(edge(m, 0, 1), LIT if i % 2 else MID)
    for i, (u_, L_) in enumerate(((-16, 20), (-9, 25), (-2, 27), (5, 25), (12, 19))):
        if off == 3 or off == 2 and i in (0, 1, 3): continue
        q = turn(*mid, tilt + 4); s_ = p.poly([q(u_ * .55 - 3, -4), q(u_ * .55 + 3, -4), q(u_ + 2, L_ * .55), q(u_ * 1.15, L_ - 4), q(u_ - 3, L_ * .5)], (SOOT, STEEL, SOOT, STEEL, SOOT)[i]); p.put(edge(s_, 0, 1), (MID, LIT, SHINE, LIT, MID)[i])
    # the furnace in his chest
    ox, oy = t(16, 1); o = np.hypot(xx - ox, yy - oy) < 9.5 + 1.5 * door; p.put(np.hypot(xx - ox, yy - oy) < 12 + 1.5 * door, INK); p.put((np.abs(np.hypot(xx - ox, yy - oy) - 11.4 - 1.5 * door) < .9) & (yy < oy + 3), LIT); nn = noise(6, 2, 5 + int(heat * 7)); h = np.clip((yy - oy + 10) / 21. + (nn - .5) * .5 + (heat - .5) * .9, 0, 1); [p.put(o & (h >= a), q) for a, q in ((0, '4d1812'), (.25, 'a8381a'), (.5, HOT), (.74, FIRE), (.94, WHITE))]
    if off == 3: pass
    elif door < .5: p.put(o & ((xx - int(ox)) % 5 < 2), INK); p.put(o & (np.abs(yy - oy) < 1), INK)
    else: p.poly([(ox + 10, oy - 10), (ox + 18, oy - 14), (ox + 18, oy + 11), (ox + 10, oy + 10)], STEEL); p.line([(ox + 18, oy - 14), (ox + 18, oy + 11)], SHINE); p.line([(ox + 11, oy - 9), (ox + 11, oy + 9)], HOT)
    # wing: three plates of a shutter
    if off: q = turn(*t(-10, -5), tilt + 14 + wing); p.line([q(6, 0), q(-18, 3)], MID, 4); p.line([q(6, -1), q(-18, 2)], SHINE, 1); off < 3 and p.poly([q(-14, 0), q(-20, 1), q(-27, 9), q(-22, 9)], STEEL)
    for i in range(3 if not off else 0): q = turn(*t(-10, -7 + i * 5), tilt + 14 + wing * (1.2 - i * .25)); s = p.poly([q(-3, -4), q(12, -5), q(-20 + i * 3, 9 - wing * .04), q(-26 + i * 3, 5)] if wing == 0 else [q(8, -4), q(4, 4), q(-34 + i * 5, 5), q(-36 + i * 5, -2)], (STEEL, SOOT, STEEL)[i]); p.put(edge(s, 1), (SHINE, LIT, LIT)[i])
    # head: comb like a gear out of the fire, beak like a pair of shears
    f = turn(hx, hy, look); g = {0: ('7a2a1c', RED), 1: (RED, HOT), 2: (HOT, FIRE), 3: (FIRE, WHITE)}[int(np.clip(comb * 3, 0, 3))]
    for i, (u_, h_) in enumerate(((-10, 9), (-4, 14), (3, 15), (10, 10))): q = p.poly([f(u_ - 4, -5), f(u_ - 3, -4 - h_ * .6), f(u_ - 1.5, -5 - h_), f(u_ + 1.5, -5 - h_), f(u_ + 3, -4 - h_ * .6), f(u_ + 4, -5)], g[0]); p.put(edge(q, 1) | edge(q, 0, 1), g[1])
    p.poly([f(-10, -4), f(10, -4), f(9, -8), f(-9, -8)], g[0]); m = np.hypot(xx - hx, (yy - hy) * 1.05) < 9.5; p.put(m, STEEL); p.put(m & (np.hypot(xx - hx + 3, yy - hy + 3) < 7), MID); p.put(edge(m, 1), SHINE); p.put(m & (yy > hy + 4), SOOT); p.poly([f(-1, 8), f(7, 6), f(8, 15), f(4, 21), f(0, 16)], g[0]); p.line([f(1, 9), f(2, 17)], g[1])
    a = beak * 22; up, dn = turn(*f(6, -1), look - a), turn(*f(6, 3), look + a * 1.1); p.poly([dn(0, -2), dn(10, -1), dn(11, 1), dn(0, 5)], MID); p.poly([up(-1, -6), up(9, -4), up(15, 1), up(15, 6), up(11, 3), up(-1, 3)], LIT); p.line([up(-1, -6), up(9, -4), up(15, 1), up(15, 5)], SHINE); beak > .3 and p.poly([f(7, 0), f(12, -2 - beak * 3), f(12, 4 + beak * 4), f(7, 3)], HOT)
    e = f(2, -2); p.put(np.hypot(xx - e[0], yy - e[1]) < 3.6, INK); p.put(np.hypot(xx - e[0], yy - e[1]) < 2.5, eye); p.put(np.hypot(xx - e[0], yy - e[1]) < 1, WHITE)
    if glint: spark(p, *f(20, -9), 8)
    r = np.random.default_rng(11 + sparks)
    for i in range(sparks * 5): a_, d_ = r.uniform(3.3, 6.1), r.uniform(14, 40); p.line([(hx + d_ * np.cos(a_), hy + 20 + d_ * np.sin(a_)), (hx + (d_ + 4) * np.cos(a_), hy + 20 + (d_ + 4) * np.sin(a_))], FIRE if i % 2 else HOT)
    outline(p, INK); return out(p)
L0 = ((-7, 0), (9, 0)); WAKER = dict(idle=[dict(key=0), dict(key=1, by=1, head=(27, -44)), dict(key=2, by=1, head=(26, -44)), dict(key=3)],
    step=[dict(legs=((-14, 0), (15, 8)), by=-1, bx=2, head=(32, -44), key=0), dict(legs=((-11, 0), (18, 0)), bx=4, by=1, head=(24, -46), key=1), dict(legs=((8, 9), (3, 0)), by=-1, bx=3, head=(32, -44), key=2), dict(legs=((14, 0), (-4, 0)), bx=4, by=1, head=(24, -46), key=3)],
    aim=[dict(head=(18, -52), tilt=-8, look=-14, eye=FIRE, comb=.7, tail=12, key=1), dict(head=(9, -55), tilt=-14, look=-26, eye=WHITE, comb=1, tail=22, by=2, key=2), dict(head=(7, -55), tilt=-15, look=-28, eye=WHITE, comb=1, tail=24, by=2, key=2, glint=True)],
    peck=[dict(head=(52, -6), tilt=20, look=38, bx=6, by=3, legs=((-12, 0), (18, 0)), eye=WHITE, comb=1, tail=-18), dict(head=(58, 18), tilt=30, look=58, bx=9, by=6, legs=((-12, 0), (20, 0)), eye=WHITE, comb=1, tail=-26, sparks=2)],
    lift=[dict(head=(50, 2), tilt=20, look=36, bx=6, by=4, legs=((-12, 0), (18, 0)), eye=FIRE, comb=.6, tail=-8, key=1), dict(head=(36, -28), tilt=8, look=10, bx=3, by=2, legs=((-10, 0), (14, 0)), eye=FIRE, comb=.5, tail=4, key=2)],
    crouch=[dict(by=9, tilt=6, head=(26, -36), wing=20, tail=-8, legs=((-11, 0), (13, 0)), eye=FIRE, comb=.7), dict(by=15, tilt=10, head=(26, -32), wing=34, tail=-14, legs=((-13, 0), (15, 0)), eye=WHITE, comb=1, glint=True)],
    air=[dict(tilt=-22, head=(24, -46), legs=((12, 14), (28, 20)), wing=64, tail=26, beak=.5, eye=WHITE, comb=1), dict(tilt=-6, head=(28, -40), legs=((4, 4), (20, 6)), wing=84, tail=18, beak=.3, eye=WHITE, comb=1)],
    land=[dict(by=14, tilt=12, head=(30, -30), legs=((-16, 0), (20, 0)), wing=24, tail=-22, sparks=2), dict(by=7, tilt=6, head=(28, -38), legs=((-14, 0), (17, 0)), tail=-8)],
    fill=[dict(door=.6, heat=.6, head=(20, -46), tilt=-6, look=-10, eye=FIRE, comb=.6, key=0), dict(door=1, heat=.9, head=(14, -48), tilt=-12, look=-22, by=-2, eye=FIRE, comb=.8, tail=10, key=1), dict(door=1.4, heat=1.2, head=(9, -48), tilt=-18, look=-34, by=-3, eye=WHITE, comb=1, tail=20, key=2, sparks=1), dict(door=1.4, heat=1.2, head=(8, -48), tilt=-18, look=-36, by=-3, eye=WHITE, comb=1, tail=22, key=3, sparks=1, glint=True)],
    cry=[dict(head=(36, -52), tilt=-14, look=-34, beak=1.1, eye=WHITE, comb=1, tail=28, wing=54, by=-3, heat=1., sparks=2), dict(head=(38, -53), tilt=-15, look=-37, beak=1.3, eye=WHITE, comb=1, tail=32, wing=60, by=-3, heat=1.1, sparks=3)],
    gulp=[dict(head=(20, -50), tilt=-8, look=-30, eye=FIRE, comb=.6, heat=.7, tail=10, beak=.2, key=1), dict(head=(12, -53), tilt=-14, look=-52, eye=WHITE, comb=1, heat=1., tail=20, beak=.1, key=2, sparks=1, glint=True)], spit=[dict(head=(46, -36), tilt=6, look=2, beak=1.2, eye=WHITE, comb=1, heat=.9, tail=-10, by=2, legs=((-12, 0), (14, 0)), sparks=2), dict(head=(38, -42), tilt=0, look=-6, beak=.6, eye=FIRE, comb=.8, heat=.7, tail=-4, by=1, legs=((-12, 0), (14, 0)))],
    stagger=[dict(door=1, heat=.3, by=11, tilt=16, head=(36, -14), look=34, eye='7a3524', comb=0, legs=((-15, 0), (18, 0)), tail=-20, key=0, beak=.4), dict(door=1, heat=.2, by=13, tilt=18, head=(37, -11), look=38, eye='7a3524', comb=0, legs=((-15, 0), (18, 0)), tail=-24, key=0, beak=.5)],
    dead=[dict(head=(34, -50), tilt=-10, look=-30, beak=1.1, eye=HOT, comb=.4, heat=.3, by=0, key=1), dict(by=12, tilt=8, head=(30, -30), look=16, eye='7a3524', comb=0, heat=.1, legs=((-13, 0), (15, 0)), tail=-12, key=2), dict(by=20, tilt=14, head=(36, -4), look=46, eye=INK, comb=0, heat=-.2, legs=((-17, 0), (17, 0)), tail=-30, key=2)])

# All of it four times over: in his iron, and with one, two and three layers of it struck off
WORN = {m + ('' if not o else str(o)): [dict(k, off=o) for k in l] for o in range(4) for m, l in WAKER.items()}

# ---- WHAT LIES ABOUT IN HIS LOFT ---- a chick of tin that somebody wound up once, the same after the hammer, and plates of him. All stand at (24, 33)
def tin(leg=0, key=0, broken=0, spin=0):
    w.size(48, 40); p = Pic(); xx, yy = w.xx, w.yy; x, y = 24, 32
    if spin: q = turn(x, y - 6, (spin - 1) * 40); s = p.poly([q(-9, -2), q(-4, -6), q(5, -5), q(9, 0), q(6, 4), q(-3, 2), q(-8, 4)], STEEL); p.put(edge(s, 1), SHINE); p.put(edge(s, 0, -1), SOOT); p.put(np.hypot(xx - q(-3, -2)[0], yy - q(-3, -2)[1]) < 1, INK); outline(p, INK); return out(p)
    if broken:
        h = np.hypot(xx - x, (yy - y + 3) * 1.3); p.put((h < 7) & (yy < y), 'a8381a'); p.put((h < 5) & (yy < y), HOT); p.put((h < 2.6 + (broken % 2) * .8) & (yy < y), FIRE)
        for sx, a_ in ((-1, -34), (1, 38)): q = turn(x + sx * 8, y - 1, a_); s = p.poly([q(-7, 0), q(-6, -6), q(0, -9), q(6, -6), q(7, 0)], STEEL); p.put(edge(s, 1), SHINE); p.put(edge(s, 0, 1), LIT)
        p.line([(x + 13, y), (x + 15, y - 6)], LIT, 2); p.put(np.abs(np.hypot(xx - x - 15, yy - y + 8) - 3) < 1, LIT); p.poly([(x - 16, y), (x - 11, y - 3), (x - 11, y)], HOT); outline(p, INK); return out(p)
    b = leg == 1; [p.line([(x + d, y - 6), (x + d + (s if leg else 0), y - (3 if (s > 0) == b and leg else 0))], MID, 2) for d, s in ((-3, -2), (3, 2))]
    m = np.hypot(xx - x, (yy - y + 11 + b) * 1.08) < 7.6; p.put(m, STEEL); p.put(m & (np.hypot(xx - x + 2, yy - y + 13 + b) < 5), MID); p.put(edge(m, 1), SHINE); p.put(m & (np.abs(yy - y + 10 + b) < .6), INK); c = np.hypot(xx - x - 5, yy - y + 19 + b) < 5; p.put(c, STEEL); p.put(edge(c, 1), SHINE); p.put(np.hypot(xx - x - 6, yy - y + 20 + b) < 1.4, FIRE); p.poly([(x + 9, y - 20 - b), (x + 14, y - 18 - b), (x + 9, y - 16 - b)], HOT)
    k = (3.2, 1.4)[key]; p.line([(x - 6, y - 13 - b), (x - 11, y - 16 - b)], MID, 2); [p.put((np.hypot((xx - x + 12.5 - s * k) / (k / 3.2), yy - y + 17 + b) < 3.4) & (np.hypot((xx - x + 12.5 - s * k) / (k / 3.2), yy - y + 17 + b) > 1.7), LIT) for s in (-1, 1)]; outline(p, INK); return out(p)
TIN = dict(chick=[dict(leg=0, key=0), dict(leg=1, key=1), dict(leg=0, key=1), dict(leg=-1, key=0)], broken=[dict(broken=1), dict(broken=2)], plate=[dict(spin=1), dict(spin=2), dict(spin=3)])

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/Temp/small_foes', exist_ok=True); as_ = lambda draw, moves: {m: [(draw, k) for k in l] for m, l in moves.items()}; ONLY = sys.argv[1:]
    for name, moves, cw, ch, px, py in (('Stoker', as_(stoker, STOKER), SW, SH, SX, SY), ('PipeBat', as_(bat, BAT), BW, BH, BX, BY), ('Press', as_(press, PRESS), RW, RH, RX, RY), ('Smith', as_(smith, SMITH), OW, OH, OX, OY), ('Waker', as_(waker, WORN), WW, WH, WX, WY), ('WakerTin', as_(tin, TIN), 48, 40, 24, 33)):
        if ONLY and name not in ONLY: continue
        F = [(f'{m}_{i}', f(**k)) for m, l in moves.items() for i, (f, k) in enumerate(l)]; C = 6 if len(F) < 60 else 12; sheet = np.zeros((-(-len(F) // C) * ch, C * cw, 4), 'u1')
        for n, a in F: e = a[..., 3] > 0; (e[0].any() or e[-1].any() or e[:, 0].any() or e[:, -1].any()) and print('   touches the edge:', name, n)
        for i, (_, a) in enumerate(F): sheet[i // C * ch:i // C * ch + ch, i % C * cw:i % C * cw + cw] = a
        sheet[sheet[..., 3] == 0] = 0; im = Image.fromarray(sheet, 'RGBA'); im.save(f'{ROOT}/Assets/Sprites/Pixel/Foes/{name}.png'); json.dump(dict(cw=cw, ch=ch, cols=C, px=px, py=py, names=[n for n, _ in F]), open(f'{ROOT}/Tools/art/pixel/sheets/foes/{name}.json', 'w'))
        o = Image.new('RGB', im.size, (112, 48, 34)); o.paste(im, (0, 0), im); o.resize((im.width * 2, im.height * 2), 0).save(f'{ROOT}/Temp/small_foes/{name}_look.png'); print(name, len(F), im.size)
