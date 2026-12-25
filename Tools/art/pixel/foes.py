# The living things in dots. Every sheet has the frame names, the foot point and the size in units of the painted one it takes the place of, so scripts and prefabs do not have to know.
#   py -3 foes.py [Name ...]  -> Assets/Sprites/Pixel/Foes/<Name>.png + Tools/art/pixel/sheets/foes/<Name>.json and Temp/shots/foe_<Name>.png to look at
# One design word each, and each one is a bird that something has been done to. They face right. Dark bodies, pale rim, bone where it hurts, one hot colour that says what is about to happen.
import sys, os, json
from things import *
cos, sin, pi = np.cos, np.sin, np.pi
def quill(d, p, a, l, w=1.6, key='rag', add=0., amb=.15, shade=.16): p = v2(*p); u = v2(cos(a), sin(a)); n = v2(-u[1], u[0]); d.flat([p - n * w * .7, p + u * l * .5 - n * w, p + u * l, p + u * l * .6 + n * w * .8, p + n * w * .7], key, 1.4, amb=amb, add=add, shade=shade)
def row(d, a, b, n, l, an, w=1.6, key='rag', add=0., jit=.1, seed=1, amb=.15, shade=.16):           # feathers side by side from a to b; l and an: a number or what it is along the way
    r = np.random.default_rng(seed); a, b = v2(*a), v2(*b)
    for i in range(n): t = i / max(1, n - 1); quill(d, a + (b - a) * t, (an(t) if callable(an) else an) + r.uniform(-jit, jit), (l(t) if callable(l) else l) * r.uniform(.88, 1.1), w, key, add + .05 * (i % 2), amb, shade)
def skull(d, p, a, s=1., jaw=0., long=1., hook=.35, key='bone', add=0., eye=4, ek='fire', deep=1.):  # a bird's skull; gives back where the eye is
    P = v2(*p); R = lambda x, y: P + rot(v2(x, y) * s, a); J = lambda x, y: R(1.2, 1.7) + rot(v2(x, y) * s, a + jaw)
    d.flat([J(-1.4, -.6), J(4, -.2), J(9.4 * long, .5), J(5.4 * long, 1.7), J(-.6, 1.9)], key, 1., amb=.04, add=add - .2); d.bone(R(-1.2, -.5), R(1.8, -.3), 4.5 * s, 3.5 * s, key, add=add - .02)
    d.flat([R(2.2, -3.1), R(7 * long, -2.6), R(11.4 * long, -.6), R(12.4 * long, 10 * hook), R(10.2 * long, 1.5), R(6 * long, 1.5), R(2.2, 2.2)], key, 1.8, amb=.12, add=add - .02, shade=.1); d.crease([R(5.4, -.9), R(7., -.6)], .7, -.45, key)
    d.bone(R(1., -.9), R(1.8, -.7), 1.7 * s * deep, 1.4 * s * deep, 'cloak', amb=-.2, add=-.5, shade=0); e = R(1.6, -.9)
    if eye is not None: d.dot(e[0], e[1], ek, eye)
    return e
def leg(d, hip, toe, th, sh, side=1, w=3., n=1.6, key='flesh', add=0., heel=.7, foot=6., claw=4.5, top='rag'):
    hip, toe = v2(*hip), v2(*toe); a = toe + v2(-foot * cos(heel), -foot * sin(heel)); k, an = reach(hip, a, th, sh, side); d.bone(hip, k, w, n + .5, top, add=add); d.bone(k, an, n + .2, n * .8, key, add=add); d.bone(an, toe, n * .9, n * .8, key, add=add)
    for o in (0., .5, -.45): d.bone(toe, step(toe, o * .5 + .04, claw), n * .7, .5, key, add=add + .05)
    d.bone(toe, toe + v2(-claw * .6, 0), n * .65, .5, key, add=add); return k, an
def hot(d, a, b, r, lvl=.8, r2=None):                    # something that burns: no lamp on it, only palest in the middle. lvl .2 is a dull red, 1 is white
    d.bone(a, b, r, r if r2 is None else r2, 'fire', shade=0); m = d.part == d.n; z = np.minimum(nd.distance_transform_edt(m) / S / max(.6, r * .7), 1); d.tone[m] = (lvl - .22 + .30 * z)[m]
def white(c, up=2): z = c.copy(); on = z >= 0; z[on] = KEYS.index('bone') * N + np.clip(z[on] % N + up, 3, 5); return z

CINDER = dict(iron=C('0b090d 1c181f 343039 565058 8e878a d9d0c4'), rag=C('12090c 28110f 45201a 693224 935339 c78d5b'), cloak=C('070508 120d10 1f1719 33262a 524042 7d6761'))
MIRE = dict(rag=C('090d12 131b22 212f35 35484b 566d66 8ba08a'), cloak=C('06090d 0e151b 18242b 27383f 3f575a 6b8580'), moss=C('0f1710 1e2b17 35451f 566b2c 87983f c5cc6a'), blood=C('1d0a12 3c1220 641d30 97334a cb5a68 f0a08e'), fire=C('16240f 2f5218 5a8a22 94bf37 cfe86c f7ffc8'))

# THE STOKER'S CHILD: a hatchling as long as a wagon, riveted into boiler plates. It cannot see over its own shield, and it burns at the back
def FurnaceGrub(m, i):
    d = Dots(170, 62); X, Y = 58, 54; ph = dict(walk=i / 6 * 2 * pi).get(m, 0.); sq = dict(turn=(.72, .40)[min(i, 1)]).get(m, 1.); up = dict(open=(.25, .6, 1, 1)[min(i, 3)], fire=1.05, pant=.8, clang=(-.1, .06)[min(i, 1)]).get(m, 0.); heat = dict(open=(.1, .4, .75, 1)[min(i, 3)], fire=1., pant=.25).get(m, .15); back = dict(fire=(-1, -2, -1)[min(i, 2)], clang=(-3, -1)[min(i, 1)]).get(m, 0); low = (0, 1.4)[i % 2] if m == 'pant' else 0
    n = 7; xs = [X + (-40 + q * 10.4) * sq + back for q in range(n)]; lift = [1.5 * max(0, sin(ph - q * 1.0)) for q in range(n)]; r = [9.5, 11.5, 12.6, 13, 12.8, 12, 10.4]; ys = [Y - 1.8 - r[q] - lift[q] + low * .6 for q in range(n)]
    for q in range(1, n):                                 # claws under the plates, one wave runs through them
        s = sin(ph - q * 1.0); a = v2(xs[q], ys[q] + r[q] * .7); t = v2(xs[q] + 3 * cos(ph - q) + 1, Y - 2.6 * max(0, s)); d.bone(a, t, 2., 1., 'flesh', add=-.06); d.bone(t, t + v2(3.4, .2), 1., .5, 'flesh')
    hot(d, (xs[0] - 7, ys[0] + 1), (xs[0] - 6.8, ys[0] + 1.2), 7., .5 + .4 * heat); d.bone((xs[0] - 4, ys[0]), (xs[0], ys[0]), 9.4, 10., 'iron', add=-.12, shade=0); hot(d, (xs[0] - 6, ys[0] + .8), (xs[0] - 5.8, ys[0] + 1), 6.2, .56 + .42 * heat)
    for k in range(-2, 3): d.crease([(xs[0] - 12, ys[0] + .8 + k * 2.7), (xs[0] + .5, ys[0] + .8 + k * 2.7)], 1.05, -.75)
    for q in range(n - 1):
        x, y, R = xs[q], ys[q], r[q]; w = 6. * sq
        if q: hot(d, (x - w - 1.4 * sq, y - R * .62), (x - w - 1.4 * sq, y + R * .62), 1.5 * sq + .2 + .9 * heat, .24 + .62 * heat)
        d.flat([(x - w, y - R * .86), (x - w * .4, y - R), (x + w * .7, y - R * .97), (x + w + 1, y - R * .8), (x + w + 1.6, y), (x + w, y + R * .84), (x - w * .3, y + R * .96), (x - w, y + R * .8), (x - w - 1.4, y)], 'iron', 6.5, amb=.08, add=-.10 - .02 * (q % 2), shade=.25)
        d.crease([(x + w * .5, y - R * .9), (x + w * .8, y), (x + w * .5, y + R * .86)], .8, -.22, 'iron'); [d.crease([(x + dx, y + dy), (x + dx + .8, y + dy)], 1., .34, 'iron') for dx, dy in ((-w * .3, -R * .62), (-w * .3, R * .5), (-w * .36, -R * .05))]
        for z in range(2): quill(d, (x - w * .2 + z * w * .9, y - R * .92), -2.62 - .2 * z + .05 * q, (8 + 2.4 * ((q * 3 + z) % 3)) * (.6 + .4 * sq), 1.5, 'rag', add=.02 * z)
    hx_, hy = xs[-1] + 1, ys[-1] + 1 + low; a = -.55 * up + .05 * low                # neck and head come out only when the shield goes up
    d.bone((xs[-2] + 3, ys[-2]), (hx_, hy), 10., 8.6, 'rag', add=-.08); reach_ = 6 * up
    if up > .15:
        c = v2(hx_ + 5 + reach_ * .6, hy + 1.5); d.bone((hx_, hy), c, 8., 6.6, 'flesh', add=-.04); hot(d, c + v2(2.4, .8), c + v2(4.2, 1.2), 3.4 + 1.6 * heat, .42 + .55 * heat)
        g = .18 + .42 * up; [d.flat([c + v2(1, -4 * s), c + rot(v2(8, -4.6 * s), -g * s), c + rot(v2(14.4, -.6 * s), -g * s), c + rot(v2(8, -1.6 * s), -g * s), c + v2(1.4, -1.4 * s)], 'bone', 1.6, amb=.12, add=-.05 if s > 0 else -.22) for s in (1, -1)]
    p = v2(hx_ + 2, hy - 7); R_ = lambda x, y: p + rot(v2(x, y), a - .12)                # the shield: blades of a plough, folded down over the face
    for k in range(5): t = k / 4; b0 = 1.42 - 1.02 * up - t * (.30 + .5 * up); q = R_(1 + 1.6 * t, -1 + .6 * t); l = 24 - 3.4 * t; u = v2(cos(b0), sin(b0)); v = v2(-u[1], u[0]); d.flat([q - v * 2.6, q + u * l * .5 - v * 3.2 + v2(1.6, 0), q + u * l, q + u * l * .55 + v * 2.2, q + v * 2.6], 'iron', 2., amb=.24 + .10 * up, add=.0 + .07 * (k % 2), shade=.26)
    d.bone(R_(-3, 0), R_(5, 1), 5.4, 4.4, 'iron', add=-.02); d.crease([R_(1, 2.0), R_(6.4, 3.)], 1.1, -.6); e = R_(4.4, 2.6); d.dot(e[0], e[1], 'fire', 4 if m != 'clang' else 5); d.dot(e[0] - 1, e[1], 'fire', 3)
    if m == 'clang' and i == 0: [d.flat([p + v2(12, 6) + v2(cos(z), sin(z)) * 3 + v2(-sin(z), cos(z)) * 1.2, p + v2(12, 6) + v2(cos(z), sin(z)) * (9 + 3 * (k % 2)), p + v2(12, 6) + v2(cos(z), sin(z)) * 3 - v2(-sin(z), cos(z)) * 1.2], 'bone', .8, amb=.9, shade=0) for k, z in enumerate((-1.2, -.5, .2, .9))]
    c = d.done()
    if m == 'fire':                                       # one breath of the furnace, in flat colours, that ends where it hurts
        r_ = np.random.default_rng(7); yy, xx = np.mgrid[0:62, 0:170] + .5; x0, y0 = hx_ + 12, hy + 4; L = (34, 47, 41)[i]; u = (xx - x0) / L; hgt = (2.4 + 12.5 * np.clip(u, 0, 1) ** .8) * np.clip(1.16 - u, 0, 1) ** .45; wob = 2.2 * np.sin(xx * .42 - i * 2.1) * np.clip(u, 0, 1) + 1.4 * np.sin(xx * .9 + i * 3); f = 1 - np.abs(yy - y0 - wob * .7 - 1.2 * np.sin(u * 5 + i * 2)) / np.maximum(hgt, .1); heat_ = f * 1.05 + .32 - np.clip(u, 0, 1) * .62; g = (u > 0) & (f > 0) & (yy < Y + 1); c[g] = (KEYS.index('fire') * N + np.digitize(heat_, (.12, .34, .58, .86)) + 1)[g]
        for k in range(7): a_ = r_.uniform(.7, 1.12); x, y = int(x0 + L * a_), int(y0 + r_.uniform(-13, 6)); c[y:y + 2, x:x + 2] = KEYS.index('fire') * N + (3 if k % 2 else 4)
    return c
# THE STRUCK MATCH: a plucked thing with a skull too big for it; its wings are burnt skin and the tips still glow
def SparkBat(m, i):
    d = Dots(64, 56); c = v2(32, 27); sp = dict(spark=(.4, 1., 1.)[min(i, 2)], dive=1.).get(m, 0.)
    th = dict(fly=(-.62, -.10, .52, .10)[i % 4], spark=(-.75, -1.0, -.92)[min(i, 2)], tired=(.12, .55)[i % 2], dive=(1.12, 1.22)[i % 2])[m] if m in ('fly', 'spark', 'tired', 'dive') else 0.
    fold = .62 if m == 'dive' else 1.; bob = dict(fly=(1, 0, -1.4, 0)[i % 4], tired=2).get(m, 0); c = c + v2(0, bob)
    for s in (-1, 1):
        sh = c + v2(2.6 * s, -1); el = sh + v2(s * cos(th - .35) * 7.5 * fold, sin(th - .35) * 7.5); wr = el + v2(s * cos(th + .1) * 6 * fold, sin(th + .1) * 6 - .5); tips = [wr + v2(s * cos(th + q) * l * fold, sin(th + q) * l) for q, l in ((-.55, 6), (.45, 10), (1.05, 11), (1.6, 10))]; low = c + v2(1.6 * s, 7.)
        mid = [(tips[k] + tips[k + 1]) / 2 + (wr - (tips[k] + tips[k + 1]) / 2) * .26 for k in range(3)]; d.flat([sh, el, wr, tips[0], mid[0], tips[1], mid[1], tips[2], mid[2], tips[3], (tips[3] + low) / 2 + v2(0, -2.4), low], 'rag', 1.4, amb=.16, add=-.06 if s > 0 else .02)
        for t in tips[1:]: d.crease([wr, t], .7, -.22, 'rag')
        d.tube([sh, el, wr, tips[0]], [1.3, 1.1, .9, .5], 'flesh', amb=.2, add=.1)
        for k, t in enumerate(tips): d.dot(t[0] - (s > 0), t[1], 'fire', 3 + int(round(2 * sp)) - (m == 'tired')); sp > .6 and d.dot(t[0] - (s > 0), t[1] - 1, 'fire', 4)
    for k in (-1, 0, 1): quill(d, c + v2(k * 1.4, 5), pi / 2 + k * -.3, 8 - abs(k), 1.2, 'cloak')
    d.bone(c + v2(0, -1), c + v2(0, 5.5), 3.7, 2.4, 'flesh', add=-.04); [d.crease([c + v2(-2.6, y), c + v2(2.6, y)], .6, -.3, 'flesh') for y in (1.4, 3.2, 5.)]; hot(d, c + v2(0, 1.6), c + v2(0, 3), 1.2 + .8 * sp, .5 + .5 * sp)
    h = c + v2(0, -5.2 + (1.6 if m == 'tired' else 0)); [d.flat([h + v2(s * 1, -2), h + v2(s * 4.4, -8.4), h + v2(s * 4.2, -1)], 'cloak', 1, amb=.2) for s in (-1, 1)]; d.bone(h + v2(0, -.4), h + v2(0, .6), 4.1, 3.4, 'bone', add=.02); d.flat([h + v2(-1.7, .6), h + v2(1.7, .6), h + v2(.4, 6)], 'bone', 1.2, amb=.2, add=-.06, shade=.2)
    for s in (-1, 1): d.bone(h + v2(s * 1.9, -.2), h + v2(s * 1.9, 0), 1.15, 1.15, 'cloak', amb=-.3, add=-.5, shade=0); d.dot(h[0] + s * 1.9 - .5, h[1] - .2, 'fire', 5 if sp else (2 if m == 'tired' else 4))
    c_ = d.done()
    if sp > .6:
        r = np.random.default_rng(i + (9 if m == 'dive' else 0))
        for _ in range(5): a = r.uniform(0, 2 * pi); q = c + v2(cos(a) * r.uniform(12, 21), sin(a) * r.uniform(10, 18)); x, y = int(q[0]), int(q[1]); [c_.__setitem__((min(55, max(0, y + dy)), min(63, max(0, x + dx))), KEYS.index('fire') * N + v) for dx, dy, v in ((0, 0, 5), (1, 0, 4), (1, 1, 4), (2, 1, 3))]
    return c_
# THE BREATH: a bird's ribs stretched over a smith's bellows. It fills, one sees the fire between the folds, and then it blows
def BellowsGolem(m, i):
    d = Dots(120, 92); X, Y = 50, 84; w = 2 * pi * i / 4; fill = dict(inhale=(.62, .78, .92, 1.)[i % 4], blow=(.86, .55, .25, .05)[i % 4], empty=(-.22, -.14)[i % 2], raise_=.5, slam=.3).get(m if m != 'raise' else 'raise_', .42 + .05 * sin(w)); heat = dict(inhale=(.35, .6, .85, 1.)[i % 4], blow=(1., .8, .5, .3)[i % 4], empty=0., slam=.35).get(m, .25)
    lean = dict(inhale=(-1, -3, -5, -6)[i % 4], blow=(5, 4, 3, 1)[i % 4], raise_=(-2, -6)[i % 2], slam=(8, 7)[i % 2], empty=3).get(m if m != 'raise' else 'raise_', 0.); drop = dict(empty=(7, 6)[i % 2], slam=(4, 3)[i % 2]).get(m, 0.); st = (4.5 * sin(w), max(0, cos(w)) * 3.4) if m == 'walk' else (0, 0); bob = 1.1 * cos(2 * w) if m == 'walk' else 0
    hip = v2(X - 1 + lean * .2, Y - 15 + drop * .4 + bob); top = v2(X + lean, Y - 46 - 4 * fill + drop + bob); sh = top + v2(0, 2)
    for s, a in ((-1, -.14), (1, .02)):
        f = v2(X + s * 8.5 + st[0] * s, Y - (st[1] if s > 0 else max(0, -cos(w)) * 3.4 if m == 'walk' else 0)); d.bone(hip + v2(s * 7, 2), f + v2(-1, -5), 5.4, 4.2, 'cloak', add=a); d.flat([f + v2(-6, -6), f + v2(3, -6.4), f + v2(9, -2.4), f + v2(9.4, 0), f + v2(-6.4, 0)], 'iron', 2.4, amb=.12, add=a - .02); d.crease([f + v2(-6, -3), f + v2(8, -2.4)], .7, -.25)
    o = sh + v2(-9, 6); d.tube([o, o + v2(-7, 9), o + v2(-6, 20)], [4.2, 3.4, 2.8], 'rag', add=-.16); [d.bone(o + v2(-6, 20), o + v2(-6 + k * 2.6, 26), 1.2, .6, 'flesh', add=-.12) for k in (-1, 0, 1)]
    n = 7; W = 15 + 7.5 * fill; la, gaps = None, []
    for k in range(n):                                    # the folds of leather, widest in the middle, fire between them
        t = k / (n - 1); c = hip + v2(0, 1) + (top - hip + v2(0, 9)) * t; ww = W * (.70 + .42 * sin(pi * (t * .86 + .1))); nx = hip + v2(0, 1) + (top - hip + v2(0, 9)) * min(1, (k + 1) / (n - 1)); g = (c + nx) / 2
        th_ = 2.7 + .5 * fill; k and gaps.append(((c + la) / 2, ww)); la = c; d.flat([c + v2(-ww, .6), c + v2(-ww * .8, -th_), c + v2(0, -th_ - .5), c + v2(ww * .8, -th_), c + v2(ww, .4), c + v2(ww * .78, th_), c + v2(0, th_ + .8), c + v2(-ww * .78, th_)], 'rag', 3., amb=.08, add=-.08 + .03 * (k % 2), shade=.18)
    [hot(d, g + v2(-ww * .82, .4), g + v2(ww * .82, 0), .6 + .95 * heat, .24 + .66 * heat) for g, ww in gaps if heat > .05]
    for s in (-1, -.42, .16, .72): p = [hip + v2(0, 1) + (top - hip + v2(0, 9)) * t + v2(s * W * (.70 + .42 * sin(pi * (t * .86 + .1))) * .9, 0) for t in np.linspace(.06, .98, 7)]; d.tube(p, [1., 1.3, 1.4, 1.4, 1.3, 1.2, 1.], 'bone', amb=.02, add=-.24 if s < 0 else -.16, shade=.3)       # ribs outside
    row(d, top + v2(-19, 9), top + v2(16, 8), 9, lambda t: 13 - 5 * abs(t - .4), lambda t: 2.3 - 1.7 * t, 2.2, 'cloak', .02, .12, 3); row(d, top + v2(-15, 4), top + v2(12, 4), 8, 10, lambda t: 2.4 - 1.8 * t, 2., 'rag', .06, .12, 4)
    ha = dict(inhale=(-.18, -.42, -.58, -.62)[i % 4], blow=(.02, 0, .02, .1)[i % 4], empty=(.75, .7)[i % 2], raise_=(-.1, -.3)[i % 2], slam=.35).get(m if m != 'raise' else 'raise_', .08 + .03 * sin(w)); h = top + v2(4 + lean * .3, -5 + (4 if m == 'empty' else 0)); d.bone(top + v2(0, 4), h, 6.4, 5.4, 'rag', add=-.05); R = lambda x, y: h + rot(v2(x, y), ha)
    [quill(d, R(-3 + k * 1.6, -4.4), ha - 2.15 + .30 * k, 9 - abs(k - 1), 1.4, 'rag', .1) for k in range(4)]; op = 1. + .22 * heat * (m in ('inhale', 'blow'))
    hot(d, R(17.6, .6), R(17.8, .6), 3.6 * op, .4 + .6 * heat); d.flat([R(3, -3.6), R(10, -2.6), R(17.4, -4.6 * op), R(19, -4.6 * op), R(19, 5.6 * op), R(17.4, 5.6 * op), R(10, 3.4), R(3, 4.4)], 'iron', 2.6, amb=.10, add=-.05); hot(d, R(18.6, .5), R(18.7, .5), 2.4 * op, .5 + .5 * heat)
    d.bone(R(-1, -.6), R(2.6, 0), 6., 5.2, 'bone', add=-.08); d.flat([R(3.6, -4.4), R(6.6, -3.8), R(6.8, 4.4), R(3.6, 5)], 'iron', 1.2, amb=.2, add=.02); d.bone(R(1.4, -1.2), R(2.2, -1), 2., 1.8, 'cloak', amb=-.3, add=-.5, shade=0); e = R(1.8, -1.2); d.dot(e[0], e[1], 'fire', 2 if m == 'empty' else 4)
    A = dict(raise_=((.15, -.9), (-1.12, -1.95))[i % 2], slam=((.95, .62), (1.05, .72))[i % 2], empty=(1.5, 1.4), inhale=(1.45, 1.05), blow=(1.7, 1.3)).get(m if m != 'raise' else 'raise_', (1.42 + .10 * sin(w), 1.12 + .10 * sin(w))); s0 = sh + v2(8, 6); el = step(s0, A[0], 13); hd = step(el, A[1], 13); hb = A[1] + (-.4 if m == 'raise' else .15)
    d.bone(s0, el, 5., 3.9, 'rag', add=.02); d.bone(el, hd, 4., 3.4, 'cloak', add=.04); d.bone(s0 + v2(-1, -1), s0 + v2(1, 0), 6., 5.4, 'iron', add=-.06); H_ = lambda x, y: hd + rot(v2(x, y), hb); d.flat([H_(-2, -8), H_(8, -8.6), H_(11, -6), H_(11, 6), H_(8, 8.6), H_(-2, 8), H_(-3.4, 0)], 'iron', 2.6, amb=.12, add=.0); d.crease([H_(1, -8), H_(1, 8)], .8, -.24); d.crease([H_(8, -8), H_(8, 8)], .8, .2); d.bone(hd, step(hd, hb, 1), 3., 3., 'flesh', add=.02)
    c = d.done()
    return c
# THE MOUTH: a frogmouth that has sat in the water so long that reeds grow on it
def Gulper(m, i):
    d = Dots(140, 110); X, Y = 54, 86; lift, tilt, sq, legs, jaw, puff, lid, tongue, sink = 0., 0., 0., 0, 0., 0., 1., 0, 0
    if m == 'hide': sink = 27.; lid = (1., .3)[i % 2]
    elif m == 'emerge': sink = (17., 6.)[i % 2]
    elif m == 'idle': sq = 1.1 * sin(i * pi / 2); lid = 1.
    elif m == 'puff': puff = (.3, .75, 1.)[i % 3]; sq = -.8
    elif m == 'leap': lift, tilt, legs = ((22, -.38, 1), (20, -.12, 2), (22, .22, 3))[i % 3]
    elif m == 'land': sq = (4., 1.6)[i % 2]
    elif m == 'gape': jaw = (.22, .62)[i % 2]; tilt = (-.03, -.10)[i % 2]
    elif m == 'lash': jaw = .55; tongue = (52, 34)[i % 2]
    elif m == 'hit': tilt, jaw, lid, sq = -.22, .5, 0., -1
    c = v2(X - 4, Y - 16 - lift + sq + sink); R = lambda x, y: c + rot(v2(x, y), tilt)
    if legs:                                              # thin and much too long, folded away as long as it sits
        for o, a in ((-3, -.16), (3, .02)):
            h = R(-12 + o, 8); e = {1: (h + v2(2 + o, 12), h + v2(-2 + o, 24)), 2: (h + v2(4 + o, 9), h + v2(-7 + o, 14)), 3: (h + v2(-9 + o, 5), h + v2(-20 + o, 8))}[legs]; d.tube([h, e[0], e[1]], [4.6, 2.4, 1.6], 'flesh', add=a); [d.bone(e[1], e[1] + v2(q, 4 + (legs == 1)), 1.2, .5, 'flesh', add=a) for q in (-3, 1, 4)]
    elif not sink: [d.bone(R(-14 + o, 10), (X - 16 + o, Y - 2), 5., 2., 'flesh', add=a) or [d.bone((X - 14 + o, Y - 1.4), (X - 14 + o + q, Y - .6), 1.3, .6, 'flesh', add=a) for q in (-4, 4, 6)] for o, a in ((4, -.16), (-2, -.02))]
    row(d, R(-24, 0), R(-30, 8), 5, 12, lambda t: tilt + 2.85 - .5 * t, 2.2, 'cloak', -.04); d.bone(R(-14, 2), R(8, 1), 13.5 - sq * .3, 14.4 - sq * .3, 'rag', add=-.06)
    if puff: d.bone(R(8, 11 + 2 * puff), R(13, 12 + 3 * puff), 6 + 6.4 * puff, 6 + 6.8 * puff, 'fire', amb=.02 + .22 * puff, add=-.05); [d.crease([R(3 + q * 5, 5), R(4 + q * 5, 12 + 6 * puff), R(6 + q * 3, 18 + 7 * puff)], .7, -.18, 'fire') for q in range(4)]
    else: d.bone(R(4, 8), R(12, 8), 7, 7.4, 'moss', amb=.02, add=-.12); [d.crease([R(0 + q * 5, 3), R(1 + q * 5, 14)], .7, -.2, 'moss') for q in range(4)]
    for k in range(3): row(d, R(-22 + k * 5, 4 - k * 6), R(4 + k * 1, 5 - k * 8), 6, 11 - k, lambda t: tilt + 2.62 + .1 * k, 2.4, 'rag' if k % 2 else 'cloak', .02 * k, .10, 5 + k)
    for x, l, a in ((-15, 17, -1.75), (-10, 23, -1.52), (-6, 14, -1.32), (-19, 11, -2.0)):            # reeds on its back
        p = R(x, -9); q = step(p, a + tilt, l); d.tube([p, (p + q) / 2 + v2(.8, 0), q], [.8, .7, .6], 'moss', amb=.2, add=.06, shade=.1); l > 15 and d.bone(step(q, a + tilt, -1), step(q, a + tilt, 4), 1.5, 1.3, 'wood', add=.04, shade=.1)
    if tongue:                                            # a rope of flesh with a hook of bone at the end
        p = R(12, 4); q = v2(X + 11 + tongue, Y - 12 + (0, 2)[i % 2]); mid = (p + q) / 2 + v2(0, (3, -5)[i % 2]); d.tube([p, (p + mid) / 2 + v2(0, 1.4), mid, (q + mid) / 2 + v2(0, (.8, -3)[i % 2]), q], [2.4, 1.9, 1.6, 1.5, 1.7], 'blood', amb=.2, add=.04); d.flat([q + v2(-1, -2.4), q + v2(5, -2), q + v2(8, 1), q + v2(4, 5), q + v2(4.4, 1.6), q + v2(-1, 2.2)], 'bone', 1.2, amb=.25)
    if jaw: d.flat([R(4, -1), R(24, 0), R(27, 3 + 16 * jaw), R(12, 6 + 14 * jaw), R(2, 6)], 'blood', 2.4, amb=-.02, add=-.20)
    J = lambda x, y: R(2, 4) + rot(v2(x, y), tilt + jaw * .86)                       # the lower and the upper half of a mouth as wide as the bird
    d.flat([J(-2, -1.6), J(12, -1.8), J(25, -2.6), J(26.4, -.2), J(20, 3.6), J(8, 5.4), J(-2, 4)], 'bone', 1.8, amb=.06, add=-.22); [d.crease([J(4 + q * 5, -1.4), J(4.4 + q * 5, 1.4)], .7, -.3, 'bone') for q in range(5)]
    d.bone(R(2, -7), R(10, -6), 9., 7.6, 'cloak', add=.02); d.flat([R(4, -8), R(14, -8.4), R(24, -5.6), R(30.5, -1), R(31.5, 5.4), R(28, 2.6), R(18, 2.4), R(6, 3.4), R(2, 1)], 'bone', 3., amb=.12, add=-.05); d.crease([R(8, 1), R(18, -.6), R(28, 1)], .8, -.2, 'bone'); d.crease([R(18, -4.6), R(21, -3.8)], .9, -.5, 'bone')
    row(d, R(3, -8), R(13, -8.4), 5, 6, lambda t: tilt - 2.5 + .3 * t, 1.5, 'cloak', .08, .15, 8)
    for x, y, s in ((13.4, -11.4, .86), (5.6, -12.4, 1.)):                           # eyes that stick out of the water first
        p = R(x, y); d.bone(p, p + v2(.6, .2), 5.2 * s, 4.8 * s, 'rag', add=.0)
        if lid > .5: hot(d, p + v2(1., -.3), p + v2(1.6, -.2), 3.3 * s, .72, 3.1 * s); d.crease([p + v2(1.5, -3.), p + v2(1.5, 2.8)], 1.1, -1.2, 'fire')
        else: d.crease([p + v2(-2.6, .8), p + v2(1, 1.6), p + v2(4.4, .6)], 1.2, .75 if lid else -.5)
        d.flat([p + v2(-5, -1.6), p + v2(-2, -5.6), p + v2(4, -5), p + v2(6, -1.8 + .6 * (lid < .5)), p + v2(1, -2.6)], 'cloak', 1.4, amb=.2, add=.04, shade=.2)
    z = d.done()
    if sink:                                              # everything below the water is not there, and the water itself is one bright line with rings
        z[Y - 1:] = -1; yy, xx = np.mgrid[0:110, 0:140]; K = KEYS.index('moss') * N; w = 34 if m == 'hide' else 37; q = np.abs(xx - (X + 1)) < w; z[(yy == Y - 1) & q] = K + 4; z[(yy == Y) & (np.abs(xx - (X + 1)) < w - 5)] = K + 2; z[(yy == Y - 1) & (np.abs(np.abs(xx - (X + 1)) - w * .72) < 3)] = K + 5
    return z
# THE STARE: a moth that wears the face of an owl on its wings. The lids open, and then one must not be near
def Gloommoth(m, i):
    d = Dots(84, 64); c = v2(42, 31); th = dict(fly=(-.42, -.02, .55, .18)[i % 4], stare=(-.10, -.18, -.24)[i % 3], burst=(-.1, .05)[i % 2], dive=.25, hit=.8)[m]; op = dict(stare=(.45, .8, 1.)[i % 3], burst=(1.15, .6)[i % 2]).get(m, .0 if m == 'hit' else .22); tl = dict(dive=.62, hit=-.5).get(m, 0.); c = c + v2(0, dict(fly=(1.4, 0, -1.6, -.4)[i % 4]).get(m, 0)); R = lambda x, y: c + rot(v2(x, y), tl); wide = dict(stare=1.08, burst=1.06, fly=(1, 1.04, .84, .98)[i % 4], hit=.7).get(m, 1.)
    eyes = []
    for s in (-1, 1):
        W = lambda x, y: R(s * (cos(th) * x * wide - sin(th) * y * .3), sin(th) * x + y)
        for k in range(5): a = 1.05 - .17 * k; q = W(3, 3); quill(d, q, tl + (a if s > 0 else pi - a) + th * .35 * s, 17 - 1.4 * k, 2.5, 'cloak', -.04 + .03 * (k % 2))
        d.flat([W(1, -3), W(8, -9), W(17, -13), W(25, -14.4), W(27.5, -11), W(26, -8.4), W(27.6, -5), W(24.6, -3), W(25.4, .6), W(21, 1.8), W(20, 5), W(14, 5), W(10, 7.6), W(4, 5)], 'rag', 3., amb=.12, add=-.02 if s < 0 else -.08)
        for x, y in ((25, -11), (25.4, -6), (23, -1), (17.6, 3.6)): d.crease([W(3, -2), W(x * .6, y * .72 - 1), W(x, y)], .7, -.16, 'rag')
        d.tube([W(1, -3), W(8, -9), W(17, -13), W(25.6, -13.8)], [1.6, 1.4, 1.1, .7], 'flesh', amb=.16, add=.08); e = W(15.4, -4.6); eyes.append(e)
        d.bone(e, e + v2(.2, 0), 6.1, 6.1, 'cloak', amb=.05, add=-.16, shade=.1); hot(d, e, e + v2(.2, 0), 5., .52 + .34 * op, 4.9); d.bone(e + v2(0, 0), e + v2(.1, 0), 1.7 if op > .6 else 1.2, 3.2 if op > .6 else 2., 'cloak', amb=-.3, add=-.6, shade=0)
        if op < .95: h = 10.4 * (1 - op); d.flat([e + v2(-5.8, -.6), e + v2(-4.6, -4.4), e + v2(0, -6.4), e + v2(4.6, -4.4), e + v2(5.8, -.6), e + v2(5., -4.6 + h * .92), e + v2(0, -4.6 + h), e + v2(-5., -4.6 + h * .92)], 'rag', 3., amb=.12, add=.06, shade=.3); d.crease([e + v2(-5, -4.8 + h * .92), e + v2(0, -4.9 + h), e + v2(5, -4.8 + h * .92)], .9, .3, 'rag')
    d.bone(R(0, -4), R(0, 9), 4.4, 2.6, 'cloak', add=.02); [row(d, R(-3.4, y), R(3.4, y), 4, 6.4, lambda t: tl + 2.0 - .9 * t, 1.5, 'rag' if y % 2 else 'cloak', .06, .1, int(y) + 5) for y in (9, 6, 2, -2)]
    h = R(0, -8.4)
    for s in (-1, 1):
        p = [h + rot(v2(s * x, y), tl) for x, y in ((1.4, -2), (4, -7), (8, -9.6), (12, -9))]; d.tube(p, [.8, .7, .6, .5], 'flesh', amb=.3, shade=0); [d.crease([p[k // 2], p[k // 2] + rot(v2(s * 2., -2.6), tl)], .6, .1) for k in range(2, 7)]; [quill(d, p[1] + (p[3] - p[1]) * t, tl + (-1.2 if s > 0 else -1.94), 3.4, .7, 'flesh', .1, shade=0) for t in (0., .3, .6, .9)]
    d.bone(h, h + v2(0, .8), 3.9, 3.3, 'bone', add=-.02); q = lambda x, y: h + rot(v2(x, y), tl); d.flat([q(-1.4, .8), q(1.4, .8), q(0, 5)], 'bone', 1, amb=.2, add=-.1)
    for s in (-1, 1): p = q(1.8 * s, -.2); d.bone(p, p + v2(.1, 0), 1.2, 1.2, 'cloak', amb=-.3, add=-.6, shade=0)
    z = d.done(); return z

SPIRES = dict(rag=C('090b13 151b28 243046 3a4b66 5f7693 9db4c8'), cloak=C('07080e 10141f 1b2333 2c384d 485a74 7a90a8'), stone=C('0f141e 1e2839 334259 52667f 7b93a8 c2d5df'), fire=C('10283c 1c5272 3690b4 74cbe2 bff1f8 ffffff'), flesh=C('1c0f0c 3c2413 68431c 9c6d2a cfa045 f1d486'))
ARCHIVE = dict(rag=C('0c0813 1a1128 2d1f45 463264 6b508a a186bb'), cloak=C('06040a 0e0a17 191228 291e3f 43335f 72598f'), fire=C('1c1030 3c2468 6a48a8 a27cdc d8bffa ffffff'), blood=C('200810 42101a 6c1c26 9c3034 c85a4c eea27c'), wood=C('0f0a0a 1f1512 3a281e 5c412c 8a6640 c09a60'))
LAKE = dict(iron=C('0a1118 172530 2a414f 486a78 82a6ac d6eae4'), rag=C('081310 12271f 20412f 386244 5f8b58 9fbd7c'), stone=C('16324a 28587a 4589a8 7dbccd bfe8ea ffffff'), fire=C('0e2a3a 1b5670 3492ac 6cc9da b6f0f2 ffffff'), cloak=C('070b12 0f1723 1a2838 2b4054 48647a 7d9cac'))
def wing(d, root, th, L, key='rag', add=0., n=6, m=5, w=2.6, bend=.35, spread=.72, bone='cloak'):    # an arm and what hangs from it; th < 0 up, th > 0 down, the feathers trail behind
    tr = np.sign(th) * pi * .95; el = step(root, th - np.sign(th) * -bend, L * .30); wr = step(el, th - np.sign(th) * bend, L * .28); A = lambda t: th + (tr - th) * t
    for k in range(m): t = (k + 1) / (m + 1); q = v2(*root) * t + wr * (1 - t); quill(d, q, A(spread + (.98 - spread) * t), L * (.40 - .08 * t), w, key, add - .05 + .04 * (k % 2))
    for k in range(n)[::-1]: t = k / (n - 1); quill(d, wr + (el - wr) * t * .3, A(t * spread), L * (.60 - .20 * t), w * (.8 + .2 * t), key, add + .04 * (k % 2))
    d.tube([root, el, wr, step(wr, th, L * .08)], [w * 1.1, w * .95, w * .75, w * .4], bone, add=add + .06, shade=.1); return wr

# THE RED THREAD: a kite that somebody flew once; the string is still in its tail
def GaleKite(m, i):
    d = Dots(104, 92); c = v2(50, 48); th, far, tl, neck, talon, jaw = -2.3, -1.5, .06, .15, 0., .05
    if m == 'glide': th, far = ((-2.35, -1.35), (-2.75, -1.0), (2.45, 1.0), (2.0, 1.2), (2.6, .75), (-2.8, -1.05))[i % 6]; c = c + v2(0, (1, 0, -1, -1.6, -1, .4)[i % 6])
    elif m == 'call': tl = (-.62, -.72)[i % 2]; th, far = ((-2.15, -1.25), (-1.95, -1.05))[i % 2]; neck = -.35; jaw = (.35, .7)[i % 2]; talon = .5
    elif m == 'swoop': th, far = ((-2.72, -2.3), (-2.85, -2.45))[i % 2]; tl = .22; talon = 1.; jaw = .3
    elif m == 'tired': th, far = ((-2.6, -1.2), (1.75, 1.25), (1.45, 1.05), (2.4, .8))[i % 4]; tl = .12; neck = .5; c = c + v2(0, (0, 1, 2, 1)[i % 4])
    R = lambda x, y: c + rot(v2(x, y), tl)
    for q, l in ((.10, 27), (-.06, 31)): p0 = R(-14, 1 + 8 * q); d.tube([step(p0, tl + pi + q * 2 + .22 * sin(k * 1.5 + i * 1.3 + q * 9), l * k / 5) for k in range(6)], [1., .9, .8, .8, .7, .5], 'blood', amb=.3, shade=0)
    wing(d, R(5, -2), far, 38, 'cloak', -.10)
    row(d, R(-9, -2), R(-10, 3), 6, lambda t: 21 - 4 * abs(t - .5), lambda t: tl + pi + .24 - .5 * t, 2., 'cloak', .0)
    if talon: [(d.bone(R(2 + o, 4), R(7 + o, 9), 2.8, 1.8, 'rag', add=a), d.bone(R(7 + o, 9), R(10 + o + 3 * talon, 13), 1.3, 1.1, 'flesh', add=a), [d.bone(R(10 + o + 3 * talon, 13), R(10 + o + 3 * talon, 13) + rot(v2(4.6, q), tl), 1.1, .5, 'flesh', add=a + .05) for q in (-1.4, 1, 3.4)]) for o, a in ((3, -.12), (-1, .02))]
    d.bone(R(-9, 0), R(7, 0), 4.6, 6.2, 'rag', add=-.02); row(d, R(-7, 1), R(8, 3), 6, 7, tl + 2.75, 1.8, 'rag', .03, .1, 4)
    h = R(17, -5 + neck * 6); d.bone(R(8, -1), h, 5., 3.4, 'cloak', add=.02, shade=.1); [quill(d, h + rot(v2(-1 - k * 1.8, -2.2), tl), tl - 2.3 - .22 * k + neck * .3, 7.5 - k, 1.5, 'blood', .06) for k in range(3)]; skull(d, h, tl + neck * .5, .86, jaw, .9, .42, ek='blood', eye=4)
    wing(d, R(3, -2), th, 40, 'rag', .0); return d.done()
# THE SAINT: one of the statues of the bridge. The others stay where they are
def StoneSentinel(m, i):
    d = Dots(104, 84); X, Y = 46, 78; aw = dict(sleep=0., wake=(.0, .5, 1.)[i % 3]).get(m, 1.); op = dict(open=(.55, 1.)[i % 2]).get(m, .0); lean = dict(throw=(5, 6)[i % 2], stamp=(5, 7)[i % 2], lift=(2, 0, -2)[i % 3], wake=(0, 0, 1)[i % 3], **{'raise': (-1, -2)[i % 2]}).get(m, 0); dn = dict(sleep=5, wake=(5, 2.4, 0)[i % 3], stamp=(3, 5)[i % 2], throw=1, open=(1, 2)[i % 2]).get(m, .5 * (1 + sin(i * pi / 2)) if m == 'idle' else 0); K = 'stone'
    hip = v2(X, Y - 17 + dn); c = v2(X + lean * .6, Y - 33 + dn); nk = v2(X + 1 + lean, Y - 45 + dn)
    N_ = dict(sleep=(1.42, 1.62), idle=(1.32, 1.36), wake=((1.42, 1.62), (1.38, 1.5), (.75, .62))[i % 3], lift=((.95, .55), (-.45, -.85), (-1.15, -1.5))[i % 3], throw=((.12, -.05), (.95, 1.25))[i % 2], open=((1.0, .9), (.85, .5))[i % 2], stamp=((1.05, 1.5), (1.2, 1.6))[i % 2], **{'raise': ((-.75, -1.15), (-1.2, -1.6))[i % 2]})[m]; F_ = dict(lift=((1.6, 1.2), (-2.6, -2.2), (-2.05, -1.8))[i % 3], open=((1.9, 2.1), (2.35, 2.5))[i % 2], **{'raise': ((-2.35, -2.0), (-2.0, -1.7))[i % 2]}).get(m, (1.75, 1.6))
    def arm(o, A, add):
        e = step(o, A[0], 13); h = step(e, A[1], 11); d.bone(o, e, 5., 4., K, add=add); d.flat([e + rot(v2(x, y), A[1]) for x, y in ((-3, -4.4), (7, -4.8), (8.6, 0), (7, 4.8), (-3, 4.4))], K, 2.4, amb=.10, add=add); d.flat([h + rot(v2(x, y), A[1]) for x, y in ((-3, -5), (4, -6), (8.4, -2.6), (8.6, 3), (4, 6), (-3, 5))], K, 3., amb=.12, add=add + .03); [d.crease([h + rot(v2(4, y), A[1]), h + rot(v2(8.4, y * .8), A[1])], .7, -.3) for y in (-2, 1.6)]
    arm(c + v2(-10, -8), F_, -.22)
    row(d, c + v2(-9, -10), c + v2(-14, 12), 6, lambda t: 13 + 5 * t, lambda t: 2.2 - .35 * t, 3.4, K, -.16, .04, 3)            # the folded wing, cut in slabs
    for s, a in ((-1, -.12), (1, .02)): f = v2(X + s * 7, Y); d.flat([hip + v2(s * 6 - 5, -2), hip + v2(s * 6 + 5, -2), f + v2(6, -5), f + v2(-6, -5)], K, 3., amb=.06, add=a - .1); d.flat([f + v2(-7, -6), f + v2(6, -6), f + v2(9, -2), f + v2(9, 0), f + v2(-7.6, 0)], K, 2., amb=.12, add=a); [d.crease([f + v2(q, -4), f + v2(q + 1.6, 0)], .7, -.3) for q in (0, 4)]
    B = lambda x, y: c + v2(x + lean * .4 * (-y / 14), y); d.flat([B(-12, -11), B(-6, -15), B(8, -15), B(13.4, -9), B(14, 4), B(10, 16), B(-9, 17), B(-13.4, 6)], K, 7., amb=.06, add=-.05)
    if op or aw > .4:                                     # the chest is a door; a cold light lives behind it
        o = 1.4 + 6.4 * op; q = B(2, 0); hot(d, q + v2(0, -5.6), q + v2(0, 6.4), o * .8 + .2, .35 + .5 * op + .2 * aw)
        if op: hot(d, q, q + v2(0, .4), 3.6 * op + 1, .72 + .3 * op); [d.flat([q + v2(s * (o + .4), -10), q + v2(s * (o + 5.6), -8), q + v2(s * (o + 6.4), 7), q + v2(s * (o + .6), 10)], K, 1.8, amb=.16, add=.02 + .06 * (s < 0)) for s in (-1, 1)]
    for p in ([B(-9, -6), B(-4, -2), B(-7, 4), B(-3, 9)], [B(8, -11), B(10, -5), B(8.4, -1)]): d.crease(p, .8, -.34); d.crease([q + v2(.8, .6) for q in p], .5, .2)
    row(d, c + v2(-9, 12), c + v2(10, 11), 6, 7, pi / 2, 2.6, K, -.02, .04, 6); row(d, nk + v2(-10, 1), nk + v2(9, 1), 6, 7.5, lambda t: 2.0 - .85 * t, 2.7, K, .05, .05, 5)
    ha = dict(sleep=.42, wake=(.42, .25, -.12)[i % 3], stamp=.25, throw=(.05, .25)[i % 2], lift=(.1, -.1, -.2)[i % 3], **{'raise': -.15}).get(m, .02); h = nk + v2(2, -7); R = lambda x, y: h + rot(v2(x, y), ha)
    [d.flat([R(-4 + q, -4), R(-6.6 + q * 1.3, -14.5 + abs(q - 2)), R(1 + q, -5.4)], K, 1.6, amb=.14, add=-.1 if q else .0) for q in (4, 0)]; d.flat([R(-7, -4), R(-2, -7.6), R(5, -7), R(8.4, -3.4), R(8.6, 2), R(5, 6), R(-4, 6.4), R(-7.6, 2)], K, 4., amb=.10, add=.02); d.flat([R(6, -3.4), R(11, -1.4), R(16.6, 4.6), R(11, 3.6), R(6, 3.4)], K, 1.8, amb=.16, add=.04, shade=.2); d.flat([R(-1, -4.6), R(8.6, -3.2), R(8, -1.6), R(0, -2.4)], K, 1, amb=.25, add=.05, shade=.3); d.crease([R(1.6, -1), R(5.4, -.4)], 1.5, -.8)
    if aw > .3: a_, b_ = R(2.6, -.8), R(4.4, -.5); d.dot(a_[0], a_[1], 'fire', 4 if aw > .8 else 2); d.dot(a_[0] + 1, a_[1], 'fire', 5 if aw > .8 else 3); aw > .8 and d.dot(b_[0] + 1, b_[1], 'fire', 3)
    arm(c + v2(9, -8), N_, .04); return d.done()
# THE CLERK: it wears what it has read, and it corrects with a pen as long as itself
def Archivist(m, i):
    d = Dots(110, 92); X, Y = 40, 84; w = 2 * pi * i / 4; lean = dict(strike=(8, 13)[i % 2], spent=9, raise_=(-1, -4)[i % 2]).get('raise_' if m == 'raise' else m, .5 * sin(w)); hunch = dict(spent=(7, 8, 8.6, 8)[i % 4], strike=(3, 6)[i % 2]).get(m, .8 * (1 + sin(w)) * .5); st = 3.4 * sin(w) if m == 'walk' else 0; bob = 1. * abs(cos(w)) if m == 'walk' else 0
    hip = v2(X, Y - 17 - bob); sh = v2(X + 1 + lean, Y - 37 + hunch - bob)
    for s, a in ((-1, -.12), (1, 0)): f = v2(X + s * 2.6 + st * s, Y - max(0, s * cos(w)) * 2 * (m == 'walk')); d.bone(hip + v2(s * 2, 6), f, 1.6, 1.1, 'flesh', add=a); [d.bone(f, f + v2(q, -.1), 1., .5, 'flesh', add=a) for q in (-3, 4.6)]
    A = dict(idle=(1.05, .35), walk=(1.05, .4), read=(.75, -.25), spent=(1.1, .5), strike=((.35, .1), (.75, .5))[i % 2], raise_=((-.9, -1.3), (-1.5, -1.95))[i % 2])['raise_' if m == 'raise' else m]; so = sh + v2(3, 4); el = step(so, A[0], 11); hd = step(el, A[1], 9)
    sa = dict(idle=-1.50, walk=-1.36, spent=-1.02, strike=(-.30, .42)[i % 2], raise_=(-1.75, -2.45)[i % 2]).get('raise_' if m == 'raise' else m); up = dict(strike=30, raise_=22).get('raise_' if m == 'raise' else m, 30)
    def pen():                                            # a feather above, a nib of bone below; or the other way round when it strikes
        if sa is None: return
        q = v2(cos(sa), sin(sa)); n = v2(-q[1], q[0]); lo = min(26., (Y - .5 - hd[1]) / max(.05, -q[1])) if q[1] < -.2 else 14; hi = 26. if m in ('strike', 'raise') else 20. if m == 'spent' else 31.; a_, b_ = hd - q * lo, hd + q * hi; d.bone(a_, b_, .9, 1.1, 'wood', amb=.2, add=.05); T = lambda x, y: b_ + q * x + n * y
        d.flat([T(-3, -2.2), T(3, -3.4), T(9, -1.4), T(13.5, 0), T(9, 1.4), T(3, 3.4), T(-3, 2.2)], 'bone', 1.4, amb=.16, add=-.02); d.crease([T(1, 0), T(12, 0)], .8, -.6, 'bone'); d.bone(T(-4, 0), T(-2.4, 0), 2., 2., 'blood', add=.1); [quill(d, a_ + q * k * 2.4, sa + pi + s * .55, 8 - k * .6, 1.2, 'rag', .06) for k in range(1, 4) for s in (-1, 1)] if m in ('strike', 'raise') else None
    if m != 'strike': pen()
    LT = lambda t: hip + (sh - hip) * t                    # the coat: dark feathers with written strips between them, long to the ground
    d.flat([sh + v2(-7, 0), sh + v2(6, 0), hip + v2(9 + lean * .2, 4), hip + v2(9.4, 13), hip + v2(-9.4, 13), hip + v2(-9, 2)], 'cloak', 5., amb=.06, add=-.06)
    for q, (y, n, l) in enumerate(((.05, 7, 12.6), (.38, 6, 13), (.72, 6, 12))):
        a_, b_ = LT(y) + v2(-8 + q, 0), LT(y) + v2(8 - q, 0); row(d, a_, b_, n, l, lambda t: 1.86 - .55 * t - lean * .012, 2.2, 'rag' if q != 1 else 'cloak', .02 * q, .07, 11 + q)
        for k in range(2): p = a_ + (b_ - a_) * ((k + .55) / 2 - .06 * q); z = .10 * sin(w + k * 2 + q); d.flat([p + v2(-1.7, 0), p + v2(1.7, 0), p + v2(1.9 + z * 12, 9.6), p + v2(.2 + z * 12, 8.6), p + v2(-1.6 + z * 12, 10)], 'bone', 1., amb=.14, add=-.16); [d.crease([p + v2(-1, y_), p + v2(1.2, y_)], .5, -.32, 'bone') for y_ in (2.4, 4.4, 6.4)]
    row(d, sh + v2(-8, 1), sh + v2(7, 1), 7, 6.6, lambda t: 2.35 - 1.5 * t, 1.7, 'bone', -.10, .08, 7)
    ha = dict(read=.62, spent=.95, strike=(.25, .55)[i % 2]).get(m, .16 + .04 * sin(w)); n1 = sh + v2(-3.4 + (3 if m == 'spent' else 0), -6.5 + (3 if m == 'spent' else 0)); h = n1 + v2(6 + (3 if m in ('strike', 'spent') else 0), -8.4 + (5.4 if m == 'spent' else 2. if m == 'read' else 0)); d.tube([sh + v2(0, 1), sh + v2(-2.6, -2.6), n1, n1 + v2(1, -4.6), h], [4., 3.1, 2.4, 2.3, 2.6], 'flesh', add=-.06)
    R = lambda x, y: h + rot(v2(x, y), ha); d.bone(R(-1.4, -.4), R(2, -.2), 4.2, 3.4, 'bone', add=-.03); bk = [R(2, -2.6), R(8, -2.6), R(15, -.4), R(20.6, 4.6), R(22, 8.), R(16.6, 4.), R(9, 1.6), R(2, 2.4)]; d.flat(bk, 'bone', 1.7, amb=.12, add=-.06, shade=.1); d.crease([R(4, .3), R(10, .4), R(17, 3.6)], .7, -.34, 'bone'); [quill(d, R(-3 - k, -2.6 + k), ha + 2.9 + .28 * k, 7 - k, 1.2, 'cloak', .06) for k in range(3)]
    d.bone(R(1.2, -1), R(2, -.9), 2.2, 2., 'iron', add=.05, shade=.1); hot(d, R(1.6, -1), R(1.8, -1), 1.4, .95 if m in ('read', 'raise') else .7)            # an eyeglass with a light in it
    if m == 'read': q = hd + v2(5, -1.5 + (i % 2)); [d.flat([q, q + v2(s * 7.4, -2.6 - (s > 0)), q + v2(s * 7.8, 5.4 - (s > 0)), q + v2(0, 8)], 'bone', 1.6, amb=.12, add=-.06 if s > 0 else .02) for s in (-1, 1)]; [d.crease([q + v2(s * 2, 1 + k * 1.9 - .4), q + v2(s * 6, -.6 + k * 1.9)], .5, -.35, 'bone') for s in (-1, 1) for k in range(3)]; d.crease([q, q + v2(0, 8)], .8, -.5); hot(d, q + v2(-1, -6 - (i % 2)), q + v2(-.8, -6 - (i % 2)), 1., .9); hot(d, q + v2(4, -9 + (i % 2)), q + v2(4.2, -9 + (i % 2)), .8, .75)
    if m == 'strike': pen()
    d.bone(so, el, 3.2, 2.3, 'rag', add=.05); d.bone(el, hd, 2.2, 1.6, 'rag', add=.05); [d.bone(hd, hd + rot(v2(3.4, o), A[1]), 1., .6, 'flesh', add=.08) for o in (-1.5, .2, 1.8)]; return d.done()
# THE SPILT WORD: ink that remembers having had a face
def InkWraith(m, i):
    d = Dots(76, 84); X, Y = 38, 78; hgt, arms, mask = dict(puddle=(0, 0, 0), gather=((2, 0, 0), (7, 0, 0), (14, 0, .7))[i % 3], rise=((29, .75, 1), (36, 1.35, 1))[i % 2], stand=((33, .15, 1), (32.4, .22, 1), (31.6, .3, 1), (32.4, .22, 1))[i % 4], sink=((22, 0, 1), (10, 0, 0), (0, 0, 0))[i % 3])[m]; w = i * pi / 2; pw = 18 + 1.6 * sin(w) - (3 if hgt > 20 else 0) + (2 if m == 'sink' else 0)
    d.flat([(X - pw, Y - .6), (X - pw * .7, Y - 2.4), (X, Y - 3.2), (X + pw * .72, Y - 2.4), (X + pw, Y - .6), (X + pw * .6, Y + .6), (X - pw * .6, Y + .6)], 'cloak', 1.4, amb=.12, add=.0); [d.bone((X + q * pw * 1.22, Y - .6), (X + q * pw * 1.22 + 1.6, Y - .6), 1.3, 1., 'cloak', add=.05) for q in (-1, 1)]
    if hgt > 0:
        b = 12 - .12 * hgt; t = v2(X + 1 + .6 * sin(w), Y - hgt); lo = lambda s: v2(X + s * b, Y - 1)
        if arms:
            for s, a in ((-1, -.12), (1, .0)):
                up = arms; o = t + v2(s * 5.4, 9); e = o + v2(s * (7.4 - 1.5 * up), 2 - 13 * up if up > .5 else 3); h = e + (v2(s * (-2 if up > 1 else 1.4), -15 * up - 5) if up > .5 else v2(s * 1.2, 10 - 14 * up)); dn = 1 if up > .5 else -1; d.tube([o, (o + e) / 2 + v2(s * 1.6, 1.5), e, (e + h) / 2 + v2(s * 1.4, 0), h], [3., 2.4, 2., 1.7, 1.6], 'cloak', amb=.16, add=a + .04); [d.tube([h, h + v2(q * 2.2, -3.6 * dn), h + v2(q * 2.6 - s * .6, -7.4 * dn)], [1.1, .8, .4], 'cloak', amb=.3, add=a + .1, shade=.1) for q in (-1.1, 0, 1.1)]
        d.flat([lo(-1), t + v2(-6.6, hgt * .42), t + v2(-6, 6), t + v2(-3.6, -1), t + v2(2, -2.4), t + v2(6.4, 1.4), t + v2(7, 8), t + v2(7, hgt * .45), lo(1)], 'cloak', 6., amb=.10, add=-.04)
        for q in range(4): x = -5 + q * 3.6; d.crease([t + v2(x, 9), (t[0] + x * 1.4, (t[1] + Y) / 2), (X + x * 1.9, Y - 2)], .9, .16 if q % 2 else -.12)
        for q, l in ((-4.4, 3.4), (1, 5.4), (5, 3.)): z = v2(X + q * 1.9, Y - 2.); d.bone(z + v2(0, -l), z, 1.2, 1.9, 'cloak', amb=.2, add=.06, shade=.1)
        if mask > .5:                                     # the face floats on it: bone, cracked, and the ink looks through
            f = t + v2(2.6, 5.6 + (3 if hgt < 20 else 0)); a = -.18 if m == 'rise' else .12; R = lambda x, y: f + rot(v2(x, y), a); d.flat([R(-5, -4), R(-1, -6), R(3.4, -4.6), R(6.6, -1.4), R(11.4, 4.4), R(6.6, 3.4), R(3.4, 6.4), R(-2, 6.8), R(-5, 2.6)], 'bone', 2.6, amb=.12, add=-.03); d.crease([R(-1, -6), R(.4, -3), R(-1.4, -.6)], .7, -.4, 'bone'); [d.bone(R(x, -.4), R(x + .8, -.2), 1.9, 1.6, 'cloak', amb=-.3, add=-.5, shade=0) for x in (-1.8, 3.2)]; [d.dot(*(R(x + .8, .2)), 'fire', 3 if m != 'rise' else 5) for x in (-1.8, 3.2)]; d.tube([R(-1.4, 1.4), R(-1.6, 4), R(-1.2, 7.4)], [.8, .7, .5], 'cloak', amb=0, shade=0)
    else: [(d.dot(X + q, Y - 2.4, 'fire', 4), d.dot(X + q + 1, Y - 2.4, 'fire', 3)) for q in ((-5, 3) if i % 4 != 3 else (-4, 4))]
    return d.done()
# THE LONG NEEDLE: a crane blown out of glass; one sees the red thread through its throat
def GlassCrane(m, i):
    d = Dots(120, 84); X, Y = 34, 70; w = 2 * pi * i / 4; K = 'stone'; lift = dict(hop=(5, 9)[i % 2]).get(m, 0); bob = .7 * sin(w) if m == 'idle' else 0
    b = v2(X + dict(draw=(-2, -4)[i % 2], stab=(3, 4)[i % 2], stuck=3).get(m, 0), Y - 25 - lift + bob + dict(stab=1, stuck=2, draw=1).get(m, 0)); st = lambda s: (5 * s * sin(w), max(0, s * cos(w)) * 5) if m == 'walk' else ((1 - 3 * s, 0) if m == 'hop' else (0, 0))
    for s, a in ((-1, -.14), (1, .0)):
        dx, up = st(s); h = b + v2(s * 1.6 - 1, 5); f = v2(X + s * 2.4 + dx + (3 if m in ('stab', 'stuck') and s > 0 else 0), Y - up - (lift - 2 if lift else 0)); k = (h + f) / 2 + v2(-2.4, -.5); d.tube([h, k], [1.5, 1.2], K, amb=.12, add=a); d.tube([k, f], [1.1, .9], K, amb=.12, add=a); d.bone(k, k + v2(.1, 0), 1.6, 1.6, K, add=a + .1); [d.bone(f, f + v2(q, .2), .8, .4, K, add=a + .05) for q in (-3, 4.4)]
    wg = dict(hop=(.5, 1.1)[i % 2], draw=(.2, .35)[i % 2]).get(m, 0.)
    P = lambda x, y: b + v2(x, y); tail = [(-18, -3), (-19, 1), (-16, 4)]; [d.flat([P(-4, -3 + k), P(*tail[k]), P(-4, 2 + k * 1.4)], K, 1.2, amb=.10, add=(-.14, .06, -.05)[k]) for k in range(3)]
    d.flat([P(-9, -1), P(-2, -6), P(6, -6.4), P(3, 1)], K, 1.4, amb=.2, add=.08); d.flat([P(-9, -1), P(3, 1), P(-1, 7)], K, 1.2, amb=.05, add=-.12); d.flat([P(6, -6.4), P(9.6, -1), P(6, 5), P(3, 1)], K, 1.2, amb=.10, add=.0); d.flat([P(3, 1), P(6, 5), P(-1, 7)], K, 1., amb=.0, add=-.2)
    for k in range(4): a_ = pi - .12 + .16 * k + wg * (1.1 - .1 * k); quill(d, P(3 - k * 2.2, -4 + k * .6), a_, 17 - 2 * k, 2.4, K, (.10, -.06, .05, -.1)[k])
    n0 = b + v2(6, -4)
    if m in ('idle', 'walk', 'hop'): pts = [n0, n0 + v2(4, -5), n0 + v2(2.4, -12), n0 + v2(-.6, -17), n0 + v2(1.6, -22.4)]; ha = .04 + .05 * sin(w)
    elif m == 'draw': pts = [n0, n0 + v2(5, -5), n0 + v2(3, -11.6), n0 + v2(-6, -13), n0 + v2(*((-14, -14), (-19, -9))[i % 2])]; ha = (.12, .22)[i % 2]
    elif m == 'stab': e = ((45, -1), (51, 9))[i % 2]; pts = [n0, n0 + v2(12, -2.4), n0 + v2(24, -2), n0 + v2(e[0] * .76, e[1] * .5), n0 + v2(*e)]; ha = (.22, .34)[i % 2]
    else: pts = [n0, n0 + v2(12, -1.6), n0 + v2(24, 1.5 + (i % 2)), n0 + v2(36, 8 + (i % 2)), n0 + v2(45, 16.4)]; ha = .62
    d.tube(pts, [3.1, 2.5, 2.1, 1.9, 2.], K, amb=.14, add=.02); d.tube(pts, [.9] * 5, 'blood', amb=.3, add=.12, shade=0)
    for a_, b_ in zip(pts[:-1], pts[1:]): q = (a_ + b_) / 2; u = (b_ - a_) / (np.hypot(*(b_ - a_)) + 1e-6); n = v2(-u[1], u[0]); d.crease([q - n * 3, q + n * 3], .7, .4, K)
    h = pts[-1]; R = lambda x, y: h + rot(v2(x, y), ha); [d.flat([R(-1, -2), R(-8 - k, -4.4 + 2.2 * k), R(-1, .4)], 'blood', 1., amb=.25, add=-.06 * k) for k in range(2)]; d.flat([R(-3, 0), R(-1, -3.2), R(3, -2.8), R(5, 0), R(2, 2.8), R(-2, 2.4)], K, 1.8, amb=.14, add=.06); L = 19. if m in ('stab', 'stuck') else 17.
    d.flat([R(3, -2), R(10, -1.2), R(L + 3, .7), R(10, .5), R(3.4, .4)], 'bone', 1., amb=.32, add=.06, shade=.1); d.flat([R(3.4, .6), R(10, .8), R(L + 1, 1.2), R(9, 2.), R(3, 2)], 'bone', 1., amb=.1, add=-.16, shade=0); e = R(1.6, -.8); d.dot(e[0], e[1], 'blood', 4); d.dot(e[0] - 1, e[1], 'cloak', 0)
    return d.done()
# THE OATH: it went into the lake in its armour and came out with the lake still in it
def DrownedKnight(m, i):
    d = Dots(130, 92); X, Y = 44, 82; w = 2 * pi * i / 4; sq = dict(turn=(.7, .34)[i % 2]).get(m, 1.); lean = dict(draw=(-3, -6)[i % 2], charge=(9, 10)[i % 2], spent=(9, 9.6, 10, 9.6)[i % 4]).get(m, 0); dn = dict(charge=(2, 3)[i % 2], spent=(6, 6.6, 7, 6.6)[i % 4], draw=(1, 2)[i % 2]).get(m, 0) - (abs(cos(w)) if m == 'walk' else 0); s_ = lambda x, y: v2(X + x * sq, Y + y)
    hip = s_(lean * .2, -19 + dn); sh = s_(lean, -37 + dn); T = lambda t, x, y=0: hip + (sh - hip) * t + v2(x * sq, y)
    for s, a in ((-1, -.14), (1, 0)):
        dx, up = (6 * s * sin(w), max(0, s * cos(w)) * 4) if m == 'walk' else ((s * 9, (3, 0)[i % 2] if s > 0 else 0) if m == 'charge' else (s * (6 if m in ('draw', 'spent') else 2.6), 0)); f = s_(dx + 1, -up); h = hip + v2(s * 3 * sq, 1); k, an = reach(h, f + v2(-2, -3), 9.4, 9.4, 1); d.bone(h, k, 4.4, 3.4, 'iron', add=a - .06); d.bone(k, an, 3.2, 2.5, 'iron', add=a); d.bone(k, k + v2(.4, 0), 3.4, 3.2, 'iron', add=a + .08); d.flat([an + v2(-3 * sq, -2), an + v2(3 * sq, -2.4), f + v2(6 * sq, -1.4), f + v2(6.6 * sq, 0), f + v2(-4 * sq, 0)], 'iron', 1.4, amb=.14, add=a)
    for k in range(6): t = k / 5; a_ = 2.0 - .28 * t + (.5 if m == 'charge' else 0) + .08 * sin(w + k); p = T(1, -7 + t * 4, 1 + 1.4 * k); q = step(p, a_, (30 - 3 * k) * (1 if sq == 1 else .9)); q[1] = min(q[1], Y); d.tube([p, (p + q) / 2 + v2(-1.6 * sq * sin(w + k), 0), q], [2.6, 2.2, .9], 'rag', amb=.10, add=-.06 + .06 * (k % 2), shade=.16)     # weed for a cloak
    la = dict(walk=-.20, turn=-.20, draw=(-.18, -.10)[i % 2], charge=(.03, .05)[i % 2], spent=1.0)[m]; hd = T(.55, 3 + dict(draw=(-9, -15)[i % 2], charge=9).get(m, 0), 2); q_ = v2(cos(la) * sq, sin(la)); q_ = q_ / np.hypot(*q_) if sq > .6 else q_; n_ = v2(-q_[1], q_[0]); L1 = dict(charge=36, draw=35, spent=22, walk=36, turn=24 * sq + 4)[m]
    def lance(): d.bone(hd - q_ * (15 if m != 'spent' else 9), hd + q_ * 8, 1.1, 1.4, 'wood', amb=.14, add=.0); d.bone(hd + q_ * 7, hd + q_ * (L1 - 9), 2.3, 1.4, 'iron', amb=.18, add=.10); P = lambda x, y: hd + q_ * (L1 - 10 + x) + n_ * y; d.flat([P(0, -2.8), P(5, -2), P(12, 0), P(5, 2), P(0, 2.8), P(1.6, 0)], 'bone' if m == 'charge' else 'iron', 1.2, amb=.24, add=.06); d.flat([hd + q_ * 5.6 + n_ * 4, hd + q_ * 5.6 - n_ * 4, hd + q_ * 9 - n_ * 1.6, hd + q_ * 9 + n_ * 1.6], 'iron', 1.2, amb=.12); [d.tube([hd + q_ * z, hd + q_ * z + v2(-.6, 4 + z % 3)], [.8, .4], 'rag', amb=.2) for z in (12, 17, 21)]
    lance()
    d.bone(hip, sh, 6.6 * sq + 1, 8.6 * sq + 1, 'iron', add=-.06); [d.crease([T(t, -8), T(t, 0, 1.6), T(t, 9)], .8, -.24, 'iron') for t in (.2, .42, .64)]; d.crease([T(.1, 3), T(.95, 5)], .7, .2, 'iron'); row(d, hip + v2(-6 * sq, 0), hip + v2(7 * sq, 0), 5, 8.6, lambda t: 1.75 - .35 * t, 2. * (.5 + .5 * sq), 'iron', -.02, .05, 3); d.bone(T(1, -7, 2), T(1, -6, 3), 4.6 * (.4 + .6 * sq), 4.2 * (.4 + .6 * sq), 'iron', add=.03)
    ha = dict(spent=.55, charge=.22, draw=(-.02, -.08)[i % 2]).get(m, .04); h = T(1, 2 + (2 if m == 'spent' else 0), -8.6 + (2 if m == 'spent' else 0)); R = lambda x, y: h + rot(v2(x * sq, y), ha)
    for k in range(4): p = R(-3 + 1.2 * k, -6.4); q = R(-11 + 1.4 * k - 2 * k, -11.5 + 2.4 * k); d.tube([p, (p + q) / 2 + v2(0, -2.6), q, q + v2(-2.4 * sq, 5 - k)], [1.6, 1.4, 1.1, .5], 'rag', amb=.16, add=.04 * (k % 2), shade=.14)
    d.bone(R(-1, .4), R(1.6, -.2), 6.3 * (.45 + .55 * sq), 5.6 * (.45 + .55 * sq), 'iron', add=.0); d.flat([R(1, -4.6), R(8, -3.2), R(20., 2.6), R(9, 3.8), R(2.6, 5.4)], 'iron', 2., amb=.12, add=.0, shade=.18); d.crease([R(2, 1.4), R(9, 1.4), R(16, 1.9)], .8, -.36, 'iron'); d.crease([R(1.4, -2.), R(7.4, -1.1)], 1.6, -.9)
    if m != 'spent': [d.dot(*(R(x, -1.7)), 'fire', v) for x, v in ((3., 4), (4.2, 5), (5.4, 3))]
    else: d.dot(*R(4, -1.5), 'fire', 2)
    [d.tube([R(x, 4), R(x - .4, 7 + 2 * ((i + k) % 2))], [.9, .5], 'fire', amb=.2, shade=0) for k, x in enumerate((4., 8.))] if m in ('walk', 'spent') else None             # water runs out of the visor
    c = T(.5, 9 + dict(draw=(1, 0)[i % 2], charge=1, spent=-19).get(m, 0), 3 + (2 if m == 'spent' else 0)); a = dict(spent=.35, charge=.10).get(m, .04); S_ = lambda x, y: c + rot(v2(x * (.3 + .7 * sq), y), a)     # a shield that is taller than his heart
    d.flat([S_(-7.6, -12), S_(0, -14.4), S_(7.6, -12), S_(8, 0), S_(4.6, 9), S_(0, 14.6), S_(-4.6, 9), S_(-8, 0)], 'iron', 3.4, amb=.08, add=-.10, shade=.34); d.flat([S_(-5.4, -9.6), S_(0, -11.6), S_(5.4, -9.6), S_(5.6, 0), S_(3, 7), S_(0, 11), S_(-3, 7), S_(-5.6, 0)], 'cloak', 2., amb=.10, add=.0, shade=.1); d.flat([S_(0, -8), S_(2.6, -2), S_(1.4, 1), S_(2.4, 4), S_(0, 8), S_(-2.4, 4), S_(-1.4, 1), S_(-2.6, -2)], 'fire', 1., amb=-.05 if m == 'spent' else .16, add=-.02, shade=0); d.crease([S_(-6, 4), S_(-3, 1), S_(-4, -3)], .7, -.4); [d.bone(S_(x, y), S_(x + .3, y), 1.2, 1.1, 'bone', add=-.16) for x, y in ((-6, 7), (-4.6, 9.4), (6, -8))]
    return d.done()

HOLLOW = dict(cloak=C('07070d 0f1019 1b1d2b 2c3145 47506a 7885a0'), rag=C('0c0c14 191a28 2a2d40 414860 626e8a 95a5bd'), fire=C('2a080c 5e1014 a81e1c e23c28 ff7a4a ffd0a0'))
CARRION = dict(rag=C('0e0a10 1e161f 352831 513f48 75606a a28d92'), flesh=C('1c0d12 3c1d22 6a3638 9a5a52 c4877a e8b8a4'), cloak=C('08070c 121018 201d28 332f3c 504b5a 7d7888'))
WITCH = dict(rag=C('0a0814 171227 2a2144 403462 5f528a 9186bc'), cloak=C('06050c 0e0b18 1a152a 2b2442 453b63 73689a'), fire=C('22143e 47307e 7c5cc4 b394ee e2d2ff ffffff'), wood=C('0f0b10 1f161a 382a2c 5a4440 846a5c b89a80'))
# THE NEEDLE: nothing but bristles and a beak. It stands them all up before it stabs
def Kiwi(m, i):
    d = Dots(72, 48); X, Y = 34, 40; w = 2 * pi * i / 6; br, x, tl, bk = dict(walk=(.0, 0, .04 * sin(w), .52), warn=((.4, -2, -.10, .62), (.85, -4, -.22, .72), (1., -5, -.26, .74))[i % 3], stab=((.15, 7, .10, .02), (.1, 8, .12, .06), (.0, 3, .05, .36))[i % 3])[m]; bob = 1.2 * abs(sin(w)) if m == 'walk' else (2 if m == 'warn' else 1)
    c = v2(X - 3 + x, Y - 14 - bob + (3.4 if m == 'warn' else 0)); R = lambda x_, y: c + rot(v2(x_, y), tl)
    for s_, a in ((-1, -.12), (1, .02)):
        dx, up = (7 * s_ * sin(w), max(0, s_ * cos(w)) * 4.4) if m == 'walk' else (s_ * 5 - (3 if m == 'stab' else 0), 0); leg(d, R(-1 + s_ * 1.4, 6), (X - 1 + dx, Y - up), 7.5, 7.5, -1, 2.6, 1.3, 'flesh', a, .6, 5, 4.6, 'cloak')
    d.bone(R(-4, .5), R(4, -.5), 10.6, 8.6, 'cloak', add=-.04)
    for k in range(4): row(d, R(-11 + k * 3.4, -6 + 1.2 * k + 3), R(-3 + k * 3.6, -8.6 + 2.2 * k), 5, 8 + 3 * br - k * .4, lambda t: tl + 2.95 - .32 * t + br * (.9 * t + .35), 1.3, 'cloak' if k % 2 else 'rag', .04 * k - .04, .14, 3 + k); row(d, R(-12 + k * 4, 2), R(-6 + k * 4, 7), 3, 7, lambda t: tl + 2.5 - .3 * k + .4 * br, 1.3, 'cloak', .02, .14, 9 + k)
    h = R(9.6 + (2 if m == 'stab' else 0), -1.6 + (1 if m == 'stab' else 0)); d.bone(R(4, -2), h, 6.6, 4.9, 'cloak', add=.02, shade=.1); row(d, h + v2(-4, -2), h + v2(1, -4), 4, 6 + 2 * br, lambda t: 3.0 - .5 * t + br * .7, 1.2, 'rag', .06, .1, 21); a = tl + bk; B = lambda x_, y: h + rot(v2(x_, y), a)
    d.flat([B(2, -2.6), B(8, -1.7), B(21, .1), B(22.4, 1.), B(10, 1.5), B(2.4, 2.4)], 'bone', 1.2, amb=.18, add=.02, shade=.2); d.crease([B(4, .4), B(18, .6)], .6, -.34, 'bone'); e = h + rot(v2(1.4, -1.6), tl); d.bone(e, e + v2(.2, 0), 1.7, 1.7, 'cloak', amb=-.3, add=-.6, shade=0); d.dot(e[0], e[1], 'fire', 4 if m == 'walk' else 5); m != 'walk' and d.dot(e[0] + 1, e[1], 'fire', 4); return d.done()
# THE LEFTOVER: it was a carrier once. Half its feathers are gone and it still flies the same round
def Pegion(m, i):
    d = Dots(76, 64); c = v2(37, 33); w = 2 * pi * i / 6; th, far, tl, tal, jaw = dict(fly=((-1.95, -1.15), (-2.5, -.8), (2.6, .8), (1.75, 1.2), (2.2, 1.0), (-2.6, -.9))[i % 6] + (.05, 0, .05), warn=((-2.05, -1.3), (-1.9, -1.15))[i % 2] + (-.45, .5, .5), dive=((-2.75, -2.4), (-2.9, -2.55))[i % 2] + (.42, 1., .3))[m]; c = c + v2(0, -1.4 * cos(w) if m == 'fly' else 0); R = lambda x, y: c + rot(v2(x, y), tl)
    wing(d, R(3, -1), far, 22, 'cloak', -.08, 5, 4, 1.9); row(d, R(-7, -1), R(-7, 2), 4, lambda t: 11 - 3 * abs(t - .4), lambda t: tl + pi + .22 - .45 * t, 1.6, 'cloak', .0)
    if tal: [(d.bone(R(1 + o, 3), R(4 + o + 2 * tal, 7), 1.8, 1.1, 'rag', add=a), [d.bone(R(4 + o + 2 * tal, 7), R(4 + o + 2 * tal, 7) + rot(v2(3.4, q), tl), .9, .5, 'flesh', add=a) for q in (-1, .8, 2.6)]) for o, a in ((2, -.1), (-1, .03))]
    d.bone(R(-5, 0), R(5, 0), 3.4, 4.3, 'rag', add=-.02); [d.crease([R(-3 + q * 2.4, -.6), R(-2 + q * 2.4, 3)], .7, .5 if q % 2 else -.3, 'rag') for q in range(3)]; h = R(11, -3 + (-1 if m == 'warn' else 0)); d.bone(R(6, -1), h, 3., 2.1, 'flesh', add=.02, shade=.1); row(d, R(4.6, -3), R(7, 2), 4, 4, lambda t: tl + 2.5 + .8 * t, 1.2, 'bone', -.12, .1, 5); skull(d, h, tl + (.0 if m == 'dive' else .12), .66, jaw, .8, .4, eye=4); wing(d, R(2, -1), th, 24, 'rag', .02, 5, 4, 2.); return d.done()
# THE BUTCHER: arms where wings should be. All the weight sits over the claws
def Harpy(m, i):
    d = Dots(130, 112); X, Y = 60, 106; w = 2 * pi * i / 4
    if m == 'idle': b = .9 * sin(w); hip, ch, hd, N_, F_, ft, jaw = (-3, -32 + b * .4), (1, -53 + b), (13, -64 + b * 1.3), (1.32 + .04 * sin(w), 1.05 + .06 * sin(w)), (1.85, 1.62), ((-10, 0), (9, 0)), 0.
    elif m == 'coil': hip, ch, hd, N_, F_, ft, jaw = (-8, -24), (-4, -41), (10, -46), (2.5, 1.5), (2.75, 2.0), ((-20, 0), (8, 0)), .15
    else: q = (0, 3, 4)[i % 3]; hip, ch, hd, N_, F_, ft, jaw = (-4 + q, -25), (10 + q, -39), (25 + q, -43), ((.95, .30), (.62, .20), (.80, .45))[i % 3], ((-1.1, -.55), (-.75, -.25), (-.62, -.12))[i % 3], ((-30, 1), (17 + q, 0)), .55
    P = lambda t: v2(X + t[0], Y + t[1]); hip, ch, hd = P(hip), P(ch), P(hd)
    def limb(o, A, add, k='cloak'):
        o = v2(*o); e = step(o, A[0], 21); h = step(e, A[1], 19); row(d, o + (e - o) * .2, h - (h - e) * .25, 8, lambda t: 15 - 6 * t, lambda t: (A[0] + (A[1] - A[0]) * t) + 1.05 * (1 if cos(A[0]) > -.2 or m == 'coil' else 1), 2.2, k, add - .08, .1, 7); d.bone(o, e, 6.8, 4.8, k, add=add); d.bone(e, h, 4.8, 3.3, k, add=add + .03); d.bone(h, h + v2(.1, 0), 3.6, 3.6, 'flesh', add=add); [d.tube([h, step(h, A[1] + q, 5), step(step(h, A[1] + q, 5), A[1] + q + .55, 5)], [1.5, 1.2, .4], 'bone', amb=.16, add=add * .6, shade=.12) for q in (-.65, -.2, .25)]
    def shank(o, f, add):
        f = P(f); k_ = v2(*o); a = f + v2(-7, -8); k, an = reach(k_, a, 14, 13, -1); d.bone(k_, k, 7.8, 4.8, 'cloak', add=add); row(d, k_ + v2(-5, 2), k + v2(-3, 0), 4, 8, lambda t: 2.0, 2., 'cloak', add + .03, .1, 9); d.bone(k, an, 4.2, 2.4, 'cloak', add=add); d.bone(an, f, 2.3, 2., 'flesh', add=add); [d.tube([f, f + v2(q * .6, -1.2), f + v2(q, .2)], [1.8, 1.5, .5], 'bone', amb=.12, add=add * .6 - .05, shade=.12) for q in (-6, 5, 9)]
    limb(ch + v2(-5, -3), F_, -.22); shank(hip + v2(-2, 2), ft[0], -.2)
    row(d, hip + v2(-6, -4), hip + v2(-5, 4), 5, 19, lambda t: 2.75 - .35 * t, 2.4, 'cloak', -.08, .06, 2); d.bone(hip, ch, 9.4, 12.6, 'cloak', add=-.05); u = (ch - hip) / np.hypot(*(ch - hip)); n = v2(-u[1], u[0])
    for k in range(4): row(d, hip + u * (4 + 5.6 * k) - n * 1 * (8 + k), hip + u * (4 + 5.6 * k) + n * (7 + k), 6, 7.6, np.arctan2(-u[1], -u[0]) + .1, 1.9, 'cloak' if k % 2 else 'rag', .03 * k - .06, .13, 30 + k)
    [d.tube([ch + n * 2 - u * (2 + 3.6 * k), ch + n * 6.4 - u * (.6 + 3.4 * k), ch + n * 10 - u * (3 + 3.4 * k)], [1.1, 1.2, .7], 'bone', amb=.04, add=-.14 - .03 * k, shade=.3) for k in range(4)]; shank(hip + v2(3, 2), ft[1], .02)      # bare ribs in front
    d.bone(ch + v2(2, -4), hd, 9., 5.6, 'cloak', add=.0); row(d, ch + v2(-11, -4), hd + v2(-3, -4), 8, lambda t: 13 - 4 * t, lambda t: 3.35 - .35 * t if m != 'idle' else 2.9 - .25 * t, 2.1, 'cloak', .05, .1, 12); row(d, ch + v2(-7, -9), hd + v2(-1, -5), 6, 9, 3.5 if m != 'idle' else 3.15, 1.8, 'rag', .08, .12, 13)
    a = .10 if m == 'idle' else .02; skull(d, hd, a, 1.22, jaw, .84, .5, eye=5); [quill(d, hd + rot(v2(-1 - k * 1.8, -4.6 + .6 * k), a), a - 2.35 - .24 * k, 11 - 1.4 * k, 1.6, 'rag', .1) for k in range(4)]; limb(ch + v2(4, -3), N_, .05); return d.done()
# THE WITCH OF THE MIRE: a heron under a hat of dead feathers. She carries a light, and it is not hers
def Witch(m, i):
    d = Dots(136, 136); O = v2(66, 76); w = 2 * pi * i / 6; at = dict(cast=(.35, .8, 1., 1.)[min(i, 3)]).get(m, 0.); bob = 1.6 * sin(w) if m == 'idle' else -2 * at; P = lambda x, y: O + v2(x, y + bob)
    for k in range(7):                                    # the hem goes its own way behind her
        a = P(-6 + k * 2.4, 6 + k * 3); L = (50, 54, 46, 50, 40, 36, 32)[k]; dr = 2.62 - .165 * k + .10 * at; pts = [a + v2(cos(dr - .28 * t * (1 - k / 7)), sin(dr - .28 * t * (1 - k / 7))) * L * t + v2(0, 3.2 * t * sin(w - t * 3.6 + k * .9)) for t in np.linspace(0, 1, 7)]; d.tube(pts, [6.4, 6.2, 5.6, 4.6, 3.4, 2., .5], 'rag' if k % 2 else 'cloak', amb=.12, add=-.10 + .02 * k, shade=.2)
    fh = P(40 + 2 * at, -5 - 13 * at); d.tube([P(6, -8), P(20, 2 - 6 * at), fh], [5.4, 4.6, 2.6], 'cloak', add=-.12); row(d, P(12, -2 - 3 * at), fh + v2(-3, 2), 6, lambda t: 16 - 6 * t, lambda t: 1.9 + .1 * sin(w + t * 3), 2.2, 'cloak', -.08, .08, 4)
    sa = -1.22 + .10 * at; q = v2(cos(sa), sin(sa)); top = fh + q * 25; d.tube([fh - q * 26, fh - q * 12 + v2(1.2, 0), fh, fh + q * 12 + v2(1.6, .6), top], [1.1, 1.4, 1.5, 1.4, 1.5], 'wood', amb=.18, add=.06); [d.tube([top - q * 1, top + v2(s * 5, -3), top + v2(s * 4.4, -9.6)], [1.5, 1.3, .5], 'wood', amb=.18, add=.04) for s in (-1, 1)]; r = 3. + 1.5 * at + .3 * sin(w); l_ = top + v2(0, -5.4); hot(d, l_, l_ + v2(.1, 0), r, .86 + .14 * at)
    for s in range(4 if at < .5 else 8): z = s * pi / (2 if at < .5 else 4) + .4 * i; d.flat([l_ + v2(cos(z - .3), sin(z - .3)) * (r + .6), l_ + v2(cos(z), sin(z)) * (r + 3.4 + 3 * at), l_ + v2(cos(z + .3), sin(z + .3)) * (r + .6)], 'fire', .6, amb=.6, shade=0)
    [d.bone(fh, fh + v2(4.4, o), 1.3, .7, 'bone', add=-.04, shade=.1) for o in (-2.2, .2, 2.4)]
    d.flat([P(-8, -20), P(8, -21), P(15, -8), P(19, 14), P(25 + 2 * sin(w), 40), P(17, 44), P(9 + sin(w), 47), P(0, 42), P(-8, 47 + sin(w)), P(-15, 40), P(-20, 42), P(-16, 12), P(-13, -8)], 'cloak', 8., amb=.08, add=-.06)
    for k, (y, n, l) in enumerate(((22, 8, 22), (8, 8, 20), (-5, 7, 18), (-15, 6, 14))): wd = 17 - 3.2 * k; row(d, P(-wd + 1, y), P(wd, y), n, l, lambda t: 1.95 - .62 * t + .07 * sin(w + k + t * 4), 2.7, 'rag' if k % 2 else 'cloak', .02 * k - .02, .07, 40 + k)
    row(d, P(-11, -19), P(11, -17), 8, 9, lambda t: 2.5 - 1.8 * t, 2.1, 'rag', .08, .08, 50)
    n1 = P(2, -22); h = P(9 + 1.5 * at, -31); d.bone(n1, h, 6., 5., 'cloak', add=-.12); a = .30 - .16 * at + .04 * sin(w); e = skull(d, h, a, 1.35, .10 + .4 * at, 1.32, .30, eye=5, add=-.06); d.dot(e[0] + 1, e[1], 'fire', 4); d.dot(e[0], e[1] + 1, 'fire', 4)
    H_ = lambda x, y: h + v2(-3, -4.4) + rot(v2(x, y), -.13 - .06 * at); d.flat([H_(-27, 4.4), H_(-17, -1.4), H_(-9, -3), H_(10, -3.4), H_(19, -1.6), H_(30, -3), H_(24, 1.4), H_(17, 3), H_(12, 5.4), H_(4, 3.4), H_(-6, 5), H_(-14, 4.2), H_(-19, 7)], 'cloak', 2.6, amb=.14, add=.02, shade=.4)        # the brim throws the shadow she looks out of
    d.flat([H_(-11, -1.6), H_(-8.6, -11), H_(-11, -18), H_(-10, -23), H_(-16, -28), H_(-23, -27), H_(-29, -21), H_(-26, -29), H_(-17, -34.6), H_(-6, -31), H_(-1, -25), H_(3, -20), H_(5, -12), H_(11, -1.8)], 'rag', 5., amb=.10, add=-.02, shade=.2); d.flat([H_(-11.4, -5.4), H_(9.6, -5.8), H_(11, -1.6), H_(-11.6, -1.2)], 'wood', 1.4, amb=.06, add=-.08); [d.crease([H_(-8, -13), H_(-1, -11), H_(5, -13)], .8, -.24), d.crease([H_(-9, -21), H_(-4, -19), H_(1, -21)], .8, -.24)]; [quill(d, H_(-8 - k * 1.6, -3.4), -2.5 - .22 * k, 12 - 1.6 * k, 1.7, 'bone', -.12) for k in range(3)]
    nh = P(19 + 9 * at, 4 - 9 * at); d.tube([P(3, -13), P(10 + 2 * at, 0 - 2 * at), nh], [6., 4.8, 2.4], 'rag', add=.0); row(d, P(6, -6), nh + v2(-4, 1), 5, lambda t: 15 - 6 * t, lambda t: 1.85 + .08 * sin(w + 1 + t * 3), 2.2, 'rag', .02, .08, 6); a = .75 - .9 * at; [d.tube([nh, step(nh, a + o, 5), step(step(nh, a + o, 5), a + o + .5 - .5 * at, 4.6)], [1.3, 1., .5], 'bone', amb=.18, add=.02, shade=.2) for o in (-.7, -.25, .2, .6)]; return d.done()
# THE HANGED CROW: the roots took it, and it still shoots at whoever goes by below
def CeilingShooter(m, i):
    d = Dots(104, 116); c = v2(52, 58); w = 2 * pi * i / 4; sw = .8 * sin(w); T = -50
    for k, (x, l, b) in enumerate(((-45, -34, 6), (-36, -20, -5), (45, -31, -6), (36, -17, 5), (-24, -7, 4), (25, -3, -4))): d.tube([c + v2(x * .9, T - 6), c + v2(x, T + 5), c + v2(x + b * .6, (T + l) / 2), c + v2(x - b * .3, l - 5), c + v2(x + b, l)], [3.4, 2.4, 1.7, 1.2, .5], 'wood', add=-.14)
    for k, x in enumerate((-33, 31, -21, 19, -9, 7)):     # each root turns once round the others on its way down
        z = 1 if k % 2 else -1; d.tube([c + v2(x, T - 6), c + v2(x * .94, T + 2), c + v2(x * .55 + z * 5, T + 12), c + v2(-z * 5 + x * .14, T + 23), c + v2(z * 5.5 + sw * .3, T + 33), c + v2(-z * 4 + sw * .6, -9), c + v2(z * 7 + sw, 2)], [6., 4.2, 3.2, 3., 2.8, 2.5, 1.8], 'wood', add=-.10 + .04 * k, shade=.28)
    b = c + v2(sw, -8)
    row(d, b + v2(-13, 2), b + v2(13, 2), 7, lambda t: 40 - 14 * abs(t - .5), lambda t: pi / 2 + .20 - .4 * t, 3.4, 'cloak', -.08, .03, 3); d.bone(b + v2(0, 4), b + v2(0, 14), 11, 11, 'cloak', add=-.10); [row(d, b + v2(s * 14, -5 + k * 6), b + v2(s * 1, -8 + k * 8), 6, 22 - k * 3, lambda t: pi / 2 + s * (-.10 + .16 * t), 3., 'cloak' if k % 2 else 'rag', .02 * k, .05, 8 + k + (s > 0) * 5) for k in range(3) for s in (1, -1)]
    [d.tube([b + v2(-13, y), b + v2(-4, y + 5), b + v2(6, y + 4), b + v2(14, y - 2)], [1.9, 2.2, 2.1, 1.7], 'wood', amb=.12, add=.04, shade=.34) for y in (-2, 10)]; d.tube([b + v2(12, -6), b + v2(3, 6), b + v2(-10, 18)], [2., 2.1, 1.4], 'wood', amb=.12, add=.06, shade=.34)
    [d.crease([b + v2(x, y), b + v2(x + dx, y + 5), b + v2(x + dx * .4, y + 10)], .9, .55, 'cloak') for x, y, dx in ((-6, 14, 2), (7, 12, -2), (1, 18, 1.4))]; n = b + v2(0, 29); h = n + v2(1 + sw * .5, 9); d.bone(b + v2(0, 24), h, 7.4, 5.4, 'cloak', add=.0); row(d, n + v2(-7, -4), n + v2(7, -4), 6, 9, lambda t: pi / 2 + .3 - .6 * t, 1.9, 'rag', .06, .06, 17)
    for s, k in ((-1, 0), (1, 1)): d.flat([h + v2(s * .4, 1), h + v2(s * 4.8, 1.4), h + v2(s * (3.4 + 1.2 * (m == 'shoot')), 10), h + v2(s * (.6 + 1.6 * (m == 'shoot')), 18), h + v2(s * .2, 9)], 'bone', 1.8, amb=.12, add=-.04 if s < 0 else -.16, shade=.1)
    d.bone(h + v2(0, -2), h + v2(0, 1), 6.8, 5.6, 'bone', add=-.03); d.crease([h + v2(-1, -8), h + v2(.4, -5), h + v2(-.8, -3)], .7, -.4, 'bone'); d.bone(h + v2(.2, -.6), h + v2(.6, -.6), 3.3, 3.2, 'cloak', amb=-.3, add=-.6, shade=0); hot(d, h + v2(.4, -.6), h + v2(.5, -.6), 1.9 + .5 * (i % 2), .72 + .1 * sin(w)); return d.done()
# THE CARRION BIRD: walks as if it were praying, with its neck close over the ground
def Scavenger(m, i):
    d = Dots(150, 112); X, Y = 46, 92; w = 2 * pi * i / 8; w4 = 2 * pi * i / 4; hip = v2(X - 4, Y - 22); jaw, ha = .04, .34
    if m == 'walk': sh = v2(X + 9, Y - 27 + 1.2 * sin(2 * w)); pts = [(20, -30), (32, -22 + 1.5 * sin(2 * w + .6)), (44, -21 + 2 * sin(2 * w + 1))]; hip = hip + v2(0, 1.2 * sin(2 * w + 1.4))
    elif m == 'idle': sh = v2(X + 9, Y - 27 + .7 * sin(w4)); pts = [(20, -30), (32, -23 + sin(w4)), (43, -22 + 1.4 * sin(w4 + .6))]
    elif m == 'warn': k = i % 4; sh = v2(X + (8, 6, 4, 4)[k], Y - (28, 31, 34, 34)[k]); pts = (((18, -36), (30, -36), (40, -34)), ((14, -42), (22, -50), (32, -51)), ((8, -48), (8, -60), (19, -66)), ((7, -49), (6, -62), (17, -68)))[k]; jaw = (.05, .15, .4, .55)[k]; ha = (.3, .2, .12, .10)[k]
    elif m == 'bite': k = i % 3; sh = v2(X + (15, 17, 13)[k], Y - (25, 24, 25)[k]); hip = hip + v2(4, 2); pts = (((32, -27), (46, -21), (60, -16)), ((34, -24), (49, -17), (64, -11)), ((28, -27), (42, -20), (54, -13)))[k]; jaw = (.7, .1, .05)[k]; ha = (.18, .36, .5)[k]
    elif m == 'hurt': sh = v2(X + 4, Y - 30); pts = [(10, -42), (20, -48), (31, -45)]; jaw = .6; ha = -.5
    else: hip = v2(X - 6, Y - 8); sh = v2(X + 9, Y - 9); pts = [(22, -8), (34, -4), (45, -4)]; jaw = .35; ha = .1
    for s, a in ((-1, -.16), (1, .02)):
        if m == 'walk': q = ((w / 2 / pi) + (.5 if s < 0 else 0)) % 1; f = (12 - 24 * q / .6, 0) if q < .6 else (-12 + 24 * (q - .6) / .4, 7 * sin(pi * (q - .6) / .4))
        elif m == 'dead': f = (-20 + 6 * s, 0)
        else: f = (s * 8 + (3 if m == 'bite' else 0), 0)
        leg(d, hip + v2(s * 2, 4), (X + f[0], Y - f[1]), 11.5, 12.5, -1, 4.6, 1.7, 'flesh', a, .75, 6, 6, 'cloak')
    al = np.arctan2(*(sh - hip)[::-1]); row(d, hip + v2(-5, -4), hip + v2(-6, 4), 6, lambda t: 24 - 5 * t, lambda t: 2.72 - .30 * t + .03 * sin(2 * w), 2.5, 'cloak', -.08, .05, 2); d.bone(hip, sh, 11.4, 9.4, 'cloak', add=-.06)
    for k in range(3): row(d, hip + (sh - hip) * (.0 + .22 * k) + v2(-7 + 2 * k, -7 + k * 1), sh + v2(-3 - 1 * k, -7 + 5 * k), 6, 17 - 2.4 * k, lambda t: 2.82 - .14 * k - .2 * t, 2.6, 'rag' if k % 2 else 'cloak', .03 * k, .07, 5 + k)
    row(d, sh + v2(-6, -6), sh + v2(5, 5), 8, 7.4, lambda t: 2.9 - .9 * t, 1.7, 'ash', .02, .16, 9); P = [sh + v2(1, 0)] + [v2(X + x, Y + y) for x, y in pts]; d.tube(P, [5.6, 3.8, 3., 3.2], 'flesh', amb=.10, add=.02); d.tube([(P[0] + P[1]) / 2 + v2(0, 4), (P[1] + P[2]) / 2 + v2(0, 5.4), P[2] + v2(0, 3)], [1.8, 2.6, 1.2], 'flesh', add=-.12); [d.crease([q + v2(-1.4, -3), q + v2(.6, 3)], .7, -.26, 'flesh') for q in [P[a] + (P[a + 1] - P[a]) * t for a in range(3) for t in (.25, .55, .85)]]
    h = P[-1]; R = lambda x, y: h + rot(v2(x, y), ha); row(d, R(-3, -3.4), R(1, -4.4), 4, 5, ha - 2.5, .8, 'ash', .1, .3, 4); J = lambda x, y: R(2, 2.4) + rot(v2(x, y), ha + jaw); d.flat([J(-2, -1), J(6, -.8), J(18, .8), J(8, 2.6), J(-1, 2.6)], 'bone', 1.2, amb=.02, add=-.2); d.bone(R(-1, -.4), R(3, -.2), 5., 4.2, 'flesh', add=.05); d.flat([R(3, -3.6), R(10, -3.2), R(20, .2), R(22, 3.4), R(12, 2.2), R(3.4, 2.4)], 'bone', 2., amb=.14, add=-.02, shade=.12); d.crease([R(7, -1.4), R(10, -.9)], .9, -.5, 'bone'); e = R(2.4, -1.4); d.bone(e, e + v2(.3, 0), 1.6, 1.5, 'cloak', amb=-.3, add=-.5, shade=0)
    if m != 'dead': d.dot(e[0], e[1], 'fire', 5 if m in ('warn', 'bite') else 4)
    return d.done()
# Animated by clips: which frame at which hundredth of a second. (file under Assets/Sprites/Enemies, loop, end, frames)
CLIPS = dict(
    Kiwi=dict(walk=6, warn=3, stab=3, clips=[('Kiwi/Walk/Walk', 1, 60, [(f'walk_{k}', k * 10) for k in range(6)]), ('Kiwi/Walk/Chase', 1, 36, [(f'walk_{k}', k * 6) for k in range(6)]), ('Kiwi/PrepareAttack/Prepare', 0, 40, [('warn_0', 0), ('warn_1', 7), ('warn_2', 16), ('warn_1', 24), ('warn_2', 30)]), ('Kiwi/Attack/attack', 0, 40, [('stab_0', 0), ('stab_1', 5), ('stab_2', 28)])]),
    Pegion=dict(fly=6, warn=2, dive=2, clips=[('Pegion/Fly', 1, 48, [(f'fly_{k}', k * 8) for k in range(6)]), ('Pegion/Prepare', 0, 40, [('warn_0', 0), ('warn_1', 8), ('warn_0', 16), ('warn_1', 24)]), ('Pegion/Attack', 0, 60, [('dive_0', 0), ('dive_1', 8), ('dive_0', 16), ('dive_1', 24), ('dive_0', 32)])]),
    Harpy=dict(idle=4, coil=1, rush=3, clips=[('Harpy/IdleHarpy', 1, 80, [(f'idle_{k}', k * 20) for k in range(4)]), ('Harpy/DashHarpy', 0, 40, [('coil_0', 0), ('rush_0', 5), ('rush_1', 11), ('rush_2', 17)])]),
    Witch=dict(idle=6, cast=4, clips=[('Witch/idle', 1, 90, [(f'idle_{k}', k * 15) for k in range(6)]), ('Witch/attack', 0, 60, [('cast_0', 0), ('cast_1', 8), ('cast_2', 16), ('cast_3', 24), ('cast_2', 32), ('cast_3', 40)])]),
    Scavenger=dict(walk=8, idle=4, warn=4, bite=3, hurt=1, dead=1, clips=[('Scavenger/Walk', 1, 86, [(f'walk_{k}', int(k * 10.7)) for k in range(8)]), ('Scavenger/Chase', 1, 50, [(f'walk_{k}', int(k * 6.2)) for k in range(8)]), ('Scavenger/Bite', 0, 121, [('bite_0', 0), ('bite_1', 5), ('bite_2', 32), ('idle_0', 46), ('idle_1', 64), ('idle_2', 82), ('idle_3', 100)]), ('Scavenger/Prepare', 0, 91, [('warn_0', 0), ('warn_1', 9), ('warn_2', 18), ('warn_3', 27), ('warn_2', 50), ('warn_3', 62)])]),
    CeilingShooter=dict(idle=4, shoot=2, clips=[]))
SIZE = dict(FurnaceGrub=(58, 54), SparkBat=(32, 27), BellowsGolem=(50, 84), Gulper=(54, 86), Gloommoth=(42, 31), GaleKite=(50, 48), StoneSentinel=(46, 78), Archivist=(40, 84), InkWraith=(38, 78), GlassCrane=(34, 70), DrownedKnight=(44, 82), Kiwi=(34, 22), Pegion=(37, 33), Harpy=(60, 68), Witch=(66, 90), CeilingShooter=(52, 58), Scavenger=(46, 72)); SKIN = dict(FurnaceGrub=CINDER, SparkBat=CINDER, BellowsGolem=CINDER, Gulper=MIRE, Gloommoth=MIRE, GaleKite=SPIRES, StoneSentinel=SPIRES, Archivist=ARCHIVE, InkWraith=ARCHIVE, GlassCrane=LAKE, DrownedKnight=LAKE, Kiwi=HOLLOW, Pegion=HOLLOW, Harpy=HOLLOW, Witch=WITCH, CeilingShooter=HOLLOW, Scavenger=CARRION)
BACK = dict(CINDER=(122, 48, 38), MIRE=(96, 98, 62), SPIRES=(150, 176, 192), ARCHIVE=(92, 74, 74), LAKE=(66, 104, 142), HOLLOW=(86, 132, 112), WITCH=(96, 98, 62), CARRION=(74, 66, 88))
def sheet(name):
    O = dict(names=[f'{k}_{i}' for k, v in CLIPS[name].items() if k != 'clips' for i in range(v)]) if name in CLIPS else json.load(open(f'Tools/art/{name}.json')); cs = [(n, globals()[name](*(lambda a, b: (a, int(b)))(*n.rsplit('_', 1)))) for n in O['names']]; h, w = cs[0][1].shape; ims = [Image.fromarray(tint(c, **SKIN[name])) for _, c in cs]; cols = min(8, len(cs)); px, py = SIZE[name]
    A = Image.new('RGBA', (w * cols, h * -(-len(cs) // cols))); [A.paste(im, (i % cols * w, i // cols * h)) for i, im in enumerate(ims)]
    for p in ('Assets/Sprites/Pixel/Foes', 'Tools/art/pixel/sheets/foes'): os.makedirs(p, exist_ok=True)
    A.save(f'Assets/Sprites/Pixel/Foes/{name}.png', optimize=True); json.dump(dict(cw=w, ch=h, cols=cols, px=px, py=py, names=O['names']), open(f'Tools/art/pixel/sheets/foes/{name}.json', 'w'))
    bg = [v for k, v in BACK.items() if globals()[k] is SKIN[name]][0]; z = 3; bx = [im.getbbox() for im in ims]; x0, y0, x1, y1 = min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx); cw, ch = (x1 - x0 + 2) * z, (y1 - y0 + 2) * z; per = max(1, 1900 // cw); B = Image.new('RGB', (per * cw, -(-len(ims) // per) * ch), bg)
    for i, im in enumerate(ims): q = im.crop((x0 - 1, y0 - 1, x1 + 1, y1 + 1)); q = q.resize((q.width * z, q.height * z), 0); B.paste(q, (i % per * cw, i // per * ch), q)
    B.save(f'Temp/shots/foe_{name}.png'); print(name, A.size, 'box', (x0 - px, y0 - py, x1 - px, y1 - py), flush=True)
if __name__ == '__main__':
    os.makedirs('Tools/art/pixel/sheets/foes', exist_ok=True); json.dump(dict(items=[dict(sheet=n, clip=c, loop=bool(l), end=e, frames=[f for f, _ in ks], at=[t for _, t in ks]) for n, v in CLIPS.items() for c, l, e, ks in v['clips']]), open('Tools/art/pixel/sheets/foes/Clips.json', 'w'))
    [sheet(n) for n in (sys.argv[1:] or SIZE)]
