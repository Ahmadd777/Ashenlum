# The tongue of fire which every burning blow throws, its splash on a wall, its small spark, and the dry brush it sets alight.
#   python3 tongue_fx.py   -> hero/FireTongue.png,.json (tongues, splash, lick), hero/tongue_places.json (where it starts), hero/DryBrush.png,.json
# A tongue is drawn along its own line: first the curve of the edge, then straight on. 0 0 is the tip of the arc on the axis of the blow, 64 dots further is its end. It stays in the world.
import json, numpy as np, tier_fx as X
from PIL import Image
from scipy.interpolate import PchipInterpolator as PI
N, C = 176, 88; X.N, X.C = N, C; X.YY, X.XX = np.mgrid[0:N, 0:N] - float(C); XX, YY = X.XX, X.YY; OUT = X.OUT
new, tongue, bits = X.new, X.tongue, X.bits; TM = (50, 35, 40, 55)
X.COL.update(d='2b2028', b='4a3530', s='7a5a42', S='a8845a', g='3a3640', G='5c5862', l='8a8690')
def line(P, n=400):                                         # smooth through the given points, by length
    P = np.array(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, s[-1], n); q = np.c_[PI(s, P[:, 0])(u), PI(s, P[:, 1])(u)]; return q
# the line of each blow, drawn as if thrown to the right (along, across). across: y down. Up and down are turned afterwards
WAY = dict(
  side1=dict(P=[(-5, -19), (-1, -9), (7, -2), (22, 1.5), (40, -.5), (54, -3), (64, -2)], w=5.4, s=1),         # the edge comes down: the fire is flung down and out, and its end lifts
  side2=dict(P=[(-6, 17), (-1, 8), (7, 3), (22, 0), (40, .5), (54, -2), (64, -5)], w=5.2, s=-1),      # the edge comes up: the other way round, its end keeps climbing
  side3=dict(P=[(-6, -22), (0, -10), (8, -2.5), (22, .5), (40, -.5), (54, 0), (64, -1)], w=6.2, s=1),            # the heavy one: broader, lower, two ends
  up=dict(P=[(-9, 20), (-2, 11), (7, 3), (22, -1), (40, -2), (54, 1), (64, 0)], w=5.2, s=-1),
  down=dict(P=[(-8, 19), (-2, 10), (7, 3), (22, -1.5), (40, -1), (54, 1.5), (64, 1)], w=5.2, s=-1))
def body(L, a, b, w, cols, k, wob=0., ph=0., peak=.15):      # the fire between a and b (0 root, 1 end) of a line: thick soon, long thin end; its edges wave against each other so that it is never a beam
    m = [np.zeros((N, N), bool) for _ in cols]; n = len(L); T = np.gradient(L, axis=0); T /= np.hypot(*T.T)[:, None]; D = []
    for i in range(int(a * (n - 1)), int(b * (n - 1)) + 1):
        u = (i / (n - 1) - a) / max(1e-6, b - a); r = w * np.interp(u, (0, .08, peak, .5, .75, 1), (.5, .85, 1, .8, .46, .12)); nx, ny = -T[i, 1], T[i, 0]
        e = wob * np.sin(u * 15 + ph) * min(1, u * 3); q = 1 + .3 * np.sin(u * 23 + ph * 2) * (u > .15); D.append((L[i, 0] + nx * e, L[i, 1] + ny * e, r * q, u))
    g = k
    for j, c in enumerate(cols):
        for x, y, r, u in D:
            r = r - j * 1.2
            if r > .4 and (c != 'W' or u < .5) and (c != 'y' or u < .8): m[j] |= (XX - x) ** 2 + (YY - y) ** 2 < r * r
        g[m[j]] = c
    return g
def at(L, u): i = int(u * (len(L) - 1)); d = L[min(i + 6, len(L) - 1)] - L[i - 6]; return L[i, 0], L[i, 1], -np.degrees(np.arctan2(d[1], d[0]))
def thrown(name):
    q = WAY[name]; L = line(q['P']); s, w = q['s'], q['w']; v = []
    def lick(g, u, side, l, t, cols='roy', off=.5, turn=24): x, y, a = at(L, u); tongue(g, x, y + side * t * off, a - side * turn, l, t, side * turn * 1.5, cols)
    # 1: all of it at once, white where it left the blade
    g = new(); lick(g, .34, s, 19, 3.4); lick(g, .52, -s, 17, 3., 'roy'); lick(g, .70, s, 13, 2.3, 'ro')
    if name == 'side3': lick(g, .45, s, 32, 4.2, 'royW', .8, 10)
    body(L, 0, 1, w, 'royW', g, .9, .4); v.append(g)
    # 2: still as far, but it has let go of the blade; hollow behind
    g = new(); lick(g, .42, s, 20, 3.2, turn=32); lick(g, .60, -s, 18, 2.9, 'roy', turn=30)
    if name == 'side3': lick(g, .52, s, 28, 3.8, 'roy', 1.1, 12)
    for u, k, l, t in ((.40, s, 17, 3.2), (.33, -s, 12, 2.5)): x, y, a = at(L, u); tongue(g, x, y + k * 1.5, a + 180 + k * 16, l, t, k * -26, 'roy')      # torn open towards the hand: two frayed ends, no round head
    body(L, .30, 1, w * .84, 'royW', g, 1.6, 2.1, .25); v.append(g)
    # 3: torn into three licks, each with its own way, no white left
    g = new()
    for u, k, l, t, c in ((.44, s, 24, 3.7, 'roy'), (.56, -s, 27, 3.9, 'roy'), (.80, s, 19, 3., 'roy')): x, y, a = at(L, u); tongue(g, x, y + k * 1.6, a - k * 12, l, t, k * 34, c)
    v.append(g)
    # 4: loose ends. Short strokes, not dots
    g = new()
    for u, k, l, t, c in ((.60, s, 11, 2.1, 'ro'), (.74, -s, 15, 2.5, 'ro'), (.93, s, 10, 2., 'ro')): x, y, a = at(L, u); tongue(g, x + 2, y + k * 3, a - k * 16, l, t, k * 40, c)
    v.append(g); rot = dict(up=1, down=3).get(name, 0); out = []
    for g, t in zip(v, TM):
        if rot: h = new(); ys, xs = np.nonzero(g != '.'); a, b = xs - C, ys - C; h[(C - a, C + b) if rot == 1 else (C + a, C + b)] = g[ys, xs]; g = h      # up: along goes up. down: along goes down. across keeps left and right: the arc is flung over from the right in both
        out.append((g, t))
    return out
def splash():                                               # on a wall that stands to the right at x 1 and more: nothing is drawn beyond 0. Ground and ceiling: turned by 90
    a = new(); [tongue(a, -2, 0, d, l, w, b, 'roy') for d, l, w, b in ((108, 13, 3.3, -22), (-108, 13, 3.3, 22), (146, 10, 2.6, -16), (-150, 9, 2.6, 16))]; X.disc(a, -1, 0, 4.6, 'o'); X.disc(a, -.5, 0, 3.3, 'y'); X.disc(a, 0, 0, 2., 'W')
    b = new(); [tongue(b, x, y, d, l, w, q, 'roy') for x, y, d, l, w, q in ((-3, -7, 100, 11, 2.6, 24), (-3, 7, -100, 11, 2.6, -24), (-9, -4, 150, 7, 1.9, -20), (-9, 4, -154, 7, 1.9, 20))]; tongue(b, -1, 3, 92, 7, 2.2, 10, 'ro')
    c = new(); [tongue(c, x, y, d, l, w, q, 'ro') for x, y, d, l, w, q in ((-3, -15, 112, 6, 1.7, 20), (-3, 15, -112, 6, 1.7, -20), (-14, -7, 140, 5, 1.5, -20))]; bits(c, ((-2, 1, 'r', 2), (-1, -2, 'o', 1)))
    for g in (a, b, c): g[:, C + 1:] = '.'
    return [(a, 45), (b, 55), (c, 70)]
def small():                                                # where the tongue alone touches a foe: a small lick through it, a third of HitHot. The blade's own spark stays the big one
    a = new(); [tongue(a, -2, 0, d, l, w, b, 'roy') for d, l, w, b in ((38, 10, 2.8, -10), (-34, 9, 2.7, 12), (2, 13, 3.4, 6))]; X.disc(a, 0, 0, 2.6, 'y'); X.disc(a, 0, 0, 1.6, 'W')
    b = new(); [tongue(b, x, y, d, l, w, q, 'roy') for x, y, d, l, w, q in ((5, -4, 42, 9, 2.3, 24), (5, 3, -36, 8, 2.2, -20), (7, 0, 4, 12, 2.6, 12))]
    c = new(); [tongue(c, x, y, d, l, w, q, 'ro') for x, y, d, l, w, q in ((11, -10, 54, 5, 1.6, 20), (17, -1, 12, 7, 1.7, 18))]; return [(a, 45), (b, 50), (c, 60)]
# ---------- dry brush, 64 dots wide, root line at y 0. The stalks are always the same ones
R = np.random.default_rng(16); ST = [(x + R.integers(-1, 2), 6 + 8 * R.random() * (1 - abs(x) / 44) + 2, 90 - x * .9 + R.normal(0, 22), R.normal(0, 34), R.integers(0, 3)) for x in range(-29, 31, 2)]
def brush(cols, keep=1., burnt=0.):
    g = new(); lo, mi, hi = cols
    for k, (x, l, a, b, c) in enumerate(ST):
        l *= keep * (1 if not burnt else .35 + .3 * (k % 3 == 0)); px, py = float(x), 0.; n = int(l * 2)
        for i in range(n):
            d = np.radians(a + b * i / n); X.dot(g, px, py, lo if i < n * .35 else (mi, mi, hi)[c] if i < n * .8 else hi if c else mi); px += np.cos(d) / 2; py -= np.sin(d) / 2
        if c == 2 and not burnt: X.dot(g, px, py, hi); X.dot(g, px + 1, py, mi)
    for x in range(-31, 32):                                # the tangle at the foot of it
        h = 2 + int(2.2 * abs(np.sin(x * .7)) + 1.4 * np.sin(x * .23 + 1) ** 2) - int(2 * burnt); h = h if abs(x) < 28 else 1; g[C - max(0, h) + 1:C + 1, C + x] = np.where((np.arange(max(0, h)) + x) % 3 == 0, mi, lo)
    g[C + 1:] = '.'; return g
DRY, GREY, COAL = ('b', 's', 'S'), ('g', 'G', 'l'), ('k', 'd', 'H')
def fires(g, a, b, hi, k, cols='roy'):                      # flames on it between a and b, in front
    F = [(x + 2.2 * np.sin(i * 5.1), hi * (.38, .95, .55, .30, .72, .45, .85, .35)[(i * 3 + k * 5) % 8]) for i, x in enumerate(np.arange(a + 2, b - 1, 4.6))]; F = [(x, h * min(1, .45 + min(x - a, b - x) / 14)) for x, h in F]
    for q, c in enumerate(cols):                            # colour by colour over all of them: one fire with many tips, not a row of spears
        for i, (x, h) in enumerate(F):
            m = new(); tongue(m, x, 1, 92 + 10 * np.sin(k * 2.1 + i * 1.7), h, 3.6 + h * .09, 28 * np.sin(k * 1.57 + i * 2.2), cols); on = np.isin(m, list(cols[q:])); g[on] = c
    g[C + 1:] = '.'; return g
def brushes():
    d = lambda: brush(DRY); M = dict(unlit=[(d(), 0)], grey=[(brush(GREY), 0)])
    M['catch'] = [(fires(d(), -30, -18, 9, 0), 60), (fires(d(), -30, -4, 15, 1), 60), (fires(d(), -30, 12, 20, 2, 'royW'), 70), (fires(d(), -30, 29, 24, 3, 'royW'), 80)]      # from the left, where he stands; flipX when he comes from the right
    M['burn'] = [(fires(brush(('k', 'b', 's')), -29, 29, 19, k, 'royW'), 90) for k in range(4)]; M['die'] = [(fires(brush(COAL, .8), -27, 27, 11, 1), 110), (fires(brush(COAL, .6, .5), -22, 24, 6, 2, 'ro'), 130)]
    e = brush(COAL, 1, 1.); z = e.copy(); [bits(e, ((x, 0, 'r', 1), (x + 1, 0, 'o', 1))) for x in (-19, -4, 11, 22)]; M['glow'] = [(e, 400)]; M['burnt'] = [(z, 0)]; return M
def places():                                               # measured on HeroHot itself: the furthest dot of each blow on the axis of the tongue
    S = np.array(Image.open(f'{OUT}/HeroHot.png'))[..., 3] > 0; M = {}
    for q in json.load(open(f'{OUT}/HeroHot.json'))['items']:
        n, i = q['name'].rsplit('_', 1)
        if not n.startswith(('strike', 'up', 'down')) or int(i) > 3: continue
        if int(i) < 2:
            ys, xs = np.nonzero(S[q['y']:q['y'] + q['h'], q['x']:q['x'] + q['w']]); ys += q['dy']; xs += q['dx']
            a = [int(xs[(ys >= -24) & (ys <= -14)].max()), -19] if n[0] == 's' else [0, int(ys[abs(xs) <= 5].min())] if n[0] == 'u' else [0, int(ys[abs(xs) <= 5].max())]
        M.setdefault(n, []).append(a)                       # pictures 2 and 3 are embers: the place of picture 1 stays
    mv = {n: ('up' if n[0] == 'u' else 'down' if n[0] == 'd' else 'side' + (n[6] if n[6:7] in '23' and n[6:7] else '1')) for n in M}
    json.dump(dict(about='[x, y] where FireTongue starts, for pictures 0-3 of every blow: dots from his foot point, x right (he looks right), y DOWN. Looking left: -1 - x and flipX. Add hip[i] of layers.json as for the upper body. Use the place of picture 0 and leave the tongue there, in the world.', dots=64, tongue=mv, moves=M), open(f'{OUT}/tongue_places.json', 'w'))
    return M
def out():
    T = {n: thrown(n) for n in WAY}; X.sheet('FireTongue', dict(**T, splash=splash(), lick=small()), 512); B = brushes(); X.sheet('unused/DryBrush', B, 256)
    for f in ('FireTongue', 'unused/DryBrush'): print(f, Image.open(f'{OUT}/{f}.png').size)
    places(); return T, B
if __name__ == '__main__':
    out()
