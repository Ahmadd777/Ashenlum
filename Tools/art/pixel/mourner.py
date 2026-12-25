# The Mourner: a vulture too old to fly, bent under its own feathers, that drags the hook the dead are pulled with.
#   py -3 mourner.py out.png [scale]     walk, warning, strike, hurt, death
import sys
from puppet import *
W, H, X0, GY = 184, 120, 84, 106
TH, SH, FT, UA, LA = 13., 13., 8., 15., 15.
def pose(hip=25., x=0., s1=-1.25, s2=-.55, n1=.35, n2=1.15, head=.25, near=(4, 0, .8), far=(-6, 0, .8), arm=(1.9, 1.2), off=(1.7, 1.1), hook=.4, jaw=.05, ruff=0.): return dict(hip=hip, x=x, s1=s1, s2=s2, n1=n1, n2=n2, head=head, near=near, far=far, arm=arm, off=off, hook=hook, jaw=jaw, ruff=ruff)
mix = lambda a, b, t: {k: (tuple(p + (q - p) * t for p, q in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * t) for k in a}
def joints(p):
    hip = v2(X0 + p['x'], GY - p['hip']); mid = step(hip, p['s1'], 15); sho = step(mid, p['s2'], 13); J = dict(hip=hip, mid=mid, sho=sho)
    for n in ('near', 'far'): dx, up, heel = p[n]; toe = v2(hip[0] + dx, GY - up); a = toe + v2(-FT * np.cos(heel), -FT * np.sin(heel)); k, an = reach(hip, a, TH, SH, 1); J[n] = (k, an, toe)
    for n in ('arm', 'off'): a, b = p[n]; o = sho + v2(-3 if n == 'arm' else 1, 2); e = step(o, a, UA); J[n] = (o, e, step(e, b, LA))
    return J
LENS = (15, 24, 28, 27, 20); FAN = ((-.06, 0), (-.03, 0), (-.01, .01), (.01, .02), (.02, .03))
def tops(p, J): h, m, s = J['hip'], J['mid'], J['sho']; return np.stack([h + v2(-5, -3), (h + m) / 2 + v2(-6, -2), m + v2(-4, -4), (m + s) / 2 + v2(-1, -4), s + v2(2, -1)])

def draw(p, cl, t=0, trail=None, hurt=False, gone=0.):
    J = joints(p); d = Dots(W, H); hip, mid, sho = J['hip'], J['mid'], J['sho']; c = cl.p
    def limb(n, add):
        k, a, toe = J[n]; d.bone(hip, k, 5.6, 3.2, 'rag', add=add); d.bone(k, a, 2.6, 1.7, 'flesh', add=add); d.bone(a, toe, 1.7, 1.5, 'flesh', add=add)
        for o in (0., .45, -.5): d.bone(toe, step(toe, o * .5 + (.05 if o >= 0 else 0), 5.2), 1.2, .7, 'flesh', add=add + .06)
        d.bone(toe, toe + v2(-3.4, 0), 1.1, .6, 'flesh', add=add)
    def arm(n, add):
        o, e, h = J[n]; d.bone(o, e, 3.2, 2.2, 'flesh', add=add); d.bone(e, h, 2.2, 1.7, 'flesh', add=add); d.bone(e, step(e, p[n][1], 7), 2.7, 2.5, 'rag', add=add); return h
    def claw(h, a, add):
        for o in (-.5, 0., .5): d.bone(h, step(h, a + o, 5.0), 1.1, .6, 'flesh', add=add)
    h = arm('off', -.20); claw(h, p['off'][1] + .1, -.16); limb('far', -.18)
    n = len(LENS); hem = []
    for i in range(n - 1):
        A, B, A0, B0 = c[i, -1], c[i + 1, -1], c[i, -2], c[i + 1, -2]
        for q in range(3): u = (q + .3) / 3; w = (q + .95) / 3; k = 1.5 + .35 * ((q * 5 + i * 3) % 3 - 1); hem += [A0 + (B0 - A0) * u + ((A - A0) * (1 - u) + (B - B0) * u) * k, A0 + (B0 - A0) * w + ((A - A0) * (1 - w) + (B - B0) * w) * .72]
    d.flat([*c[0, :-1], *hem, *c[n - 1, :-1][::-1], *c[1:n - 1, 0][::-1]], 'rag', 4.5, amb=.13, add=-.04)
    for i in range(1, n - 1): d.crease(c[i, 1:], 1.1, -.18, 'rag'); d.crease(c[i, 1:] + v2(-1.5, -.3), 1., .12, 'rag')
    limb('near', .02)
    # the hump: a heap of old feathers in rows, over the bent back
    d.bone(hip + v2(-1, -3), mid + v2(-1, 0), 7.5, 10., 'rag', add=-.03); d.bone(mid + v2(-1, 0), sho, 10., 7., 'rag', add=-.03, shade=0)
    for row, (a, b, k, l, off) in enumerate(((hip, mid, 6, 13, 7.5), (mid, sho, 7, 12, 8.5), (mid, sho, 6, 8, 9.6))):
        dr = np.arctan2(*(b - a)[::-1])
        for i in range(k): u = (i + .4 * (row % 2)) / (k - 1); r = a + (b - a) * u + v2(np.sin(dr), -np.cos(dr)) * (off - 3.2 * abs(u - .5)); q = dr + np.pi - .75 + .35 * u - p['ruff'] * (.9 - .2 * row) + .10 * ((i * 5 + row) % 3 - 1); d.flat([r + v2(1.6, 1.8), r + v2(-1.2, -1.6), step(r, q, l * .6) + v2(-.6, -1.5), step(r, q, l), step(r, q, l * .6) + v2(1., 1.8)], 'cloak' if row < 2 else 'rag', 1.4, amb=.15, add=.04 * row, shade=.16)
    # the neck, bald, hanging in front of him, and the head
    n1 = step(sho, p['n1'], 9); n2 = step(n1, p['n2'], 8); d.bone(sho + v2(-1, 0), n1, 4.4, 2.8, 'flesh', add=.02); d.bone(n1, n2, 2.8, 2.4, 'flesh', add=.02, shade=0)
    for i in range(5): u = i / 4; q = sho + v2(3.4 - 6.4 * u, -4.4 + 7 * abs(u - .55)); d.flat([q + v2(-1.8, 0), q + v2(1.8, 0), q + v2(2.6 - 3. * u, 6.4)], 'ash', 1.4, amb=.12, add=-.02, shade=.14)
    a = p['head']; R = lambda x, y: n2 + rot(v2(x, y), a); j = p['jaw']; d.flat([R(1, 1.6), *[R(1, 1.6) + rot(v2(x, y), a + j) for x, y in ((6, .4), (10.4, 1.4), (6, 2.4), (0, 1.8))]], 'bone', 1., amb=.05, add=-.20); d.bone(R(-.8, -.4), R(2.4, .0), 4.0, 3.3, 'flesh', add=.05); d.flat([R(3.4, -2.9), R(8.0, -2.5), R(12.6, .0), R(13.6, 5.2), R(11.0, 2.4), R(7.0, 1.8), R(3.2, 2.0)], 'bone', 1.8, amb=.13, add=-.04, shade=.1); d.crease([R(5.2, -.8), R(6.8, -.5)], .8, -.5, 'bone'); d.crease([R(.4, -2.4), R(4.4, -1.7)], .9, -.35, 'flesh')
    # the hook: a long pole of wood, a black crescent at its end
    hd = arm('arm', .03); b = p['hook']
    low = lambda b: max(hd[1] + np.sin(b) * (30 + x) + np.cos(b) * y for x, y in ((15.5, 4), (16, 11), (12.5, 18), (4, -3)))        # it lies on the floor, never in it
    while low(b) > GY + .5 and abs(b) < 6: b += -.03 if np.cos(b) > -.05 else .03
    tip = step(hd, b, 30); d.bone(step(hd, b, -15), tip, 1.2, 1.2, 'wood', add=.06); m = v2(-np.sin(b), np.cos(b)); q = v2(np.cos(b), np.sin(b)); P = lambda x, y: tip + q * x + m * y; out = [P(-3, -1.5), P(4, -3.2), P(11, -1.5), P(15.5, 4), P(16, 11), P(12.5, 18), P(13, 11), P(11, 6), P(7, 3), P(2, 2.6), P(-3, 2)]; d.flat(out, 'iron', 1.1, amb=.05, add=-.14, shade=.12); d.crease([P(12.6, 17), P(13, 11), P(11, 6), P(7, 3), P(2, 2.6)], 1.0, .8, 'iron'); d.bone(P(-4, 0), P(-1, 0), 2.0, 2.0, 'rag', add=.05); d.bone(hd, hd + v2(.2, .2), 2.4, 2.4, 'flesh', add=.10)
    for o in (-1.6, 0., 1.6): d.crease([hd + q * o - m * 1.8, hd + q * o + m * 1.8], .5, -.18, 'flesh')
    z = d.done(); e = R(2.6, -.9); F = KEYS.index('blood') * N; z[int(e[1]), int(e[0])] = KEYS.index('fire') * N + 4; z[int(e[1]), int(e[0]) + 1] = F + 4; z[int(e[1]), int(e[0]) - 1] = F + 3
    if trail is not None:                                # the hook's way through the air
        o = J['arm'][0]; a0, a1, fade = trail; yy, xx = np.mgrid[0:H, 0:W] + .5; dx, dy = xx - o[0], yy - o[1]; r = np.hypot(dx, dy); an = np.arctan2(dy, dx); an = np.where(an > a0 + 4.4, an - 2 * np.pi, an); u = (an - a0) / (a1 - a0); w = np.clip(u, 0, 1) ** 1.1 * (11 - 4 * fade); k = (r - 60) / np.maximum(w, .01); g = (u > 0) & (u < 1) & (np.abs(k) < 1) & (w > .8) & (yy < GY); z[g] = (KEYS.index('blood') * N + np.clip(np.where(k > .3, 5, np.where(k > -.3, 4, 3)) - fade, 1, 5))[g]
    if hurt: on = z >= 0; z[on] = KEYS.index('bone') * N + np.clip(z[on] % N + 2, 3, 5)
    if gone > 0:                                         # turns to ash from the edges in, and the wind takes it
        r = np.random.default_rng(3); no = nd.zoom(r.random((H // 3 + 1, W // 3 + 1)), 3, order=0)[:H, :W] * .75 + r.random((H, W)) * .25; ys = (np.mgrid[0:H, 0:W][0] - (GY - 60)) / 60.; k = no * .7 + ys * .3; on = z >= 0; ed = on & (k < gone + .10); z[ed] = KEYS.index('fire') * N + np.clip(((k[ed] - gone) * 30).astype('i4') + 1, 1, 4); z[on & (k < gone)] = -1
    return z

def walk(t):
    def foot(q):
        q %= 1.
        if q < .62: u = q / .62; return (12 - 25 * u, 0., .55 + .55 * u ** 2)
        u = (q - .62) / .38; return (-13 + 25 * u, 7.5 * np.sin(np.pi * u) ** .8, 1.1 - .5 * u)
    a = 2 * np.pi * t; return pose(hip=25.5 + 1.1 * np.sin(2 * a), s1=-1.22 + .03 * np.sin(2 * a), near=foot(t), far=foot(t + .5), n1=.40 + .08 * np.sin(2 * a + .8), n2=1.10 + .14 * np.sin(2 * a + .3), head=.22 - .08 * np.sin(2 * a), arm=(1.95 + .16 * np.sin(a), 1.35 + .12 * np.sin(a)), off=(1.7 - .35 * np.sin(a), 1.15 - .4 * np.sin(a)), hook=2.66 + .05 * np.sin(a))
STAND = pose(hook=2.66, arm=(1.95, 1.35)); DRAW_BACK = pose(hip=23, x=-7, s1=-1.62, s2=-1.05, n1=-.55, n2=-.05, head=-.10, near=(11, 0, .9), far=(-8, 0, .8), arm=(3.93, 4.53), off=(.9, .2), hook=3.83, jaw=.55, ruff=.75)
HIT = pose(hip=20, x=11, s1=-.85, s2=-.15, n1=.10, n2=.55, head=.25, near=(16, 0, .5), far=(-20, 0, .95), arm=(.55, .30), off=(2.6, 2.9), hook=.30, jaw=.5); END = pose(hip=19, x=12, s1=-.80, s2=-.05, n1=.45, n2=.95, head=.40, near=(16, 0, .5), far=(-20, 0, .95), arm=(1.35, .95), off=(2.6, 2.8), hook=.62, jaw=.1)
OUCH = pose(hip=22, x=-6, s1=-1.75, s2=-1.25, n1=-.9, n2=-.35, head=-.7, near=(12, 0, .8), far=(-6, 0, .9), arm=(1.2, .3), off=(.5, -.4), hook=1.1, jaw=.7, ruff=.5); KNEEL = pose(hip=12, x=2, s1=-1.0, s2=-.2, n1=.8, n2=1.3, head=.7, near=(10, 0, .6), far=(-12, 0, .5), arm=(1.5, .9), off=(1.5, .9), hook=.15, jaw=.2); DOWN = pose(hip=8, x=5, s1=-.45, s2=.15, n1=.5, n2=.35, head=.25, near=(9, 0, .3), far=(-14, 0, .3), arm=(.8, .15), off=(1.2, .3), hook=.02, jaw=.3)
def moves():
    out = {}
    def play(name, ps, times, wind=(0, 0), warm=0, first=None, **ex):
        p = first or ps[0]; cl = Cloth(tops(p, joints(p)), LENS, fan=FAN)
        for _ in range(0 if warm else 60): cl.go(tops(p, joints(p)), (0, 0), .12, floor=GY - .6)
        for r in range(warm):
            for q in ps: cl.go(tops(q, joints(q)), wind, .12, floor=GY - .6)
        fr = []
        for i, q in enumerate(ps): cl.go(tops(q, joints(q)), wind, .12, floor=GY - .6); fr.append((draw(q, cl, i, **{k: v[i] for k, v in ex.items() if i in v}), times[i]))
        out[name] = fr
    play('walk', [walk(i / 8) for i in range(8)], [130] * 8, (-.02, 0), 6)
    play('strike', [mix(STAND, DRAW_BACK, .5), DRAW_BACK, mix(DRAW_BACK, {**DRAW_BACK, 'x': -8, 'hip': 22}, 1), DRAW_BACK, HIT, END, END, mix(END, STAND, .55), STAND], [90, 130, 160, 160, 50, 60, 260, 110, 100], first=STAND, trail={4: (-2.45, .42, 0), 5: (-1.4, .75, 1), 6: (-.3, .8, 2)})
    play('hurt', [OUCH, OUCH, mix(OUCH, STAND, .6)], [60, 90, 90], first=STAND, hurt={0: True})
    play('death', [OUCH, OUCH, mix(OUCH, KNEEL, .6), KNEEL, mix(KNEEL, DOWN, .5), DOWN, DOWN, DOWN, DOWN, DOWN, DOWN], [70, 110, 90, 200, 80, 120, 80, 80, 80, 80, 80], first=STAND, hurt={0: True}, gone={6: .16, 7: .32, 8: .50, 9: .68, 10: .85})
    return out
if __name__ == '__main__':
    mv = moves(); n = max(len(v) for v in mv.values()); im = Image.new('RGB', (W * n, H * len(mv)), (70, 72, 84)); k = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    for j, v in enumerate(mv.values()):
        for i, (c, _) in enumerate(v): q = Image.fromarray(rgba(c)); im.paste(q, (i * W, j * H), q)
    im.resize((im.width * k, im.height * k), 0).save(sys.argv[1])
