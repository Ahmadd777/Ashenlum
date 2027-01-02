# The Weigher's whole fight, drawn in motion.   python3 weigher_flow.py   -> Weigher/Weigher.png, .json and Clips_weigher.json     python3 weigher_flow.py look CLIP ...  -> /tmp/t/w_CLIP.png
# A clip is a list of segments (ms, pictures, pose, ease): from the pose before it to this one. Irons, apron, tail and crest are not in the poses: they are weights on springs and follow what the body did.
from weigher_rig import *; import json, multiprocessing as mp; from PIL import Image, ImageDraw
P = lambda b, **k: {**b, **k}
EASE = dict(lin=lambda u: u, out=lambda u: 1 - (1 - u) ** 2.4, in_=lambda u: u ** 2.2, io=lambda u: u * u * (3 - 2 * u), over=lambda u: 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2, snap=lambda u: 1 - (1 - u) ** 4)
STEPS = ('eye', 'irons', 'fa', 'fs')
def mix(a, b, u, late=.5):
    o = {}
    for k in b:
        if k in ('eye', 'irons'): o[k] = b[k] if u >= late else a[k]
        elif k in ('fa', 'fs'):
            z = 'wa' if k == 'fa' else 'ws'; x, y = a[k] if a[k] is not None else a[z], b[k] if b[k] is not None else b[z]; o[k] = None if a[k] is None and b[k] is None else x + (y - x) * u
        elif k == 'hide': o[k] = b[k]
        else: o[k] = a[k] + (b[k] - a[k]) * u
    return o
def bite(q, tx, ty, **k):                               # the head goes where its bill has to end: the bill stays in the same hole while she pulls
    q = P(q, **k); nx, nyy = PX - 1. + q['bx'] + 13 + q['lean'], PY - 32. - q['up'] - 32 + abs(q['lean']) * .35 + q['drop']; c, s = np.cos(q['tip']), np.sin(q['tip']); return P(q, hx=PX + tx - 33 * c + 4 * s - 7 - nx - 8, hy=PY + ty - 33 * s - 4 * c - 2 - nyy + 5)
# ---------- what the poses are
LOW = P(REST, up=-13, lean=6, drop=10)
SQ = P(REST, up=-12, lean=5, wo=1., wa=1.05, ws=1., eye='warn', n=-12, f=12)
AIR = P(REST, up=5, tuck=9, n=-13, f=-1, back=1, wo=1., toe=1., tip=.0, hy=-3, eye='warn')
DIVE = P(REST, up=-2, lean=9, hx=2, hy=10, tip=1.45, tuck=10, n=-5, f=7, wo=1., wa=1.25, ws=1., wr=.9, ilift=11, tail=-16, eye='warn', toe=1.)
IN = (50, 7); PIT = bite(REST, *IN, up=-13, lean=12, tip=1.5, n=-15, f=13, eye='warn', wo=1., wa=-.45, ws=-.6)
TUG = lambda k, wa=.5: bite(REST, *IN, up=-13 + 6 * k, lean=12 - 9 * k, bx=-6 * k, tip=1.5 - .28 * k, n=-15, f=13, eye='shut', wo=1., wa=wa, ws=.6, drop=-3 * k)
POP = P(REST, up=-3, lean=-9, bx=-5, hx=-7, hy=-7, tip=-.35, gape=.35, wo=1., wa=.75, ws=1., eye='warn', n=-13, f=11)
COIL = P(REST, up=-14, lean=-2, drop=14, hx=-13, hy=13, tip=.52, gape=.1, n=-22, f=10, bx=-7, eye='warn', back=9, tail=-15, puff=.35)
RUSH = P(REST, up=-11, lean=19, drop=15, hx=9, hy=17, tip=.1, gape=.42, bx=3, eye='warn', back=7, tail=-15, wo=.3, wa=-.3, wr=.8, ilift=7)
SKID = P(REST, up=-13, lean=8, drop=14, hx=10, hy=11, ilift=4, tip=.0, gape=.2, bx=-9, n=10, f=23, eye='warn', back=8, tail=-3, wo=.6, wa=.1, wr=.8)
SPENT = P(REST, up=-18, lean=13, drop=13, hx=6, hy=8, tip=.98, gape=.16, bx=-2, n=-19, f=15, eye='shut', back=9, tail=6, wo=1., wa=-.52, ws=.5, wr=1.12, fa=-2.0, fs=.35)
TALL = P(REST, up=6, lean=-7, drop=-5, hx=-8, hy=-9, tip=.12, n=-9, f=7, bx=-3, eye='warn', back=3, wo=.45, wa=-.5, wr=.75, ws=.6)
STAB = P(REST, up=-10, lean=19, drop=5, hx=10, hy=14, tip=.62, gape=.1, bx=8, n=-25, f=25, eye='warn', back=6, tail=-10, wo=.5, wa=.15, wr=.8)
HOPT = P(REST, up=-13, lean=11, drop=2, hx=6, hy=0, tip=.3, bx=-4, n=-16, f=8, eye='warn', back=9, wo=1., wa=.3, ws=1., wr=.95)
ROAR = P(REST, up=4, lean=-8, hx=-5, hy=-8, tip=-.72, gape=.62, wo=1., wa=.55, ws=1., n=-12, f=12, puff=1., eye='warn')
def gone(q, **k): return P(q, wo=0., wa=-.6, ws=1., wr=1., fa=None, fs=None, **k)
TURN = [(28, 1, dict(yaw=-.8, hk=-.35, up=-2, hx=3, eye='warn', n=-6, f=6, ny=4), 'lin'), (28, 1, dict(yaw=-.34, hk=.3, up=-4, hx=2, eye='warn', n=-4, f=8), 'lin'), (28, 1, dict(yaw=.42, hk=.85, up=-4, lean=3, n=-4, f=8, fy=5, eye='warn'), 'lin'), (28, 1, dict(yaw=.85, hk=1., up=-2, lean=5, hx=3, n=-8, f=11, fy=2), 'lin'), (28, 1, dict(up=-2, lean=2, n=-8, f=9), 'lin')]
def turn(base=REST, **k): return [(ms, n, P(base, **{**q, **k}), e) for ms, n, q, e in TURN]
def lowturn(end, t, first): q = P(SKID, n=-10, f=14, bx=0, up=-13, lean=4, hx=-2, hy=13, wo=.5, wa=-.2); return [(t, 1, P(q, yaw=-.8, hk=-.3, hx=3), 'lin'), (t, 1, P(q, yaw=-.35, hk=.3, hx=3), 'lin'), (t, 1, P(q, yaw=.5, hk=.9, tip=.4), 'lin')] + [(s[0], *s[1:]) for s in end]
def stride(ms, n, d, **k):                              # one step: the near foot stands, the far one is carried past it; d: dots she goes. The standing foot moves back under her as fast as she goes forward
    o = []
    for i in range(n): u = (i + 1) / n; s = EASE['io'](u); s0 = EASE['io'](u); near = -8 + d * (.5 - s0) + 4 * (1 - 2 * u) * 0; o.append((ms / n, 1, P(REST, n=d * .5 - d * s0 - 2, f=-d * .5 + d * s0 * 1. + 2 + (d * .15) * np.sin(np.pi * u), fy=9 * np.sin(np.pi * u) ** .8, toe=1., up=-1.5 + 2.6 * np.sin(np.pi * u), lean=4, hx=3.5 * np.cos(2 * np.pi * u), hy=-1.2 * np.sin(np.pi * u), tip=.38, **k), 'lin', d * (s0 - EASE['io'](i / n))))
    return o
def stride2(*a, **k): return [(ms, n, P(q, n=q['f'], f=q['n'], ny=q['fy'], fy=0.), e, d) for ms, n, q, e, d in stride(*a, **k)]
CL = {}
def clip(name, start, segs, loop=False, ev=(), side=0): CL[name] = dict(start=start, segs=[s if len(s) == 5 else (*s, 0.) for s in segs], loop=loop, ev=list(ev), side=side)
br = lambda u, **k: P(REST, up=-1.6 * u, ch=2.2 * u, hy=1.2 * u, **k)
clip('idle', REST, [(560, 5, br(1.), 'io'), (150, 1, br(1.), 'lin'), (620, 6, br(0.), 'io'), (90, 1, br(0., eye='shut'), 'lin'), (200, 1, REST, 'lin'), (560, 5, br(1., hx=2, tip=.5), 'io'), (620, 6, br(0.), 'io')], True)
clip('turn', P(REST, yaw=-1., hk=-1.), turn())
clip('step', REST, stride(280, 7, 20) ); clip('step_b', REST, stride2(280, 7, 20))
# the most important sign of the fight: WHICH pan. near: neck bent over, bill straight down at the pan she stands on. far: neck and bill one long pole over the gap. Fan up = a Fall, in both.
NEAR = P(SQ, up=-10, lean=10, hx=10, hy=13, tip=1.5); FAR = P(SQ, up=-9, lean=11, drop=2, hx=24, hy=-3, tip=-.03, bx=2, n=-15, f=14)
for a, q, sh in (('near', NEAR, 5), ('far', FAR, 2)):
    go = P(q, up=-15, wa=1.3, eye='glint', wr=1.05, puff=.5, hy=q['hy'] + sh)
    hold = [(50, 2, P(q, up=q['up'] - 3, wa=1.16), 'io'), (50, 2, P(q, up=q['up'] - 1, wa=.98), 'io'), (50, 2, P(q, up=q['up'] - 4, wa=1.14), 'io'), (50, 2, P(q, up=q['up'] - 2, wa=1., puff=.2), 'io'), (80, 3, P(q, up=q['up'] - 5, wa=1.2, puff=.35), 'io'), (80, 3, go, 'in_')]
    half = P(q, up=-6, lean=q['lean'] * .5, hx=q['hx'] * .45, hy=q['hy'] * .45, tip=q['tip'] * .55 + .1, wo=.75, wa=.35)
    tn = lambda t: [(t, 1, P(REST, yaw=-.8, hk=-.3, up=-3, hx=4, eye='warn', n=-6, f=6, wo=.5, wa=.1), 'lin'), (t, 1, P(REST, yaw=-.3, hk=.35, up=-5, hx=5, eye='warn', n=-4, f=8, wo=.7, wa=.3), 'lin'), (t, 1, P(half, yaw=.6, hk=.9), 'lin')]
    clip('squat_' + a, REST, [(34, 1, half, 'lin'), (64, 2, P(q, wa=.9), 'out'), (42, 1, P(q, wa=1.02), 'io')] + hold)
    clip('squat_' + a + '_turn', P(REST, yaw=-1., hk=-1.), tn(25) + [(45, 1, P(q, wa=.9), 'lin'), (20, 1, P(q, wa=1.02), 'lin')] + hold)
    quick = [(66, 2, P(q, up=q['up'] - 3, wa=1.14), 'io'), (66, 2, go, 'in_')]
    clip('squat_short_' + a, REST, [(34, 1, half, 'lin'), (54, 2, P(q, wa=1.), 'out'), (30, 1, P(q, wa=1.05), 'io')] + quick)
    clip('squat_short_' + a + '_turn', P(REST, yaw=-1., hk=-1.), tn(22) + [(32, 1, P(q, wa=1.), 'lin'), (20, 1, P(q, wa=1.05), 'lin')] + quick)
clip('leave', P(SQ, up=-15, wa=1.3, tip=.15), [(28, 1, P(AIR, up=2, tuck=0, n=-12, f=10, wa=.5, tip=-.3, lean=3), 'lin'), (32, 1, P(AIR, up=12, tuck=3, n=-10, f=6, wa=-.35, ws=-.6, tip=-.5, hy=-7, tail=4), 'lin'), (70, 2, P(AIR, up=8, wa=-1.05, ws=-1., tip=-.4, hy=-6), 'out'), (90, 3, P(AIR, wa=1.0, ws=1.), 'io'), (70, 2, P(AIR, up=8, wa=-1.05, ws=-1., tip=-.3), 'out'), (130, 3, P(AIR, wa=1.0, ws=1.), 'io')])
clip('fall', P(DIVE, wa=.6), [(40, 1, P(DIVE, wa=1., wr=1.), 'lin'), (40, 1, DIVE, 'lin'), (90, 2, P(DIVE, up=3, wa=1.42, wr=.84, ilift=13, hy=12), 'lin')])
HITG = P(PIT, up=-17, lean=14, wa=.95, ws=1., ilift=3, n=-18, f=17)
def hole(q): return bite(q, *IN)
clip('land', P(DIVE, up=3, wa=1.42), [(26, 1, hole(P(HITG, up=-18)), 'lin'), (30, 1, hole(P(HITG, wa=-.1, ws=-.5)), 'lin'), (44, 1, hole(P(PIT, up=-16, wa=-.8, ws=-1.)), 'lin'), (50, 1, hole(P(PIT, up=-10, wa=-.2)), 'lin')])
T3 = lambda k, ms, a: [(ms * .4, 2, TUG(k, a), 'out'), (ms * .22, 1, TUG(k * .9, a + .25), 'lin'), (ms * .38, 2, P(PIT, up=-14, wa=-.45 + .2 * a), 'in_')]
clip('stuck', PIT, T3(.45, 165, .1) + T3(.75, 180, .35) + T3(1.05, 205, .48))
clip('stuck_long', PIT, T3(.6, 210, .2) + T3(.85, 230, .4) + T3(1.1, 250, .6) + [(90, 1, P(PIT, up=-16, eye='shut', wa=-.95, ws=.2), 'lin'), (200, 2, P(PIT, up=-14, ch=5, eye='shut', wa=-.95, ws=.2), 'io'), (245, 3, P(PIT, up=-16, ch=0, eye='shut', wa=-1., ws=.2), 'io')], True)
clip('free', PIT, [(45, 1, TUG(1.25, .7), 'lin'), (35, 1, P(POP, hx=-2, hy=0, tip=.5), 'lin'), (40, 1, POP, 'lin'), (80, 2, gone(REST, up=-3, lean=2, hy=2), 'io')])
clip('free_short', PIT, [(40, 1, TUG(1.25, .7), 'lin'), (35, 1, P(POP, hx=-4, hy=4, tip=.3, up=-6), 'lin'), (45, 1, P(COIL, up=-10, drop=5, hy=5, wo=.6, wa=.1, puff=0), 'lin')])
# she saw it: bill to her own belt, one iron flies out (count1), or two, the second later and higher (count2); then she looks at him
TAP = P(REST, up=-4, lean=3, drop=2, hx=-3, hy=15, tip=1.62, n=-10, f=10, eye='warn'); EYE = P(REST, up=3, lean=-4, hx=-3, hy=-7, tip=.02, n=-10, f=9, eye='glint')
OUT = [(40, 1, TUG(1.25, .5), 'lin'), (30, 1, P(REST, up=-6, lean=6, hx=3, hy=6, tip=.9, wo=.5, wa=.1, eye='warn'), 'lin')]
clip('count1', PIT, OUT + [(40, 1, TAP, 'lin'), (26, 1, P(TAP, hx=-4, tip=1.72, s1=.5), 'lin'), (34, 1, P(EYE, up=0, hy=0, tip=.5, s1=1.25), 'lin'), (40, 1, P(EYE, s1=1.72), 'lin'), (45, 1, P(EYE, s1=1.55), 'lin'), (45, 1, P(REST, up=1, hx=-1, hy=-3, tip=.25, s1=1.1, eye='warn'), 'lin')], ev=[(110, 'tap: an iron rings')])
clip('count2', PIT, [(34, 1, TUG(1.25, .5), 'lin'), (26, 1, OUT[1][2], 'lin'), (26, 1, P(TAP, s1=.3), 'lin'), (28, 1, P(TAP, up=0, hx=3, hy=8, tip=1.3, s1=1.1), 'lin'), (30, 1, P(TAP, up=-2, hx=-1, hy=12, tip=1.5, s1=1.35, s2=.5), 'lin'), (28, 1, P(EYE, up=0, hy=0, tip=.5, s1=1.2, s2=1.5), 'lin'), (40, 1, P(EYE, s1=1.05, s2=2.15), 'lin'), (45, 1, P(EYE, s1=.95, s2=2.1), 'lin'), (43, 1, P(REST, up=1, hx=-1, hy=-3, tip=.25, s1=.8, s2=1.7, eye='warn'), 'lin')], ev=[(60, 'tap: the first iron rings'), (114, 'tap: the second iron rings, higher')])
# he was not where she knew he would be: nothing on her moves but her eye. Irons hang dead
SUNK = bite(PIT, *IN, up=-16, bx=-1, wa=-.95, ws=.1, eye='open', drop=3)
clip('outwitted', PIT, [(40, 1, bite(SUNK, *IN, up=-15, wa=-.7), 'lin'), (60, 2, SUNK, 'out'), (90, 1, SUNK, 'lin'), (60, 1, P(SUNK, eye='shut'), 'lin'), (80, 1, bite(SUNK, *IN, up=-15.5), 'lin'), (70, 2, P(PIT, up=-14, wa=-.6), 'io')]); CL['outwitted']['dead'] = True
DR = P(COIL, hx=-15, hy=14, up=-15, bx=-9)
GO = P(COIL, hx=-16, hy=15, up=-17, bx=-11, eye='glint', gape=.3, n=-24, puff=.6)
clip('draw', REST, [(32, 1, P(REST, up=-5, lean=2, drop=5, hx=-5, hy=8, tip=.6, n=-13, tail=-6, eye='warn'), 'lin'), (68, 2, P(COIL, bx=-5), 'out'), (70, 2, P(DR, n=-15, ny=5, toe=1.), 'out'), (40, 1, P(DR, bx=-10, n=-33, puff=.45), 'in_'), (70, 2, P(DR, up=-13, bx=-11, n=-17, ny=5, toe=1., puff=.5), 'io'), (40, 1, P(DR, bx=-12, n=-34, puff=.6, gape=.2), 'in_'), (90, 2, P(DR, up=-14, bx=-13, n=-30, hx=-14, tail=-20, puff=.7, gape=.2), 'io'), (90, 3, P(GO, bx=-15, n=-32, tail=-22, puff=.9), 'in_')])
SH = [(70, 2, P(COIL, bx=-6), 'out'), (66, 2, P(DR, up=-14), 'io'), (62, 2, GO, 'in_')]
clip('draw_turn', P(SKID, yaw=-1, hk=-1), lowturn(SH, 24, 0)); clip('draw_short', P(COIL, up=-10, drop=5, hy=5), [(72, 2, P(COIL, bx=-3), 'out')] + SH)
LEGS = [(-34, 6, 0, 8), (-14, 27, 9, 2), (16, -4, 3, 9), (30, -27, 0, 7), (-4, 14, 8, 0), (-22, 30, 5, 3)]; SWD = [.07, .17, .21, .21, .19, .15]
clip('scoop', GO, [(40, 1, P(RUSH, n=a, f=b, ny=c, fy=d, toe=.7, up=-12 + (3 if i % 2 else 0), lean=(23 if i == 0 else 19), bl=(1.1 if i in (1, 2) else 1.04), hx=(10 if i == 0 else 9), gape=.25 + .05 * i), 'lin', 138 * SWD[i]) for i, (a, b, c, d) in enumerate(LEGS)])
clip('brake', RUSH, [(26, 1, P(SKID, hx=12, hy=13, lean=13), 'lin'), (54, 2, SKID, 'out')])
SP0 = P(SPENT, up=-21, hy=6, wa=-.62); hv = lambda u, **k: P(SPENT, up=-19 + 7 * u, lean=13 - 2 * u, ch=12 * u, hy=7 + 6.5 * u, wa=-.56 + .16 * u, fa=-2.0 + .16 * u, tail=6 - 5 * u, gape=.1 + .2 * (1 - u), **k)
clip('spent', SKID, [(30, 1, P(SKID, up=-10, lean=10, hx=10, hy=6, tip=-.1, wo=1., wa=.1, ws=.5, bx=-4), 'lin'), (70, 2, P(SPENT, up=-13, hy=5, wa=-.35), 'in_'), (40, 1, SP0, 'lin'), (110, 2, hv(1.), 'io'), (110, 2, hv(0.), 'io'), (40, 1, hv(0.), 'lin'), (110, 2, hv(1.), 'io'), (110, 2, hv(0.), 'io'), (80, 1, hv(.4), 'io'), (70, 2, P(SPENT, up=-13, lean=9, hx=3, hy=7, tip=.35, wa=-.2, fa=-.4, fs=.5, eye='warn', gape=0), 'out'), (60, 2, P(SPENT, up=-3, lean=-1, drop=0, hx=-2, hy=-3, tip=.25, wa=.35, fa=.35, fs=.8, eye='warn', gape=0, wr=.8, bx=0, n=-11, f=11), 'io'), (70, 2, REST, 'io')])
TL = P(TALL, ny=13, toe=1., n=-4)
clip('peck_draw', REST, [(30, 1, P(REST, up=2, lean=-3, hx=-4, hy=-5, tip=.2, eye='warn', wo=.3), 'lin'), (70, 2, TL, 'out'), (60, 2, P(TL, up=8, hy=-12, hx=-10), 'out'), (70, 2, P(TL, hy=-8, hx=-7, ny=10), 'io'), (70, 2, P(TL, up=8, hy=-12, hx=-10, ny=16), 'io'), (80, 2, P(TL, up=9, lean=-10, hx=-12, hy=-12, tip=-.06, eye='glint', ny=17), 'in_')])
PK = lambda a, b, c: [(28, 1, P(STAB, up=-3, lean=12, drop=0, hx=10, hy=2, tip=.5, n=a * .3, f=b * .7, ny=8 if c else 0, fy=0 if c else 8), 'lin', 13), (36, 1, P(STAB, n=a, f=b, bl=1.1), 'lin', 19), (46, 1, P(STAB, up=-12, n=a - 6, f=b - 6, hy=15, tip=.66), 'lin', 6)]
clip('peck', GO, PK(25, -25, 1)); clip('peck_b', GO, PK(-25, 25, 0))
NX = lambda tl: [(36, 1, P(STAB, up=-6, lean=11, hx=5, hy=6, tip=.5, bx=3, n=-14, f=14), 'lin'), (74, 2, tl, 'out'), (90, 2, P(tl, up=7, hy=-11), 'io'), (70, 2, P(tl, up=9, lean=-10, hx=-12, hy=-12, tip=-.06, eye='glint'), 'in_')]
TLB = P(TALL, fy=13, toe=1., f=5); clip('peck_next', STAB, NX(TLB)); clip('peck_next_b', STAB, NX(TL))
clip('peck_turn', P(STAB, yaw=-1., hk=-1.), [(s[0] * .8, *s[1:]) for s in turn(up=1)[:4]] + [(70, 2, TL, 'out'), (50, 1, P(TL, up=7, hy=-11), 'io'), (60, 2, P(TL, up=9, lean=-10, hx=-12, hy=-12, tip=-.06, eye='glint'), 'in_')])
clip('hop_tell', REST, [(32, 1, P(REST, up=-6, lean=5, hx=3, wo=.5, wa=-.5, eye='warn'), 'lin'), (68, 2, HOPT, 'out'), (200, 4, P(HOPT, up=-14, bx=-6, wa=.24), 'io'), (100, 3, P(HOPT, up=-17, bx=-8, lean=14, wa=.42, eye='glint'), 'in_')])
HA = P(AIR, lean=8, hx=4, hy=0, tip=.3)
clip('hop', HOPT, [(30, 1, P(HA, up=2, tuck=0, n=-26, f=-16, bx=6, wa=.2, lean=14), 'lin'), (70, 2, P(HA, wa=-1., ws=-1., n=-24, f=-12, lean=12), 'out'), (110, 3, P(HA, wa=.7, tuck=14, n=-10, f=4, up=0), 'io'), (120, 3, P(HA, wa=1.1, tuck=10, n=0, f=14, lean=3, hx=2, hy=3, tip=.7, up=0), 'io'), (150, 3, P(HA, wa=1.3, tuck=3, n=-2, f=20, lean=-2, hx=3, hy=6, tip=.85, ilift=8, up=3), 'lin')])
clip('hop_land', P(HA, wa=1.3, tuck=3), [(28, 1, P(LOW, up=-18, wo=1., wa=.6, n=-16, f=18, eye='warn', hy=8, tip=.7), 'lin'), (36, 1, P(LOW, up=-17, wo=1., wa=-.5, ws=-.7, n=-16, f=17, eye='warn', hy=9, tip=.7), 'lin'), (56, 2, P(COIL, up=-10, drop=5, hy=5, hx=-5, wo=.4, puff=0), 'io')])
sh_ = lambda i: P(ROAR, hx=-5 + (1.5 if i % 2 else -1.5), gape=.66 if i % 2 else .5, wa=.55 + (.12 if i % 2 else 0), up=4 + i % 2)
clip('cry', REST, [(40, 1, P(REST, up=-7, lean=4, hy=6, tip=.9, eye='shut', puff=.2), 'lin'), (140, 3, P(REST, up=-14, lean=8, hx=1, hy=14, tip=1.3, eye='shut', puff=.8, wo=.3), 'out'), (40, 1, P(ROAR, up=-4, hy=0, tip=-.1, wa=.1), 'lin'), (50, 1, P(ROAR, up=7, hy=-11, wa=.95), 'lin')] + [(45, 1, sh_(i), 'lin') for i in range(8)] + [(70, 2, P(ROAR, up=3, ny=16, n=-4, toe=1., gape=.2, tip=-.2, wa=.9, puff=.8), 'out'), (40, 1, P(ROAR, up=-11, lean=6, hy=4, tip=.5, gape=.3, wa=-.4, ws=-.5, n=-10, puff=1.), 'in_'), (80, 1, P(ROAR, up=-8, lean=4, hy=2, tip=.3, gape=.1, wa=-.3, ws=-.5, n=-10), 'lin'), (80, 2, P(ROAR, up=2, fy=14, f=12, toe=1., gape=.1, tip=.1, wa=.6, puff=.7), 'out'), (40, 1, P(ROAR, up=-12, lean=7, hy=5, tip=.6, gape=.3, wa=-.5, ws=-.5, puff=.9), 'in_'), (90, 1, P(ROAR, up=-9, lean=5, hy=3, tip=.4, gape=0, wa=-.6, ws=0, puff=.5), 'lin'), (170, 4, REST, 'io')], ev=[(230, 'the cry'), (700, 'stamp'), (940, 'stamp')])
BK = P(REST, yaw=-1., hk=-1., hx=0, hy=-3); OV = P(REST, yaw=-1., hk=1., hx=-5, hy=-4, tip=.24, up=1.)
clip('back', BK, [(500, 4, P(BK, up=-1.4, ch=2), 'io'), (300, 3, BK, 'io'), (60, 1, P(BK, hk=.3, hx=-1, tip=.6), 'lin'), (80, 1, P(OV, hx=-4), 'lin'), (560, 1, OV, 'lin')])
clip('back_turn', OV, [(70, 1, P(REST, yaw=-.8, hk=1., hx=-3, hy=-3, up=-2), 'lin'), (70, 1, P(REST, yaw=-.35, hk=1., hx=0, hy=-2, up=-1, ny=6), 'lin'), (70, 1, P(REST, yaw=.45, up=2, ny=12, n=-2), 'lin'), (110, 2, P(REST, up=5, ny=16, n=0, lean=-4, tip=.2, eye='warn'), 'out'), (40, 1, P(REST, up=-9, lean=6, hy=5, tip=.6, n=-10, f=11, eye='warn'), 'in_'), (70, 1, P(REST, up=-6, lean=4, hy=3, n=-10, f=11, eye='warn'), 'lin'), (170, 4, REST, 'io')], ev=[(360, 'foot down: his pan rises')])
REACH = lambda i, **k: P(REST, up=-5 + 2.5 * i, lean=5, drop=2, hx=-5, hy=13 - 1.5 * i, tip=1.75 - .05 * i, eye='shut' if i < 2 else 'open', **k)
de = [(300, 6, P(REST, up=-9, lean=7, hy=10, tip=1.0, eye='shut', wo=0.), 'out')]
DEAD0 = P(SPENT, up=-15, wa=-.95)
for i in range(4):
    a = REACH(i, irons=4 - i); de += [(300, 6, a, 'io')] if i else []; de += [(60, 1, P(a, hy=a['hy'] + 3, tip=1.9), 'lin')] if i else [(300, 5, a, 'io')]
    b = P(REST, up=-3 + 2.5 * i, lean=2, hx=3, hy=5 - 2 * i, tip=.85 - .1 * i, irons=3 - i, eye='shut' if i < 1 else 'open'); de += [(50, 1, P(b, hx=10, hy=-2, up=b['up'] + 4, tip=-.35, lean=6), 'lin'), (190 if i < 3 else 550, 3 if i < 3 else 6, b if i < 3 else P(REST, up=4, hy=-5, tip=.02, irons=0, lean=-2), 'io')]
clip('dead', REST, de, ev=[(600 * i, 'an iron comes off, thrown onto the other pan') for i in (1, 2, 3, 4)])
LI = P(REST, irons=0, up=6, tuck=7, n=-10, f=2, back=2, wo=1., tip=-.12, hy=-5, toe=1.)
clip('light', P(LI, wa=.9), [(330, 5, P(LI, wa=-.75, ws=-1., up=8, tuck=8), 'io'), (330, 5, P(LI, wa=.95, ws=1., up=4, tuck=6), 'io')], True)
clip('lightly', P(REST, up=4, hy=-5, irons=0), [(300, 5, P(REST, up=-5, irons=0, wo=1., wa=.9, hy=-3, tip=.1), 'io'), (160, 4, P(LI, wa=-.75, ws=-1., up=10, tuck=2, n=-8, f=6), 'io'), (330, 5, P(LI, wa=.9), 'io')])
# ---------- pictures
SPR = dict(iron=(15., .16, .55), sway=(13., .3, .3), tail=(16., .35, .5), crest=(26., .3, .35))
def run(c):                                             # -> [(pose, ms, dots forward)], with what hangs on her following late
    for lap in range(2 if c['loop'] else 1):
        if not lap: s = dict(iron=[0., 0.], sway=[0., 0.], tail=[0., 0.], crest=[0., 0.]); q = c['start']; v0 = h0 = 0.
        out = []
        for ms, n, to, e, d in c['segs']:
            a = q
            for i in range(n):
                u = EASE[e]((i + 1) / n); b = mix(a, P(REST, **to), u); dt = ms / n / 1000
                f = lambda z: z['bx'] + z['lean'] * .35; yw = lambda z: z['yaw']; v = ((f(b) - f(q)) + (b['yaw'] - q['yaw']) * 9 + d / n) / dt; h = (b['up'] + b['tuck'] - q['up'] - q['tuck']) / dt; ax, ay = (v - v0), (h - h0); v0, h0 = v, h
                for k, kick in (('iron', -ax * .05), ('sway', -v * .02), ('tail', h * .03), ('crest', h * .025)):
                    w0, z, _ = SPR[k]; x, y = s[k]; y += kick * w0 * .9
                    for _ in range(0 if c.get('dead') else 8): y += (-w0 * w0 * x - 2 * z * w0 * y) * dt / 8; x += y * dt / 8
                    s[k] = [x, y]
                cl = lambda k, m: float(np.clip(s[k][0], -m, m)); z = dict(b); z['iron'] = b['iron'] + cl('iron', 8); z['sway'] = b['sway'] + cl('sway', 6); z['tail'] = b['tail'] + cl('tail', 8); z['crest'] = b['crest'] + cl('crest', 5); out.append((z, ms / n, d / n)); q = b
    return out
def struck(q): return P(q, bx=q['bx'] - 3, up=q['up'] - 1.5, hx=q['hx'] - 2, hy=q['hy'] - 5, tip=q['tip'] - .22, gape=q['gape'] + .25, eye='shut', iron=q['iron'] - 5, sway=q['sway'] - 3, puff=.7, crest=-4)
def rnd(q): return {k: (v if isinstance(v, (str, int)) or v is None else round(float(v) * 4) / 4 if k not in ('tip', 'gape', 'wo', 'wa', 'ws', 'wr', 'fa', 'fs', 'hk', 'yaw', 'bl', 'puff') else round(float(v), 3)) for k, v in q.items()}
def times(l):                                           # whole ms, and the sum stays what it is
    o, a = [], 0.
    for ms in l: o.append(round(a + ms) - round(a)); a += ms
    return o
def build(only=None):
    todo = {}; book = []
    for n, c in CL.items():
        if only and n not in only: continue
        r = [(rnd(q), ms, d) for q, ms, d in run(c) if ms > 0]; book.append((n, c, r))
        for q, *_ in r: todo.setdefault(json.dumps(q), q)
        if n in ('spent', 'stuck', 'stuck_long', 'outwitted'):
            for q, *_ in r: z = rnd(struck(q)); z = rnd(bite(z, *IN)) if n != 'spent' else z; todo.setdefault(json.dumps(z), z)
    with mp.get_context('fork').Pool(4) as p: A = dict(zip(todo, p.map(pose, todo.values(), 6)))
    return book, A
def strip(name, book, A, k=2):
    c, r = [(c, r) for n, c, r in book if n == name][0]; cols = 7; o = Image.new('RGB', (cols * CW * k, -(-len(r) // cols) * (CH + 2) * k), (196, 120, 62)); d = ImageDraw.Draw(o); t = 0
    for i, (q, ms, dx) in enumerate(r):
        im = Image.fromarray(A[json.dumps(q)]).resize((CW * k, CH * k), 0); x, y = i % cols * CW * k, i // cols * (CH + 2) * k; d.line((x, y + (PY + 2) * k, x + CW * k, y + (PY + 2) * k), fill=(90, 50, 30)); o.paste(im, (x, y), im); d.text((x + 4, y + 2), f'{name} {i}  at {t:.0f}, {ms:.0f} ms', fill=(20, 10, 10)); t += ms
    return o
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'look':
        b, A = build(sys.argv[2:])
        for n in sys.argv[2:]: strip(n, b, A).save(f'/tmp/t/w_{n}.png')
    else:
        b, A = build(); names, pics, seen, clips = [], [], {}, []
        def add(n, a):
            z = a.tobytes()
            if z not in seen: seen[z] = n; names.append(n); pics.append(a)
            return seen[z]
        for n, c, r in b:
            T = times([ms for _, ms, _ in r]); F = [add(f'{n}_{i}', A[json.dumps(q)]) for i, (q, *_) in enumerate(r)]; e = dict(sheet='Weigher', clip='Weigher/' + n, loop=c['loop'], ms=int(sum(T)), frames=F, time=T, events=[dict(ms=m, note=t) for m, t in c['ev']])
            if any(d for *_, d in r): g = np.cumsum([d for *_, d in r]); e['way'] = [round(float(v) / 16, 3) for v in g]
            if n in ('spent', 'stuck', 'stuck_long', 'outwitted'): e['struck'] = []; [e['struck'].append(add(f'{n}x_{i}', A[json.dumps(rnd(bite(rnd(struck(q)), *IN)) if n != 'spent' else rnd(struck(q)))])) for i, (q, *_) in enumerate(r)]
            clips.append(e)
        by = {e['clip'][8:]: e for e in clips}; lv, sp, s1, s2 = by['leave'], by['spent'], by['step'], by['step_b']      # names the old code still asks for: made of the same pictures
        for new, was in (('squat', 'squat_near'), ('squat_ahead', 'squat_far'), ('squat_behind', 'squat_far_turn'), ('squat_short', 'squat_short_near'), ('squat_short_ahead', 'squat_short_far'), ('squat_short_behind', 'squat_short_far_turn')): clips.append({**by[was], 'clip': 'Weigher/' + new})
        for n, F, T, loop, x in (('rise', lv['frames'][4:], lv['time'][4:], True, {}), ('lift', sp['frames'], sp['time'], False, dict(struck=sp['struck'])), ('stagger', sp['frames'][4:14], sp['time'][4:14], True, dict(struck=sp['struck'][4:14])), ('walk', s1['frames'] + s2['frames'], s1['time'] + s2['time'], True, dict(way=s1['way'] + [round(s1['way'][-1] + v, 3) for v in s2['way']]))): clips.append(dict(sheet='Weigher', clip='Weigher/' + n, loop=loop, ms=int(sum(T)), frames=F, time=T, events=[], **x))
        C = min(23, 4096 // CW); S = np.zeros((-(-len(pics) // C) * CH, C * CW, 4), 'u1')
        for i, a in enumerate(pics): S[i // C * CH:i // C * CH + CH, i % C * CW:i % C * CW + CW] = a
        os.makedirs(f'{HERE}/Weigher', exist_ok=True); Image.fromarray(S).save(f'{HERE}/Weigher/Weigher.png', optimize=True); belt = {}
        for n, c, r in b:
            for q, *_ in r: belt.setdefault(seen[A[json.dumps(q)].tobytes()], [round(float(PX + (-1 + q['bx'] + 12 + q['sway'] * .5) * (q['yaw'] if abs(q['yaw']) > .58 else .58 * (1 if q['yaw'] >= 0 else -1)))), round(float(PY - 32 - q['up']))])
        json.dump(dict(cw=CW, ch=CH, cols=C, px=PX, py=PY, names=names, belt=belt), open(f'{HERE}/Weigher/Weigher.json', 'w')); json.dump(dict(about='ms; way: units forward at the end of each picture; struck: the same picture while a blow lands on her, 90 ms', clips=clips), open(f'{HERE}/Clips_weigher.json', 'w'), indent=0)
        pal = {tuple(v) for v in np.asarray(Image.open(f'{ROOT}/Assets/Sprites/Pixel/Foes/Weigher.png').convert('RGBA')).reshape(-1, 4)}
        print(len(pics), 'pictures, sheet', S.shape[1], 'x', S.shape[0], '| colours not hers:', {tuple(v) for v in np.unique(S.reshape(-1, 4), axis=0)} - pal, '| touch the rim:', [n for n, a in zip(names, pics) if a[[0, -1], :, 3].any() or a[:, [0, -1], 3].any()])
        for e in clips: print(f"  {e['clip'][8:]:18} {e['ms']:5} ms {len(e['frames']):3} pictures, {1000 * len(e['frames']) / e['ms']:.0f} a second", e.get('way', [''])[-1])
