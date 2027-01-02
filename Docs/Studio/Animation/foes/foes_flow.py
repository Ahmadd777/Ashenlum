# The first enemies, moving. The shapes are Dima's (Art/dima/scavenger.py, pegion.py) and the weaver's of Tools/art/pixel/town_foes.py, unchanged; here they only get more poses between theirs, and honest times.
#   python3 foes_flow.py                 -> <Name>/<Name>.png, .json, Clips_foes.json
#   python3 foes_flow.py look Scavenger rear peck ...   -> /tmp/t/foe.png
# All old pictures stay in the sheet as they are, same number, same place; the new ones follow.
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..')); ART = os.path.join(ROOT, 'Docs', 'Studio', 'Art', 'dima'); TOOLS = os.path.join(ROOT, 'Tools', 'art', 'pixel')
sys.dont_write_bytecode = True; sys.path[:0] = [ART, TOOLS]
import kit, scavenger as S, pegion as P
from kit import image
# --- two things the drawings could not do: a head or a body seen shorter than from the side, while it turns round
LOOK, BODY = [1.], [1.]
_at = kit.at
def at(o, a=0, s=1, sx=1):
    if s == S.HS and LOOK[0] != 1: return _at(o, a if LOOK[0] > 0 else -a, s, LOOK[0])
    return _at(o, a, s, sx)
S.at = at
class Thin(kit.Pic):
    def mask(s, pts): return super().mask(np.array([p[:2] for p in pts], float) * (BODY[0], 1))
    def dot(s, x, y, c, clip=None): super().dot(x * BODY[0], y, c, clip)
S.Pic = Thin
def mix(a, b, u):
    if isinstance(a, (tuple, list)): return tuple(mix(x, y, u) for x, y in zip(a, b))
    if isinstance(a, bool) or isinstance(a, str) or a is None or b is None: return b if u > .5 else a
    return a + (b - a) * u
EASE = {'l': lambda u: u, 'o': lambda u: 1 - (1 - u) ** 2.4, 'i': lambda u: u ** 2.2, 's': lambda u: u * u * (3 - 2 * u)}
def along(keys, t):                                         # keys: (time, pose, how we come to it)
    if t <= keys[0][0]: return dict(keys[0][1])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]: u = EASE[b[2] if len(b) > 2 else 's']((t - a[0]) / (b[0] - a[0])); return {k: mix(a[1][k], b[1][k], u) for k in a[1]}
    return dict(keys[-1][1])

# ---------- SCAVENGER
Q = S.Q; EYE, PALE = S.EYE, S.H1
STAND = dict(near=(7, 0), far=(-10, 0), bob=0, tilt=0, lean=-6, head=(27, 27), ha=-34, gape=0., sway=0., bone=0., eye=EYE, wings=0., glint=False, taut=0., back=0., look=1., body=1.)
def s(base=STAND, **k): return {**base, **k}
def scav(p, smear=()):
    p = dict(p); LOOK[0], BODY[0] = p.pop('look'), p.pop('body'); q = S.scav(**p); LOOK[0] = BODY[0] = 1.
    for c, pts in smear: S.smear(q, pts, c)
    q.a[S.OY + 2:] = ''                                     # nothing of it goes into the floor
    return q
def step(i, n=16):                                          # 24 dots a round as before, 1.5 a picture. The head stays where it is in the world while the body walks under it, then darts on
    u = i / n; d = lambda *v: tuple(x / Q for x in v)
    def foot(u):
        u %= 1
        if u < .5625: return 6.75 - 24 * u, 0                # on the ground: back with the floor
        v = (u - .5625) / .4375; return -6.75 + 13.5 * EASE['s'](v), 7.2 * math.sin(math.pi * v) ** .8
    n_, f = foot(u), foot(u + .5); k = (u * 2) % 1           # two steps in a round; k 0: a foot has just come down
    drop = 3.2 * (k / .22 if k < .22 else (1 - (k - .22) / .78) ** 1.5) - .8        # falls fast onto the foot, comes up slowly
    h = (k - .12) % 1; hx = 3.6 - 7.2 * h / .68 if h < .68 else -3.6 + 7.2 * EASE['s']((h - .68) / .32); nod = math.sin(math.pi * (h - .68) / .32) if h > .68 else 0
    return s(near=d(n_[0] + 2, n_[1]), far=d(f[0] - 4, f[1]), bob=drop / Q, tilt=-2.5 - 1.3 * drop, lean=-5 + .4 * drop, head=(28 + hx / Q * .8, 28 - nod * 1.6 / Q), ha=-32 - 4 * nod, sway=2.2 * math.sin(2 * math.pi * (k - .3)), bone=18 * math.cos(2 * math.pi * (u - .1)))
W1 = s(near=(9, 0), far=(-8, 0), bob=5, tilt=-4, lean=-4, head=(27, 25), ha=-22, gape=.05, sway=-3, bone=10, eye=EYE, wings=0., back=0.)                 # it gathers itself
W2 = s(near=(9, 0), far=(-10, 0), bob=0, tilt=24, lean=-5, head=(17, 61), ha=13, gape=.75, sway=9, bone=-30, eye=PALE, wings=.8)
W3 = s(near=(9, 0), far=(-10, 0), bob=0, tilt=26, lean=-6, head=(15, 64), ha=20, gape=1.2, sway=9, bone=-38, eye=PALE, wings=1.05, glint=True)
def shiver(p, i, a=1.): w = (1, -1)[i % 2] * a; return s(p, head=(p['head'][0] + .9 * w, p['head'][1]), ha=p['ha'] + 3 * w, wings=p['wings'] + .05 * w, sway=p['sway'] + 2 * w, bone=p['bone'] + 7 * w, gape=p['gape'] + .07 * w)
RAISE = [(0, STAND), (10, W1, 'o'), (15, s(W1, bob=6), 'l'), (27, s(W2, head=(18, 63)), 'o'), (34, W2)]
LOW = s(W2, bob=2.5, tilt=18, head=(18, 55), ha=2, gape=.35, wings=.6, eye=EYE)                                                                            # a short breath in, so that the last thing is seen
rear = [(0, lambda: scav(along(RAISE, 5))), (6, lambda: scav(W1)), (13, lambda: scav(along(RAISE, 19))), (18, lambda: scav(along(RAISE, 22.5))), (23, lambda: scav(along(RAISE, 27)))] + [(30 + 6 * i, (lambda i=i: scav(shiver(W2, i, .7 + .12 * i)))) for i in range(6)] + [(66, lambda: scav(LOW)), (71, lambda: scav(s(W3, glint=False))), (74, lambda: scav(W3)), (80, lambda: scav(shiver(W3, 1, .8)))]
B1 = s(near=(12, 0), far=(-10, 0), bob=5, tilt=-15, lean=5, head=(47, 17), ha=-14, gape=.1, sway=-4, bone=24, eye=PALE, wings=.6, taut=.95, back=34)
B2 = s(near=(11, 0), far=(-9, 0), bob=3, tilt=-8, lean=-1, head=(34, 23), ha=-25, gape=0., sway=0, bone=10, eye=EYE, wings=.3, taut=.2, back=10)
MID = s(near=(11, 3), far=(-10, 0), bob=2, tilt=4, lean=1, head=(38, 47), ha=14, gape=1.1, sway=2, bone=0, eye=PALE, wings=.9, taut=.8, back=20)
ARC = ((PALE, ((18, 73, 1), (38, 72), (54, 62), (66, 48, 1), (50, 57), (36, 67))), ('842428', ((30, 70, 1), (42, 66), (54, 57), (64, 47, 1), (50, 56), (38, 65))))
def stuck(k): return s(B1, bob=6 + k, head=(47 + .6 * k, 15.5), ha=-17, tilt=-17, sway=-4 + 6 * k, wings=.5 - .06 * k, gape=0., bone=24 - 12 * k)
PULL = [(0, stuck(1)), (10, s(B1, near=(11, 0), bob=2, tilt=6, lean=-4, head=(44, 16.5), ha=-10, gape=0., sway=6, bone=-10, eye=EYE, wings=.55, taut=1., back=20), 's'), (17, s(near=(10, 0), far=(-10, 0), tilt=10, lean=-8, head=(24, 43), ha=8, gape=.2, sway=9, bone=-24, wings=.25, eye=EYE), 'o'), (27, s(bob=3, tilt=-3, head=(28, 27), ha=-30, sway=-3, bone=10), 's'), (36, STAND)]
# Bite, in hundredths: the beak is there in the first picture; it sticks in the floor; only then the neck is pulled out. 117 is the whole opening
peck = [lambda: scav(MID, ARC), lambda: scav(stuck(0)), lambda: scav(stuck(1)), lambda: scav(along(PULL, 6)), lambda: scav(along(PULL, 10)), lambda: scav(along(PULL, 13)), lambda: scav(along(PULL, 17)), lambda: scav(s(along(PULL, 17), head=(23, 41), ha=-22, look=.8, sway=2)), lambda: scav(along(PULL, 22)), lambda: scav(along(PULL, 27))]
# First sight: the head lies on the floor and picks; it stops, comes up, and looks round
FEED = s(near=(9, 0), far=(-9, 0), bob=4, tilt=-14, lean=-3, head=(33, 11), ha=-58, sway=-2, bone=10)
feed = [lambda: scav(FEED), lambda: scav(s(FEED, head=(34, 8.5), ha=-64, bob=5, gape=.25, bone=14)), lambda: scav(s(FEED, head=(31.5, 12), ha=-50, gape=.1, sway=1, bone=5))]
UPR = s(near=(8, 0), far=(-10, 0), tilt=12, head=(21, 46), ha=-4, sway=4, bone=-14)
rise = [lambda: scav(s(FEED, head=(32, 17), ha=-34, bob=3, tilt=-8)), lambda: scav(along([(0, FEED), (10, UPR)], 6.5)), lambda: scav(s(UPR, head=(20, 48), ha=4)), lambda: scav(s(UPR, gape=.3))]
# The turn, drawn in the NEW direction. 0 is its old side from behind the new one: the body still the other way, the head already here
def mirrored(q): q.a = np.roll(q.a[:, ::-1], 2 * q.ox - q.w + 1, 1); return q
turn = [lambda: mirrored(scav(s(UPR, head=(17, 45), look=.35, ha=-8))), lambda: mirrored(scav(s(UPR, head=(13, 60), look=-1., ha=-4, bob=2, tilt=10))), lambda: scav(s(UPR, bob=3, tilt=4, head=(26, 42), look=1.5, ha=-14, body=.58, lean=-1, sway=-6)), lambda: scav(s(bob=2, tilt=-4, head=(30, 30), ha=-30, sway=-2, bone=-12))]
HIT = s(near=(13, 6), far=(-5, 0), bob=3, tilt=20, lean=-6, head=(2, 53), ha=82, gape=1., sway=12, bone=40, eye=None)
hurt = [lambda: scav(s(HIT, near=(12, 2), bob=5, tilt=14, head=(8, 50), ha=50, sway=7, bone=10, gape=.8)), lambda: scav(s(near=(10, 0), far=(-9, 0), bob=6, tilt=-6, lean=-7, head=(24, 33), ha=-52, gape=.5, sway=0, bone=-26, eye=EYE)), lambda: scav(s(bob=2, tilt=2, head=(26, 33), ha=-22, sway=-3, bone=12))]
D1 = s(HIT, near=(13, 2), bob=2, tilt=26, head=(0, 51), ha=92, sway=12, bone=56)
D2 = s(near=(12, 0), far=(-8, 0), bob=9, tilt=12, lean=-5, head=(14, 47), ha=30, gape=1., sway=6, bone=-10, eye=None); D3 = s(near=(13, 0), far=(-11, 0), bob=14, tilt=-8, lean=-3, head=(34, 27), ha=-20, gape=.6, sway=-8, bone=40, eye=None); D4 = s(near=(14, 0), far=(-13, 0), bob=16, tilt=-14, lean=0, head=(41, 9), ha=-6, gape=.3, sway=-4, bone=66, eye=None)
def flatter():                                              # what came down hard comes up a little once more
    q = S.dead(); a = q.a.copy(); n = ''; m = np.full_like(a, n); m[:-1] = a[1:]; m[S.OY + 1:] = n; q.a = np.where((np.arange(q.w)[None] > 40) & (np.arange(q.w)[None] < 84), m, a); q.a[S.OY + 1:] = n; return q
die = [lambda: scav(D1), lambda: scav(along([(0, D1), (1, D2)], .55)), lambda: scav(D2), lambda: scav(along([(0, D2), (1, D3)], .6)), lambda: scav(D3), lambda: scav(D4), flatter]
# The beak in the floor. One dot of the beak (PIN, in the head's own measure) lies on one dot of the floor (HOLE) in every picture: the head can only turn round it, whatever the body does
HOLE, PIN = (67.5, -1.), (18.5, -1.2)
def pinned(ha, **k): a = np.deg2rad(ha); co, si = np.cos(a), np.sin(a); return s(B1, **{**dict(near=(12, 0), far=(-10, 0), head=(HOLE[0] - S.HS * (co * PIN[0] - si * PIN[1]), HOLE[1] - S.HS * (si * PIN[0] + co * PIN[1])), ha=ha, gape=0., eye=EYE, back=10, taut=.6), **k})
STONE, CRUMB, DARK = S.L3, S.L1, S.INK
SPLIT = ((-3, -1), (-2, -1), (-1, -1), (0, -1), (1, -1), (2, -1), (0, -2), (-4, -1)), ((3, -1), (-5, -1), (-6, -2), (-5, -2), (1, -2), (4, -2)), ((-7, -2), (-8, -1), (-9, -1), (5, -2), (6, -1), (-1, -2))
def broken(q, stage, fly=()):                              # the floor round it: split under the sole line, two slabs pushed up; more with every tug. fly: crumbs in the air, dots from the hole
    X, Y = S.OX + round(HOLE[0] * Q), S.OY; put = lambda x, y, c, over=True: (over or q.a[Y - y, X + x] == '') and q.a.__setitem__((Y - y, X + x), c)
    [put(x, y, DARK) for part in SPLIT[:stage] for x, y in part]
    slab = {1: {-6: 1, -5: 2, -4: 2, 3: 2, 4: 1}, 2: {-8: 1, -7: 2, -6: 3, -5: 3, -4: 2, 3: 3, 4: 2, 5: 1}, 3: {-10: 1, -9: 2, -8: 2, -7: 3, -6: 4, -5: 3, -4: 2, 3: 3, 4: 4, 5: 2, 6: 1}}[stage]
    for x, h in slab.items():
        for y in range(h): put(x, y, (CRUMB if y == h - 1 else STONE), False)
        put(x, h, DARK, False)
    for x, y in fly: put(x, y, CRUMB, False); put(x + 1, y, STONE, False)
    return q
def held(stage, fly=(), **k): return lambda: broken(scav(pinned(**k)), stage, fly)
SLACK = dict(ha=-40, bob=4, tilt=-9, lean=-3, wings=.5, sway=-3, bone=18, taut=.45)
T1 = dict(ha=-46, bob=3, tilt=-2, lean=-6, wings=.65, sway=4, bone=-4, taut=.9)
T2 = dict(ha=-50, bob=1.5, tilt=4, lean=-8, wings=.8, sway=7, bone=-14, taut=1.)
T3 = dict(ha=-56, bob=.5, tilt=9, lean=-8, near=(16, 0), wings=.95, sway=10, bone=-26, taut=1., eye=PALE)
def enters(spout, lumps, **k):                            # the blow into the floor. spout: how high the earth stands in each column; lumps of it fly (x, y, wide, high), all counted from the hole; never over the bird
    def f():
        q = scav(pinned(**k)); X, Y = S.OX + round(HOLE[0] * Q), S.OY; free = q.a == ''; m = np.zeros_like(free)
        for x, h in spout.items(): m[Y - h + 1:Y + 1, X + x] = True
        for x, y, w, h in lumps: m[Y - y - h + 1:Y - y + 1, X + x:X + x + w] = True
        m &= free; top = m & ~np.roll(m, 1, 0); rim_ = (np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)) & ~m & free
        q.a[m] = STONE; q.a[top] = CRUMB; rim_[Y + 2:] = False; q.a[rim_] = DARK; return broken(q, 1)
    return f
stick = [enters({-23: 1, -22: 3, -21: 2, -20: 5, -19: 8, -18: 6, -17: 3, -16: 4, -15: 6, -14: 5, -13: 3, -12: 4, -11: 3, -10: 2, 1: 10, 2: 13, 3: 8, 4: 10, 5: 5}, ((-24, 7, 2, 2), (-1, 17, 3, 3), (3, 15, 2, 2), (-7, 15, 4, 3), (-4, 21, 2, 2), (-25, 3, 2, 1)), **{**SLACK, 'ha': -30, 'bob': 7, 'tilt': -21, 'lean': 5, 'wings': .85, 'back': 62, 'bone': 34, 'sway': -8, 'taut': -.5, 'eye': PALE}),
 enters({-16: 1, -15: 2, -14: 4, -13: 3, -12: 2, -11: 3, -10: 3, -9: 2, -8: 3, 3: 4, 4: 5, 5: 2}, ((-20, 6, 3, 3), (-15, 9, 2, 2), (-25, 9, 2, 2), (-22, 1, 2, 1), (1, 15, 4, 3), (4, 10, 2, 2), (-5, 20, 4, 3), (3, 24, 2, 2), (-12, 23, 3, 2), (-3, 27, 2, 2)), **{**SLACK, 'ha': -49, 'bob': 2, 'tilt': 2, 'lean': -8, 'wings': .55, 'back': 48, 'bone': -22, 'sway': 9, 'taut': .9, 'eye': None}), held(1, **{**SLACK, 'bob': 6, 'ha': -38, 'bone': 10, 'sway': -1}),
 held(1, **{**T1, 'bob': 4, 'tilt': -7, 'lean': -2, 'ha': -43}), held(1, ((-8, 4),), **T1),
 held(2, **{**SLACK, 'bob': 6, 'tilt': -17, 'ha': -37, 'lean': 2}), held(2, ((-9, 4), (2, 6)), **T2), held(2, ((-11, 6), (3, 8)), **{**T2, 'ha': -47, 'lean': -7, 'wings': 1., 'tilt': 1, 'bone': 4}),
 held(2, **{**SLACK, 'bob': 7, 'tilt': -18, 'lean': 2, 'near': (15, 5), 'wings': .5, 'ha': -38}), held(3, ((-10, 5), (2, 8), (-4, 3)), **{**T3, 'bob': 3, 'tilt': -2, 'lean': -3, 'ha': -48, 'wings': .7}),
 held(3, ((-12, 7), (3, 11)), **T3), held(3, ((-9, 3), (1, 7)), **{**T3, 'wings': .45, 'ha': -52, 'lean': -7, 'bone': 6}), held(3, ((-8, 7), (-13, 4), (3, 6), (-3, 12)), **{**T3, 'ha': -62, 'bob': 0, 'tilt': 12, 'lean': -9, 'wings': 1.05})]
# between the second and the third tug: out of breath. It hangs on its own beak, the body sinks and lifts, it looks at him; then a small shove that gives nothing
gasp = [held(2, **{**SLACK, 'bob': 8.5, 'tilt': -14, 'lean': 1, 'ha': -36, 'wings': .28, 'bone': 26, 'sway': -4, 'eye': EYE}), held(2, **{**SLACK, 'bob': 5, 'tilt': -7, 'lean': -2, 'ha': -42, 'wings': .46, 'bone': 12, 'sway': 1, 'eye': EYE}),
 held(2, **{**SLACK, 'bob': 8, 'tilt': -12, 'lean': 0, 'ha': -37, 'wings': .32, 'bone': 22, 'sway': -2, 'eye': PALE}), held(2, ((-8, 4),), **{**T1, 'bob': 4, 'tilt': 2, 'lean': -6, 'ha': -50, 'wings': .42, 'bone': -8, 'sway': 3, 'eye': PALE})]
# struck while it hangs there: the body is thrown back and up, the neck whips, the beak does not leave the floor
jolt = [held(2, ((-10, 8), (2, 9), (-5, 12), (-14, 5)), **{**T2, 'ha': -65, 'bob': 2, 'tilt': 15, 'lean': -10, 'near': (11, 3), 'wings': .9, 'gape': 0., 'eye': None, 'sway': 13, 'bone': 42, 'taut': .5}), held(2, ((-12, 4), (3, 4)), **{**T1, 'ha': -54, 'bob': 5, 'tilt': 5, 'lean': -7, 'wings': .6, 'eye': None, 'sway': 8, 'bone': -20, 'taut': .5}), held(2, **{**SLACK, 'bob': 4, 'tilt': -3, 'lean': -5, 'ha': -47, 'wings': .7})]
# dead where it hangs: the legs go first, the neck lies down last
hangs = [held(3, ((-10, 8), (2, 9), (-5, 12), (-14, 5)), **{**T3, 'ha': -68, 'tilt': 20, 'lean': -10, 'near': (13, 5), 'eye': None, 'bone': 56, 'taut': .4}), held(3, ((-12, 3),), **{**T1, 'ha': -55, 'bob': 7, 'tilt': 6, 'lean': -6, 'eye': None, 'wings': .5, 'bone': -10}), held(3, **{**SLACK, 'ha': -43, 'bob': 12, 'tilt': -6, 'lean': -2, 'near': (13, 0), 'far': (-12, 0), 'eye': None, 'wings': .2, 'bone': 44}), held(3, **{**SLACK, 'ha': -31, 'bob': 16, 'tilt': -13, 'lean': 0, 'near': (14, 0), 'far': (-13, 0), 'eye': None, 'wings': 0., 'bone': 62})]
pluck = [lambda: broken(scav(s(B1, near=(13, 0), bob=1, tilt=12, lean=-8, head=(39, 27), ha=-14, gape=.1, sway=9, bone=-26, wings=.8, taut=.8, back=10, eye=EYE)), 3, ((-10, 9), (-6, 5), (1, 8), (-3, 13), (3, 4), (-15, 6)))]
# it struck him: nothing holds it. Beak shut and off the floor in the very first picture, the neck folds back in one curve
loose = [lambda: scav(s(B1, near=(11, 0), bob=2, tilt=4, lean=-3, head=(35, 41), ha=2, gape=0., sway=5, bone=-6, wings=.3, taut=.5, back=10, eye=EYE)), lambda: scav(s(near=(9, 0), tilt=8, lean=-6, head=(27, 42), ha=-10, sway=6, bone=-16, wings=.2, taut=.1)), lambda: scav(s(near=(8, 0), tilt=3, bob=1, head=(26, 34), ha=-24, sway=1, bone=-4)), lambda: scav(s(bob=1.5, tilt=-2, head=(27.5, 27), ha=-33, sway=-2, bone=6))]
SCAV = dict(step=[lambda i=i: scav(step(i)) for i in range(16)], rear=[f for _, f in rear], peck=peck, feed=feed, rise=rise, turn=turn, hurt=hurt, die=die, stuck=stick, jolt=jolt, hang=hangs, pluck=pluck, free=loose, gasp=gasp)
FIRST = dict(hurt=1)                                       # names that go on counting after an old picture

# ---------- PEGION
def wingpose(a, n, f, y, nz=.84, fz=.76, nd=1, fd=1, fan=75, ffan=70, tail=0, ha=0, hd=(14, 7), na=-40, gape=0., eye=None, glint=False, claws='tuck', long=1., slide=0.): return dict(a=a, n=n, f=f, y=y, nz=nz, fz=fz, nd=nd, fd=fd, fan=fan, ffan=ffan, tail=tail, ha=ha, hd=hd, na=na, gape=gape, eye=eye, glint=glint, claws=claws, long=long, slide=slide)
def dove(p): p = dict(p); return P.fl(p.pop('a'), p.pop('n'), p.pop('f'), p.pop('y'), **p)
K0 = wingpose(2, (126, 92, 106), (80, 50, 66), -3, tail=4); K1 = wingpose(0, (150, 112, 140), (52, 20, 34), 0, fan=62, ffan=60); K2 = wingpose(-2, (200, 196, 205), (-12, -40, -52), 4, .84, .74, 1, -1, 55, 66, -8)
K3 = wingpose(0, (222, 236, 226), (-44, -62, -50), 4, .84, .76, 1, -1, 52, 52, -22); K4 = wingpose(3, (128, 196, 190), (84, 140, 138), 1, .74, .66, 1, 1, 56, 46, 2); K5 = wingpose(4, (150, 110, 168), (62, 92, 76), -2, .74, .66, 1, 1, 40, 50, 6)
def beat(n, t):                                             # the far wing of the folded key hangs the other way round: it goes there by its own short way
    keys = [(0, K0), (3, K1, 'i'), (6, K2, 'l'), (9, K3, 'o'), (20, s(K4), 's'), (32, K5, 's'), (44, K0, 's')]
    for a, b in zip(keys, keys[1:]):
        if a[1] is K3 and a[0] <= t <= b[0]:                # elbows first: the hand still hangs while the arm is already up
            u = (t - a[0]) / (b[0] - a[0]); p = along([(0, K3), (1, {**K4, 'n': (150, 232, 214), 'f': (30, -52, -40), 'fd': -1, 'y': 2})], min(1, u * 1.6)) if u < .62 else along([(0, {**K4, 'n': (150, 232, 214), 'f': (36, 100, 104), 'y': 2}), (1, K4)], (u - .62) / .38); return p
    return along(keys, t)
BEAT = [0, 3, 5, 7, 9, 13, 17, 21, 26, 31, 36, 41]; BEAT_END = 46
H0 = wingpose(36, (152, 128, 132), (116, 84, 92), -3, .9, .72, fan=84, ffan=58, na=-34, hd=(19, 7), ha=-34, claws='out', eye=P.EYE, gape=.55, tail=-20); H1 = {**H0, 'a': 42, 'n': (164, 146, 150), 'f': (126, 98, 106), 'y': -5, 'gape': 1.1, 'tail': -28, 'fan': 92, 'ffan': 66, 'nz': .91, 'fz': .78, 'hd': (21, 7), 'ha': -40, 'glint': True}
def hang(i):                                                # wings stay over his head and only tremble; the body swings under them like something on a hook
    w = (1, -1)[i % 2]; q = 1. + .3 * i; b = math.sin(i * 1.1); return {**H0, 'a': 34 + 1.5 * b, 'n': (150 + q * w, 126 + 1.6 * q * w, 132 + 2 * q * w), 'f': (114 + q * w, 84 + 1.6 * q * w, 92 + 2 * q * w), 'y': -3 - .5 * w, 'gape': .5 + .15 * b, 'tail': -20 + 6 * b}
GATHER = {**H0, 'a': 26, 'n': (128, 166, 176), 'f': (96, 112, 128), 'y': 0, 'gape': .15, 'fan': 58, 'ffan': 48, 'nz': .8, 'tail': -6}
hover = [lambda: dove(along([(0, K1), (1, H0)], .5)), *[lambda i=i: dove(hang(i)) for i in range(9)], lambda: dove(GATHER), lambda: dove({**H1, 'glint': False}), lambda: dove(H1)]
def air(p, L):
    for (x, y, l), c in L: t = _at((x, y), 140); m = kit.Pic(P.W, P.H, P.OX, P.OY, Q).blob([t(v) for v in ((0, -1.7), (l, 0, 1), (0, 1.7))], c) & ~p.full(); p.a[m] = c
    return p
def nail(u, f=0):                                           # from wings thrown back to wings shut. The old first picture had both wings folded over the body: here they stream behind it, long
    z = lambda a, b: mix(a, b, u); w = (0, 3, -2)[f]
    q = P.dove(z(-24, -42), near=z((118 + 0, 144, 150), (140 + w, 139 + w, 138 + w)), far=z((100, 126, 138), (136, 134, 134)), nk=dict(z=z(.86, .56), miss=(1,) if u < .6 else (), fan=z(30, 7)), fk=dict(z=z(.78, .5), miss=(3,) if u < .6 else (), fan=z(24, 5)), ha=z(4, 10), tail=0, claws='none', eye=P.EYE, long=z(1.05, 1.15), na=1, slide=z(3, 7), y=z(-2, 0))
    l = (0, 2, -3)[f]; return air(q, (((-25, 28 + l, 28), P.B), ((-16, 27 - l, 17), P.C), ((-26, 19, 19 + l), P.A)) if u > .6 else (((-30, 30, 15), P.B), ((-20, 36, 11), P.A)))
stoop = [lambda: nail(0.), lambda: nail(.55), lambda: nail(1, 0), lambda: nail(1, 1), lambda: nail(1, 2)]
U1 = wingpose(-10, (120, 110, 118), (84, 66, 78), 0, .87, .76, fan=88, ffan=74, tail=10, eye=P.EYE, na=-20); U2 = {**K2, 'a': 18, 'y': 3, 'nz': .89, 'fz': .84, 'tail': -26, 'fan': 70}; U3 = {**K4, 'a': 14, 'tail': -8}
pull = [lambda: dove({**U1, 'a': -18, 'n': (128, 130, 136), 'f': (98, 92, 102), 'fan': 58, 'ffan': 50}), lambda: dove(U1), lambda: dove({**U1, 'a': 16, 'n': (156, 130, 150), 'f': (56, 26, 40), 'tail': -24}), lambda: dove(U2), lambda: dove(U3)]
X1 = wingpose(64, (196, 168, 150), (20, 40, 62), 0, .84, .76, fan=70, ffan=66, tail=-30, ha=50, hd=(12, 9), na=-52, gape=1.); X2 = wingpose(104, (150, 196, 214), (62, 20, 4), -1, .78, .7, fan=54, ffan=50, tail=26, ha=-30, na=-46, gape=.6)
struck = [lambda: dove(X1), lambda: dove(X2)]
tumble = [lambda a=a, w=w: dove({**X2, 'a': a, 'n': (150 + w, 186 + w, 200 + 2 * w), 'f': (56 - w, 24 - w, 8 - w), 'gape': .3, 'tail': w}) for a, w in ((150, 0), (222, 14), (294, -6), (366, 12))]
def lying():                                                # on its back on the floor, one wing under it, the nail straight up. Lowest dot: 9 under the middle
    q = dove(wingpose(178, (188, 176, 172), (-2, 6, 12), 2, .8, .7, fan=24, ffan=20, tail=10, ha=26, na=-96, hd=(13, 3), claws='tuck')); return q
def resting(k): q = lying(); return q if not k else q
PEG = dict(beat=[lambda t=t: dove(beat(0, t)) for t in BEAT], hover=hover, stoop=stoop, pull=pull, struck=struck, tumble=tumble, lie=[lying])

# ---------- WEAVER: her function out of town_foes.py, without the lines of that file that write into the game
def load():
    import types; made = os.makedirs; os.makedirs = lambda *a, **k: None
    try: import worlds as w
    finally: os.makedirs = made
    src = open(os.path.join(TOOLS, 'town_foes.py'), encoding='utf8').read(); a, b = src.index('CW, CH, PX, PY'), src.index('\nF = [('); g = dict(SP=1., np=np, w=w, Pic=w.Pic, edge=w.edge, curve=w.curve); body = src[src.index("\nD, M, L, B, S, K ="):b]
    for a_ in ('s * 20', 's * 31', 's * 22', 's * a'): assert a_ in body; body = body.replace(a_, a_ + ' * SP')      # her wings can now be half open
    exec('CW, CH, PX, PY = 72, 72, 36, 10\n' + body, g); return g
WG = load(); E1, E2, E3 = 'ff5a30', 'ffb347', 'fff6dc'
def weaver(thread=0, spread=1., **k):
    WG['SP'] = spread
    a = WG['weaver'](**k)
    if thread:                                              # what she has in her beak: a pale thread, from the needle up to her feet
        y0 = int(round(10 + 27 * k.get('long', 1) + 6 + k.get('neck', 0) + 16)); hx = 36 + k.get('side', 0) * (y0 - 16 - 10) / 40
        for y in range(14, min(70, y0)): u = (y - 10) / (y0 - 10); x = int(round(36 + 3 + (hx - 36) * u + thread * math.sin(math.pi * u))); a[y, x] = (240, 228, 200, 255) if a[y, x, 3] == 0 else a[y, x]
    return a
sway = [lambda i=i: weaver(side=3.2 * math.sin(2 * math.pi * i / 8), long=1 + .025 * math.sin(2 * math.pi * i / 8 * 2 - .6), neck=.5 + .7 * math.sin(2 * math.pi * i / 8 - .9)) for i in range(8)]
mend = [lambda: weaver(long=.97, neck=0, side=2.5, thread=13), lambda: weaver(long=1.04, neck=4, side=.5, thread=7), lambda: weaver(long=1.08, neck=7, side=-1.5, thread=3)]
def tells(i):
    w = (1, -1)[i % 2]; u = i / 11; return weaver(long=1 - .2 * u ** .6, wide=1 + .26 * u ** .6, open_=2. * u, side=w * (1.2 + 1.6 * u), eye=E1 if i < 5 else E2, wings=.05 + .5 * u + .07 * w, spread=.42 + .4 * u ** .8 + .03 * w)
tell = [lambda i=i: tells(i) for i in range(12)] + [lambda: weaver(long=.72, wide=1.36, open_=1., eye=E2, wings=.1, neck=-1, spread=.5), lambda: weaver(long=.78, wide=1.3, open_=2.5, eye=E3, glint=True, wings=1.05, spread=1.08), lambda: weaver(long=.76, wide=1.34, open_=2.5, eye=E3, glint=True, wings=.9, spread=1.05, side=1.5)]
fall = [lambda: weaver(long=1., wide=.9, neck=3, eye=E3, wings=.9, spread=.6), lambda: weaver(long=1.14, wide=.7, neck=5, eye=E3), lambda: weaver(long=1.22, wide=.6, neck=5, eye=E2), lambda: weaver(long=1.2, wide=.63, neck=6, eye=E3)]
stick = [lambda: weaver(long=.84, wide=1.25, neck=-2, wings=1.1, eye=E3), lambda: weaver(long=1.08, wide=.92, neck=3, wings=.6, side=3)] + [lambda i=i: weaver(wings=.85 * (1. - .045 * i) * math.cos(i * 1.9) + .15, spread=1 - .055 * i, side=5 * (1 - i / 14) * math.sin(i * 1.15 + .6), neck=2 * abs(math.sin(i * 1.15)) * (1 - i / 14)) for i in range(10)]
wh = [lambda: weaver(long=.84, wide=1.2, side=-5, neck=-1, wings=1., eye=E3), lambda: weaver(long=1.1, wide=.88, side=5, neck=3, wings=.3, eye=E2, spread=.7), lambda: weaver(long=.97, wide=1.04, side=-2.5, neck=1)]
def up(i): k = math.sin(2 * math.pi * i / 6); return weaver(long=.97 - .08 * k, wide=1.01 + .08 * k, neck=.8 - k, side=1.2 * (1 if i < 3 else -1))
WEA = dict(sway=sway, mend=mend, shiver=tell, fall=fall, flail=stick, hurt=wh, haul=[lambda i=i: up(i) for i in range(6)])

# ---------- what comes when. Hundredths of a second, as in Clips.json (PixelFoes.cs writes at * .01)
def even(n, d, a=0): return [a + int(round(i * d)) for i in range(n)]
N = lambda m, *i: [f'{m}_{k}' for k in i]
CLIPS = [
    dict(sheet='Scavenger', clip='Scavenger/Walk', loop=True, end=100, frames=N('step', *range(16)), at=even(16, 6.25)),
    dict(sheet='Scavenger', clip='Scavenger/Chase', loop=True, end=58, frames=N('step', *range(16)), at=even(16, 3.625)),
    dict(sheet='Scavenger', clip='Scavenger/Prepare', loop=False, end=86, frames=N('rear', *range(15)), at=[t for t, _ in rear]),
    dict(sheet='Scavenger', clip='Scavenger/Bite', loop=False, end=29, frames=['peck_0', 'bite_0', 'bite_1', 'peck_1', 'peck_2'], at=[0, 3, 8, 14, 21]),
    dict(sheet='Scavenger', clip='Scavenger/Feed', loop=True, end=150, frames=['feed_0', 'feed_1', 'feed_0', 'feed_1', 'feed_2', 'feed_0'], at=[0, 40, 48, 58, 66, 90], new=True),
    dict(sheet='Scavenger', clip='Scavenger/Notice', loop=False, end=52, frames=['rise_0', 'rise_1', 'rise_2', 'rise_3', 'idle_0'], at=[0, 7, 12, 20, 46], new=True),
    dict(sheet='Scavenger', clip='Scavenger/Turn', loop=False, end=30, frames=['turn_0', 'turn_1', 'turn_2', 'turn_3', 'idle_0'], at=[0, 6, 14, 20, 27], new=True),
    dict(sheet='Scavenger', clip='Scavenger/Hurt', loop=False, end=26, frames=['hurt_0', 'hurt_1', 'hurt_2', 'hurt_3', 'idle_0'], at=[0, 6, 11, 17, 23], new=True),
    dict(sheet='Scavenger', clip='Scavenger/Dead', loop=False, end=80, frames=['die_0', 'die_1', 'die_2', 'die_3', 'die_4', 'die_5', 'dead_0', 'die_6', 'dead_0'], at=[0, 10, 15, 21, 26, 30, 34, 38, 43], new=True),
    dict(sheet='Scavenger', clip='Scavenger/Stuck', loop=False, end=151, frames=[f'stuck_{i}' if i >= 0 else 'jolt_2' for i in (0, 1, 2, 2, 3, 4, 5, -1, 5, 3, 6, 7, 6, 5, -1)] + N('gasp', 0, 1, 2, 3, 0) + N('stuck', 8, 9, 10, 11, 10, 11, 12), at=[0, 5, 12, 19, 24, 27, 34, 38, 43, 47, 50, 55, 59, 64, 69, 75, 83, 91, 98, 103, 109, 115, 120, 125, 129, 134, 139], new=True),
    dict(sheet='Scavenger', clip='Scavenger/LiftOff', loop=False, end=31, frames=['pluck_0', 'peck_6', 'peck_7', 'peck_6', 'peck_8', 'peck_9'], at=[0, 4, 9, 14, 19, 25], new=True),
    dict(sheet='Scavenger', clip='Scavenger/Free', loop=False, end=25, frames=N('free', 0, 1, 2, 3) + ['idle_0'], at=[0, 5, 11, 16, 21], new=True),
    dict(sheet='Scavenger', clip='Scavenger/StuckHurt', loop=False, end=21, frames=N('jolt', 0, 1, 2), at=[0, 6, 13], new=True),
    dict(sheet='Scavenger', clip='Scavenger/StuckDead', loop=False, end=80, frames=N('hang', 0, 1, 2, 3) + ['die_5', 'dead_0', 'die_6', 'dead_0'], at=[0, 9, 16, 23, 29, 33, 37, 42], new=True),
    dict(sheet='Pegion', clip='Pegion/Fly', loop=True, end=BEAT_END, frames=N('beat', *range(12)), at=BEAT),
    dict(sheet='Pegion', clip='Pegion/Prepare', loop=False, end=81, frames=N('hover', *range(13)), at=[0, 6, 13, 20, 27, 34, 41, 47, 53, 59, 64, 69, 72]),
    dict(sheet='Pegion', clip='Pegion/Attack', loop=False, end=60, frames=['stoop_0', 'stoop_1', 'stoop_2', 'stoop_3', 'stoop_4', 'stoop_2', 'stoop_3', 'stoop_4', 'stoop_2', 'stoop_3', 'stoop_4'], at=[0, 4, 8, 13, 18, 23, 28, 33, 38, 43, 48]),
    dict(sheet='Pegion', clip='Pegion/PullUp', loop=False, end=34, frames=N('pull', *range(5)), at=[0, 4, 9, 14, 24], new=True),
    dict(sheet='Pegion', clip='Pegion/Struck', loop=False, end=14, frames=N('struck', 0, 1), at=[0, 6], new=True),
    dict(sheet='Pegion', clip='Pegion/Tumble', loop=True, end=24, frames=N('tumble', *range(4)), at=[0, 6, 12, 18], new=True),
    dict(sheet='Pegion', clip='Pegion/Dead', loop=False, end=40, frames=['lie_0'], at=[0], new=True)]
# The weaver plays through SpriteClips: every slot of a run is equally long, so a picture that should stay longer stands in it twice
WEAVER = dict(hang=dict(loop=True, frameTime=.16, frames=N('sway', *range(8))), mend=dict(loop=True, frameTime=.11, frames=N('mend', 0, 0, 0, 1, 2, 2, 1, 0) + N('sway', 0, 1, 2, 3, 4)), tell=dict(loop=False, frameTime=.05, frames=N('shiver', 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 13)), dive=dict(loop=False, frameTime=.03, frames=N('fall', 0, 1, 2, 3)),
    stuck=dict(loop=False, frameTime=.0893, frames=N('flail', 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11) + N('sway', 7, 0)), climb=dict(loop=True, frameTime=.07, frames=N('haul', *range(6))), hurt=dict(loop=False, frameTime=.06, frames=N('hurt', 0, 1, 2)))

# ---------- putting out
def cellbox(name):
    j = json.load(open(os.path.join(TOOLS, 'sheets', 'foes', 'Weaver.json') if name == 'Weaver' else os.path.join(ART, name + '.json'))); return j
def old(name):
    j = cellbox(name); im = Image.open(os.path.join(ROOT, 'Assets', 'Sprites', 'Pixel', 'Foes', 'Weaver.png') if name == 'Weaver' else os.path.join(ART, name + '.png')).convert('RGBA'); w, h, c = j['cw'], j['ch'], j['cols']; return j, [im.crop((i % c * w, i // c * h, i % c * w + w, i // c * h + h)) for i in range(len(j['names']))]
SETS = dict(Scavenger=(SCAV, S.OX, S.OY - 12), Pegion=(PEG, P.OX, P.OY), Weaver=(WEA, 36, 10))
def draw(a):
    name, m, i = a; M, ox, oy = SETS[name]; j = cellbox(name); q = M[m][i](); im = Image.fromarray(q) if isinstance(q, np.ndarray) else image(q); b = im.getbbox(); x, y = ox - j['px'], oy - j['py']; cut = im.crop((x, y, x + j['cw'], y + j['ch'])); out = (b[0] < x, b[1] < y, b[2] > x + j['cw'], b[3] > y + j['ch'])
    return f'{m}_{i + FIRST.get(m, 0) * (name == "Scavenger")}', cut, [(b[0] - x, b[1] - y, b[2] - x, b[3] - y)] if any(out) else None
def frames(name, moves=None):
    import multiprocessing as mp; J = [(name, m, i) for m, v in SETS[name][0].items() if not moves or m in moves for i in range(len(v))]
    with mp.get_context('fork').Pool(4) as p: R = p.map(draw, J, 2)
    for n, _, o in R:
        if o: print('  OUT OF THE CELL', name, n, o)
    return R
def soot(im):  # Dima's table: the Weaver without purple. Every dot of an old colour becomes the new one, alpha stays
    t = {bytes.fromhex(a): bytes.fromhex(b) for a, b in json.load(open(os.path.join(HERE, 'src', 'weaver_colours.json')))['colours'].items()}
    o = im.copy(); o.putdata([(*t[bytes(q[:3])], q[3]) if bytes(q[:3]) in t else q for q in im.getdata()]); return o
def put_out(name):
    j, O = old(name); R = frames(name); names = j['names'] + [n for n, _, _ in R]; G = O + [g for _, g, _ in R]; assert len(set(names)) == len(names); C, w, h = j['cols'], j['cw'], j['ch']; im = Image.new('RGBA', (C * w, h * -(-len(G) // C)))
    for i, g in enumerate(G): im.paste(g, (i % C * w, i // C * h))
    if name == 'Weaver': im = soot(im)
    d = os.path.join(HERE, name); os.makedirs(d, exist_ok=True); im.save(os.path.join(d, name + '.png'), optimize=True); json.dump({**j, 'names': names}, open(os.path.join(d, name + '.json'), 'w')); print(name, im.size, len(j['names']), 'old +', len(R), 'new,', len(im.getcolors(9999)) - 1, 'colours'); return dict(zip(names, G))
def look(name, moves, k=4):
    R = frames(name, moves); j = cellbox(name); C = 1900 // (j['cw'] * k); rows = -(-len(R) // C); o = Image.new('RGB', (C * j['cw'] * k, rows * j['ch'] * k), (122, 116, 128)); d = ImageDraw.Draw(o)
    for i, (n, g, _) in enumerate(R): g = g.resize((g.width * k, g.height * k), 0); X, Y = i % C * g.width, i // C * g.height; o.paste(g, (X, Y), g); d.text((X + 3, Y + 2), n, fill=(255, 255, 255))
    o.save('/tmp/t/foe.png'); print(o.size)
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'look': look(sys.argv[2], sys.argv[3:])
    else:
        have = {n: put_out(n) for n in SETS}
        for c in CLIPS: assert all(f in have[c['sheet']] for f in c['frames']) and len(c['frames']) == len(c['at']) and c['at'] == sorted(set(c['at'])) and c['at'][-1] < c['end'], c['clip']
        for c in WEAVER.values(): assert all(f in have['Weaver'] for f in c['frames'])
        json.dump(dict(items=[{k: v for k, v in c.items() if k != 'new'} for c in CLIPS]), open(os.path.join(HERE, 'Clips_foes.json'), 'w')); json.dump(dict(about='SpriteClips of the Weaver: slots of equal length', clips=WEAVER), open(os.path.join(HERE, 'Clips_weaver.json'), 'w'), indent=1)
