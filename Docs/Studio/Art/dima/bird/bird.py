# The sleeping bird: a big living creature, asleep and cold, with the last of a fire in its chest.
#   python3 bird.py         -> SleepingBird.png, .json, the checks
#   python3 look.py         -> bird_look.png, bird.gif
# Old names and cells stay in the old order ('sleeper' = sleep_0; in wake_0..14 only the grey dots are exchanged); sleep_0..7 and twitch_0..2 stand at the end.
import sys, os, json; sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H))
from kit import *
from scipy import ndimage as nd
SRC = '/root/bird/Docs/Studio/Animation/people/SleepingBird'; J = json.load(open(SRC + '.json')); SHEET = np.array(Image.open(SRC + '.png').convert('RGBA')); W, HH = J['cw'], J['ch']; TOP = 17
def old(n): i = J['names'].index(n); return SHEET[i // 8 * HH:i // 8 * HH + HH, i % 8 * W:i % 8 * W + W].copy()
# soot and umber, one pale ochre edge; the fire is the hero's own
K, D1, D2, D3, D4, D5, ED = '1a1513', '2b211b', '43342c', '5c4636', '785a40', '93724f', 'd6bb8c'
N1 = 'b6966a'; R0, R1, R2 = 'b5301c', 'f07a1c', 'ffc94a'; PUFF, PUFF2 = 'efe6cb', 'cfc5a4'; GREY = ['1a171d', '2e2a30', '48424a', '6a6262', '938981', 'bfb5a3']
SLEEP = np.array([(76, 50), (88, 47), (95, 38), (93, 26), (84, 19), (74, 19), (66, 24)], float); BREATH = np.array([(76, 49), (88, 45), (96, 35), (93, 22.6), (84, 15.6), (74, 16), (66, 21)], float)
# tip, where it points (degrees, 180 = to the tail, more = down), length, half width, tone; tail first, so the next lies on it
ROWS = [((29, 64), 158, 34, 2.4, 1), ((20, 63.6), 156, 44, 2.4, 1), ((12, 63), 154, 50, 2.4, 2), ((6, 62), 151, 54, 2.3, 2), ((1, 60.5), 148, 56, 2.2, 3),      # the long ones, to the tail
        ((45, 63.5), 166, 26, 3.2, 1), ((36, 59.5), 160, 30, 3.2, 1), ((28, 55), 155, 32, 3.2, 2), ((20, 50), 149, 32, 3.1, 3),
        ((60, 62.5), 172, 20, 3.4, 1), ((53, 57), 165, 22, 3.4, 1), ((46, 51), 159, 24, 3.4, 2), ((40, 44.5), 153, 24, 3.4, 2), ((35, 37.5), 148, 22, 3., 3)]
TONE = [K, D1, D2, D3, D4, D5, ED]
def draw(b=0., nk=None, glow=0., lid=0, crest=0., puff=-1, floor=True, neck=None, d=1, ang=0., lit=False):   # b: how far the back is lifted, in dots; nk: 0..1 how far the neck went with it
    p = Pic(W, HH, 0, 0); nk = b / 10 if nk is None else nk; U = lambda q: [(x, -y) + tuple(r) for x, y, *r in q]
    lift = lambda x, y: (x, y + TOP - b * np.clip((63 - y) / 26, 0, 1) * np.clip((x + 4) / 34, .15, 1)); P_ = lambda q: U([lift(*c[:2]) + tuple(c[2:]) for c in q]); op = b / 3.6
    if floor: p.blob(U([(0, 62 + TOP), (20, 57 + TOP), (60, 55 + TOP), (96, 58 + TOP), (104, 65 + TOP), (0, 65 + TOP)]), GREY[1], sharp=True)
    fl = p.full()
    p.blob(P_([(30, 62), (22, 52), (40, 38), (60, 33), (76, 36), (84, 46), (80, 58), (66, 63)]), D1); p.blob(P_([(8, 60, 1), (30, 42), (52, 33), (70, 34), (76, 46), (66, 58), (40, 61)]), K)
    def feather(q, a, l, w, t, reach=17, gapc=K, v=0):
        x, y = lift(*q); a = np.deg2rad(a); u = np.array([np.cos(a), np.sin(a)]); n = np.array([-u[1], u[0]]); n = n if n[1] > 0 else -n; o = np.array([x, y])
        m = p.mask(U([o - u * l - n * w * .7, o - u * 8 - n * w, o - u * 3.6 - n * w * .68, o, o - u * 3.4 + n * w * .5, o - u * 8 + n * w, o - u * l + n * w * .7]))
        near = p.mask(U([o - u * reach - n * 9, o + u * 4 - n * 9, o + u * 4 + n * 9, o - u * reach + n * 9])); dn = (shift(m, 0, -1) | shift(m, -1, -1)) & ~m & p.full() & near; p.a[dn] = gapc
        p.a[m] = TONE[t]; r = rim(m, 0, -1) & near; p.a[r] = TONE[min(t + 1, 6)]
        if v: z = inner(m) & p.mask(U([o - u * v - n * 9, o + u * 4 - n * 9, o + u * 4 + n * 9, o - u * v + n * 9])); p.a[z] = TONE[min(t + 1, 6)]; p.a[z & r] = TONE[min(t + 2, 5)]
        return m, dn
    for i, (q, a, l, w, t) in enumerate(ROWS): feather((q[0] - op * (i % 3 == 1), q[1] + op * .6 * (i % 2)), a + op * (3 * (i % 3 - 1)), l, w, t, v=(4.5 if i > 4 else 3))
    # loose feathers that stand up from the back; the breath opens them
    for q, a, l, w, t in (((15, 47), 168, 13, 1.9, 3), ((28, 37.5), 172, 13, 2.1, 3), ((34, 32.5), 180, 10, 1.8, 3), ((41, 29.5), 186, 11, 1.9, 3)): feather(q, a + op * 16, l, w, t, 7, v=3)
    if neck is not None:                                                        # her head is up: the back it lay on
        for q, a, l, w, t in (((31, 41), 151, 26, 3, 3), ((37, 36), 156, 26, 2.9, 3), ((45, 42), 156, 24, 3.4, 2), ((45, 32.6), 163, 24, 2.8, 3)): feather(q, a + op * 3, l, w, t, 17, v=4)
    # the chest: short soft feathers, and what is left of the fire between them
    p.blob(P_([(60, 34), (68, 31.5), (77, 36), (82, 47), (78, 57), (68, 58), (60, 48)]), D1); gap = np.zeros((HH, W), bool)
    for i, (q, a, l, w, t) in enumerate((((74, 60), 150, 12, 3.4, 1), ((66, 58.5), 162, 16, 3.6, 1), ((62, 52), 158, 19, 3.7, 1), ((58, 45), 155, 21, 3.8, 2), ((53, 37.5), 156, 24, 3.4, 3))):
        m, dn = feather((q[0] - op * .6 * i, q[1] - op * (.5 * i - 1)), a - op * 2 * (i > 1), l, w, t, 15, v=4.5 * (i != 3)); gap &= ~m; near_ = (near_ & ~m) | (m if i in (2, 3) else False) if i else np.zeros((HH, W), bool)
        if i == 3: gap |= dn; [gap.__ior__(shift(dn, -(j // 2), -j) & ~m & ((np.arange(W) + j) % 5 > 0)) for j in range(1, 1 + round(op * 2.6))]
    if neck is not None:                                                        # the shoulder, round and downy
        sh = p.blob(P_([(62, 34), (68, 31.5), (75, 33), (80, 38), (81, 45), (76, 46), (70, 41)]), D3); p.a[sh & shift(sh, 1, 1) & ~shift(sh, -1, 0)] = D2; p.a[rim(sh, 0, -1)] = D4; p.a[rim(sh, 0, 1)] = D1; gap &= ~sh; near_ |= sh
    # the neck
    N = SLEEP + (BREATH - SLEEP) * nk if neck is None else np.array(neck, float); up_ = neck is not None; n = [(x, y + TOP) for x, y in N]; m = Pic(W, HH, 0, 0); r = np.linspace(6.9, 3.9, 7); q = smooth(U(n), False); wd = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, 7), r); dq = np.gradient(q, axis=0); dq /= np.linalg.norm(dq, axis=1)[:, None]; nn = np.stack([-dq[:, 1], dq[:, 0]], 1)
    nm = p.mask(np.concatenate([q + nn * wd[:, None], (q - nn * wd[:, None])[::-1]])); yy, xx = np.mgrid[0:HH, 0:W]; dd = np.hypot(xx[..., None] - q[:, 0], -yy[..., None] - q[:, 1]); k = dd.argmin(2); up = (-yy - q[k, 1]) / wd[k]; side = (xx - q[k, 0]) / wd[k]; v = up * .8 - side * .45
    edge = (shift(nm, 1, 0) | shift(nm, -1, 0) | shift(nm, 0, 1) | shift(nm, 0, -1)) & ~nm & p.full() & ~fl; p.a[edge] = K; p.a[nm] = np.array([D3, D4, D5, N1, ED], dtype='<U6')[np.clip(np.digitize(v, [-.62, -.1, .42, .9]), 0, 4)][nm]
    s = k / len(q)                                                              # rows of small feathers round the neck
    for i, c in enumerate((.1, .16, .24, .3, .37, .45, .52, .6, .66, .74)):             # a few loose ones in the smooth neck, and tufts on its rim
        j = int(c * (len(q) - 1)); o = q[j] + nn[j] * wd[j] * (.35, -.3, .05)[i % 3]; p.line([tuple(o), tuple(o + dq[j] * 2.6 + nn[j] * .8)], D4 if i % 2 else D5, nm)
        if i % 2: o = q[j] - nn[j] * wd[j] * .8; g = -dq[j] * 3.4 - nn[j] * 2.4; w_ = dq[j] * 1.3; p.blob([tuple(o + w_ * 1.4), tuple(o + g), tuple(o - w_)], D4, sharp=True)
    p.a[rim(nm, 0, -1) & (v > .2)] = ED
    ruff = np.zeros((HH, W), bool)
    for q, a, l, w, t in (((78, 58.5), 120, 7, 1.9, 3), ((74, 57.5), 132, 7, 1.9, 4), ((70.5, 55), 146, 8, 1.9, 3), ((69, 51.5), 156, 8, 1.9, 4), ((70, 48), 164, 8, 1.8, 4), ((74, 45.6), 168, 6, 1.6, 5)): o = lift(*q); y_ = n[0][1] - 50 - TOP; ruff |= feather((q[0], q[1] + y_ * .5), a - op * 3, l, w, t, 3.5, D3)[0]
    back = p.full() & ~nm & ~fl; r = rim(p.full(), 0, -1) & back & (yy < TOP + 57) & (xx < 62); p.a[r] = D5
    # head on its own back, beak in the feathers
    hx, hy = n[-1]; co, si = np.cos(np.deg2rad(ang)), np.sin(np.deg2rad(ang)); t_ = lambda x, y: (hx + d * (co * (x - 66) - si * (y - 24)), hy + si * (x - 66) + co * (y - 24)); h = lambda c: U([t_(x, y) + tuple(r) for x, y, *r in c]); hm = p.blob(h([(72, 19), (67, 16.6), (61, 17.6), (57, 22), (57.5, 27.5), (62, 31), (68, 30), (72, 26)]), N1); e = (shift(hm, 0, -1) | shift(hm, -1, 0) | shift(hm, -1, -1)) & ~hm & p.full() & ~nm & ~fl; p.a[e] = K
    p.a[hm & (yy > hy + 2.6)] = D5; p.a[hm & (yy > hy + 4.9)] = D4; p.a[rim(hm, 0, -1)] = ED
    bm = p.blob(h([(59, 20.5, 1), (51, 25.5, 1), (43.5, 35, 1), (53, 32.5, 1), (60, 29, 1)]), 'c98a3a', sharp=True); p.a[rim(bm, 0, -1)] = 'eeb852'; p.a[rim(bm, 0, 1)] = '7a4a2c'; p.line(h([(58, 27.2), (51, 31.2)]), K)
    e = (shift(bm, 0, -1) | shift(bm, -1, 0)) & ~bm & ~hm & p.full(); p.a[e] = K
    for i in range(3):                                                          # the crest lies down in sleep
        if up_: a = np.deg2rad(-28 + i * 20 - crest * 16); c = np.array((70.5, 18.5 + i * 3.4)); l = 9.5 - i; u = np.array((np.cos(a), np.sin(a))); w = np.array((-u[1], u[0])); p.blob(h([c - u * 3 + w * 1.4, c + w * 1.4, c + u * l, c - w * 1.2, c - u * 3 - w * 1.2]), ['a8602c', '7a4a2c', 'a8602c'][i], sharp=True); continue
        a = np.deg2rad(338 - i * 13 - crest * 24); c = np.array((hx + 11 - i * 3.4, hy - 6.6 + i * .5)); l = 8 - i * .8; u = np.array((np.cos(a), np.sin(a))); w = np.array((-u[1], u[0])); p.blob(U([c - u * 3 + w * 1.4, c + w * 1.4, c + u * l, c - w * 1.2, c - u * 3 - w * 1.2]), ['a8602c', '7a4a2c', 'a8602c'][i], sharp=True)
    outline_ = p.full() & ~fl; m = inner(outline_); low = m & (rim(outline_, 0, 1) | rim(outline_, -1, 0)) & ~rim(outline_, 0, -1); p.a[low & (yy < TOP + 60)] = K
    tidy(p, 3)
    if lit:                                                                     # the feathers nearest to the neck have their own colour again
        for c_, o_ in zip((D1, D2, D3, D4, D5), ('6e3b30', 'a15f3c', 'b97a46', 'cf9452', 'cf9452')): p.a[near_ & ~nm & ~hm & ~bm & (p.a == c_)] = o_
        o = near_ & (p.a == 'a15f3c'); p.a[o & ~(shift(o, 0, 1) & shift(o, 0, 2) & shift(o, 0, 3))] = '6e3b30'; p.a[o & ~(shift(o, 0, -1) & shift(o, 0, -2))] = 'b97a46'
        for c_, o_ in zip((D3, D4, D5, N1, ED), ('b59a7c', 'b59a7c', 'dcc6a0', 'dcc6a0', 'f8ecd0')): p.a[ruff & (p.a == c_)] = o_
    ex, ey = t_(62, 24.6)
    if lid == 0: p.line(U([(ex - 2.4, ey), (ex - 1, ey + 1.2), (ex + 1, ey + 1.2), (ex + 2.6, ey)]), K); p.line(U([(ex - 1.6, ey - .4), (ex + 1.6, ey - .4)]), ED)
    elif lid == 2:                                                              # wide open: round, a soft lid, no brow
        X, Y = round(ex), round(ey); yy_ = lambda dx, dy, c: p.dot(X + dx * d, -(Y + dy), c)
        for dx in (-1, 0, 1, 2): yy_(dx, -1, K)
        yy_(-2, 0, K); yy_(3, 0, K); [yy_(dx, dy, R2) for dx in (-1, 0, 1, 2) for dy in (0, 1)]; [yy_(dx, 0, K) for dx in (-1, 0)]; yy_(0, 1, K); yy_(-1, 1, K); [yy_(dx, 2, D3) for dx in (-1, 0, 1)]; yy_(2, 1, 'f07a1c')
    else: p.line(U([(ex - 2, ey - 1), (ex + 2, ey - 1)]), ED); p.line(U([(ex - 2, ey), (ex + 2, ey)]), K); p.line(U([(ex - 1, ey + 1), (ex + 1, ey + 1)]), R2); p.dot(ex, -(ey + 1), K)
    cx, cy = lift(66, 48); far = np.hypot((xx - cx) * .9, (yy - cy) * .8); g = gap & p.full() & ~nm & ~hm; R = 2.6 + glow * 7
    warm = (shift(g, 0, -1) | shift(g, 1, 0) | shift(g, 0, 1)) & p.full() & ~g & ~nm & ~hm & (far < R - 2) & (glow > .4); p.a[warm] = '7a4a2c'
    p.a[g & (far < R)] = R0; p.a[g & (far < R - 3.2) & (glow > .2)] = R1; p.a[g & (far < R - 6.8)] = R2
    lab, k_ = nd.label(~p.full()); z = np.bincount(lab.ravel()); p.a[(lab > 0) & (z[lab] < 9)] = K      # no fog through pinholes
    PF = [[(42, 33, 2.2)], [(39, 30, 3), (43.5, 33, 1.6)], [(34, 26, 3.2), (38.5, 29.5, 2), (31, 22.5, 1.6)], [(29, 20.5, 2.2), (33.5, 24.5, 1.3), (25.5, 17, 1.2)]]
    if 0 <= puff < 4:
        for x, y, r in PF[puff]: t = np.linspace(0, 7, 24)[:-1]; c = [(x + np.cos(a) * r * 1.35, y + TOP + np.sin(a) * r) for a in t[:20]]; z = p.blob(U(c), PUFF); p.a[z & (yy > y + TOP + r * .35)] = PUFF2
    return p
F14 = old('wake_14'); COLD = np.array([hexa(c) for c in GREY]); isin = lambda a, C: (a[..., None, :3] == C).all(-1).any(-1) & (a[..., 3] > 0)
FLOOR = np.where(isin(F14, COLD)[..., None], F14, 0)                            # the slab she lies on is the old one, dot for dot
def arr(p_):                                                                    # p_: the bird alone; the slab under it
    o = np.array(image(p_)); f = Pic(W, HH, 0, 0); f.blob([(8, -61 - TOP), (20, -57 - TOP), (60, -55 - TOP), (84, -58 - TOP), (90, -65 - TOP), (4, -65 - TOP)], GREY[1], sharp=True); b = np.array(image(f)); b[FLOOR[..., 3] > 0] = FLOOR[FLOOR[..., 3] > 0]; b[o[..., 3] > 0] = o[o[..., 3] > 0]; return b
CYCLE = [(0, 0, -1, 480), (1.2, .35, -1, 260), (2.7, .8, -1, 260), (3.7, 1., -1, 380), (3., .75, 0, 380), (2., .45, 1, 460), (1., .2, 2, 480), (.3, .08, 3, 500)]      # lift, glow, puff, ms: 1.38 s in, 1.82 s out
STIR = [(dict(crest=.9), 120), (dict(b=.3, crest=1.5, lid=1, glow=.3), 900), (dict(b=.3, crest=.4, lid=1, glow=.3), 160)]
sleep = lambda: [draw(b, glow=g, puff=f, floor=False) for b, g, f, _ in CYCLE]
stir = lambda: [draw(**k, floor=False) for k, _ in STIR]
go = lambda t: t * t * (3 - 2 * t); WARM = np.array([hexa(c) for c in '241a20 40262a 6e3b30 a15f3c b97a46 cf9452 3a2a2e 634a44 957458 c8a77c ecd8ae 2a2026 4c3a3c 83695c b59a7c dcc6a0 f8ecd0 4a1c1c 7a2a20 b04426 dc6c2c f39c40 ffd070 2a1c1a 5a3a22 92602c c98a3a eeb852 ffe49a f0903c ffc860 fff0b8'.split()])
def wake(i):                                                                    # the same breath as the old picture had; ahead of the colour she is the new bird, behind it every dot is the old one
    e = 0 if i < 2 else go((i - 1) / 8) if i < 10 else None; e = e if e is not None else 1 - go((i - 9) / 5); b, nk = (2.4 * e, e) if i < 10 else (.8 + 1.6 * e, .35 + .65 * e); a = old(f'wake_{i}'); warm = isin(a, WARM); body = (a[..., 3] > 0) & ~((FLOOR[..., 3] > 0) & ~warm)
    lab, k = nd.label(body & ~warm, np.ones((3, 3)))
    for c in range(1, k + 1):
        if np.nonzero(lab == c)[0].min() >= TOP + 50: body &= lab != c                                 # bits of the slab, not of her
    new = arr(draw(b, nk, glow=min(1, b / 2.4 * 1.1), floor=False)); idx = nd.distance_transform_edt(~body, return_distances=False, return_indices=True); near = warm[idx[0], idx[1]]; o = np.where((near | warm)[..., None], a, new); o[warm] = a[warm]; return o
def build():
    names, cells = list(J['names']), [old(n) for n in J['names']]; S = [arr(p) for p in sleep()]; cells[0] = S[0]
    for i in range(15): cells[1 + i] = wake(i)
    names += [f'sleep_{i}' for i in range(8)] + [f'twitch_{i}' for i in range(3)]; cells += S + [arr(p) for p in stir()]; o = np.zeros((-(-len(names) // 8) * HH, 8 * W, 4), 'u1')
    for i, a in enumerate(cells): a[a[..., 3] == 0] = 0; o[i // 8 * HH:i // 8 * HH + HH, i % 8 * W:i % 8 * W + W] = a
    Image.fromarray(o).save(f'{H}/SleepingBird.png', optimize=True); json.dump(dict(J, names=names), open(f'{H}/SleepingBird.json', 'w')); return names, cells
def check(names, cells):
    d = dict(zip(names, cells)); same = lambda a, b: bool((a == b).all()); o = [n for n in J['names'] if n.startswith('awake') or (n.startswith('wake') and int(n[5:]) > 14)]; z = lambda n: (lambda q: np.where(q[..., 3:] > 0, q, 0))(old(n))
    print('old names in old order:', names[:len(J['names'])] == J['names'], '| awake_* and wake_15.. untouched:', all(same(d[n], z(n)) for n in o), len(o)); w = [f'wake_{i}' for i in range(15)]
    print('coloured dots of wake_0..14 changed:', sum(int((d[n] != old(n)).any(2)[isin(old(n), WARM)].sum()) for n in w)); print('sleeper = sleep_0:', same(d['sleeper'], d['sleep_0']), '| sleep_0 to wake_0, dots that differ outside the front:', int(((d['sleep_0'] != d['wake_0']).any(2) & ~isin(d['wake_0'], WARM)).sum()), '| wake_14 left to change:', int((d['wake_14'] != old('wake_14')).any(2).sum()))
    for n in ['sleeper'] + w + names[len(J['names']):]:
        a = d[n]; key = a[..., 0].astype(int) << 16 | a[..., 1].astype(int) << 8 | a[..., 2]; small = 0
        for c in np.unique(key[a[..., 3] > 0]): q = np.bincount(nd.label((key == c) & (a[..., 3] > 0), np.ones((3, 3)))[0].ravel())[1:]; small += int((q < 3).sum())
        loose = np.bincount(nd.label(a[..., 3] > 0, np.ones((3, 3)))[0].ravel())[1:]; top = np.nonzero((a[..., 3] > 0)[:, 20:40].any(1))[0][0] if 'sleep' in n else ''; print(f'  {n}: {len(np.unique(key[a[..., 3] > 0]))} colours, patches under 3: {small}, loose parts {sorted(loose.tolist())[:-1]}, alpha {np.unique(a[..., 3]).tolist()}, top of the back {top}')
if __name__ == '__main__': check(*build())
