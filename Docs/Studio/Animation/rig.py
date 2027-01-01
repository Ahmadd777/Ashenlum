# The hero as a small rig: pelvis, chest and neck, legs and arms of two bones, a cloak of four hanging strands that is really simulated, and the stamps of
# small_hero.py (skull, flame, chest light, arc) laid on it unchanged. Everything comes out in the same letters, so palette and sheets stay the same.
# x right, y down, 0 0 is the foot point, a standing sole lies in row 0. A dot i covers i..i+1, so its middle is i+.5
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'Tools', 'art', 'pixel'))
import small_hero as H
from small_hero import W, OX, OY, SK, CORE, FL, lay, arc
from small import grid, rgba
from scipy import ndimage as nd
HH = H.H; YY, XX = np.mgrid[0:HH, 0:W] + .5; XX = XX - OX; YY = YY - OY
V = lambda *a: np.array(a, float)
def rot(v, a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return V(v[0] * c - v[1] * s, v[0] * s + v[1] * c)
def new(): return np.full((HH, W), '.', '<U1')

# front-on and three-quarter skull, only for the tenth of a second in which he turns round. Same bone, same socket, same ember
SK.setdefault('F', (grid('''
..wwwwww.
.Wwwwwwww
bwwwwwwww
bwkkwwkkw
bwkywwkyw
sbkkwwkks
.sbbwwbs.
..sbwws..
...bww...
...sww...
....sw...
'''), 1, 2)); SK.setdefault('f', (grid('''
..wwwwww.
.Wwwwwwww
bwwwwwwww
bwkwwwwkw
bwkkwwkkw
sbkywwkys
.sbswwbs.
..sswws..
...sww...
...sww...
....sw...
'''), 1, 2)); SK.setdefault('Q', (grid('''
.Wwwww...
bwwwwwww.
bwwwwwwww
bwkkkwwwk
sbkkykwww
sbbkkswww
.ssbbbkww
...sss.ww
.......sw
........s
'''), 1, 2))

# ---------- shapes
def seg(a, b): d = b - a; L = max(1e-6, d @ d); u = np.clip(((XX - a[0]) * d[0] + (YY - a[1]) * d[1]) / L, 0, 1); return np.hypot(XX - a[0] - d[0] * u, YY - a[1] - d[1] * u), u
def limb(a, b, ra, rb): r, u = seg(a, b); return r < ra + (rb - ra) * u
def poly(P):
    P = np.asarray(P); m = np.zeros(XX.shape, bool); x0, y0 = P[-1]
    for x1, y1 in P:
        if y0 != y1: m ^= ((y0 > YY) != (y1 > YY)) & (XX < (x1 - x0) * (YY - y0) / (y1 - y0 + 1e-12) + x0)
        x0, y0 = x1, y1
    return m
def knee(a, c, L1, L2, side=1):
    d = c - a; D = np.hypot(*d); D2 = min(D, (L1 + L2) * .995); c = a + d * D2 / max(D, 1e-6); d = c - a; q = (L1 * L1 - L2 * L2 + D2 * D2) / (2 * D2); h = np.sqrt(max(0, L1 * L1 - q * q)); e = d / D2; return a + e * q + V(e[1], -e[0]) * h * side, c
def line(g, a, b, c):                                       # a clean line: exactly one dot for every step on its long side
    k = 0 if abs(b[0] - a[0]) >= abs(b[1] - a[1]) else 1; p, q = (a, b) if a[k] < b[k] else (b, a); m = (q[1 - k] - p[1 - k]) / max(1e-6, q[k] - p[k])
    for t in range(int(np.floor(p[k])), int(np.floor(q[k])) + 1): o = int(np.floor(p[1 - k] + m * (t + .5 - p[k]))); x, y = (t, o) if k == 0 else (o, t); g[y + OY, x + OX] = c

THIGH, SHIN = 7.8, 8.2
def leg(g, hip, ball, heel, near, up=0):                    # ball: where the front of the sole is. heel: how far the heel is lifted, in degrees. 0 flat, 90 on the toe
    thigh, lit, shin, toe = ('d', 'm', 'h', 'b') if near else ('k', 'k', 'H', 'H')
    ank = ball + rot((-2.6, -1.3), heel); k, ank2 = knee(hip, ank, THIGH, SHIN); ball = ball + (ank2 - ank); ank = ank2
    g[limb(k, ank, 1.45, 1.05)] = shin
    if heel < 12 and ball[1] > -.2:                         # flat on the floor: always the same five dots
        x = int(np.floor(ball[0])); g[OY, x - 4 + OX:x + 1 + OX] = shin; g[OY, x + OX] = toe; g[OY - 1, x - 3 + OX:x - 1 + OX] = shin
    else:
        g[limb(ank + rot((-.9, .6), heel), ball, .95, .75)] = shin; g[int(np.floor(ball[1])) + OY, int(np.floor(ball[0])) + OX] = toe
    g[limb(hip, k, 2.9, 1.9) | limb(k, k + (ank - k) * .34, 1.8, 1.5)] = thigh; r, u = seg(hip, k)
    if near:
        d = k - hip; nx, ny = d[1], -d[0]
        if ny > 0: nx, ny = -nx, -ny
        n = V(nx, ny) / max(1e-6, np.hypot(nx, ny)); g[limb(hip + n * 1.0 + d * .3, k + n * .7, .75, .6) & (g == 'd')] = 'm'; kx, ky = (k + V(.9, .6)); j, i = int(np.floor(ky)) + OY, int(np.floor(kx)) + OX
        if g[j, i] in 'dm': g[j, i] = 'e'
    return g
def hand(g, p): x, y = int(np.floor(p[0])), int(np.floor(p[1])); return lay(g, grid('hb\nhh'), x - 1, y - 1)
def arm(g, sh, ha, near, side=-1):
    r = np.clip(np.hypot(*(ha - sh)) / 2 + .1, 5.2, 7.); e, ha = knee(sh, ha, r, r, side); c = 'm' if near else 'k'
    g[limb(sh, e, 1.7, 1.45) | limb(e, ha, 1.45, 1.1)] = 'd' if near else 'k'
    if near: n = V(-.3, -.8); g[limb(sh + n, e + n, .8, .7) & (g == 'd')] = c
    hand(g, ha) if near else lay(g, grid('hh\nHh'), int(np.floor(ha[0])) - 1, int(np.floor(ha[1])) - 1); return ha
# ---------- how near death he is: 0 whole, 1 burning, 2 cracked. Nothing here adds or takes away a dot of cloth, limb, blade or arc: only colours change, so the outline stays what the hit boxes were made for
SHAFT0 = H.shaft; COLD = False                                                # True while his fire goes out: the steel is pale again
def between_flames(k, q=.8):                               # the flame between the small one and the great one: the great one drawn smaller, each colour as a surface inside the other, its root where theirs is
    f, fx, fy = FL[1][k]; h, w = f.shape; hh, ww = int(np.ceil(h * q)) + 2, int(np.ceil(w * q)) + 2; x0, y0 = int(np.floor(fx * q)), int(np.floor(fy * q)); g = np.full((hh, ww), '.', '<U1')
    yy, xx = np.mgrid[0:hh, 0:ww] + .5; at = [(yy + y0) / q - fy - .5, (xx + x0) / q - fx - .5]; lab, n = nd.label(f != '.', np.ones((3, 3))); z = np.bincount(lab.ravel()); z[0] = 0; big = z[lab] == z.max()
    for s, c, lim in (('royW', 'r', .42), ('oyW', 'o', .5), ('yW', 'y', .5), ('W', 'W', .62)): g[nd.map_coordinates(nd.gaussian_filter((np.isin(f, list(s)) & big).astype(float), .5), at, order=1, cval=0) > lim] = c
    for j, i in zip(*np.nonzero(~big & (f != '.'))):        # the sparks above it
        a, b = int((j + fy + .5) * q - y0), int((i + fx + .5) * q - x0)
        if 0 <= a < hh and 0 <= b < ww and (i + j) % 2 == 0: g[a, b] = f[j, i]
    return g, x0, y0
FL = (*FL, {k: between_flames(k) for k in FL[1]})
def lit(hot): return int(hot == 1)
BONE = dict(L=((5, 1), (6, 2), (6, 3), (7, 4)), U=((7, 1), (6, 2), (6, 3)), D=((4, 1), (5, 2), (6, 3), (6, 4)), O=((6, 1), (6, 2), (7, 3)), B=((7, 2), (6, 3), (6, 4)), F=((4, 1), (5, 2), (4, 3)), f=((4, 1), (5, 2), (4, 3)), Q=((4, 1), (5, 2), (6, 3)))
def crack(g, pts, on, cs):                                  # a line of light, only where what is cracked can be seen
    P = []
    for a, b in zip(pts, pts[1:]): a, b = np.floor(a), np.floor(b); m = int(max(1, *abs(b - a))); P += [tuple(np.floor(a + (b - a) * i / m + .5).astype(int)) for i in range(m)]
    P.append(tuple(np.floor(pts[-1]).astype(int))); n = len(P)
    for i, (x, y) in enumerate(P):
        j, k = y + OY, x + OX
        if 0 <= j < HH and 0 <= k < W and g[j, k] in on: g[j, k] = cs[0] if i in (0, n - 1) else cs[2] if abs(i - n // 2) < 2 else cs[1]
def skullcrack(g, k, sx, sy, hot):
    w = SK[k[-1]][0].shape[1]; crack(g, [(sx + (w - 1 - x if k[0] == '-' else x), sy + y) for x, y in BONE[k[-1]]], 'wWb', 'orr')
def bodycrack(g, c, t, b, hang, hot):                       # out of the chest up and down, and one down the cloak; hang: its line
    cs = 'roo' if hot == 2 else 'ooy'
    for L in (((0, 3), (1, 4), (.6, 5), (1.6, 6)), ((0, -3), (-1, -4), (-.4, -5), (-1.2, -6))): crack(g, [c + b * u + t * v for u, v in L], 'kdmlHs', cs)
    if hang is not None and len(hang):
        d = hang[-1] - hang[0]; d = d / max(1e-6, np.hypot(*d)); n = V(d[1], -d[0]); q = hang[np.linspace(0, len(hang) - 1, 5).astype(int)]; crack(g, [p + n * o for p, o in zip(q, (0, 1.2, -.9, .9, -.3))], 'kdmlHs', cs)
def shaft(hand, way, back, ahead, hot=0):                   # burning: the head of the spear is gold, and the wood glows as far as a hand below it
    g = SHAFT0(hand, way, back, ahead)
    if not hot or COLD: return g
    d = V(*way) / np.hypot(*way); t = (XX - hand[0]) * d[0] + (YY - hand[1]) * d[1]; head = t > ahead - 9.3; on = np.isin(g, list('iw'))
    if hot == 1: g[on & head] = 'y'; g[on & head & (t > ahead - 2.2)] = 'W'; g[(g == 'i') & (t > ahead - 20)] = 'o'; g[(g == 'k') & head] = 'o'
    else: g[on & head & (t > ahead - 4)] = 'y'
    return g
def sword(g, ha, ang, L=20, hot=0):                               # lit edge above, black under it, the point bright. ang: degrees, or the point itself
    if np.ndim(ang): b = np.asarray(ang, float) + .5; d = (b - ha) / np.hypot(*(b - ha)); a = ha + d * 1.6
    else: d = rot((1, 0), ang); a, b = ha + d * 1.6, ha + d * L
    o = V(0, 1) if abs(d[0]) >= abs(d[1]) * .8 else V(1, 0)
    hot = 0 if COLD else hot; line(g, a + o, b - d + o, 'o' if hot == 1 else 'k'); line(g, a, b, 'y' if hot == 1 else 'i')
    if hot == 2: line(g, b - d * 5, b, 'y')
    g[int(np.floor(b[1])) + OY, int(np.floor(b[0])) + OX] = 'W'; return g

# ---------- the cloak. Four strands hang from the shoulders, from his back (0) to his side (3), six points each, and hold on to each other. Seen from him: the air comes at him with the speed he has
# Each strand is a chain of its own, so nothing can tangle; how far the sheets lie apart is added afterwards, across the way the cloth flows.
NS, NP = 4, 7; LEN = V(26, 22.5, 24, 19); WIDE = np.stack([-4.6 * np.linspace(0, 1, NP) ** .55, .4 * np.linspace(0, 1, NP), 2.4 * np.linspace(0, 1, NP), 5.2 * np.linspace(0, 1, NP) ** .9])
# How it falls when no air moves it: the four strands traced from the hand-drawn standing picture, from the neck. The simulation moves round this shape
FALL = np.array([[(-3, -.3), (-8, 1.2), (-10.8, 4.5), (-11.3, 8.5), (-11.6, 11.5), (-13.2, 14.5), (-14.5, 17.5)], [(-3, 1), (-4.6, 4), (-5.2, 7), (-5.8, 10), (-6.6, 13), (-7.6, 15.5), (-8.8, 17.5)], [(-1, 2), (-2, 5), (-2.4, 8), (-3, 10.5), (-3.6, 12.5), (-4.6, 14.5), (-5.6, 16.5)], [(1, 3), (1.6, 5), (2, 7), (1.8, 9), (1.2, 10.5), (.4, 12), (-.4, 13.5)]], float)
class Cloak:
    def __init__(s, P): a = s.top(P); s.p = a[:, None] + np.arange(NP)[None, :, None] * V(-.2, 1) * (LEN / (NP - 1))[:, None, None]; s.v = np.zeros_like(s.p); s.t = 0.; s.P = P; s.w = 0.; s.len = .84; s.calm = 1.
    @staticmethod
    def top(P):
        h, n = P['hip'], P['neck']; t = (n - h) / np.hypot(*(n - h)); b = V(t[1], -t[0]); return np.array([n + b * 1.4 + t * 1.4, n + b * 2.0 - t * .6, n + b * 1.6 - t * 3.0, n + b * .8 - t * 5.0])
    def step(s, P, vel, acc, dt, flut=1., freq=5.5, sag=560., front=0.):
        a = s.top(P); s.p = s.p + (a.mean(0) - s.p[:, 0].mean(0)) * np.linspace(1, .55, NP)[None, :, None]; air = -np.asarray(vel, float); rel = air - s.v; sp = np.hypot(rel[..., 0], rel[..., 1])[..., None]; j = np.arange(NP)[None, :]; i = np.arange(NS)[:, None]; w = s.w = np.hypot(*air); s.P = P; s.calm += ((0. if P.get('air') and not P.get('keep') else float(np.interp(w, [70, 190], [1, 0]))) - s.calm) * min(1, dt * (11 if w < 130 else 13))
        f = (1.6 + .034 * sp) * rel; f[..., 1] += sag; f -= np.asarray(acc, float)
        n = V(-air[1], air[0]) / max(w, 1); f += (np.sin(2 * np.pi * freq * s.t - j * .7 - i * .55) * (j / NP) * w * 5 * flut)[..., None] * n      # a wave runs down the cloth
        s.up = .55 + 2.9 * np.clip(-air[1] / 320, 0, 1)        # how high a point may fly: along his back in the wind of a run, over his head only when he falls
        old = s.p.copy(); s.v += f * dt; x = s.p + s.v * dt; s.len += (np.interp(w, [60, 200], [.84, 1]) - s.len) * min(1, 9 * dt); L = (LEN * s.len / (NP - 1))[:, None]; x[:, 0] = a      # at rest it falls in folds and is shorter, in the wind it is pulled out
        for _ in range(4):
            for q in range(NP - 1): d = x[:, q + 1] - x[:, q]; r = np.hypot(d[:, 0], d[:, 1])[:, None]; x[:, q + 1] = x[:, q] + d * L / np.maximum(r, 1e-6)      # every link keeps its length, from the shoulder outwards
            d = x[:, 2:] - x[:, :-2]; r = np.hypot(d[..., 0], d[..., 1])[..., None]; x[:, 2:] += d * np.maximum(0, 1.86 * L[:, :, None] / np.maximum(r, 1e-6) - 1) * .3      # cloth this thick does not fold up on itself
            x[..., 1] = np.minimum(x[..., 1], 99. if P.get('air') and not P.get('keep') else .4); h = P['hip']; lim = np.interp(x[..., 1], [P['neck'][1], h[1], 0], [P['neck'][0] + 1, h[0] + 1, h[0] + 1]) + front; top = P['neck'][1] + 1.5 - s.up * j; x[..., 1] = np.maximum(x[..., 1], top); x[..., 0] = np.where(x[..., 1] > P['neck'][1], np.minimum(x[..., 0], lim), x[..., 0]); x[:, 0] = a      # the floor, and his body is in the way
        d = np.diff(x, axis=1); d /= np.maximum(np.hypot(d[..., 0], d[..., 1])[..., None], 1e-6); d += (d.mean(0) - d) * min(.5, 45 * dt); d /= np.maximum(np.hypot(d[..., 0], d[..., 1])[..., None], 1e-6); x[:, 1:] = a[:, None] + np.cumsum(d * L[:, :, None], 1)      # the sheets take their direction from each other, so they never cross
        mix = 70 * dt; s.p = x; v = np.clip((x - old) / dt, -600, 600); v[:, 1:-1] = v[:, 1:-1] * (1 - 2 * mix) + (v[:, :-2] + v[:, 2:]) * mix; v[:, -1] = v[:, -1] * (1 - mix) + v[:, -2] * mix; s.v = v; s.t += dt
    @property
    def blown(s):
        d = np.gradient(s.p, axis=1); d = d * .5 + d.mean(0)[None] * .5; d /= np.maximum(np.hypot(d[..., 0], d[..., 1])[..., None], 1e-6); fl = 1. if s.P.get('air') else np.clip(-s.p[..., 1] / 7, .3, 1)[..., None]; x = s.p + fl * np.stack([d[..., 1], -d[..., 0]], -1) * (WIDE * np.interp(np.abs(s.v).mean() + s.w, [0, 200], [1.35, 1]))[..., None]; x[..., 1] = np.minimum(x[..., 1], 99. if s.P.get('air') and not s.P.get('keep') else .4); return x
    @property
    def x(s):
        x = s.blown; c = s.calm
        if c < .02: return x
        P = s.P; n = P['neck']; k = np.clip(-n[1] / 17, .35, 1.1); hang = s.p[:, :1] + np.arange(NP)[None, :, None] * V(-.05, 1) * (LEN * s.len / (NP - 1))[:, None, None]; d = np.clip((s.p - hang)[..., 0], -7, 7)
        y = FALL * V(1 + (1 - k) * 1.0, k) + n; y[..., 0] += d * .8 * np.linspace(0, 1, NP)[None]; y[..., 1] -= np.abs(d) * .12; y[..., 1] = np.minimum(y[..., 1], .4); return x * (1 - c) + y * c
def fine(p, n=5):                                           # a smooth line through the points
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(q) - 2):
        for u in np.arange(n) / n: a, b, c, d = q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o + [p[-1]])
def track(g, P, c, inside=None):
    for p in P:
        j, k = int(np.floor(p[1])) + OY, int(np.floor(p[0])) + OX
        if inside is None or inside[j, k]: g[j, k] = c
def cloth(g, x):
    S = [fine(x[i]) for i in range(NS)]; n = len(S[0]); M = []
    for i in range(3):                                      # three sheets; between two tips the hem is torn in a little
        a, b = S[i], S[i + 1]; e = (6, 13, 6)[i]; dip = (a[-e] + b[-e]) / 2; M.append(poly(np.vstack([a, [dip], b[::-1]])))
    whole = M[0] | M[1] | M[2]; was = g.copy()
    g[M[2]] = 'd'; track(g, ((S[2] + S[3]) / 2)[int(n * .4):], 'k', M[2])
    g[M[1]] = 'k'; mid = (S[1] * .35 + S[2] * .65); track(g, mid[int(n * .2):int(n * .95)], 'd', M[1]); g[M[1] & poly(np.vstack([S[1], mid[::-1]]))] = 'd'
    g[M[0]] = 'm'; low = S[0] * .2 + S[1] * .8; g[M[0] & poly(np.vstack([low[int(n * .5):], S[1][:int(n * .5):-1]]))] = 'd'
    wide = np.hypot(*(S[0][n // 2] - S[1][n // 2])) > 4.6 and S[0][n // 2, 1] > S[0][0, 1] + 3      # hanging full: one clear fold runs down the middle of it
    if wide: track(g, (S[0] * .42 + S[1] * .58)[int(n * .22):int(n * .9)], 'd', M[0]); track(g, (S[0] * .3 + S[1] * .7)[int(n * .6):], 'k', M[0])
    up = nd.binary_erosion(M[0], [[0, 1, 0], [1, 1, 1], [0, 1, 0]]); edge = M[0] & ~up; d0 = np.full(XX.shape, 99.); u0 = np.zeros(XX.shape)
    for q in range(n):                                      # which dots of the edge belong to the strand on his back, and how far down they are
        r = np.hypot(XX - S[0][q, 0], YY - S[0][q, 1]); z = r < d0; d0[z] = r[z]; u0[z] = q / (n - 1)
    d1 = np.min([np.hypot(XX - p[0], YY - p[1]) for p in S[1]], 0); g[edge & (d0 <= d1) & (u0 > (.06 if wide else .34))] = 'l'; g[M[0] & (u0 > .97) & (d0 < 1.3)] = 'l'
    lab, k = nd.label(whole, np.ones((3, 3))); big = np.bincount(lab.ravel()); big[0] = 0      # no loose dot of cloth beside him
    for c in range(1, k + 1):
        if big[c] < 5 or big[c] < big.max() * .1: g[lab == c] = was[lab == c]
    return g, whole

def warm(g, z, x, y, n):                                    # a big light warms the cloth round it, as small_hero.draw() has it
    if not n: return
    m = np.zeros(g.shape, bool); m[y + OY:y + OY + z.shape[0], x + OX:x + OX + z.shape[1]] = z != '.'; c = np.isin(g, list('kdml'))
    for l, k in (('H', 1 + n), ('s', 1)): g[nd.binary_dilation(m, iterations=k) & c] = l
def sheath(U, q, an):                                       # the katana in its sheath: two pale dots of the grip's binding, and the guard
    d = rot((1, 0), an); line(U, q + V(0, 1), q + d * 17 + V(0, 1), 'k'); line(U, q, q + d * 17, 'e'); e = q + d * 17; U[int(np.floor(e[1])) + OY, int(np.floor(e[0])) + OX] = 'i'
    for t, c in ((1, 'k'), (2, 'k'), (3, 'i'), (4, 'k'), (5, 'i'), (6, 'k')): z = q - d * t; j, i = int(np.floor(z[1])) + OY, int(np.floor(z[0])) + OX; U[j, i] = c; U[j + 1, i] = 'k'
    U[int(np.floor(q[1])) + OY - 1:int(np.floor(q[1])) + OY + 2, int(np.floor(q[0])) + OX] = 'i'
# ---------- one picture. P: hip, neck, head (skull letter and its corner from the neck), feet (ball, heel) near and far, hands near and far, blade angle, flame (kind, number), core
def draw(P, x, hot=0, wear='sword', parts=False):
    o = np.floor(P['hip']) + .5 - P['hip']; P = dict(P, hip=P['hip'] + o, neck=np.floor(P['neck'] + o) + .5, hn=P['hn'] + o, hf=P['hf'] + o); x = x + o      # the whole upper body moves by whole dots, so nothing in it shimmers
    if not P.get('air') or P.get('keep'): x = np.minimum(x, [999, .5])
    if P.get('wall'): x = np.maximum(x, [-7.4, -999])
    hip, neck = P['hip'], P['neck']; L = new(); U = new(); P = dict(P); katana = None
    if wear == 'katana' and P.get('tip') is None:           # in its sheath at his hip, the hand on it
        up = (neck - hip) / np.hypot(*(neck - hip)); lean = np.degrees(np.arctan2(up[0], -up[1])); g0 = P['blade'] if P['blade'] is not None else 160; an = np.clip(154 + lean * .5 + (g0 - 160) * .06, 148, 186); katana = (hip + V(4.5, -2), an); P['hn'] = katana[0] + V(.5, 0); P['behind'] = 0
    spear = wear == 'spear' and P.get('blade') is not None and P.get('tip') is None
    if spear:
        g0 = P['blade']; an = -86.5 if g0 == 90 and P.get('long', 20) < 12 else np.interp(g0, [26, 168, 210], [-86.5, -12, 26]); low = not P.get('air') or P.get('keep'); up = an < -60 and low; ha0 = P['hn']; z = shaft(tuple(ha0), tuple(rot((1, 0), an)), -ha0[1] - .5 if up else 20, 46 + ha0[1] if up else 34, hot)
        if low: z[OY:] = '.'
        lay(U, z, -OX, -OY)
    if P.get('thrust'): lay(U, shaft(*P['thrust'], hot), -OX, -OY)
    if P.get('wings') is not None: lay(U, P['wings'], -OX, -OY)
    leg(L, hip + V(.6, 0), *P['far'], False); leg(L, hip + V(-.4, 0), *P['near'], True)
    t = (neck - hip) / np.hypot(*(neck - hip)); b = V(t[1], -t[0]); sh = neck - t * 2.2
    k, hx, hy = P['head']; t0, cx, cy = SK[k[-1]]; sx, sy = int(np.floor(neck[0] + hx)), int(np.floor(neck[1] + hy)) + (k[-1] in 'LFQf' and hy <= -7.9)      # the skull sits on the shoulders, no air between
    fl = P['flame']; f, fx, fy = FL[hot][fl[0], fl[1]]
    if k[0] == '-': lay(U, f[:, ::-1], sx + t0.shape[1] - cx - fx - f.shape[1], sy + cy + fy)
    else: lay(U, f, sx + cx + fx, sy + cy + fy)
    arm(U, sh - b * .8, P['hf'], False, P.get('bf', -1))
    U[limb(hip, neck - t * 2, 2.9, 3.0)] = 'k'; U[limb(hip - t * 1 + b * .8, neck + b * .8 - t * 3, 1.9, 2.0)] = 'd'
    ha = P['hn']; blade = wear in ('sword', 'katana' if P.get('tip') is not None else '') and P.get('blade') is not None
    if P.get('behind'): arm(U, sh + b * .6, ha, True, P.get('bn', -1)); cloth(U, x)
    else: cloth(U, x); arm(U, sh + b * .2, ha, True, P.get('bn', -1))
    if blade and P.get('tip') is None and not P.get('air'):  # on the ground the point never goes into the floor: it is lifted until it only touches
        g0 = P['blade']; L0 = P.get('long', 20); y = ha[1] + rot((L0, 0), g0)[1]
        if y > -.5: q = np.degrees(np.arcsin(np.clip((-.5 - ha[1]) / L0, -1, 1))); P['blade'] = q if np.cos(np.radians(g0)) >= 0 else 180 - q
    if katana:
        sheath(U, *katana)
    if P.get('lost') and wear == 'spear': z = shaft((10.5, -.5), (1, 0), 10, 34); z[OY:] = '.'; lay(L, z, -OX, -OY)
    if P.get('lost') and wear in ('sword', 'katana'): line(L, V(10.5, -.5), V(27.5, -.5), 'i'); line(L, V(10.5, .5), V(26.5, .5), 'k')
    if blade: sword(U, ha, P['tip'] + o if P.get('tip') is not None else P['blade'], P.get('long', 20), hot)
    if not katana: hand(U, ha)
    c = hip + (neck - hip) * .52 - b * 2.0; z, ox, oy = CORE[P.get('core', 0) + lit(hot)]; warm(U, z, int(np.floor(c[0])) + ox, int(np.floor(c[1])) + oy, P.get('core', 0) + lit(hot)); lay(U, z, int(np.floor(c[0])) + ox, int(np.floor(c[1])) + oy)
    if hot: y = (fine(x[0]) * .5 + fine(x[1]) * .5); n = len(y); bodycrack(U, c, t, b, y[int(n * .3):int(n * .72)], hot)
    lay(U, t0[:, ::-1] if k[0] == '-' else t0, sx, sy)
    if hot: skullcrack(U, k, sx, sy, hot)
    if not P.get('air'): L[OY + 1:] = '.'; U[OY + 1 + (P.get('tip') is not None):] = '.'      # nothing of him is under the floor; only the black edge of a blade that struck it
    if P.get('mirror'):
        for g in (U, L): z = g[:, :2 * OX][:, ::-1].copy(); g[:] = '.'; g[:, :2 * OX] = z
    if parts: return U, L
    return lay(L, U, -OX, -OY)

import inspect
WG = dict(H.__dict__); exec(inspect.getsource(H.wings).replace('def wings(k):', 'def flap(f):').replace('f = (0, 1.6, -1.2)[k]', 'pass'), WG)
def wings(f, wide=1.):                                      # his open cloak as it was, with the hem free to stand anywhere between. wide < 1: still opening
    g = WG['flap'](f); z = new(); ii = np.floor((XX - 2) / wide + 2 + OX).astype(int); jj = np.clip(np.floor(YY + OY - (1 - wide) * 6), 0, HH - 1).astype(int); ok = (ii >= 0) & (ii < W); z[ok] = g[jj[ok], ii[ok]]; return z
