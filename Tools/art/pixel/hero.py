# The Last Spark: a burnt body on a bird's legs, a great torn cloak of raven feathers, a raven's skull for a face, and an ember behind the ribs.
#   py -3 hero.py out.png [scale]      every move as a strip
import sys
from puppet import *
W, H, X0, GY = 128, 96, 60, 84                            # one picture; where he stands in it
TH, SH, FT, UA, LA, TOR = 10., 10.5, 5.5, 8., 8., 14.     # thigh, shin, foot, arm, trunk

# hip: how high it is. lean: trunk. legs: where the toes are, seen from under the hip, and how far the heel is up. arm: shoulder and elbow. blade: where it points
def pose(hip=20., x=0., lean=-1.50, near=(3, 0, .9), far=(-4, 0, .9), arm=(1.9, 1.5), off=(1.4, 1.0), blade=2.5, head=0., nod=0.): return dict(hip=hip, x=x, lean=lean, near=near, far=far, arm=arm, off=off, blade=blade, head=head, nod=nod)
mix = lambda a, b, t: {k: (tuple(p + (q - p) * t for p, q in zip(a[k], b[k])) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * t) for k in a}

def joints(p):
    hip = v2(X0 + p['x'], GY - p['hip']); neck = step(hip, p['lean'], TOR); sho = step(hip, p['lean'], TOR - 2.2); J = dict(hip=hip, neck=neck, sho=sho)
    for n in ('near', 'far'):
        dx, up, heel = p[n]; toe = v2(hip[0] + dx, GY - up); a = toe + v2(-FT * np.cos(heel), -FT * np.sin(heel)); k, an = reach(hip, a, TH, SH, 1); J[n] = (k, an, toe)
    for n in ('arm', 'off'): a, b = p[n]; e = step(sho, a, UA); J[n] = (e, step(e, b, LA))
    return J
def tops(p, J): n = J['neck']; d = p['lean'] + np.pi / 2; e = v2(np.cos(d), np.sin(d)); return np.stack([n + e * o + v2(0, q) for o, q in ((-5.6, 3.0), (-5.0, 1.6), (-3.4, .4), (-1.0, .0), (1.4, .6), (3.4, 2.0))])
LENS = (27, 30, 31, 29, 25, 18); FAN = ((-.070, -.012), (-.045, 0), (-.018, .01), (.006, .02), (.020, .03), (.026, .04))

def draw(p, cl, t=0, slash=None, hot=0):                 # hot: near death. The fire is twice as big, it runs through his cracks, and his blade burns
    glow = 1.5 if hot else 1.
    J = joints(p); d = Dots(W, H); hip, neck, sho = J['hip'], J['neck'], J['sho']; f = p['lean'] + np.pi / 2; fw = v2(np.cos(f), np.sin(f)); up = v2(np.cos(p['lean']), np.sin(p['lean'])); c = cl.p; K = cl.k
    def limb(n, add):
        k, a, toe = J[n]; d.bone(hip, k, 3.3, 2.1, 'cloak', add=add + .02); d.bone(k, a, 1.9, 1.25, 'cloak', add=add + .06); d.bone(a, toe, 1.25, 1.05, 'flesh', add=add); d.bone(toe + v2(-.5, -.4), toe + v2(3.4, .0), 1.0, .6, 'flesh', add=add + .10); d.bone(toe, toe + v2(-2.4, .0), .8, .5, 'flesh', add=add)
    def feathers(a, b, n, key='cloak', add=0.):          # a torn hem between two strands
        A, B = c[a, -1], c[b, -1]; A0, B0 = c[a, -2], c[b, -2]; return [q for i in range(n) for u, v in (((i + .15) / n, 1.42 + .30 * ((i * 7 + a * 3) % 3 - 1)), ((i + 1.) / n, .70)) for q in (A0 + (B0 - A0) * u + ((A - A0) + (B - B0 - A + A0) * u) * v,)]
    e, h = J['off']; d.bone(sho, e, 1.9, 1.5, 'flesh', add=-.20); d.bone(e, h, 1.5, 1.1, 'flesh', add=-.20); limb('far', -.16)
    # the cloak: its inside, then the great back of it with folds, all torn at the hem
    n = len(LENS); hem = [c[0, -1]] + [q for i in range(n - 1) for q in feathers(i, i + 1, 2)] + [c[n - 1, -1]]
    d.flat([*c[0, :-1], *hem, *c[n - 1, :-1][::-1], *c[1:n - 1, 0][::-1]], 'cloak', 3.2, amb=.13, add=-.02)
    for i in range(1, n - 1): d.crease(c[i, 1:], 1.0, -.20, 'cloak'); d.crease(c[i, 1:] + v2(-1.3, -.3), .9, .15, 'cloak')
    limb('near', .02)
    d.bone(hip + v2(0, .5), step(hip, p['lean'], 5), 3.3, 3.2, 'rag', add=-.06); d.bone(step(hip, p['lean'], 5), sho, 3.1, 4.3, 'flesh', add=-.08)
    core = step(hip, p['lean'], 8.8) + fw * 2.9                                                    # the ember, and the ribs before it
    for q in (-2.4, 0., 2.4): r = core + up * q; d.crease([r - fw * 2.4, r + fw * 2.6 - up * .4], .7, .34, 'flesh')
    # the blade: black, with one pale edge. Then the arm that holds it
    e, h = J['arm']; b = p['blade']; tip = step(h, b, 31); s = 1 if np.cos(b) >= 0 else -1; m = v2(-np.sin(b), np.cos(b)) * s; g = step(h, b, -4.5); d.bone(g, h, .8, .9, 'rag', add=.1); d.flat([h + m * 1.2, step(h, b, 3) + m * 1.8, step(h, b, 23) + m * 1.9, tip, step(h, b, 20) - m * 1.2, h - m * 1.2], 'iron', .8, amb=.0, add=-.22, shade=.1); d.crease([step(h, b, 3) - m * .9, step(h, b, 20) - m * .9, step(h, b, 30)], .9, .95, 'iron'); d.flat([step(h, b, 1.5) + m * 2.8, step(h, b, 2.9) + m * 2.6, step(h, b, 2.9) - m * 2.6, step(h, b, 1.5) - m * 2.8], 'iron', .7, amb=.2)
    d.bone(sho, e, 2.3, 1.8, 'flesh'); d.bone(e, h, 1.8, 1.4, 'rag', add=.04); d.bone(h - v2(.1, .1), h + v2(.1, .1), 1.7, 1.7, 'flesh', add=.10)
    # the mantle over his shoulder: long feathers in two rows, then the collar
    for row, (o0, o1, k, l, base) in enumerate(((-5.4, 1.6, 5, 11.5, 2.12), (-4.6, 2.8, 5, 8.0, 2.05), (-3.4, 3.6, 5, 5.2, 1.95))):
        for i in range(k): u = i / (k - 1); r = neck + fw * (o0 + (o1 - o0) * u) + v2(0, (2.4, 1.4, .2)[row] + .9 * abs(u - .5)); q = base - 1.05 * u + (p['lean'] + 1.5) * .6 + p.get('ruff', 0.) * (1 - u * .5); d.flat([r + v2(-1.7, -.9), r + v2(1.7, -.9), step(r, q, l * .62) + v2(1.2, 0), step(r, q, l), step(r, q, l * .62) - v2(1.2, 0)], 'cloak', 1.3, amb=.17 + .03 * row, add=.03, shade=.15)
    a = p['head'] + (p['lean'] + 1.5) * .55 + p['nod']; k = neck + up * 5.2 + v2(1.2, 0); R = lambda x, y: k + rot(v2(x, y), a)
    d.bone(neck + v2(0, -.5), k, 2.2, 2.2, 'cloak'); d.bone(R(-1.5, -.6), R(1.5, -.4), 4.3, 3.7, 'bone', add=.04); d.flat([R(.6, -3.6), R(5.0, -2.7), R(9.4, -.1), R(12.2, 3.8), R(8.8, 2.8), R(4.2, 3.0), R(.6, 3.0)], 'bone', 1.9, amb=.16, add=.02, shade=0); d.flat([R(.4, 2.7), R(4.4, 3.2), R(9.0, 3.7), R(4.2, 4.8), R(.0, 4.0)], 'bone', 1., amb=.0, add=-.16, shade=0); d.crease([R(2.6, 2.9), R(9.4, 3.2)], .8, -.55, 'bone'); d.crease([R(-3.6, -1.6), R(-1.4, -.6), R(-1.8, 1.4)], .6, -.30, 'bone')
    d.flat([R(.6, -2.3), R(3.9, -1.5), R(3.3, 1.1), R(.4, .9)], 'cloak', .6, amb=0, add=-.6, shade=0)
    im = d.done(); z = np.full((H, W), -1, 'i4'); w = p.get('wind', 0.); back = R(-2.4, -2.6)
    for (ox, oy, sz, sd) in ((-1.2, 1.6, 4.4, 5), (0, .6, 6.2, 2)): lay(z, flame(W, H, back[0] + ox, back[1] + oy, sz * glow, t, lean=-.50 - w, seed=sd))
    lay(z, im); ex, ey = R(2.1, -.5); F = KEYS.index('fire') * N; z[int(ey), int(ex)] = F + 5; z[int(ey), int(ex) + 1] = F + 4
    for (ox, oy), q in zip(((0, 0), (1, 0), (0, 1), (1, 1), (0, -1), (1, -1), (-1, 0), (-1, 1), (2, 0), (0, 2), (1, 2)), (5, 5, 4, 4, 4, 3, 3, 3, 3, 2, 2)):
        x_, y_ = int(core[0]) + ox, int(core[1]) + oy
        if im[y_, x_] >= 0: z[y_, x_] = F + q
    
    if hot:                                              # cracks of light in the cloak and the legs
        g = d.n; r = np.random.default_rng(7); q = lambda P: [(int(a), int(b)) for a, b in P]
        for i in (1, 2, 3, 4):
            a = c[i, 1]; pts = [a + (c[i, min(K - 1, 1 + j // 2)] - a) * (j / 7.) * 1.1 + v2(r.normal(0, .9), 0) for j in range(8 if i % 2 else 5)]
            for (x0, y0), (x1, y1) in zip(q(pts), q(pts)[1:]):
                for s_ in range(5): x_, y_ = round(x0 + (x1 - x0) * s_ / 4), round(y0 + (y1 - y0) * s_ / 4); z[y_, x_] = F + (4 if s_ % 3 else 3) if im[y_, x_] >= 0 else z[y_, x_]
    return arc(z, sho, *slash, hot=hot) if slash is not None else z

def arc(z, o, a0, a1, r1=45., fade=0, hot=0):                   # what the blade leaves in the air: thick where it is now, thin where it was
    yy, xx = np.mgrid[0:H, 0:W] + .5; dx, dy = xx - o[0], (yy - o[1]) * 1.22; r = np.hypot(dx, dy); a = np.arctan2(dy, dx); u = (a - a0) / (a1 - a0); mid = r1 - 4.5; w = (np.clip(u, 0, 1) ** 1.2) * (9. - fade * 3.) * np.clip((1.02 - u) * 9, 0, 1); q = (r - mid) / np.maximum(w, .01); m = (u > .02) & (u < 1.02) & (np.abs(q) < 1) & (w > .8)
    s = np.where(q > .35, 5, np.where(q > -.2, 4, np.where(q > -.6, 3, 2))) - fade; k = KEYS.index('fire' if hot else 'bone') * N; z = z.copy(); z[m] = (k + np.clip(s, 1, 5))[m]; return z

def run_pose(t):                                          # eight pictures, two steps. The body falls forward and the legs keep catching it
    def foot(q):                                          # on the ground from the front to the back, then folded up and thrown forward
        q %= 1.
        if q < .30: u = q / .30; return (13.5 - 29. * u, 0., .50 + .85 * u ** 2)      # 29 dots in .30 of the round: he covers 97 dots in a round, and the foot never slides
        u = (q - .30) / .70; return (-15.5 + 29. * (u ** 1.1), 13. * np.sin(np.pi * u) ** .8 * (1 - .30 * u), 1.35 - .9 * u)
    a = 2 * np.pi * t; return pose(hip=20.4 + 1.9 * np.sin(2 * a - 2.6), lean=-1.12 + .04 * np.sin(2 * a), near=foot(t), far=foot(t + .5), arm=(2.35 + .25 * np.sin(a), 2.0 + .2 * np.sin(a)), off=(1.6 + .9 * np.sin(a), .6 + .8 * np.sin(a)), blade=2.90 + .07 * np.sin(2 * a), head=.05, nod=.05 * np.sin(2 * a))
IDLE = pose(hip=20.4, lean=-1.42, near=(4.5, 0, .9), far=(-5.5, 0, .85), arm=(1.75, 1.25), off=(1.5, 1.0), blade=.62, nod=.08)
def moves(hot=0):
    out = {}
    def play(name, ps, times, wind=(0, 0), warm=0, slashes=None, first=None, g=.10, drag=.9, wave=0.):
        p = first or ps[0]; cl = Cloth(tops(p, joints(p)), LENS, fan=FAN)
        for _ in range(60 if not warm else 0): cl.go(tops(p, joints(p)), (0, 0), g, floor=GY - .6)
        cl.t = 0
        for r in range(warm):
            for i, q in enumerate(ps): cl.go(tops(q, joints(q)), wind, g, drag, floor=GY - .6, wave=wave, period=len(ps))
        fr = []
        for i, q in enumerate(ps): w = wind[i] if isinstance(wind, list) else wind; cl.go(tops(q, joints(q)), w, g, drag, floor=GY - .6, wave=wave, period=len(ps)); fr.append((draw({**q, 'wind': -w[0] * 4.5, 'ruff': min(.7, max(0., -w[0] * 2 + w[1] * -.6))}, cl, i, (slashes or {}).get(i), hot), times[i]))
        out[name] = fr
    br = lambda t: mix(IDLE, {**IDLE, 'hip': 19.4, 'lean': -1.38, 'arm': (1.72, 1.20), 'blade': .60, 'nod': .13}, .5 - .5 * np.cos(2 * np.pi * t)); play('idle', [br(i / 8) for i in range(8)], [130] * 8, (-.03, 0), 6, wave=.035)
    play('run', [run_pose(i / 8) for i in range(8)], [60] * 8, (-.24, -.045), 8, wave=.13)
    crouch = pose(hip=13.5, lean=-1.12, near=(5, 0, .7), far=(-6, 0, .7), arm=(2.4, 2.0), off=(2.2, 1.6), blade=2.75, nod=.15); rise = pose(hip=27, lean=-1.28, near=(4, 6, 1.3), far=(-6, 0, 1.4), arm=(2.2, 1.9), off=(2.5, 2.0), blade=2.35, nod=-.18); top = pose(hip=27, lean=-1.38, near=(7, 11, .9), far=(-3, 6, 1.3), arm=(2.5, 2.2), off=(.6, .2), blade=2.75); fall = pose(hip=27, lean=-1.46, near=(5, 3, 1.1), far=(-4, 5, 1.3), arm=(3.0, 3.3), off=(-.3, -.7), blade=3.45, nod=.2)
    play('jump', [crouch, rise, rise, top, top, fall, fall, crouch, mix(crouch, IDLE, .6)], [50, 80, 80, 90, 90, 80, 80, 70, 80], [(0, 0), (-.06, .30), (-.06, .30), (-.06, .0), (-.08, -.16), (-.06, -.34), (-.06, -.34), (0, 0), (0, 0)], first=IDLE)
    back = pose(hip=18., x=-3, lean=-1.74, near=(7, 0, 1.0), far=(-6, 0, .8), arm=(-2.4, -1.9), off=(.5, .1), blade=-2.55, nod=-.05); hit = pose(hip=16.4, x=7, lean=-.98, near=(12, 0, .5), far=(-13, 0, 1.0), arm=(.40, .15), off=(2.6, 2.9), blade=.42, nod=.02); end = pose(hip=16.0, x=7, lean=-1.0, near=(12, 0, .5), far=(-13, 0, 1.0), arm=(1.1, .8), off=(2.6, 2.8), blade=.95, nod=.08)
    play('strike', [mix(IDLE, back, .6), back, hit, end, end, mix(end, IDLE, .5), IDLE], [30, 40, 45, 45, 80, 60, 50], [(.05, 0), (-.05, 0), (-.40, -.22), (-.25, -.05), (-.05, 0), (0, 0), (0, 0)], slashes={2: (-2.1, .80, 47., 0), 3: (-1.4, 1.0, 47., 1), 4: (-.4, 1.1, 47., 2)}, first=IDLE)
    ouch = pose(hip=19, x=-3, lean=-1.95, near=(8, 0, .9), far=(-3, 0, .9), arm=(1.0, .3), off=(.6, -.2), blade=.2, nod=-.35); play('hurt', [ouch, ouch, mix(ouch, IDLE, .5)], [60, 80, 80], (.12, 0), first=IDLE)
    # up and down: the same arm, the same arc, only turned. Down is struck in the air, so the legs are drawn in
    u0 = pose(hip=17.5, lean=-1.30, near=(6, 0, .9), far=(-7, 0, .9), arm=(.9, .4), off=(2.2, 1.8), blade=-.1, nod=-.10); u1 = pose(hip=22.5, lean=-1.66, near=(5, 0, 1.1), far=(-6, 0, 1.2), arm=(-1.75, -1.65), off=(1.9, 1.5), blade=-1.75, nod=-.45); u2 = pose(hip=21.5, lean=-1.68, near=(5, 0, 1.0), far=(-6, 0, 1.1), arm=(-2.3, -2.2), off=(1.8, 1.4), blade=-2.45, nod=-.40)
    play('up', [mix(IDLE, u0, .7), u0, u1, u2, u2, mix(u2, IDLE, .5), IDLE], [30, 40, 45, 45, 80, 60, 50], [(0, 0), (0, 0), (-.05, .30), (0, .12), (0, 0), (0, 0), (0, 0)], slashes={2: (.35, -2.2, 47., 0), 3: (-.4, -2.6, 47., 1), 4: (-1.5, -2.75, 47., 2)}, first=IDLE)
    d0 = pose(hip=29, lean=-1.30, near=(6, 12, .8), far=(-2, 10, 1.0), arm=(-.6, -.2), off=(2.6, 2.4), blade=-.35, nod=.15); d1 = pose(hip=29, lean=-1.22, near=(4, 15, .6), far=(-6, 13, .9), arm=(1.45, 1.6), off=(2.9, 3.0), blade=1.62, nod=.30); d2 = pose(hip=29, lean=-1.26, near=(4, 14, .6), far=(-6, 12, .9), arm=(1.95, 2.2), off=(2.8, 2.9), blade=2.30, nod=.28)
    play('down', [mix(top, d0, .6), d0, d1, d2, d2, mix(d2, fall, .5), fall], [30, 40, 45, 45, 80, 60, 50], [(-.05, 0), (-.05, 0), (-.05, -.34), (-.05, -.3), (-.05, -.3), (-.05, -.3), (-.06, -.34)], slashes={2: (-.25, 2.0, 47., 0), 3: (.5, 2.5, 47., 1), 4: (1.3, 2.7, 47., 2)}, first=top)
    dash = pose(hip=17, x=2, lean=-.52, near=(-7, 4, 1.5), far=(-13, 8, 1.7), arm=(2.9, 3.0), off=(3.1, 3.2), blade=3.12, nod=-.12); play('dash', [mix(run_pose(.2), dash, .6), dash, {**dash, 'x': 3}, dash], [30, 40, 40, 60], (-.62, -.05), first=run_pose(.2))
    kneel = pose(hip=11.5, lean=-1.50, near=(8, 0, .5), far=(-7, 0, .35), arm=(1.2, .6), off=(.9, .2), blade=.35, nod=.30); play('kneel', [mix(IDLE, kneel, .6), kneel, {**kneel, 'nod': .22}, {**kneel, 'nod': -.25, 'arm': (.7, .1), 'off': (.3, -.5)}, {**kneel, 'nod': -.40, 'arm': (.4, -.3), 'off': (.0, -.8)}], [80, 140, 140, 120, 160], (0, .02), first=IDLE)
    low = pose(hip=8.5, x=2, lean=-.80, near=(7, 0, .4), far=(-9, 0, .3), arm=(1.3, .7), off=(1.2, .6), blade=.10, nod=.55); flat = pose(hip=5.5, x=4, lean=-.28, near=(-3, 0, .2), far=(-10, 0, .2), arm=(.6, .1), off=(.9, .2), blade=.03, nod=.35); play('dead', [ouch, mix(ouch, kneel, .6), kneel, mix(kneel, low, .6), low, flat, flat], [90, 90, 260, 90, 200, 90, 400], (0, 0), first=IDLE)
    wall = pose(hip=22, x=6, lean=-1.42, near=(8, 6, 1.5), far=(5, -1, 1.6), arm=(2.4, 2.2), off=(-.6, -1.0), blade=2.6, nod=-.05); play('wall', [wall, {**wall, 'nod': .02}], [140, 140], (-.03, .16), first=wall)
    return out

def strip(mv, k=4, bg=(70, 72, 84)):
    n = max(len(v) for v in mv.values()); im = Image.new('RGB', (W * n, H * len(mv)), bg)
    for j, v in enumerate(mv.values()):
        for i, (c, _) in enumerate(v): q = Image.fromarray(rgba(c)); im.paste(q, (i * W, j * H), q)
    return im.resize((im.width * k, im.height * k), Image.NEAREST)
if __name__ == '__main__': strip(moves(), int(sys.argv[2]) if len(sys.argv) > 2 else 2).save(sys.argv[1])
